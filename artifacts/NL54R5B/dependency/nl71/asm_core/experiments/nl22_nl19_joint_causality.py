"""Exhaustive material response and complete U1 counterfactuals on the 债 history."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from itertools import combinations, product
from pathlib import Path

from asm_core.csv_export import write_bundle
from asm_core.experiments.nl13_content_contribution import select_controls
from asm_core.experiments.nl13_late_product_qualification import last_writes
from asm_core.experiments.nl15_full_state_panel_audit import (
    restore_state, snapshot_state, state_sha,
)
from asm_core.experiments.nl18_recursive_reachability import recorded_content_writes
from asm_core.experiments.nl19_recursive_witness import EARLY, FIRST, LATE, Witness, fanout
from asm_core.state import candidate_step, flat, reference_step, unpack

ROOT = Path(__file__).resolve().parents[1] / "tests"
PREFIX = "nl22_nl19_joint_causality_"
UID, BIRTH, READ, ADDRESS, SEAL = 11, 123211, 124064, 8, 125246
END = 126000
ASSIGNMENTS = tuple(product(range(3), repeat=5))


class Natural(Witness):
    def __init__(self):
        super().__init__()
        self.read_states = {}

    def _instr_loop(self, tick, order):
        for uid in order:
            if uid == UID and BIRTH < tick <= READ:
                self.read_states[tick] = tuple(self.nodes[uid].mem[:48])
            super()._instr_loop(tick, [uid])


def collect():
    pool = Natural()
    for tick in range(END):
        pool.step(tick)
        if tick == BIRTH:
            state = deepcopy(snapshot_state(pool))
            content = tuple(pool.nodes[UID].mem[:48])
        if tick == READ:
            read_sha = state_sha(snapshot_state(pool))
    old_seal, inherited = fanout(pool, EARLY)
    next_seal, descendants = fanout(pool, LATE)
    assert old_seal[1] == BIRTH and next_seal[1] == SEAL
    assert tuple(a for a in sorted(inherited) if a != 2 and
                 inherited[a]["old_value"] != inherited[a]["write_value"]) == FIRST
    assert tuple(content[a] for a in FIRST) == (2,) * 5 and len(descendants) == 17
    assert len(pool.read_states) == READ - BIRTH
    controls = select_controls(content, FIRST, set(inherited))
    natural_read = next(e for e in pool.trace if e["tick"] == READ and e["uid"] == UID)
    assert (natural_read["op"], natural_read["ptr"]) == (1, ADDRESS)
    return pool, state, content, controls, natural_read["pc"], read_sha


def project(pool, initial, addresses, values, writes):
    """Apply the observed explicit mutations around the model's content update."""
    start = list(initial)
    for address, value in zip(addresses, values):
        start[address] = value
    left, right = unpack(start), unpack(start)
    for tick in range(BIRTH + 1, READ + 1):
        char = pool.input_tape[tick]
        left = list(flat(candidate_step(left, char)))
        right = list(flat(reference_step(right, char)))
        scheduled = writes.get(tick, ())
        for writer, address, value in scheduled:
            if writer < UID:
                left[address] = right[address] = value
        assert left == right, (values, tick)
        if values == tuple(initial[a] for a in addresses):
            assert tuple(left) == pool.read_states[tick], tick
        if tick == READ:
            return right[ADDRESS]
        for writer, address, value in scheduled:
            if writer >= UID:
                left[address] = right[address] = value
        left, right = unpack(left), unpack(right)


def _init_forks(state, tape, read_pc):
    global CHECKPOINT, TAPE, NATURAL_PC
    CHECKPOINT, TAPE, NATURAL_PC = state, tape, read_pc


def fork(case):
    label, addresses, values = case
    pool = restore_state(CHECKPOINT, TAPE)
    for address, value in zip(addresses, values):
        pool.nodes[UID].mem[address] = value
    birth = read = target_flow = None
    actual = None
    read_state = None
    for tick in range(BIRTH + 1, END):
        start = len(pool.events)
        pool.step(tick)
        if tick == READ:
            read = next((e for e in reversed(pool.trace) if e["tick"] == tick
                         and e["uid"] == UID), None)
            target_flow = next((e for e in reversed(pool.flow_events) if e["tick"] == tick
                                and e["uid"] == UID), None)
            record = pool.reg_source.get(UID, {})
            if (read and (read["pc"], read["op"], read["ptr"]) == (NATURAL_PC, 1, ADDRESS)
                    and (record.get("tick"), record.get("op"), record.get("ptr")) ==
                    (READ, 1, ADDRESS)):
                actual = record["value"]
            read_state = state_sha(snapshot_state(pool)) if values == (2,) * 5 else None
        if birth is None:
            birth = next((e for e in pool.events[start:] if e[0] == "BIRTH" and e[2] == UID), None)
        if tick >= READ and birth is not None:
            break
    final = last_writes(pool, UID, birth[3], birth[1]) if birth else {}
    retained = [a for a, w in sorted(final.items()) if actual is not None
                and w["source_tick"] == READ and w["source_op"] == 1 and w["source_address"] == ADDRESS]
    event = read or target_flow or {}
    return dict(group=label, assignment="".join(map(str, values)), tick=READ, uid=UID,
                actual_value=actual, actual_read_event=actual is not None,
                event_pc=event.get("pc"), event_op=event.get("op"), event_ptr=event.get("ptr"),
                event_child=event.get("child"), child=birth[3] if birth else None,
                seal=birth[1] if birth else None, retained_fanout=len(retained),
                retained_destinations="|".join(map(str, retained)), observed_through=tick,
                identity_read_state=read_state)


def subsets(addresses, group, rows, column, expected):
    """Find sufficient sets holding the original trits over all other assignments."""
    passing = []
    result = []
    for size in range(6):
        for indices in combinations(range(5), size):
            matching = [row for row in rows if all(row["assignment"][i] == "2" for i in indices)]
            sufficient = all(row[column] == expected for row in matching)
            subset = frozenset(indices)
            minimal = sufficient and all(not held <= subset for held in passing)
            if sufficient:
                passing.append(subset)
            result.append(dict(group=group, model=column, tick=READ, uid=UID,
                               held_addresses="|".join(str(addresses[i]) for i in indices),
                               held_count=size, assignments=len(matching),
                               success=sum(row[column] == expected for row in matching),
                               sufficient=sufficient, minimal=minimal))
    return result


def main():
    pool, state, initial, controls, read_pc, identity_sha = collect()
    source_sha = state_sha(state)
    natural_value = pool.operands[READ][ADDRESS]
    assert natural_value == 1
    writes = recorded_content_writes(pool, UID)
    groups = (("product", FIRST), ("matched", controls))
    cases = [(label, addresses, values) for label, addresses in groups for values in ASSIGNMENTS]
    subsets_rows, counts, rows = [], [], []
    with ProcessPoolExecutor(max_workers=6, initializer=_init_forks,
                             initargs=(state, pool.input_tape, read_pc)) as executor:
        physical = executor.map(fork, cases, chunksize=3)
        for (label, addresses, values), row in zip(cases, physical, strict=True):
            assert row["group"] == label
            row["run_id"] = label
            row["addresses"] = "|".join(map(str, addresses))
            row["hamming"] = sum(v != 2 for v in values)
            row["conditional_value"] = project(pool, initial, addresses, values, writes)
            if row["hamming"] == 0:
                assert row["identity_read_state"] == identity_sha
                assert row["actual_value"] == row["conditional_value"] == natural_value
                assert row["seal"] == SEAL and row["retained_fanout"] == 17
            rows.append(row)
    for label, addresses in groups:
        batch = [row for row in rows if row["group"] == label]
        assert len(batch) == 243
        for column in ("conditional_value", "actual_value"):
            selected = Counter(row[column] for row in batch)
            counts.append(dict(run_id=label, tick=READ, uid=UID, model=column, zero=selected[0],
                               one=selected[1], two=selected[2], absent=selected[None],
                               seals=sum(r["seal"] is not None for r in batch),
                               retained_from_read=sum(r["retained_fanout"] > 0 for r in batch)))
            subsets_rows.extend(dict(r, run_id=label) for r in
                                subsets(addresses, label, batch, column, natural_value))
    write_bundle(ROOT, dict(
        runs=[dict(run_id=label, tape_sha=pool.input_tape_sha256, checkpoint_sha=source_sha,
                   checkpoint_tick=BIRTH + 1, read_tick=READ, read_pc=read_pc,
                   observed_through=END - 1, initial_content="".join(map(str, initial)),
                   addresses="|".join(map(str, addresses)), direct_state_edits=True)
              for label, addresses in groups],
        tables={name: dict(columns=list(data[0]), rows=data) for name, data in
                (("assignments", rows), ("counts", counts), ("subsets", subsets_rows))}), prefix=PREFIX)


if __name__ == "__main__":
    main()
