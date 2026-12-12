"""Verify effective source, exact production retention and actual successor use."""

from collections import Counter
import csv
import gzip
import json
from pathlib import Path
import sys

from asm_core._bootstrap.isa import decode_instruction
from checkpoint import restore_checkpoint, verify_checkpoint
from incremental_checkpoint import apply_delta
from run158 import CUT, END, OUT, SOURCE, exact_snapshot, load, preceding, prepare
from verify157 import states, validate_regrant


def verify(csv_path):
    arm = OUT/"candidate"
    for line in (OUT/"SHA256SUMS").read_text().splitlines():
        digest, name = line.split()
        if name in {"attempts.jsonl","start.json","end.json"}:
            actual = preceding.sha256_bytes(gzip.decompress((arm/(name+".gz")).read_bytes()))
        else:
            actual = preceding.h((OUT if name in {"preflight.json","start-delta.json"} else arm)/name)
        assert actual == digest, name
    data = states(arm/"states.jsonl.gz")
    reference = states(SOURCE/"states.jsonl.gz")
    assert list(data) == list(reference) == list(range(CUT+1,END+1))
    with gzip.open(arm/"attempts.jsonl.gz","rt") as stream:
        for tick in data:
            assert json.loads(next(stream)) == ["attempt",tick]
            assert json.loads(next(stream)) == ["done",tick]
        assert not stream.read()

    start, end = (load(arm/f"{stage}.json.gz") for stage in ("start","end"))
    base = verify_checkpoint(load(SOURCE/"start.json.gz"))
    for row in json.loads((OUT/"start-delta.json").read_text()):
        base = apply_delta(base,row)
    assert base == verify_checkpoint(start)
    machine, _, _, _ = prepare()
    restore_checkpoint(machine,end)
    assert exact_snapshot(machine,"158-end") == end
    assert preceding.ns(machine) == list(data[END].values())

    e = load(arm/"events.json.gz")
    old = load(SOURCE/"events.json.gz")
    slot = [x for k in ("trace","flow_events") for x in e[k]]
    per_tick = Counter(x["tick"] for x in slot)
    step_count = lambda cp: preceding.decode(verify_checkpoint(cp)["pool_state"])["active_steps"]
    assert Counter(x["uid"] for x in slot) == step_count(end)-step_count(start)
    assert max(per_tick.values()) <= 3 and max(map(len,data.values())) <= 3
    assert set(e) == set(old)
    diff_logs = sorted(k for k in e if e[k] != old[k])
    diff_ticks = [t for t in data if data[t] != reference[t]]
    birth, = [x for x in e["events"] if x[0]=="BIRTH" and x[2:4]==[9,10]]
    assert birth[5] == data[birth[1]][10][3][48:]
    grant = validate_regrant(birth,e)
    assert grant["emitted_stride_matches_effective"]
    assert grant["actual_grant_receipt"] == grant["latest_effective_coprime"]
    source = grant["actual_grant_receipt"]
    assert data[source["source_tick"]][9][3][source["effective_source_address"]] == birth[5][source["address"]-48]
    old_birth, = [x for x in old["events"] if x[0]=="BIRTH" and x[2:4]==[9,10]]
    old_source = validate_regrant(old_birth,old)
    normalized_state = preceding.decode(verify_checkpoint(end)["pool_state"])
    old_final = preceding.decode(verify_checkpoint(load(SOURCE/"end.json.gz"))["pool_state"])
    fields_changed = sorted(k for k in normalized_state if normalized_state[k] != old_final[k])

    uid = birth[3]
    activity = sorted((x["tick"],name,x) for name in ("trace","flow_events")
                      for x in e[name] if x["uid"]==uid)
    with csv_path.open("w",newline="") as output:
        writer = csv.writer(output,lineterminator="\n")
        writer.writerow(("tick","ledger","pc","opcode","arg","pointer"))
        for tick, name, x in activity:
            writer.writerow((tick,name,x["pc"],x["op"],x["arg"],x["ptr"]))
    uses = [x for x in e["delivery_events"] if x["kind"]=="advance" and x["pair"][0]==uid]
    return dict(steps=len(data), first_node_difference=diff_ticks[0] if diff_ticks else None,
                matched_node_rows=len(data)-len(diff_ticks), different_ledgers=diff_logs,
                different_terminal_state_fields=fields_changed,
                births=[x[:5] for x in e["events"] if x[0]=="BIRTH"], new_birth_preserved=birth==old_birth,
                uid10_filled=sum(x is not None for x in data[birth[1]][uid][3]),
                uid10_valid_token=grant, prior_token=old_source,
                uid10_native_slots=len(activity), uid10_real_sources=sum(x["op"] in (1,6) for _,_,x in activity),
                uid10_alloc_sites_at_birth=[i for i in range(11)
                    if decode_instruction(data[birth[1]][uid][3],i)[0]==0],
                uid10_alloc_attempts=[x["tick"] for _,_,x in activity if x["op"]==0],
                uid10_halts=[x["tick"] for _,_,x in activity if x["op"]==5],
                uid10_child_write_consumptions=uses, uid10_successful_allocations=[
                    x[:4] for x in e["events"] if x[0]=="ALLOC" and x[2]==uid
                ],
                first_uid10_resource_opportunity=next((t for t,nodes in data.items() if t>=birth[1]
                     and uid in nodes and nodes[uid][5] and len(nodes)<3),None),
                max_tick_slots=max(per_tick.values()))


if __name__ == "__main__":
    assert __debug__
    print(json.dumps(verify(Path(sys.argv[1])),sort_keys=True))
