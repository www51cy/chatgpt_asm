"""Verify actual funded slots, production and preservation against §161 + §165."""

import csv
import json
from collections import Counter
from pathlib import Path
import sys

from run166 import OUT, PREVIOUS, TASK, assert_restore, load, ns, prepare
from verify_run163 import frames, validate_files
from verify165 import material_at_birth


def production(events, states, pair):
    parent, child = pair
    births = [x[:5] for x in events["events"] if x[0] == "BIRTH" and tuple(x[2:4]) == tuple(pair)]
    limit = births[0][1] if births else max(states)
    writes = [x for x in events["trace"]
              if (x["uid"], x["child"], x["op"], x["arg"]) == (parent, child, 2, 0)]
    advances = [x for x in events["delivery_events"]
                if x["kind"] == "advance" and tuple(x["pair"]) == tuple(pair)]
    halts = [x["tick"] for x in events["trace"]
             if (x["uid"], x["child"], x["op"]) == (parent, child, 5) and x["tick"] <= limit]
    resident = [(t, x[3]) for t, row in states.items() for x in row if x[0] == child and t <= limit]
    before_birth = [x for x in writes if x["tick"] <= limit]
    return dict(
        writes=len(before_birth), writes_after_birth=len(writes) - len(before_birth), advances=len(advances),
        distinct_advance_cells=len({x["address"] for x in advances}),
        max_filled=max((sum(v is not None for v in m) for _, m in resident), default=0),
        max_program=max((sum(v is not None for v in m[48:]) for _, m in resident), default=0),
        first_full=next((t for t, m in resident if None not in m), None),
        first_write=before_birth[0]["tick"] if before_birth else None,
        last_write=before_birth[-1]["tick"] if before_birth else None,
        first_halt=halts[0] if halts else None, halts=len(halts), births=births,
    )


def compare(destination):
    initial, start, fresh, control, projection = prepare()
    assert start == load(OUT / "start.json.gz")
    checks = validate_files(OUT)
    end = load(OUT / "end.json.gz")
    pool = assert_restore(end, fresh)
    report = json.loads((OUT / "status.json").read_text())
    states = frames(OUT, 0, report["last"])
    assert report["done"] == len(states) and ns(pool) == states[report["last"]]
    if report["last"] < max(control):
        assert not any(node.live for node in pool.nodes.values())
    original = load(PREVIOUS / "run165" / "events.json.gz")
    events = load(OUT / "events.json.gz")
    offsets = {key: len(rows) for key, rows in vars(initial).items() if isinstance(rows, list)}
    for key, offset in offsets.items():
        assert json.loads(json.dumps(getattr(pool, key)[offset:])) == events[key]
    by_tick = Counter(row["tick"] for name in ("trace", "flow_events") for row in events[name])
    assert max(by_tick.values()) == report["peak"] <= pool.capacity
    assert max(map(len, states.values())) <= pool.capacity
    charge_events = [x for x in events["pending_slot_events"] if x["kind"] == "charge"]
    release_events = [x for x in events["pending_slot_events"] if x["kind"] == "release"]
    first = next((t for t, nodes in states.items() if nodes != control[t]), None)
    if charge_events:
        first_charge = charge_events[0]
        assert (first_charge["tick"], first_charge["pair"], first_charge["address"]) == (
            projection["expected_first_charge"], projection["pair"], projection["first_address"])
        assert first is None or first >= first_charge["tick"]

    by_owner = Counter((row["tick"], row["uid"]) for name in ("trace", "flow_events") for row in events[name])
    charged_pairs = []
    for charge in charge_events:
        parent, child = charge["pair"]
        tick = charge["tick"]
        release = next((x["tick"] for x in release_events if x["pair"] == charge["pair"] and x["tick"] >= tick), None)
        before = states[tick - 1]
        node = next(x for x in before if x[0] == child)
        assert not node[5] and node[1] == parent
        assert any(row["kind"] == "advance" and row["tick"] == tick and row["pair"] == charge["pair"]
                   for row in events["delivery_events"])
        extra = [t for t in range(tick, (report["last"] if release is None else release) + 1)
                 if by_owner[t, parent] > 1]
        assert all(by_owner[t, parent] == 2 for t in extra)
        charged_pairs.append(dict(pair=charge["pair"], first_charge=tick, release=release,
                                  actual_second_slots=len(extra), first_second_slot=extra[0] if extra else None))

    first_pair = projection["pair"]
    birth = [x for x in events["events"] if x[0] == "BIRTH"]
    opening = load(TASK.parent / "production_relation_causality" / "run163/fact/events.json.gz")
    prior_births = [x for x in opening["events"] + original["events"] if x[0] == "BIRTH"]
    common_births = [x for x in prior_births if x in birth]
    assert all(x in common_births for x in prior_births if first is None or x[1] < first)
    current = production(events, states, first_pair)
    reference = production(original, control, first_pair)
    selected_births = [x for x in birth if x[2:4] == first_pair]
    completion_slots = []
    for _, tick, producer, child, _, _ in selected_births:
        seal, = [x for x in events["trace"] if (x["tick"], x["uid"], x["child"], x["op"])
                 == (tick, producer, child, 4)]
        completion_slots.append(seal)
    next_allocations = [x for x in events["events"] if x[0] == "ALLOC" and x[2] == first_pair[1]]
    output = dict(
        steps=len(states), raw_checks=checks, peak_slots=report["peak"], first_state_difference=first,
        charged_pairs=charged_pairs, candidate=current, control=reference,
        first_pair_birth_material=[material_at_birth(x, states, pool) for x in selected_births],
        preserved_baseline_full_births=len(common_births), first_pair_native_seals=completion_slots,
        births=[x[:5] for x in birth], baseline_new_births=[x[:5] for x in original["events"] if x[0] == "BIRTH"],
        new_pair_grants=[x for x in events["delivery_events"] if x["kind"] == "grant" and x["uid"] == first_pair[1]],
        new_pair_successor_uses=[x for x in events["delivery_events"] if x["kind"] == "advance" and x["pair"][0] == first_pair[1]],
        new_pair_successor_allocations=next_allocations,
        new_pair_successor_production=[production(events, states, x[2:4]) for x in next_allocations],
    )
    with destination.with_suffix(".csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("arm", "tick", "producer", "child", "address", "source_tick", "source_value", "stride"))
        for label, rows in (("control", original), ("candidate", events)):
            for row in rows["delivery_events"]:
                if row["kind"] == "advance" and row["pair"] == first_pair:
                    writer.writerow((label, row["tick"], *row["pair"], row["address"],
                                     row["source"]["tick"], row["source"]["value"], row["stride"]))
    destination.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    assert __debug__
    compare(Path(sys.argv[1]))
