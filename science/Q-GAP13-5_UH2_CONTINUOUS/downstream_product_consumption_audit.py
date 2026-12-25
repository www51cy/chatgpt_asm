#!/usr/bin/env python3
"""Zero-transition audit: downstream consumption/preservation of products
[0,12] and [0,15] in existing committed archives. Read-only; no step/prepare."""
import hashlib
import json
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
            created_at = {}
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
                            created_at[key] = ci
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
                # subsequent call consumption within same event after creation
                for key, created_call in created_at.items():
                    if ci > created_call:
                        # any offered read/write/delta/activation referencing product after creation
                        consumed = []
                        for r in c["offered"]:
                            if any((int(k[0]), int(k[1])) == key for k, _ in as_list(r.get("reads"))):
                                consumed.append("offered_read")
                            if any((int(k[0]), int(k[1])) == key for k, _ in as_list(r.get("writes"))):
                                consumed.append("offered_write")
                        if any((int(dk[0][0]), int(dk[0][1])) == key for dk in as_list(c.get("delta"))):
                            consumed.append("delta")
                        subsequent_consumption.append({"archive": name, "event": ev_name,
                                                       "product": list(key), "created_call": created_call,
                                                       "later_call": ci, "consumed": consumed})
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
            "would_be_next_delta_if_next_call": int(base_after[key[0]][key[1]]) != int(hist_after[key[0]][key[1]]),
            "subsequent_call_archived": False,
        })

    result = {
        "schema": "u1r-uh2-downstream-product-consumption-audit-v1",
        "zero_machine_transitions": True,
        "sources": {k: {"path": v, "sha256": sha(ROOT / v)} for k, v in ARCHIVES.items()},
        "products": [list(x) for x in sorted(PRODUCTS)],
        "per_archive": per_archive,
        "product_creators": creators,
        "occurrences": occurrences,
        "subsequent_same_event_consumption": subsequent_consumption,
        "product_delta_potential": product_delta_potential,
        "findings": [
            "Actual downstream consumption exists for the fixed-chain call0-created [0,12]=1: in uh2_fixed8 S_uh2_rule_chain call1 it is read by offered relations, written same-value, and appears as a delta key; call1 also creates [0,15]=2. This is actual consumption/preservation of [0,12]=1 within the fixed trajectory, not consumption of the continuous-chain [0,12]=2.",
            "Final products [0,12]=2 (uh2_continuous8 S_endogenous_cond_chain call1) and [0,15]=2 (uh2_fixed8 S_uh2_rule_chain call1) have no subsequent call in their trajectories; no downstream consumption of these final values is archived.",
            "Other occurrences of [0,12]/[0,15] across archives belong to separate events/seeds or candidate laws (e.g., UB1 S_unified_content_rule writes [0,15]=2) and are not concatenated into one natural trajectory.",
            "For both final creation calls, base_after product value differs from history_after value, so a hypothetical next call would see the product as a history delta key; however no next call is archived and no native prepare/derive for it exists.",
            "Fixed-chain [0,12]=1 consumption is actual read/write/delta participation; single-cell functional necessity is not proved (field9 alone enables WRITE arg0, both changed cells give arg1). Value change alone is not functional contribution; no recursive accumulation, common Phi or natural formation is proved.",
        ],
        "actual_downstream_consumption": {
            "fixed_call0_product_[0,12]=1": "consumed in fixed call1 by offered reads/writes and delta; preserved same value1",
            "continuous_final_[0,12]=2": "no subsequent call archived",
            "fixed_final_[0,15]=2": "no subsequent call archived",
            "functional_identity_note": "Consumption/preservation of [0,12]=1 is observed; functional necessity/contribution and recursive accumulation remain OPEN.",
        },
        "missing_dependency": {
            "statement": "A third call in the same seed/trajectory whose native offered relations have effective reads including the product key/window and whose activation/commit depends on the new product value is absent from existing archives.",
            "discriminating_construction_if_later_authorized": "Preregister a third-call extension in the same seed with native prepare/derive, explicit product-key dependency and negative control; not authorized here and not automatically executed.",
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
