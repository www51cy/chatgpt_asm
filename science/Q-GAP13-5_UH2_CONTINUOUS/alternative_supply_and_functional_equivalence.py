#!/usr/bin/env python3
"""Zero-transition investigation of alternative supply paths and functional
equivalence across changed outputs using archived fixed/continuous/UB1/US1
evidence. Read-only; no step/prepare/derive."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "alternative_supply_and_functional_equivalence.json"
ARCHIVES = {
    "ub1_16": "artifacts/U1_R_UNIFIED/unified_basis_v1/validation_16_result.json",
    "uh2_fixed8": "artifacts/U1_R_UNIFIED/unified_history_v2/validation_8_result.json",
    "uh2_continuous8": "artifacts/U1_R_UNIFIED/unified_history_v2/continuous_validation_8_result.json",
    "us1_14": "artifacts/U1_R_UNIFIED/unified_substrate_v1/validation_14_result.json",
}
TABLE_INDEX = {(0, 1): 0, (0, 2): 1, (1, 2): 2, (0, 1, 2): 3}

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def as_list(x):
    return [] if x is None else (x if isinstance(x, list) else [x])

def main():
    table_rows = []
    for name in ("ub1_16", "uh2_fixed8", "uh2_continuous8"):
        d = json.loads((ROOT / ARCHIVES[name]).read_text(encoding="utf-8"))
        for ev_name, ev in d["events"].items():
            for c in as_list(ev.get("candidate")):
                for cc in as_list(c.get("composed_conflicts_committed")):
                    if "table_word" not in cc:
                        continue
                    target = tuple(int(x) for x in cc["field"])
                    vals = sorted(int(v) for v in cc["values"])
                    out_val = int(cc["result"])
                    providers = []
                    for r in as_list(c.get("offered")):
                        for w in as_list(r.get("writes")):
                            if (int(w[0][0]), int(w[0][1])) == target and int(w[1]) == out_val:
                                providers.append({"actor": int(r["actor"]), "address": int(r["address"]),
                                                  "kind": r["kind"], "value": int(w[1]),
                                                  "offered": True})
                    for r in as_list(c.get("committed_participating")):
                        for w in as_list(r.get("writes")):
                            if (int(w[0][0]), int(w[0][1])) == target and int(w[1]) == out_val:
                                providers.append({"actor": int(r["actor"]), "address": int(r["address"]),
                                                  "kind": r["kind"], "value": int(w[1]),
                                                  "participating": True})
                    # dedupe by actor/address/kind/value
                    uniq = {}
                    for p in providers:
                        uniq[(p["actor"], p["address"], p["kind"], p["value"])] = p
                    providers = list(uniq.values())
                    table_rows.append({
                        "archive": name, "event": ev_name, "target": list(target),
                        "values": vals, "result": out_val,
                        "result_in_values": out_val in vals,
                        "preserving_singleton_values": [v for v in vals if v == out_val],
                        "providers_of_result_value_in_same_call": providers,
                        "provider_count": len(providers),
                        "alternative_provider_exists": len(providers) > 1,
                    })
    assert len(table_rows) == 7

    # Fixed/continuous chain alternative supply check
    fixed = json.loads((ROOT / ARCHIVES["uh2_fixed8"]).read_text(encoding="utf-8"))
    cont = json.loads((ROOT / ARCHIVES["uh2_continuous8"]).read_text(encoding="utf-8"))
    f0, f1 = as_list(fixed["events"]["S_uh2_rule_chain"]["candidate"])
    c0, c1 = as_list(cont["events"]["S_endogenous_cond_chain"]["candidate"])
    fixed_new_rel = [r for r in as_list(f1["offered"]) if int(r["actor"]) == 0 and int(r["address"]) == 0][0]
    fixed_dep = [{"actor": 0, "address": 0, "reads": [[list(k[0]), int(k[1])] for k in as_list(fixed_new_rel["reads"])],
                  "writes": [[list(k[0]), int(k[1])] for k in as_list(fixed_new_rel["writes"])]}]
    # continuous conflict row
    cont_cc = as_list(c1["composed_conflicts_committed"])[0]
    cont_target = tuple(int(x) for x in cont_cc["field"])
    cont_out = int(cont_cc["result"])
    cont_providers = []
    for r in as_list(c1["offered"]):
        for w in as_list(r["writes"]):
            if (int(w[0][0]), int(w[0][1])) == cont_target and int(w[1]) == cont_out:
                cont_providers.append([int(r["actor"]), int(r["address"]), int(w[1])])

    # UB1 table update chain: same values {0,1}, outputs 1 then 2 via changed table context
    ub1 = json.loads((ROOT / ARCHIVES["ub1_16"]).read_text(encoding="utf-8"))
    ucalls = as_list(ub1["events"]["S_table_update_chain"]["candidate"])
    ub1_chain = []
    for i, c in enumerate(ucalls):
        for cc in as_list(c.get("composed_conflicts_committed")):
            ub1_chain.append({"call": i, "field": cc["field"], "values": cc["values"],
                              "table_word": cc.get("table_word"), "result": cc["result"]})

    # US1 recombine evidence: both contributions needed; onlyB/C do not form new rule
    us1 = json.loads((ROOT / ARCHIVES["us1_14"]).read_text(encoding="utf-8"))
    us1_summary = {}
    for ev in ("S_recombine_both", "S_recombine_onlyB", "S_recombine_onlyC"):
        calls = as_list(us1["events"][ev]["candidate"])
        us1_summary[ev] = []
        for c in calls:
            us1_summary[ev].append({
                "accepted": [[int(r["actor"]), int(r["address"]), r["kind"],
                              [[list(k[0]), int(k[1])] for k in as_list(r.get("writes"))]]
                             for r in as_list(c.get("accepted"))],
                "relation_changes": c.get("relation_changes"),
                "delta": c.get("delta"),
            })

    # Functional-equivalence notes across changed outputs
    conditional_changes = {
        "pair_singleton_preservation_theorem": "For distinct pair {a,b} and output c: c outside pair has zero preserving singleton restrictions; c in pair has exactly one; no table preserves under both. Triple has exactly one preserving ternary singleton. Robust scalar preservation needs supply/organization constraints, not only better table.",
        "archived_singleton_restrictions": {
            "total": 14, "preserving": 3, "changing": 11,
            "note": "Not actual writer-removal interventions; multiplicity, eligibility, context, costs and other writes may change.",
        },
        "functional_equivalence_status": "OPEN",
        "functional_equivalence_note": "Output equality/invariance is not functional identity; functional identity need not require immediate next activation—conditional future availability may suffice under defined behavior equivalence—but full behavior equivalence is not established by existing archives.",
    }

    result = {
        "schema": "u1r-uh2-alternative-supply-functional-equivalence-v1",
        "zero_machine_transitions": True,
        "sources": {k: {"path": v, "sha256": sha(ROOT / v)} for k, v in ARCHIVES.items()},
        "archived_conflict_providers": table_rows,
        "fixed_chain_supply": {
            "new_relation": fixed_dep,
            "call0_changed_fields": [[int(w["field"][0]), int(w["field"][1]), int(w["value"])]
                                     for w in as_list(f0["committed_writes"])],
            "call1_committed_writes": [{"field": w["field"], "value": int(w["value"])}
                                       for w in as_list(f1["committed_writes"])],
            "alternative_provider_count_same_call": sum(1 for r in as_list(f1["offered"])
                                                        for w in as_list(r["writes"])
                                                        if w[0] == [0, 15] and int(w[1]) == 2),
            "note": "Only actor0 addr0 writes [0,15]=2 in fixed call1; no alternative provider in same archived call.",
        },
        "continuous_chain_supply": {
            "target": list(cont_target), "values": cont_cc["values"], "result": cont_out,
            "providers_same_call": cont_providers,
            "preserving_singleton_values": [v for v in cont_cc["values"] if int(v) == cont_out],
            "alternative_provider_exists": len(cont_providers) > 1,
            "note": "Writer actor1 supplies value2; actor0 supplies1; no alternative value2 provider in same archived call.",
        },
        "ub1_context_alternative_supply": {
            "chain": ub1_chain,
            "finding": "Same conflict values {0,1} produce result1 then result2 across calls without any raw contributor value2: the table context word changed from [1,0,0,0] to [2,1,0,0]. This is an actual context/organization alternative supply path across calls, not an alternative raw scalar provider and not necessarily functional preservation.",
        },
        "us1_joint_supply": {
            "events": us1_summary,
            "finding": "US1 recombine_both requires both contributions (write9=0 by actor1 and write12=1 by actor2) to form the new WRITE relation and write15=2; onlyB/onlyC form no new rule; no single-contribution alternative supply path in archive.",
        },
        "conditional_changes_and_functional_equivalence": conditional_changes,
        "conclusions": [
            "Archived conflicts have 7 events, 14 singleton restrictions: 3 preserve output, 11 change; singleton restriction is not writer-removal intervention.",
            "Within same archived calls, result values present in contribution sets have one provider; no alternative raw provider found except context changes across UB1 update chain (table word change supplies output2 without raw value2).",
            "US1 joint recombination requires both contributions; no single-contribution alternative supply path archived.",
            "Functional equivalence across changed outputs remains OPEN; conditional future availability under defined behavior equivalence may matter, not only immediate next activation.",
            "No preset constant table, no automatic new run/grid/target mechanism; GAP13/U10/common Phi OPEN; 9b/10 not passed.",
        ],
        "boundaries": [
            "Zero machine transitions; read-only archived evidence analysis.",
            "Provider counts are within archived same calls/events; absence is bounded, not universal impossibility.",
            "No common Phi, natural formation, recursive accumulation or functional identity proof.",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({"out": str(OUT), "sha256": sha(OUT),
                      "table_provider_summary": [{k: r[k] for k in ["event", "values", "result", "provider_count", "alternative_provider_exists"]} for r in table_rows],
                      "cont_providers": cont_providers,
                      "ub1_chain": ub1_chain}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
