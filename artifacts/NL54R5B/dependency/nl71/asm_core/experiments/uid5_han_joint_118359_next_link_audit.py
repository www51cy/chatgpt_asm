"""Measure the next seal on the quiet-118359 joint branch.

The branch already has UID9->UID10 at 120351 with 44/44 provenance, program
diff 0 and same-read fanout 3.  This audit follows the next link
UID10->UID11 at 123196 and, if it appears inside the horizon, the link
UID11->UID12.  For each observed seal it records coverage, parent/child
program drift, final content cells, same-read fanout and continuation.
"""
from collections import Counter
from hashlib import sha256

from asm_core.csv_export import write_bundle
from asm_core.experiments.uid4_guarded_input_tape import ROOT
from asm_core.experiments.uid5_han_joint_program_drift import DriftProbe, HORIZON
from asm_core.experiments.uid9_han_second_seal_audit import build_tape
from asm_core.tests.reproduce_d12 import coverage

RUN = "joint_118359_next_link"
PULSE = 118359
JOINT_CHAR = "Ͻ"
EXPECTED_SHA = "073d9e73331e92d323932ce6261822ed9770e04011fbf2fb741b70195e0fe503"
PAIRS = ((7, 9), (9, 10), (10, 11), (11, 12))


def main():
    tape = list(build_tape())
    tape[PULSE] = JOINT_CHAR
    tape = "".join(tape)
    tape_sha = sha256(tape.encode("utf-8")).hexdigest()
    assert tape_sha == EXPECTED_SHA

    pool = DriftProbe(tape)
    births = {}
    parent_before = {}
    parent_after = {}
    observed_through = -1
    for tick in range(HORIZON):
        observed_through = tick
        before = {uid: bytes(node.mem[48:]) for uid, node in pool.nodes.items()
                  if node.live and all(value is not None for value in node.mem[48:])}
        start = len(pool.events)
        pool.step(tick)
        for event in pool.events[start:]:
            if event[0] != "BIRTH":
                continue
            pair = event[2:4]
            if pair not in PAIRS or pair in births:
                continue
            births[pair] = event
            parent_before[pair] = before.get(event[2])
            parent_after[pair] = pool.uid_after.get((tick, event[2]))

    rows = []
    content_rows = []
    program_rows = []
    for parent, child in PAIRS:
        birth = births.get((parent, child))
        if birth is None:
            rows.append(dict(
                run_id=f"{RUN}:{parent}->{child}", parent=parent, child=child, seal=None,
                coverage=None, program_diff_before=None, program_diff_after=None,
                program_equal_before=None, program_equal_after=None,
                content_cells=None, content_groups=None, max_same_read_fanout=None,
                joint=None, joint_addresses="", child_allocations=None,
                child_births=None, child_birth_tick=None, missing="",
                status="not_observed", observed_through=observed_through))
            continue

        seal = birth[1]
        child_program = birth[-1]
        cov = coverage(pool, child, parent, seal, child_program)
        before_program = parent_before[(parent, child)]
        after_program = parent_after[(parent, child)]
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
        child_births = [event for event in pool.events
                        if event[0] == "BIRTH" and event[2] == child and event[1] > seal]

        missing = []
        if cov != 44:
            missing.append("coverage")
        if diff_before != 0:
            missing.append("program_diff")
        if max_fanout < 2:
            missing.append("same_read_joint")

        rows.append(dict(
            run_id=f"{RUN}:{parent}->{child}", parent=parent, child=child, seal=seal,
            coverage=cov, program_diff_before=diff_before,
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

        for address, write in sorted(final.items()):
            key = (write.get("source_tick"), write.get("source_address"))
            content_rows.append(dict(
                run_id=f"{RUN}:{parent}->{child}", parent=parent, child=child, seal=seal,
                tick=write["tick"], uid=child, address=address,
                value=write.get("write_value"),
                source_tick=write.get("source_tick"), source_op=write.get("source_op"),
                source_address=write.get("source_address"),
                fanout=groups.get(key, 0)))
        for address in range(48, 92):
            parent_value = (before_program[address - 48]
                            if before_program is not None else None)
            child_value = child_program[address - 48]
            program_rows.append(dict(
                run_id=f"{RUN}:{parent}->{child}", parent=parent, child=child, seal=seal,
                tick=seal, uid=child, address=address, parent_value=parent_value,
                child_value=child_value, equal=parent_value == child_value))

    by_pair = {(row["parent"], row["child"]): row for row in rows}
    assert by_pair[(7, 9)]["seal"] == 90132
    assert by_pair[(7, 9)]["coverage"] == 19
    assert by_pair[(9, 10)]["seal"] == 120351
    assert by_pair[(9, 10)]["coverage"] == 44
    assert by_pair[(9, 10)]["program_diff_before"] == 0
    assert by_pair[(9, 10)]["max_same_read_fanout"] == 3
    assert by_pair[(10, 11)]["seal"] == 123196
    assert by_pair[(10, 11)]["coverage"] == 44

    write_bundle(ROOT, dict(runs=rows, tables={
        "content": dict(columns=list(content_rows[0]), rows=content_rows),
        "program": dict(columns=list(program_rows[0]), rows=program_rows),
    }), prefix="uid5_han_joint_118359_next_link_")


if __name__ == "__main__":
    main()
