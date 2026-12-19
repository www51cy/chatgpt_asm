"""Solve a two-character constraint across the read and pointer-update ticks."""
import argparse
from copy import deepcopy
from hashlib import sha256

from asm_core.csv_export import write_bundle
from asm_core.experiments.uid7_han_terminal_constraints import ROOT, FollowProbe, address, advance, flat, replace, unpack
from asm_core.experiments.uid7_han_thirteenth_source import (
    ALPHABET, REPRESENTATIVES, REQUIRED, SEAL, original_tape, run,
)
from asm_core.law import local

TARGETS = {89058: 90, 89092: 62, 89113: 91}
FIRST_CODES = ALPHABET[::83]
LIMIT = 4


def quiet(state):
    return bool(int.from_bytes(sha256(bytes(flat(state))).digest()[:8], "big") % 27)


def label(char):
    return char if char.isprintable() and not char.isspace() else f"U+{ord(char):04X}"


def solve(pool, tick, target, first_codes, representatives, limit):
    state = unpack(pool.nodes[7].mem[:48])
    pairs = []
    searched = projected_matches = 0
    for first in first_codes:
        if first == pool.input_tape[tick]:
            continue
        after = pool.step_fn(state, first)
        if not quiet(after):
            continue
        searched += 1
        c, w = after.base.sec[0][:7], after.base.sec[0][7:]
        possible = [ch for ch in representatives if address(local(c, w, ch)) == target]
        if not possible:
            continue
        projected_matches += 1
        for second in possible:
            if quiet(pool.step_fn(after, second)):
                pairs.append((first, second))
                break
        if len(pairs) >= limit:
            break
    return pairs, searched, projected_matches


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--printable-next", action="store_true")
    next_source = parser.parse_args().printable_next
    tape = original_tape()
    targets, required, seal = TARGETS, REQUIRED, SEAL
    first_codes, representatives, limit = FIRST_CODES, REPRESENTATIVES, LIMIT
    prefix = "uid7_han_two_tick_inverse_"
    if next_source:
        tape = tape[:89058] + "先\x00" + tape[89060:]
        targets, required, seal = {89074: 65, 89095: 76}, REQUIRED | {90}, 89108
        printable = [c for c in ALPHABET if c.isprintable() and not c.isspace()]
        classes = {}
        for char in printable:
            raw = char.encode()
            classes.setdefault((len(raw), int.from_bytes(raw, "big") % 243), char)
        first_codes, representatives, limit = printable[::31], tuple(classes.values()), 8
        prefix = "uid7_han_fourteenth_source_"
    pool, active = FollowProbe(tape), set()
    candidates, search = [], []
    for tick in range(seal + 1):
        if tick in targets:
            node = pool.nodes[7]
            target = targets[tick]
            assert node.pc == 3 and node.ptr == target and not node.halt and not node.fault
            pairs, searched, projected = solve(pool, tick, target, first_codes, representatives, limit)
            search.append(dict(run_id="control", tick=tick, uid=7, target=target,
                               first_candidates_checked=searched, first_states_reaching_target=projected,
                               pairs_tested=len(pairs)))
            for first, second in pairs:
                candidates.append((deepcopy(pool), active.copy(), tick, target, first, second))
        birth = advance(pool, tick, active)
    assert birth and birth[1] == seal and active == required
    rows = [dict(run_id="control", read_tick=None, target=None, first_char=None, second_char=None,
                 tape_sha=pool.input_tape_sha256, seal=seal, observed_through=seal,
                 final_sources=len(required), lost_required="", new_sources="", accepted=False,
                 predicted_selection_observed=None, same_address_write=None, from_boot=True)]
    for i, (variant, live, tick, target, first, second) in enumerate(candidates):
        replace(variant, tick, first)
        replace(variant, tick + 1, second)
        result = run(variant, live, tick, required)
        actual_read = any(e["uid"] == 7 and e["tick"] == tick and e["ptr"] == target and e["op"] == 1
                          for e in variant.trace)
        move = any(e["uid"] == 7 and e["tick"] == tick + 1 and e["pc"] == 4
                   and e["next_ptr"] == target and e["op"] == 3 for e in variant.flow_events)
        written = any(e["writer"] == 7 and e["recipient"] == 9 and e["ptr"] == target
                      and e["actual_read"] and e["source"]["tick"] == tick for e in variant.copy_checks)
        checked = result["accepted"]
        if checked:
            fresh, initial = FollowProbe(variant.input_tape), set()
            for at in range(tick):
                advance(fresh, at, initial)
            assert run(fresh, initial, tick, required) == result
        rows.append(dict(run_id=f"pair{i + 1}", read_tick=tick, target=target,
                         first_char=label(first), second_char=label(second), **result,
                         predicted_selection_observed=actual_read and move,
                         same_address_write=written, from_boot=checked))
    write_bundle(ROOT, dict(runs=rows, tables={
        "search": dict(columns=list(search[0]), rows=search)}), prefix=prefix)


if __name__ == "__main__":
    main()
