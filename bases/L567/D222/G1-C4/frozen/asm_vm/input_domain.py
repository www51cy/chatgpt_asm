"""ENV-U1 arbitrary-character input domain for the frozen local law.

The frozen 48-trit law consumes a character ``ch`` only through

    n = int.from_bytes(UTF8(ch), "big")      (the UTF-8 byte string as a big int)
    b = 8 * len(UTF8(ch))                     (bit length)

and uses only ``n mod 3**7`` and ``b`` (all higher base-3 digits of n are
annihilated by the mod-3**7 residue). Hence the effective equivalence class is

    sigma(ch) = (n mod 3**7, b) = (n mod 2187, 8 * len(UTF8(ch))).

"Arbitrary character input" (Sigma_U) is every legal single Unicode scalar value
(surrogates U+D800..U+DFFF excluded). Multi-scalar strings are NOT in Sigma_U.

This module implements, without importing any audit/package script:
  - faithful ``encode_char`` (n, b) and ``sigma`` (residue, bit_len);
  - the full class table over ALL scalars (representative = smallest code point);
  - the canonical serialisation and its sha256, as specified by
    ENV_U1_PREREGISTRATION.md (sec. 2), rows ``b:residue:codepoint`` sorted by
    (b, residue), ``\\n``-joined, no trailing newline.

The recorded pre-registration values are re-declared as constants below and
asserted by ``verify()`` (and by the test runner). A mismatch means either this
module is wrong or the pre-registration must be revisited -- never silently
"fix" the constant to match a diverging computation.
"""
from __future__ import annotations

import hashlib
from types import MappingProxyType
from typing import Dict, Iterator, Mapping, NamedTuple, Tuple

# --- ENV-U1 pre-registered invariants (ENV_U1_PREREGISTRATION.md sec. 2) -------
MODULUS3_7: int = 3 ** 7  # 2187
NUM_CLASSES: int = 5876
# Immutable: mutating a shared expected-value table would silently move the gate.
CLASS_DISTRIBUTION: Mapping[int, int] = MappingProxyType(
    {8: 128, 16: 1374, 24: 2187, 32: 2187}
)
TABLE_SHA256: str = "2ff0dc8fa6958432a27c612f46963968a7aa16bf236899bc74eb41170f38ba9f"

_SURROGATE_LO: int = 0xD800
_SURROGATE_HI: int = 0xDFFF
_MAX_CP: int = 0x10FFFF


class CharClass(NamedTuple):
    """Effective input class sigma(ch) = (n mod 2187, 8 * utf8_len)."""

    residue: int  # n mod 2187
    bit_len: int  # 8 * len(utf8(ch)) in {8, 16, 24, 32}


def is_scalar(cp: int) -> bool:
    """True iff ``cp`` is a legal Unicode scalar (surrogates excluded)."""
    return 0 <= cp <= _MAX_CP and not (_SURROGATE_LO <= cp <= _SURROGATE_HI)


def utf8_bytes(ch: str) -> bytes:
    """UTF-8 bytes of a single-scalar string; reject multi-char input."""
    if not isinstance(ch, str):
        raise TypeError(f"expected str, got {type(ch).__name__}")
    if len(ch) != 1:
        raise ValueError(
            f"Sigma_U is single scalar only; got str of length {len(ch)}"
        )
    return ch.encode("utf-8")


def encode_char(ch: str) -> Tuple[int, int]:
    """Return ``(n, b)`` exactly as the frozen law consumes them."""
    raw = utf8_bytes(ch)
    return int.from_bytes(raw, "big"), 8 * len(raw)


def sigma(ch: str) -> CharClass:
    """Effective input class of ``ch`` under the frozen law."""
    n, b = encode_char(ch)
    return CharClass(n % MODULUS3_7, b)


def iter_scalars() -> Iterator[str]:
    """Yield every legal single-scalar string in ascending code-point order."""
    for cp in range(_MAX_CP + 1):
        if is_scalar(cp):
            yield chr(cp)


def build_class_table() -> Dict[CharClass, int]:
    """Map each class to its representative (smallest code point).

    Enumerates ALL scalars ascending, so the first code point seen for a class
    is its minimum. Returns a dict with ``len == NUM_CLASSES`` on success.
    """
    table: Dict[CharClass, int] = {}
    for cp in range(_MAX_CP + 1):
        if not is_scalar(cp):
            continue
        key = sigma(chr(cp))
        if key not in table:
            table[key] = cp
    return table


def distribution(table: Dict[CharClass, int]) -> Dict[int, int]:
    """Count classes per ``bit_len`` (8/16/24/32)."""
    counts = {8: 0, 16: 0, 24: 0, 32: 0}
    for key in table:
        if key.bit_len not in counts:
            raise ValueError(f"unexpected bit_len {key.bit_len}")
        counts[key.bit_len] += 1
    return counts


def class_table_rows(table: Dict[CharClass, int] | None = None) -> str:
    """Canonical serialisation: rows ``b:residue:codepoint`` sorted by (b, residue)."""
    if table is None:
        table = build_class_table()
    items = sorted(table.items(), key=lambda kv: (kv[0].bit_len, kv[0].residue))
    return "\n".join(f"{k.bit_len}:{k.residue}:{cp}" for k, cp in items)


def class_table_sha256(table: Dict[CharClass, int] | None = None) -> str:
    """sha256 of ``class_table_rows`` (UTF-8, no trailing newline)."""
    return hashlib.sha256(class_table_rows(table).encode("utf-8")).hexdigest()


def _require(cond: bool, msg: str) -> None:
    """Explicit check that survives ``python -O`` (unlike ``assert``)."""
    if not cond:
        raise AssertionError(msg)


def verify() -> Dict[str, object]:
    """Recompute the class table and check every pre-registered invariant.

    Returns a small report. Raises AssertionError on the first mismatch so a
    failing verification can never be mistaken for a passing one -- including
    under ``python -O``, because checks are explicit ``raise``, not ``assert``.
    """
    table = build_class_table()
    dist = distribution(table)
    sha = class_table_sha256(table)
    _require(len(table) == NUM_CLASSES,
             f"class count {len(table)} != pre-registered {NUM_CLASSES}")
    _require(dist == CLASS_DISTRIBUTION,
             f"distribution {dist} != pre-registered {dict(CLASS_DISTRIBUTION)}")
    _require(sha == TABLE_SHA256,
             f"table sha256 {sha} != pre-registered {TABLE_SHA256}")
    return {
        "classes": len(table),
        "distribution": dist,
        "sha256": sha,
        "rows": class_table_rows(table).count("\n") + 1,
    }
