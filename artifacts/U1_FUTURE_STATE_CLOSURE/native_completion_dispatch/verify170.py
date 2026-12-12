"""Verify the comparison from raw ledgers and checkpoints without new ticks."""

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
import sys

from engineering.candidates.u1_effective_source_inheritance import effective_source_address
from run170 import OUT, assert_restore, load, ns, prepare
from verify_run163 import frames, summarize, validate_files
from verify168 import production
from verify165 import material_at_birth


def verify(destination):
    spec, control, old_events, projection, start, initial, fresh = prepare()
    assert start == load(OUT / "start.json.gz")
    assert json.loads((OUT / "preflight.json").read_text()) == json.loads(json.dumps(projection))
    checks = validate_files(OUT)
    final = assert_restore(load(OUT / "end.json.gz"), fresh)
    status = json.loads((OUT / "status.json").read_text())
    states = frames(OUT, spec["cut"] + 1, status["last"])
    assert len(states) == status["done"] <= spec["max_steps"]
    assert final._next_tick == status["last"] + 1 and ns(final) == states[status["last"]]
    if status["last"] < spec["end"]:
        assert not any(node.live for node in final.nodes.values())
    events = load(OUT / "events.json.gz")
    offsets = {key: len(rows) for key, rows in vars(initial).items() if isinstance(rows, list)}
    assert set(events) == set(offsets)
    for key, offset in offsets.items():
        assert json.loads(json.dumps(getattr(final, key)[offset:])) == events[key], key

    slots = Counter(row["tick"] for key in ("trace", "flow_events") for row in events[key])
    assert max(slots.values()) == status["peak_slots"] <= final.capacity
    assert max(map(len, states.values())) <= final.capacity
    dispatch = events["completion_dispatch_events"]
    first = dispatch[0]["tick"] if dispatch else None
    prefix = [tick for tick in states if first is None or tick < first]
    assert all(states[tick] == control[tick] for tick in prefix)
    for key in old_events:
        if all(isinstance(row, dict) and "tick" in row for row in old_events[key] + events[key]):
            assert [r for r in old_events[key] if r["tick"] in prefix] == [
                r for r in events[key] if r["tick"] in prefix], key

    pair = spec["pair"]
    uid, child = pair
    by_slot = defaultdict(list)
    for row in events["trace"]:
        by_slot[row["uid"], row["tick"]].append(row)
    resolved = []
    for command in dispatch:
        assert command["pair"] == pair and command["pc"] != command["before_pc"]
        tick = command["tick"]
        op = command.get("op", 2 if command["action"] == "write" else 4)
        hit = next((r for r in by_slot[uid, tick] if (r["op"], r["pc"]) == (op, command["pc"])), None)
        resolved.append(dict(**command, native_slot=hit))
    advances = [e for e in events["delivery_events"] if e["kind"] == "advance" and e["pair"] == pair]
    last_writes = {}
    with destination.with_suffix(".csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("tick", "source_tick", "source_op", "source_address", "value", "destination", "write_pc"))
        for advance in advances:
            source = advance["source"]
            address = effective_source_address(dict(writer=uid, source=source), final.trace)
            assert address is not None
            write, = [r for r in by_slot[uid, advance["tick"]]
                      if (r["op"], r["arg"], r["child"], r["ptr"], r["reg"]) ==
                      (2, 0, child, advance["address"], source["value"])]
            writer.writerow((advance["tick"], source["tick"], source["op"], address,
                             source["value"], advance["address"], write["pc"]))
            last_writes[advance["address"]] = dict(tick=advance["tick"], source=source,
                                                   address=address, pc=write["pc"])
    obligations = []
    for address, expected in projection["first"]["obligations"]:
        write = last_writes.get(address)
        if write:
            assert write["source"]["value"] == expected
        obligations.append(dict(address=address, expected=expected, real_delivery=write))
    births = [row for row in events["events"] if row[0] == "BIRTH" and row[2:4] == pair]
    for birth in births:
        assert any((row["op"], row["child"]) == (4, child) for row in by_slot[uid, birth[1]])
    lifecycle = summarize(events, tuple(pair), spec["cut"] + 1)
    onward = [r for r in events["events"] if r[0] == "ALLOC" and r[2] == child]
    output = dict(
        steps=len(states), raw_checks=checks, peak_slots=status["peak_slots"],
        identical_prefix=len(prefix), first_dispatch=first,
        first_state_difference=next((tick for tick in states if states[tick] != control[tick]), None),
        control=production(old_events, control, pair), intervention=production(events, states, pair),
        dispatch=resolved, last_obligations=obligations, lifecycle=lifecycle,
        birth_material=[material_at_birth(birth, states, final) for birth in births],
        new_allocations=onward, onward_production=[production(events, states, row[2:4]) for row in onward],
        trit_counts=dict(Counter(e["source"]["value"] for e in advances)),
    )
    destination.write_text(json.dumps(output, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    assert __debug__
    verify(Path(sys.argv[1]))
