"""Reconcile the witnessed writer through native material and successor execution."""

from collections import Counter
import csv
import gzip
import json
from pathlib import Path
import sys

from asm_core._bootstrap.isa import decode_instruction
from checkpoint import restore_checkpoint, verify_checkpoint
from incremental_checkpoint import apply_delta
from run159 import CUT, END, OUT, SOURCE, exact_snapshot, load, preceding, prepare
from verify157 import states, validate_regrant


def verify(csv_path):
    arm = OUT / "candidate"
    for line in (OUT/"SHA256SUMS").read_text().splitlines():
        digest, name = line.split()
        if name in {"attempts.jsonl","start.json","end.json"}:
            unsigned = gzip.decompress((arm/(name+".gz")).read_bytes())
            actual = preceding.sha256_bytes(unsigned)
        else:
            actual = preceding.h((OUT if name in {"preflight.json","start-delta.json"} else arm)/name)
        assert actual == digest, name
    data, old = states(arm/"states.jsonl.gz"), states(SOURCE/"states.jsonl.gz")
    assert list(data)==list(old)==list(range(CUT+1,END+1))
    with gzip.open(arm/"attempts.jsonl.gz","rt") as attempts:
        for tick in data:
            assert json.loads(next(attempts))==["attempt",tick]
            assert json.loads(next(attempts))==["done",tick]
        assert not attempts.read()
    start, end = (load(arm/f"{point}.json.gz") for point in ("start","end"))
    checkpoint = verify_checkpoint(load(SOURCE/"start.json.gz"))
    for row in json.loads((OUT/"start-delta.json").read_text()):
        checkpoint = apply_delta(checkpoint,row)
    assert checkpoint==verify_checkpoint(start)
    machine,_,_,_ = prepare()
    restore_checkpoint(machine,end)
    assert exact_snapshot(machine,"159-end")==end
    assert preceding.ns(machine)==list(data[END].values())

    events = load(arm/"events.json.gz")
    slots = [row for name in ("trace","flow_events") for row in events[name]]
    counter = lambda cp: preceding.decode(verify_checkpoint(cp)["pool_state"])["active_steps"]
    assert Counter(row["uid"] for row in slots) == counter(end)-counter(start)
    max_slots = max(Counter(row["tick"] for row in slots).values())
    assert max_slots<=3 and max(map(len,data.values()))<=3
    births = [x for x in events["events"] if x[0]=="BIRTH"]
    original = load(SOURCE/"events.json.gz")
    prior_births = [x for x in original["events"] if x[0]=="BIRTH"]
    assert births[:3] == prior_births[:3]

    witness = next((x for x in events["writer_handoff_events"] if x["kind"]=="witness"),None)
    assert witness is not None
    parent, child = witness["pair"]
    pc, base, word = (witness[k] for k in ("writer_pc","base","word"))
    donor = [g for g in events["trace"] if g["uid"]==parent and g["tick"]==witness["tick"]
             and (g["op"],g["arg"],g["pc"],g["child"])==(2,0,pc,child)]
    assert donor
    assert data[witness["tick"]][parent][3][base:base+4]==word
    advances = [x for x in events["delivery_events"] if x["kind"]=="advance"
                and x["pair"]==witness["pair"]]
    assert {row["address"] for row in advances} == set(range(92))
    assert len(advances) == 92
    deliveries = {(row["tick"],row["address"]):row["source"] for row in advances}
    reserved = [x for x in events["writer_handoff_events"]
                if x["kind"]=="reserved_write" and x["pair"]==witness["pair"]]
    assert {row["address"] for row in reserved} == set(range(base,base+4))
    for row in reserved:
        address, value = row["address"], row["value"]
        assert value == row["expected"] == word[address-base] == data[row["tick"]][child][3][address]
        source = deliveries[row["tick"],address]
        assert (source["op"],source["tick"],source["value"]) == (6,row["source_tick"],value)
        assert any(x["uid"]==parent and x["tick"]==row["tick"] and x["child"]==child
                   and (x["op"],x["arg"],x["ptr"],x["reg"])==(2,0,address,value)
                   for x in events["trace"])
        assert any(x["uid"]==parent and x["tick"]==source["tick"] and x["op"]==6 and x["pc"]==source["pc"]
                   for x in events["trace"])
    birth = next((x for x in births if x[2:4]==[parent,child]),None)
    word_at_birth = None if birth is None else birth[5][base-48:base-44]
    regrant = validate_regrant(birth, events) if birth else None
    native = sorted(((x["tick"],k,x) for k in ("trace","flow_events")
                     for x in events[k] if x["uid"]==child), key=lambda row: row[0])
    write_activity = [x for _,k,x in native if k=="trace" and x["op"]==2 and x["arg"]==0]
    soft = {(x["tick"],x["pc"]) for x in events["soft_events"] if x["uid"]==child}
    soft_writes = [x["tick"] for x in write_activity if (x["tick"],x["pc"]) in soft]
    material_writes = [x for x in events["provenance"] if x["writer"]==child and x["selfwrite"]==0]
    refusals = [x for x in events["refusal_events"] if x["uid"]==child]
    alloc_attempts = [x for _,k,x in native if k=="trace" and x["op"]==0]
    alloc_sites = {(x["tick"],x["pc"]) for x in alloc_attempts}
    assert all((x["tick"],x["pc"]) in alloc_sites for x in refusals)
    capacity = preceding.decode(verify_checkpoint(end)["pool_state"])["capacity"]
    old_birth_tick = prior_births[-1][1]
    control_frames = [nodes[child] for tick,nodes in old.items() if tick >= old_birth_tick and child in nodes]
    control_writer_frames = sum(any(decode_instruction(n[3],j)[0]==2 for j in range(11)) for n in control_frames)
    control_slots = sum(x["uid"]==child for key in ("trace","flow_events") for x in original[key])
    child_end = data[END].get(child)
    child_full = next((t for t,nodes in data.items()
                      if child in nodes and not any(v is None for v in nodes[child][3])),None)
    program_slots = [] if birth is None else [j for j in range(11)
        if decode_instruction(data[birth[1]][child][3],j)[0]==2]
    with csv_path.open("w",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(("tick","ledger","pc","op","arg","pointer","child"))
        for tick,key,x in native:
            writer.writerow((tick,key,x["pc"],x["op"],x["arg"],x["ptr"],x.get("child","")))
    return dict(steps=len(data), first_node_difference=next((t for t in data if data[t]!=old[t]),None),
                witness=witness,reserved_real_writes=reserved,child_first_full=child_full,
                child_end_filled=sum(v is not None for v in child_end[3]) if child_end else None,
                distinct_native_delivery_addresses=len({addr for _,addr in deliveries}),
                new_native_birth=birth[:5] if birth else None, word_at_birth=word_at_birth,
                regrant_validation=regrant, control_descendant_frames=len(control_frames),
                control_descendant_frames_with_writer=control_writer_frames,
                control_descendant_slots=control_slots, descendant_slots=len(native),
                native_write_slots_at_birth=program_slots, actual_descendant_write_slots=write_activity,
                descendant_soft_writes=soft_writes, descendant_material_writes=material_writes,
                descendant_alloc_slots=alloc_attempts, descendant_alloc_refusals=refusals,
                post_birth_frames_with_room=sum(len(nodes)<capacity for tick,nodes in data.items()
                                                if birth is not None and tick>=birth[1]),
                actual_descendant_halts=[x["tick"] for _,_,x in native if x["op"]==5],
                native_descendant_allocation=[x[:4] for x in events["events"] if x[0]=="ALLOC" and x[2]==child],
                actual_descendant_consumption=[x for x in events["delivery_events"]
                                                if x["kind"]=="advance" and x["pair"][0]==child],
                all_births=[x[:5] for x in births], max_tick_slots=max_slots)


if __name__ == "__main__":
    assert __debug__
    print(json.dumps(verify(Path(sys.argv[1])),sort_keys=True))
