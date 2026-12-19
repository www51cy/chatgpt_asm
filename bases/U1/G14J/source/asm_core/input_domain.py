"""Widened-input domain for the asm_core "arbitrary character" universe.

The frozen asm_vm law consumed a character through ``n = int(UTF8 bytes)`` but
read only its lowest 7 base-3 digits — a bandwidth of ``3**7 = 2187`` that
collapsed all of Unicode into **5876 ``sigma`` classes** (甲 / 例 fell into the
same class and were bit-identical). This core keeps the same UTF-8 integer ``n``
but drops the truncation in the widened branch, reading its full base-3 expansion:

    n = int.from_bytes(ch.encode("utf-8"), "big")
    b = 8 * len(ch.encode("utf-8"))

The local law (``law.py``) lets the three 14-trit sections read three different
7-digit base-3 windows of ``n`` (digits 7k..7k+6). ``n`` is injective in the
scalar and never exceeds ``3**21 = 10,460,353,203`` (max ``n`` for a 4-byte
scalar is 4,103,061,439), so all three windows are actually driven. This removes
the historical sigma truncation; different input parameters do not by themselves
guarantee different observable outcomes. Only single Unicode scalar strings are
admitted (surrogates are rejected by UTF-8 encoding).
"""
from __future__ import annotations

from typing import Tuple


def utf8_bytes(ch: str) -> bytes:
    """UTF-8 bytes of a single-scalar string; reject multi-char input."""
    if not isinstance(ch, str):
        raise TypeError(f"expected str, got {type(ch).__name__}")
    if len(ch) != 1:
        raise ValueError(f"single scalar only; got str of length {len(ch)}")
    return ch.encode("utf-8")


def char_params(ch: str) -> Tuple[int, int]:
    """Return ``(n, b)`` exactly as the widened local law consumes them.

    ``n`` is the ENV-U1 UTF-8 integer (same domain as the frozen law, but the
    widened law reads all 21 base-3 digits of it, not just the lowest 7).
    """
    raw = utf8_bytes(ch)
    return int.from_bytes(raw, "big"), 8 * len(raw)
