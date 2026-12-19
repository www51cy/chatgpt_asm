"""Search the add_2 terminal window for a thirteenth same-address source."""
import csv
from copy import deepcopy
from hashlib import sha256

from asm_core.csv_export import write_bundle
from asm_core.experiments.uid7_han_terminal_constraints import (
    END, ROOT, FollowProbe, address, advance, decode_code, flat, replace, tape_for_choice0, unpack,
)

READY, SEAL = 89049, 89118
REQUIRED = {49, 50, 54, 55, 59, 63, 69, 71, 74, 79, 82, 86}
ALPHABET = tuple(chr(c) for lo, hi in ((32, 127), (0x370, 0x400), (0x4e00, 0xa000),
                                      (0x1f300, 0x1f650)) for c in range(lo, hi))


def representatives():
    # Section 0's first five trits use no input digits above trit 4.
    # Cross-section mixing changes trit 6 only, so these classes suffice for NEXT.
    classes = {}
    for cp in range(0x110000):
        if 0xd800 <= cp < 0xe000:
            continue
        char = chr(cp)
        raw = char.encode()
        classes.setdefault((len(raw), int.from_bytes(raw, "big") % 243), char)
        if len(classes) == 128 + 3 * 243:
            break
    assert len(classes) == 857
    return tuple(classes.values())


REPRESENTATIVES = representatives()


def invert(pool, node, tick, target):
    state = unpack(node.mem[:48])
    reachable = set()
    match = None
    for char in ALPHABET:
        updated = flat(pool.step_fn(state, char))
        ptr = address(updated)
        if int.from_bytes(sha256(bytes(updated)).digest()[:8], "big") % 27 == 0:
            continue
        reachable.add(ptr)
        if char != pool.input_tape[tick] and ptr == target and match is None:
            match = char
    projected = {address(flat(pool.step_fn(state, char))) for char in REPRESENTATIVES}
    assert reachable <= projected
    return match, reachable, projected


def original_tape():
    text = list(tape_for_choice0())
    for table, arm in (("copy_retention", "avoid_overwrite"), ("terminal_constraints", "add_2")):
        with (ROOT / f"uid7_han_{table}_edits.csv").open(encoding="utf-8-sig") as stream:
            for row in csv.DictReader(stream):
                if row["run_id"] == arm:
                    text[int(row["tick"])] = row["replacement"]
    return "".join(text)


def run(pool, active, start, required=REQUIRED):
    birth = None
    for tick in range(start, END + 1):
        birth = advance(pool, tick, active)
        if birth or 7 not in pool.nodes:
            break
    return dict(tape_sha=pool.input_tape_sha256, seal=birth[1] if birth else None,
                observed_through=tick, final_sources=len(active),
                lost_required="|".join(map(str, sorted(required - active))),
                new_sources="|".join(map(str, sorted(active - required))),
                accepted=bool(birth and required < active))


def main():
    tape = original_tape()
    pool, active = FollowProbe(tape), set()
    screen, variants = [], []
    for tick in range(SEAL + 1):
        if tick > READY:
            node = pool.nodes[7]
            s = pool.reg_source.get(7)
            if node.pc == 4 and not node.halt and not node.fault and s and s["op"] == 1:
                op, arg = decode_code(node.mem[64:68])
                if op == 3 and arg % 3 == 1 and 48 <= s["ptr"] < 92 and s["ptr"] not in REQUIRED:
                    addr = s["ptr"]
                    char, reachable, projected = invert(pool, node, tick, addr)
                    screen.append(dict(run_id="control", tick=tick, uid=7,
                                       desired=addr, matching_character=char,
                                       sampled_without_gate="|".join(map(str, sorted(reachable))),
                                       all_projected_addresses="|".join(map(str, sorted(projected))),
                                       target_in_projection=addr in projected))
                    if char:
                        variant = deepcopy(pool)
                        replace(variant, tick, char)
                        result = run(variant, active.copy(), tick)
                        move = next(e for e in variant.flow_events if e["uid"] == 7 and e["tick"] == tick)
                        assert move["next_ptr"] == addr
                        variants.append((tick, addr, char, result, variant.input_tape))
        birth = advance(pool, tick, active)
        if tick == READY:
            assert active == REQUIRED
    assert birth and birth[1] == SEAL and active == REQUIRED
    rows = [dict(run_id="control", pulse=None, target=None, replacement=None,
                 tape_sha=pool.input_tape_sha256, seal=SEAL, observed_through=SEAL, final_sources=12,
                 lost_required="", new_sources="", accepted=False, from_boot=True)]
    for t, a, c, result, altered in variants:
        checked = result["accepted"]
        if checked:
            assert run(FollowProbe(altered), set(), 0) == result
        rows.append(dict(run_id=f"pulse{t}_u{ord(c):04x}", pulse=t, target=a,
                         replacement=c, from_boot=checked, **result))
    fields = ["run_id", "tick", "uid", "desired", "matching_character", "sampled_without_gate",
              "all_projected_addresses", "target_in_projection"]
    write_bundle(ROOT, dict(runs=rows, tables={"search": dict(columns=fields, rows=screen)}),
                 prefix="uid7_han_thirteenth_source_")


if __name__ == "__main__":
    main()
