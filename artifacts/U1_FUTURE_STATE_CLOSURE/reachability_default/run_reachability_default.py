#!/usr/bin/env python3
"""§37 default-lifetime, fixed-input native effective-slot study (one run).

One native BootstrapPool (U1 G14-J historical/candidate, reference=False, default
mechanisms), 48-zero state, 44-zero program, capacity=3, ttl=20000, budget=60000,
default 乙丙丁甲 cycle truncated to 60000 scalars, uid scheduler. Strictly at most
20001 step() calls (tick 0..20000). Observes the actual history from empty program
through ALLOC/reuse/fault/gate-rewrite/revival/effective processing; distinguishes
coarse upper bound A, observed actual slot set V, and unproven future U.

Fixes inherited §35 gate defects (new script; does NOT overwrite §35 evidence):
authoritative 119-file mirror raw-byte gate (zero-step nonzero on mismatch),
item-by-item MRO compare, count-before-call, BaseException -> nonzero with partial
evidence, per-tick immediate certificate-counterexample check.

Run from repo root:
    PYTHONPATH=engineering/interfaces:engineering/observation:bases/U1/G14J:bases/U1/G14J/source \
      python3 artifacts/U1_FUTURE_STATE_CLOSURE/reachability_default/run_reachability_default.py
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = ROOT / "bases/U1/G14J"
for entry in (ROOT / "engineering/interfaces", ROOT / "engineering/observation",
              BASE, BASE / "source"):
    sys.path.insert(0, str(entry))

from asm_core.bootstrap import BootstrapPool  # noqa: E402
from checkpoint import capture_checkpoint, write_checkpoint  # noqa: E402

STATE = "0" * 48
CAP, TTL, BUDGET = 3, 20000, 60000
MAX_STEPS = 20001                      # ticks 0..20000 inclusive
DEFAULT_TAPE = ("乙丙丁甲" * ((BUDGET + 3) // 4))[:BUDGET]
TAPE_SHA = "a4ee9d159a0cb83ea632980fe36dae1f8d15d38419dc714af6a65881c3c86948"
MIRROR = BASE.parent / "G14J_mirror.sha256"
RUN_ID = "reachability-default-bounded"

EXPECTED_MRO = [
    "asm_core.bootstrap.BootstrapPool",
    "asm_core._bootstrap.dataflow_leases.DataflowLeasePool",
    "asm_core._bootstrap.local_flow.LocalFlowPool",
    "asm_core._bootstrap.exploration_entry.ExplorationEntryPool",
    "asm_core._bootstrap.completion_entry.CompletionEntryPool",
    "asm_core._bootstrap.cyclic_construction.CyclicConstructionPool",
    "asm_core._bootstrap.validated_copy_leases.ValidatedCopyLeases",
    "asm_core._bootstrap.verify_transfer.TraceCombined",
    "asm_core._bootstrap.combined_trial.CombinedPool",
    "asm_core._bootstrap.mutation_revival.MutationRevivalPool",
    "asm_core._bootstrap.distributed_gate.DistributedGatePool",
    "asm_core._bootstrap.arms.GatedPool",
    "asm_core._bootstrap.fairpool.FairPool",
    "asm_core._bootstrap.pool.Pool",
    "builtins.object",
]
EXPECTED_STEP_FN = "asm_core._bootstrap.state.candidate_step"


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _head():
    try:
        return subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"],
                                       text=True).strip()
    except Exception:  # noqa: BLE001
        return None


def precheck():
    rep = {}
    # (1) authoritative 119-file mirror: raw bytes + paths
    rows = []
    for line in MIRROR.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        h, p = line.split(None, 1)
        p = p.strip()
        fp = BASE / p
        ex = fp.exists()
        ok = ex and _sha(fp.read_bytes()) == h
        rows.append((p, ex, ok))
    present = [r for r in rows if r[1]]
    absent = [r for r in rows if not r[1]]
    mismatch = [r for r in present if not r[2]]
    rep["mirror"] = dict(entries=len(rows), present=len(present),
                         absent=[a[0] for a in absent],
                         mismatch=[m[0] for m in mismatch])

    # (2) build the single native instance (no step)
    pool = BootstrapPool(STATE, capacity=CAP, budget=BUDGET, ttl=TTL,
                         input_tape=DEFAULT_TAPE, input_law="historical", reference=False)

    actual_mro = [f"{c.__module__}.{c.__qualname__}" for c in type(pool).mro()]
    rep["mro"] = actual_mro
    step_fn = pool.step_fn
    step_id = f"{getattr(step_fn, '__module__', '')}.{getattr(step_fn, '__qualname__', '')}"
    rep["step_fn"] = step_id
    prof = pool.profile_record()
    rep["profile"] = prof

    # (3) tape identity
    tb = DEFAULT_TAPE.encode("utf-8")
    rep["tape"] = dict(len_scalars=len(DEFAULT_TAPE), len_utf8=len(tb),
                       sha256_utf8=_sha(tb),
                       equals_default_generation=(
                           DEFAULT_TAPE == ("乙丙丁甲" * ((BUDGET + 3) // 4))[:BUDGET]))
    rep["initial_state"] = "".join(map(str, pool.initial_state))
    rep["initial_program"] = "".join(map(str, pool.nodes[0].mem[48:]))

    checks = {
        "mirror_119_present": len(rows) == 119 and len(present) == 119,
        "mirror_no_absent": len(absent) == 0,
        "mirror_no_mismatch": len(mismatch) == 0,
        "mro_matches_expected": actual_mro == EXPECTED_MRO,
        "step_fn_candidate": step_id == EXPECTED_STEP_FN,
        "profile_historical": prof.get("input_law") == "historical",
        "profile_reference_false": prof.get("reference") is False,
        "profile_defaults": bool(prof.get("configuration_matches_defaults")),
        "initial_state_ok": rep["initial_state"] == STATE,
        "initial_program_all_zero": all(c == "0" for c in rep["initial_program"]),
        "capacity_ok": pool.capacity == CAP,
        "budget_ok": pool.budget == BUDGET,
        "ttl_ok": pool.ttl == TTL,
        "tape_len_ok": len(DEFAULT_TAPE) == BUDGET and len(tb) == 3 * BUDGET,
        "tape_sha_ok": _sha(tb) == TAPE_SHA,
        "tape_equals_default": rep["tape"]["equals_default_generation"],
        "input_tape_sha_property": pool.input_tape_sha256 == TAPE_SHA,
    }
    rep["checks"] = checks
    rep["ok"] = all(checks.values())
    return rep, pool


def _node_view(n):
    return dict(uid=n.uid, parent=n.parent, gen=n.gen, born=n.born, live=n.live,
                pc=n.pc, ptr=n.ptr, reg=n.reg, child=n.child, halt=n.halt, fault=n.fault,
                mem="".join("N" if v is None else str(v) for v in n.mem))


def _holes(node):
    return [i for i, v in enumerate(node.mem) if v is None]


def _is_legal_pending(pool, node):
    if node.live or not _holes(node):
        return False
    p = pool.nodes.get(node.parent)
    return p is not None and p.child == node.uid


def certificate(pool, uid, s):
    ttl = pool.ttl
    h = min(MAX_STEPS - s, BUDGET - s, len(pool.input_tape) - s)
    row = {"boundary_s": s, "target_uid": uid, "h": h}
    c = pool.nodes.get(uid)
    if c is None:
        row["present"] = False
        return row
    row["present"] = True
    M = _holes(c)
    m = len(M)
    row.update(m=m, c_born=c.born, c_live=c.live)
    p = pool.nodes.get(c.parent)
    if p is None:
        row.update(orphan=True, theorem_A="parent_absent", permanent_A=True)
        return row
    r = p.ptr
    d_p = p.born + ttl
    d_c = c.born + ttl
    row.update(parent_uid=p.uid, parent_child=p.child, orphan=bool(p.child != c.uid),
               r=r, d_p=d_p, d_c=d_c)
    if p.child != c.uid:
        row.update(theorem_A="child_pointer_mismatch", permanent_A=True)
        return row
    A = max(0, min(s + h, d_p, d_c) - s)
    L = 1 if m == 0 else 2 * m + (0 if r in M else 1)
    row.update(A=A, L=L, S=A - L,
               period_not_birthable=bool(A < L),
               permanent_obstruction=bool((min(d_p, d_c) - s) < L),
               earliest_birth_tick_lower_bound=s + L - 1)
    return row


def main():
    out = {"task": "§37 reachability_default", "run_id": RUN_ID}

    static, pool = precheck()
    out["precheck_anchor_head"] = _head()
    out["precheck"] = static
    (HERE / "source_verify.json").write_text(
        json.dumps(static, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    if not static["ok"]:
        out["status"] = "STOPPED_PRECHECK_FAILED_ZERO_STEPS"
        print(json.dumps(out, ensure_ascii=False, indent=2, default=str))
        return 3

    ckpt_dir = HERE / "checkpoints"
    ckpt_dir.mkdir(parents=True, exist_ok=True)
    (HERE / "input_tape.txt").write_text(DEFAULT_TAPE, encoding="utf-8")

    HEADER = ["t", "calls", "live", "pending", "ev_added", "gw_added", "rev_added",
              "u0_present", "u0_pc", "u0_ptr", "u0_fault", "u0_child", "u0_op",
              "u0_reused", "u0_revived", "u1_present", "m1", "A", "L", "S"]

    rows = []
    detail = {"events": [], "gate_writes": [], "revivals": [], "fills": []}
    milestone_ckpt = {}
    seen = set()

    def write_ck(s, tag):
        key = ("s", s)
        if key in seen:
            return
        seen.add(key)
        cp = capture_checkpoint(pool, run_id=RUN_ID)
        write_checkpoint(ckpt_dir / f"checkpoint_s{s:05d}.json", cp)
        milestone_ckpt[tag] = {"s": s, "sha256": cp["sha256"]}

    # initial checkpoint (s0)
    write_ck(0, "initial")
    prev = dict(trace=len(pool.trace), ev=len(pool.events), gw=len(pool.generic_writes),
                rev=len(pool.revivals), faults=pool.faults, reused=pool.reused)
    target_uid = None
    target_s = None
    prev_m1 = None
    pre_step_cert = None
    calls = 0
    stopped = None

    def m_holes(uid):
        n = pool.nodes.get(uid)
        return None if n is None else len(_holes(n))

    for t in range(MAX_STEPS):
        if not any(n.live for n in pool.nodes.values()):
            stopped = f"no_live_before_tick_{t}"
            break
        # pre-step certificate at boundary s=t (if target known)
        pre_step_cert = certificate(pool, target_uid, t) if target_uid is not None else None
        calls += 1                                   # count BEFORE the call
        try:
            pool.step(t)
        except BaseException as exc:                 # noqa: BLE001 - preserve + nonzero
            stopped = f"exception_at_tick_{t}:{type(exc).__name__}:{exc}"
            out["exception"] = stopped
            out["status"] = "STOPPED_EXCEPTION"
            # partial evidence is flushed below
            break
        s = pool._next_tick

        # deltas
        new_trace = pool.trace[prev["trace"]:]
        new_ev = pool.events[prev["ev"]:]
        new_gw = pool.generic_writes[prev["gw"]:]
        new_rev = pool.revivals[prev["rev"]:]
        d_faults = pool.faults - prev["faults"]
        d_reused = pool.reused - prev["reused"]

        u0 = pool.nodes.get(0)
        u0_ops = [e for e in new_trace if e.get("uid") == 0]
        u0_op = u0_ops[-1]["op"] if u0_ops else -1
        u0_reused = 1 if d_reused > 0 else 0
        u0_revived = 1 if any(r.get("uid") == 0 for r in new_rev) else 0

        # target selection (first legal pending)
        if target_uid is None:
            for u in sorted(pool.nodes):
                if _is_legal_pending(pool, pool.nodes[u]):
                    target_uid, target_s = u, s
                    break

        m1 = m_holes(target_uid) if target_uid is not None else None
        cert = certificate(pool, target_uid, s) if target_uid is not None else {}
        A = cert.get("A")
        L = cert.get("L")
        S = cert.get("S")

        rows.append([t, calls,
                     sum(1 for n in pool.nodes.values() if n.live),
                     sum(1 for n in pool.nodes.values() if not n.live),
                     len(new_ev), len(new_gw), len(new_rev),
                     1 if u0 is not None else 0,
                     u0.pc if u0 else -1, u0.ptr if u0 else -1,
                     1 if (u0 and u0.fault) else 0, u0.child if u0 else -1,
                     u0_op, u0_reused, u0_revived,
                     1 if (target_uid in pool.nodes) else 0,
                     -1 if m1 is None else m1,
                     -1 if A is None else A, -1 if L is None else L,
                     -1 if S is None else S])

        # detail ledgers
        for e in new_ev:
            detail["events"].append({"tick": t, "event": list(e) if isinstance(e, tuple) else e})
        for g in new_gw:
            detail["gate_writes"].append(g)
        for r in new_rev:
            detail["revivals"].append(r)
        # hole fills for target
        if target_uid is not None and prev_m1 is not None and m1 is not None and m1 < prev_m1:
            detail["fills"].append({"tick": t, "uid": target_uid,
                                    "m_before": prev_m1, "m_after": m1,
                                    "dropped": prev_m1 - m1,
                                    "by_op": u0_op, "parent_pc": u0.pc if u0 else -1})
        if target_uid is not None:
            prev_m1 = m1

        # milestones (checkpoint at boundary s)
        new_births = [e for e in new_ev if isinstance(e, tuple) and e and e[0] == "BIRTH"]
        if target_uid is not None and target_s == s:
            write_ck(s, "first_pending")
        if pool.faults > 0 and "first_fault" not in milestone_ckpt:
            write_ck(s, "first_fault")
        if pool.generic_program_changes > 0 and "first_program_change" not in milestone_ckpt:
            write_ck(s, "first_program_change")
        if len(pool.revivals) > 0 and "first_revival" not in milestone_ckpt:
            write_ck(s, "first_revival")
        if detail["fills"] and "first_hole_fill" not in milestone_ckpt:
            write_ck(s, "first_hole_fill")
        if target_uid is not None and m1 == 0 and "first_full_fill" not in milestone_ckpt:
            write_ck(s, "first_full_fill")
        if new_births and "first_birth" not in milestone_ckpt:
            write_ck(s, "first_birth")
        if s % 1000 == 0:
            write_ck(s, f"periodic_{s}")

        # per-tick immediate counterexample check
        if target_uid is not None and pre_step_cert is not None \
                and pre_step_cert.get("present") and pre_step_cert.get("period_not_birthable"):
            tb = [e for e in new_births if isinstance(e, tuple) and len(e) > 3 and e[3] == target_uid]
            if tb:
                out["counterexample"] = {
                    "tick": t, "target_uid": target_uid,
                    "pre_step_certificate": pre_step_cert,
                    "birth_event": list(tb[0])}
                stopped = f"counterexample_at_tick_{t}"
                out["status"] = "STOPPED_COUNTEREXAMPLE"
                break

        prev.update(trace=len(pool.trace), ev=len(pool.events),
                    gw=len(pool.generic_writes), rev=len(pool.revivals),
                    faults=pool.faults, reused=pool.reused)

    if "status" not in out:
        out["status"] = ("COMPLETED_BOUNDED_WINDOW"
                         if stopped == "reached_max" or stopped is None
                         else f"COMPLETED_{stopped}")

    # terminal checkpoint
    term_s = pool._next_tick
    write_ck(term_s, "terminal")

    # ---- V tallies (observed actual parent slot outcomes) from rows ----
    col = {name: i for i, name in enumerate(HEADER)}
    v_tally = {"absent": 0, "dormant": 0, "reuse": 0, "revival": 0}
    op_tally = {f"op{k}": 0 for k in range(9)}
    for r in rows:
        if r[col["u0_present"]] == 0:
            v_tally["absent"] += 1
            continue
        if r[col["u0_revived"]]:
            v_tally["revival"] += 1
        if r[col["u0_reused"]]:
            v_tally["reuse"] += 1
        op = r[col["u0_op"]]
        if op >= 0:
            op_tally[f"op{op}"] += 1
        elif not r[col["u0_reused"]] and not r[col["u0_revived"]]:
            v_tally["dormant"] += 1

    births = [e for e in pool.events if isinstance(e, tuple) and e and e[0] == "BIRTH"]
    target_births = [e for e in births if len(e) > 3 and e[3] == target_uid]
    prog_writes = [g for g in pool.generic_writes
                   if g.get("changed") == 1 and g.get("address", 0) >= 48]

    summary = {
        "step_calls": calls,
        "max_steps": MAX_STEPS,
        "stopped_reason": stopped or "reached_max",
        "final_boundary_s": term_s,
        "target_uid": target_uid,
        "target_first_boundary_s": target_s,
        "total_births": len(births),
        "target_uid_births": len(target_births),
        "target_uid_birth_events": [list(e) for e in target_births],
        "all_birth_events": [list(e) for e in births][:50],
        "generic_triggers": pool.generic_triggers,
        "generic_program_changes": pool.generic_program_changes,
        "effective_program_writes": len(prog_writes),
        "first_effective_program_write_tick": (prog_writes[0]["tick"] if prog_writes else None),
        "revivals": len(pool.revivals),
        "first_revival_tick": (pool.revivals[0]["tick"] if pool.revivals else None),
        "first_hole_fill": (detail["fills"][0] if detail["fills"] else None),
        "removed": [list(r) for r in pool.removed],
        "nodes_at_end": {str(u): _node_view(n) for u, n in sorted(pool.nodes.items())},
        "V_slot_tally": v_tally,
        "V_op_tally": op_tally,
        "U_note": ("V = 实测本运行父槽实际结果集合/计数；U = 未来超近似，本轮不计算、"
                   "不宣称；有限观察 V 不能充当全未来 U。"),
    }
    out["summary"] = summary
    out["milestone_checkpoints"] = milestone_ckpt

    (HERE / "ledger_ticks.json").write_text(
        json.dumps({"header": HEADER, "rows": rows}, ensure_ascii=False), encoding="utf-8")
    (HERE / "ledger_events.json").write_text(
        json.dumps(detail, ensure_ascii=False, default=str), encoding="utf-8")
    (HERE / "certificates_summary.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print(json.dumps({k: out[k] for k in out if k not in ("precheck", "summary")},
                     ensure_ascii=False, indent=2, default=str))
    print("=== SUMMARY ===")
    print(json.dumps(summary, ensure_ascii=False, indent=2, default=str))

    return 0 if out["status"] == "COMPLETED_BOUNDED_WINDOW" else 2


if __name__ == "__main__":
    raise SystemExit(main())
