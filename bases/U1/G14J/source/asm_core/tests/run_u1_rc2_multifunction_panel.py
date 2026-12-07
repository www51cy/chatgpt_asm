#!/usr/bin/env python3
"""U1-RC2 natural-history panel: multi-function formation / retention / co-inheritance.

Frozen design: asm_core/initiatives/U1_RC2_DESIGN_v0.1.md (v0.1, 2026-11-30).
Observation-only: reads the default3 (gate-on) natural history of the same
config as D12 A0.  No HALT is added, no jump is changed, no capacity is grown,
no protected region is pre-installed, no base edit.

Per-birth records (design §2):
  - copy fidelity (coverage==44)
  - in-life RECLAIM count + triggering HALT pc + whether pc is a *working*
    slot (in the copy core's static reachable set K) or an *idle* slot {6,7,8,9}
  - conflict: a RECLAIMing individual whose child is still faithful
  - co-inheritance: does the *inherited birth program's* static reachable set
    (from PC0, real flow law) contain a reachable HALT (op5)?

Branch criteria (design §3, frozen before run):
  (b) co-inheritance proven: some child's inherited program reachably contains
      HALT AND that child is coverage==44 AND it actually reclaims.
  (a) timing-relay only: every RECLAIM is in-life; no child inherits a
      reachable HALT.
  (c) structural exclusion: every child whose inherited program reachably
      contains HALT has broken copy (coverage<44).

Pre-registered prediction (design §4): (a)/(c) dominate, (b) rare/absent.

Run: cd urd_lab/asm && python3 -m asm_core.tests.run_u1_rc2_multifunction_panel
"""
from __future__ import annotations

import json
from pathlib import Path

from asm_core import BootstrapPool
from asm_core._bootstrap.isa import decode_code
from asm_core.tests import run_input_phase_law as base

IDLE_SLOTS = {6, 7, 8, 9}


def _decode_pc(program, pc):
    return decode_code(tuple(program[4 * pc:4 * pc + 4]))


def reachable(program):
    """Static reachable PC set from PC0 under the real flow law
    (local_next + relative_flow + operand normalization)."""
    ins = [_decode_pc(program, p) for p in range(11)]

    def norm(op, arg):
        if op == 2:
            return op, arg % 2
        if op == 3:
            return op, (0, 2, 3)[arg % 3]
        return op, arg

    def succ(pc):
        op, arg = norm(*ins[pc])
        if op == 8:                    # JUMP relative
            return [(pc + 1 + arg) % 11]
        if op == 3:                    # NEXT falls through
            return [(pc + 1) % 11]
        if op == 7:                    # BRANCH either
            return sorted({(pc + 1) % 11, (pc + 1 + arg) % 11})
        if op == 5:                    # HALT stops
            return []
        return [(pc + 1) % 11]

    seen, stack = set(), [0]
    while stack:
        x = stack.pop()
        if x in seen:
            continue
        seen.add(x)
        stack.extend(succ(x))
    halt_pcs = [p for p in sorted(seen) if ins[p][0] == 5]
    return seen, halt_pcs


def birth_coverage(pool, birth):
    _, t, parent, uid, gen, program = birth
    program = tuple(program)
    writes = {w["ptr"]: w for w in pool.provenance
              if w["recipient"] == uid and w["tick"] < t}
    checks = {(c["ptr"], c["tick"]): c for c in pool.copy_checks
              if c["recipient"] == uid and c["tick"] < t}
    return sum(
        p in writes and (p, writes[p]["tick"]) in checks
        and checks[(p, writes[p]["tick"])]["writer"] == writes[p]["writer"] == parent
        and checks[(p, writes[p]["tick"])]["actual_read"]
        and writes[p]["new"] == program[p - 48]
        for p in range(48, 92))


def run_panel():
    tape = base.perturbed_tape(28000, "甲")
    pool = BootstrapPool(base.LATIN, input_tape=tape, budget=len(tape),
                         capacity=base.CAPACITY, ttl=base.TTL, input_law="widened")
    # default3 throughout (natural history); no flip.
    last = -1
    for last in range(len(tape)):
        pool.step(last)
        if not any(n.live for n in pool.nodes.values()):
            break

    # births
    births = [e for e in pool.events if e[0] == "BIRTH"]
    depths = {0: 0}
    rows = []
    cov_by_uid = {}
    child_of = {}
    for (_, t, parent, uid, gen, program) in births:
        prog = tuple(program)
        cov = birth_coverage(pool, (None, t, parent, uid, gen, prog))
        if cov == 44 and parent in depths:
            depths[uid] = depths[parent] + 1
        rech, halt_pcs = reachable(prog)
        row = dict(tick=t, uid=uid, parent=parent, gen=gen, coverage=cov,
                   depth=depths.get(uid),
                   inherited_reachable=sorted(rech),
                   inherited_halt_pcs=halt_pcs,
                   inherited_can_self_reclaim=bool(halt_pcs))
        rows.append(row)
        cov_by_uid[uid] = cov
        child_of.setdefault(parent, []).append(uid)

    # reclaim events -> triggering HALT pc (from trace ∪ flow_events)
    by_tick_uid = {}
    for s in pool.trace:
        if s["op"] == 5:
            by_tick_uid[(s["tick"], s["uid"])] = s["pc"]
    for s in pool.flow_events:
        if s["op"] == 5:
            by_tick_uid[(s["tick"], s["uid"])] = s["pc"]

    reclaims = []
    for e in pool.events:
        if e[0] == "RECLAIM":
            _, t, uid = e
            pc = by_tick_uid.get((t, uid))
            working = (pc is not None and pc not in IDLE_SLOTS)
            reclaims.append(dict(uid=uid, tick=t, halt_pc=pc,
                                 slot_working=working,
                                 child_uid=(child_of.get(uid, [None])[0])))

    # per-birth-reclaim annotation
    rec_by_uid = {r["uid"]: r for r in reclaims}
    for row in rows:
        r = rec_by_uid.get(row["uid"])
        row["reclaimed_in_life"] = r is not None
        row["reclaim_halt_pc"] = r["halt_pc"] if r else None
        row["reclaim_slot_working"] = r["slot_working"] if r else None
        ch = (child_of.get(row["uid"]) or [None])[0]
        row["child_uid"] = ch
        row["child_faithful"] = (cov_by_uid.get(ch) == 44) if ch else None

    # aggregates
    faithful = [r for r in rows if r["coverage"] == 44 and r["depth"] is not None]
    maxd = max(depths.values())
    work_rec = [r for r in reclaims if r["slot_working"]]
    idle_rec = [r for r in reclaims if r["slot_working"] is False]
    # reclaim-and-still-reproduce: reclaiming uid whose child is faithful
    rec_and_child = [r for r in reclaims
                     if (cov_by_uid.get(r["child_uid"]) == 44) if r["child_uid"] is not None]
    # co-inheritance candidates: child whose inherited program can self-reclaim
    inherit_halt = [r for r in rows if r["inherited_can_self_reclaim"]]
    inherit_halt_faithful = [r for r in inherit_halt if r["coverage"] == 44]
    # (b): inherited-can-reclaim AND faithful AND actually reclaimed
    b_instances = [r for r in inherit_halt_faithful if r["reclaimed_in_life"]]
    # (c): inherited-can-reclaim but copy broken
    c_instances = [r for r in inherit_halt if r["coverage"] < 44]

    # lineage depth distribution
    depth_hist = {}
    for r in rows:
        if r["depth"] is not None:
            depth_hist[r["depth"]] = depth_hist.get(r["depth"], 0) + 1

    # A0 reproduction gate
    first_faithful = next((r["tick"] for r in rows if r["depth"] is not None), None)

    summary = dict(
        regime="u1_rc2_multifunction_panel", audit="UNAUDITED",
        config=dict(seed=base.LATIN, tape_pos=28000, tape_char="甲",
                    tape_len=len(tape), capacity=base.CAPACITY, ttl=base.TTL,
                    input_law="widened", arm="default3", last_tick=last),
        total_births=len(rows), faithful=len(faithful), max_verified_depth=maxd,
        first_faithful_tick=first_faithful, depth_hist=depth_hist,
        reclaim_total=len(reclaims),
        reclaim_working=len(work_rec), reclaim_idle=len(idle_rec),
        reclaim_pc_hist={str(pc): sum(1 for r in reclaims if r["halt_pc"] == pc)
                         for pc in sorted({r["halt_pc"] for r in reclaims})},
        reclaim_and_child_faithful=len(rec_and_child),
        inherited_can_self_reclaim=len(inherit_halt),
        inherited_can_self_reclaim_faithful=len(inherit_halt_faithful),
        branch_b_instances=len(b_instances),
        branch_c_instances=len(c_instances),
        births=rows, reclaims=reclaims)

    # gate: A0 reproduction must match the audited chain
    assert first_faithful == 2245, f"A0 first faithful {first_faithful} != 2245"
    assert maxd >= 12, f"A0 maxd {maxd} < 12"
    return summary


def main() -> int:
    root = Path(__file__).resolve().parent
    out = run_panel()

    print(f"births={out['total_births']} faithful={out['faithful']} "
          f"maxd={out['max_verified_depth']} firstF={out['first_faithful_tick']} "
          f"last={out['config']['last_tick']}")
    print(f"RECLAIM total={out['reclaim_total']} working={out['reclaim_working']} "
          f"idle={out['reclaim_idle']} pc_hist={out['reclaim_pc_hist']}")
    print(f"reclaim & child-faithful={out['reclaim_and_child_faithful']}")
    print(f"inherited-can-self-reclaim={out['inherited_can_self_reclaim']} "
          f"(faithful subset={out['inherited_can_self_reclaim_faithful']})")
    print(f"BRANCH (b) co-inheritance={out['branch_b_instances']}  "
          f"BRANCH (c) exclusion={out['branch_c_instances']}")
    print("\nper-birth:")
    for r in out["births"]:
        print(f" u{r['uid']:>2} d{r['depth']} g{r['gen']:>2} t{r['tick']:>6} "
              f"cov={r['coverage']:>2} inhHALT={r['inherited_can_self_reclaim']} "
              f"inhHALTpc={r['inherited_halt_pcs']} "
              f"recl={r['reclaimed_in_life']}(pc={r['reclaim_halt_pc']},"
              f"work={r['reclaim_slot_working']}) childFaith={r['child_faithful']}")

    (root / "u1_rc2_multifunction_panel_result.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
