#!/usr/bin/env python3
"""§35 native historical-candidate bounded reachability negative-certificate run.

One native BootstrapPool instance (frozen U1 G14-J historical/candidate), fixed
initial state, fixed tape, capacity=3, ttl=20, budget=400, uid scheduler. Strictly
at most 21 step() calls (tick 0..20). Every completed tick is checkpointed and
catalogued; B theorems A / B / B1 are exercised as *negative* certificates from
measured state (no tuning, no input search, no injection, no counterfactual, no
restore/continue).

Run from the repository root:
    PYTHONPATH=engineering/interfaces:engineering/observation:bases/U1/G14J:bases/U1/G14J/source \
        python3 artifacts/U1_FUTURE_STATE_CLOSURE/reachability_native/run_reachability_native.py
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]  # reachability_native -> U1_FUTURE_STATE_CLOSURE -> artifacts -> repo root
BASE = ROOT / "bases/U1/G14J"
for entry in (ROOT / "engineering/interfaces",
              ROOT / "engineering/observation",
              BASE, BASE / "source"):
    sys.path.insert(0, str(entry))

from asm_core.bootstrap import BootstrapPool  # noqa: E402
from checkpoint import capture_checkpoint, write_checkpoint  # noqa: E402

STATE = "0" * 48
TAU = "乙丙丁甲" * 100
MAX_STEPS = 21
EXPECT = {
    "capacity": 3, "budget": 400, "ttl": 20,
    "tape_len_scalars": 400, "tape_len_utf8": 1200,
    "tape_sha256": "1aef1d97daefad0086cddc31790b425a4ce027f4afcb280bd6026530f59d2d88",
    "state": STATE,
}
RUN_ID = "reachability-native-bounded"


def _sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _git_head() -> str | None:
    try:
        return subprocess.check_output(
            ["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()
    except Exception:  # noqa: BLE001
        return None


def static_verify():
    """Build the ONE native instance and verify frozen source + identity + config."""
    report = {}

    # --- frozen source manifest (bases/U1/G14J/SHA256SUMS) ---
    rows = []
    for line in (BASE / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        h, p = line.split(None, 1)
        p = p.strip()
        fp = BASE / p
        exists = fp.exists()
        ok = exists and _sha_bytes(fp.read_bytes()) == h
        rows.append((p, exists, ok))
    present = [r for r in rows if r[1]]
    absent = [r for r in rows if not r[1]]
    mismatch = [r for r in present if not r[2]]
    actual = [str(p.relative_to(BASE)) for p in BASE.rglob("*")
              if p.is_file() and "__pycache__" not in str(p)]
    report["manifest"] = {
        "entries": len(rows), "present": len(present),
        "absent": [a[0] for a in absent],
        "mismatch": [m[0] for m in mismatch],
        "actual_files_excl_pycache": len(actual),
    }

    # --- tape identity ---
    tb = TAU.encode("utf-8")
    report["tape"] = {
        "len_scalars": len(TAU), "len_utf8": len(tb),
        "sha256_utf8": _sha_bytes(tb),
        "codepoints": [hex(ord(c)) for c in "乙丙丁甲"],
    }

    # --- build the single native instance ---
    pool = BootstrapPool(STATE, capacity=EXPECT["capacity"], budget=EXPECT["budget"],
                         ttl=EXPECT["ttl"], input_tape=TAU, input_law="historical")
    prof = pool.profile_record()
    report["profile"] = prof
    report["mro"] = [f"{c.__module__}:{c.__qualname__}" for c in type(pool).mro()]
    report["initial_state"] = "".join(map(str, pool.initial_state))
    report["initial_program"] = "".join(map(str, pool.nodes[0].mem[48:]))

    checks = {
        "manifest_present_all_match": len(mismatch) == 0,
        "tape_sha256_ok": _sha_bytes(tb) == EXPECT["tape_sha256"],
        "tape_len_ok": (len(TAU) == EXPECT["tape_len_scalars"]
                        and len(tb) == EXPECT["tape_len_utf8"]),
        "initial_state_ok": report["initial_state"] == STATE,
        "initial_program_all_zero": all(c == "0" for c in report["initial_program"]),
        "capacity_ok": pool.capacity == EXPECT["capacity"],
        "budget_ok": pool.budget == EXPECT["budget"],
        "ttl_ok": pool.ttl == EXPECT["ttl"],
        "input_law_historical": prof.get("input_law") == "historical",
        "profile_defaults_ok": bool(prof.get("configuration_matches_defaults")),
        "single_founder": len(pool.nodes) == 1 and 0 in pool.nodes,
    }
    report["checks"] = checks
    report["ok"] = all(checks.values())
    return report, pool


def _node_view(n) -> dict:
    return dict(
        uid=n.uid, parent=n.parent, gen=n.gen, born=n.born, live=n.live,
        pc=n.pc, ptr=n.ptr, reg=n.reg, child=n.child, halt=n.halt, fault=n.fault,
        mem="".join("N" if v is None else str(v) for v in n.mem),
    )


def snapshot(pool) -> dict:
    return dict(
        next_tick=pool._next_tick,
        nodes={str(u): _node_view(n) for u, n in sorted(pool.nodes.items())},
        removed=list(pool.removed),
        reused=pool.reused, denials=pool.denials, faults=pool.faults,
        allocation_attempts=pool.allocation_attempts,
        max_nodes=pool.max_nodes, nextid=pool.nextid,
        n_events=len(pool.events),
        n_revivals=len(getattr(pool, "revivals", [])),
        n_generic_triggers=getattr(pool, "generic_triggers", 0),
        n_generic_writes=len(getattr(pool, "generic_writes", [])),
        n_generic_program_changes=getattr(pool, "generic_program_changes", 0),
    )


def _holes(node) -> list[int]:
    return [i for i, v in enumerate(node.mem) if v is None]


def _is_legal_pending(pool, node) -> bool:
    if node.live:
        return False
    M = _holes(node)
    if not M:
        return False
    p = pool.nodes.get(node.parent)
    return p is not None and p.child == node.uid


def certificate(pool, uid: int, s: int) -> dict:
    """Theorem A / B certificate for a fixed target uid at boundary s (measured)."""
    ttl = pool.ttl
    h = min(MAX_STEPS - s, pool.budget - s, len(pool.input_tape) - s)
    row = {"boundary_s": s, "target_uid": uid, "h": h}
    c = pool.nodes.get(uid)
    if c is None:
        row["present"] = False
        return row
    row["present"] = True
    M = _holes(c)
    m = len(M)
    row.update(m=m, hole_set=M, c_born=c.born, c_live=c.live)
    p = pool.nodes.get(c.parent)
    if p is None:
        row.update(orphan=True, theorem_A="parent_absent", permanent_A=True)
        return row
    r = p.ptr
    d_p = p.born + ttl
    d_c = c.born + ttl
    row.update(parent_uid=p.uid, parent_child=p.child,
               orphan=bool(p.child != c.uid), r=r, d_p=d_p, d_c=d_c)
    if p.child != c.uid:
        row.update(theorem_A="child_pointer_mismatch", permanent_A=True)
        return row
    A = max(0, min(s + h, d_p, d_c) - s)
    L = 1 if m == 0 else 2 * m + (0 if r in M else 1)
    S = A - L
    row.update(
        A=A, L=L, S=S,
        lifetime_remaining=min(d_p, d_c) - s,
        period_not_birthable=bool(A < L),
        permanent_obstruction=bool((min(d_p, d_c) - s) < L),
        earliest_birth_tick_lower_bound=s + L - 1,
    )
    return row


def main() -> int:
    out = {"task": "§35 reachability_native", "run_id": RUN_ID}

    static, pool = static_verify()
    out["start_head"] = _git_head()
    out["static_verify"] = static
    if not static["ok"]:
        out["status"] = "STOPPED_STATIC_VERIFY_FAILED"
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 2

    ckpt_dir = HERE / "checkpoints"
    ckpt_dir.mkdir(parents=True, exist_ok=True)
    (HERE / "input_tape.txt").write_text(TAU, encoding="utf-8")

    # Initial boundary capture (s=0), before any step.
    cp0 = capture_checkpoint(pool, run_id=RUN_ID)
    write_checkpoint(ckpt_dir / "checkpoint_s0.json", cp0)

    boundaries = []      # general per-boundary census
    cert_table = []      # target certificate per boundary
    snapshots = []
    target_uid = None
    target_s = None
    calls = 0
    stopped_reason = None
    prev_events = len(pool.events)

    def record_boundary(s: int) -> None:
        nonlocal target_uid, target_s
        nodes = pool.nodes
        live_uids = sorted(u for u, n in nodes.items() if n.live)
        pending_uids = sorted(u for u, n in nodes.items() if not n.live)
        new_events = pool.events[prev_events:]
        births_so_far = sum(1 for e in pool.events if e[0] == "BIRTH")
        boundaries.append(dict(
            boundary_s=s, executed_tick=s - 1, calls=calls,
            live_uids=live_uids, pending_uids=pending_uids,
            node_uids=sorted(nodes), removed=list(pool.removed),
            removed_count=len(pool.removed), births_so_far=births_so_far,
            reused=pool.reused, denials=pool.denials, faults=pool.faults,
            allocation_attempts=pool.allocation_attempts,
            max_nodes=pool.max_nodes, nextid=pool.nextid,
            n_generic_triggers=getattr(pool, "generic_triggers", 0),
            n_generic_program_changes=getattr(pool, "generic_program_changes", 0),
            n_revivals=len(getattr(pool, "revivals", [])),
            new_events=[list(e) if isinstance(e, tuple) else e for e in new_events],
        ))
        # first legal pending selection
        if target_uid is None:
            for u in sorted(nodes):
                if _is_legal_pending(pool, nodes[u]):
                    target_uid, target_s = u, s
                    break
        if target_uid is not None:
            cert_table.append(certificate(pool, target_uid, s))

    record_boundary(0)
    snapshots.append({"s": 0, "snapshot": snapshot(pool)})

    for t in range(MAX_STEPS):
        if not any(n.live for n in pool.nodes.values()):
            stopped_reason = f"no_live_before_tick_{t}"
            break
        try:
            pool.step(t)
            calls += 1
        except Exception as exc:  # noqa: BLE001 - preserve and stop
            stopped_reason = f"exception_at_tick_{t}:{type(exc).__name__}:{exc}"
            break
        s = pool._next_tick
        cp = capture_checkpoint(pool, run_id=RUN_ID)
        write_checkpoint(ckpt_dir / f"checkpoint_s{s}.json", cp)
        snapshots.append({"s": s, "snapshot": snapshot(pool)})
        record_boundary(s)
        prev_events = len(pool.events)

    if stopped_reason is None:
        stopped_reason = "reached_max_steps"

    # ---- summary / certificates from measured state ----
    births = [e for e in pool.events if e[0] == "BIRTH"]
    target_births = [e for e in births if len(e) > 3 and e[3] == target_uid]
    founder_removed = [r for r in pool.removed if r[1] == 0]
    last = snapshots[-1]["snapshot"]
    live_after = [u for u, n in last["nodes"].items() if n["live"]]
    final_boundary = last["next_tick"]

    first_cert = cert_table[0] if cert_table else None
    summary = dict(
        step_calls=calls,
        max_steps=MAX_STEPS,
        stopped_reason=stopped_reason,
        final_boundary_s=final_boundary,
        executed_ticks=list(range(final_boundary)),
        target_uid=target_uid,
        target_first_boundary_s=target_s,
        first_appearance_certificate=first_cert,
        total_births=len(births),
        target_uid_births=len(target_births),
        target_uid_birth_events=[list(e) for e in target_births],
        founder_removed=bool(founder_removed),
        founder_removed_record=[list(r) for r in founder_removed],
        recursion=None,
    )

    # B1 / absorption reasoning from measured state
    b1 = dict(
        first_birth_observed_tick=(min(e[1] for e in births) if births else None),
        b1_lower_bound_first_birth_tick=184,
        window_last_executed_tick=final_boundary - 1,
        ttl=pool.ttl,
        ttl_le_184=pool.ttl is not None and pool.ttl <= 184,
        live_after_last_boundary=live_after,
        no_live_at_end=len(live_after) == 0,
    )
    # A pending frozen with no live node cannot be sealed/alloced again (structural):
    # absorption => permanent no-birth for this parameter trajectory, contingent on
    # no-live holding at the window end (measured) and ttl<=184 (B1 hypothesis).
    b1["absorption_inference_applies"] = bool(
        b1["no_live_at_end"] and b1["ttl_le_184"] and len(births) == 0)
    b1["claim"] = (
        "observed: zero BIRTH in window; after last tick no live node -> structural "
        "absorption (no ALLOC/SEAL possible), so no future BIRTH for this frozen "
        "parameter trajectory. This is a bounded mathematical verification of the "
        "negative certificate, NOT an empirical claim about the default machine."
        if b1["absorption_inference_applies"] else
        "bounded window only; permanent inference not established (see measurements)"
    )
    summary["b1"] = b1

    # target negative-certificate verdict
    if target_uid is None:
        verdict = "NO_PENDING_OBSERVED__B1_BOUNDED_WITNESS_ONLY"
    elif first_cert is None:
        verdict = "TARGET_SELECTED_NO_CERT"
    elif first_cert.get("orphan"):
        verdict = "THEOREM_A_ORPHAN_PERMANENT"
    elif first_cert.get("present") and (
            first_cert.get("period_not_birthable") or first_cert.get("permanent_obstruction")):
        verdict = "THEOREM_B_PERIOD_NOT_BIRTHABLE"
    else:
        verdict = "CERT_NOT_CONCLUSIVE"
    counterexample = bool(target_births) and first_cert is not None and (
        first_cert.get("period_not_birthable") or first_cert.get("permanent_obstruction"))
    summary["target_verdict"] = verdict
    summary["counterexample_same_uid_birth_in_forbidden_period"] = counterexample

    out["boundaries"] = boundaries
    out["cert_table"] = cert_table
    out["summary"] = summary
    out["snapshots_tail"] = snapshots[-1]
    out["status"] = (
        "COUNTEREXAMPLE_STOP" if counterexample else
        ("STOPPED_ABNORMAL" if stopped_reason.startswith("exception")
         else "COMPLETED_BOUNDED_WINDOW")
    )

    (HERE / "certificates.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2, default=str))
    return 0 if not counterexample else 1


if __name__ == "__main__":
    raise SystemExit(main())
