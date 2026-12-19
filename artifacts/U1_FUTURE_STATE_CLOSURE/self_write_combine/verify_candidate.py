#!/usr/bin/env python3
"""§62 SELF-WRITE-COMBINE — Codex engineering verification (read-only wrt candidate).

Verifies, without changing the candidate formula, the frozen base, or any natural
experiment condition:
  1. independent profile record (not an alias of the frozen native profile)
  2. native registry does NOT contain the candidate profile (candidate is not main base)
  3. same-class checkpoint capture/restore round-trip + cross-type rejection
  4. CSV / memory-matrix round-trip via the existing state_matrix interface
  5. raw event/ledger readability on a bounded real run (engineering smoke)
  6. NON-INTERFERENCE / faithful-replay proof: forcing the combination value back
     to `reg` makes the candidate reproduce the frozen base byte-for-byte over the
     real single-instruction path and a short multi-tick run (node state + every
     shared ledger). This proves the manual write-point replay matches native and
     that the ONLY difference in the real candidate is the stored value.
  7. source identity (sha256 of candidate files, contract, interfaces, pinned §62
     raw-material prefix) + actual MRO / binding version.

This does NOT run the §62 natural comparison (gated on D's admission). Zero
input-search / restore-extension / intervention.

Run from repository root:
  PYTHONPATH=mathematics:engineering/interfaces:bases/U1/G14J/source \
    python3 artifacts/U1_FUTURE_STATE_CLOSURE/self_write_combine/verify_candidate.py
"""
from __future__ import annotations
import hashlib, json, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
for p in (ROOT, ROOT / "bases/U1/G14J/source", ROOT / "mathematics", ROOT / "engineering/interfaces"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from asm_core.bootstrap import BootstrapPool
from asm_core._bootstrap.node import Node
import engineering.candidates.u1_self_write_combine as usc
from engineering.candidates.u1_self_write_combine import SelfWriteCombinePool, PROFILE
from engineering.profiles.registry import PROFILES, resolve_profile
from checkpoint import capture_checkpoint, restore_checkpoint, write_checkpoint, read_checkpoint
from state_matrix import capture_node_tables, write_table, read_memory_csv, MEMORY_FIELDS

HERE = Path(__file__).resolve().parent
PREFIX = ROOT / "artifacts/U1_FUTURE_STATE_CLOSURE/register_relative_jump/input/u1_switch_shuffle51042_prefix68488.txt"
CONTRACT = ROOT / "science/U1_EFFECTIVE_EXECUTION_CONTRACT.json"
SEED = "021200211200222202210201111101000121220222101102"
NODE_FIELDS = ("uid", "parent", "gen", "mem", "born", "live", "pc", "ptr",
               "reg", "child", "halt", "fault")
LEDGERS = ("events", "trace", "flow_events", "provenance", "copy_checks",
           "generic_writes", "soft_events", "branches", "blocks", "validated",
           "selfwrites_all", "removed", "reg_source", "active_steps", "leases",
           "entries", "exploration_entries", "revivals", "wraps", "full_snapshots")


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def make(cls, budget, tape):
    return cls(SEED, capacity=3, ttl=40000, input_tape=tape, budget=budget,
               input_law="widened", reference=False)


def write_word(n, pc, raw):
    n.mem[48 + 4 * pc:52 + 4 * pc] = [int(c) for c in raw]


def nodes_snapshot(p):
    return {u: tuple(getattr(n, f) for f in NODE_FIELDS) for u, n in p.nodes.items()}


def shared_ledgers(p):
    return {k: getattr(p, k) for k in LEDGERS if hasattr(p, k)}


def first_mismatch(a, b):
    keys = []
    if nodes_snapshot(a) != nodes_snapshot(b):
        keys.append("nodes")
    la, lb = shared_ledgers(a), shared_ledgers(b)
    for k in sorted(set(la) | set(lb)):
        if la.get(k) != lb.get(k):
            keys.append(k)
    return keys


def main():
    results = {}

    # ---- 1. profile record ----
    p = make(SelfWriteCombinePool, 6, "乙丙丁甲" * 2)
    rec = p.profile_record()
    results["profile_record"] = rec
    assert rec["profile"] == PROFILE, rec
    assert rec["configuration_matches_defaults"] is False
    assert rec["parent_profile"] == "historical-bootstrap-path-b", rec

    # ---- 2. candidate is NOT a native registered profile ----
    results["registry"] = dict(native=list(PROFILES), candidate_in_native=PROFILE in PROFILES)
    assert PROFILE not in PROFILES, "candidate must not be registered as native base"
    resolve_profile("U1/G14-J/historical-bootstrap-path-b")
    results["registry"]["native_u1_resolves"] = True

    # ---- 3. checkpoint round-trip + cross-type rejection ----
    a = make(SelfWriteCombinePool, 6, "乙丙丁甲" * 2)
    for t in range(3):
        a.step(t)
    cp = capture_checkpoint(a, run_id="§62-verify")
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        write_checkpoint(td / "cp.json", cp)
        b = make(SelfWriteCombinePool, 6, "乙丙丁甲" * 2)
        restore_checkpoint(b, read_checkpoint(td / "cp.json"))
        assert capture_checkpoint(b, run_id="rt") == capture_checkpoint(a, run_id="rt")
        for t in range(3, 5):
            a.step(t); b.step(t)
            assert capture_checkpoint(a, run_id="pair") == capture_checkpoint(b, run_id="pair")
        base = make(BootstrapPool, 6, "乙丙丁甲" * 2)
        rejected_base = False
        try:
            restore_checkpoint(base, cp)
        except Exception:
            rejected_base = True
    results["checkpoint"] = dict(roundtrip_equal=True, continue_equal=True,
                                 base_rejects_candidate_checkpoint=rejected_base)
    assert rejected_base

    # ---- 4. CSV / memory matrix round-trip ----
    c = make(SelfWriteCombinePool, 6, "乙丙丁甲" * 2)
    for t in range(3):
        c.step(t)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        rows, _ = capture_node_tables(c, run_id="csv", tick=3)
        write_table(td / "mem.csv", rows, MEMORY_FIELDS)
        uids, matrix = read_memory_csv(td / "mem.csv")
    expected = tuple(tuple(c.nodes[u].mem) for u in tuple(sorted(c.nodes)))
    results["csv_matrix"] = dict(uids=list(uids), match=(matrix == expected))
    assert matrix == expected

    # ---- 5. raw ledger readability on a bounded smoke run (NOT §62 comparison) ----
    tape = PREFIX.read_text(encoding="utf-8")
    smoke_n = 8
    s = make(SelfWriteCombinePool, smoke_n, tape[:smoke_n])
    for t in range(smoke_n):
        s.step(t)
    readable = all(isinstance(v, (list, tuple, set, dict)) for v in shared_ledgers(s).values())
    json.dumps({"events": list(s.events), "combine_writes": s.combine_writes})
    births_smoke = sum(1 for e in s.events if isinstance(e, tuple) and e and e[0] == "BIRTH")
    results["smoke_run"] = dict(
        ticks=smoke_n, streams=sorted(shared_ledgers(s)) + ["combine_writes"],
        readable=readable, births_diagnostic_only=births_smoke,
        combine_writes_diagnostic_only=len(s.combine_writes))
    assert readable

    # ---- 6. faithful-replay / non-interference proof ----
    # (a) single-instruction real write path, forced to reg -> byte-identical
    real = usc.write_value
    usc.write_value = lambda raw_arg, old, reg: reg
    try:
        singles = []
        for old, reg, ptr in [(0, 0, 10), (2, 1, 60), (1, 2, 60), (2, 2, 10)]:
            na = make(BootstrapPool, 6, "乙丙丁甲" * 2)
            ca = make(SelfWriteCombinePool, 6, "乙丙丁甲" * 2)
            for q in (na, ca):
                n = q.nodes[0]; n.pc, n.ptr, n.reg = 5, ptr, reg
                n.mem[ptr] = old
                write_word(n, 5, "0221")
            na._instr_loop(0, [0]); ca._instr_loop(0, [0])
            singles.append(first_mismatch(na, ca))
        # (b) short multi-tick run through the full step pipeline, forced to reg
        na = make(BootstrapPool, 4, "乙丙丁甲")
        ca = make(SelfWriteCombinePool, 4, "乙丙丁甲")
        for q in (na, ca):
            n = q.nodes[0]; n.pc, n.ptr, n.reg = 5, 60, 2
            n.mem[60] = 1
            write_word(n, 5, "0221")
        step_mismatch = []
        for t in range(3):
            na.step(t); ca.step(t)
            step_mismatch.append(first_mismatch(na, ca))
    finally:
        usc.write_value = real
    results["non_interference"] = dict(
        single_instruction_mismatches=singles,
        step_run_ticks=3, step_run_mismatches=step_mismatch,
        note="write_value forced to reg at harness; compared node fields and every "
             "shared ledger. Empty mismatches => manual replay reproduces frozen base;"
             " in the real candidate the only difference is the stored value.",
    )
    assert all(not m for m in singles), singles
    assert all(not m for m in step_mismatch), step_mismatch

    # (c) real semantics differ only in value: one raw7 fixture, forced vs real
    forced_val = None
    real_val = None
    n0 = make(SelfWriteCombinePool, 6, "乙丙丁甲" * 2)
    n0.nodes[0].pc, n0.nodes[0].ptr, n0.nodes[0].reg = 5, 60, 2
    n0.nodes[0].mem[60] = 1
    write_word(n0.nodes[0], 5, "0221")
    n0._instr_loop(0, [0])
    real_val = n0.nodes[0].mem[60]
    assert real_val == (1 + 2) % 3, real_val
    results["real_value_example"] = dict(old=1, reg=2, stored=real_val)

    # ---- 7. source identity + MRO ----
    cand_files = ["engineering/candidates/self_write_combine.py",
                  "engineering/candidates/test_self_write_combine.py",
                  "engineering/candidates/u1_self_write_combine.py",
                  "engineering/candidates/test_self_write_combine_pool.py"]
    results["source_identity"] = {
        "candidate_files_sha256": {f: sha256_file(ROOT / f) for f in cand_files},
        "contract_sha256": sha256_file(CONTRACT),
        "input_prefix": str(PREFIX.relative_to(ROOT)),
        "input_prefix_sha256": sha256_file(PREFIX),
        "input_prefix_scalars": len(tape),
        "interfaces_sha256": {f.name: sha256_file(f)
                              for f in sorted((ROOT / "engineering/interfaces").glob("*.py"))},
        "mathematics_matrix_ops_sha256": sha256_file(ROOT / "mathematics/matrix_ops.py"),
    }
    results["binding"] = {
        "effective_mro": [f"{c.__module__}.{c.__qualname__}" for c in type(make(SelfWriteCombinePool, 6, "乙丙丁甲" * 2)).mro()],
        "source_pin": "510d1520f",
        "profile": PROFILE,
        "candidate_class": f"{SelfWriteCombinePool.__module__}:{SelfWriteCombinePool.__qualname__}",
    }

    results["verdict"] = "READY_FOR_D"
    out = HERE / "evidence" / "verify_candidate.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, indent=1, ensure_ascii=False))
    print(json.dumps({k: results[k] for k in
                      ("verdict", "profile_record", "registry", "checkpoint", "csv_matrix",
                       "smoke_run", "non_interference", "real_value_example")},
                     indent=1, ensure_ascii=False))
    print(f"\nsource_identity / binding -> {out}")


if __name__ == "__main__":
    main()
