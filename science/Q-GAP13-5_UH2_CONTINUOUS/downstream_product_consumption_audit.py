#!/usr/bin/env python3
"""Zero-transition audit: downstream consumption/preservation of products
[0,12] and [0,15] in existing committed archives. Read-only; no step/prepare."""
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
                            creations.append({"key": key, "call": ci, "value": new})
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
                        subsequent_consumption.append({"archive": name, "event": ev_name,
                                                       "product": list(key), "created_value": creation["value"],
                                                       "created_call": created_call,
                                                       "later_call": ci,
                                                       "consumed": sorted(set(consumed))})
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
            },
            "endpoint_words_first16": words,
            "note": "Zero-transition prepare-only preview of exact archived endpoint; not an executed third call. Product appears in delta and offered dependencies, but preview commits only same-value writes/no new value change; target bookkeeping/self-rewrite is distinguished from productive new content.",
        })

    result = {
        "schema": "u1r-uh2-downstream-product-consumption-audit-v2-aud543-547",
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
            "Zero machine transitions; read-only committed archive audit; no step/prepare/derive.",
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
