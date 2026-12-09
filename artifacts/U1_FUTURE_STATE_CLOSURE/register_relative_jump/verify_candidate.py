#!/usr/bin/env python3
"""§60 REGISTER-RELATIVE-JUMP — Codex engineering verification (read-only wrt candidate).

Verifies, without changing the candidate formula, the frozen base, or any natural
experiment condition:
  1. independent profile record (not an alias of the frozen native profile)
  2. native registry does NOT contain the candidate profile (candidate is not main base)
  3. same-class checkpoint capture/restore round-trip + cross-type rejection
  4. CSV / memory-matrix round-trip via existing state_matrix interface
  5. raw event/ledger readability on a bounded real run (engineering smoke, NOT the
     §60 scientific comparison, which is gated on D's pass)
  6. NON-INTERFERENCE: with the candidate's relative target forced to the base
     formula ((pc+1+arg)%11), the intercept machinery reproduces frozen U1
     byte-for-byte on full state + all ledgers (flow_events observation keys aside)
  7. source identity (sha256 of candidate files + frozen input prefix)

Run from repository root:
  PYTHONPATH=mathematics:engineering/interfaces:bases/U1/G14J/source \
    python3 artifacts/U1_FUTURE_STATE_CLOSURE/register_relative_jump/verify_candidate.py
"""
from __future__ import annotations
import hashlib, json, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
for p in (ROOT, ROOT / "bases/U1/G14J/source", ROOT / "mathematics", ROOT / "engineering/interfaces"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from asm_core.bootstrap import BootstrapPool
import engineering.candidates.u1_register_jump as uj
from engineering.candidates.u1_register_jump import RegisterRelativeJumpPool, PROFILE
from engineering.profiles.registry import PROFILES, resolve_profile
from checkpoint import capture_checkpoint, restore_checkpoint, write_checkpoint, read_checkpoint
from state_matrix import capture_node_tables, write_table, read_memory_csv, MEMORY_FIELDS

HERE = Path(__file__).resolve().parent
INPUT = HERE / "input" / "u1_switch_shuffle51042_prefix68488.txt"
SEED = "021200211200222202210201111101000121220222101102"
OBS_KEYS = {"jump_reg", "base_next_pc"}
NODE_FIELDS = ("uid", "parent", "gen", "mem", "born", "live", "pc", "ptr",
               "reg", "child", "halt", "fault")


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def make(cls, budget, tape):
    return cls(SEED, capacity=3, ttl=40000, input_tape=tape, budget=budget,
               input_law="widened", reference=False)


def ledger(pool):
    names = ('events', 'trace', 'flow_events', 'provenance', 'copy_checks',
             'generic_writes', 'soft_events', 'branches', 'blocks', 'validated',
             'selfwrites_all', 'removals' if False else 'removed')
    out = {}
    for n in names:
        v = getattr(pool, n, None)
        if isinstance(v, (list, tuple, set)):
            out[n] = v
    return out


def strip_obs(flow):
    return [{k: v for k, v in e.items() if k not in OBS_KEYS} for e in flow]


def phys_attr(key, value):
    """Normalize one instance attribute to its comparable physical form.

    Class identity lives on the class, not the instance; the only legitimate
    cross-class differences are (a) the candidate's two observation keys in
    flow_events and (b) skip of the bound step_fn (class-level). Everything
    else must match byte-for-byte when the intercept is forced to the base
    formula.
    """
    if key == "rng":
        return value.getstate()
    if key == "step_fn":
        return None
    if key == "flow_events":
        return strip_obs(value)
    if key == "nodes":
        return {u: tuple(getattr(n, f) for f in NODE_FIELDS) for u, n in value.items()}
    return value


def physical_mismatch(a, b):
    va, vb = vars(a), vars(b)
    return [k for k in sorted(set(va) | set(vb))
            if phys_attr(k, va.get(k)) != phys_attr(k, vb.get(k))]


def main():
    results = {}

    # ---- 1. profile record ----
    p = make(RegisterRelativeJumpPool, 12, "乙丙丁甲" * 3)
    rec = p.profile_record()
    results["profile_record"] = rec
    assert rec["profile"] == PROFILE, rec
    assert rec["configuration_matches_defaults"] is False
    assert rec["parent_profile"] == "historical-bootstrap-path-b", rec

    # ---- 2. candidate is NOT a native registered profile ----
    results["registry"] = dict(native=list(PROFILES), candidate_in_native=PROFILE in PROFILES)
    assert PROFILE not in PROFILES, "candidate must not be registered as native base"
    resolve_profile("U1/G14-J/historical-bootstrap-path-b")  # native still resolves
    results["registry"]["native_u1_resolves"] = True

    # ---- 3. checkpoint round-trip + cross-type rejection ----
    a = make(RegisterRelativeJumpPool, 12, "乙丙丁甲" * 3)
    for t in range(5):
        a.step(t)
    cp = capture_checkpoint(a, run_id="candidate-verify")
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        write_checkpoint(td / "cp.json", cp)
        b = make(RegisterRelativeJumpPool, 12, "乙丙丁甲" * 3)
        restore_checkpoint(b, read_checkpoint(td / "cp.json"))
        assert capture_checkpoint(b, run_id="rt") == capture_checkpoint(a, run_id="rt")
        # continue both to confirm full-state future equivalence
        for t in range(5, 12):
            a.step(t); b.step(t)
            assert capture_checkpoint(a, run_id="pair") == capture_checkpoint(b, run_id="pair")
        base = make(BootstrapPool, 12, "乙丙丁甲" * 3)
        rejected_base = False
        try:
            restore_checkpoint(base, cp)
        except Exception:
            rejected_base = True
    results["checkpoint"] = dict(roundtrip_equal=True, continue_equal=True,
                                 base_rejects_candidate_checkpoint=rejected_base)
    assert rejected_base

    # ---- 4. CSV / memory matrix round-trip ----
    c = make(RegisterRelativeJumpPool, 12, "乙丙丁甲" * 3)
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

    # ---- 5. raw ledger readability on a bounded ENGINEERING smoke run ----
    tape = INPUT.read_text(encoding="utf-8")
    smoke_n = 600
    s = make(RegisterRelativeJumpPool, smoke_n, tape[:smoke_n])
    for t in range(smoke_n):
        s.step(t)
    led = ledger(s)
    readable = all(isinstance(v, (list, tuple, set)) for v in led.values())
    json.dumps({"events": list(s.events), "flow": list(s.flow_events)[:5]})  # serializable
    births_smoke = sum(1 for e in s.events if isinstance(e, tuple) and e and e[0] == "BIRTH")
    results["smoke_run"] = dict(ticks=smoke_n, streams=sorted(led), readable=readable,
                                births_diagnostic_only=births_smoke)
    assert readable

    # ---- 6. NON-INTERFERENCE: intercept machinery reproduces frozen U1 at base target ----
    # Forcing the candidate's relative target to the base formula ((pc+1+arg)%11)
    # must make the two pools physically indistinguishable. Class identity
    # (pool_class/pool_mro/profile_record emitted by capture_checkpoint) is NOT
    # physics, so we compare instance attributes directly, normalizing rng to its
    # state, nodes to their fields, and flow_events minus the candidate's two
    # observation keys.
    real_jt = uj.jump_target
    uj.jump_target = lambda pc, arg, reg: (pc + 1 + arg) % 11  # base formula, harness-local
    try:
        n = 400
        base = make(BootstrapPool, n, tape[:n])
        cand = make(RegisterRelativeJumpPool, n, tape[:n])
        first_div, first_keys = None, []
        for t in range(n):
            base.step(t); cand.step(t)
            bad = physical_mismatch(base, cand)
            if bad:
                first_div, first_keys = t, bad; break
        flow_equal = strip_obs(base.flow_events) == strip_obs(cand.flow_events)
        nodes_equal = phys_attr("nodes", base.nodes) == phys_attr("nodes", cand.nodes)
        rng_equal = base.rng.getstate() == cand.rng.getstate()
        next_tick_equal = base._next_tick == cand._next_tick
        lb, lc = ledger(base), ledger(cand)
        other_ledgers_equal = all(lb.get(k) == lc.get(k) for k in lb if k != "flow_events")
    finally:
        uj.jump_target = real_jt
    results["non_interference"] = dict(
        ticks=n, physical_first_divergence_tick=first_div, mismatch_attrs=first_keys,
        full_attr_equivalence=(first_div is None), nodes_equal=nodes_equal,
        rng_equal=rng_equal, next_tick_equal=next_tick_equal,
        flow_events_equal_ignoring_obs=flow_equal, other_ledgers_equal=other_ledgers_equal,
        note="candidate target forced to base formula (pc+1+arg)%11 at the harness;"
             " compared all instance attrs with rng->getstate, nodes->fields,"
             " flow_events minus observation keys {jump_reg,base_next_pc}")
    assert first_div is None, first_keys
    assert flow_equal and nodes_equal and rng_equal and next_tick_equal and other_ledgers_equal

    # ---- 7. source identity ----
    cand_files = ["engineering/candidates/register_jump.py",
                  "engineering/candidates/u1_register_jump.py",
                  "engineering/candidates/test_register_jump.py",
                  "engineering/candidates/test_register_jump_pool.py",
                  "engineering/candidates/retention_projection.py"]
    results["source_identity"] = {
        "candidate_files_sha256": {f: sha256_file(ROOT / f) for f in cand_files},
        "input_prefix_sha256": sha256_file(INPUT),
        "input_prefix_scalars": len(tape),
        "interfaces_sha256": {f.name: sha256_file(f)
                              for f in (ROOT / "engineering/interfaces").glob("*.py")},
        "mathematics_matrix_ops_sha256": sha256_file(ROOT / "mathematics/matrix_ops.py"),
    }

    results["verdict"] = "READY_FOR_D"
    out = HERE / "evidence" / "verify_candidate.json"
    out.write_text(json.dumps(results, indent=1, ensure_ascii=False))
    print(json.dumps({k: results[k] for k in
                      ("verdict", "profile_record", "registry", "checkpoint", "csv_matrix",
                       "smoke_run", "non_interference")}, indent=1, ensure_ascii=False))
    print(f"\nsource_identity -> {out}")


if __name__ == "__main__":
    main()
