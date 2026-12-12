"""Read-only reconciliation of §157 against the sealed §156 control."""

from collections import Counter
import csv
import gzip
import json
from math import gcd
from pathlib import Path
import sys

from asm_core._bootstrap.isa import decode_instruction
from checkpoint import restore_checkpoint, verify_checkpoint
from incremental_checkpoint import apply_delta
from run157 import CUT, END, OUT, SOURCE, exact_snapshot, load, preceding, prepare


def states(path):
    with gzip.open(path, "rt") as stream:
        return {t:{n[0]:n for n in nodes} for t,nodes in map(json.loads,stream)}


def coverage(node):
    if node is None:
        return None
    values = node[3]
    return dict(content=sum(x is not None for x in values[:48]),
                program=sum(x is not None for x in values[48:]), live=node[5])


def validate_regrant(birth, events):
    parent, child = birth[2:4]
    final = {x["ptr"]:x for x in events["copy_checks"]
             if (x["writer"],x["recipient"])==(parent,child) and x["tick"]<=birth[1]}
    assert sorted(final) == list(range(48,92))
    trace = {(x["uid"],x["tick"],x["pc"],x["op"]):x for x in events["trace"]}
    resolved = []
    for address, write in final.items():
        s = write["source"]
        slot = trace[parent,s["tick"],s["pc"],s["op"]]
        native_write = trace[parent,write["tick"],write["pc"],2]
        assert native_write["child"] == child and native_write["ptr"] == address
        assert native_write["reg"] == s["value"] == birth[5][address-48]
        effective = slot["arg"] if slot["op"] == 6 and slot["arg"] != 8 else slot["ptr"]
        stride = (address-effective) % 92
        resolved.append(dict(write_tick=write["tick"], address=address, source_tick=s["tick"],
                             source_pointer=s["ptr"], effective_source_address=effective,
                             source_op=slot["op"], source_arg=slot["arg"], stride=stride,
                             gcd_92=gcd(stride,92)))
    grants = [x for x in events["delivery_events"] if x["kind"]=="grant" and x["uid"]==child]
    if not grants:
        return dict(program_values_verified=len(resolved), grant=None)
    grant, = grants
    event, = [x for x in resolved if x["write_tick"]==grant["relation_tick"]
              and x["address"]==grant["destination"]]
    legal = [x for x in resolved if x["gcd_92"]==1]
    return dict(program_values_verified=len(resolved), grant=grant, actual_grant_receipt=event,
                emitted_stride_matches_effective=(grant["stride"]==event["stride"] and event["gcd_92"]==1),
                effective_coprime_receipts=len(legal),
                latest_effective_coprime=max(legal,key=lambda x:(x["write_tick"],x["address"])) if legal else None)


def verify(csv_path):
    arm = OUT/"candidate"
    for line in (OUT/"SHA256SUMS").read_text().splitlines():
        digest, name = line.split()
        if name in {"attempts.jsonl", "start.json", "end.json"}:
            actual = preceding.sha256_bytes(gzip.decompress((arm/(name+".gz")).read_bytes()))
        else:
            actual = preceding.h((OUT if name in {"preflight.json", "start-delta.json"} else arm)/name)
        assert actual == digest, name
    data = states(arm/"states.jsonl.gz")
    control = {t:nodes for t,nodes in states(SOURCE/"states.jsonl.gz").items() if t<=END}
    assert list(data) == list(control) == list(range(CUT+1,END+1))
    with gzip.open(arm/"attempts.jsonl.gz","rt") as attempts:
        for tick in data:
            assert json.loads(next(attempts)) == ["attempt",tick]
            assert json.loads(next(attempts)) == ["done",tick]
        assert not attempts.read()
    start, end = (load(arm/f"{stage}.json.gz") for stage in ("start","end"))
    initial = verify_checkpoint(load(SOURCE/"start.json.gz"))
    for row in json.loads((OUT/"start-delta.json").read_text()):
        initial = apply_delta(initial,row)
    assert initial == verify_checkpoint(start)
    machine, _, _, _ = prepare()
    restore_checkpoint(machine,end)
    assert exact_snapshot(machine,"157-end") == end
    assert preceding.ns(machine) == list(data[END].values())

    e = load(arm/"events.json.gz")
    prior = load(SOURCE/"events.json.gz")
    slots = [x for key in ("trace","flow_events") for x in e[key]]
    by_tick = Counter(x["tick"] for x in slots)
    by_tick_uid = Counter((x["tick"],x["uid"]) for x in slots)
    assert max(by_tick.values()) <= 3 and max(map(len,data.values())) <= 3
    def count(cp):
        return preceding.decode(verify_checkpoint(cp)["pool_state"])["active_steps"]
    assert Counter(x["uid"] for x in slots) == count(end)-count(start)
    first = next((t for t in data if data[t]!=control[t]), None)
    args = e["cursor_scope_events"]
    advances = [x for x in e["delivery_events"] if x["kind"]=="advance"]
    assert len(args)==len(advances)
    vetoes = e["completion_continuity_events"]
    if vetoes:
        first_veto = vetoes[0]
        assert first == first_veto["tick"]
        control_hit, = [x for x in prior["generic_writes"]
                        if x["tick"] == first and x["uid"] == first_veto["pair"][0]]
        assert (control_hit["address"],control_hit["old"],control_hit["new"],control_hit["state_sha256"]) == (
            first_veto["address"],first_veto["old"],first_veto["new"],first_veto["digest"],
        )
    else:
        assert first is None
    rows = []
    for scope, advance in zip(args,advances):
        t = scope["tick"]
        parent, child = scope["pair"]
        address, source = advance["address"], advance["source"]
        assert (t, scope["pair"], scope["address"], scope["next_delivery_ptr"]) == (
            advance["tick"], advance["pair"], address, (address+advance["stride"]) % 92,
        )
        assert source["op"]==6
        assert any(x["tick"]==t and x["uid"]==parent and x["child"]==child and
                   (x["op"],x["arg"],x["ptr"],x["reg"])==(2,0,address,source["value"])
                   for x in e["trace"])
        assert any(x["tick"]==source["tick"] and x["uid"]==parent and
                   (x["op"],x["pc"])==(6,source["pc"]) for x in e["trace"])
        assert data[t][child][3][address]==source["value"]
        rows.append(dict(tick=t, parent=parent, child=child, address=address, value=source["value"],
                         source_tick=source["tick"], shared_pointer=scope["native_ptr"],
                         next_delivery_pointer=scope["next_delivery_ptr"], program=address>=48))
    with csv_path.open("w",newline="") as output:
        columns=("tick","parent","child","address","value","source_tick","shared_pointer",
                 "next_delivery_pointer","program")
        writer=csv.DictWriter(output,fieldnames=columns,lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    births = [x for x in e["events"] if x[0]=="BIRTH"]
    baseline_births = [x for x in prior["events"] if x[0]=="BIRTH"]
    assert births[:len(baseline_births)] == baseline_births
    born10 = [x for x in births if x[2:4]==[9,10]]
    for birth in born10:
        assert birth[5]==data[birth[1]][10][3][48:]
    real_writes = [x for x in e["trace"] if x["uid"]==9 and x["child"]==10
                   and (x["op"],x["arg"])==(2,0)]
    relevant_selfwrites = [x for x in e["selfwrites_all"]
                           if x["writer"]==9 and x["tick"]>=25801]
    spend = [x for x in e["work_events"] if x["kind"]=="spend"]
    last = data[END]
    first_full=next((t for t,nodes in data.items() if 10 in nodes
                    and all(v is not None for v in nodes[10][3])),None)
    seals = [x for x in e["trace"] if x["uid"]==9 and x["child"]==10 and x["op"]==4]
    uid10 = [x for x in e["trace"] if x["uid"] == 10]
    uid10_flow = [x for x in e["flow_events"] if x["uid"] == 10]
    uid10_source = [x for x in uid10 if x["op"] in (1,6)]
    return dict(steps=len(data), vetoes=vetoes, uid10_native_slots=len(uid10),
                uid10_native_trace_plus_flow=len(uid10)+len(uid10_flow),
                uid10_real_sources=len(uid10_source),
                uid10_halts=[x["tick"] for x in uid10 if x["op"]==5],
                regrant_validation=validate_regrant(born10[0],e) if born10 else None,
                uid10_native_allocations=[x[:4] for x in e["events"] if x[0]=="ALLOC" and x[2]==10],
                common_rows=first-CUT-1 if first is not None else len(data),
                first_difference=first, first_full=first_full, scoped_load_writes=len(rows),
                actual_child_writes=len(real_writes), scoped_program=sum(r["program"] for r in rows),
                unique_delivery_addresses=len({row["address"] for row in rows}),
                child10_end=coverage(last.get(10)), control_child10_end=coverage(control[END].get(10)),
                birth_9_to_10=[x[:5] for x in born10],
                delivery_grants=[x for x in e["delivery_events"] if x["kind"]=="grant"],
                new_allocations_and_births=[x[:5] for x in e["events"] if x[0] in ("ALLOC","BIRTH")],
                seal_count=len(seals), first_seal_after_full=next((x["tick"] for x in seals
                                                                  if first_full and x["tick"]>=first_full),None),
                first_uid9_halt=next((x["tick"] for x in e["trace"] if x["uid"]==9 and x["op"]==5),None),
                shared_program_selfwrites=[x for x in relevant_selfwrites if x["band"]=="program"],
                shared_ptr_at_old_selfwrite=[x for x in relevant_selfwrites if x["tick"]==25836],
                uid9_pc3_terminal=decode_instruction(last[9][3],3) if 9 in last else None,
                retained_parent_late=e["contribution_events"],
                child_write_pcs=[
                    dict(pc=pc, count=len(hits), first_tick=hits[0]["tick"], last_tick=hits[-1]["tick"])
                    for pc in sorted({x["pc"] for x in real_writes})
                    if (hits:=[x for x in real_writes if x["pc"]==pc])
                ],
                child_writer_role_writes=[
                    {k:x[k] for k in ("tick","address","old","new","state_sha256")}
                    for x in e["generic_writes"] if x["uid"]==9 and x["tick"]>=25801 and x["changed"]
                    and x["address"] in (51,61)
                ],
                work_spends_trace=sum(x["executed"] for x in spend),
                work_spends_trace_plus_flow=sum(by_tick_uid[x["tick"],x["uid"]]==2 for x in spend),
                max_tick_slots=max(by_tick.values()))


if __name__ == "__main__":
    assert __debug__
    print(json.dumps(verify(Path(sys.argv[1])),sort_keys=True))
