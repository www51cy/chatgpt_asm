"""Search earlier input sequences for multiple new reads retained at seal."""
import argparse
from copy import deepcopy

from asm_core.csv_export import write_bundle
from asm_core.experiments.uid7_han_create_read_opportunity import (
    CHARS, PRINTABLE, REQUIRED, ROOT, FollowProbe, address, advance, flat, make_tape,
    quiet, replace, run, solve, unpack,
)

START = 89318
KEEP = REQUIRED | {75}
END = 92530
CHECKPOINTS = {89341: 67, 89378: 89, 89388: 75}


def proposals(pool, tick, active):
    state = unpack(pool.nodes[7].mem[:48])
    for char in CHARS:
        result = pool.step_fn(state, char)
        dest = address(flat(result))
        if 48 <= dest < 92 and dest not in KEEP and dest not in active and quiet(result):
            return char, dest
    return None


def evaluate(prefix, initial, edits, start=START):
    pool, active = deepcopy(prefix), initial.copy()
    for t, c in edits:
        replace(pool, t, c)
    route_options = []
    birth = None
    last_edit = edits[-1][0] if edits else start - 1
    for tick in range(start, END + 1):
        node = pool.nodes.get(7)
        if not node:
            break
        if (tick > last_edit and len(route_options) < 3 and node.pc == 4
                and not node.halt and not node.fault and node.mem[64:66] == [1, 0]
                and node.mem[67] == 1):
            target = address(flat(pool.step_fn(unpack(node.mem[:48]), pool.input_tape[tick])))
            if target < 48 or target not in active:
                match = proposals(pool, tick, active)
                if match:
                    route_options.append((tick, *match))
        birth = advance(pool, tick, active)
        if birth:
            break
    added = active - KEEP
    return dict(tape_sha=pool.input_tape_sha256, seal=birth[1] if birth else None,
                observed_through=tick, final_sources=len(active), retained=len(KEEP & active),
                lost="|".join(map(str, sorted(KEEP - active))),
                added="|".join(map(str, sorted(added))),
                accepted=bool(birth and KEEP <= active and len(added) >= 2)), route_options


def expansion(prefix, initial, edits, route, start=START):
    pulse, char, target = route
    pool, active = deepcopy(prefix), initial.copy()
    for t, c in edits + ((pulse, char),):
        replace(pool, t, c)
    for tick in range(start, pulse + 50):
        node = pool.nodes.get(7)
        if not node:
            break
        if (tick > pulse and node.pc == 3 and node.ptr == target and not node.halt
                and not node.fault and node.mem[60:62] == [0, 1]
                and node.mem[64:66] == [1, 0] and node.mem[67] == 1):
            pairs, _, _ = solve(pool, tick, target, PRINTABLE, CHARS, 2)
            return [edits + ((pulse, char), (tick, a), (tick + 1, b)) for a, b in pairs], tick
        if advance(pool, tick, active):
            break
    return [], None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoints", action="store_true")
    protect_prefix = parser.parse_args().checkpoints
    start = max(CHECKPOINTS) + 1 if protect_prefix else START
    chars = list(make_tape())
    chars[89380], chars[89384], chars[89385] = "!", "凩", "ΐ"
    tape = "".join(chars)
    prefix, initial = FollowProbe(tape), set()
    checkpoints = []
    for t in range(start):
        before = initial.copy() if t in CHECKPOINTS else None
        advance(prefix, t, initial)
        if before is not None:
            a = CHECKPOINTS[t]
            assert a not in before and a in initial
            checkpoints.append(dict(run_id="control", tick=t, uid=7, address=a, confirmed=True))
    assert initial == KEEP if protect_prefix else len(initial) == 15
    baseline, options = evaluate(prefix, initial, (), start)
    assert (baseline["seal"], baseline["final_sources"], baseline["lost"]) == (89423, 18, "")
    results = [((), baseline, options)]
    frontier = results[:]
    trials = []
    for depth in range(2):
        generated = []
        for edits, _, routes in frontier:
            for route in routes[:2 if depth else 3]:
                plans, read = expansion(prefix, initial, edits, route, start)
                trials.append(dict(run_id="control", tick=route[0], uid=7, depth=depth + 1,
                                   candidate=route[1], target=route[2], read_tick=read,
                                   complete_candidates=len(plans)))
                generated.extend(plans)
        known = {plan for plan, _, _ in results}
        generated = [plan for plan in dict.fromkeys(generated) if plan not in known]
        if not generated:
            break
        checked = [(plan, *evaluate(prefix, initial, plan, start)) for plan in generated]
        results.extend(checked)
        if any(row["accepted"] for _, row, _ in checked):
            break
        frontier = sorted(checked + frontier, key=lambda item: (
            item[1]["seal"] is not None, item[1]["retained"], item[1]["final_sources"]), reverse=True)[:2]
    positive = [item for item in results[1:] if item[1]["seal"] and not item[1]["lost"]
                and item[1]["final_sources"] > 18]
    winner = max(positive, key=lambda item: item[1]["final_sources"]) if positive else None
    if winner:
        plan, expected, _ = winner
        fixed = list(tape)
        for tick, char in plan:
            fixed[tick] = char
        verification, current = FollowProbe("".join(fixed)), set()
        for tick in range(start):
            before = current.copy() if tick in CHECKPOINTS else None
            advance(verification, tick, current)
            if before is not None:
                a = CHECKPOINTS[tick]
                assert a not in before and a in current
        assert current == initial
        check = run(verification, current, start, KEEP)
        assert (check["seal"], check["final_sources"], check["lost_required"], check["new_sources"]) == (
            expected["seal"], expected["final_sources"], expected["lost"], expected["added"])
    rows, edits = [], []
    for i, (plan, row, _) in enumerate(results):
        name = f"sequence{i}" if plan else "control"
        rows.append(dict(run_id=name, edits=len(plan), from_boot=not plan or (winner and plan == winner[0]) or False,
                         **row))
        edits.extend(dict(run_id=name, tick=tick, uid=7, character=c) for tick, c in plan)
    tables = {
        "edits": dict(columns=["run_id", "tick", "uid", "character"], rows=edits),
        "search": dict(columns=list(trials[0]) if trials else ["run_id", "tick", "uid"], rows=trials)}
    if protect_prefix:
        tables["checkpoints"] = dict(columns=list(checkpoints[0]), rows=checkpoints)
    write_bundle(ROOT, dict(runs=rows, tables=tables),
                 prefix="uid7_han_checkpoint_search_" if protect_prefix else "uid7_han_routed_multi_source_")


if __name__ == "__main__":
    main()
