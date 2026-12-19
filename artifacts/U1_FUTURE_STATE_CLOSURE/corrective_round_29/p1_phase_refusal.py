#!/usr/bin/env python3
"""P1(d): per-(tick, phase) checkpoint refusal recording on the real pool.

decisions/U1_FUTURE_STATE_CLOSURE.md sec.29 P1(d). ENGINEERING_FIXTURE. For each
execution phase we attempt capture (and, where meaningful, step) and record the
ACTUAL outcome -- success or the actual exception type/message -- rather than a
claimed single guard. Phases exercised:

  fresh_before_first_tick : tick 0, _stepping=False, _ran=False -> capture SUCCEEDS
  mid_tick                : _stepping=True (flag-injected; no natural in-tick
                            capture hook exists) -> capture RuntimeError "during a
                            tick"; step RuntimeError "cannot step while a tick is
                            in progress"
  post_step               : after step(0) returns (_stepping=False, _ran=False)
                            -> capture SUCCEEDS (post-step capture), then
                            restore+full-state compare
  after_run               : after run() (_ran=True) -> capture RuntimeError
                            "after run() or a failed tick"; step RuntimeError
                            "cannot step a pool after run() or a failed tick"
  after_failed_tick       : a tick that raises inside _step (a None in the state
                            region) sets _ran=True -> capture RuntimeError
                            "after run() or a failed tick"  (genuine failure, not
                            flag injection; invalid state injected on purpose)

Also recorded: actual MRO, profile_record, input tape SHA256, the full-state
comparison method used for the post-step restore, the per-tick caches and
whether they are covered by the checkpoint, and what remains uncovered.

StepBudget hard gate: total <= 2000, per-instance <= 400. Here <= 4 machine steps.

Run:
    PYTHONPATH=bases/U1/G14J/source:engineering/interfaces python3 \
        artifacts/U1_FUTURE_STATE_CLOSURE/corrective_round_29/p1_phase_refusal.py
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "bases/U1/G14J/source"))
sys.path.insert(0, str(ROOT / "engineering/interfaces"))

from asm_core.bootstrap import BootstrapPool  # noqa: E402
from asm_core._bootstrap.node import Node  # noqa: E402
from checkpoint import (  # noqa: E402
    capture_checkpoint, restore_checkpoint, verify_checkpoint,
)

STATE = "0" * 48


class BudgetExceeded(RuntimeError):
    pass


class StepBudget:
    def __init__(self, max_total=2000, max_instance=400):
        self.max_total, self.max_instance = max_total, max_instance
        self.total, self.per = 0, {}

    def spend(self, instance, n=1):
        if self.per.get(instance, 0) + n > self.max_instance:
            raise BudgetExceeded(f"instance {instance} over {self.max_instance}")
        if self.total + n > self.max_total:
            raise BudgetExceeded(f"total over {self.max_total}")
        self.per[instance] = self.per.get(instance, 0) + n
        self.total += n


BUDGET = StepBudget()

_EXCLUDED_SNAPSHOT = {"nodes", "rng", "step_fn"}


def _outcome(fn):
    """Run fn(); return (raised, type, message, result) honestly."""
    try:
        result = fn()
        return False, None, None, result
    except BaseException as exc:  # noqa: BLE001 - we record the actual type
        return True, type(exc).__name__, str(exc), None


def _class_id(cls):
    return f"{cls.__module__}:{cls.__qualname__}"


def full_state_snapshot(pool):
    """Compare every pool_state field the checkpoint carries (minus nodes/rng/
    step_fn, which are restored by identity/factory), plus the node table."""
    state = {k: v for k, v in vars(pool).items() if k not in _EXCLUDED_SNAPSHOT}
    # Repr-stable projection for comparison (cached_property may or may not be
    # present depending on call order -> excluded and reported separately).
    state.pop("input_tape_sha256", None)
    proj = {k: repr(v) for k, v in sorted(state.items())}
    nodes = {
        int(uid): (list(n.mem), n.born, bool(n.live), n.pc, n.ptr, n.reg,
                   bool(n.halt), bool(n.fault), n.gen, n.parent, n.child)
        for uid, n in sorted(pool.nodes.items())
    }
    return proj, nodes


def main():
    try:
        phases = []
        pool = BootstrapPool(STATE, capacity=3, budget=3, ttl=20,
                             input_tape="甲乙丙", input_law="historical")

        # --- fresh_before_first_tick ---
        raised, tname, msg, cp = _outcome(lambda: capture_checkpoint(pool, run_id="phase"))
        phases.append({"tick": 0, "phase": "fresh_before_first_tick",
                       "op": "capture", "raised": raised, "type": tname,
                       "message": msg, "success": not raised,
                       "sha256": cp["sha256"] if cp else None})

        # --- mid_tick (flag-injected) ---
        pool._stepping = True
        r1 = _outcome(lambda: capture_checkpoint(pool, run_id="phase"))
        r2 = _outcome(lambda: pool.step(0))
        pool._stepping = False
        phases.append({"tick": 0, "phase": "mid_tick(_stepping=True,flag-injected)",
                       "op": "capture", "raised": r1[0], "type": r1[1],
                       "message": r1[2], "success": not r1[0]})
        phases.append({"tick": 0, "phase": "mid_tick(_stepping=True,flag-injected)",
                       "op": "step", "raised": r2[0], "type": r2[1],
                       "message": r2[2], "success": not r2[0]})

        # --- post_step (real step, then capture) ---
        BUDGET.spend("phase_pool", 1)
        pool.step(0)
        raised, tname, msg, cp_ps = _outcome(lambda: capture_checkpoint(pool, run_id="phase"))
        restore_target = BootstrapPool(STATE, capacity=3, budget=3, ttl=20,
                                       input_tape="甲乙丙", input_law="historical")
        restore_checkpoint(restore_target, cp_ps, node_factory=Node)
        src_proj, src_nodes = full_state_snapshot(pool)
        tgt_proj, tgt_nodes = full_state_snapshot(restore_target)
        restored_match = (src_proj == tgt_proj) and (src_nodes == tgt_nodes)
        phases.append({"tick": 0, "phase": "post_step", "op": "capture",
                       "raised": raised, "type": tname, "message": msg,
                       "success": not raised,
                       "sha256": cp_ps["sha256"] if cp_ps else None,
                       "restore_full_state_match": restored_match})

        # --- after_run ---
        pool2 = BootstrapPool(STATE, capacity=3, budget=2, ttl=20,
                              input_tape="甲乙", input_law="historical")
        BUDGET.spend("phase_pool", 2)
        pool2.run()
        r3 = _outcome(lambda: capture_checkpoint(pool2, run_id="phase"))
        r4 = _outcome(lambda: pool2.step(2))
        phases.append({"tick": 2, "phase": "after_run(_ran=True)", "op": "capture",
                       "raised": r3[0], "type": r3[1], "message": r3[2],
                       "success": not r3[0]})
        phases.append({"tick": 2, "phase": "after_run(_ran=True)", "op": "step",
                       "raised": r4[0], "type": r4[1], "message": r4[2],
                       "success": not r4[0]})

        # --- after_failed_tick (genuine in-_step exception) ---
        pool3 = BootstrapPool(STATE, capacity=3, budget=3, ttl=20,
                              input_tape="甲乙丙", input_law="historical")
        pool3.nodes[0].mem[0] = None          # invalid state -> _step raises
        BUDGET.spend("phase_pool", 1)
        tick_fail = _outcome(lambda: pool3.step(0))
        r5 = _outcome(lambda: capture_checkpoint(pool3, run_id="phase"))
        phases.append({"tick": 0, "phase": "after_failed_tick(_ran=True)",
                       "op": "step", "raised": tick_fail[0], "type": tick_fail[1],
                       "message": tick_fail[2], "success": not tick_fail[0]})
        phases.append({"tick": 0, "phase": "after_failed_tick(_ran=True)",
                       "op": "capture", "raised": r5[0], "type": r5[1],
                       "message": r5[2], "success": not r5[0],
                       "_ran_after": pool3._ran, "_next_tick_after": pool3._next_tick})

        # --- checks ---
        by = {(p["phase"], p["op"]): p for p in phases}
        checks = {
            "fresh_capture_succeeds": by[("fresh_before_first_tick", "capture")]["success"],
            "mid_tick_capture_refused_during_tick":
                (by[("mid_tick(_stepping=True,flag-injected)", "capture")]["type"] == "RuntimeError"
                 and "during a tick" in (by[("mid_tick(_stepping=True,flag-injected)", "capture")]["message"] or "")),
            "mid_tick_step_refused":
                (by[("mid_tick(_stepping=True,flag-injected)", "step")]["type"] == "RuntimeError"
                 and "in progress" in (by[("mid_tick(_stepping=True,flag-injected)", "step")]["message"] or "")),
            "post_step_capture_succeeds": by[("post_step", "capture")]["success"],
            "post_step_restore_full_state_match": by[("post_step", "capture")]["restore_full_state_match"],
            "after_run_capture_refused":
                (by[("after_run(_ran=True)", "capture")]["type"] == "RuntimeError"
                 and "after run()" in (by[("after_run(_ran=True)", "capture")]["message"] or "")),
            "after_run_step_refused":
                (by[("after_run(_ran=True)", "step")]["type"] == "RuntimeError"),
            "failed_tick_raised_then_capture_refused":
                (tick_fail[0] and by[("after_failed_tick(_ran=True)", "capture")]["type"] == "RuntimeError"
                 and "after run() or a failed tick" in (by[("after_failed_tick(_ran=True)", "capture")]["message"] or "")),
        }
        ok = all(checks.values())
    except BudgetExceeded as exc:
        print(json.dumps({"fixture": "P1_PHASE_REFUSAL", "status": "BUDGET_STOP",
                          "reason": str(exc), "budget": {"total": BUDGET.total,
                                                         "per": BUDGET.per}},
                         ensure_ascii=False, indent=2))
        return 1

    report = {
        "fixture": "P1_PHASE_REFUSAL",
        "evidence_class": "ENGINEERING_FIXTURE",
        "profile": "U1/G14-J/historical-bootstrap-path-b",
        "profile_record": pool.profile_record(),
        "tape_sha256": pool.input_tape_sha256,
        "mro": [_class_id(c) for c in BootstrapPool.__mro__],
        "recorded_checks": checks,
        "phases": phases,
        "full_state_method": ("pool_state dict minus {nodes,rng,step_fn}; "
                              "input_tape_sha256 cached_property excluded (call-order "
                              "dependent); plus per-node (mem,born,pc,ptr,reg,halt,"
                              "fault,gen,parent,child). Compared via repr projection."),
        "cache": {
            "alloc_band": "dict, captured in pool_state (covered)",
            "input_tape_sha256": "cached_property; may or may not be in pool_state "
                                 "depending on call order; recomputed on demand (partly covered)",
            "rng": "recreated via factory + setstate (covered by identity)",
            "step_fn": "bound by identity on restore (covered by callable id check)",
        },
        "uncovered": [
            "_stepping transient phase flag (cannot capture mid-tick by design)",
            "cached_property materialisation timing (input_tape_sha256 presence)",
            "per-tick scheduler RNG draws inside a tick (only boundary RNG state captured)",
        ],
        "status": "PASS" if ok else "FAIL",
        "budget": {"total_steps": BUDGET.total, "per_instance": BUDGET.per,
                   "caps": {"total": 2000, "instance": 400}},
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
