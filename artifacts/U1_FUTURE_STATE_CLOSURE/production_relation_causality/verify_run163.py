"""Reconcile the archived §163 run without executing machine steps."""

import csv
import gzip
import json
from collections import Counter
from math import gcd
from pathlib import Path
import sys

from run163 import END, OUT, H, assert_restore, checkpoint_delta, load, preflight
from run163 import WriterConsumptionOffPool
from asm_core._bootstrap.isa import PROGRAM_BASE, decode_instruction
from engineering.candidates.u1_effective_source_inheritance import effective_source_address


def validate_files(directory):
    checked = 0
    for line in (directory / "SHA256SUMS").read_text().splitlines():
        sha, name = line.split()
        path = directory / name
        data = path.read_bytes() if path.exists() else gzip.decompress(
            path.with_name(path.name + ".gz").read_bytes()
        )
        assert H(data) == sha, path
        checked += 1
    return checked


def frames(directory, begin, end):
    with gzip.open(directory / "states.jsonl.gz", "rt") as source:
        states = dict(map(json.loads, source))
    assert list(states) == list(range(begin, end + 1))
    with gzip.open(directory / "attempts.jsonl.gz", "rt") as source:
        for tick in states:
            assert json.loads(next(source)) == ["attempt", tick]
            assert json.loads(next(source)) == ["done", tick]
        assert not source.read()
    return states


def events_for_pair(events, name, pair, kind):
    return [row for row in events[name] if row["kind"] == kind and tuple(row["pair"]) == pair]


def summarize(events, pair, first_tick):
    child = pair[1]
    writes = [row for row in events["trace"]
              if row["tick"] >= first_tick and (row["uid"], row["child"]) == pair
              and (row["op"], row["arg"] % 2) == (2, 0)]
    births = [row[:5] for row in events["events"] if row[0] == "BIRTH" and tuple(row[2:4]) == pair]
    grant = [row for row in events["delivery_events"]
             if row["kind"] == "grant" and (row["producer"], row["uid"]) == pair]
    assert len(births) <= 1 and len(grant) <= 1
    if grant:
        entry, = grant
        birth, = births
        assert entry["tick"] == birth[1]
    successors = [row for row in events["delivery_events"]
                  if row["kind"] == "advance" and row["pair"][0] == child]
    advances = events_for_pair(events, "delivery_events", pair, "advance")
    assert all(any((w["tick"], w["ptr"], w["reg"]) == (a["tick"], a["address"], a["source"]["value"])
                   for w in writes) for a in advances)
    checks = [row for row in events["copy_checks"]
              if (row["writer"], row["recipient"]) == pair and row["tick"] >= first_tick]
    eligible = []
    if grant and grant[0]["origin"] == "final_cross_program_relation":
        final = {x["ptr"]: x for x in checks if x["tick"] <= birth[1]}
        for destination, receipt in final.items():
            source = effective_source_address(receipt, events["trace"])
            if source is not None and gcd((destination - source) % 92, 92) == 1:
                eligible.append((receipt["tick"], destination, source))
        assert max(eligible) == (entry["relation_tick"], entry["destination"], entry["source"])
        assert entry["stride"] == (entry["destination"] - entry["source"]) % 92
    descendant_slots = [row for ledger in ("trace", "flow_events") for row in events[ledger]
                        if births and row["uid"] == child and row["tick"] > birth[1]]
    return {
        "allocation_ticks": [row[1] for row in events["events"]
                             if row[0] == "ALLOC" and tuple(row[2:4]) == pair],
        "target_writes": len(writes),
        "distinct_written_addresses": len({row["ptr"] for row in writes}),
        "advances": len(advances),
        "births": births,
        "successor_grant": grant,
        "eligible_last_program_writes": len(eligible),
        "successor_slots": len(descendant_slots),
        "successor_write_expressions": sorted(row["tick"] for row in descendant_slots
                                               if row["op"] == 2 and row["arg"] % 2 == 0),
        "successor_halting_ticks": sorted(row["tick"] for row in descendant_slots if row["op"] == 5),
        "successor_relation_uses": len(successors),
        "successor_allocations": [row[:4] for row in events["events"]
                                  if row[0] == "ALLOC" and row[2] == child],
        "effective_source_checks": len({row["ptr"] for row in checks
                                        if effective_source_address(row, events["trace"]) is not None}),
    }


def main(destination):
    ctx = preflight()
    spec, fresh, pair = ctx["spec"], ctx["fresh"], ctx["pair"]
    fact = OUT / "fact"
    candidate = json.loads((OUT / "result.json").read_text())
    factual_states = frames(fact, 0, END)
    factual_events = load(fact / "events.json.gz")
    assert factual_states == ctx["states"] and factual_events == ctx["events"]
    factual_end = load(fact / "end.json.gz")
    assert factual_end == ctx["terminal"]
    assert_restore(factual_end, fresh)
    checks = validate_files(fact)
    output = {"factual": summarize(factual_events, pair, spec["stride_cut"] + 1)}
    total = END + 1
    for reported in candidate:
        mode = reported["mode"]
        directory = OUT / mode
        checks += validate_files(directory)
        cut = reported["cut"]
        done = reported["done"]
        total += done
        states = frames(directory, cut + 1, cut + done)
        events = load(directory / "events.json.gz")
        preimage = load(directory / "preimage.json.gz")
        assert preimage == load(fact / f"cut{cut}.json.gz")
        original = assert_restore(preimage, fresh)
        assert original._next_tick == cut + 1
        start = load(directory / "start.json.gz")
        if mode == "stride_off":
            checkpoint_delta(preimage, start, (), ("delivery_stride",))
            make = fresh
        else:
            assert mode == "writer_use_off"
            checkpoint_delta(preimage, start, ("pool_class", "pool_mro", "profile_record"), (),
                             ("scope_ablation", "scope_ablation_events"))
            make = lambda: fresh(WriterConsumptionOffPool)
        assert_restore(start, make)
        terminal = load(directory / "end.json.gz")
        stopped = assert_restore(terminal, make)
        assert stopped._next_tick == cut + done + 1
        peak = max(Counter(row["tick"] for key in ("trace", "flow_events")
                           for row in events[key]).values(), default=0)
        assert peak == reported["max_slots"] and peak <= original.capacity
        assert max(map(len, states.values()), default=0) <= original.capacity
        first = next((tick for tick, record in states.items() if record != factual_states[tick]), None)
        assert first == reported["first_node_difference"]
        result = summarize(events, pair, cut + 1)
        result["effective_source_checks_in_observed_span"] = result.pop("effective_source_checks")
        if mode == "writer_use_off":
            assert reported["scope_suppression_hits"] > 0
            assert reported["first_hit"]["tick"] == first
            old_writes = events_for_pair(factual_events, "delivery_events", pair, "advance")
            same_seed = [row for row in old_writes if row["tick"] <= cut]
            assert len(same_seed) == 1
            alternative = same_seed + events_for_pair(events, "delivery_events", pair, "advance")
            paired = list(zip(old_writes, alternative, strict=True))
            rows = []
            for old, new in paired:
                assert (old["tick"], old["source"]) == (new["tick"], new["source"])
                rows.append((old["tick"], old["source"]["tick"], old["source"]["value"],
                             old["address"], new["address"], int(old["tick"] <= cut)))
            with destination.with_suffix(".csv").open("w", newline="") as stream:
                csv_writer = csv.writer(stream, lineterminator="\n")
                csv_writer.writerow(("write_tick", "source_tick", "value", "factual_address",
                                     "writer_off_address", "before_intervention"))
                csv_writer.writerows(rows)
            child = pair[1]
            pc = ctx["witness"]["writer_pc"]
            word_start = PROGRAM_BASE + 4 * pc
            birth_tick = result["births"][0][1]
            factual_tick = output["factual"]["births"][0][1]
            fact_memory = next(row[3] for row in factual_states[factual_tick] if row[0] == child)
            alt_memory = next(row[3] for row in states[birth_tick] if row[0] == child)
            result.update(shared_supply_receipts=len(paired),
                          equal_destinations=sum(row[3] == row[4] for row in rows),
                          equal_birth_cells=sum(x == y for x, y in zip(fact_memory, alt_memory, strict=True)),
                          factual_writer_word=fact_memory[word_start:word_start + 4],
                          alternative_writer_word=alt_memory[word_start:word_start + 4],
                          factual_writer_decode=decode_instruction(fact_memory, pc),
                          alternative_writer_decode=decode_instruction(alt_memory, pc))
        result.update(done=done, cut=cut, first_node_difference=first, peak_slots=peak,
                      occupancy=max(map(len, states.values()), default=0),
                      max_filled=reported["max_filled"], max_program=reported["max_program"],
                      suppression_hits=reported["scope_suppression_hits"],
                      first_hit=reported["first_hit"])
        output[mode] = result
    assert total <= spec["max_steps"]
    root_checks = validate_files(OUT)
    assert root_checks == checks + 2
    output.update(raw_checksum_entries=root_checks, total_completed_ticks=total)
    destination.write_text(json.dumps(output, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    assert __debug__
    main(Path(sys.argv[1]))
