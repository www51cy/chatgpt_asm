"""Frozen machine constants and program encodings.

A cell is 92 trits: 48 state trits (``mem[:48]``, the S/Extended state the local
law advances) followed by 44 program trits (``mem[48:]``, 11 instructions of 4
trits each). Instruction trits ``(a,b,c,d)`` decode as ``op = 3a+b``,
``arg = 3c+d``.

These values are transcribed from the archived rule tape, not invented here.
The test runner re-derives the encoded program string and asserts it.
"""
from __future__ import annotations

import hashlib
from typing import Iterable, Sequence, Tuple

N: int = 92          # cell size in trits
K: int = 11          # instructions per cell
W: int = 4           # trits per instruction

LETTERS: str = "甲乙丙丁"


def enc(op: int, arg: int) -> Tuple[int, int, int, int]:
    """Encode one ``(op, arg)`` instruction into 4 trits."""
    return (op // 3, op % 3, arg // 3, arg % 3)


def encode(insts: Iterable[Tuple[int, int]]) -> Tuple[int, ...]:
    """Encode a sequence of ``(op, arg)`` into a 4*len trit tuple."""
    return tuple(v for op, arg in insts for v in enc(op, arg))


# Engineered 11-instruction program (the reference machine).
PROGRAM: Tuple[int, ...] = encode([
    (6, 5), (3, 2), (2, 1), (8, 4), (3, 3), (0, 0),
    (1, 0), (2, 0), (3, 0), (4, 0), (5, 0),
])

# Single-trit perturbation of PROGRAM at instruction W*5 (an early fault).
_BROKEN = list(PROGRAM)
_BROKEN[W * 5] = 1
BROKEN: Tuple[int, ...] = tuple(_BROKEN)


def _code(s: str) -> Tuple[int, ...]:
    out = tuple(int(c) for c in s)
    if len(out) != N - 48:
        raise ValueError(f"program code must be 44 trits, got {len(out)}")
    return out


# Archived program codes (44 trits each), used as founder programs.
T_CODE: Tuple[int, ...] = PROGRAM
V1_CODE: Tuple[int, ...] = _code(
    "20021002020122111010000001000200100011001200"
)
W_CODE: Tuple[int, ...] = _code(
    "20121002020122111010000001000200100011000200"
)
B_CODE: Tuple[int, ...] = BROKEN
ZERO_CODE: Tuple[int, ...] = tuple(0 for _ in range(N - 48))


def end_hash(events: Sequence[object]) -> str:
    """The world fingerprint: ``sha256(repr(events))``."""
    return hashlib.sha256(repr(events).encode()).hexdigest()
