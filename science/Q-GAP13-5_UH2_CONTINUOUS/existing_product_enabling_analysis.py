#!/usr/bin/env python3
"""Zero-transition synthesis: existing archived products that enable a different
productive relation or replenish an effective dependency vs local exhaustion.
Separates actual archived evidence from constructed mathematical variants."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "existing_product_enabling_analysis.json"
FILES = {
    "fixed8": "artifacts/U1_R_UNIFIED/unified_history_v2/validation_8_result.json",
    "continuous8": "artifacts/U1_R_UNIFIED/unified_history_v2/continuous_validation_8_result.json",
    "widechar6": "artifacts/U1_R_UNIFIED/unified_history_v2/widechar_validation_6_result.json",
    "us1_14": "artifacts/U1_R_UNIFIED/unified_substrate_v1/validation_14_result.json",
    "e5_readme": "artifacts/E5/raw/gate_ttl/README.md",
}

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def as_list(x):
    return [] if x is None else (x if isinstance(x, list) else [x])

def decode_word(w):
    op = 3 * w[0] + w[1]; arg = 3 * w[2] + w[3]
    if op == 2:
        return {"op": op, "arg": arg, "kind": "WRITE", "arg_parity": arg % 2,
                "child_required": arg % 2 == 0}
    if op in (0, 1, 4, 5, 6):
        return {"op": op, "arg": arg, "kind": {0: "ALLOC", 1: "READ", 4: "SEAL", 5: "HALT", 6: "LOAD"}[op]}
    if op == 3:
        return {"op": op, "arg": arg, "kind": ("NEXT0", "SET0", "ZERO0")[arg % 3]}
    return {"op": op, "arg": arg, "kind": "UNSUPPORTED"}

def main():
    fixed = json.loads((ROOT / FILES["fixed8"]).read_text(encoding="utf-8"))
    cont = json.loads((ROOT / FILES["continuous8"]).read_text(encoding="utf-8"))
    wide = json.loads((ROOT / FILES["widechar6"]).read_text(encoding="utf-8"))
    us1 = json.loads((ROOT / FILES["us1_14"]).read_text(encoding="utf-8"))

    f0, f1 = as_list(fixed["events"]["S_uh2_rule_chain"]["candidate"])
    f0_changed = []
    Xf0 = f0["pre_rel"]
    for w in as_list(f0["committed_writes"]):
        a, f = int(w["field"][0]), int(w["field"][1])
        if int(Xf0[a][f]) != int(w["value"]):
            f0_changed.append({"field": [a, f], "old": int(Xf0[a][f]), "new": int(w["value"])})
    f1_new = [r for r in as_list(f1["offered"]) if int(r["actor"]) == 0 and int(r["address"]) == 0]
    fixed_enabling = {
        "trajectory": "actual archived UH2 fixed8 S_uh2_rule_chain call0->call1",
        "call0_changed_products": f0_changed,
        "call1_new_offered_relation": None if not f1_new else {
            "actor": int(f1_new[0]["actor"]), "address": int(f1_new[0]["address"]),
            "kind": f1_new[0]["kind"],
            "reads": [[list(map(int, k[0])), int(k[1])] for k in as_list(f1_new[0]["reads"])],
            "writes": [[list(map(int, k[0])), int(k[1])] for k in as_list(f1_new[0]["writes"])],
        },
        "call1_committed_writes": [{"field": w["field"], "value": int(w["value"])}
                                   for w in as_list(f1["committed_writes"])],
        "enables_different_productive_relation": f1_new[0]["writes"] == [[[0, 15], 2]] if f1_new else False,
        "replenishes_effective_dependency": None,
        "note": "call0 products fields9,12 become call1 history delta keys and are read by new offered relation actor0 addr0, which commits field15=2.",
    }
    # fix replenishes check explicitly from changes
    fixed_enabling["replenishes_effective_dependency"] = (
        sorted(tuple(x["field"]) for x in f0_changed) == [(0, 9), (0, 12)]
        and f1_new and f1_new[0]["writes"] == [[[0, 15], 2]]
    )
    f1_accepted0 = [r for r in as_list(f1["accepted"]) if int(r["actor"]) == 0 and int(r["address"]) == 0]
    f1_accepted0_writes = [[list(map(int, k[0])), int(k[1])] for r in f1_accepted0 for k in as_list(r["writes"])]
    f1_w15 = next((int(w["value"]) for w in as_list(f1["committed_writes"]) if w["field"] == [0, 15]), None)
    f1_pre15 = int(f1["pre_rel"][0][15])
    fixed_enabling["after_equals_before"] = f0["after"] == f1["before"]
    fixed_enabling["no_input_gate_age_between"] = not as_list(f0["input_changes"]) and not as_list(f1["input_changes"]) and not as_list(f0.get("gate")) and not as_list(f1.get("gate")) and not as_list(f0.get("age_releases")) and not as_list(f1.get("age_releases"))
    fixed_enabling["accepted_actor0_addr0_exists"] = bool(f1_accepted0)
    fixed_enabling["accepted_actor0_addr0_writes"] = f1_accepted0_writes
    fixed_enabling["new_output_changed_field15"] = {"field": [0, 15], "pre": f1_pre15, "committed": f1_w15, "changed": f1_pre15 != f1_w15}
    fixed_enabling["enables_different_productive_relation"] = bool(f1_accepted0 and f1_accepted0_writes == [[[0, 15], 2]] and f1_pre15 != f1_w15)

    c0, c1 = as_list(cont["events"]["S_endogenous_cond_chain"]["candidate"])
    Xc0 = c0["pre_rel"]
    c0_changed = []
    for w in as_list(c0["committed_writes"]):
        a, f = int(w["field"][0]), int(w["field"][1])
        if int(Xc0[a][f]) != int(w["value"]):
            c0_changed.append({"field": [a, f], "old": int(Xc0[a][f]), "new": int(w["value"])})
    cc = as_list(c1["composed_conflicts_committed"])[0]
    cont_enabling = {
        "trajectory": "actual archived UH2 continuous8 S_endogenous_cond_chain call0->call1",
        "call0_changed_products": c0_changed,
        "call1_conflict": {"field": cc["field"], "values": cc["values"],
                           "table_window": cc.get("table_window"), "table_word": cc.get("table_word"),
                           "result": cc["result"]},
        "call1_delta_keys": c1["delta"],
        "call1_cleared": c1["latent_cleared"],
        "product_supplies_selected_context_entry": any(x["field"] == [0, 11] for x in c0_changed)
                                                    and cc.get("table_word", [None]*4)[2] == 2,
        "enables_different_productive_relation_identity": False,
        "changes_eligibility_or_context_only": True,
        "enables_different_productive_relation_if_output_context_effect": True,
        "replenishes_effective_dependency": any(x["field"] == [0, 11] for x in c0_changed),
        "accepted_count_call1": len(as_list(c1.get("accepted"))),
        "changed_committed_writes_call1": [
            {"field": w["field"], "pre": int(c1["pre_rel"][int(w["field"][0])][int(w["field"][1])]), "value": int(w["value"])}
            for w in as_list(c1["committed_writes"])
            if int(c1["pre_rel"][int(w["field"][0])][int(w["field"][1])]) != int(w["value"])
        ],
        "same_offered_edge_identities_across_calls": (
            [(int(r["actor"]), int(r["address"]), r["kind"], tuple((tuple(k[0]), int(k[1])) for k in as_list(r["writes"]))) for r in as_list(c0["offered"])]
            == [(int(r["actor"]), int(r["address"]), r["kind"], tuple((tuple(k[0]), int(k[1])) for k in as_list(r["writes"]))) for r in as_list(c1["offered"])]
        ),
        "note": "call0 product field11=2 becomes call1 delta key and selected context table entry, enabling conflict output2 and changed write field12=2; offered edge identities same across calls, so this is eligibility/context change, not a different relation identity. enables_different_productive_relation identity claim corrected false; context effect true.",
    }

    wide_events = {}
    for ev_name, ev in wide["events"].items():
        c = as_list(ev["candidate"])[0]
        wide_events[ev_name] = {
            "offered_count": len(as_list(c.get("offered"))),
            "accepted_count": len(as_list(c.get("accepted"))),
            "input_changes_count": len(as_list(c.get("input_changes"))),
            "committed_writes_count": len(as_list(c.get("committed_writes"))),
        }
    wide_enabling = {
        "trajectory": "actual archived UH2 widechar6 single-call external token events",
        "events": wide_events,
        "external_physical_source": True,
        "enables_offered_relation_differences": wide_events["S_wide_absent_control"]["offered_count"]
                                                != wide_events["S_wide_ascii_A"]["offered_count"],
        "replenishes_dependency_across_calls": "UNKNOWN/NOT_OBSERVED (no subsequent same-event call archived; absence not impossibility)",
        "note": "External token changes content and offered relations in same call; no subsequent same-event call archived; externally sourced, not internally produced product. Across-call replenishment is unobserved, not false/impossible.",
    }

    us_events = {}
    for ev in ("S_recombine_both", "S_recombine_onlyB", "S_recombine_onlyC"):
        calls = as_list(us1["events"][ev]["candidate"])
        us_events[ev] = {
            "call1_relation_changes": calls[1].get("relation_changes") if len(calls) > 1 else None,
            "call1_accepted": [[int(r["actor"]), int(r["address"]), r["kind"],
                                [[list(k[0]), int(k[1])] for k in as_list(r.get("writes"))]]
                               for r in as_list(calls[1].get("accepted"))] if len(calls) > 1 else [],
        }
    us_both_changes = us_events["S_recombine_both"]["call1_relation_changes"]
    us_both_target = any(int(ch[0][0]) == 0 and int(ch[0][1]) == 15 and int(ch[1]) == 0 and int(ch[2]) == 2
                         for ch in as_list(us_both_changes))
    us_onlyB_changes = us_events["S_recombine_onlyB"]["call1_relation_changes"]
    us_onlyC_changes = us_events["S_recombine_onlyC"]["call1_relation_changes"]
    us_enabling = {
        "trajectory": "actual archived US1 recombine_both/onlyB/onlyC",
        "events": us_events,
        "both_call1_target_change_0_15_0_to_2": us_both_target,
        "enables_different_productive_relation_joint": bool(us_both_target),
        "single_contribution_enough": bool(as_list(us_onlyB_changes) or as_list(us_onlyC_changes)),
        "onlyB_changes": us_onlyB_changes,
        "onlyC_changes": us_onlyC_changes,
        "note": "Both contributions form new WRITE rule and target change [0,15] 0->2; onlyB/onlyC relation_changes empty; joint enabling, no single-contributor path.",
    }

    # AUD-636 conditional activation minimality and material formation separation.
    def support_subsets(call):
        rels = as_list(call.get("offered"))
        act = {(int(a[0]), int(a[1])): (bool(a[3]), {(int(k[0][0]), int(k[0][1])) for k in as_list(a[2])})
               for a in as_list(call.get("activation"))}
        support_sets = [act[(int(r["actor"]), int(r["address"]))][1] for r in rels]
        all_keys = sorted(set().union(*support_sets)) if support_sets else []
        tests = []
        import itertools
        for rlen in range(len(all_keys) + 1):
            for subset in itertools.combinations(all_keys, rlen):
                sset = set(subset)
                tests.append({"delta_subset": [list(k) for k in subset],
                              "activated_count": sum(1 for r, ks in zip(rels, support_sets)
                                                     if as_list(r.get("writes")) and (ks & sset))})
        return {"per_relation_support": [[list(k) for k in sorted(ks)] for ks in support_sets],
                "all_keys": [list(k) for k in all_keys], "subset_tests": tests}
    activation_minimality = {
        "fixed_call1": support_subsets(f1),
        "continuous_call1": support_subsets(c1),
        "fixed_finding": "All three fixed relations support {9,12}; empty delta activates0; either {9} or {12} or both activates3 with current material fixed -> activation support redundant relative to its two history products in this context. History normalization math, not product removal/writer intervention.",
        "continuous_finding": "All three continuous relations support {11}; empty0, {11}3 -> sole history difference necessary/sufficient under fixed context; not writer removal intervention.",
    }
    fixed_word_after = [int(v) for v in f1["pre_rel"][0][9:13]]
    fixed_word_restore9 = [2, 2, 0, 1]  # restore field9 to call0 old2 only
    fixed_word_restore12 = [0, 2, 0, 0]  # restore field12 to call0 old0 only
    material_formation = {
        "fixed_word_after": fixed_word_after, "decode_after": decode_word(fixed_word_after),
        "restore_field9_only": {"word": fixed_word_restore9, "decode": decode_word(fixed_word_restore9)},
        "restore_field12_only": {"word": fixed_word_restore12, "decode": decode_word(fixed_word_restore12)},
        "both_material_changes_needed_for_exact_self_WRITE_arg1": (
            decode_word(fixed_word_after).get("kind") == "WRITE"
            and decode_word(fixed_word_after).get("arg_parity") == 1
            and decode_word(fixed_word_restore9).get("kind") == "UNSUPPORTED"
            and decode_word(fixed_word_restore12).get("kind") == "WRITE"
            and decode_word(fixed_word_restore12).get("arg_parity") == 0
        ),
        "child_unavailable_for_even_restore": True,
        "note": "Fixed material formation requires both field9 and12 changes for exact self WRITE arg1 (restore field9 -> op8 unsupported; restore field12 -> even child WRITE, CHILD=0 child-unavailable); activation support is redundant (either delta key suffices). Separate material formation/activation/selected context/committed effect.",
    }
    causal_dependency_model = {
        "predicates": {
            "formation": "exact relation word/kind/target requires both material changes; restoring either loses exact self WRITE",
            "activation": "eligible relations under delta subset; fixed support redundant, continuous sole key necessary/sufficient in fixed context",
            "selected_context_output": "continuous conflict selected table entry field11 yields result2 and changed write12=2",
            "committed_effect": "actual accepted relation committed changed field15=2 fixed / field12=2 continuous; US1 both contributions target15 0->2",
        },
        "separate_interventions": "Material restore interventions (decode math only) differ from writer-removal/delta-subset activation math and committed-output evidence; no single intervention conflates them.",
    }

    local_exhaustion = {
        "endpoint_evidence": "prior endpoint previews: sole delta cleared, same-value self-writes, no new material change; conditional local exhaustion if pre_rel unchanged and no physical changes",
        "compare": "Fixed/continuous products earlier enabled different productive relations or replenished dependency; at endpoints local exhaustion holds after consumption; no archived product after exhaustion replenishes a new dependency.",
        "same_value_writes": "Can be functionally relevant via history clear; not proof of productive reuse.",
        "no_global_absorption_or_functional_loss": True,
    }

    sources_note = {
        "natural_evidence": "None: all archived runs are constructed finite seeds/experiments; no original blank natural machinery generation in this analysis.",
        "internal_products": "fixed/continuous actual archived finite chains; US1 actual archived joint rule formation.",
        "external_physical_sources": "widechar external token (actual archived single call); E5 gate/TTL from separate D04 v0.3 lineage (README verified elsewhere); not UH2 natural evidence.",
        "constructed_mathematical_variants": "odd-arg/even variants and endpoint patches are mathematical variants, not actual archived commits.",
    }

    result = {
        "schema": "u1r-uh2-existing-product-enabling-analysis-v2-aud633-637",
        "zero_machine_transitions": True,
        "sources": {k: {"path": v, "sha256": sha(ROOT / v)} for k, v in FILES.items()},
        "fixed_enabling": fixed_enabling,
        "continuous_enabling": cont_enabling,
        "wide_external_source": wide_enabling,
        "us1_joint_enabling": us_enabling,
        "activation_minimality_conditional": activation_minimality,
        "material_formation_separation": material_formation,
        "causal_dependency_model_synthesis": causal_dependency_model,
        "local_exhaustion_comparison": local_exhaustion,
        "evidence_separation": sources_note,
        "conclusions": [
            "Actual fixed chain: call0 content products fields9,12 enable a different productive relation actor0 addr0 and new write field15=2.",
            "Actual continuous chain: call0 product field11 replenishes an effective dependency and supplies selected context table entry enabling conflict output2/write field12=2.",
            "US1 actual archive: joint two contributions enable new WRITE rule/write15=2; no single contribution enough.",
            "Widechar is external physical source changing same-call offered relations; E5 gate/TTL allowed physical sources from separate lineage; no internal dependency replenishment after local exhaustion archived.",
            "Local exhaustion does not imply no available rule or global absorption; same-value history clear can matter; no preinstalled recurrence or forced immediate activation; no new run.",
            "GAP13/U10/common Phi OPEN; 9b/10 not passed.",
        ],
        "boundaries": [
            "Zero machine transitions; read-only archives; no new budget/grid/natural run.",
            "Constructed variants separated from actual archived evidence.",
            "No proof of recursive accumulation or general functional identity.",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({"out": str(OUT), "sha256": sha(OUT),
                      "fixed": fixed_enabling,
                      "continuous": cont_enabling,
                      "wide": wide_events,
                      "us": us_events}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
