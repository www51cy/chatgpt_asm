#!/usr/bin/env python3
"""Independent candidate U1-R-RT-1: product-material read-through v1.

Only candidate delta vs frozen U1-R: after the frozen first-pass composition,
offered relations that were not accepted in the first pass may read material
values actually changed by first-pass accepted writes.  A second-pass relation
is a successor candidate iff it has nonempty writes and at least one material
read (9<=field<101) whose value in the second-pass read view differs from the
pre-relation X.  Old first-pass accepted relations remain fixed; any conflicting
second-pass relation is rejected (old priority), and second-pass derivation/
comparison work is charged explicitly.

Control mode 'withheld' reverts only changed material fields for the
second-pass read view (preserving preimage, input, old accepted relations and
their first-pass writes), withdrawing actual product material visibility.
"""
from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / "bases/U1-R/src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from u1r import state as st
from u1r import transition as tr
from u1r import relations as rel
from u1r.observe import _relation_image

CANDIDATE_ID = "U1-R-RT-1"
LAW_NAME = "product-material-read-through-v1"
C = st.C
E, S, P0, P1, R0, R1, PARENT, CHILD, FAULT = (
    st.E, st.S, st.P0, st.P1, st.R0, st.R1, st.PARENT, st.CHILD, st.FAULT
)
M = st.M
BORN = st.BORN
GRANT = st.GRANT
FIXED_HISTORY_COST = tr.FIXED_HISTORY_COST


def _material_changes(X, rows):
    return {
        (j, k): (X[j][k], rows[j][k])
        for j in range(C) for k in range(M, BORN)
        if X[j][k] != rows[j][k]
    }


def evolve_rt1(w, *, mode="actual", reverse=False, record=True):
    if type(w) is not st.HistoryWorld:
        raise ValueError("complete U1-R HistoryWorld required")
    b = w.base
    t = b.tick
    X, token, active, occ, after_input, releases, gates, rels, base_cost = tr.prepare(b, reverse)
    compare_cost = sum(1 + len(r.reads) for r in rels)
    delta = {(j, k): (h, x) for j in range(C) for k, (h, x) in
             enumerate(zip(w.history[j], X[j])) if h != x}
    requested_cost1 = base_cost + FIXED_HISTORY_COST + compare_cost
    support = []
    eligible = []
    first_status = "CREDIT_REJECT"
    first_conflict = ()
    accepted1 = ()
    rows1 = X
    if requested_cost1 > GRANT:
        # Match frozen transition behavior for credit envelope.
        if base_cost + FIXED_HISTORY_COST > GRANT:
            raise ValueError("G1 history envelope")
        cost1 = base_cost + FIXED_HISTORY_COST
        compare_charged = False
    else:
        cost1 = requested_cost1
        compare_charged = True
        for r in rels:
            reads = {k for k, _ in r.reads} | {(r.actor, E)}
            keys = reads.intersection(delta)
            decision = bool(r.writes and keys)
            if record:
                causes = tuple((key, *delta[key]) for key in sorted(keys))
                support.append((r.actor, r.address, causes, decision))
            if decision:
                eligible.append(r)
        rows1, accepted1, first_conflict, first_status = rel._compose_derived(X, eligible, t)
    # Second pass only when first pass committed and has a material write.
    changed = _material_changes(X, rows1)
    changed_fields = sorted(changed)
    second_offered = ()
    second_candidates = []
    second_accepted = ()
    second_rejected = []
    second_details = []
    read_rows = rows1
    extra_cost = 0
    rt_status = "FIRST_NOT_COMMIT"
    final_rows = rows1
    final_accepted = tuple(sorted(accepted1, key=lambda r: (r.actor, r.address)))
    final_status = first_status
    if first_status == "COMMIT" and changed_fields:
        if mode == "actual":
            read_rows = rows1
        elif mode == "withheld":
            read_rows = st.patch(rows1, {(j, k): X[j][k] for (j, k) in changed_fields})
        else:
            raise ValueError("unknown candidate mode")
        windows = range(48 if b.profile == "compat" else 0, 92, 4)
        second_offered = tuple(
            r for j in active for k in windows
            if (r := rel.derive(read_rows, j, k, t, occ, active)) is not None
        )
        extra_cost = sum(1 + len(r.reads) for r in second_offered)
        if cost1 + extra_cost > GRANT:
            raise ValueError("RT-1 second-pass credit envelope")
        old_keys = {(r.actor, r.address) for r in accepted1}
        old_values = defaultdict(set)
        for r in accepted1:
            for f, v in r.writes:
                old_values[f].add(v)
        prelim = []
        for r in second_offered:
            if (r.actor, r.address) in old_keys:
                continue
            diff_reads = []
            for f, v in r.reads:
                j, k = f
                if M <= k < BORN and read_rows[j][k] != X[j][k]:
                    diff_reads.append(([j, k], X[j][k], read_rows[j][k]))
            active_r = bool(r.writes and diff_reads)
            detail = {
                "actor": r.actor,
                "address": r.address,
                "kind": r.kind,
                "word": list(r.word),
                "reads": [[list(f), v] for f, v in r.reads],
                "diff_material_reads": diff_reads,
                "decision": active_r,
                "writes": [[list(f), v] for f, v in r.writes],
            }
            second_details.append(detail)
            if not active_r:
                continue
            conflict_old = False
            for f, v in r.writes:
                if f in old_values and old_values[f] != {v}:
                    conflict_old = True
                    break
            if conflict_old:
                second_rejected.append({"actor": r.actor, "address": r.address, "reason": "conflict_with_first_pass"})
                continue
            prelim.append(r)
        # New-vs-new whole-writer conflict among second-pass candidates.
        new_values = defaultdict(set)
        for r in prelim:
            for f, v in r.writes:
                new_values[f].add(v)
        conflict_new_fields = {f for f, vs in new_values.items() if len(vs) > 1}
        provisional = []
        for r in prelim:
            if any(f in conflict_new_fields for f, _ in r.writes):
                second_rejected.append({"actor": r.actor, "address": r.address, "reason": "second_pass_conflict"})
            else:
                provisional.append(r)
        if provisional:
            union = {}
            for r in accepted1:
                for f, v in r.writes:
                    union[f] = v
            for r in provisional:
                for f, v in r.writes:
                    if f in union and union[f] != v:
                        raise AssertionError("old/new conflict not caught")
                    union[f] = v
            result = st.patch(X, union)
            if st.legal(result, t):
                final_rows = result
                final_accepted = tuple(sorted(tuple(accepted1) + tuple(provisional),
                                              key=lambda r: (r.actor, r.address)))
                second_accepted = tuple(provisional)
                final_status = "COMMIT"
                rt_status = "COMMIT_SECOND_PASS"
            else:
                second_rejected.extend({"actor": r.actor, "address": r.address, "reason": "q_reject_second_pass"}
                                       for r in provisional)
                rt_status = "COMMIT_SECOND_Q_REJECT"
        else:
            rt_status = "WITHHELD_NO_PRODUCT_READ" if mode == "withheld" else "COMMIT_NO_SECOND_ACCEPTED"
    cost = cost1 + extra_cost
    after = st.HistoryWorld(b._successor(final_rows, GRANT - cost), X)
    if not record:
        return after, None
    rows = final_rows
    changed_final = [((j, k), X[j][k], rows[j][k]) for j in range(C)
                     for k in range(102) if X[j][k] != rows[j][k]]
    fills = [(j, k, rows[j][M + k]) for j in range(C)
             if X[j][S] == 1 and rows[j][E] == X[j][E] and rows[j][S] != 0
             for k in range(92) if X[j][M + k] == 3 and rows[j][M + k] != 3]
    ledger = {
        "candidate_id": CANDIDATE_ID,
        "law": LAW_NAME,
        "rt_mode": mode,
        "profile": b.profile,
        "tick": t,
        "token": token,
        "before": w.digest(),
        "after": after.digest(),
        "cost": cost,
        "base_cost": base_cost,
        "history_fixed_cost": FIXED_HISTORY_COST,
        "compare_cost": compare_cost,
        "rt_extra_cost": extra_cost,
        "active": active,
        "occupied": occ,
        "history": w.history,
        "pre_rel": X,
        "delta": [(k, *v) for k, v in sorted(delta.items())],
        "input_changes": [(j, k, x, y) for j in range(C) for k, (x, y)
                          in enumerate(zip(b.rows[j][M:M + 48], after_input[j][M:M + 48])) if x != y],
        "age_releases": list(releases),
        "gate": [list(e) for e in gates],
        "offered": [_relation_image(r) for r in sorted(rels, key=lambda r: (r.actor, r.address))],
        "activation": sorted(support),
        "activated": [_relation_image(r) for r in sorted(eligible, key=lambda r: (r.actor, r.address))],
        "accepted": [_relation_image(r) for r in final_accepted],
        "first_pass_accepted": [_relation_image(r) for r in sorted(accepted1, key=lambda r: (r.actor, r.address))],
        "conflict": list(first_conflict),
        "status": final_status,
        "rt_status": rt_status,
        "rt_material_changed_fields": [[j, k, old, new] for (j, k), (old, new) in sorted(changed.items())],
        "rt_second_pass_offered": [_relation_image(r) for r in second_offered],
        "rt_second_pass_details": second_details,
        "rt_second_pass_accepted": [_relation_image(r) for r in second_accepted],
        "rt_second_pass_rejected": second_rejected,
        "rt_read_view_material_diff_count": sum(
            1 for j in range(C) for k in range(M, BORN) if read_rows[j][k] != X[j][k]
        ),
        "firstfill": fills,
        "relation_changes": changed_final,
        "allocation": [j for j in range(C) if X[j][S] == 0 and rows[j][S] == 1],
        "seal": [j for j in range(C) if X[j][S] == 1 and rows[j][S] == 2 and rows[j][E] == X[j][E]],
        "released": [j for j in range(C) if X[j][S] != 0 and rows[j][S] == 0],
        "image": after.image(),
    }
    return after, ledger


def step_rt1(w, mode="actual", reverse=False):
    return evolve_rt1(w, mode=mode, reverse=reverse, record=True)


def advance_rt1(w, mode="actual", reverse=False):
    return evolve_rt1(w, mode=mode, reverse=reverse, record=False)[0]
