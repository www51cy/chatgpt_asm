"""Test bounded input policies against the complete set of inherited sources."""
import csv
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy

from asm_core.csv_export import write_bundle
from asm_core.experiments.uid7_han_short_inverse import (
    CUT, END, ROOT, FollowProbe, address, advance, candidates, decode_code,
    flat, replace, tape_for_choice0, unpack,
)

POLICIES = ((None, False), (0, False), (1, False), (2, False),
            (0, True), (1, True), (2, True))
LIMIT = 8


def follow(prefix, required, policy):
    rank, add = policy
    pool, active = deepcopy(prefix), required.copy()
    changes = []
    for tick in range(CUT, END + 1):
        n = pool.nodes.get(7)
        if n is None:
            break
        source = pool.reg_source.get(7)
        choice = None
        if rank is not None and len(changes) < LIMIT and n.pc == 4 and not n.halt \
                and not n.fault and source and source["op"] == 1:
            op, arg = decode_code(n.mem[64:68])
            if op == 3 and arg % 3 == 1:
                read = source["ptr"]
                target = address(flat(pool.step_fn(unpack(n.mem[:48]), pool.input_tape[tick])))
                threat = target in active and target != read
                gain = add and read >= 48 and read not in active and target != read
                if threat or gain:
                    # Scan for an exact match separately so an early fallback cannot hide it.
                    exact = candidates(pool, tick, active, read, set(range(92)) - {read}, 1) if gain else []
                    options = exact or (candidates(pool, tick, active, read, required, 4) if threat else [])
                    if options:
                        choice = options[min(rank, len(options) - 1)]
                        replace(pool, tick, choice[1])
                        changes.append((tick, choice[0], choice[1]))
        birth = advance(pool, tick, active)
        if choice:
            move = next(e for e in reversed(pool.flow_events) if e["tick"] == tick and e["uid"] == 7)
            assert move["next_ptr"] == choice[0]
        if birth:
            break
    missing = sorted(required - active)
    added = sorted(active - required)
    row = dict(tape_sha=pool.input_tape_sha256, observed_through=tick, seal=birth[1] if birth else None,
               final_sources=len(active), retained_required=len(required & active),
               missing_required="|".join(map(str, missing)), added="|".join(map(str, added)),
               accepted=bool(birth and not missing and added))
    return row, changes, pool.input_tape


def verify_from_boot(tape, required):
    pool, active = FollowProbe(tape), set()
    for tick in range(CUT):
        advance(pool, tick, active)
    assert active == required
    return follow(pool, required, (None, False))[0]


def main():
    text = list(tape_for_choice0())
    with (ROOT / "uid7_han_copy_retention_edits.csv").open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            text[int(row["tick"])] = row["replacement"]
    tape = "".join(text)
    prefix, required = FollowProbe(tape), set()
    for tick in range(CUT):
        advance(prefix, tick, required)
    assert len(required) == 11 and 59 in required
    with ProcessPoolExecutor(max_workers=4) as pool:
        outcomes = list(pool.map(follow, [prefix] * len(POLICIES), [required] * len(POLICIES), POLICIES))
    assert (outcomes[0][0]["seal"], outcomes[0][0]["final_sources"]) == (89159, 10)
    best = max(range(1, len(outcomes)), key=lambda i: (
        outcomes[i][0]["accepted"], outcomes[i][0]["seal"] is not None,
        outcomes[i][0]["retained_required"], outcomes[i][0]["final_sources"]))
    verified = {i for i, (r, _, _) in enumerate(outcomes) if r["accepted"]} | {best}
    for i in verified:
        assert verify_from_boot(outcomes[i][2], required) == outcomes[i][0]
    runs, edits = [], []
    for i, ((row, changes, _), (rank, add)) in enumerate(zip(outcomes, POLICIES)):
        name = "control" if i == 0 else f"{'add' if add else 'retain'}_{rank}"
        runs.append(dict(run_id=name, required="|".join(map(str, sorted(required))),
                         replay_verified=i in verified, edits=len(changes), **row))
        edits.extend(dict(run_id=name, tick=t, uid=7, target=a, replacement=c) for t, a, c in changes)
    write_bundle(ROOT, dict(runs=runs, tables={
        "edits": dict(columns=list(edits[0]), rows=edits)}), prefix="uid7_han_terminal_constraints_")


if __name__ == "__main__":
    main()
