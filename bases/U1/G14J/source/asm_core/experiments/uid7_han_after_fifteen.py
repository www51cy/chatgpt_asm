"""Search two adjacent-character changes only after all 15 sources are established."""
from copy import deepcopy

from asm_core.csv_export import write_bundle
from asm_core.experiments.uid7_han_terminal_beam import CHARS, END, GOAL, ROOT
from asm_core.experiments.uid7_han_two_tick_inverse import (
    ALPHABET, FollowProbe, advance, original_tape, replace, run, solve,
)

START, SEAL = 89318, 89347
KEEP = GOAL | {57}
PRINTABLE = [c for c in ALPHABET if c.isprintable() and not c.isspace()][::41]


def evaluate(prefix, edits):
    pool, active = deepcopy(prefix), KEEP.copy()
    for tick, char in edits:
        replace(pool, tick, char)
    birth, proposals, read_slots = None, [], []
    pivot = edits[-1][0] if edits else START - 1
    for tick in range(START, END + 1):
        node = pool.nodes.get(7)
        if not node:
            break
        pc = node.pc
        if (tick > pivot and pc == 3 and not node.halt and not node.fault
                and node.mem[60:62] == [0, 1] and node.mem[64:66] == [1, 0]
                and node.mem[67] == 1 and 48 <= node.ptr < 92 and node.ptr not in active
                and len(read_slots) < 3):
            target = node.ptr
            pairs, checked, _ = solve(pool, tick, target, PRINTABLE, CHARS, 5 if not edits else 2)
            read_slots.append((tick, target, checked, len(pairs)))
            proposals.extend(edits + ((tick, x), (tick + 1, y)) for x, y in pairs)
        birth = advance(pool, tick, active)
        if birth:
            break
    return dict(tape_sha=pool.input_tape_sha256, seal=birth[1] if birth else None,
                observed_through=tick, final_sources=len(active),
                lost="|".join(map(str, sorted(KEEP - active))),
                added="|".join(map(str, sorted(active - KEEP))),
                accepted=bool(birth and KEEP <= active and len(active - KEEP) >= 2)), proposals, read_slots


def main():
    s = list(original_tape())
    s[89058:89060] = ["先", chr(0)]
    s[89095:89097] = ["伋", "'"]
    s[89272], s[89311], s[89335] = "/", "!", "J"
    tape = "".join(s)
    prefix, active = FollowProbe(tape), set()
    for tick in range(START):
        advance(prefix, tick, active)
    assert active == KEEP
    control = evaluate(prefix, ())
    assert (control[0]["seal"], control[0]["final_sources"], control[0]["lost"]) == (SEAL, 15, "")
    results = [((), *control)]
    first = [(plan, *evaluate(prefix, plan)) for plan in control[1]]
    results.extend(first)
    for _, _, plans, _ in sorted(first, key=lambda r: (
            not r[1]["lost"], r[1]["final_sources"]), reverse=True)[:2]:
        results.extend((p, *evaluate(prefix, p)) for p in plans[:3])
    rows, edits, searches = [], [], []
    valid = [r for r in results[1:] if r[1]["seal"] and not r[1]["lost"] and r[1]["final_sources"] > 15]
    chosen = max(valid, key=lambda r: (r[1]["final_sources"], -len(r[0]))) if valid else None
    for i, (plan, row, _, slots) in enumerate(results):
        name = f"sequence{i}" if plan else "control"
        verified = not plan or (chosen is not None and chosen[0] == plan)
        if plan and verified:
            edited = list(tape)
            for tick, c in plan:
                edited[tick] = c
            pool, current = FollowProbe("".join(edited)), set()
            for tick in range(START):
                advance(pool, tick, current)
            assert current == KEEP
            check = run(pool, current, START, KEEP)
            assert (check["seal"], check["final_sources"], check["lost_required"], check["new_sources"]) == (
                row["seal"], row["final_sources"], row["lost"], row["added"])
        rows.append(dict(run_id=name, edits=len(plan), from_boot=verified, **row))
        edits.extend(dict(run_id=name, tick=t, uid=7, character=c) for t, c in plan)
        searches.extend(dict(run_id=name, tick=t, uid=7, target=a, checked=n, matching_pairs=m)
                        for t, a, n, m in slots)
    write_bundle(ROOT, dict(runs=rows, tables={
        "edits": dict(columns=["run_id", "tick", "uid", "character"], rows=edits),
        "search": dict(columns=["run_id", "tick", "uid", "target", "checked", "matching_pairs"],
                       rows=searches)}), prefix="uid7_han_after_fifteen_")


if __name__ == "__main__":
    main()
