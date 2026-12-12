"""Reconcile READ admission with the replayed matched production arm."""

import csv
import gzip
import json
from collections import Counter
from pathlib import Path
import sys

from run169 import OUT, ReadDeliveryScopePool, assert_restore, checkpoint_delta, load, ns, prepare
from verify_run163 import frames, validate_files
from verify168 import production
from engineering.candidates.u1_effective_source_inheritance import effective_source_address


def verify(destination):
    spec, _, start, fresh, original_end, control, old_events, projection = prepare()
    assert start == load(OUT / "factual_start.json.gz")
    check_count = validate_files(OUT)
    fact = json.loads((OUT / "fact.json").read_text())
    with gzip.open(OUT / "factual_attempts.jsonl.gz", "rt") as file:
        for tick in control:
            assert json.loads(next(file)) == ["attempt", tick]
            assert json.loads(next(file)) == ["done", tick]
        assert not file.read()
    assert fact["identical_rows"] == fact["steps"] == len(control)
    assert fact["exact_end"] == original_end["sha256"] and fact["ledger_families"] == len(old_events)
    cut = load(OUT / "cut.json.gz")
    base = assert_restore(cut, fresh)
    assert ns(base) == control[spec["cut"]]
    migrated = load(OUT / "start.json.gz")
    checkpoint_delta(cut, migrated, ("pool_class", "pool_mro", "profile_record"), (), ("read_scope_pair",))

    def intervention():
        pool = fresh()
        pool.__class__ = ReadDeliveryScopePool
        pool.read_scope_pair = []
        return pool

    arm_start = assert_restore(migrated, intervention)
    terminal = load(OUT / "end.json.gz")
    final = assert_restore(terminal, intervention)
    result = json.loads((OUT / "result.json").read_text())
    states = frames(OUT, spec["cut"] + 1, result["last"])
    assert ns(final) == states[result["last"]]
    assert len(control) + len(states) <= spec["max_steps"]
    events = load(OUT / "events.json.gz")
    for name in events:
        assert json.loads(json.dumps(getattr(final, name)[len(getattr(arm_start, name)):])) == events[name], name

    pair = spec["pair"]
    advances = [x for x in events["delivery_events"] if x["kind"] == "advance" and x["pair"] == pair]
    read = [x for x in advances if x["source"]["op"] == 1]
    if read:
        assert read[0]["tick"] == projection["first_write"]
        assert read[0]["source"]["tick"] == projection["donor_tick"]
    for row in advances:
        assert effective_source_address(dict(writer=pair[0], source=row["source"]), final.trace) is not None
        assert any((x["uid"], x["tick"], x["op"], x["arg"], x["child"], x["ptr"], x["reg"])
                   == (pair[0], row["tick"], 2, 0, pair[1], row["address"], row["source"]["value"])
                   for x in events["trace"])
    first = next((tick for tick, record in states.items() if record != control[tick]), None)
    dependent_grants = [x for x in events["delivery_events"]
                        if x["kind"] == "grant" and x["uid"] == pair[1]]
    missing = [i for i, value in enumerate(final.nodes[pair[1]].mem) if value is None] if pair[1] in final.nodes else None
    witness = [x for x in events["writer_handoff_events"] if x["kind"] == "witness" and x["pair"] == pair]
    supplied = Counter(x["source"]["value"] for x in advances)
    missing_word = []
    for contract in witness:
        for offset, expected in enumerate(contract["word"]):
            address = contract["base"] + offset
            if missing is not None and address in missing:
                missing_word.append(dict(address=address, expected=expected, observed_supply=supplied[expected]))
    with destination.with_suffix(".csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("tick", "source_tick", "source_op", "actual_value", "address"))
        for row in advances:
            source = row["source"]
            writer.writerow((row["tick"], source["tick"], source["op"], source["value"], row["address"]))
    output = dict(
        checks=check_count, total_steps=len(control) + len(states), factual=fact,
        intervention_steps=len(states), first_state_difference=first,
        peak_slots=result["peak_slots"], actual_parent_grant=projection["parent_grant"],
        new_read_advances=len(read), first_read_advance=read[0] if read else None,
        control=production(old_events, control, pair), intervention=production(events, states, pair),
        dependent_grants=dependent_grants, missing_cells=missing, writer_witness=witness,
        successor_real_uses=[x for x in events["delivery_events"]
                             if x["kind"] == "advance" and x["pair"][0] == pair[1]],
        read_source_values=sorted({x["source"]["value"] for x in read}),
        distinct_read_receipts=len({(x["source"]["tick"], x["source"]["pc"], x["source"]["ptr"]) for x in read}),
        supplied_value_counts=dict(supplied), missing_word_obligations=missing_word,
    )
    destination.write_text(json.dumps(output, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    assert __debug__
    verify(Path(sys.argv[1]))
