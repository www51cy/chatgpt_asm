"""Bounded search for input sequences that preserve the required seal sources."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from hashlib import sha256

from asm_core.csv_export import write_bundle
from asm_core.experiments.uid7_han_preserve_50 import GOAL, original_tape
from asm_core.experiments.uid7_han_two_tick_inverse import ALPHABET, ROOT, FollowProbe, address, advance, flat, replace, run, unpack

START, END, WIDTH, ROUNDS = 89103, 92530, 3, 2
SCAN_LIMIT = 16
EXECUTION_BUDGET = 28


def printable_classes():
    classes = {}
    for c in ALPHABET:
        if c.isprintable() and not c.isspace():
            raw = c.encode()
            classes.setdefault((len(raw), int.from_bytes(raw, "big") % 243), c)
    return tuple(classes.values())


CHARS = printable_classes()


def proposals(pool, tick, active, read, target, required):
    state = unpack(pool.nodes[7].mem[:48])
    danger = target in required and target != read
    allowed = set(range(92)) - active - {target}
    if not danger:
        allowed &= {read}
    found = {}
    for char in CHARS:
        if char == pool.input_tape[tick]:
            continue
        updated = flat(pool.step_fn(state, char))
        selected = address(updated)
        if selected not in allowed or selected in found:
            continue
        if int.from_bytes(sha256(bytes(updated)).digest()[:8], "big") % 27 == 0:
            continue
        found[selected] = char
    ordered = sorted(found.items(), key=lambda pair: (pair[0] != read, pair[0] < 48, pair[0]))
    return [(tick, char, selected, danger, selected == read) for selected, char in ordered[:2]]


def evaluate(args):
    prefix, changes, start, initial, required, minimum_gain = args
    pool = deepcopy(prefix)
    for tick, char in changes:
        replace(pool, tick, char)
    active = initial.copy()
    child = None
    evaluated = []
    searched = 0
    peak = len(active)
    last_edit = changes[-1][0] if changes else start - 1
    for tick in range(start, END + 1):
        actor = pool.nodes.get(7)
        if not actor:
            break
        source = pool.reg_source.get(7)
        if (tick > last_edit and searched < SCAN_LIMIT and actor.pc == 4 and not actor.halt
                and not actor.fault and source and source["op"] == 1
                and tuple(actor.mem[64:66]) == (1, 0)
                and (3 * actor.mem[66] + actor.mem[67]) % 3 == 1):
            state = flat(pool.step_fn(unpack(actor.mem[:48]), pool.input_tape[tick]))
            target, read = address(state), source["ptr"]
            if target != read and (target in required or read >= 48 and read not in active):
                searched += 1
                evaluated.extend(proposals(pool, tick, active, read, target, required))
        child = advance(pool, tick, active)
        peak = max(peak, len(active))
        if child:
            break
    # Explore both preservation and new verified sources before ranking by actual seal.
    evaluated.sort(key=lambda item: (not item[3], not item[4], -item[0]))
    return dict(tape_sha=pool.input_tape_sha256, seal=child[1] if child else None,
                observed_through=tick, final_sources=len(active), peak_sources=peak,
                retained_required=len(required & active), lost="|".join(map(str, sorted(required - active))),
                added="|".join(map(str, sorted(active - required))),
                accepted=bool(child and required <= active and len(active - required) >= minimum_gain),
                search_points=searched), evaluated


def score(row):
    return row["accepted"], row["seal"] is not None, row["retained_required"], row["final_sources"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--multi", action="store_true")
    multi = parser.parse_args().multi
    chars = list(original_tape())
    chars[89058:89060] = ["先", chr(0)]
    chars[89095:89097] = ["伋", "'"]
    chars[89272], chars[89335] = "/", "J"
    if multi:
        chars[89311] = "!"
    start = 88993 if multi else START
    required = GOAL | {57} if multi else GOAL
    minimum_gain = 2 if multi else 1
    tape = "".join(chars)
    prefix, active = FollowProbe(tape), set()
    for tick in range(start):
        advance(prefix, tick, active)
    initial = active.copy()
    if not multi:
        assert initial == GOAL
    baseline, candidates = evaluate((prefix, (), start, initial, required, minimum_gain))
    assert (baseline["seal"], baseline["final_sources"], baseline["lost"]) == (
        (89347, 15, "") if multi else (89363, 14, ""))
    results = [((), baseline)]
    frontier = [((), baseline, candidates)]
    with ProcessPoolExecutor(max_workers=4) as workers:
        for _ in range(ROUNDS):
            plans = []
            for prior, _, candidates in frontier:
                for tick, char, *_ in candidates[:8 if multi else 6]:
                    plans.append(prior + ((tick, char),))
            plans = list(dict.fromkeys(plans))[:EXECUTION_BUDGET - len(results)]
            if not plans:
                break
            checked = list(workers.map(evaluate, [
                (prefix, p, start, initial, required, minimum_gain) for p in plans]))
            frontier = [(p, row, options) for p, (row, options) in zip(plans, checked)]
            results.extend((p, row) for p, row, _ in frontier)
            if any(row["accepted"] for _, row, _ in frontier):
                break
            frontier = sorted(frontier, key=lambda item: score(item[1]), reverse=True)[:WIDTH]
    winners = [r for r in results if r[1]["accepted"]]
    verified = None
    if winners:
        plan, expected = max(winners, key=lambda item: score(item[1]))
        chars = list(tape)
        for tick, c in plan:
            chars[tick] = c
        fresh, current = FollowProbe("".join(chars)), set()
        for tick in range(start):
            advance(fresh, tick, current)
        assert current == initial
        check = run(fresh, current, start, required)
        assert (check["seal"], check["final_sources"], check["lost_required"], check["new_sources"]) == (
            expected["seal"], expected["final_sources"], expected["lost"], expected["added"])
        verified = plan
    rows, edits = [], []
    for i, (plan, row) in enumerate(results):
        name = "control" if not plan else f"sequence{i}"
        rows.append(dict(run_id=name, edits=len(plan), from_boot=not plan or plan == verified, **row))
        edits.extend(dict(run_id=name, tick=tick, uid=7, character=c) for tick, c in plan)
    write_bundle(ROOT, dict(runs=rows, tables={
        "edits": dict(columns=["run_id", "tick", "uid", "character"], rows=edits)}),
                 prefix="uid7_han_multi_source_beam_" if multi else "uid7_han_terminal_beam_")


if __name__ == "__main__":
    main()
