"""Measure the zero-edit Han sentence lineage from tick 0.

This is the main-line baseline: ``han_tape()`` with no character edits.  The
audit records every birth, then measures each seal's program coverage,
parent/child drift, final content cells, same-read fanout and continuation.
It is intentionally read-only and does not search for replacements.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256

from asm_core.csv_export import write_bundle
from asm_core.experiments.uid4_guarded_input_tape import ROOT
from asm_core.experiments.uid5_han_joint_program_drift import DriftProbe, HORIZON
from asm_core.experiments.uid5_han_joint_window import han_tape
from asm_core.experiments.uid5_heldout_suffix_screen import PANELS
from asm_core.tests.reproduce_d12 import SEED
from asm_core.tests.reproduce_d12 import coverage

RUN = "zero_edit_han"
EXPECTED_SHA = "3543d1824f4d0926fa28f8981a34f282c541c15cf1526900b2ae903832664ce7"


def pure_sentence_tape():
    sentence = dict(PANELS)["han_phrases"]
    return (sentence * ((HORIZON + len(sentence) - 1) // len(sentence)))[:HORIZON]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pure-sentence", action="store_true",
                        help="Repeat the unedited Han sentence from tick zero.")
    pure = parser.parse_args().pure_sentence
    sentence = dict(PANELS)["han_phrases"]
    tape = pure_sentence_tape() if pure else han_tape()
    run_id = "pure_han_sentence" if pure else RUN
    tape_sha = sha256(tape.encode("utf-8")).hexdigest()
    if not pure:
        assert tape_sha == EXPECTED_SHA

    pool = DriftProbe(tape)
    births = []
    parent_before = []
    parent_after = []
    observed_through = -1
    first_nonzero_program = None
    for tick in range(HORIZON):
        observed_through = tick
        before = {uid: bytes(node.mem[48:]) for uid, node in pool.nodes.items()
                  if node.live and all(value is not None for value in node.mem[48:])}
        start = len(pool.events)
        pool.step(tick)
        if first_nonzero_program is None and any(
                node.live and any(node.mem[48:]) for node in pool.nodes.values()):
            first_nonzero_program = tick
        for event in pool.events[start:]:
            if event[0] != "BIRTH":
                continue
            births.append(event)
            parent_before.append(before.get(event[2]))
            parent_after.append(pool.uid_after.get((tick, event[2])))

    rows = []
    content_rows = []
    program_rows = []
    for index, birth in enumerate(births):
        parent, child, seal = birth[2], birth[3], birth[1]
        child_program = birth[-1]
        cov = coverage(pool, child, parent, seal, child_program)
        before_program = parent_before[index]
        after_program = parent_after[index]
        diff_before = (sum(left != right
                           for left, right in zip(before_program, child_program))
                       if before_program is not None else None)
        diff_after = (sum(left != right
                          for left, right in zip(after_program, child_program))
                      if after_program is not None else None)
        writes = [write for write in pool.copy_writes
                  if write["writer"] == parent and write["recipient"] == child
                  and write["tick"] < seal]
        final = {}
        for write in writes:
            if write["address"] < 48:
                final[write["address"]] = write
        groups = Counter((write.get("source_tick"), write.get("source_address"))
                         for write in final.values()
                         if write.get("source_op") == 1)
        max_fanout = max(groups.values(), default=0)
        joint_addresses = sorted(
            address for address, write in final.items()
            if groups.get((write.get("source_tick"), write.get("source_address")), 0) >= 2)
        allocations = [event for event in pool.events
                       if event[0] == "ALLOC" and event[2] == child and event[1] > seal]
        child_births = [event for event in births if event[2] == child and event[1] > seal]
        missing = []
        if cov != 44:
            missing.append("coverage")
        if diff_before != 0:
            missing.append("program_diff")
        if max_fanout < 2:
            missing.append("same_read_joint")
        rows.append(dict(
            run_id=run_id if pure else f"{RUN}:{parent}->{child}@{seal}",
            parent=parent, child=child,
            seal=seal, coverage=cov, program_diff_before=diff_before,
            program_diff_after=diff_after,
            program_equal_before=(diff_before == 0 if diff_before is not None else None),
            program_equal_after=(diff_after == 0 if diff_after is not None else None),
            content_cells=len(final), content_groups=len(groups),
            max_same_read_fanout=max_fanout, joint=max_fanout >= 2,
            joint_addresses="|".join(map(str, joint_addresses)),
            child_allocations=len(allocations), child_births=len(child_births),
            child_birth_tick=child_births[0][1] if child_births else None,
            missing="|".join(missing), status="observed",
            observed_through=observed_through))
        if pure:
            rows[-1].update(tick=seal, uid=child, generation=birth[4])
        for address, write in sorted(final.items()):
            key = (write.get("source_tick"), write.get("source_address"))
            content_rows.append(dict(
                run_id=rows[-1]["run_id"], tick=write["tick"],
                uid=child, parent=parent, child=child, seal=seal, address=address,
                value=write.get("write_value"), source_tick=write.get("source_tick"),
                source_op=write.get("source_op"),
                source_address=write.get("source_address"), fanout=groups.get(key, 0)))
        for address in range(48, 92):
            parent_value = (before_program[address - 48]
                            if before_program is not None else None)
            child_value = child_program[address - 48]
            program_rows.append(dict(
                run_id=rows[-1]["run_id"], tick=seal, uid=child,
                parent=parent, child=child, address=address,
                parent_value=parent_value, child_value=child_value,
                equal=parent_value == child_value))

    if pure:
        allocated = [event for event in pool.events if event[0] == "ALLOC"]
        destinations = defaultdict(set)
        for write in pool.copy_writes:
            destinations[write["recipient"]].add(write["address"])
        birth_ticks = {event[3]: event[1] for event in births}
        allocation_rows = [
            dict(run_id=run_id, tick=tick, uid=child, parent=parent,
                 distinct_written=len(destinations[child]), seal=birth_ticks.get(child))
            for _, tick, parent, child in allocated
        ]
        jointly_sealed = {row["child"] for row in rows if not row["missing"]
                          and row["program_equal_after"]}
        profile = dict(run_id=run_id, tape_sha=tape_sha, sentence=sentence, seed=SEED,
                       capacity=pool.capacity, ttl=pool.ttl, budget=HORIZON, input_law="widened",
                       observed_through=observed_through, first_nonzero_program=first_nonzero_program,
                       first_allocation=allocated[0][1] if allocated else None,
                       max_child_fill=max(map(len, destinations.values()), default=0),
                       first_copy=min((check["tick"] for check in pool.copy_checks
                                       if check["actual_read"]), default=None),
                       births=len(rows), first_birth=births[0][1] if births else None,
                       max_generation=max((row["generation"] for row in rows), default=0),
                       coverage44=sum(row["coverage"] == 44 for row in rows),
                       equal_program=sum(row["program_equal_before"] and row["program_equal_after"]
                                         for row in rows),
                       joint_seals=len(jointly_sealed),
                       accepted=any(row["parent"] in jointly_sealed and row["child"] in jointly_sealed
                                    for row in rows))
        tables = {"births": rows, "content": content_rows, "program": program_rows,
                  "allocations": allocation_rows}
        write_bundle(ROOT, dict(runs=[profile], tables={
            name: dict(columns=list(data[0]) if data else ["run_id", "tick", "uid"], rows=data)
            for name, data in tables.items()}), prefix="uid5_han_pure_sentence_")
        return

    by_pair = {(row["parent"], row["child"]): row for row in rows}
    assert by_pair[(0, 1)]["seal"] == 2245
    assert by_pair[(1, 2)]["seal"] == 3339
    assert by_pair[(1, 3)]["seal"] == 15170
    assert by_pair[(3, 4)]["seal"] == 52530
    assert by_pair[(4, 5)]["seal"] == 64287
    assert by_pair[(5, 6)]["seal"] == 70462
    assert by_pair[(6, 7)]["seal"] == 76450
    assert by_pair[(7, 8)]["seal"] == 84046
    assert by_pair[(8, 9)]["seal"] == 87867

    write_bundle(ROOT, dict(runs=rows, tables={
        "content": dict(columns=list(content_rows[0]), rows=content_rows),
        "program": dict(columns=list(program_rows[0]), rows=program_rows),
    }), prefix="uid5_han_zero_edit_baseline_")


if __name__ == "__main__":
    main()
