#!/usr/bin/env python3
"""§67 RESULT-RELAY — Codex bounded engineering verification (read-only wrt candidate).

Verifies A's committed candidate ``ResultRelayPool`` / ``relay_step`` /
``relay_reference_step`` / ``relay_coordinates`` WITHOUT changing the candidate
formula, the frozen base, or any natural-experiment condition.

Scope (per MANAGER.md §67):
  - candidate fixtures + reference agreement: the committed test_pool already
    runs 12 candidate + 12 reference ticks (the allowed 24-tick smoke); the
    committed suite is executed here and its result recorded.
  - actual MRO and profile record; candidate widened-only guard.
  - same-candidate checkpoint restore + continue; reject base<->candidate cross
    restore; CSV / memory-matrix round-trip.
  - complete-machine structural check: (i) with the relay delta forced to the
    identity at the harness, the candidate reproduces the native widened base
    byte-for-byte over real ticks (non-interference); (ii) with the real relay,
    each pool's mem[0:48] advances exactly by its own step law, and at tick 0
    (shared pre-state) the candidate differs from native only at {c6_i} u {T_i}
    with the exact snapshot delta, rule and program unchanged.
  - frozen manifest / CI mirror for the U1 G14-J job and the register-jump
    fixtures (logged separately; these add 0 to the candidate step budget).

Budget: the harness's own pool steps are capped at 64. The committed test
suite's 24-tick smoke is counted separately. No natural comparison, no 68488
run, no input search, no intervention.
"""
from __future__ import annotations
import hashlib
import itertools
import json
import random
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
for p in (ROOT, ROOT / "bases/U1/G14J/source", ROOT / "mathematics",
          ROOT / "engineering/interfaces"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from asm_core.state import candidate_step, reference_step, unpack, flat
from asm_core.bootstrap import BootstrapPool
import engineering.candidates.u1_result_relay as urr
from engineering.candidates.result_relay import relay_coordinates
from engineering.candidates.u1_result_relay import (
    ResultRelayPool, relay_step, relay_reference_step, PROFILE)
from engineering.profiles.registry import PROFILES, resolve_profile
from checkpoint import (capture_checkpoint, restore_checkpoint,
                        write_checkpoint, read_checkpoint)
from state_matrix import (capture_node_tables, write_table,
                          read_memory_csv, MEMORY_FIELDS)

PREFIX = ROOT / "artifacts/U1_FUTURE_STATE_CLOSURE/register_relative_jump/input/u1_switch_shuffle51042_prefix68488.txt"

STEP = {"count": 0}
STEP_CAP = 64
TAPE = PREFIX.read_text(encoding="utf-8")[:8]
# seed whose T = rule = (2,2,2) so the relay mask is fully live at tick 0
SEED = "021200211200222202210201111101000121220222" + "222222"
assert len(SEED) == 48
RELAY_COORDS = {6, 20, 34, 42, 43, 44}   # c6 of each 14-trit section, then T


def do_step(p, t):
    STEP["count"] += 1
    if STEP["count"] > STEP_CAP:
        raise RuntimeError("step cap exhausted")
    p.step(t)


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def relay_expect(old_state48, ch):
    """Pure-algebra ground truth for one tick (0 machine steps)."""
    old = unpack(tuple(old_state48))
    native = candidate_step(old, ch)
    assert native == reference_step(old, ch), "frozen widened candidate!=reference"
    actual = relay_step(old, ch)
    assert actual == relay_reference_step(old, ch), "relay_step != relay_reference_step"
    y = [native.base.sec[i][6] for i in range(3)]
    mask = [int(old.base.T[i] == old.rule[i] == 2) for i in range(3)]
    exp_c6 = [(y[i] + mask[i] * y[(i + 1) % 3]) % 3 for i in range(3)]
    exp_T = [(native.base.T[i] + mask[i] * y[(i + 1) % 3]) % 3 for i in range(3)]
    return dict(mask=mask, y=y, exp_c6=exp_c6, exp_T=exp_T,
                actual48=flat(actual), native48=flat(native))


def pool_snapshot(p):
    """Lossless comparison of the shared pool surface (candidate adds no ledger)."""
    return dict(
        nodes={u: (n.mem[:], n.pc, n.ptr, n.reg, n.live, n.halt, n.fault, n.child)
               for u, n in p.nodes.items()},
        events=list(p.events), provenance=list(p.provenance),
        branches=list(p.branches), selfwrites_all=list(p.selfwrites_all),
        seal_band=list(p.seal_band), removed=list(p.removed),
        parent_map=dict(p.parent_map), validated=set(p.validated),
        leases={k: set(v) for k, v in p.leases.items()}, reg_source=dict(p.reg_source),
        nextid=p.nextid, faults=p.faults, denials=p.denials,
        allocation_attempts=p.allocation_attempts,
    )


def main():
    out = {}

    # ---- A. source identity + MRO + profile binding ----
    cand_files = [
        "engineering/candidates/result_relay.py",
        "engineering/candidates/u1_result_relay.py",
        "engineering/candidates/test_result_relay.py",
        "artifacts/U1_FUTURE_STATE_CLOSURE/result_relay/MANAGER.md",
        "artifacts/U1_FUTURE_STATE_CLOSURE/result_relay/HANDOFF.md",
        "artifacts/U1_FUTURE_STATE_CLOSURE/result_relay/evidence/manager.json",
    ]
    probe = ResultRelayPool(SEED, budget=1, input_tape=TAPE[:1])
    mro = [f"{c.__module__}.{c.__qualname__}" for c in type(probe).mro()]
    base_mro = [f"{c.__module__}.{c.__qualname__}" for c in BootstrapPool.__mro__]
    out["source_identity"] = {
        "candidate_files_sha256": {f: sha256_file(ROOT / f) for f in cand_files},
        "interfaces_sha256": {f.name: sha256_file(f)
                              for f in sorted((ROOT / "engineering/interfaces").glob("*.py"))},
        "frozen_manifest_sha256": sha256_file(ROOT / "bases/U1/G14J_mirror.sha256"),
        "input_prefix_sha256": sha256_file(PREFIX),
        "input_prefix_scalars": len(PREFIX.read_text(encoding="utf-8")),
    }
    out["binding"] = {
        "effective_mro": mro,
        "mro_minus_result_relay_equals_bootstrap_mro": (
            [c for c in mro if not c.endswith("ResultRelayPool")] == base_mro),
        "step_fn_id": f"{relay_step.__module__}:{relay_step.__qualname__}",
        "source_pin": probe.profile_record().get("source_pin"),
        "profile": PROFILE,
        "candidate_class": f"{ResultRelayPool.__module__}:{ResultRelayPool.__qualname__}",
    }
    assert out["binding"]["mro_minus_result_relay_equals_bootstrap_mro"]
    widened_guard = False
    try:
        ResultRelayPool(SEED, budget=1, input_tape="甲", input_law="historical")
    except ValueError:
        widened_guard = True
    assert widened_guard
    out["binding"]["rejects_non_widened_input_law"] = widened_guard

    # ---- B. profile record + registry ----
    rec = probe.profile_record()
    out["profile_record"] = rec
    assert rec["profile"] == PROFILE
    assert rec["parent_profile"] == "historical-bootstrap-path-b"
    assert rec["input_law"] == "widened"
    assert rec["configuration_matches_defaults"] is False
    assert rec["relay_semantics"].startswith("old T=r=2")
    out["registry"] = dict(native=list(PROFILES), candidate_in_native=PROFILE in PROFILES)
    assert PROFILE not in PROFILES
    resolve_profile("U1/G14-J/historical-bootstrap-path-b")

    # ---- C. committed candidate suite (fixtures + 12+12 reference smoke) ----
    import engineering.candidates.test_result_relay as suite
    res = unittest.TestResult()
    unittest.TestLoader().loadTestsFromModule(suite).run(res)
    out["candidate_suite"] = {
        "tests_run": res.testsRun,
        "failures": [str(f[0]) for f in res.failures],
        "errors": [str(e[0]) for e in res.errors],
        "ok": res.wasSuccessful(),
        "smoke_ticks": "12 candidate + 12 reference (test_pool)",
    }
    assert res.wasSuccessful() and res.testsRun == 3

    # ---- D. exhaustive pure-algebra summary (0 machine steps) ----
    triples = list(itertools.product(range(3), repeat=3))
    bad = 0
    for T, r, y in itertools.product(triples, repeat=3):
        z, delta = relay_coordinates(T, r, y)
        for i in range(3):
            e = y[(i + 1) % 3] if (T[i] == r[i] == 2) else 0
            if delta[i] != e or z[i] != (y[i] + e) % 3:
                bad += 1
    out["summary_exhaustive"] = {"combinations": len(triples) ** 3, "bad": bad}
    assert bad == 0

    # ---- E. full-coordinate relay ground truth (0 machine steps) ----
    rng = random.Random(67)
    coord_bad, identity_bad, checked = 0, 0, 0
    for _ in range(512):
        s48 = tuple(rng.randrange(3) for _ in range(48))
        ch = rng.choice("甲乙丙丁Aé🙂")
        g = relay_expect(s48, ch)
        a, b = g["actual48"], g["native48"]
        for k in range(48):
            if k not in RELAY_COORDS and a[k] != b[k]:
                coord_bad += 1
        for i in range(3):
            if a[14 * i + 6] != g["exp_c6"][i] or a[42 + i] != g["exp_T"][i]:
                coord_bad += 1
        if all(m == 0 for m in g["mask"]) and a != b:
            identity_bad += 1
        checked += 1
    out["full_coordinates"] = {"checked": checked, "coordinate_errors": coord_bad,
                               "identity_errors": identity_bad}
    assert coord_bad == 0 and identity_bad == 0

    # ---- F1. non-interference: identity relay => candidate == native ----
    real = urr.relay_coordinates
    urr.relay_coordinates = lambda T, r, y: (tuple(y), (0, 0, 0))
    try:
        na0 = BootstrapPool(SEED, budget=3, input_tape=TAPE[:3], input_law="widened")
        ca0 = ResultRelayPool(SEED, budget=3, input_tape=TAPE[:3])
        id_mism = []
        for t in range(3):
            do_step(na0, t)
            do_step(ca0, t)
            if pool_snapshot(na0) != pool_snapshot(ca0):
                id_mism.append(t)
    finally:
        urr.relay_coordinates = real
    out["non_interference"] = {
        "ticks": 3, "mismatch_ticks": id_mism,
        "note": "relay_coordinates forced to identity at the harness (candidate "
                "source unchanged); native widened == candidate across nodes, "
                "events, provenance, ledgers, relations and counters.",
    }
    assert not id_mism, id_mism

    # ---- F2. real relay: each pool follows its own law; tick-0 structural delta ----
    nat = BootstrapPool(SEED, budget=3, input_tape=TAPE[:3], input_law="widened")
    can = ResultRelayPool(SEED, budget=3, input_tape=TAPE[:3])
    per_tick, law_bad, delta_bad = [], 0, 0
    for t in range(3):
        precondition = list(nat.nodes[0].mem[:48]) == list(can.nodes[0].mem[:48])
        g_n = relay_expect(nat.nodes[0].mem[:48], TAPE[t])
        g_c = relay_expect(can.nodes[0].mem[:48], TAPE[t])
        do_step(nat, t)
        do_step(can, t)
        post_n = list(nat.nodes[0].mem[:48])
        post_c = list(can.nodes[0].mem[:48])
        law_ok = tuple(post_n) == g_n["native48"] and tuple(post_c) == g_c["actual48"]
        if not law_ok:
            law_bad += 1
        # structural delta is only directly comparable where pre-states coincide
        if precondition:
            diff = [k for k in range(48) if post_c[k] != post_n[k]]
            ok = (all(k in RELAY_COORDS for k in diff)
                  and all(post_c[14 * i + 6] == g_n["exp_c6"][i]
                          and post_c[42 + i] == g_n["exp_T"][i] for i in range(3))
                  and post_c[45:48] == post_n[45:48]
                  and can.nodes[0].mem[48:] == nat.nodes[0].mem[48:])
            if not ok:
                delta_bad += 1
            per_tick.append({"tick": t, "shared_prestate": True, "mask": g_n["mask"],
                             "diff_coords": diff, "exact_delta_ok": ok})
        else:
            per_tick.append({"tick": t, "shared_prestate": False,
                             "mask": g_c["mask"], "law_ok": law_ok,
                             "note": "trajectories have legitimately diverged"})
    out["complete_machine_structural"] = {
        "ticks": per_tick, "law_mismatches": law_bad, "structural_delta_bad": delta_bad,
        "relay_fired_ticks": [r["tick"] for r in per_tick if any(r["mask"])],
        "note": "native = BootstrapPool(input_law=widened); each pool's mem[0:48] "
                "advances exactly by its own step law (ALLOC writes no content). "
                "At the shared tick-0 pre-state the candidate differs from native "
                "only at {c6_i} u {T_i} with the exact snapshot delta.",
    }
    assert law_bad == 0 and delta_bad == 0
    assert out["complete_machine_structural"]["relay_fired_ticks"], "relay never fired"

    # ---- G. checkpoint: same-candidate restore+continue; cross-type reject ----
    a = ResultRelayPool(SEED, budget=8, input_tape=TAPE + "甲乙丙丁甲")
    for t in range(3):
        do_step(a, t)
    cp = capture_checkpoint(a, run_id="§67")
    relayed_mem = list(a.nodes[0].mem[:48])
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        write_checkpoint(td / "cp.json", cp)
        b = ResultRelayPool(SEED, budget=8, input_tape=TAPE + "甲乙丙丁甲")
        restore_checkpoint(b, read_checkpoint(td / "cp.json"))
        restored_mem = list(b.nodes[0].mem[:48])
        roundtrip_equal = capture_checkpoint(b, run_id="rt") == capture_checkpoint(a, run_id="rt")
        cont_bad = 0
        for t in range(3, 5):
            do_step(a, t)
            do_step(b, t)
            if capture_checkpoint(a, run_id="pair") != capture_checkpoint(b, run_id="pair"):
                cont_bad += 1
        reject_cand_into_base = False
        try:
            restore_checkpoint(
                BootstrapPool(SEED, budget=8, input_tape=TAPE + "甲乙丙丁甲",
                              input_law="widened"), cp)
        except (TypeError, ValueError):
            reject_cand_into_base = True
        base_cp = capture_checkpoint(
            BootstrapPool(SEED, budget=8, input_tape=TAPE + "甲乙丙丁甲", input_law="widened"),
            run_id="base")
        reject_base_into_cand = False
        try:
            restore_checkpoint(
                ResultRelayPool(SEED, budget=8, input_tape=TAPE + "甲乙丙丁甲"), base_cp)
        except (TypeError, ValueError):
            reject_base_into_cand = True
    out["checkpoint"] = {
        "roundtrip_equal": roundtrip_equal,
        "continue_mismatches": cont_bad,
        "relayed_mem_preserved": relayed_mem == restored_mem,
        "candidate_rejects_native_base_checkpoint": reject_cand_into_base,
        "native_base_rejects_candidate_checkpoint": reject_base_into_cand,
    }
    assert roundtrip_equal and cont_bad == 0
    assert out["checkpoint"]["relayed_mem_preserved"]
    assert reject_cand_into_base and reject_base_into_cand

    # ---- H. CSV / memory-matrix round-trip ----
    c = ResultRelayPool(SEED, budget=3, input_tape=TAPE[:3])
    for t in range(3):
        do_step(c, t)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        rows, _ = capture_node_tables(c, run_id="csv", tick=3)
        write_table(td / "mem.csv", rows, MEMORY_FIELDS)
        uids, matrix = read_memory_csv(td / "mem.csv")
    expected = tuple(tuple(c.nodes[u].mem) for u in tuple(sorted(c.nodes)))
    out["csv_matrix"] = {"uids": list(uids), "match": matrix == expected}
    assert matrix == expected

    # ---- I. attempt ledger ----
    out["attempt_ledger"] = {
        "harness_pool_steps": dict(STEP),
        "cap": STEP_CAP,
        "within_budget": STEP["count"] <= STEP_CAP,
        "committed_suite_smoke_ticks": 24,
        "natural_comparison_ticks": 0,
    }
    assert out["attempt_ledger"]["within_budget"]

    out["verdict"] = "READY_FOR_D"
    ev = HERE / "evidence" / "verify_codex.json"
    ev.parent.mkdir(parents=True, exist_ok=True)
    ev.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: out[k] for k in (
        "verdict", "binding", "profile_record", "candidate_suite",
        "summary_exhaustive", "full_coordinates", "non_interference",
        "complete_machine_structural", "checkpoint", "csv_matrix",
        "attempt_ledger")}, indent=1, ensure_ascii=False))
    print(f"\nevidence -> {ev}")


if __name__ == "__main__":
    main()
