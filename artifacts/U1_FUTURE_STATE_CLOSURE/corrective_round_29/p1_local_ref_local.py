#!/usr/bin/env python3
"""P1(a): frozen-historical local/ref_local input-class witness and control.

decisions/U1_FUTURE_STATE_CLOSURE.md sec.29 P1(a). The frozen historical 48-trit
law consumes a character ``ch`` only through ``(n mod 3**7, b)`` where
``n = int(UTF8(ch), big)`` and ``b = 8*len(UTF8(ch))`` (see
``asm_core/_bootstrap/input_domain.py``). Two facts must be demonstrated on REAL
characters with a fixed (c, w):

  W  same ``n mod 2187`` but DIFFERENT ``b``  -> law output DIFFERS
     (so residue alone is NOT a sufficient input class: the contract must carry b).
  C  same ``(n mod 2187, b)`` but DIFFERENT character -> law output IDENTICAL
     (so the (residue, b) equivalence class is genuinely interchangeable).

Both ``local`` and ``ref_local`` must agree on every evaluated char (transcription
guard). Every evaluated char's codepoint, UTF-8 encoding, sigma, c, w, and both
outputs are saved.

local/ref_local call budget: <= 10000 (this fixture makes a handful). Zero
real-machine steps.

Run (historical-source PYTHONPATH):
    PYTHONPATH=bases/U1/G14J/source python3 \
        artifacts/U1_FUTURE_STATE_CLOSURE/corrective_round_29/p1_local_ref_local.py
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "bases/U1/G14J/source"))

from asm_core._bootstrap.law import local, ref_local  # noqa: E402
from asm_core._bootstrap.input_domain import (  # noqa: E402
    encode_char, is_scalar, sigma,
)

C = [0, 1, 2, 1, 0, 2, 1]     # fixed 7-trit cell state
W = [1, 2, 0, 1, 2, 0, 1]     # fixed 7-trit neighbourhood (nonzero, varied)
CALLS = {"local": 0, "ref_local": 0}
CALL_CAP = 10000


def _guard():
    if CALLS["local"] + CALLS["ref_local"] >= CALL_CAP:
        raise RuntimeError(f"local/ref_local call budget exceeded: {CALLS}")


def evaluate(ch):
    _guard()
    out_l = tuple(local(C, W, ch))
    CALLS["local"] += 1
    _guard()
    out_r = tuple(ref_local(C, W, ch))
    CALLS["ref_local"] += 1
    n, b = encode_char(ch)
    s = sigma(ch)
    return {
        "codepoint": ord(ch),
        "codepoint_hex": "U+%04X" % ord(ch),
        "utf8_hex": ch.encode("utf-8").hex(),
        "n_mod_2187": s.residue,
        "b": s.bit_len,
        "local": list(out_l),
        "ref_local": list(out_r),
        "local_equals_ref": out_l == out_r,
    }


def find_witnesses():
    """Scan ascending scalars for a same-residue/different-b pair and a
    same-(residue,b)/different-char pair."""
    per_residue = {}       # residue -> {b: first_cp}
    per_class = {}         # (residue, b) -> [cp, ...]
    witness = None         # (ch_a, ch_b) same residue, different b
    control = None         # (ch_a, ch_b) same (residue,b), different char
    for cp in range(0x110000):
        if not is_scalar(cp):
            continue
        ch = chr(cp)
        s = sigma(ch)
        key = (s.residue, s.bit_len)
        # control: second distinct codepoint in the same class
        if control is None and key in per_class and per_class[key][0] != cp:
            control = (chr(per_class[key][0]), ch)
        per_class.setdefault(key, [cp])
        # witness: same residue, different b
        slot = per_residue.setdefault(s.residue, {})
        other = next((bb for bb in slot if bb != s.bit_len), None)
        if witness is None and other is not None:
            witness = (chr(slot[other]), ch)
        slot.setdefault(s.bit_len, cp)
        if witness is not None and control is not None:
            break
    return witness, control


def main():
    witness, control = find_witnesses()
    if witness is None or control is None:
        print(json.dumps({"status": "FAIL", "reason": "witness/control not found"}))
        return 1

    wa = evaluate(witness[0])
    wb = evaluate(witness[1])
    ca = evaluate(control[0])
    cb = evaluate(control[1])

    witness_ok = (
        wa["n_mod_2187"] == wb["n_mod_2187"]
        and wa["b"] != wb["b"]
        and wa["codepoint"] != wb["codepoint"]
        and wa["local"] != wb["local"]
        and wa["local_equals_ref"] and wb["local_equals_ref"]
    )
    control_ok = (
        ca["n_mod_2187"] == cb["n_mod_2187"]
        and ca["b"] == cb["b"]
        and ca["codepoint"] != cb["codepoint"]
        and ca["local"] == cb["local"]
        and ca["local_equals_ref"] and cb["local_equals_ref"]
    )
    overall = "PASS" if (witness_ok and control_ok) else "FAIL"
    report = {
        "fixture": "P1_LOCAL_REF_LOCAL",
        "law": "asm_core._bootstrap.law (frozen historical, sigma=(n mod 2187, b))",
        "c": C,
        "w": W,
        "witness_same_residue_different_b": {"char_a": wa, "char_b": wb,
                                             "output_differs": wa["local"] != wb["local"],
                                             "ok": witness_ok},
        "control_same_class_different_char": {"char_a": ca, "char_b": cb,
                                              "output_equal": ca["local"] == cb["local"],
                                              "ok": control_ok},
        "calls": CALLS,
        "call_cap": CALL_CAP,
        "budget_ok": CALLS["local"] + CALLS["ref_local"] <= CALL_CAP,
        "overall": overall,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if overall == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
