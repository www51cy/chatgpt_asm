#!/usr/bin/env python3
"""§63 SELF-WRITE-COMBINE-V2 — Codex dynamic engineering verification (read-only wrt candidate).

Verifies A's V2 candidate (CombineWritePoint inserted immediately above Pool via
C3, all native wrappers preserved) WITHOUT changing the candidate formula, the
frozen base, or any natural-experiment condition.

Sections
  A. source identity (sha256 of V2 files, algebra, contract, interfaces, matrix_ops,
     pinned §62 raw-material prefix) + actual Python MRO / binding / profile.
  B. reuse the 6 inherited pure-algebra tests (0 engine).
  C. registry: candidate profile is NOT a native base; native U1 still resolves.
  D. loop-level READ-source witness: genuine READ sets reg_source, then a real
     raw0221 self WRITE to a program address combines (old+reg)%3; copy_checks
     records actual_read=True as a SOURCE record only (writer==recipient, so no
     validated rule); the combined material is then re-read (successor consumption).
  E. checkpoint round-trip with a NON-EMPTY combine_writes ledger + continue +
     native cross-type rejection; CSV / memory-matrix round-trip.
  F. NON-INTERFERENCE: forcing the combination value back to `reg` makes the
     candidate reproduce the frozen base byte-for-byte across a 3-tick step run
     (state law + gate + scheduler + all wrappers). Proves the only real
     difference is the stored value.
  G. auditable attempt ledger: direct single-UID _instr_loop count and full-step
     count, with hard caps (single 72 here; combined with A's 56 suite = 128
     total; step 64). Failures are charged the same as passes.

This does NOT run the §63 natural comparison (gated on D). Zero input-search /
restore-extension / intervention / natural step.

Run from repository root:
  PYTHONPATH=.:mathematics:engineering/interfaces:bases/U1/G14J/source \
    python3 -B artifacts/U1_FUTURE_STATE_CLOSURE/self_write_combine/v2/verify_v2.py
"""
from __future__ import annotations
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
for p in (ROOT, ROOT / "bases/U1/G14J/source", ROOT / "mathematics",
          ROOT / "engineering/interfaces"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from asm_core.bootstrap import BootstrapPool
import engineering.candidates.u1_self_write_combine_v2 as usc2
from engineering.candidates.u1_self_write_combine_v2 import (
    SelfWriteCombinePoolV2, PROFILE)
from engineering.candidates.test_self_write_combine_pool import (
    make, write_word, LEDGERS, snapshot)
from engineering.candidates.test_self_write_combine import AlgebraTests
from engineering.profiles.registry import PROFILES, resolve_profile
from checkpoint import (capture_checkpoint, restore_checkpoint,
                        write_checkpoint, read_checkpoint)
from state_matrix import (capture_node_tables, write_table,
                          read_memory_csv, MEMORY_FIELDS)

PREFIX = ROOT / "artifacts/U1_FUTURE_STATE_CLOSURE/register_relative_jump/input/u1_switch_shuffle51042_prefix68488.txt"
CONTRACT = ROOT / "science/U1_EFFECTIVE_EXECUTION_CONTRACT.json"

# ---- auditable attempt ledger (§63 budget) ----
ATTEMPT = {"single_slot": 0, "step": 0}
SINGLE_CAP = 72   # remaining single-UID _instr_loop budget after A's 56 fixtures (=128 total)
STEP_CAP = 64


def exec_single(p, uid=0, t=0):
    ATTEMPT["single_slot"] += 1
    if ATTEMPT["single_slot"] > SINGLE_CAP:
        raise RuntimeError("single-slot attempt cap exhausted")
    p._instr_loop(t, [uid])


def do_step(p, t):
    ATTEMPT["step"] += 1
    if ATTEMPT["step"] > STEP_CAP:
        raise RuntimeError("step attempt cap exhausted")
    p.step(t)


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    out = {}

    # ---- A. source identity + MRO ----
    cand_files = [
        "engineering/candidates/self_write_combine.py",
        "engineering/candidates/test_self_write_combine.py",
        "engineering/candidates/u1_self_write_combine_v2.py",
        "engineering/candidates/test_self_write_combine_v2.py",
        "artifacts/U1_FUTURE_STATE_CLOSURE/self_write_combine/verify_v2_splice.py",
        "artifacts/U1_FUTURE_STATE_CLOSURE/self_write_combine/evidence/manager_v2_static.json",
    ]
    probe = make(SelfWriteCombinePoolV2, budget=1, tape="乙")
    mro = [f"{c.__module__}.{c.__qualname__}" for c in type(probe).mro()]
    out["source_identity"] = {
        "candidate_files_sha256": {f: sha256_file(ROOT / f) for f in cand_files},
        "contract_sha256": sha256_file(CONTRACT),
        "input_prefix": str(PREFIX.relative_to(ROOT)),
        "input_prefix_sha256": sha256_file(PREFIX),
        "input_prefix_scalars": len(PREFIX.read_text(encoding="utf-8")),
        "interfaces_sha256": {f.name: sha256_file(f)
                              for f in sorted((ROOT / "engineering/interfaces").glob("*.py"))},
        "mathematics_matrix_ops_sha256": sha256_file(ROOT / "mathematics/matrix_ops.py"),
    }
    out["binding"] = {
        "effective_mro": mro,
        "source_pin": "510d1520f",
        "profile": PROFILE,
        "candidate_class": f"{SelfWriteCombinePoolV2.__module__}:{SelfWriteCombinePoolV2.__qualname__}",
    }
    # CombineWritePoint must sit immediately above Pool; all native wrappers intact.
    base_mro = [f"{c.__module__}.{c.__qualname__}" for c in BootstrapPool.__mro__]
    idx_pool = mro.index("asm_core._bootstrap.pool.Pool")
    out["mro_check"] = {
        "candidate_mro_minus_insertions": [c for c in mro
                                           if c not in (
                                               "engineering.candidates.u1_self_write_combine_v2.SelfWriteCombinePoolV2",
                                               "engineering.candidates.u1_self_write_combine_v2.CombineWritePoint")] == base_mro,
        "combine_write_point_directly_above_pool":
            mro[idx_pool - 1].endswith("CombineWritePoint"),
        "instr_loop_not_in_candidate_dict":
            "_instr_loop" not in SelfWriteCombinePoolV2.__dict__,
    }
    assert out["mro_check"]["candidate_mro_minus_insertions"]
    assert out["mro_check"]["combine_write_point_directly_above_pool"]
    assert out["mro_check"]["instr_loop_not_in_candidate_dict"]

    # ---- B. reuse 6 inherited pure-algebra tests (0 engine) ----
    res = unittest.TestResult()
    unittest.TestLoader().loadTestsFromTestCase(AlgebraTests).run(res)
    out["algebra"] = {"tests_run": res.testsRun, "failures": len(res.failures),
                      "errors": len(res.errors), "ok": res.wasSuccessful()}
    assert res.wasSuccessful() and res.testsRun == 6

    # ---- C. registry ----
    out["registry"] = dict(native=list(PROFILES), candidate_in_native=PROFILE in PROFILES)
    assert PROFILE not in PROFILES, "candidate must not be a native base"
    resolve_profile("U1/G14-J/historical-bootstrap-path-b")
    rec = probe.profile_record()
    out["profile_record"] = rec
    assert rec["profile"] == PROFILE
    assert rec["parent_profile"] == "historical-bootstrap-path-b"
    assert rec["configuration_matches_defaults"] is False

    # ---- D. loop-level READ-source program-write witness ----
    # node0 ptr=60 (program addr), old trit at addr 60 = 1.
    # pc0 READ "0100" -> reg=mem[60]=1, reg_source set.
    # pc1 WRITE "0221" -> combine (old+reg)%3=(1+1)%3=2 written to mem[60].
    # pc2 READ "0100" -> reg=mem[60]=2 (successor re-read of combined material).
    w = make(SelfWriteCombinePoolV2)
    n = w.nodes[0]
    n.pc, n.ptr, n.reg = 0, 60, 0
    n.mem[60] = 1
    write_word(n, 0, "0100")
    write_word(n, 1, "0221")
    write_word(n, 2, "0100")
    exec_single(w)           # READ
    read_reg = n.reg
    read_source = dict(w.reg_source[0])
    exec_single(w)           # WRITE 0221
    cw = w.combine_writes[-1]
    cc = w.copy_checks[-1]
    prov = w.provenance[-1]
    combined = n.mem[60]
    validated_after_write = set(w.validated)
    exec_single(w)           # READ again (consumption)
    consumed_reg = n.reg
    out["read_source_witness"] = dict(
        read_reg=read_reg, read_source=read_source,
        combine_old=cw["old"], combine_entry_reg=cw["entry_reg"],
        combine_value=cw["value"], combine_reg_source=cw["reg_source"],
        combined_mem60=combined, combine_formula_ok=combined == (cw["old"] + cw["entry_reg"]) % 3,
        old_was_effective=combined != cw["entry_reg"],
        provenance_new=prov["new"], provenance_selfwrite=prov["selfwrite"],
        copy_check_actual_read=cc["actual_read"], copy_check_writer_eq_recipient=(cc["writer"] == cc["recipient"]),
        validated_unchanged=(validated_after_write == set()),
        consumed_reg=consumed_reg, consumption_ok=(consumed_reg == combined),
        note="actual_read=True is a SOURCE record only; self write (writer==recipient) adds no validated rule.",
    )
    assert read_reg == 1 and read_source["op"] == 1 and read_source["ptr"] == 60
    assert cw["old"] == 1 and cw["entry_reg"] == 1 and cw["value"] == 2
    assert combined == 2 and combined == (cw["old"] + cw["entry_reg"]) % 3
    assert combined != cw["entry_reg"]          # the OLD (content) trit mattered
    assert prov["new"] == 2 and prov["selfwrite"] == 1
    assert cc["actual_read"] is True and cc["writer"] == cc["recipient"]
    assert validated_after_write == set()       # no cross-UID validated rule added
    assert consumed_reg == combined             # combined material is re-consumable

    # ---- D2. independent native 3-fetch preservation (D block #1) ----
    def _probe(cls):
        class Probe(cls):
            def __init__(self, *a, **kw):
                super().__init__(*a, **kw)
                self.fetch_log = []

            def _fetch_code(self, nn, pc):
                r = super()._fetch_code(nn, pc)
                self.fetch_log.append((nn.uid, pc, tuple(r)))
                return r
        return Probe
    NativeP, CandP = _probe(BootstrapPool), _probe(SelfWriteCombinePoolV2)
    fa = make(NativeP)
    fb = make(CandP)
    for q in (fa, fb):
        qn = q.nodes[0]
        qn.pc, qn.ptr, qn.reg = 0, 60, 2
        qn.mem[60] = 1
        write_word(qn, 0, "0221")
    exec_single(fa)          # native
    exec_single(fb)          # candidate
    out["fetch_count"] = dict(
        native_fetches=len(fa.fetch_log), candidate_fetches=len(fb.fetch_log),
        fetch_log_equal=(fa.fetch_log == fb.fetch_log),
        leases_equal=(fa.leases == fb.leases),
        native_mem60=fa.nodes[0].mem[60], candidate_mem60=fb.nodes[0].mem[60],
        note="V2 goes through LocalFlow+TraceCombined+Pool fetch path: 3 real fetches, "
             "identical to native; with old=1,reg=2 the native stores reg=2 while the "
             "candidate stores (1+2)%3=0 -> the only difference is the stored value.")
    assert len(fa.fetch_log) == 3 and len(fb.fetch_log) == 3
    assert fa.fetch_log == fb.fetch_log
    assert fa.leases == fb.leases
    assert fa.nodes[0].mem[60] == 2 and fb.nodes[0].mem[60] == 0

    # ---- E1. checkpoint round-trip with non-empty combine_writes ----
    a = make(SelfWriteCombinePoolV2)
    an = a.nodes[0]
    an.pc, an.ptr, an.reg = 0, 60, 2
    an.mem[60] = 1
    write_word(an, 0, "0221")
    do_step(a, 0)                 # executes 0221 -> mem[60]=(1+2)%3=0, combine_writes len 1
    assert len(a.combine_writes) == 1 and a.nodes[0].mem[60] == 0
    cp = capture_checkpoint(a, run_id="§63-v2")
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        write_checkpoint(td / "cp.json", cp)
        b = make(SelfWriteCombinePoolV2)
        restore_checkpoint(b, read_checkpoint(td / "cp.json"))
        assert capture_checkpoint(b, run_id="rt") == capture_checkpoint(a, run_id="rt")
        assert b.combine_writes == a.combine_writes and len(b.combine_writes) == 1
        for t in range(1, 3):
            do_step(a, t); do_step(b, t)
            assert capture_checkpoint(a, run_id="pair") == capture_checkpoint(b, run_id="pair")
        rejected = False
        try:
            restore_checkpoint(make(BootstrapPool), cp)
        except TypeError:
            rejected = True
    out["checkpoint"] = dict(roundtrip_equal=True, continue_equal=True,
                             combine_ledger_len=len(a.combine_writes),
                             combine_ledger_preserved=(b.combine_writes == a.combine_writes),
                             native_rejects_candidate_checkpoint=rejected)
    assert rejected

    # ---- E2. CSV / memory-matrix round-trip ----
    c = make(SelfWriteCombinePoolV2)
    for t in range(3):
        do_step(c, t)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        rows, _ = capture_node_tables(c, run_id="csv", tick=3)
        write_table(td / "mem.csv", rows, MEMORY_FIELDS)
        uids, matrix = read_memory_csv(td / "mem.csv")
    expected = tuple(tuple(c.nodes[u].mem) for u in tuple(sorted(c.nodes)))
    out["csv_matrix"] = dict(uids=list(uids), match=(matrix == expected))
    assert matrix == expected

    # ---- F. non-interference: forced identity through full step pipeline ----
    real = usc2.write_value
    usc2.write_value = lambda raw_arg, old, reg: reg
    try:
        na = make(BootstrapPool)
        ca = make(SelfWriteCombinePoolV2)
        for q in (na, ca):
            qn = q.nodes[0]
            qn.pc, qn.ptr, qn.reg = 0, 60, 2
            qn.mem[60] = 1
            write_word(qn, 0, "0221")
        mism = []
        for t in range(3):
            do_step(na, t); do_step(ca, t)
            diffs = []
            if snapshot(na) != snapshot(ca):
                diffs.append("nodes")
            for k in LEDGERS:
                if getattr(na, k) != getattr(ca, k):
                    diffs.append(k)
            mism.append(diffs)
    finally:
        usc2.write_value = real
    out["non_interference"] = dict(
        step_ticks=3, step_mismatches=mism,
        note="write_value forced to reg at harness; native vs candidate compared over node "
             "fields and every shared ledger (combine_writes excluded, candidate-only). "
             "Empty mismatches => V2 with all native wrappers reproduces the frozen base "
             "byte-for-byte; the real candidate differs only in the stored value.")
    assert all(not m for m in mism), mism
    # real semantics differ only in value
    rn = make(SelfWriteCombinePoolV2)
    r = rn.nodes[0]
    r.pc, r.ptr, r.reg = 0, 60, 2
    r.mem[60] = 1
    write_word(r, 0, "0221")
    exec_single(rn)
    out["real_value_example"] = dict(old=1, entry_reg=2, stored=r.mem[60])
    assert r.mem[60] == (1 + 2) % 3

    # ---- G. attempt ledger ----
    out["attempt_ledger"] = dict(
        verify_v2_harness=dict(ATTEMPT),
        a_fixture_suite=dict(single_slot=56, step=0,
                             basis="deterministic static plan == actual, 0 failures"),
        total_single_slot=ATTEMPT["single_slot"] + 56,
        total_step=ATTEMPT["step"],
        caps=dict(single_slot_total=128, step_total=64),
        within_budget=(ATTEMPT["single_slot"] + 56 <= 128 and ATTEMPT["step"] <= 64),
    )
    assert out["attempt_ledger"]["within_budget"]

    out["verdict"] = "READY_FOR_D"
    ev = HERE / "evidence" / "verify_v2.json"
    ev.parent.mkdir(parents=True, exist_ok=True)
    ev.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps({k: out[k] for k in (
        "verdict", "mro_check", "algebra", "registry", "read_source_witness",
        "checkpoint", "csv_matrix", "non_interference", "real_value_example",
        "attempt_ledger")}, indent=1, ensure_ascii=False))
    print(f"\nsource_identity / binding -> {ev}")


if __name__ == "__main__":
    main()
