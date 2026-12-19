"""Instruction-set decode for the 44-trit program band.

Program band starts at ``mem[48]``; instruction ``pc`` occupies the 4 trits at
``mem[48 + 4*pc : 52 + 4*pc]``. The four trits ``(a,b,c,d)`` give
``op = 3a+b`` and ``arg = 3c+d`` (0..8 each).
"""
from __future__ import annotations

from typing import Sequence, Tuple

from .constants import K, N

PROGRAM_BASE: int = N - 44  # == 48


def decode_code(code: Sequence[int]) -> Tuple[int, int]:
    """Decode 4 instruction trits into ``(op, arg)``."""
    if len(code) != 4:
        raise ValueError(f"instruction needs 4 trits, got {len(code)}")
    return 3 * code[0] + code[1], 3 * code[2] + code[3]


def decode_instruction(mem: Sequence[int], pc: int) -> Tuple[int, int]:
    """Decode the instruction at program counter ``pc`` in a full cell ``mem``."""
    if not 0 <= pc < K:
        raise IndexError(f"pc {pc} out of range [0,{K})")
    opcell = PROGRAM_BASE + 4 * pc
    return decode_code(mem[opcell:opcell + 4])
