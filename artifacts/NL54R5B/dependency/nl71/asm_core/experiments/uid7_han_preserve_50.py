"""Retain address 50 after producing a same-address source at address 76."""
import argparse
from copy import deepcopy
from hashlib import sha256

from asm_core.csv_export import write_bundle
from asm_core.experiments.uid7_han_two_tick_inverse import (
    ALPHABET, REQUIRED, ROOT, FollowProbe, address, advance, flat, original_tape, replace, run, unpack,
)

PULSE, WRITE, SEAL = 89272, 89278, 89300
REQUIRED = REQUIRED | {90}
GOAL = REQUIRED | {76}


def options(pool, pulse):
    state = unpack(pool.nodes[7].mem[:48])
    targets = {}
    for char in ALPHABET:
        if not char.isprintable() or char.isspace() or char == pool.input_tape[pulse]:
            continue
        after = flat(pool.step_fn(state, char))
        dest = address(after)
        if dest in GOAL or dest in targets:
            continue
        if int.from_bytes(sha256(bytes(after)).digest()[:8], "big") % 27:
            targets[dest] = char
    return sorted(targets.items(), key=lambda pair: (pair[0] != 73, pair[0] < 48, pair[0]))[:12]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preserve-86", action="store_true")
    next_pass = parser.parse_args().preserve_86
    tape = list(original_tape())
    tape[89058:89060] = ["先", chr(0)]
    tape[89095:89097] = ["伋", "'"]
    pulse, write, seal, watched, read = PULSE, WRITE, SEAL, 50, 73
    if next_pass:
        tape[PULSE] = "/"
        pulse, write, seal, watched, read = 89335, 89341, 89365, 86, 20
    prefix = FollowProbe("".join(tape))
    active = set()
    for tick in range(pulse):
        advance(prefix, tick, active)
    assert active == GOAL
    assert prefix.nodes[7].pc == 4 and prefix.reg_source[7]["ptr"] == read
    results = []
    for target, char in [(watched, None)] + options(prefix, pulse):
        pool = deepcopy(prefix)
        if char is not None:
            replace(pool, pulse, char)
        result = run(pool, active.copy(), pulse, REQUIRED)
        move = next(e for e in pool.flow_events if e["tick"] == pulse and e["uid"] == 7)
        assert move["next_ptr"] == target
        w = next((w for w in pool.writes if w["tick"] == write and w["uid"] == 9), None)
        name = f"pulse_u{ord(char):04x}" if char else "control"
        joint = result["accepted"] and "76" in result["new_sources"].split("|")
        results.append((dict(run_id=name, target=target, replacement=char, write_tick=write if w else None,
                             actual_destination=w["address"] if w else None,
                             source=w["source_address"] if w else None,
                             retains_50_and_76=joint, from_boot=False, **result), pool.input_tape))
    control = results[0][0]
    assert (control["seal"], control["lost_required"], control["new_sources"]) == (seal, str(watched), "76")
    passing = [r for r in results if r[0]["retains_50_and_76"]]
    if passing:
        best, fixed = max(passing, key=lambda pair: (pair[0]["final_sources"], -pair[0]["seal"]))
        pool, active = FollowProbe(fixed), set()
        for tick in range(pulse):
            advance(pool, tick, active)
        assert active == GOAL
        check = run(pool, active, pulse, REQUIRED)
        assert all(best[k] == v for k, v in check.items())
        best["from_boot"] = True
    write_bundle(ROOT, dict(runs=[row for row, _ in results], tables={}),
                 prefix="uid7_han_preserve_86_" if next_pass else "uid7_han_preserve_50_")


if __name__ == "__main__":
    main()
