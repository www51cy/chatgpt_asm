"""Reconcile the reciprocal-use calculation and its earliest native consumer."""

import csv
import json
from collections import Counter
from pathlib import Path
import sys

from asm_core.state import flat, unpack
from run164 import OUT, assert_restore, load, prepare
from verify_run163 import frames, validate_files
from engineering.candidates.u1_effective_source_inheritance import effective_source_address


def select(rows, uid):
    return next(row for row in rows if row[0] == uid)


def programs(rows, uid):
    return select(rows, uid)[3][48:]


def changed_cells(a, b):
    return [[i, x, y] for i, (x, y) in enumerate(zip(a, b, strict=True)) if x != y]


def verify(destination):
    baseline, initial, start, fresh, projection = prepare()
    checksum_count = validate_files(OUT)
    end_tick = max(baseline["states"])
    states = frames(OUT, 0, end_tick)
    terminal = load(OUT / "end.json.gz")
    assert load(OUT / "start.json.gz") == start
    pool = assert_restore(terminal, fresh)
    events = load(OUT / "events.json.gz")
    comparison = baseline["events"]
    slots = [slot for ledger in ("trace", "flow_events") for slot in events[ledger]]
    max_slots = max(Counter(slot["tick"] for slot in slots).values())
    occupancy = max(map(len, states.values()))
    assert max_slots <= initial.capacity and occupancy <= initial.capacity
    baseline_births = [x for x in comparison["events"] if x[0] == "BIRTH"]
    births = [x for x in events["events"] if x[0] == "BIRTH"]
    first = next((t for t, row in states.items() if row != baseline["states"][t]), None)
    returns = events["reciprocal_events"]
    high_level = {name: [x for x in events["events"] if x[0] == name] for name in ("ALLOC", "RECLAIM", "BIRTH")}
    original = {name: [x for x in comparison["events"] if x[0] == name] for name in high_level}
    result = dict(steps=len(states), raw_checks=checksum_count, first_difference=first,
                  peak_slots=max_slots, peak_residents=occupancy,
                  baseline_births=[x[:5] for x in baseline_births], births=[x[:5] for x in births],
                  common_complete_births=sum(a == b for a, b in zip(baseline_births, births)),
                  actual_returns=returns, original_lifecycle_preserved=(high_level == original))
    timeline = []
    if returns:
        receipt = returns[0]
        assert receipt == projection["expected_return"]
        tick, sender, producer, address = (receipt[key] for key in ("tick", "sender", "producer", "target"))
        assert first == tick
        a, b = baseline["states"][tick], states[tick]
        assert [x[0] for x in a] == [x[0] for x in b]
        assert all(x == y for x, y in zip(a, b, strict=True) if x[0] != producer)
        before, after = select(a, producer), select(b, producer)
        assert before[:3] == after[:3] and before[4:] == after[4:]
        assert changed_cells(before[3], after[3]) == [[address, receipt["before"], receipt["after"]]]
        native_write, = [x for x in events["trace"] if x["uid"] == sender and x["tick"] == tick
                         and (x["pc"], x["op"], x["arg"], x["child"])
                         == (receipt["writer_pc"], 2, 0, -1)]
        assert any(row["uid"] == sender and row["tick"] == tick and row["pc"] == native_write["pc"]
                   for row in events["soft_events"])
        reader, = [x for x in events["trace"] if x["uid"] == sender and x["tick"] == receipt["source_tick"]
                   and x["op"] in (1, 6)]
        source = dict(tick=reader["tick"], op=reader["op"], pc=reader["pc"], ptr=reader["ptr"])
        assert effective_source_address(dict(writer=sender, source=source), events["trace"]) == receipt["source_address"]
        assert native_write["reg"] == receipt["value"]

        step = tick + 1
        ref = select(baseline["states"][step], producer)[3][:48]
        now = select(states[step], producer)[3][:48]
        tape_char = pool.input_tape[step]
        predicted = list(flat(pool.step_fn(unpack(after[3][:48]), tape_char)))
        control = list(flat(initial.step_fn(unpack(before[3][:48]), tape_char)))
        assert now == predicted and ref == control
        effect = changed_cells(ref, now)
        assert effect == projection["predicted_next_state_changes"]
        for t in (tick, step):
            old = select(baseline["states"][t], producer)[3]
            new = select(states[t], producer)[3]
            timeline += [(t, producer, *diff) for diff in changed_cells(old, new)]
        producer_gates = [x for x in events["generic_writes"] if x["uid"] == producer and x["tick"] > tick]
        baseline_gates = [x for x in comparison["generic_writes"] if x["uid"] == producer and x["tick"] > tick]
        new_slots = [x for x in slots if x["uid"] == producer and x["tick"] > tick]
        next_allocations = [x for x in events["events"] if x[0] == "ALLOC" and x[1] > tick]
        result.update(
            receipt_source_slot=reader, native_law_effect=effect, native_law_effect_tick=step,
            actual_step_function=terminal["payload"]["step_fn_id"],
            producer_gates=producer_gates, control_producer_gates=baseline_gates,
            producer_new_slots=new_slots, new_allocations_after_return=next_allocations,
            producer_first_program_difference=next(
                (t for t in range(tick, end_tick + 1)
                 if programs(states[t], producer) != programs(baseline["states"][t], producer)), None),
            subsequent_ordinary_relation_advances=[x for x in events["delivery_events"]
                                                  if x["kind"] == "advance" and x["tick"] > tick],
        )
    with destination.with_suffix(".csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("tick", "uid", "address", "control", "candidate"))
        writer.writerows(timeline)
    destination.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    assert __debug__
    verify(Path(sys.argv[1]))
