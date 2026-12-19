#!/usr/bin/env python3
"""P1(b): structural WRITE/SEAL/after-birth-parent-write + slot-guard fixture.

decisions/U1_FUTURE_STATE_CLOSURE.md sec.29 P1(b). Three ENGINEERING_FIXTURE
checks on the real frozen historical BootstrapPool (MRO includes the
CombinedPool reuse stage, DataflowLease/exploration/completion gates, and the
distributed gate). Every check exercises real frozen opcodes; none claims
natural reachability -- an ALLOC'd child starts [None]*92 and SEAL faults on any
None, so a fully-populated sealable child is injected directly, not grown.

A. Write/seal/successor. Hand-built founder program SEALs an injected
   fully-populated non-live child, then the parent self-WRITEs after the birth
   and WRITEs to the child. Finding: a child sealed mid-tick does NOT execute in
   the SAME tick -- ``instruction_order`` is snapshotted before any instruction
   runs and excludes not-yet-live nodes, so the successor first executes on the
   NEXT tick. Recorded honestly (same_tick=False, next_tick=True).

B. Slot guard. The ALLOC admission guard is ``len(nodes) >= capacity`` (capacity
   and current occupancy). ``max_nodes`` is a separate high-water mark updated as
   ``max(max_nodes, len(nodes))`` and does NOT gate allocation.

C. Reuse caveat. ``CombinedPool`` intercepts an ALLOC whose node already has a
   pending unsealed child as a C5.reuse slot bump: pc advances, ``reused``
   increments, and the capacity guard is BYPASSED. This is why a naive
   repeated-ALLOC probe never reaches the denial branch.

StepBudget hard gate: total <= 2000, per-instance <= 400. Fill states FIXED.

Run:
    PYTHONPATH=bases/U1/G14J/source python3 \
        artifacts/U1_FUTURE_STATE_CLOSURE/corrective_round_29/p1_writeseal_fixture.py
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "bases/U1/G14J/source"))

from asm_core.bootstrap import BootstrapPool  # noqa: E402
from asm_core._bootstrap.node import Node  # noqa: E402
from asm_core._bootstrap.constants import encode  # noqa: E402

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


def step(pool, t, instance):
    BUDGET.spend(instance, 1)
    pool.step(t)


def _program(insts):
    return list(encode(insts))


def _new_pool(capacity, budget, tape):
    return BootstrapPool(STATE, capacity=capacity, budget=budget, ttl=100000,
                         input_tape=tape, input_law="historical")


def _install_founder(pool, insts, *, ptr=0, child=-1):
    node = pool.nodes[0]
    prog = _program(insts)
    node.mem[48:48 + len(prog)] = prog
    node.pc, node.ptr = 0, ptr
    if child != -1:
        node.child = child


def _inject_live(pool, uid, insts, *, ptr=0, reg=0):
    node = Node(uid, -1, 0, [0] * 92, born=0, live=True)
    prog = _program(insts)
    node.mem[48:48 + len(prog)] = prog
    node.pc, node.ptr, node.reg = 0, ptr, reg
    pool.nodes[uid] = node
    pool.nextid = max(pool.nextid, uid + 1)


def part_a():
    pool = _new_pool(capacity=3, budget=5, tape="甲乙丙丁甲")
    # founder 0: SEAL(4,0) TEST(6,2) WRITE self(2,1) WRITE child(2,0) HALT(5,0)
    _install_founder(pool, [(4, 0), (6, 2), (2, 1), (2, 0), (5, 0)], ptr=88, child=1)
    child = Node(1, 0, 1, [0] * 92, born=-1, live=False)
    cp = _program([(2, 1), (5, 0)])
    child.mem[48:48 + len(cp)] = cp
    child.pc, child.ptr, child.reg = 0, 5, 2
    pool.nodes[1] = child
    pool.nextid = 2

    step(pool, 0, "writeseal_a")
    birth = [e for e in pool.events if e[0] == "BIRTH"]
    same_tick = pool.active_steps.get(1, 0)          # 0 means not run same tick
    step(pool, 1, "writeseal_a")
    next_tick = pool.active_steps.get(1, 0)          # >=1 means ran next tick
    child_selfwrite = pool.nodes[1].mem[5] == 2
    for t in (2, 3, 4):
        step(pool, t, "writeseal_a")
    parent_selfwrite = [e for e in pool.selfwrites_all if e["writer"] == 0]
    parent_to_child = [e for e in pool.provenance if e["recipient"] == 1]
    ok = (bool(birth) and same_tick == 0 and next_tick >= 1 and child_selfwrite
          and bool(parent_selfwrite) and bool(parent_to_child))
    return {
        "status": "PASS" if ok else "FAIL",
        "seal_birth_event": birth,
        "same_tick_successor_consumption": same_tick > 0,
        "next_tick_successor_consumption": next_tick >= 1,
        "child_ran_same_tick_active_steps": same_tick,
        "child_selfwrite_landed": child_selfwrite,
        "parent_selfwrite_after_birth": parent_selfwrite,
        "parent_to_child_write": parent_to_child,
        "finding": "successor sealed mid-tick executes on the NEXT tick, not the "
                   "same tick (instruction_order excludes not-yet-live nodes).",
        "natural_reachability": "UNPROVEN (child fully populated by fixture)",
    }


def part_b():
    # capacity 3; two live ALLOC nodes with NO pending child so the reuse
    # interceptor does not swallow the ALLOC. Start: founder 0 + injected 1.
    pool = _new_pool(capacity=3, budget=3, tape="甲乙丙")
    _install_founder(pool, [(0, 0), (5, 0)])
    _inject_live(pool, 1, [(0, 0), (5, 0)])
    trajectory = []
    for t in (0, 1, 2):
        step(pool, t, "slot_guard_b")
        trajectory.append({"tick": t, "len_nodes": len(pool.nodes),
                           "capacity": pool.capacity, "max_nodes": pool.max_nodes,
                           "allocation_attempts": pool.allocation_attempts,
                           "denials": pool.denials, "reused": pool.reused,
                           "nextid": pool.nextid})
    successes = pool.nextid - 2                       # one injected node pre-existed
    denied_at_capacity = (pool.denials >= 1 and successes == 1
                          and all(r["len_nodes"] <= pool.capacity for r in trajectory))
    max_tracks_peak = pool.max_nodes == max(r["len_nodes"] for r in trajectory)
    reuse_untouched = pool.reused == 0
    ok = denied_at_capacity and max_tracks_peak and reuse_untouched
    return {
        "status": "PASS" if ok else "FAIL",
        "trajectory": trajectory,
        "successful_allocations": successes,
        "denials": pool.denials,
        "max_nodes_is_high_water_mark": max_tracks_peak,
        "slot_guard": "len(nodes) >= capacity (denial when len==capacity)",
        "max_nodes_gates_allocation": False,
        "reused": pool.reused,
        "note": "max_nodes is read+written as max(max_nodes,len(nodes)); the guard "
                "reads capacity and len(nodes), never max_nodes.",
    }


def part_c():
    # Single founder ALLOCs twice: the second ALLOC sees its pending (unsealed)
    # child and is intercepted as reuse -- the capacity guard is bypassed.
    pool = _new_pool(capacity=3, budget=3, tape="甲乙丙")
    _install_founder(pool, [(0, 0), (0, 0), (5, 0)])
    for t in (0, 1, 2):
        step(pool, t, "reuse_c")
    ok = (pool.reused == 1 and pool.denials == 0 and pool.allocation_attempts == 2
          and len(pool.nodes) == 2 and pool.nextid == 2)
    return {
        "status": "PASS" if ok else "FAIL",
        "reused": pool.reused, "denials": pool.denials,
        "allocation_attempts": pool.allocation_attempts,
        "len_nodes": len(pool.nodes), "nextid": pool.nextid,
        "finding": "ALLOC on a node with a pending unsealed child is C5.reuse "
                   "(pc advance, no new node, no capacity check) -- the guard is "
                   "bypassed, so the denial branch needs a childless ALLOC node.",
    }


def main():
    try:
        results = {"A_write_seal_successor": part_a(),
                   "B_slot_guard_max_nodes": part_b(),
                   "C_reuse_bypasses_guard": part_c()}
    except BudgetExceeded as exc:
        print(json.dumps({"fixture": "P1_WRITESEAL", "status": "BUDGET_STOP",
                          "reason": str(exc), "budget": {"total": BUDGET.total,
                                                         "per": BUDGET.per}},
                         ensure_ascii=False, indent=2))
        return 1
    overall = "PASS" if all(r["status"] == "PASS" for r in results.values()) else "FAIL"
    report = {
        "fixture": "P1_WRITESEAL", "evidence_class": "ENGINEERING_FIXTURE",
        "profile": "U1/G14-J/historical-bootstrap-path-b",
        "python": sys.version.split()[0],
        "mro": [c.__name__ for c in BootstrapPool.__mro__],
        "checks": results, "overall": overall,
        "budget": {"total_steps": BUDGET.total, "per_instance": BUDGET.per,
                   "caps": {"total": 2000, "instance": 400}},
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if overall == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
