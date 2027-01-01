#!/usr/bin/env python3
"""Independent candidate U1-R-MAV-1: material-value-addressed mapping v1.

Frozen first pass is exactly U1-R G1 prepare/activation/composition.  Only
when the first pass commits and changes at least one ordinary material field
(9 <= absolute field < 101) may an unaccepted first-pass READ/WRITE relation
that reads a changed material field enter a second, value-mapped pass.

For each such relation r, the first sorted changed material source field
(j,k) has actual value v = rows1[j][k].  In mode 'actual', selected value is
s = v; in mode 'variant', s = (v + 1) % 3.  The same actor/window is re-derived
on a read view of rows1 in which the mapping address P0 and source material
field are both set to s.  The source field remains in the new relation's reads
(it is genuinely consumed to choose the target), and the re-derived target
read/write is kept.  A second-pass relation requires nonempty writes.

Acceptance uses a symmetric whole-writer conflict rule over first-pass
accepted relations plus second-pass candidates: if a written field has more
than one distinct proposed value, ALL writers (old or new) of that field are
rejected.  If the resulting union is illegal, the whole transaction is
Q-rejected and rows remain X.  There is no old-relation priority.  Extra cost
is sum(1 + len(r.reads)) over accepted/provisional second-pass relations, and
is charged explicitly on top of the frozen first-pass cost.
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

CANDIDATE_ID = "U1-R-MAV-1"
LAW_NAME = "material-value-addressed-mapping-v1"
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


def _mapped_view(rows1, src, selected):
    """Set the source material value and selected P0 address to selected."""
    return st.patch(rows1, {src: selected, (src[0], P0): selected})


def _symmetric_compose(X, first_accepted, new_candidates, t):
    """Generic whole-writer conflict resolution with no old priority.

    Returns (rows, accepted, conflict_fields, status, rejected_details).
    """
    combined = list(first_accepted) + list(new_candidates)
    values = defaultdict(set)
    for r in combined:
        for f, v in r.writes:
            values[f].add(v)
    conflicts = sorted(f for f, vs in values.items() if len(vs) > 1)
    conflict_set = set(conflicts)
    survivors = []
    rejected = []
    for r in combined:
        hit = sorted((f for f, _ in r.writes if f in conflict_set))
        if hit:
            rejected.append({
                "actor": r.actor, "address": r.address,
                "reason": "symmetric_writer_conflict",
                "conflict_fields": [[int(f[0]), int(f[1])] for f in hit],
            })
        else:
            survivors.append(r)
    if not survivors:
        rows = st.patch(X, {})
        if st.legal(rows, t):
            return rows, (), conflicts, "COMMIT", rejected
        return X, (), conflicts, "Q_REJECT", rejected
    union = {}
    for r in survivors:
        for f, v in r.writes:
            if f in union and union[f] != v:
                raise AssertionError("unresolved duplicate writer")
            union[f] = v
    result = st.patch(X, union)
    if not st.legal(result, t):
        for r in survivors:
            rejected.append({
                "actor": r.actor, "address": r.address,
                "reason": "q_reject_union",
            })
        return X, (), conflicts, "Q_REJECT", rejected
    return result, tuple(sorted(survivors, key=lambda r: (r.actor, r.address))), conflicts, "COMMIT", rejected


def evolve_mav1(w, *, mode="actual", reverse=False, record=True):
    if type(w) is not st.HistoryWorld:
        raise ValueError("complete U1-R HistoryWorld required")
    if mode not in ("actual", "variant"):
        raise ValueError("unknown candidate mode")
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

    changed = _material_changes(X, rows1)
    changed_fields = sorted(changed)
    first_keys = {(r.actor, r.address) for r in accepted1}
    mapping_candidates = []
    mapping_details = []
    second_candidates = []
    second_details = []
    extra_cost = 0
    mapping_status = "FIRST_NOT_COMMIT"
    final_rows = rows1
    final_accepted = tuple(sorted(accepted1, key=lambda r: (r.actor, r.address)))
    final_status = first_status
    final_conflict = list(first_conflict)
    rejected_details = []

    if first_status == "COMMIT" and changed_fields:
        mapping_status = "COMMIT_NO_VALUE_MAPPED_CANDIDATE"
        ordered_offered = sorted(rels, key=lambda r: (r.actor, r.address))
        for r in ordered_offered:
            if (r.actor, r.address) in first_keys:
                continue
            if r.kind not in ("READ", "WRITE"):
                continue
            src_candidates = sorted(
                f for f, _ in r.reads
                if M <= f[1] < BORN and rows1[f[0]][f[1]] != X[f[0]][f[1]]
            )
            if not src_candidates:
                continue
            src = src_candidates[0]
            actual_value = rows1[src[0]][src[1]]
            selected = actual_value if mode == "actual" else (actual_value + 1) % 3
            view = _mapped_view(rows1, src, selected)
            derived = rel.derive(view, r.actor, r.address, t, occ, active)
            if derived is None:
                mapping_details.append({
                    "actor": r.actor, "address": r.address, "kind": r.kind,
                    "source_field": [int(src[0]), int(src[1])],
                    "actual_value": actual_value, "selected_value": selected,
                    "decision": False, "reason": "derive_none",
                })
                continue
            if not derived.writes:
                mapping_details.append({
                    "actor": r.actor, "address": r.address, "kind": derived.kind,
                    "source_field": [int(src[0]), int(src[1])],
                    "actual_value": actual_value, "selected_value": selected,
                    "decision": False, "reason": "no_writes",
                    "mapped_word": list(derived.word),
                    "mapped_writes": [[[int(f[0]), int(f[1])], v] for f, v in derived.writes],
                })
                continue
            reads = dict(derived.reads)
            reads[src] = view[src[0]][src[1]]
            mapped = rel.Rel(
                derived.actor, derived.address, derived.word, derived.kind,
                tuple(sorted(reads.items())),
                derived.writes,
            )
            second_candidates.append(mapped)
            mapping_candidates.append(mapped)
            mapping_details.append({
                "actor": r.actor, "address": r.address, "kind": mapped.kind,
                "source_field": [int(src[0]), int(src[1])],
                "actual_value": actual_value, "selected_value": selected,
                "decision": True,
                "mapped_word": list(mapped.word),
                "reads": [[list(f), v] for f, v in mapped.reads],
                "writes": [[list(f), v] for f, v in mapped.writes],
                "source_consumed": [list(src), view[src[0]][src[1]]],
                "target_reads": [
                    [list(f), v] for f, v in mapped.reads
                    if f == (src[0], M + selected)
                ],
                "derived_from_view_material_address": int(P0),
            })
        if mapping_candidates:
            extra_cost = sum(1 + len(r.reads) for r in mapping_candidates)
            if cost1 + extra_cost > GRANT:
                raise ValueError("MAV-1 second-pass credit envelope")
            final_rows, final_accepted, conflicts2, status2, rejected_details = _symmetric_compose(
                X, accepted1, second_candidates, t
            )
            final_status = status2
            final_conflict = conflicts2 if conflicts2 else list(first_conflict)
            mapping_status = (
                "COMMIT_VALUE_MAPPING" if status2 == "COMMIT" else "Q_REJECT_VALUE_MAPPING"
            )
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
        "mav_mode": mode,
        "profile": b.profile,
        "tick": t,
        "token": token,
        "before": w.digest(),
        "after": after.digest(),
        "cost": cost,
        "base_cost": base_cost,
        "history_fixed_cost": FIXED_HISTORY_COST,
        "compare_cost": compare_cost,
        "mav_extra_cost": extra_cost,
        "compare_charged": compare_charged,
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
        "conflict": final_conflict,
        "status": final_status,
        "mav_status": mapping_status,
        "mav_material_changed_fields": [[j, k, old, new] for (j, k), (old, new) in sorted(changed.items())],
        "mav_mapping_details": mapping_details,
        "mav_second_pass_candidates": [_relation_image(r) for r in second_candidates],
        "mav_second_pass_accepted": [
            _relation_image(r) for r in final_accepted if (r.actor, r.address) in {
                (c.actor, c.address) for c in second_candidates
            }
        ],
        "mav_rejected": rejected_details,
        "firstfill": fills,
        "relation_changes": changed_final,
        "allocation": [j for j in range(C) if X[j][S] == 0 and rows[j][S] == 1],
        "seal": [j for j in range(C) if X[j][S] == 1 and rows[j][S] == 2 and rows[j][E] == X[j][E]],
        "released": [j for j in range(C) if X[j][S] != 0 and rows[j][S] == 0],
        "image": after.image(),
    }
    return after, ledger


def step_mav1(w, mode="actual", reverse=False):
    return evolve_mav1(w, mode=mode, reverse=reverse, record=True)


def advance_mav1(w, mode="actual", reverse=False):
    return evolve_mav1(w, mode=mode, reverse=reverse, record=False)[0]
