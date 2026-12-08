#!/usr/bin/env python3
"""P1(c): TTL-deletion THEN independent capture / restore-then-continue.

decisions/U1_FUTURE_STATE_CLOSURE.md sec.29 P1(c). ENGINEERING_FIXTURE on the
real frozen historical BootstrapPool. A founder (uid0, born=0) is TTL-deleted at
tick 3 while an injected survivor (uid1, born=2) keeps executing, so the tick-3
boundary is *after* a real TTL deletion and still non-trivial. We then:

  (1) capture a checkpoint at next_tick=4 (post-deletion boundary);
  (2) restore it into a fresh, identically configured pool;
  (3) continue BOTH source and restored target through ticks 4,5;
  (4) compare a full-state snapshot (documented method) and require equality.

The survivor is injected (born=2) because a naturally-grown, later-born child is
not reachable here (SEAL requires a fully populated child). Provenance of TTL
deletion is the pool's own ``removed`` log, not a claim about natural birth.

Full-state comparison method: an explicit dict over
  next_tick, events, removed, selfwrites_all, provenance, active_steps,
  max_nodes, nextid, denials, faults, reused, allocation_attempts,
  and per-node (mem,born,live,pc,ptr,reg,halt,fault,gen,parent,child).
Checkpoint SHA256 equality is reported as corroboration only (the input tape
SHA is a cached_property, so the snapshot method is primary).

StepBudget hard gate: total <= 2000, per-instance <= 400. Here: source 6,
target 2 (8 total).

Run:
    PYTHONPATH=bases/U1/G14J/source:engineering/interfaces python3 \
        artifacts/U1_FUTURE_STATE_CLOSURE/corrective_round_29/p1_ttl_after_restore.py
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
from asm_core._bootstrap.constants import encode  # noqa: E402
from checkpoint import (  # noqa: E402
    capture_checkpoint, restore_checkpoint, verify_checkpoint,
)

STATE = "0" * 48
TAPE = "甲乙丙丁甲乙"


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


def step(pool, t, instance):
    BUDGET.spend(instance, 1)
    pool.step(t)


def _new_pool():
    return BootstrapPool(STATE, capacity=3, budget=6, ttl=3,
                         input_tape=TAPE, input_law="historical")


def _inject(pool, uid, insts, *, born, ptr=0, reg=1):
    node = Node(uid, -1, 0, [0] * 92, born=born, live=True)
    prog = list(encode(insts))
    node.mem[48:48 + len(prog)] = prog
    node.pc, node.ptr, node.reg = 0, ptr, reg
    pool.nodes[uid] = node
    pool.nextid = max(pool.nextid, uid + 1)


def snapshot(pool):
    """Documented full-state comparison method."""
    return {
        "next_tick": pool._next_tick,
        "events": list(pool.events),
        "removed": list(pool.removed),
        "selfwrites_all": list(pool.selfwrites_all),
        "provenance": list(pool.provenance),
        "active_steps": {int(k): int(v) for k, v in sorted(pool.active_steps.items())},
        "max_nodes": pool.max_nodes,
        "nextid": pool.nextid,
        "denials": pool.denials,
        "faults": pool.faults,
        "reused": pool.reused,
        "allocation_attempts": pool.allocation_attempts,
        "nodes": {
            int(uid): {
                "mem": list(n.mem), "born": n.born, "live": bool(n.live),
                "pc": n.pc, "ptr": n.ptr, "reg": n.reg, "halt": bool(n.halt),
                "fault": bool(n.fault), "gen": n.gen, "parent": n.parent,
                "child": n.child,
            }
            for uid, n in sorted(pool.nodes.items())
        },
    }


def main():
    try:
        source = _new_pool()
        source.nodes[0].mem[48:48 + 4] = list(encode([(5, 0)]))  # founder HALTs
        _inject(source, 1, [(2, 1)] * 11, born=2)                # survivor self-writes

        trajectory = []
        for t in range(4):                                       # t0..t3
            step(source, t, "ttl_source")
            trajectory.append({"tick": t, "nodes": sorted(int(u) for u in source.nodes),
                               "removed": list(source.removed)})
        ttl_deleted_founder = (3, 0, 0, 1, 1) in source.removed and 0 not in source.nodes
        survivor_alive = 1 in source.nodes

        boundary_src = snapshot(source)
        checkpoint = capture_checkpoint(source, run_id="ttl-run")
        boundary_sha = checkpoint["sha256"]

        for t in (4, 5):
            step(source, t, "ttl_source")
        final_src = snapshot(source)

        target = _new_pool()
        target.nodes[0].mem[48:48 + 4] = list(encode([(5, 0)]))
        restore_checkpoint(target, checkpoint, node_factory=Node)
        boundary_tgt = snapshot(target)

        for t in (4, 5):
            step(target, t, "ttl_target")
        final_tgt = snapshot(target)

        # Corroboration: capture both finals and compare payload SHA.
        src_cp = capture_checkpoint(source, run_id="ttl-run")
        tgt_cp = capture_checkpoint(target, run_id="ttl-run")
        sha_equal = (verify_checkpoint(src_cp) == verify_checkpoint(tgt_cp)
                     and src_cp["sha256"] == tgt_cp["sha256"])

        boundary_match = boundary_src == boundary_tgt
        continue_match = final_src == final_tgt
        ok = (ttl_deleted_founder and survivor_alive and boundary_match
              and continue_match)
    except BudgetExceeded as exc:
        print(json.dumps({"fixture": "P1_TTL_AFTER_RESTORE", "status": "BUDGET_STOP",
                          "reason": str(exc), "budget": {"total": BUDGET.total,
                                                         "per": BUDGET.per}},
                         ensure_ascii=False, indent=2))
        return 1

    report = {
        "fixture": "P1_TTL_AFTER_RESTORE",
        "evidence_class": "ENGINEERING_FIXTURE",
        "profile": "U1/G14-J/historical-bootstrap-path-b",
        "profile_record": source.profile_record(),
        "tape_sha256": source.input_tape_sha256,
        "ttl": 3,
        "trajectory": trajectory,
        "ttl_deleted_founder_at_tick3": ttl_deleted_founder,
        "survivor_uid1_alive_at_boundary": survivor_alive,
        "boundary_next_tick": boundary_src["next_tick"],
        "boundary_restore_full_state_match": boundary_match,
        "continue_ticks": [4, 5],
        "post_continue_full_state_match": continue_match,
        "checkpoint_sha256": boundary_sha,
        "final_payload_sha_equal": sha_equal,
        "source_removed": final_src["removed"],
        "full_state_method": ("explicit dict: next_tick, events, removed, "
                              "selfwrites_all, provenance, active_steps, max_nodes, "
                              "nextid, denials, faults, reused, allocation_attempts, "
                              "per-node(mem,born,live,pc,ptr,reg,halt,fault,gen,parent,child)"),
        "natural_reachability": "UNPROVEN (later-born survivor injected by fixture)",
        "status": "PASS" if ok else "FAIL",
        "budget": {"total_steps": BUDGET.total, "per_instance": BUDGET.per,
                   "caps": {"total": 2000, "instance": 400}},
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
