"""ENV-U1 frozen 48-trit local law, reimplemented from the archived rule tape.

The local law advances a cell state ``c`` (7 trits) against a neighbourhood
``w`` (7 trits) under one input character ``ch``. It consumes ``ch`` only via

    (n, b) = encode_char(ch)      # n = UTF-8 bytes as big int, b = 8*len(bytes)

so two characters with the same ``sigma(ch) = (n mod 3**7, b)`` are exactly
interchangeable here (see ``input_domain``).

Two implementations are provided:

  ``local``      -- statement order as in the archived tape (``b77t``);
  ``ref_local``  -- same arithmetic, independently ordered (``addr``/``j``
                    hoisted, ``total`` instead of ``x``).

They must agree bit-for-bit on every input; the test runner asserts this over
the full class table and random neighbourhoods. Agreement is a transcription
guard, not a proof of the law: the law itself is frozen upstream.
"""
from __future__ import annotations

from typing import Sequence, Tuple

from .input_domain import encode_char

TRITS: int = 7


def local(c: Sequence[int], w: Sequence[int], ch: str) -> Tuple[int, ...]:
    """Advance cell ``c`` under neighbourhood ``w`` and input ``ch`` (7+7 -> 14).

    Returns ``nc + nw`` (7 new cell trits followed by 7 new neighbourhood trits).
    """
    n, b = encode_char(ch)
    q = c[c[0] % 7]
    mode = (c[1] + w[1]) % 3
    shift = 1 + c[2] % 3
    carry = 0
    nw = []
    for i in range(TRITS):
        x = (1 << b) * w[i] + ((n + q) // (3 ** i)) % 3 + carry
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


def ref_local(c: Sequence[int], w: Sequence[int], ch: str) -> Tuple[int, ...]:
    """Independent-ordering twin of ``local``; must agree on every input."""
    n, b = encode_char(ch)
    q = c[c[0] % 7]
    mode = (c[1] + w[1]) % 3
    shift = 1 + c[2] % 3
    addr = (c[0] + c[2]) % 7
    j = (n + w[0] + c[0]) % 3
    carry = 0
    nw = []
    for i in range(TRITS):
        total = (1 << b) * w[i] + ((n + q) // (3 ** i)) % 3 + carry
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
