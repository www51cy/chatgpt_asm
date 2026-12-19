"""Verify the step-level isolation arm: same extra slot, no relation gate."""

import csv
import json
from collections import Counter
from pathlib import Path
import sys

from run168 import OUT, PREVIOUS, TASK, assert_restore, load, ns, prepare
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
        writes=len(before_birth), writes_after_birth=len(writes) - len(before_birth),
        advances=len(advances), distinct_advance_cells=len({x["address"] for x in advances}),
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
    events = load(OUT / "events.json.gz")
    offsets = {key: len(rows) for key, rows in vars(initial).items() if isinstance(rows, list)}
    for key, offset in offsets.items():
        assert json.loads(json.dumps(getattr(pool, key)[offset:])) == events[key]

    by_tick = Counter(row["tick"] for name in ("trace", "flow_events") for row in events[name])
    assert max(by_tick.values()) == report["peak"] <= pool.capacity
    assert max(map(len, states.values())) <= pool.capacity

    first = next((t for t, nodes in states.items() if nodes != control[t]), None)
    charge_events = [x for x in events["pending_slot_events"] if x["kind"] == "charge"]
    release_events = [x for x in events["pending_slot_events"] if x["kind"] == "release"]
    by_owner = Counter((row["tick"], row["uid"]) for name in ("trace", "flow_events") for row in events[name])
    charged_pairs = []
    for charge in charge_events:
        parent, child = charge["pair"]
        tick = charge["tick"]
        release = next((x["tick"] for x in release_events if x["pair"] == charge["pair"] and x["tick"] >= tick), None)
        node = next(x for x in states[tick] if x[0] == child)
        assert not node[5] and node[1] == parent
        extra = [t for t in range(tick, (report["last"] if release is None else release) + 1)
                 if by_owner[t, parent] > 1]
        assert all(by_owner[t, parent] == 2 for t in extra)
        charged_pairs.append(dict(pair=charge["pair"], first_charge=tick, release=release,
                                  trigger=charge.get("trigger"),
                                  actual_second_slots=len(extra), first_second_slot=extra[0] if extra else None,
                                  second_slots_before_33259=[t for t in extra if t < 33259]))

    pair = [10, 12]
    birth = [x for x in events["events"] if x[0] == "BIRTH"]
    selected = [x for x in birth if x[2:4] == pair]
    current = production(events, states, pair)
    next_allocations = [x for x in events["events"] if x[0] == "ALLOC" and x[2] == pair[1]]
    output = dict(
        steps=len(states), raw_checks=checks, peak_slots=report["peak"],
        first_state_difference=first,
        charged_pairs=charged_pairs, candidate=current,
        first_pair_birth_material=[material_at_birth(x, states, pool) for x in selected],
        births=[x[:5] for x in birth],
        new_pair_grants=[x for x in events["delivery_events"] if x["kind"] == "grant" and x["uid"] == pair[1]],
        new_pair_successor_uses=[x for x in events["delivery_events"] if x["kind"] == "advance" and x["pair"][0] == pair[1]],
        new_pair_successor_allocations=next_allocations,
        new_pair_successor_production=[production(events, states, x[2:4]) for x in next_allocations],
    )
    # The isolation only counts if the intervention actually fired and changed
    # the trajectory: charge at the first pending-child step, extra slots before
    # 33,259, and a state history differing from §166.
    previous = TASK.parent / "pending_slot_reuse"
    ref_states = frames(previous / "run166", 0, report["last"])
    ref_events = load(previous / "run166" / "events.json.gz")
    adv_ref = [(x["tick"], tuple(x["pair"]), x["address"], x["target"])
               for x in ref_events["delivery_events"] if x["kind"] == "advance"]
    adv_cur = [(x["tick"], tuple(x["pair"]), x["address"], x["target"])
               for x in events["delivery_events"] if x["kind"] == "advance"]
    inert = states == ref_states and adv_ref == adv_cur
    fired = (charged_pairs and charged_pairs[0]["first_charge"] == 33255
             and charged_pairs[0]["trigger"] == "pending_child_step"
             and bool(charged_pairs[0]["second_slots_before_33259"])
             and first is not None and first <= 33256)
    output["inert_vs_166"] = inert
    output["intervention_fired"] = fired
    if inert:
        output["relation_gate_necessary"] = None
        output["decision"] = "INERT_NOT_IDENTIFIABLE"
    elif not fired:
        output["relation_gate_necessary"] = None
        output["decision"] = "ARM_INVALID"
    else:
        complete = bool(selected) and bool(output["first_pair_birth_material"]) and \
            all(x["program_source_backed"] == 44 for x in output["first_pair_birth_material"])
        output["relation_gate_necessary"] = not complete
        output["decision"] = ("EXTRA_SLOT_SUFFICES" if complete else "RELATION_GATE_REQUIRED")
    with destination.with_suffix(".csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("tick", "producer", "child", "address", "source_tick", "source_value", "stride"))
        for row in events["delivery_events"]:
            if row["kind"] == "advance" and row["pair"] == pair:
                writer.writerow((row["tick"], *row["pair"], row["address"],
                                 row["source"]["tick"], row["source"]["value"], row["stride"]))
    destination.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    assert __debug__
    compare(Path(sys.argv[1]))
