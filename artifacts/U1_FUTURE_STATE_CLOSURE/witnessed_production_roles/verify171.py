"""Reconcile conserved slots, witnessed roles and later native consumption."""

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
import sys

from asm_core._bootstrap.isa import decode_instruction
from engineering.candidates.u1_effective_source_inheritance import effective_source_address
from run171 import OUT, assert_restore, load, ns, prepare
from verify_run163 import frames, summarize, validate_files
from verify168 import production
from verify165 import material_at_birth


def verify(destination):
    spec, control, old, projection, start, opening, fresh = prepare()
    assert start == load(OUT / "start.json.gz")
    assert json.loads((OUT / "preflight.json").read_text()) == json.loads(json.dumps(projection))
    checks = validate_files(OUT)
    final = assert_restore(load(OUT / "end.json.gz"), fresh)
    status = json.loads((OUT / "status.json").read_text())
    states = frames(OUT, 0, status["last"])
    assert len(states) == status["done"] <= spec["max_steps"]
    assert final._next_tick == status["last"] + 1 and ns(final) == states[status["last"]]
    if status["last"] < spec["end"]:
        assert not any(node.live for node in final.nodes.values())
    events = load(OUT / "events.json.gz")
    offsets = {key: len(rows) for key, rows in vars(opening).items() if isinstance(rows, list)}
    assert set(events) == set(offsets)
    for key, offset in offsets.items():
        assert json.loads(json.dumps(getattr(final, key)[offset:])) == events[key], key
    counts = Counter(r["tick"] for key in ("trace", "flow_events") for r in events[key])
    assert max(counts.values()) == status["peak_slots"] <= final.capacity
    assert max(map(len, states.values())) <= final.capacity

    role_events = events["production_role_events"]
    first = role_events[0]["tick"] if role_events else len(states)
    assert all(states[t] == control[t] for t in range(first))
    by_slot = defaultdict(list)
    for row in events["trace"]:
        by_slot[row["uid"], row["tick"]].append(row)
    births = [row for row in events["events"] if row[0] == "BIRTH"]
    old_births = [row for row in old["events"] if row[0] == "BIRTH"]
    advances = defaultdict(list)
    for row in events["delivery_events"]:
        if row["kind"] == "advance":
            advances[tuple(row["pair"])].append(row)

    compiled = []
    with destination.with_suffix(".csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("parent", "child", "tick", "source_tick", "source_op", "source_address",
                         "value", "destination", "reserved"))
        for contract in (r for r in role_events if r["kind"] == "contract"):
            uid, child = pair = tuple(contract["pair"])
            for role, op in (("allocate", 0), ("read", 1), ("write", 2), ("seal", 4)):
                tick, pc = contract["roles"][role]
                assert any((r["op"], r["pc"]) == (op, pc) for r in by_slot[uid, tick])
                if role == "allocate":
                    assert ["ALLOC", tick, uid, child] in events["events"]
            handoff = {}
            reserved = dict(contract["cells"])
            for write in advances[pair]:
                source = write["source"]
                address = effective_source_address(dict(writer=uid, source=source), final.trace)
                assert address is not None
                assert any((r["op"], r["arg"], r["child"], r["ptr"], r["reg"]) ==
                           (2, 0, child, write["address"], source["value"])
                           for r in by_slot[uid, write["tick"]])
                in_contract = write["address"] in reserved
                writer.writerow((uid, child, write["tick"], source["tick"], source["op"], address,
                                 source["value"], write["address"], int(in_contract)))
                if in_contract:
                    assert reserved[write["address"]] == source["value"]
                    handoff[write["address"]] = [write["tick"], address, source["value"]]
            redirections = [r for r in role_events if r["kind"] == "redirect" and r["pair"] == list(pair)]
            actual_redirects = 0
            for row in redirections:
                ops = (1, 6) if row["action"] == "read" else (2,)
                actual_redirects += any(r["pc"] == row["pc"] and r["op"] in ops
                                        for r in by_slot[uid, row["tick"]])
            born = next((b for b in births if tuple(b[2:4]) == pair), None)
            successor = {}
            if born:
                program = [0] * 48 + born[5]
                allocation_attempts = [r["tick"] for r in events["trace"]
                                       if r["uid"] == child and r["op"] == 0 and r["tick"] > born[1]]
                allocations = [r for r in events["events"] if r[0] == "ALLOC" and r[2] == child]
                onward = [summarize(events, tuple(r[2:4]), r[1]) for r in allocations]
                successor = dict(roles={role: decode_instruction(program, pc)[0]
                                        for role, (_, pc) in contract["roles"].items()},
                                 birth_roles_matched=sum(program[cell] == val for cell, val in reserved.items()),
                                 birth_material=material_at_birth(born, states, final),
                                 allocation_attempts=allocation_attempts,
                                 allocation_refusals=[r["tick"] for r in events["refusal_events"]
                                                      if r["uid"] == child and r["tick"] > born[1]],
                                 free_end_states=sum(len(rows) < final.capacity and any(
                                     r[0] == child and r[5] and not r[10] and not r[11] for r in rows
                                 ) for t, rows in states.items() if t >= born[1]),
                                 onward=onward)
            compiled.append(dict(contract=contract, reserved_writes=handoff,
                                 redirect_attempts=len(redirections), actual_redirects=actual_redirects,
                                 production=production(events, states, pair),
                                 lifecycle=summarize(events, pair, contract["roles"]["allocate"][0]),
                                 successor=successor))
    output = dict(steps=len(states), raw_checks=checks, peak_slots=max(counts.values()),
                  first_role_event=first if role_events else None, identical_prefix=first,
                  first_state_difference=next((t for t in states if states[t] != control[t]), None),
                  previous_births_preserved=all(row in births for row in old_births),
                  births=[r[:5] for r in births], baseline_births=[r[:5] for r in old_births],
                  fixture=projection, contracts=compiled)
    destination.write_text(json.dumps(output, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    assert __debug__
    verify(Path(sys.argv[1]))
