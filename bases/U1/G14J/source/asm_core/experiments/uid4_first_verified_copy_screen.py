"""Find input-only gate edits that preserve UID4's first program READ."""
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

from asm_core._bootstrap.state import flat, unpack
from asm_core.csv_export import write_bundle
from asm_core.experiments.uid4_fanout_copy_bottleneck import CUT, PULSE, PULSES
from asm_core.experiments.uid4_joint_seal_product_followthrough import ProductProbe
from asm_core.experiments.uid4_natural_repair_order_screen import audit
from asm_core.tests.reproduce_d12 import build_tape

FIRST, SECOND, WRITE, END = 56517, 56518, 56519, 92530
TARGET = 77
ORDERS = (((53, 2), (54, 0)), ((54, 0), (53, 2)))
ALPHABET = range(0x4E00, 0xA000)


def matching(pool, tick, address, value, limit, *, uid=4):
    state = unpack(pool.nodes[uid].mem[:48])
    found = []
    for code in ALPHABET:
        char = chr(code)
        if char == pool.input_tape[tick]:
            continue
        digest = sha256(bytes(flat(pool.step_fn(state, char)))).digest()
        if (int.from_bytes(digest[:8], "big") % 27 == 0
                and int.from_bytes(digest[8:16], "big") % 92 == address
                and int.from_bytes(digest[16:24], "big") % 3 == value):
            found.append(char)
            if len(found) == limit:
                break
    return found


def replace(pool, tick, char):
    tape = pool.input_tape
    pool._input_tape = tape[:tick] + char + tape[tick + 1:]
    pool.__dict__.pop("input_tape_sha256", None)


def follow(prefix, plan):
    first_char, second_char, first_address, second_address = plan
    name = "control" if first_char is None else f"pulse_{ord(first_char):04x}_{ord(second_char):04x}"
    pool = deepcopy(prefix)
    if first_char:
        replace(pool, FIRST, first_char)
        replace(pool, SECOND, second_char)
    assert pool.nodes[4].ptr == TARGET and pool.nodes[4].pc == 0
    for tick in range(FIRST, WRITE + 1):
        pool.step(tick)
    checks = [c for c in pool.copy_checks if c["tick"] == WRITE and c["writer"] == 4
              and c["recipient"] == 5 and c["ptr"] == TARGET]
    assert len(checks) == 1
    witness = checks[0]
    assert witness["actual_read"] == bool(first_char)
    if first_char:
        assert witness["source"]["tick"] == FIRST and witness["source"]["op"] == 1
        assert any(e["tick"] == SECOND and e["uid"] == 4 and e["pc"] == 1 and e["next_pc"] == 2
                   for e in pool.flow_events)
    for tick in range(WRITE + 1, END + 1):
        pool.step(tick)
        if 4 not in pool.nodes:
            break
    result = audit(pool, tick)
    return dict(run_id=name, tape_sha=pool.input_tape_sha256, first_char=first_char,
                second_char=second_char, first_gate_address=first_address,
                second_gate_address=second_address, observed_through=tick,
                verified_write_at_56519=witness["actual_read"],
                actual_source_tick=witness["source"]["tick"],
                actual_source_op=witness["source"]["op"], **result)


def main():
    tape = list(build_tape())
    for tick in PULSES:
        tape[tick] = "β"
    tape[52005], tape[52065], tape[CUT], tape[PULSE] = "兛", "媟", "Η", "甲"
    prefix = ProductProbe("".join(tape))
    for tick in range(FIRST):
        prefix.step(tick)
    assert tuple(prefix.nodes[4].mem[52:56]) == (2, 0, 1, 0)
    plans = [(None, None, None, None)]
    for first, second in ORDERS:
        selected = 0
        for char in matching(prefix, FIRST, *first, limit=6):
            trial = deepcopy(prefix)
            replace(trial, FIRST, char)
            trial.step(FIRST)
            assert trial.nodes[4].pc == 1 and trial.nodes[4].ptr == TARGET
            candidates = matching(trial, SECOND, *second, limit=1)
            if candidates:
                plans.append((char, candidates[0], first[0], second[0]))
                selected += 1
            if selected == 2:
                break
    assert len(plans) > 1
    with ProcessPoolExecutor(max_workers=4) as workers:
        runs = list(workers.map(follow, [prefix] * len(plans), plans))
    assert runs[0]["seal"] is None and runs[0]["observed_program_sources"] == 0
    write_bundle(Path(__file__).resolve().parents[1] / "tests", dict(runs=runs, tables={}),
                 prefix="uid4_first_verified_copy_screen_")


if __name__ == "__main__":
    main()
