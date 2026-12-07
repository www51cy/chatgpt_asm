"""Create a new program read after the known 17-source checkpoint."""
from copy import deepcopy

from asm_core.csv_export import write_bundle
from asm_core.experiments.uid7_han_after_fifteen import CHARS, END, KEEP, PRINTABLE, ROOT
from asm_core.experiments.uid7_han_two_tick_inverse import (
    FollowProbe, address, advance, flat, original_tape, quiet, replace, run, solve, unpack,
)

START, SEAL = 89379, 89418
REQUIRED = KEEP | {67, 89}
CUTS = (89380, 89393, 89409)


def make_tape():
    s = list(original_tape())
    s[89058:89060] = ["先", chr(0)]
    s[89095:89097] = ["伋", "'"]
    s[89272], s[89311] = "/", "!"
    s[89334:89336] = ["丑", "丹"]
    s[89374:89376] = ["!", "7"]
    return "".join(s)


def choose(pool, tick):
    n = pool.nodes[7]
    state = unpack(n.mem[:48])
    found = {}
    for c in CHARS:
        updated = pool.step_fn(state, c)
        target = address(flat(updated))
        if 48 <= target < 92 and target not in REQUIRED and target not in found and quiet(updated):
            found[target] = c
        if len(found) == 2:
            break
    return found


def later_options(pool, pulse, target):
    active = REQUIRED.copy()
    options, read_tick = [], None
    for tick in range(pulse, pulse + 65):
        node = pool.nodes.get(7)
        if node is None:
            break
        if (tick > pulse and node.pc == 3 and node.ptr == target and not node.halt and not node.fault
                and node.mem[60:62] == [0, 1] and node.mem[64:66] == [1, 0] and node.mem[67] == 1):
            pairs, _, _ = solve(pool, tick, target, PRINTABLE, CHARS, 3)
            read_tick = tick
            options = [(tick, pair) for pair in pairs]
            break
        if advance(pool, tick, active):
            break
    return read_tick, options


def main():
    tape = make_tape()
    baseline, active = FollowProbe(tape), set()
    variants = []
    for tick in range(SEAL + 1):
        if tick == START:
            assert active == REQUIRED
        if tick in CUTS:
            node = baseline.nodes[7]
            assert node.pc == 4 and node.mem[64:66] == [1, 0] and node.mem[67] == 1
            for target, char in choose(baseline, tick).items():
                variants.append((deepcopy(baseline), active.copy(), tick, target, char))
        birth = advance(baseline, tick, active)
    assert birth and birth[1] == SEAL and active == REQUIRED
    rows = [dict(run_id="control", route_tick=None, route_char=None, target=None,
                 read_tick=None, read_char=None, next_char=None, from_boot=True,
                 tape_sha=baseline.input_tape_sha256, seal=SEAL, observed_through=SEAL,
                 final_sources=17, lost_required="", new_sources="", accepted=False)]
    best = None
    for i, (prefix, original_active, pulse, target, char) in enumerate(variants):
        replace(prefix, pulse, char)
        probe = deepcopy(prefix)
        read_at, options = later_options(probe, pulse, target)
        for j, (read_tick, pair) in enumerate([(None, (None, None))] + options):
            pool = deepcopy(prefix)
            if read_tick:
                replace(pool, read_tick, pair[0])
                replace(pool, read_tick + 1, pair[1])
            result = run(pool, original_active.copy(), pulse, REQUIRED)
            actual = next(e for e in pool.flow_events if e["uid"] == 7 and e["tick"] == pulse)
            assert actual["next_ptr"] == target
            row = dict(run_id=f"branch{i + 1}_{j}", route_tick=pulse, route_char=char, target=target,
                       read_tick=read_at, read_char=pair[0], next_char=pair[1],
                       from_boot=False, **result)
            rows.append(row)
            if result["accepted"] and (best is None or result["final_sources"] > best[0]["final_sources"]):
                best = row, pool.input_tape, result
    if best:
        row, altered, expected = best
        pool, current = FollowProbe(altered), set()
        for tick in range(START):
            advance(pool, tick, current)
        assert current == REQUIRED
        assert run(pool, current, START, REQUIRED) == expected
        row["from_boot"] = True
    write_bundle(ROOT, dict(runs=rows, tables={}), prefix="uid7_han_create_read_opportunity_")


if __name__ == "__main__":
    main()
