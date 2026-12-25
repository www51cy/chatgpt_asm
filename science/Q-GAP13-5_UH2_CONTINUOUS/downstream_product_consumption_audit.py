#!/usr/bin/env python3
"""Zero-transition audit: downstream consumption/preservation of products
[0,12] and [0,15] in existing committed archives, plus prepare-only exact
endpoint dependency previews. No step/advance/evolve is executed."""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "downstream_product_consumption_audit.json"
ARCHIVES = {
    "ub1_16": "artifacts/U1_R_UNIFIED/unified_basis_v1/validation_16_result.json",
    "uh2_fixed8": "artifacts/U1_R_UNIFIED/unified_history_v2/validation_8_result.json",
    "uh2_continuous8": "artifacts/U1_R_UNIFIED/unified_history_v2/continuous_validation_8_result.json",
    "uh2_widechar6": "artifacts/U1_R_UNIFIED/unified_history_v2/widechar_validation_6_result.json",
}
PRODUCTS = {(0, 12), (0, 15)}
M = 9
BORN = 101
ECP_PATH = Path(__file__).resolve().parent / "executable_common_primitive.py"

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def as_list(x):
    return [] if x is None else (x if isinstance(x, list) else [x])

def main():
    occurrences = []
    creators = []
    subsequent_consumption = []
    per_archive = {}
    for name, rel in ARCHIVES.items():
        d = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        arch = {"events": 0, "candidate_calls": 0, "product_read_occurrences": 0,
                "product_write_occurrences": 0, "product_committed_writes": 0,
                "product_delta_occurrences": 0, "product_activation_occurrences": 0,
                "multi_call_events": 0}
        for ev_name, ev in d["events"].items():
            if not (isinstance(ev, dict) and "candidate" in ev and "legacy" in ev):
                raise AssertionError(f"missing paired arms {name}/{ev_name}")
            calls = as_list(ev["candidate"])
            arch["events"] += 1
            arch["candidate_calls"] += len(calls)
            if len(calls) > 1:
                arch["multi_call_events"] += 1
            creations = []
            for ci, c in enumerate(calls):
                X = c["pre_rel"]
                # offered reads/writes
                for r in c["offered"]:
                    for k, v in as_list(r.get("reads")):
                        key = (int(k[0]), int(k[1]))
                        if key in PRODUCTS:
                            arch["product_read_occurrences"] += 1
                            occurrences.append({"archive": name, "event": ev_name, "call": ci,
                                                "kind": "offered_read", "key": list(key),
                                                "value": int(v), "actor": int(r["actor"]),
                                                "address": int(r["address"])})
                    for k, v in as_list(r.get("writes")):
                        key = (int(k[0]), int(k[1]))
                        if key in PRODUCTS:
                            arch["product_write_occurrences"] += 1
                            occurrences.append({"archive": name, "event": ev_name, "call": ci,
                                                "kind": "offered_write", "key": list(key),
                                                "value": int(v), "actor": int(r["actor"]),
                                                "address": int(r["address"])})
                # committed writes
                for cw in c["committed_writes"]:
                    key = (int(cw["field"][0]), int(cw["field"][1]))
                    if key in PRODUCTS:
                        arch["product_committed_writes"] += 1
                        old = int(X[key[0]][key[1]])
                        new = int(cw["value"])
                        rec = {"archive": name, "event": ev_name, "call": ci, "key": list(key),
                               "old": old, "new": new, "changed": old != new}
                        occurrences.append(dict(rec, kind="committed_write"))
                        if old != new:
                            creators.append(rec)
                            creations.append({"key": key, "call": ci, "value": new,
                                              "epoch": int(X[key[0]][0]),
                                              "status": int(X[key[0]][1])})
                # delta/activation
                for dkey in as_list(c.get("delta")):
                    key = (int(dkey[0][0]), int(dkey[0][1]))
                    if key in PRODUCTS:
                        arch["product_delta_occurrences"] += 1
                        occurrences.append({"archive": name, "event": ev_name, "call": ci,
                                            "kind": "delta", "key": list(key),
                                            "old": int(dkey[1]), "new": int(dkey[2])})
                for a in as_list(c.get("activation")):
                    for k in as_list(a[2]):
                        key = (int(k[0][0]), int(k[0][1]))
                        if key in PRODUCTS:
                            arch["product_activation_occurrences"] += 1
                            occurrences.append({"archive": name, "event": ev_name, "call": ci,
                                                "kind": "activation_key", "key": list(key),
                                                "actor": int(a[0]), "address": int(a[1]),
                                                "decision": bool(a[3])})
                # subsequent call consumption within same event after each creation
                for creation in creations:
                    key = creation["key"]
                    created_call = creation["call"]
                    if ci > created_call:
                        consumed = []
                        for r in c["offered"]:
                            if any((int(k[0]), int(k[1])) == key for k, _ in as_list(r.get("reads"))):
                                consumed.append("offered_read")
                            if any((int(k[0]), int(k[1])) == key for k, _ in as_list(r.get("writes"))):
                                consumed.append("offered_write")
                        for r in as_list(c.get("accepted")):
                            if any((int(k[0]), int(k[1])) == key for k, _ in as_list(r.get("reads"))):
                                consumed.append("accepted_read")
                            if any((int(k[0]), int(k[1])) == key for k, _ in as_list(r.get("writes"))):
                                consumed.append("accepted_write")
                        if any((int(dk[0][0]), int(dk[0][1])) == key for dk in as_list(c.get("delta"))):
                            consumed.append("delta")
                        for a in as_list(c.get("activation")):
                            if any((int(k[0][0]), int(k[0][1])) == key for k in as_list(a[2])):
                                consumed.append("activation_key")
                        later_read_values = []
                        for r in as_list(c.get("accepted")):
                            for k, v in as_list(r.get("reads")):
                                if (int(k[0]), int(k[1])) == key:
                                    later_read_values.append(int(v))
                        later_epoch = int(X[key[0]][0])
                        later_status = int(X[key[0]][1])
                        subsequent_consumption.append({
                            "archive": name, "event": ev_name,
                            "product": list(key), "created_value": creation["value"],
                            "created_call": created_call, "later_call": ci,
                            "consumed": sorted(set(consumed)),
                            "later_accepted_read_values": later_read_values,
                            "value_identity_match": (creation["value"] in later_read_values) if later_read_values else None,
                            "creation_epoch_status": [creation["epoch"], creation["status"]],
                            "later_epoch_status": [later_epoch, later_status],
                            "epoch_status_continuity": (creation["epoch"] == later_epoch and creation["status"] == later_status),
                            "intervening_calls": ci - created_call - 1,
                            "intervening_changed_writes_to_key": sum(
                                1 for k in range(created_call + 1, ci)
                                for w in as_list(calls[k].get("committed_writes"))
                                if (int(w["field"][0]), int(w["field"][1])) == key
                                and int(calls[k]["pre_rel"][key[0]][key[1]]) != int(w["value"])
                            ),
                            "physical_changes_empty_through_consuming_call": all(
                                not as_list(calls[k].get("input_changes"))
                                and not as_list(calls[k].get("age_releases"))
                                and not as_list(calls[k].get("gate"))
                                for k in range(created_call + 1, ci + 1)
                            ),
                            "uninterrupted_provenance": (
                                sum(1 for k in range(created_call + 1, ci)
                                    for w in as_list(calls[k].get("committed_writes"))
                                    if (int(w["field"][0]), int(w["field"][1])) == key
                                    and int(calls[k]["pre_rel"][key[0]][key[1]]) != int(w["value"])) == 0
                                and all(not as_list(calls[k].get("input_changes"))
                                        and not as_list(calls[k].get("age_releases"))
                                        and not as_list(calls[k].get("gate"))
                                        for k in range(created_call + 1, ci + 1))
                            ),
                            "provenance_note": "Requires no intervening changed write to key and no physical INPUT/AGE/GATE changes in intermediate calls or consuming call; adjacency alone is insufficient.",
                        })
        per_archive[name] = arch

    # Product after-state/history delta potential for the two creation events
    product_delta_potential = []
    for name, ev_name, key in [("uh2_continuous8", "S_endogenous_cond_chain", (0, 12)),
                               ("uh2_fixed8", "S_uh2_rule_chain", (0, 15))]:
        d = json.loads((ROOT / ARCHIVES[name]).read_text(encoding="utf-8"))
        c = as_list(d["events"][ev_name]["candidate"])[-1]
        base_after = c["image"]["world"]["base"]["rows"]
        hist_after = c["history_after"]
        product_delta_potential.append({
            "archive": name, "event": ev_name, "product": list(key),
            "base_after_value": int(base_after[key[0]][key[1]]),
            "history_after_value": int(hist_after[key[0]][key[1]]),
            "endpoint_base_history_difference": int(base_after[key[0]][key[1]]) != int(hist_after[key[0]][key[1]]),
            "subsequent_call_archived": False,
            "note": "Physical INPUT/AGE/GATE precede next pre_rel and may erase or change this difference; no guarantee of next delta or activation.",
        })

    # Accepted-relation detail for fixed [0,12]=1 consumption
    fixed_d = json.loads((ROOT / ARCHIVES["uh2_fixed8"]).read_text(encoding="utf-8"))
    f1 = as_list(fixed_d["events"]["S_uh2_rule_chain"]["candidate"])[1]
    fixed_accepted = []
    for r in as_list(f1.get("accepted")):
        fixed_accepted.append({
            "actor": int(r["actor"]), "address": int(r["address"]), "kind": r["kind"],
            "reads_product_0_12": [int(v) for k, v in as_list(r.get("reads")) if (int(k[0]), int(k[1])) == (0, 12)],
            "writes": [[list(map(int, k[0])), int(k[1])] for k in as_list(r.get("writes"))],
        })
    assert len(fixed_accepted) == 3
    assert any(x["actor"] == 0 and x["address"] == 0 and x["reads_product_0_12"] == [1] for x in fixed_accepted)
    assert any(x["actor"] == 2 and x["address"] == 48 and x["reads_product_0_12"] == [1] for x in fixed_accepted)
    fixed_endpoint_base12 = int(f1["image"]["world"]["base"]["rows"][0][12])
    fixed_endpoint_hist12 = int(f1["history_after"][0][12])
    assert fixed_endpoint_base12 == 1 and fixed_endpoint_hist12 == 1

    # Zero-transition native dependency preview of exact final endpoints (prepare only)
    sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
    from u1r import state as st, transition as tr
    spec = importlib.util.spec_from_file_location("ecp_downstream", ECP_PATH)
    ecp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ecp)
    endpoint_previews = []
    for name, ev_name, product in [("uh2_continuous8", "S_endogenous_cond_chain", (0, 12)),
                                   ("uh2_fixed8", "S_uh2_rule_chain", (0, 15))]:
        d = json.loads((ROOT / ARCHIVES[name]).read_text(encoding="utf-8"))
        c = as_list(d["events"][ev_name]["candidate"])[-1]
        base = st.World._from_image(c["image"]["world"]["base"])
        hw = st.HistoryWorld(base, tuple(tuple(r) for r in c["history_after"]))
        X, token, active, occ, after_input, releases, gates, rels, base_cost = tr.prepare(base, False)
        delta = {(j, k): (int(hw.history[j][k]), int(X[j][k]))
                 for j in range(3) for k in range(102) if hw.history[j][k] != X[j][k]}
        offered = [{"actor": int(r.actor), "address": int(r.address),
                    "reads": [[list(map(int, k[0])), int(k[1])] for k in r.reads],
                    "writes": [[list(map(int, k[0])), int(k[1])] for k in r.writes]} for r in rels]
        out = ecp.primitive_step([list(r) for r in X], c["history_after"], offered,
                                 "C0_field_window", int(base_cost))
        # Native pure composition equivalence (no step): use frozen UB1 composition helpers.
        from u1r import unified_basis_v1 as ub, combination_v1 as clr
        def eff_native(r):
            reads = {(int(k[0]), int(k[1])) for k, _ in r.reads}
            for k, _ in r.writes:
                if M <= k[1] < BORN:
                    bo = ((k[1] - M) // 4) * 4
                    reads |= {(k[0], M + bo + i) for i in range(4)}
            reads.add((r.actor, 0))
            return reads
        eligible_native = [r for r in rels if r.writes and (eff_native(r) & set(delta))]
        (_, nonmat, nontern, invalid, rejected, participating, pvalues, mconf,
         lookups, compcost) = ub._prepare_composition(X, eligible_native)
        (rows_native, attempted, committed, composed_a, composed_c, lookups2,
         cwrites_native, realization, status_native) = ub._compose_ub1(
            X, participating, pvalues, mconf, tuple(lookups), base.tick)
        native_writes = [{"field": [int(k[0]), int(k[1])], "value": int(v)} for k, v in cwrites_native]
        cleared_native = set()
        if status_native == "COMMIT":
            for r in participating:
                cleared_native |= eff_native(r) & set(delta)
        h_native, retained_native = clr._latent_history(
            tuple(tuple(r) for r in c["history_after"]), X, delta, frozenset(cleared_native))
        native_total = int(base_cost) + 612 + sum(1 + len(eff_native(r)) for r in rels) + 276 + compcost
        native_matches = (native_writes == out["committed_writes"]
                          and compcost == out.get("composition_cost", 0)
                          and status_native == "COMMIT"
                          and [list(r) for r in rows_native] == [list(r) for r in out["rows_out"]]
                          and [list(r) for r in h_native] == out["history_out"]
                          and native_total == out.get("charged_cost"))
        # endpoint material words
        rows_after = c["image"]["world"]["base"]["rows"]
        words = []
        for k in range(0, 16, 4):
            w = [int(v) for v in rows_after[0][M + k:M + k + 4]]
            op = 3 * w[0] + w[1]
            arg = 3 * w[2] + w[3]
            words.append({"window_relative_start": k, "word": w, "op": op, "arg": arg,
                          "kind": ({0: "ALLOC", 1: "READ", 2: "WRITE", 4: "SEAL", 5: "HALT", 6: "LOAD"}.get(op)
                                   if op != 3 else ("NEXT0", "SET0", "ZERO0")[arg % 3]) or "UNSUPPORTED"})
        endpoint_previews.append({
            "archive": name, "event": ev_name, "product": list(product),
            "endpoint_base_value": int(rows_after[product[0]][product[1]]),
            "endpoint_history_value": int(c["history_after"][product[0]][product[1]]),
            "endpoint_base_history_difference": int(rows_after[product[0]][product[1]]) != int(c["history_after"][product[0]][product[1]]),
            "prepare_only": True, "active": list(active), "offered_count": len(offered),
            "delta_keys": [list(k) for k in sorted(delta)],
            "product_in_delta": product in delta,
            "offered_relations": offered,
            "phase_ledger": {
                "profile": base.profile, "tick": int(base.tick), "cursor": int(base.cursor),
                "tape": [int(x) for x in base.tape], "credit": int(base.credit),
                "token": int(token), "active": list(active), "occupied": list(occ),
                "releases": [list(x) for x in releases], "gates": [list(x) for x in gates],
                "base_cost": int(base_cost),
                "pre_rel_rows": [list(r) for r in X],
                "history_rows": c["history_after"],
                "after_input_rows": [list(r) for r in after_input],
                "offered_full": offered,
                "pre_rel_sha256": hashlib.sha256(json.dumps([list(r) for r in X], separators=(",", ":")).encode()).hexdigest(),
                "history_sha256": hashlib.sha256(json.dumps(c["history_after"], separators=(",", ":")).encode()).hexdigest(),
                "offered_sha256": hashlib.sha256(json.dumps(offered, separators=(",", ":"), sort_keys=True).encode()).hexdigest(),
                "pre_rel_equals_endpoint_rows": ([list(r) for r in X] == [list(r) for r in rows_after]),
            },
            "primitive_C0_preview": {
                "eligible_count": out["eligible_count"],
                "committed_writes": out["committed_writes"],
                "cleared": out["cleared"],
                "composed_conflicts": out.get("composed_conflicts", []),
                "compare_cost": out.get("compare_cost"),
                "composition_cost": out.get("composition_cost"),
                "charged_cost": out.get("charged_cost"),
                "changed_writes_relative_to_endpoint": [
                    w for w in out["committed_writes"]
                    if int(rows_after[w["field"][0]][w["field"][1]]) != int(w["value"])
                ],
                "changed_writes_relative_to_pre_rel": [
                    w for w in out["committed_writes"]
                    if int(X[w["field"][0]][w["field"][1]]) != int(w["value"])
                ],
                "rows_out_equals_pre_rel": ([list(r) for r in out["rows_out"]] == [list(r) for r in X]),
                "history_out_equals_pre_rel": (out["history_out"] == [list(r) for r in X]),
                "conditional_local_exhaustion": {
                    "condition": "pre_rel equals endpoint rows and no further physical INPUT/AGE/GATE changes",
                    "rows_out_equals_pre_rel": ([list(r) for r in out["rows_out"]] == [list(r) for r in X]),
                    "history_out_equals_pre_rel": (out["history_out"] == [list(r) for r in X]),
                    "next_delta_empty": (out["history_out"] == [list(r) for r in out["rows_out"]]),
                    "next_eligibility_empty_conditional": (out["history_out"] == [list(r) for r in out["rows_out"]]),
                    "scope": "Conditional local exhaustion only; not native fourth-call prediction or global absorbing state; input/age/gate, tick, resource and native successor may differ.",
                    "no_new_external_input_alone_insufficient": "Even with same external input, AGE/GATE and internal control may change state; condition requires next physical pre_rel unchanged.",
                    "rule_availability_vs_eligibility": "Fixed WRITE rule remains encoded in material; empty current eligibility is not functional identity loss and can be reactivated if appropriate delta returns.",
                },
                "native_pure_composition_matches_ECP_C0": native_matches,
                "native_pure_composition_writes": native_writes,
                "native_pure_composition_cost": compcost,
                "native_pure_composition_status": status_native,
                "native_pure_composition_equivalence_scope": {
                    "compared": ["committed_writes", "composition_cost", "status_COMMIT", "rows_out", "history_out_via_latent_history", "total_cost_formula"],
                    "not_compared": ["native step successor", "full World legality/epoch", "native prepare physical changes beyond archived ledger"],
                    "note": "Native pure composition helper + latent history formula compared to ECP C0 on exact endpoint preview; not full native transition equivalence.",
                },
                "trigger_supply_selector_roles": {
                    "product_key": list(product),
                    "product_in_delta": product in delta,
                    "product_read_by_offered": any(product == (int(k[0]), int(k[1]))
                                                   for r in rels for k, _ in r.reads),
                    "note": "Continuous product field12 triggers activation via effective window; conflict selector index2 reads field11=2, not product; fixed actor0 reads product field15 as target old value and supply R0=2, rewrites same value. Distinguish trigger contribution from supply/selector contribution; same-value writes do not prove absence of useful function.",
                },
            },
            "endpoint_words_first16": words,
            "note": "Zero-transition prepare-only preview of exact archived endpoint; not an executed third call. Product appears in delta and offered dependencies, but preview commits only same-value writes/no new value change; target bookkeeping/self-rewrite is distinguished from productive new content.",
        })

    # AUD-558 ABA counterexample: same epoch/status/value match can falsely match old creation.
    aba_creation = {"key": (0, 12), "call": 0, "value": 1, "epoch": 1, "status": 2}
    aba_intermediate = {"call": 1, "key": (0, 12), "old": 1, "new": 2}
    aba_restore = {"call": 2, "key": (0, 12), "old": 2, "new": 1}
    aba_later_read = {"call": 3, "key": (0, 12), "accepted_read": 1, "epoch": 1, "status": 2}
    aba_naive_match = (aba_creation["value"] == aba_later_read["accepted_read"]
                       and aba_creation["epoch"] == aba_later_read["epoch"]
                       and aba_creation["status"] == aba_later_read["status"])
    aba_provenance_match = (aba_later_read["call"] == aba_creation["call"] + 1)
    assert aba_naive_match and not aba_provenance_match
    aba_counterexample = {
        "creation": aba_creation, "intermediate_overwrite": aba_intermediate,
        "restore_write": aba_restore, "later_read": aba_later_read,
        "naive_value_epoch_status_match": aba_naive_match,
        "uninterrupted_provenance_match": aba_provenance_match,
        "conclusion": "Native-style abstract ABA: creation value1, intermediate overwrite2, separate restore write1, later accepted read1; equality of value/epoch/status alone falsely matches old creation. Uninterrupted provenance or explicit functional equivalence is required; status change can also preserve identity; no claim ABA native reachable.",
    }

    result = {
        "schema": "u1r-uh2-downstream-product-consumption-audit-v3-aud555-558",
        "zero_machine_transitions": True,
        "sources": {k: {"path": v, "sha256": sha(ROOT / v)} for k, v in ARCHIVES.items()},
        "products": [list(x) for x in sorted(PRODUCTS)],
        "per_archive": per_archive,
        "product_creators": creators,
        "occurrences": occurrences,
        "subsequent_same_event_consumption": subsequent_consumption,
        "product_delta_potential": product_delta_potential,
        "fixed_accepted_consumption_detail": {
            "accepted": fixed_accepted,
            "endpoint_field12_base": fixed_endpoint_base12,
            "endpoint_field12_history": fixed_endpoint_hist12,
            "cleared": f1["latent_cleared"],
        },
        "endpoint_native_dependency_previews": endpoint_previews,
        "aba_identity_counterexample": aba_counterexample,
        "bounded_dependency_path_analysis": {
            "existing_evidence": "Fixed call0 ordinary-content rule-word change created a new offered relation path in call1; continuous call0 content controlled conflict context. At exact endpoints, prepare-only previews show product dependency but only same-value writes and clearing sole delta; conditional local exhaustion if pre_rel equals endpoint and no further physical changes.",
            "material_retention": "Products [0,12]=2 and [0,15]=2 remain in base after preview same-value writes.",
            "functional_retention": "After clearing sole delta, conditional next eligibility is empty; material retention does not equal functional retention.",
            "recursive_accumulation": "No new material value change or new relation formation is predicted in endpoint preview; recursive accumulation not demonstrated.",
            "bounded_obstruction": "Under fixed law and no external content change, exact endpoint previews do not create a new dependency path; ordinary content can create new paths when changed (existing fixed call0->call1), but no archived evidence shows self-sustaining new path from these endpoints. No preinstalled target mechanism or forced perpetual changes.",
        },
        "findings": [
            "Actual downstream consumption exists for the fixed-chain call0-created [0,12]=1: in uh2_fixed8 S_uh2_rule_chain call1 it is read by offered relations, written same-value, and appears as a delta key; call1 also creates [0,15]=2. This is actual consumption/preservation of [0,12]=1 within the fixed trajectory, not consumption of the continuous-chain [0,12]=2.",
            "Final products [0,12]=2 (uh2_continuous8 S_endogenous_cond_chain call1) and [0,15]=2 (uh2_fixed8 S_uh2_rule_chain call1) have no subsequent call in their trajectories; no downstream consumption of these final values is archived.",
            "Other occurrences of [0,12]/[0,15] across archives belong to separate events/seeds or candidate laws (e.g., UB1 S_unified_content_rule writes [0,15]=2) and are not concatenated into one natural trajectory.",
            "For both final creation calls, endpoint base/history differ (base2 vs history0); physical INPUT/AGE/GATE precede next pre_rel and may erase or change this difference, so no guarantee of next delta or activation. Zero-transition prepare-only preview of exact endpoints shows product in delta and offered dependencies, but primitive C0 preview commits only same-value writes/no new value change; target bookkeeping/self-rewrite is distinguished from productive new content.",
            "Fixed-chain [0,12]=1 consumption is actual accepted read/write/delta participation: actor0 addr0 reads (0,12)=1 as instruction arg and writes (0,15)=2; actor2 addr48 reads same target and rewrites1; all three accepted, cleared (0,9),(0,12), endpoint base/history both1 for field12. Target read is not necessarily productive; single-cell functional necessity is not proved (field9 alone enables WRITE arg0, both changed cells give arg1). Value change alone is not functional contribution; no recursive accumulation, common Phi or natural formation is proved.",
        ],
        "actual_downstream_consumption": {
            "fixed_call0_product_[0,12]=1": "consumed in fixed call1 by offered reads/writes and delta; preserved same value1",
            "continuous_final_[0,12]=2": "no subsequent call archived",
            "fixed_final_[0,15]=2": "no subsequent call archived",
            "functional_identity_note": "Consumption/preservation of [0,12]=1 is observed; functional necessity/contribution and recursive accumulation remain OPEN.",
        },
        "missing_dependency": {
            "statement": "Actual archived downstream consumption exists for fixed call0-created [0,12]=1; final products [0,12]=2 and [0,15]=2 have no executed subsequent call. Exact-endpoint prepare-only preview shows product dependency but only same-value/self-rewrite commits, no productive new content change.",
            "discriminating_construction_if_later_authorized": "A third-call extension in the same seed with native prepare/derive, explicit product-key dependency and negative control is one possible test, not a universal criterion; not authorized here and not automatically executed.",
            "scope": "Four archives candidate arms only, not all project evidence; census tracks coordinates and accepted/activation/delta participation, not general identity/reuse detector.",
        },
        "boundaries": [
            "Zero machine transitions; read-only committed archive audit plus prepare-only exact-endpoint previews; no step/advance/evolve executed.",
            "Cross-event/cross-run/cross-candidate occurrences are not concatenated into one natural trajectory.",
            "No new budget/replay/frozen change; GAP13/U10/common Phi OPEN; 9b/10 not passed.",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({"out": str(OUT), "sha256": sha(OUT),
                      "per_archive": per_archive,
                      "creators": creators,
                      "subsequent_consumption": subsequent_consumption,
                      "delta_potential": product_delta_potential,
                      "occurrence_count": len(occurrences)}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
