#!/usr/bin/env python3
"""Independent candidate U1-R-MLC-1: material-word lifecycle coupling v1.

Frozen G1 first pass is unchanged.  After accepted first-pass writes, any
active actor whose material word window actually changed (raw 4-trit word
X->rows1) and whose S became 3 (halted in the same transaction) is generically
considered for material-word lifecycle qualification:

- build a qualification state with only S restored to 2 for that actor;
- re-run frozen derive on the actual new material word (or, in diagnostic
  'oldword_control' mode, on the preimage word cells in a temporary diagnostic
  basis; control is not claimed as positive);
- a new relation at a changed window qualifies only if it is frozen-derivable,
  has nonempty writes including a non-S write, its word equals the actual
  changed material word, and every read source is either legal preimage X or a
  surviving stage-1 accepted producer value (rooted);
- qualification generically supersedes the old-word accepted relation at the
  changed window and all first-pass accepted writers of the qualified actor's
  S field, records exact superseded relations/conflicts, and commits generic
  lifecycle writes S:=2, FAULT:=0 for that actor; all other retained first-pass
  accepted functions stay accepted and their writes stay in final rows;
- if conflicts/illegal union occur, qualification falls back atomically to the
  frozen first-pass result (no hidden partial state);
- added scan/qualification-attempt/lifecycle cost is charged explicitly.

No UID/window/address/word is special-cased; no unconditional keepalive: only
actors with an actual raw word change, same-transaction S->3, and a valid
rooted nonempty new-word frozen relation qualify.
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

CANDIDATE_ID = "U1-R-MLC-1"
LAW_NAME = "material-word-lifecycle-coupling-v1"
C = st.C
E, S, P0, P1, R0, R1, PARENT, CHILD, FAULT = (
    st.E, st.S, st.P0, st.P1, st.R0, st.R1, st.PARENT, st.CHILD, st.FAULT
)
M = st.M
BORN = st.BORN
GRANT = st.GRANT
FIXED_HISTORY_COST = tr.FIXED_HISTORY_COST


def _windows(profile):
    return tuple(range(48 if profile == "compat" else 0, 92, 4))


def _rel_id(r):
    return "S1:%d:%d" % (r.actor, r.address)


def raw_word_changes(X, rows1, active, profile):
    out = []
    for j in active:
        for k in _windows(profile):
            old = list(X[j][M + k:M + k + 4])
            new = list(rows1[j][M + k:M + k + 4])
            if old != new:
                out.append({
                    "actor": j, "window": k, "old_word": old, "new_word": new,
                    "changed_cells": [
                        [M + k + i, X[j][M + k + i], rows1[j][M + k + i]]
                        for i in range(4) if X[j][M + k + i] != rows1[j][M + k + i]
                    ],
                })
    return out


def evolve_mlc1(w, *, mode="actual", reverse=False, record=True):
    if type(w) is not st.HistoryWorld:
        raise ValueError("complete U1-R HistoryWorld required")
    if mode not in ("actual", "oldword_control"):
        raise ValueError("unknown MLC mode")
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
    else:
        cost1 = requested_cost1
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

    windows = _windows(b.profile)
    scan_cost = len(active) * len(windows)
    raw_changes = raw_word_changes(X, rows1, active, b.profile) if first_status == "COMMIT" else []
    # Group raw changes by actor.
    by_actor = defaultdict(list)
    for ch in raw_changes:
        by_actor[ch["actor"]].append(ch)
    a1_write_map = defaultdict(list)
    a1_value = {}
    for r in accepted1:
        for f, v in r.writes:
            key = (int(f[0]), int(f[1]))
            a1_write_map[key].append(_rel_id(r))
            a1_value[key] = v

    attempts = []
    qualifications = []
    superseded = []
    conflicts = []
    lifecycle_writes = {}
    new_accepted = []
    qual_ok_actors = set()
    attempt_cost = 0

    if first_status == "COMMIT":
        for j in sorted(by_actor):
            # Generic precondition: actor was active/live pre-pass and is
            # halted S=3 in rows1; only changed windows with actual raw word
            # change can qualify.
            if not (X[j][S] == 2 and rows1[j][S] == 3):
                continue
            valid_news = []
            old_word_windows = []
            for ch in by_actor[j]:
                k = ch["window"]
                # qualification view: only S restored; control reverts changed
                # word cells to preimage X for diagnostic old-word reading.
                qwrites = {(j, S): 2}
                if mode == "oldword_control":
                    for cell_abs, xval, _ in ch["changed_cells"]:
                        qwrites[(j, cell_abs)] = xval
                qrows = st.patch(rows1, qwrites)
                r2 = rel.derive(qrows, j, k, t, occ, active)
                attempt_cost += 1 + (len(r2.reads) if r2 is not None else 0)
                att = {
                    "actor": j, "window": k,
                    "mode_word": [qrows[j][M + k + i] for i in range(4)],
                    "actual_new_word": ch["new_word"],
                    "derived": r2 is not None,
                    "derived_word": list(r2.word) if r2 is not None else None,
                    "derived_kind": r2.kind if r2 is not None else None,
                    "derived_writes": [[list(f), v] for f, v in r2.writes] if r2 is not None else [],
                    "decision": False,
                    "reason": None,
                }
                if r2 is None:
                    att["reason"] = "derive_none"
                elif not r2.writes:
                    att["reason"] = "no_writes"
                elif list(r2.word) != ch["new_word"]:
                    att["reason"] = "word_not_actual_changed_material_word"
                elif not any((int(f[0]), int(f[1])) != (j, S) for f, _ in r2.writes):
                    att["reason"] = "no_non_S_production"
                else:
                    read_sources = []
                    invalid = None
                    changed_read_sources = []
                    for f, v in r2.reads:
                        key = (int(f[0]), int(f[1]))
                        if key[0] == j and key[1] == S:
                            # qualification state restores live S=2 from X[j][S];
                            # this is the generic lifecycle precondition, not a
                            # stage1 A1 write source.
                            if v != X[j][S]:
                                invalid = "qualification_S_preimage_mismatch"
                                break
                            read_sources.append({
                                "field": list(key), "value": v,
                                "source": "qualification_preimage_S",
                                "producers": [],
                            })
                            continue
                        if key in a1_write_map:
                            if v != a1_value[key]:
                                invalid = "producer_value_mismatch"
                                break
                            src = {"field": list(key), "value": v, "source": "stage1",
                                   "producers": list(a1_write_map[key])}
                        else:
                            xval = X[key[0]][key[1]]
                            if v != xval:
                                invalid = "dangling_preimage_mismatch"
                                break
                            src = {"field": list(key), "value": v, "source": "pre",
                                   "producers": []}
                        read_sources.append(src)
                        if (M <= key[1] < BORN and key in a1_write_map
                                and X[key[0]][key[1]] != rows1[key[0]][key[1]]):
                            changed_read_sources.append({
                                "field": list(key), "value": v,
                                "producers": list(a1_write_map[key]),
                                "source": "stage1",
                            })
                    if invalid:
                        att["reason"] = invalid
                    elif not changed_read_sources:
                        att["reason"] = "no_changed_material_read_source"
                    else:
                        att["decision"] = True
                        att["reason"] = "qualified"
                        att["read_sources"] = read_sources
                        att["changed_material_read_sources"] = changed_read_sources
                        valid_news.append((ch, r2, read_sources, changed_read_sources))
                        old_word_windows.append(k)
                attempts.append(att)
            if valid_news:
                # supersede old-word relations at changed windows and all
                # accepted S writers for this actor (exact conflict recorded)
                supersede_ids = {}
                for ch, r2, rs, crs in valid_news:
                    for r in accepted1:
                        if r.actor == j and r.address == ch["window"]:
                            supersede_ids[_rel_id(r)] = {
                                "relation": _relation_image(r),
                                "reasons": ["old_word_at_changed_window"],
                            }
                for r in accepted1:
                    if any(int(f[0]) == j and int(f[1]) == S for f, _ in r.writes):
                        supersede_ids.setdefault(_rel_id(r), {
                            "relation": _relation_image(r),
                            "reasons": [],
                        })
                        if "S_lifecycle_superseded_by_requalification" not in supersede_ids[_rel_id(r)]["reasons"]:
                            supersede_ids[_rel_id(r)]["reasons"].append(
                                "S_lifecycle_superseded_by_requalification")
                # verify all stage1 read producers survive the supersession
                bad_prod = False
                for ch, r2, rs, crs in valid_news:
                    for cr in crs:
                        for pid in cr["producers"]:
                            if pid in supersede_ids:
                                bad_prod = True
                if bad_prod:
                    for ch, r2, rs, crs in valid_news:
                        for att in attempts:
                            if att["actor"] == j and att["window"] == ch["window"]:
                                att["decision"] = False
                                att["reason"] = "producer_would_be_superseded"
                else:
                    qual_ok_actors.add(j)
                    for pid, info in sorted(supersede_ids.items()):
                        info["producer_id"] = pid
                        superseded.append(info)
                        conflicts.append({
                            "actor": j, "producer_id": pid,
                            "reasons": info["reasons"],
                            "note": "old relation superseded by generic material-word lifecycle rule",
                        })
                    lifecycle_writes[(j, S)] = 2
                    lifecycle_writes[(j, FAULT)] = 0
                    qualifications.append({
                        "actor": j, "old_S": X[j][S], "rows1_S": rows1[j][S],
                        "final_S": 2, "old_FAULT": X[j][FAULT], "final_FAULT": 0,
                        "superseded_ids": sorted(supersede_ids),
                        "new_windows": sorted(old_word_windows),
                    })
                    for ch, r2, rs, crs in valid_news:
                        new_accepted.append({
                            "actor": j, "address": ch["window"],
                            "rel": r2, "read_sources": rs,
                            "changed_material_read_sources": crs,
                            "old_word": ch["old_word"], "new_word": ch["new_word"],
                        })

    applied = bool(qual_ok_actors)
    final_rows = rows1
    final_accepted = tuple(sorted(accepted1, key=lambda r: (r.actor, r.address)))
    final_status = first_status
    mlc_status = "NO_QUALIFICATION"
    if applied:
        superseded_ids = {x["producer_id"] for x in superseded}
        kept = [r for r in accepted1 if _rel_id(r) not in superseded_ids]
        union = {}
        for r in kept:
            for f, v in r.writes:
                union[(int(f[0]), int(f[1]))] = v
        for item in new_accepted:
            for f, v in item["rel"].writes:
                union[(int(f[0]), int(f[1]))] = v
        for k, v in lifecycle_writes.items():
            union[k] = v
        # explicit conflict check over final union values
        values = defaultdict(set)
        for r in kept:
            for f, v in r.writes:
                values[(int(f[0]), int(f[1]))].add(v)
        for item in new_accepted:
            for f, v in item["rel"].writes:
                values[(int(f[0]), int(f[1]))].add(v)
        for k, v in lifecycle_writes.items():
            values[k].add(v)
        conflict_fields = sorted(f for f, vs in values.items() if len(vs) > 1)
        result = st.patch(X, union)
        if conflict_fields or not st.legal(result, t):
            applied = False
            mlc_status = "QUALIFICATION_FALLBACK_CONFLICT_OR_ILLEGAL"
            final_rows = rows1
            final_accepted = tuple(sorted(accepted1, key=lambda r: (r.actor, r.address)))
            final_status = first_status
        else:
            final_rows = result
            final_accepted = tuple(sorted(
                kept + [item["rel"] for item in new_accepted],
                key=lambda r: (r.actor, r.address),
            ))
            final_status = "COMMIT"
            mlc_status = "QUALIFICATION_COMMIT"
    elif first_status == "COMMIT" and raw_changes:
        mlc_status = "RAW_WORD_CHANGES_NO_VALID_QUALIFICATION"
    elif first_status == "COMMIT":
        mlc_status = "NO_RAW_WORD_CHANGE"

    lifecycle_cost = (2 * len(qual_ok_actors)) if applied else 0
    extra_cost = scan_cost + attempt_cost + lifecycle_cost
    if cost1 + extra_cost > GRANT:
        raise ValueError("MLC-1 lifecycle coupling credit envelope")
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
    found_new = {(o["actor"], o["address"]): o for o in new_accepted} if applied else {}
    ledger = {
        "candidate_id": CANDIDATE_ID,
        "law": LAW_NAME,
        "mlc_mode": mode,
        "profile": b.profile,
        "tick": t,
        "token": token,
        "before": w.digest(),
        "after": after.digest(),
        "cost": cost,
        "base_cost": base_cost,
        "history_fixed_cost": FIXED_HISTORY_COST,
        "compare_cost": compare_cost,
        "mlc_scan_cost": scan_cost,
        "mlc_attempt_cost": attempt_cost,
        "mlc_lifecycle_cost": lifecycle_cost,
        "mlc_extra_cost": extra_cost,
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
        "mlc_status": mlc_status,
        "mlc_raw_word_changes": raw_changes,
        "mlc_attempts": attempts,
        "mlc_qualifications": qualifications,
        "mlc_superseded": superseded,
        "mlc_conflicts": conflicts,
        "mlc_lifecycle_writes": [{"field": list(k), "value": v}
                                 for k, v in sorted(lifecycle_writes.items())] if applied else [],
        "mlc_new_accepted": [
            {"actor": o["actor"], "address": o["address"],
             "relation": _relation_image(o["rel"]),
             "read_sources": o["read_sources"],
             "changed_material_read_sources": o["changed_material_read_sources"],
             "old_word": o["old_word"], "new_word": o["new_word"]}
            for o in new_accepted if (o["actor"], o["address"]) in found_new
        ] if applied else [],
        "firstfill": fills,
        "relation_changes": changed_final,
        "allocation": [j for j in range(C) if X[j][S] == 0 and rows[j][S] == 1],
        "seal": [j for j in range(C) if X[j][S] == 1 and rows[j][S] == 2 and rows[j][E] == X[j][E]],
        "released": [j for j in range(C) if X[j][S] != 0 and rows[j][S] == 0],
        "image": after.image(),
    }
    return after, ledger


def step_mlc1(w, mode="actual", reverse=False):
    return evolve_mlc1(w, mode=mode, reverse=reverse, record=True)


def advance_mlc1(w, mode="actual", reverse=False):
    return evolve_mlc1(w, mode=mode, reverse=reverse, record=False)[0]
