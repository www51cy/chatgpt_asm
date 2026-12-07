#!/usr/bin/env python3
"""Minimal standalone reproduction of the depth-12 faithful copy lineage.

One pure ``asm_core.BootstrapPool``: one 48-trit content seed, a 44-zero
program, a single widened-law tape.  The ONLY construction choice is that the
character at tape index 28000 is "甲"; every other scalar is the ambient
"丙"*2000 + "你好，世界！ABC😀" stream.  No subclass, no injected program, no
pointer advance, no protection.

Output: one line per BIRTH with the same-address faithful-transfer coverage
(44/44 = genuine read-copy of all 44 program cells) and the verified depth
(only extended when coverage==44 and the parent is already verified).

Expected: max verified depth = 12 via the spine 0->1->3->4->...->13; uid2 is a
depth-2 sibling dead-end; uid14 covers only 14/44 (value-equal but
actual_read=False, i.e. coincidence, not a read-copy channel) and is rejected.

Run: cd urd_lab/asm && python3 -m asm_core.tests.reproduce_d12
  or: cd urd_lab/asm && PYTHONPATH=$PWD python3 asm_core/tests/reproduce_d12.py
"""
from __future__ import annotations

from asm_core import BootstrapPool

SEED = "021200211200222202210201111101000121220222101102"
TEXT = "你好，世界！ABC😀"
BUDGET = 160000
PREFIX = 2000
PREFIX_CHAR = "丙"
INJECT_TICK = 28000
INJECT_CHAR = "甲"


def repeat(text: str, count: int) -> str:
    return (text * ((count + len(text) - 1) // len(text)))[:count]


def build_tape() -> str:
    base = PREFIX_CHAR * PREFIX + repeat(TEXT, BUDGET - PREFIX)
    return base[:INJECT_TICK] + INJECT_CHAR + base[INJECT_TICK + 1:]


def coverage(pool, uid, parent, birth_tick, program) -> int:
    """Same-address faithful transfer: 44 cells read from the parent's true
    source and written into the child with matching value."""
    last = {w["ptr"]: w for w in pool.provenance
            if w["recipient"] == uid and w["writer"] == parent
            and w["tick"] < birth_tick}
    checks = {(c["ptr"], c["tick"]) for c in pool.copy_checks
              if c["recipient"] == uid and c["writer"] == parent
              and c["actual_read"] and c["tick"] < birth_tick}
    return sum(p in last and last[p]["new"] == program[p - 48]
               and (p, last[p]["tick"]) in checks for p in range(48, 92))


def main() -> int:
    tape = build_tape()
    pool = BootstrapPool(SEED, input_tape=tape, budget=len(tape),
                         capacity=3, ttl=40000, input_law="widened")
    last_tick = -1
    for last_tick in range(len(tape)):
        pool.step(last_tick)
        if not any(n.live for n in pool.nodes.values()):
            break

    depth = {0: 0}
    print(f"{'birth':>8} {'parent':>6} {'child':>6} {'cov':>4} {'depth':>5}")
    for event in pool.events:
        if event[0] != "BIRTH":
            continue
        _, birth_tick, parent, uid, _gen, program = event
        cov = coverage(pool, uid, parent, birth_tick, program)
        if cov == 44 and parent in depth:
            depth[uid] = depth[parent] + 1
        print(f"{birth_tick:>8} {parent:>6} {uid:>6} {cov:>4} "
              f"{str(depth.get(uid, '-')):>5}")

    print(f"\nlast live tick = {last_tick}")
    print("MAX VERIFIED DEPTH =", max(depth.values()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
