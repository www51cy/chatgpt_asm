#!/usr/bin/env python3
"""Independent candidate U1-R-ORD-6: persistence/closure/inheritance v1.

Concrete candidate class for U1H10:
- frozen G1 first pass unchanged;
- generic material-word lifecycle qualification for active actors whose S
  became 3 in the same accepted pass and whose raw four-trit material word
  changed; qualification decode uses S=2 restored from preimage, frozen derive
  on the actual changed material word; valid new relation needs nonempty
  non-S writes, actual new word match, changed material reads from stage1;
- staged old/new version records for every field touched by superseded old
  relations, committed stage1 writers, proposed new writes and lifecycle
  writes (old values/producers/new proposed values/status);
- global read-source validator checks ALL read_sources of kept stage1 + new
  stage2 relations: every stage1 producer must survive, values match, stages
  ordered, graph acyclic and rooted; same-value source substitution rejected;
  final provenance failure/conflict/illegal causes atomic fallback to frozen
  first pass;
- proposals and committed results are strictly separated in the ledger;
- `record=False` returns exactly the same successor state as `record=True`;
- explicit scan/attempt/closure/staged/lifecycle cost.  No UID/window/cell
  special case, no input disabling, no persistent private version store
  outside frozen scalar state (this candidate class is the object of the
  U1H10 structural refutation if actual execution fails).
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

CANDIDATE_ID = "U1-R-ORD-6"
LAW_NAME = "integrated-ord-next-mechanism-formation-v1"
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


def _preimage_map(X):
    return {(j, k): X[j][k] for j in range(C) for k in range(102)}


def validate_global_sources(entries, preimage):
    """Global read-source/stage/cycle/root validator over entries.

    Each entry: {id, stage, reads:[{field,value,source,producers}],
    writes:[[field,value]], word?, kind?}.  Sources:
    'pre', 'qualification_preimage_S', 'stage1'.  For stage1 entries reads
    are simultaneous preimage reads; for stage>1 reads must be preimage or
    declared surviving stage1 producers.  Same-value substitution for
    stage>1 using 'pre' on a field written by any stage1 entry is rejected.
    """
    by_id = {e["id"]: e for e in entries}
    ids = set(by_id)
    stage1_fields = set()
    for e in entries:
        if e["stage"] == 1:
            for f, _ in e["writes"]:
                stage1_fields.add((int(f[0]), int(f[1])))
    violations = []
    edges = defaultdict(set)
    writes_by_id = {}
    for e in entries:
        writes_by_id[e["id"]] = [((int(f[0]), int(f[1])), v) for f, v in e["writes"]]
    for e in entries:
        eid = e["id"]
        for rd in e["reads"]:
            f = (int(rd["field"][0]), int(rd["field"][1]))
            v = rd["value"]
            src = rd["source"]
            if src in ("pre", "qualification_preimage_S"):
                if src == "pre" and preimage.get(f) != v:
                    violations.append({"id": eid, "reason": "preimage_mismatch",
                                       "field": list(f), "value": v})
                if src == "qualification_preimage_S" and preimage.get(f) != v:
                    violations.append({"id": eid, "reason": "qualification_S_mismatch",
                                       "field": list(f), "value": v})
                if e["stage"] > 1 and src == "pre" and f in stage1_fields:
                    violations.append({"id": eid, "reason": "same_value_source_substitution",
                                       "field": list(f), "value": v})
            elif src == "stage1":
                prods = list(rd.get("producers", []))
                if not prods:
                    violations.append({"id": eid, "reason": "missing_producer",
                                       "field": list(f), "value": v})
                for pid in prods:
                    if pid not in ids:
                        violations.append({"id": eid, "reason": "dangling_producer",
                                           "field": list(f), "value": v,
                                           "producer": pid})
                        continue
                    p = by_id[pid]
                    if p["stage"] >= e["stage"]:
                        violations.append({"id": eid, "reason": "generation_order_violation",
                                           "field": list(f), "value": v,
                                           "producer": pid})
                    if (f, v) not in writes_by_id.get(pid, []):
                        violations.append({"id": eid, "reason": "producer_value_mismatch",
                                           "field": list(f), "value": v,
                                           "producer": pid})
                    edges[eid].add(pid)
            else:
                violations.append({"id": eid, "reason": "unknown_source_kind"})
    state = {}

    def dfs(u):
        state[u] = 1
        for v in edges.get(u, ()):
            if state.get(v) == 1:
                violations.append({"id": u, "reason": "cycle_dependency",
                                   "producer": v})
            elif state.get(v, 0) == 0:
                dfs(v)
        state[u] = 2
    for e in entries:
        if state.get(e["id"], 0) == 0:
            dfs(e["id"])
    memo = {}

    def rooted(u, seen):
        if u in memo:
            return memo[u]
        if u in seen:
            return False
        e = by_id[u]
        rel_prods = []
        for rd in e["reads"]:
            if rd["source"] == "stage1" and rd.get("producers"):
                for pid in rd["producers"]:
                    if pid not in ids:
                        memo[u] = False
                        return False
                    rel_prods.append(pid)
            elif rd["source"] == "stage1":
                memo[u] = False
                return False
        ok = all(rooted(v, seen | {u}) for v in rel_prods)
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
        "entry_count": len(entries),
        "root_reachable_count": len(reachable),
        "root_reachable_ids": sorted(reachable),
    }


def _stage1_entries(X, accepted1):
    entries = []
    for r in sorted(accepted1, key=lambda r: (r.actor, r.address)):
        rid = "S1:%d:%d" % (r.actor, r.address)
        reads = [{"field": [int(f[0]), int(f[1])], "value": v,
                  "source": "pre", "producers": []} for f, v in r.reads]
        writes = [[[int(f[0]), int(f[1])], v] for f, v in r.writes]
        entries.append({"id": rid, "stage": 1, "reads": reads,
                        "writes": writes, "rel": r})
    return entries


def _raw_word_changes(X, rows1, active, profile):
    out = []
    for j in active:
        for k in _windows(profile):
            old = [X[j][M + k + i] for i in range(4)]
            new = [rows1[j][M + k + i] for i in range(4)]
            if old != new:
                out.append({
                    "actor": j, "window": k, "old_word": old, "new_word": new,
                    "changed_cells": [
                        [M + k + i, X[j][M + k + i], rows1[j][M + k + i]]
                        for i in range(4)
                        if X[j][M + k + i] != rows1[j][M + k + i]
                    ],
                })
    return out


def resolve_ordered_field_writes(entries, lifecycle_writes):
    """Resolve same-field multi-value writers only when all writers form one
    read-to-write causal path: each later writer reads the exact field value
    written by its predecessor (stage1 producer).  Independent competing
    writers or lifecycle conflicts remain unresolved conflicts."""
    writers = defaultdict(list)
    for e in entries:
        for f, v in e["writes"]:
            writers[(int(f[0]), int(f[1]))].append((e["id"], v, e))
    for fk, v in lifecycle_writes.items():
        writers[fk].append(("LIFECYCLE", v, None))
    union = {}
    unresolved = []
    chains = []
    for fk, items in sorted(writers.items()):
        vals = {v for _, v, _ in items}
        if len(vals) == 1:
            union[fk] = next(iter(vals))
            continue
        if any(pid == "LIFECYCLE" for pid, _, _ in items):
            unresolved.append(fk)
            continue
        ids = [pid for pid, _, _ in items]
        valmap = {pid: v for pid, v, _ in items}
        ent = {pid: e for pid, _, e in items}
        succ = {pid: None for pid in ids}
        indeg = {pid: 0 for pid in ids}
        bad = False
        for cid in ids:
            preds = []
            for rd in ent[cid].get("reads", []):
                rf = (int(rd["field"][0]), int(rd["field"][1]))
                if rf == fk and rd.get("source") == "stage1" and rd.get("consumed", False):
                    for pid in rd.get("producers", []):
                        if pid in ids and valmap[pid] == rd["value"] and valmap[pid] != valmap[cid]:
                            if pid not in preds:
                                preds.append(pid)
            if len(preds) > 1:
                bad = True
                break
            if len(preds) == 1:
                p = preds[0]
                if succ[p] is not None and succ[p] != cid:
                    bad = True
                    break
                succ[p] = cid
                indeg[cid] += 1
        if bad or any(indeg[i] > 1 for i in ids):
            unresolved.append(fk)
            continue
        sources = [i for i in ids if indeg[i] == 0]
        sinks = [i for i in ids if succ[i] is None]
        if len(sources) == 1 and len(sinks) == 1:
            path = []
            cur = sources[0]
            seen = set()
            while cur is not None and cur not in seen:
                path.append(cur)
                seen.add(cur)
                cur = succ.get(cur)
            if len(path) == len(ids):
                chains.append({
                    "field": [fk[0], fk[1]],
                    "path": [[pid, valmap[pid]] for pid in path],
                    "terminal_id": path[-1],
                    "terminal_value": valmap[path[-1]],
                })
                union[fk] = valmap[path[-1]]
                continue
        unresolved.append(fk)
    return union, unresolved, chains


def commit_probe(preimage_rows, entries, lifecycle_writes, tick):
    """Pure full-transaction probe used both for logic checks and four
    end-to-end negative controls (returns committed False on any failure)."""
    pre = tuple(tuple(r) for r in preimage_rows)
    gv = validate_global_sources(entries, _preimage_map(pre))
    if not gv["ok"]:
        return {"committed": False, "reason": "GLOBAL_SOURCE_VALIDATION_FAILED",
                "violations": gv["violations"], "chains": []}
    union, unresolved, chains = resolve_ordered_field_writes(entries, lifecycle_writes)
    if unresolved:
        return {"committed": False, "reason": "UNRESOLVED_INDEPENDENT_OR_UNORDERED_CONFLICT",
                "unresolved_fields": [list(f) for f in unresolved], "chains": chains}
    result = st.patch(pre, union)
    if not st.legal(result, tick):
        return {"committed": False, "reason": "FINAL_UNION_ILLEGAL", "chains": chains}
    return {"committed": True, "reason": "COMMIT_ORDERED_PUBLISH",
            "rows": [list(r) for r in result], "chains": chains}


def _compute(w, mode, reverse):
    if type(w) is not st.HistoryWorld:
        raise ValueError("complete U1-R HistoryWorld required")
    if mode not in ("actual", "qual_only", "oldword_control"):
        raise ValueError("unknown ORD mode")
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
            support.append((r.actor, r.address,
                            tuple((key, *delta[key]) for key in sorted(keys)), decision))
            if decision:
                eligible.append(r)
        rows1, accepted1, first_conflict, first_status = rel._compose_derived(X, eligible, t)

    preimage = _preimage_map(X)
    windows = _windows(b.profile)
    scan_cost = len(active) * len(windows)
    raw_changes = _raw_word_changes(X, rows1, active, b.profile) if first_status == "COMMIT" else []
    by_actor = defaultdict(list)
    for ch in raw_changes:
        by_actor[ch["actor"]].append(ch)
    stage1_fields = defaultdict(list)
    stage1_value = {}
    for r in accepted1:
        rid = "S1:%d:%d" % (r.actor, r.address)
        for f, v in r.writes:
            fk = (int(f[0]), int(f[1]))
            stage1_fields[fk].append(rid)
            stage1_value[fk] = v
    attempts = []
    proposal_quals = []
    proposal_new = []
    proposal_supersede = []
    proposal_lifecycle = {}
    proposal_staged = []
    attempt_cost = 0
    proposed_entries_for_validation = []
    if first_status == "COMMIT":
        for j in sorted(by_actor):
            if not (X[j][S] == 2 and rows1[j][S] == 3):
                continue
            valid_news = []
            supersede_ids = set()
            for ch in by_actor[j]:
                k = ch["window"]
                qwrites = {(j, S): 2}
                if mode == "oldword_control":
                    for cell_abs, xval, _ in ch["changed_cells"]:
                        qwrites[(j, cell_abs)] = xval
                qrows = st.patch(rows1, qwrites)
                audit = {}
                r2 = rel.derive(qrows, j, k, t, occ, active, audit=audit)
                consumed = {(int(ff[0]), int(ff[1])) for ff, _ in audit.get("consumed", ())}
                attempt_cost += 1 + (len(r2.reads) if r2 is not None else 0)
                att = {"actor": j, "window": k,
                       "mode_word": [qrows[j][M + k + i] for i in range(4)],
                       "actual_new_word": ch["new_word"],
                       "derived": r2 is not None,
                       "derived_word": list(r2.word) if r2 is not None else None,
                       "derived_kind": r2.kind if r2 is not None else None,
                       "derived_writes": [[list(f), v] for f, v in r2.writes] if r2 is not None else [],
                       "decision": False, "reason": None}
                if r2 is None:
                    att["reason"] = "derive_none"
                elif not r2.writes:
                    att["reason"] = "no_writes"
                elif list(r2.word) != ch["new_word"]:
                    att["reason"] = "word_not_actual_changed_material_word"
                elif not any((int(f[0]), int(f[1])) != (j, S) for f, _ in r2.writes):
                    att["reason"] = "no_non_S_production"
                else:
                    sources = []
                    invalid = None
                    changed_sources = []
                    for f, v in r2.reads:
                        fk = (int(f[0]), int(f[1]))
                        if fk == (j, S):
                            if v != X[j][S]:
                                invalid = "qualification_S_mismatch"
                                break
                            sources.append({"field": list(fk), "value": v,
                                            "source": "qualification_preimage_S",
                                            "producers": [], "consumed": fk in consumed})
                        elif fk in stage1_fields:
                            if v != stage1_value[fk]:
                                invalid = "producer_value_mismatch"
                                break
                            src = {"field": list(fk), "value": v,
                                   "source": "stage1",
                                   "producers": list(stage1_fields[fk]), "consumed": fk in consumed}
                            sources.append(src)
                            if (M <= fk[1] < BORN and X[fk[0]][fk[1]] != rows1[fk[0]][fk[1]]):
                                changed_sources.append({
                                    "field": list(fk), "value": v,
                                    "producers": list(stage1_fields[fk]),
                                    "source": "stage1"})
                        else:
                            if v != X[fk[0]][fk[1]]:
                                invalid = "dangling_preimage_mismatch"
                                break
                            sources.append({"field": list(fk), "value": v,
                                            "source": "pre", "producers": [], "consumed": fk in consumed})
                    if invalid:
                        att["reason"] = invalid
                    elif not changed_sources:
                        att["reason"] = "no_changed_material_read_source"
                    else:
                        att["decision"] = True
                        att["reason"] = "proposed"
                        att["read_sources"] = sources
                        att["changed_material_read_sources"] = changed_sources
                        valid_news.append((ch, r2, sources, changed_sources))
                attempts.append(att)
            if valid_news:
                for ch, r2, sources, cs in valid_news:
                    for r in accepted1:
                        if r.actor == j and r.address == ch["window"]:
                            supersede_ids.add("S1:%d:%d" % (r.actor, r.address))
                for r in accepted1:
                    if any(int(f[0]) == j and int(f[1]) == S for f, _ in r.writes):
                        supersede_ids.add("S1:%d:%d" % (r.actor, r.address))
                proposal_supersede.extend(sorted(supersede_ids))
                proposal_lifecycle[(j, S)] = 2
                proposal_lifecycle[(j, FAULT)] = 0
                for ch, r2, sources, cs in valid_news:
                    if mode == "qual_only":
                        continue
                    proposal_new.append({
                        "actor": j, "address": ch["window"], "rel": r2,
                        "read_sources": sources,
                        "changed_material_read_sources": cs,
                        "old_word": ch["old_word"], "new_word": ch["new_word"],
                    })
                proposal_quals.append({
                    "actor": j, "old_S": X[j][S], "rows1_S": rows1[j][S],
                    "proposed_S": 2, "old_FAULT": X[j][FAULT],
                    "proposed_FAULT": 0,
                    "proposed_superseded_ids": sorted(supersede_ids),
                    "windows": [ch["window"] for ch, *_ in valid_news],
                })
    # build proposed survivors and global validation
    applied = False
    fallback_reason = None
    final_rows = rows1
    final_accepted = tuple(sorted(accepted1, key=lambda r: (r.actor, r.address)))
    final_status = first_status
    ord_status = "NO_RAW_WORD_CHANGE" if first_status == "COMMIT" and not raw_changes else (
        "FIRST_NOT_COMMIT" if first_status != "COMMIT" else "PROPOSED_NO_VALID_QUALIFICATION")
    global_validation = {"ok": True, "violations": [], "entry_count": 0,
                         "root_reachable_count": 0, "root_reachable_ids": []}
    conflict_fields = []
    ordered_chains = []
    closure_cost = 0
    staged_cost = 0
    lifecycle_cost = 0
    if proposal_quals:
        supersede_set = set(proposal_supersede)
        kept = [r for r in accepted1 if "S1:%d:%d" % (r.actor, r.address) not in supersede_set]
        # staged old/new version trace records
        old_writes = {}
        for r1 in accepted1:
            rid = "S1:%d:%d" % (r1.actor, r1.address)
            for f, v in r1.writes:
                fk = (int(f[0]), int(f[1]))
                old_writes.setdefault(fk, []).append(
                    {"version": rid, "value": v, "superseded": rid in supersede_set})
        new_writes = {}
        for n in proposal_new:
            nid = "S2:%d:%d" % (n["actor"], n["address"])
            for f, v in n["rel"].writes:
                fk = (int(f[0]), int(f[1]))
                new_writes.setdefault(fk, []).append(
                    {"version": nid, "value": v,
                     "producer": n["actor"], "address": n["address"]})
        for fk, v in proposal_lifecycle.items():
            new_writes.setdefault(fk, []).append(
                {"version": "LIFECYCLE:%d:%d" % fk, "value": v,
                 "producer": "lifecycle", "address": None})
        all_fields = sorted(set(old_writes) | set(new_writes))
        for fk in all_fields:
            ov = old_writes.get(fk, [])
            nv = new_writes.get(fk, [])
            old_vals = {x["value"] for x in ov}
            new_vals = {x["value"] for x in nv}
            read_sources = []
            for n in proposal_new:
                for rd in n["read_sources"]:
                    if (int(rd["field"][0]), int(rd["field"][1])) == fk:
                        read_sources.append({"new_version": "S2:%d:%d" % (n["actor"], n["address"]),
                                             "source": rd["source"],
                                             "producers": rd.get("producers", []),
                                             "value": rd["value"]})
            proposal_staged.append({
                "field": list(fk),
                "old_versions": ov,
                "new_versions": nv,
                "old_values": sorted(old_vals),
                "new_values": sorted(new_vals),
                "old_new_value_conflict": bool(old_vals and new_vals and old_vals != new_vals),
                "read_by_proposed_new": read_sources,
            })
        staged_cost = len(proposal_staged)
        entries = _stage1_entries(X, kept)
        stage1_ids = {e["id"] for e in entries}
        for n in proposal_new:
            entries.append({
                "id": "S2:%d:%d" % (n["actor"], n["address"]),
                "stage": 2,
                "reads": n["read_sources"],
                "writes": [[list(f), v] for f, v in n["rel"].writes],
                "rel": n["rel"],
            })
        closure_cost = sum(1 + len(e["reads"]) + len(e["writes"]) for e in entries)
        global_validation = validate_global_sources(entries, preimage)
        union, unresolved_fields, ordered_chains = resolve_ordered_field_writes(entries, proposal_lifecycle)
        conflict_fields = unresolved_fields
        result = st.patch(X, union)
        if not global_validation["ok"]:
            fallback_reason = "GLOBAL_SOURCE_VALIDATION_FAILED"
        elif unresolved_fields:
            fallback_reason = "UNRESOLVED_INDEPENDENT_OR_UNORDERED_CONFLICT"
        elif not st.legal(result, t):
            fallback_reason = "FINAL_UNION_ILLEGAL"
        else:
            applied = True
            final_rows = result
            final_accepted = tuple(sorted(
                kept + [n["rel"] for n in proposal_new],
                key=lambda r: (r.actor, r.address)))
            final_status = "COMMIT"
            ord_status = "COMMIT_ORDERED_PUBLISH"
            lifecycle_cost = 2 * len(proposal_quals)
    if not applied and proposal_quals:
        ord_status = "FALLBACK_" + (fallback_reason or "UNKNOWN")
        final_rows = rows1
        final_accepted = tuple(sorted(accepted1, key=lambda r: (r.actor, r.address)))
        final_status = first_status
    extra_cost = scan_cost + attempt_cost + closure_cost + staged_cost + lifecycle_cost
    if cost1 + extra_cost > GRANT:
        raise ValueError("ORD-1 closure/staging credit envelope")
    cost = cost1 + extra_cost
    after = st.HistoryWorld(b._successor(final_rows, GRANT - cost), X)
    rows = final_rows
    changed_final = [((j, k), X[j][k], rows[j][k]) for j in range(C)
                     for k in range(102) if X[j][k] != rows[j][k]]
    fills = [(j, k, rows[j][M + k]) for j in range(C)
             if X[j][S] == 1 and rows[j][E] == X[j][E] and rows[j][S] != 0
             for k in range(92) if X[j][M + k] == 3 and rows[j][M + k] != 3]
    committed = {
        "applied": applied,
        "fallback_reason": fallback_reason,
        "qualifications": proposal_quals if applied else [],
        "new_accepted": [
            {"actor": n["actor"], "address": n["address"],
             "relation": _relation_image(n["rel"]),
             "read_sources": n["read_sources"],
             "changed_material_read_sources": n["changed_material_read_sources"],
             "old_word": n["old_word"], "new_word": n["new_word"]}
            for n in proposal_new
        ] if applied else [],
        "superseded_ids": proposal_supersede if applied else [],
        "lifecycle_writes": [{"field": list(k), "value": v}
                             for k, v in sorted(proposal_lifecycle.items())] if applied else [],
        "final_S": [r[S] for r in rows],
    }
    proposed = {
        "raw_word_changes": raw_changes,
        "attempts": attempts,
        "qualifications": proposal_quals,
        "new_accepted": [
            {"actor": n["actor"], "address": n["address"],
             "relation": _relation_image(n["rel"]),
             "read_sources": n["read_sources"],
             "changed_material_read_sources": n["changed_material_read_sources"],
             "old_word": n["old_word"], "new_word": n["new_word"]}
            for n in proposal_new
        ],
        "superseded_ids": proposal_supersede,
        "lifecycle_writes": [{"field": list(k), "value": v}
                             for k, v in sorted(proposal_lifecycle.items())],
        "staged_versions": proposal_staged,
        "conflict_fields": [list(f) for f in conflict_fields],
        "ordered_chains": ordered_chains,
    }
    ledger = {
        "candidate_id": CANDIDATE_ID,
        "law": LAW_NAME,
        "ord_mode": mode,
        "profile": b.profile,
        "tick": t,
        "token": token,
        "before": w.digest(),
        "after": after.digest(),
        "cost": cost,
        "base_cost": base_cost,
        "history_fixed_cost": FIXED_HISTORY_COST,
        "compare_cost": compare_cost,
        "ord_scan_cost": scan_cost,
        "ord_attempt_cost": attempt_cost,
        "ord_closure_cost": closure_cost,
        "ord_staged_cost": staged_cost,
        "ord_lifecycle_cost": lifecycle_cost,
        "ord_extra_cost": extra_cost,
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
        "ord_status": ord_status,
        "ord_global_validation": global_validation,
        "ord_ordered_chains": ordered_chains,
        "ord_proposed": proposed,
        "ord_committed": committed,
        "firstfill": fills,
        "relation_changes": changed_final,
        "allocation": [j for j in range(C) if X[j][S] == 0 and rows[j][S] == 1],
        "seal": [j for j in range(C) if X[j][S] == 1 and rows[j][S] == 2 and rows[j][E] == X[j][E]],
        "released": [j for j in range(C) if X[j][S] != 0 and rows[j][S] == 0],
        "image": after.image(),
    }
    return after, ledger


def evolve_ord6(w, *, mode="actual", reverse=False, record=True):
    after, ledger = _compute(w, mode, reverse)
    return (after, ledger) if record else (after, None)


def step_ord6(w, mode="actual", reverse=False):
    return evolve_pci1(w, mode=mode, reverse=reverse, record=True)


def advance_ord6(w, mode="actual", reverse=False):
    return evolve_pci1(w, mode=mode, reverse=reverse, record=False)[0]
