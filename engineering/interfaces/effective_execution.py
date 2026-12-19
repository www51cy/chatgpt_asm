"""Read-only effective-execution semantics for the frozen U1 G14-J path-b engine.

Task E6-U1-SEMANTICS (CURRENT/decisions §53). This module is a *pure external
decoder*: it encodes the raw-word -> op/arg -> effective-word rules, the local
control-flow arithmetic, LOAD address selection and the distributed-gate field
derivation exactly as extracted in ``science/U1_EFFECTIVE_EXECUTION_CONTRACT.json``.

It is deliberately independent of the engine:

* it imports nothing from ``bases/U1`` and never calls ``_fetch_code``;
* it never mutates a pool or any machine state;
* it does NOT reproduce the engine's native side effects (e.g. the copy-lease
  extension that a real ``_fetch_code`` performs when a protection key is
  active). Those must be observed on a real pool; this module is the reference
  the real fetch is checked against, not a substitute for it.

The rules are invariant under the frozen defaults only
(``_MECHANISMS`` of ``bootstrap.py``); alternate mechanisms / laws / MRO are
out of scope and not guaranteed here.
"""
from __future__ import annotations

import hashlib
from typing import Iterable, Sequence

N = 92          # state_len(48) + program_len(44)
K = 11          # instruction slots in the program band
STATE_LEN = 48
PROGRAM_BASE = 48
WORD_TRITS = 4

OPS = {
    0: "ALLOC", 1: "READ", 2: "WRITE", 3: "NEXT", 4: "SEAL",
    5: "HALT", 6: "LOAD", 7: "BRANCH", 8: "JUMP",
}
# op3/7/8 are handled inline by LocalFlowPool._instr_loop -> flow_events only.
FLOW_OPS = frozenset({3, 7, 8})


class DecodeError(ValueError):
    """Raised on a raw word that is not exactly four trits in {0,1,2}."""


def _is_trit(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool) and v in (0, 1, 2)


def validate_word(raw) -> tuple:
    """Return the four trits of ``raw`` or raise ``DecodeError`` (strict)."""
    if isinstance(raw, str):
        if len(raw) != WORD_TRITS or any(c not in "012" for c in raw):
            raise DecodeError(f"raw word must be 4 chars of 0/1/2, got {raw!r}")
        return tuple(int(c) for c in raw)
    trits = tuple(raw)
    if len(trits) != WORD_TRITS:
        raise DecodeError(f"raw word must be 4 trits, got {len(trits)}")
    for i, v in enumerate(trits):
        if not _is_trit(v):
            raise DecodeError(f"trit[{i}] must be int in {{0,1,2}}, got {v!r}")
    return trits


def decode_raw(raw) -> tuple:
    """(a,b,c,d) -> (op=3a+b, raw_arg=3c+d). Pure, no normalization."""
    a, b, c, d = validate_word(raw)
    return 3 * a + b, 3 * c + d


def normalize_arg(op: int, raw_arg: int) -> int:
    """Effective argument under ``normalize_operands=True`` (frozen default)."""
    if not _is_trit(op // 3) or op not in OPS:
        raise DecodeError(f"op out of range: {op!r}")
    if not 0 <= raw_arg <= 8:
        raise DecodeError(f"raw_arg out of range: {raw_arg!r}")
    if op == 2:            # WRITE -> child(0)/self(1)
        return raw_arg % 2
    if op == 3:            # NEXT -> (0,2,3)[raw_arg % 3]
        return (0, 2, 3)[raw_arg % 3]
    return raw_arg


def _arg_trits(eff_arg: int) -> tuple:
    if not 0 <= eff_arg <= 8:
        raise DecodeError(f"effective arg out of range: {eff_arg!r}")
    return eff_arg // 3, eff_arg % 3


def effective_word(op: int, eff_arg: int) -> str:
    """Encode an (op, effective arg) back to a 4-trit string (a b c d)."""
    c, d = _arg_trits(eff_arg)
    return f"{op // 3}{op % 3}{c}{d}"


def native_stream(op: int) -> str:
    return "flow_events" if op in FLOW_OPS else "trace"


def decode_effective(raw) -> dict:
    """Full raw -> effective record for one word."""
    trits = validate_word(raw)
    raw_str = "".join(str(t) for t in trits)
    op, raw_arg = decode_raw(trits)
    eff = normalize_arg(op, raw_arg)
    return {
        "raw": raw_str,
        "op": op,
        "raw_arg": raw_arg,
        "effective_arg": eff,
        "effective_word": effective_word(op, eff),
        "operation": OPS[op],
        "native_stream": native_stream(op),
    }


def all_words() -> list:
    """The 81 unique raw words with their effective decode (sorted by raw)."""
    out = []
    for a in (0, 1, 2):
        for b in (0, 1, 2):
            for c in (0, 1, 2):
                for d in (0, 1, 2):
                    out.append(decode_effective((a, b, c, d)))
    return out


# ---- local control flow (LocalFlowPool, relative_flow/local_next) --------------

def next_ptr(ptr: int, mem0_5: Sequence[int], eff_arg: int) -> tuple:
    """NEXT: returns (new_ptr, outcome). eff 0->+1, 2->content addr, 3->0."""
    if not 0 <= ptr < N:
        raise ValueError(f"ptr out of range: {ptr!r}")
    if len(mem0_5) < 5:
        raise ValueError("need mem[0:5] for NEXT content addressing")
    if eff_arg == 0:
        return (ptr + 1) % N, "increment"
    if eff_arg == 2:
        return (sum(mem0_5[i] * 3 ** i for i in range(5))) % N, "content_address"
    if eff_arg == 3:
        return 0, "zero"
    return None, "fault"


def branch_next(pc: int, reg, eff_arg: int) -> tuple:
    """BRANCH: returns (hit, next_pc). hit iff reg==0; relative arg."""
    if not 0 <= pc < K:
        raise ValueError(f"pc out of range: {pc!r}")
    hit = reg == 0
    return hit, ((pc + 1 + eff_arg) % K if hit else (pc + 1) % K)


def jump_next(pc: int, eff_arg: int) -> int:
    if not 0 <= pc < K:
        raise ValueError(f"pc out of range: {pc!r}")
    return (pc + 1 + eff_arg) % K


# ---- LOAD address selection ---------------------------------------------------

def load_address(eff_arg: int, ptr: int) -> int:
    """LOAD: address = eff_arg if eff_arg<=7 else ptr. (record ptr != address)"""
    if not 0 <= eff_arg <= 8:
        raise DecodeError(f"effective arg out of range: {eff_arg!r}")
    return eff_arg if eff_arg <= 7 else ptr


# ---- distributed gate fields --------------------------------------------------

def gate_fields(mem48: Sequence[int]) -> dict:
    """SHA256(bytes(48 trits)) -> trigger/address/value, per DistributedGatePool."""
    if len(mem48) != STATE_LEN:
        raise ValueError(f"gate preimage must be 48 trits, got {len(mem48)}")
    for i, v in enumerate(mem48):
        if not _is_trit(v):
            raise ValueError(f"state48[{i}] not a trit: {v!r}")
    d = hashlib.sha256(bytes(mem48)).digest()
    return {
        "digest": d.hex(),
        "trigger": int.from_bytes(d[0:8], "big") % 27 == 0,
        "address": int.from_bytes(d[8:16], "big") % N,
        "value": int.from_bytes(d[16:24], "big") % 3,
    }


def classify_gate(trigger: bool, protection: bool, active_key: bool,
                  leased: bool, old, value) -> str:
    """Pure gate outcome label matching the contract's four outcome branches.

    ``trigger`` from gate_fields; ``active_key`` whether a validated key is
    active for the node; ``leased`` whether the derived address is in that
    key's lease. Returns NO_TRIGGER / BLOCKED / SAME_VALUE / CHANGED.
    """
    if not trigger:
        return "NO_TRIGGER"
    blocked = bool(protection and active_key and leased and old != value)
    if blocked:
        return "BLOCKED"
    return "SAME_VALUE" if old == value else "CHANGED"


CONTRACT_VERSION = "1.0"
