#!/usr/bin/env python3
"""Independent candidate U1-R-MRR-1: material-staged rooted re-derivation v1.

Frozen U1-R first pass is unchanged.  A second pass re-runs the frozen
material reader `derive` on the actual committed material rows1 produced by
first-pass accepted relations (no external formula and no temporary view).
Only unaccepted READ/WRITE/other frozen-derivable relations whose actual
material reads include a material field changed by first-pass accepted writes
can enter.  Every non-preimage read of a second-stage relation must be
provided by a surviving accepted stage-1 producer (same-value source
substitution by preimage is rejected), giving a two-level rooted generation
DAG.  Symmetric whole-writer conflict and iterative rejection propagation are
applied to the union; the whole transaction is Q-rejected if the final union
is illegal.  This module is a concrete candidate source; the U1H8 deliverable
is a fixed-archive structural refutation of this candidate class, not a new
machine capability claim.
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

CANDIDATE_ID = "U1-R-MRR-1"
LAW_NAME = "material-staged-rooted-rederivation-v1"
C = st.C
E, S, P0, P1, R0, R1, PARENT, CHILD, FAULT = (
    st.E, st.S, st.P0, st.P1, st.R0, st.R1, st.PARENT, st.CHILD, st.FAULT
)
M = st.M
BORN = st.BORN
GRANT = st.GRANT
FIXED_HISTORY_COST = tr.FIXED_HISTORY_COST


def material_changed_fields(X, rows):
    return {
        (j, k): (X[j][k], rows[j][k])
        for j in range(C) for k in range(M, BORN)
        if X[j][k] != rows[j][k]
    }


def derive_offered(rows, active, occ, t, profile):
    windows = range(48 if profile == "compat" else 0, 92, 4)
    out = []
    for j in active:
        for k in windows:
            r = rel.derive(rows, j, k, t, occ, active)
            if r is not None:
                out.append(r)
    return tuple(out)


def _stage1_entries(X, accepted1):
    entries = []
    producer_index = defaultdict(list)
    for r in sorted(accepted1, key=lambda r: (r.actor, r.address)):
        rid = "S1:%d:%d" % (r.actor, r.address)
        reads = []
        for f, v in r.reads:
            reads.append({"field": [int(f[0]), int(f[1])], "value": v,
                          "source": "pre", "producers": []})
        entries.append({
            "id": rid, "stage": 1, "rel": r, "reads": reads,
            "writes": [[list(f), v] for f, v in r.writes],
        })
        for f, v in r.writes:
            producer_index[(int(f[0]), int(f[1]))].append(rid)
    return entries, dict(producer_index)


def plan_stage2(X, rows1, active, occ, t, profile, accepted1):
    """Pure planning of U1-R-MRR-1 stage-2 material candidates (no transition)."""
    first_keys = {(r.actor, r.address) for r in accepted1}
    a1_entries, producer_index = _stage1_entries(X, accepted1)
    producer_value = {}
    for r in accepted1:
        for f, v in r.writes:
            producer_value[(int(f[0]), int(f[1]))] = v
    changed = material_changed_fields(X, rows1)
    offered2 = derive_offered(rows1, active, occ, t, profile)
    candidates = []
    rejected = []
    for r in sorted(offered2, key=lambda r: (r.actor, r.address)):
        if (r.actor, r.address) in first_keys:
            continue
        if not r.writes:
            continue
        read_sources = []
        invalid = None
        changed_mat_reads = []
        for f, v in r.reads:
            fk = (int(f[0]), int(f[1]))
            if fk in producer_index:
                if v != producer_value[fk]:
                    invalid = "producer_value_mismatch"
                    break
                read_sources.append({
                    "field": list(fk), "value": v, "source": "rel",
                    "producers": list(producer_index[fk]),
                })
                if fk in changed:
                    changed_mat_reads.append({
                        "field": list(fk), "value": v,
                        "preimage_value": X[fk[0]][fk[1]],
                        "producers": list(producer_index[fk]),
                    })
            else:
                if v != X[fk[0]][fk[1]]:
                    invalid = "dangling_read_value"
                    break
                read_sources.append({
                    "field": list(fk), "value": v, "source": "pre",
                    "producers": [],
                })
        if invalid:
            rejected.append({"actor": r.actor, "address": r.address,
                             "reason": invalid, "word": list(r.word)})
            continue
        if not changed_mat_reads:
            continue
        candidates.append({
            "actor": r.actor, "address": r.address, "kind": r.kind,
            "word": list(r.word), "writes": [[list(f), v] for f, v in r.writes],
            "read_sources": read_sources,
            "changed_material_reads": changed_mat_reads,
            "rel": r,
        })
    return {
        "offered2": offered2,
        "a1_entries": a1_entries,
        "producer_index": producer_index,
        "changed_material_fields": [[j, k, old, new]
                                    for (j, k), (old, new) in sorted(changed.items())],
        "candidates": candidates,
        "rejected": rejected,
    }


def validate_rooted_provenance(entries, preimage, stage_write_index):
    """Validate declared read-source versions/roots/DAG; rejects cycles,
    dangling producers, and same-value source substitution for stage>1."""
    by_id = {e["id"]: e for e in entries}
    accepted_ids = set(by_id)
    final_writes = {}
    for e in entries:
        for f, v in e["writes"]:
            final_writes.setdefault((int(f[0]), int(f[1])), {})
            final_writes[(int(f[0]), int(f[1]))].setdefault(v, []).append(e["id"])
    violations = []
    edges = defaultdict(set)
    for e in entries:
        eid = e["id"]
        for rd in e["reads"]:
            f = (int(rd["field"][0]), int(rd["field"][1]))
            v = rd["value"]
            src = rd["source"]
            if src == "pre":
                if preimage.get(f) != v:
                    violations.append({"id": eid, "reason": "preimage_mismatch",
                                       "field": list(f), "value": v})
                if e["stage"] > 1 and f in stage_write_index and stage_write_index[f]:
                    violations.append({"id": eid, "reason": "same_value_source_substitution",
                                       "field": list(f), "value": v})
            elif src == "rel":
                prods = list(rd.get("producers", []))
                if not prods:
                    violations.append({"id": eid, "reason": "missing_producer",
                                       "field": list(f), "value": v})
                for pid in prods:
                    p = by_id.get(pid)
                    if p is None or pid not in accepted_ids:
                        violations.append({"id": eid, "reason": "dangling_producer",
                                           "field": list(f), "value": v,
                                           "producer": pid})
                        continue
                    if p["stage"] >= e["stage"]:
                        violations.append({"id": eid, "reason": "generation_order_violation",
                                           "field": list(f), "value": v,
                                           "producer": pid})
                    if not any(int(ff[0]) == f[0] and int(ff[1]) == f[1] and vv == v
                               for ff, vv in p["writes"]):
                        violations.append({"id": eid, "reason": "producer_value_mismatch",
                                           "field": list(f), "value": v,
                                           "producer": pid})
                    edges[eid].add(pid)
            else:
                violations.append({"id": eid, "reason": "unknown_source_kind"})
    # cycle detection and root reachability over declared relation edges
    state = {}

    def dfs(u, stack):
        state[u] = 1
        for v in edges.get(u, ()):
            if state.get(v) == 1:
                violations.append({"id": u, "reason": "cycle_dependency",
                                   "producer": v})
            elif state.get(v, 0) == 0:
                dfs(v, stack)
        state[u] = 2
    for e in entries:
        if state.get(e["id"], 0) == 0:
            dfs(e["id"], [])
    memo = {}

    def rooted(u, seen):
        if u in memo:
            return memo[u]
        if u in seen:
            return False
        e = by_id[u]
        rel_prods = []
        for rd in e["reads"]:
            if rd["source"] == "rel":
                rel_prods.extend(rd.get("producers", []))
        ok = all(v in by_id and rooted(v, seen | {u}) for v in rel_prods)
        memo[u] = ok
        return ok
    reachable = [e["id"] for e in entries if rooted(e["id"], set())]
    if len(reachable) != len(entries):
        for e in entries:
            if e["id"] not in reachable:
                violations.append({"id": e["id"], "reason": "unrooted_relation"})
    return {
        "ok": not violations,
        "violations": violations,
        "accepted_count": len(entries),
        "root_reachable_count": len(reachable),
        "root_reachable_ids": sorted(reachable),
        "stage_write_fields": len(stage_write_index),
    }


def evolve_mrr1(w, *, reverse=False, record=True):
    """Candidate transition; not executed in the U1H8 fixed-archive refutation."""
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
    plan = plan_stage2(X, rows1, active, occ, t, b.profile, accepted1) if first_status == "COMMIT" else {
        "offered2": (), "a1_entries": _stage1_entries(X, accepted1)[0],
        "producer_index": {}, "changed_material_fields": [], "candidates": [], "rejected": [],
    }
    offered2_cost = sum(1 + len(r.reads) for r in plan["offered2"])
    provenance_cost = sum(1 + len(r.reads) for c in plan["candidates"]
                          for r in [c["rel"]])
    extra_cost = offered2_cost + provenance_cost if first_status == "COMMIT" else 0
    if cost1 + extra_cost > GRANT:
        raise ValueError("MRR-1 stage2 credit envelope")
    entries = {e["id"]: dict(e) for e in plan["a1_entries"]}
    for c in plan["candidates"]:
        rid = "S2:%d:%d" % (c["actor"], c["address"])
        entries[rid] = {
            "id": rid, "stage": 2, "rel": c["rel"],
            "reads": c["read_sources"], "writes": c["writes"],
        }
    rejected = []
    conflict_rejections = []
    while True:
        active_ids = set(entries)
        values = defaultdict(set)
        for e in entries.values():
            for f, v in e["writes"]:
                values[(int(f[0]), int(f[1]))].add(v)
        conflicts = sorted(f for f, vs in values.items() if len(vs) > 1)
        cset = set(conflicts)
        removed = []
        for rid in list(active_ids):
            e = entries[rid]
            hit = sorted({(int(f[0]), int(f[1])) for f, _ in e["writes"]} & cset)
            if hit:
                conflict_rejections.append({"id": rid, "conflict_fields": [list(f) for f in hit]})
                removed.append(rid)
        for rid in removed:
            entries.pop(rid, None)
        # propagate rejection to stage-2 consumers whose stage-1 producer vanished
        removed2 = []
        for rid, e in list(entries.items()):
            if e["stage"] <= 1:
                continue
            bad = False
            for rd in e["reads"]:
                if rd["source"] == "rel":
                    if not any(pid in entries for pid in rd.get("producers", [])):
                        bad = True
            if bad:
                rejected.append({"id": rid, "reason": "producer_rejected_dependency"})
                removed2.append(rid)
        for rid in removed2:
            entries.pop(rid, None)
        if not removed and not removed2:
            break
    if not entries:
        final_rows, final_accepted, final_status = X, (), "COMMIT"
    else:
        union = {}
        for e in entries.values():
            for f, v in e["writes"]:
                key = (int(f[0]), int(f[1]))
                if key in union and union[key] != v:
                    raise AssertionError("unresolved conflict")
                union[key] = v
        result = st.patch(X, union)
        if st.legal(result, t):
            final_rows = result
            final_accepted = tuple(sorted((e["rel"] for e in entries.values()),
                                          key=lambda r: (r.actor, r.address)))
            final_status = "COMMIT"
        else:
            final_rows, final_accepted, final_status = X, (), "Q_REJECT"
    preimage_vals = {(j, k): X[j][k] for j in range(C) for k in range(102)}
    stage_write_index = {}
    for f in plan.get("producer_index", {}):
        stage_write_index[f] = list(plan["producer_index"][f])
    prov = validate_rooted_provenance(
        [entries[e["id"]] for e in entries], preimage_vals, stage_write_index
    ) if final_status == "COMMIT" else {"ok": False, "violations": [], "root_reachable_count": 0,
                                        "accepted_count": 0, "root_reachable_ids": [],
                                        "stage_write_fields": 0}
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
    stage2_keys = {(c["actor"], c["address"]) for c in plan["candidates"]}
    ledger = {
        "candidate_id": CANDIDATE_ID,
        "law": LAW_NAME,
        "profile": b.profile,
        "tick": t,
        "token": token,
        "before": w.digest(),
        "after": after.digest(),
        "cost": cost,
        "base_cost": base_cost,
        "history_fixed_cost": FIXED_HISTORY_COST,
        "compare_cost": compare_cost,
        "mrr_extra_cost": extra_cost,
        "mrr_offered2_cost": offered2_cost,
        "mrr_provenance_cost": provenance_cost,
        "active": active,
        "occupied": occ,
        "history": w.history,
        "pre_rel": X,
        "delta": [(k, *v) for k, v in sorted(delta.items())],
        "offered": [_relation_image(r) for r in sorted(rels, key=lambda r: (r.actor, r.address))],
        "activation": sorted(support),
        "activated": [_relation_image(r) for r in sorted(eligible, key=lambda r: (r.actor, r.address))],
        "accepted": [_relation_image(r) for r in final_accepted],
        "first_pass_accepted": [_relation_image(r) for r in sorted(accepted1, key=lambda r: (r.actor, r.address))],
        "conflict": list(first_conflict),
        "status": final_status,
        "mrr_status": "STAGE2" if final_status == "COMMIT" else final_status,
        "mrr_material_changed_fields": plan["changed_material_fields"],
        "mrr_stage2_offered": [_relation_image(r) for r in plan["offered2"]],
        "mrr_stage2_candidates": [
            {k: v for k, v in c.items() if k != "rel"} for c in plan["candidates"]
        ],
        "mrr_stage2_accepted": [
            _relation_image(r) for r in final_accepted
            if (r.actor, r.address) in stage2_keys
        ],
        "mrr_stage2_rejected": plan["rejected"] + rejected,
        "mrr_conflict_rejections": conflict_rejections,
        "mrr_provenance": prov,
        "mrr_provenance_entries": [
            {"id": entries[rid]["id"], "stage": entries[rid]["stage"],
             "reads": entries[rid]["reads"], "writes": entries[rid]["writes"]}
            for rid in sorted(entries)
        ],
        "firstfill": fills,
        "relation_changes": changed_final,
        "allocation": [j for j in range(C) if X[j][S] == 0 and rows[j][S] == 1],
        "seal": [j for j in range(C) if X[j][S] == 1 and rows[j][S] == 2 and rows[j][E] == X[j][E]],
        "released": [j for j in range(C) if X[j][S] != 0 and rows[j][S] == 0],
        "image": after.image(),
    }
    return after, ledger


def step_mrr1(w, reverse=False):
    return evolve_mrr1(w, reverse=reverse, record=True)


def advance_mrr1(w, reverse=False):
    return evolve_mrr1(w, reverse=reverse, record=False)[0]
