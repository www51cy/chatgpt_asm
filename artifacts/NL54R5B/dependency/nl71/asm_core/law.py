"""Widened-input 48-trit local law (asm_core arbitrary-character universe).

Advances a cell state ``c`` (7 trits) against a neighbourhood ``w`` (7 trits)
under one input character ``ch``. The arithmetic is the SAME as the frozen law,
but the input is consumed as the ENV-U1 UTF-8 integer ``n`` and each of the
three 14-trit sections reads a **different** 7-digit base-3 window of it:

    section k, digit i  =  ((n + q) // 3**(i + 7*k)) % 3      (i in 0..6)

so the three sections collectively read 21 base-3 digits of ``n + q`` (each
section has its own state-dependent q). Section 0 reads digits 0..6, section 1
reads 7..13, and section 2 reads 14..20. This removes the historical sigma
truncation; it does not guarantee different birth outcomes for all characters.

Two orderings are provided — ``local`` and ``ref_local`` — and must agree
bit-for-bit on every input (the test runner asserts this).
"""
from __future__ import annotations

from typing import Sequence, Tuple

from .input_domain import char_params

TRITS: int = 7


def local(c: Sequence[int], w: Sequence[int], ch: str,
          k: int = 0) -> Tuple[int, ...]:
    """Advance cell ``c`` under neighbourhood ``w`` and input ``ch`` (7+7 -> 14).

    ``k`` selects which 7-digit base-3 window of ``n`` this section reads
    (0 for the lowest digits, 1 and 2 for higher windows). Returns ``nc + nw``
    (7 new cell trits followed by 7 new neighbourhood trits).
    """
    n, b = char_params(ch)
    q = c[c[0] % 7]
    mode = (c[1] + w[1]) % 3
    shift = 1 + c[2] % 3
    carry = 0
    nw = []
    scale = 3 ** (7 * k)
    shifted_input = n + q
    for i in range(TRITS):
        digit = (shifted_input // scale) % 3
        scale *= 3
        x = (1 << b) * w[i] + digit + carry
        nw.append(x % 3)
        carry = x // 3
        if (i == 0 and mode == 1) or (i == 1 and mode == 2):
            carry = 0
    j = (n + w[0] + c[0]) % 3
    addr = (c[0] + c[2]) % 7
    nc = []
    for i in range(TRITS):
        d = (nw[i] - w[i]) % 3
        fb = d if d and d == (c[i] - w[i]) % 3 else 0
        nc.append(
            (c[i] + ((1 + c[i] - w[i]) % 3) * c[(i - shift) % 7]
             + (j if i == addr else 0) + fb) % 3
        )
    return tuple(nc + nw)


def ref_local(c: Sequence[int], w: Sequence[int], ch: str,
              k: int = 0) -> Tuple[int, ...]:
    """Independent-ordering twin of ``local``; must agree on every input."""
    n, b = char_params(ch)
    q = c[c[0] % 7]
    mode = (c[1] + w[1]) % 3
    shift = 1 + c[2] % 3
    addr = (c[0] + c[2]) % 7
    j = (n + w[0] + c[0]) % 3
    carry = 0
    nw = []
    for i in range(TRITS):
        digit = ((n + q) // (3 ** (i + 7 * k))) % 3
        total = (1 << b) * w[i] + digit + carry
        nw.append(total % 3)
        carry = total // 3
        if (i == 0 and mode == 1) or (i == 1 and mode == 2):
            carry = 0
    nc = []
    for i in range(TRITS):
        d = (nw[i] - w[i]) % 3
        fb = d if d and d == (c[i] - w[i]) % 3 else 0
        nc.append(
            (c[i] + ((1 + c[i] - w[i]) % 3) * c[(i - shift) % 7]
             + (j if i == addr else 0) + fb) % 3
        )
    return tuple(nc + nw)
