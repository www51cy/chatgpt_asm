#!/usr/bin/env python3
"""A zero-transition cross-asset synthesis for UH-2 / unified base combination.

Reads only committed actual-result JSON files. Never imports the machine or
executes a step. Computes:
  1. corrected interpretation of the bounded history-normalization counterfactual
     (processing projection vs full archived prediction summary);
  2. an inventory of actual finite calls, costs, composition commits, material
     deltas and history bookkeeping across UH-2 runs and upstream candidates;
  3. evidence-graded constraints for unified minimal-cell / wide-character
     combination synthesis.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "unified_combination_synthesis.json"

SOURCES = {
    "uh2_fixed8": "artifacts/U1_R_UNIFIED/unified_history_v2/validation_8_result.json",
    "uh2_continuous8": "artifacts/U1_R_UNIFIED/unified_history_v2/continuous_validation_8_result.json",
    "uh2_widechar6": "artifacts/U1_R_UNIFIED/unified_history_v2/widechar_validation_6_result.json",
    "cb1_16": "artifacts/U1_R_UNIFIED/base_composition_v1/validation_16_result.json",
    "ub1_16": "artifacts/U1_R_UNIFIED/unified_basis_v1/validation_16_result.json",
    "us1_14": "artifacts/U1_R_UNIFIED/unified_substrate_v1/validation_14_result.json",
    "clr1_21": "artifacts/U1_R_UNIFIED/latent_history_combination_v1/small_validation_21_result.json",
    "clr1_lifecycle2": "artifacts/U1_R_UNIFIED/latent_history_combination_v1/successor_lifecycle_result.json",
    "normalization_counterfactual": "science/Q-GAP13-5_UH2_CONTINUOUS/widechar_history_normalization_counterfactual.json",
    "functional_analysis": "science/Q-GAP13-5_UH2_CONTINUOUS/post_run_functional_analysis.json",
    "widechar_content_synthesis": "science/Q-GAP13-5_UH2_CONTINUOUS/widechar_content_synthesis.json",
}

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def load(path):
    with open(ROOT / path, encoding="utf-8") as f:
        return json.load(f)

def as_list(x):
    if x is None:
        return []
    return x if isinstance(x, list) else [x]

def event_cost(e):
    if "charged_cost" in e and e["charged_cost"] is not None:
        return e["charged_cost"]
    if "cost" in e and e["cost"] is not None:
        return e["cost"]
    return None

def strict_all_true(checks):
    if not isinstance(checks, dict) or not checks:
        return None
    return all(v is True for v in checks.values())

def material_field(field):
    if isinstance(field, list) and len(field) == 2:
        return field[0] in (0, 1, 2) and 9 <= field[1] <= 101
    return False

def summarize_run(name, d):
    cand_calls = []
    leg_calls = []
    event_names = list(d.get("events", {}).keys())
    for ev_name, ev in d.get("events", {}).items():
        if isinstance(ev, dict) and "candidate" in ev:
            cs = as_list(ev.get("candidate"))
            ls = as_list(ev.get("legacy"))
        else:
            cs = as_list(ev)
            ls = []
        if isinstance(ev, dict) and "candidate" in ev:
            for c in cs:
                cand_calls.append((ev_name, c))
            for l in ls:
                leg_calls.append((ev_name, l))
    cand_status = [c.get("status") for _, c in cand_calls]
    leg_status = [l.get("status") for _, l in leg_calls]
    cand_costs = [event_cost(c) for _, c in cand_calls]
    leg_costs = [event_cost(l) for _, l in leg_calls]
    paired_schema = all(isinstance(ev, dict) and (set(ev) >= {"candidate"}) for ev in d.get("events", {}).values())
    comp_commits = []
    table_lookup_calls = 0
    activation_true = 0
    activation_keys_from_delta = 0
    delta_fields = set()
    retained_total = 0
    cleared_total = 0
    for ev_name, c in cand_calls:
        for cc in as_list(c.get("composed_conflicts_committed")):
            comp_commits.append({"event": ev_name, "field": cc.get("field"),
                                 "result": cc.get("result"), "values": cc.get("values"),
                                 "table_index": cc.get("table_index")})
        if c.get("material_table_lookups"):
            table_lookup_calls += 1
        df = set()
        for item in as_list(c.get("delta")):
            if len(item) >= 3:
                df.add(tuple(item[0]))
        delta_fields.update(df)
        for a in as_list(c.get("activation")):
            if len(a) >= 4 and a[3] is True:
                activation_true += 1
                for k in as_list(a[2]):
                    if len(k) >= 1 and tuple(k[0]) in df:
                        activation_keys_from_delta += 1
                        break
        retained_total += len(as_list(c.get("latent_retained")))
        cleared_total += len(as_list(c.get("latent_cleared")))
    transition_record_count = sum(
        (sum(1 for x in as_list(ev) if isinstance(x, dict) and "status" in x)
         if not (isinstance(ev, dict) and "candidate" in ev)
         else sum(1 for x in as_list(ev.get("candidate")) if isinstance(x, dict) and "status" in x)
              + sum(1 for x in as_list(ev.get("legacy")) if isinstance(x, dict) and "status" in x))
        for ev in d.get("events", {}).values())
    event_roles = {}
    for name in event_names:
        if "restor" in name:
            event_roles[name] = "restore_verification_or_post_restore_event_distinguished_by_name"
        elif "event2" in name:
            event_roles[name] = "second_transition_record_in_sequence"
        elif "_candidate" in name or "_legacy" in name:
            event_roles[name] = "arm_named_container_may_mix_observation_and_advance_records"
        else:
            event_roles[name] = "other_unpaired_record"
    return {
        "calls_attempted": d.get("calls_attempted"),
        "executed": d.get("executed"),
        "event_count": len(event_names),
        "paired_event_candidate_calls": (len(cand_calls) if paired_schema else None),
        "paired_event_legacy_calls": (len(leg_calls) if paired_schema else None),
        "total_calls_field": d.get("total_calls"),
        "calls_attempted_field": d.get("calls_attempted"),
        "paired_candidate_legacy_event_schema": paired_schema,
        "derived_transition_record_count_not_authoritative": transition_record_count,
        "event_roles": event_roles,
        "candidate_arm_total_charged_cost": ((sum(cand_costs) if cand_costs and all(x is not None for x in cand_costs) else None) if paired_schema else None),
        "legacy_arm_total_cost": ((sum(leg_costs) if leg_costs and all(x is not None for x in leg_costs) else None) if paired_schema else None),
        "candidate_arm_cost_not_derived_for_unpaired_schema": (not paired_schema),
        "all_candidate_commit": ((bool(cand_status) and all(s == "COMMIT" for s in cand_status)) if paired_schema else None),
        "composition_commits": comp_commits,
        "composition_commit_count": len(comp_commits),
        "calls_with_material_table_lookups": table_lookup_calls,
        "activation_true_entries": activation_true,
        "activation_true_entries_with_delta_key": activation_keys_from_delta,
        "distinct_delta_fields": sorted([list(k) for k in delta_fields]),
        "distinct_delta_field_count": len(delta_fields),
        "distinct_material_delta_fields_9_to_100": sorted([list(k) for k in delta_fields if k[0] in (0, 1, 2) and 9 <= k[1] <= 100]),
        "distinct_material_delta_field_count_9_to_100": sum(1 for k in delta_fields if k[0] in (0, 1, 2) and 9 <= k[1] <= 100),
        "event_names": event_names,
        "schema_note": ("paired candidate/legacy event schema; candidate/legacy totals are derived per arm"
                        if paired_schema else "heterogeneous unpaired schema; event records mix advance/observation/restore; total_calls/executed fields are authoritative; candidate-only cost/status totals are intentionally not derived"),
        "latent_retained_entries_total": retained_total,
        "latent_cleared_entries_total": cleared_total,
        "checks_present": "checks" in d,
        "checks": d.get("checks"),
        "checks_all_true_if_present_strict": strict_all_true(d.get("checks")),
        "recorded_source_sha256": d.get("candidate_source_sha256"),
    }

def main():
    data = {k: load(v) for k, v in SOURCES.items()}
    source_info = {k: {"path": v, "sha256": sha256_file(ROOT / v)} for k, v in SOURCES.items()}

    # 1. Corrected normalization interpretation
    norm = data["normalization_counterfactual"]
    processing_fields = ["offered", "committed_count", "relation_changes",
                         "composed_committed", "charged_cost", "credit_after", "status"]
    history_fields = ["latent_cleared", "latent_retained"]
    norm_correction = {}
    for seed, v in norm["seeds"].items():
        po = v["static_next_prediction_orig"]
        pn = v["static_next_prediction_norm"]
        proc_diff = [f for f in processing_fields if po.get(f) != pn.get(f)]
        hist_diff = [f for f in history_fields if po.get(f) != pn.get(f)]
        other_keys = sorted(set(po) | set(pn))
        unclassified = [f for f in other_keys if f not in processing_fields + history_fields and po.get(f) != pn.get(f)]
        summary_orig = {f: (len(po.get(f, [])) if isinstance(po.get(f), list) else po.get(f)) for f in history_fields}
        summary_norm = {f: (len(pn.get(f, [])) if isinstance(pn.get(f), list) else pn.get(f)) for f in history_fields}
        norm_correction[seed] = {
            "normalized_entries_count": v["normalized_entries_count"],
            "eligible_count_orig": v["eligible_count_orig"],
            "eligible_count_norm": v["eligible_count_norm"],
            "activation_decisions_identical": v["activation_decisions_identical"],
            "processing_projection_fields_compared": processing_fields,
            "processing_projection_diff_fields": proc_diff,
            "processing_projection_equal": len(proc_diff) == 0,
            "history_bookkeeping_fields_compared": history_fields,
            "history_bookkeeping_diff_fields": hist_diff,
            "history_bookkeeping_counts_orig": summary_orig,
            "history_bookkeeping_counts_norm": summary_norm,
            "full_archived_prediction_summary_equal": v["static_next_prediction_equal"],
            "unclassified_diff_fields": unclassified,
            "observed_differences_original": v["observed_differences"],
        }

    # 2. Actual finite asset inventory
    runs = {}
    for k in ["uh2_fixed8", "uh2_continuous8", "uh2_widechar6",
              "cb1_16", "ub1_16", "us1_14", "clr1_21", "clr1_lifecycle2"]:
        runs[k] = summarize_run(k, data[k])
        runs[k]["source_result_sha256"] = source_info[k]["sha256"]
        runs[k]["accounting_note"] = ("paired candidate/legacy schema; call counts are candidate and legacy call counts"
                                      if runs[k]["paired_candidate_legacy_event_schema"]
                                      else "heterogeneous unpaired schema; total_calls_field is authoritative; event records mix transition/observation/restore and are not used as candidate-only cost/status oracle")

    # Cross-run distinct material delta fields and composition commits
    uh2_keys = ["uh2_fixed8", "uh2_continuous8", "uh2_widechar6"]
    uh2_total_calls = sum((runs[k]["total_calls_field"] or 0) for k in uh2_keys)
    distinct_uh2_delta = set()
    for k in uh2_keys:
        distinct_uh2_delta.update(tuple(x) for x in runs[k]["distinct_delta_fields"])
    distinct_uh2_material_delta = {x for x in distinct_uh2_delta if 9 <= x[1] <= 100}
    all_composition_commits = []
    for k in runs:
        for cc in runs[k]["composition_commits"]:
            row = dict(cc)
            row["run"] = k
            all_composition_commits.append(row)

    # 3. Evidence-graded constraints drawn only from archived actual results
    constraints = [
        {
            "id": "C1_content_carrier_and_widechar_input",
            "grade": "FACT_FINITE_PLUS_STATIC_LAW",
            "statement": "Frozen widened input law maps external tokens into the same 48-trit material content carrier; actual widechar6 shows 3 candidate / 3 legacy calls, all COMMIT, absent no delta, A and Ming delta lists occur with distinct relation changes.",
            "supports": "wide-character input and minimal-cell content share one content carrier; input choice changes material state before relation processing.",
            "boundary": "Does not prove relation formation, functional contribution, common Phi or natural origin of the input law."
        },
        {
            "id": "C2_material_table_composition",
            "grade": "FACT_FINITE",
            "statement": "Actual finite runs commit non-conflicting material-table composition results; CB1/UB1/UH2 archives record composed_conflicts_committed with explicit table_index/table_word/result on committed calls.",
            "supports": "Z3 material conflict composition is operational on committed conflicts in finite fixtures.",
            "boundary": "Finite prepared seeds; 27-op algebra is prior/finite mathematical analysis; no general all-state theorem."
        },
        {
            "id": "C3_native_delta_activation_requires_window_expansion",
            "grade": "FACT_FINITE",
            "statement": "UH-2 effective reads add the aligned 4-cell window of each material write target; actual UH2 runs show activation entries whose trigger keys occur in that call's delta list, including the continuous chain step2 [0,11] 0->2. This is enabling in the tested witnesses, not shown as a universal necessity.",
            "supports": "material target window expansion is an enabling engineering condition for native delta-triggered activation in the actual tested fixtures.",
            "boundary": "Does not show activation is sufficient for productive organization or that earlier negative UH1 causes are exhaustive."
        },
        {
            "id": "C4_history_retention_not_proven_needed_in_tested_endpoint",
            "grade": "BOUNDED_NEGATIVE",
            "statement": "At the actual widechar endpoint under the same frozen prepare preview, history normalization leaves eligible decisions and the archived processing projection unchanged; only history bookkeeping (latent_retained/latent_cleared) differs. The full archived prediction summary is NOT equal, and no full-state or future-effective equivalence is shown.",
            "supports": "retained history coordinate overlap is redundant for immediate activation in this snapshot; retention is not proof of productive use.",
            "boundary": "No general uselessness, no future unreachability claim, no full-state equivalence, no new run authorized."
        },
        {
            "id": "C5_causal_contribution_not_established_by_raw_realization",
            "grade": "OPEN",
            "statement": "Continuous step2 has three accepted relations and one composed commit; raw proposals A=1, B=2, C=2; committed composite=2 equals B raw value. Removing A/B/C was not executed; downstream reuse was not observed in the 2-step trajectory.",
            "supports": "raw realization, state contribution, functional contribution, organizational contribution and recursive accumulation remain distinct layers.",
            "boundary": "Scalar novelty is neither necessary nor sufficient; A/B/C functional contribution and downstream reuse OPEN."
        },
        {
            "id": "C6_resource_closure_in_tested_runs",
            "grade": "FACT_FINITE",
            "statement": "Every candidate call in the three UH-2 runs is COMMIT with charged_cost recorded; widechar candidate total 86404 vs legacy 85570; continuous candidate total 162844 vs legacy 161684; fixed8 candidate total 149461 vs legacy 148321. This scope is verified for UH-2 calls, not asserted as uniform across all upstream experiment schemas.",
            "supports": "tested finite UH-2 calls stay within resource accounting; history/compare/composition costs are explicitly charged.",
            "boundary": "Only these fixed calls/seeds; no claim of general resource closure or of fitness advantage."
        },
        {
            "id": "C7_common_Phi_and_natural_formation",
            "grade": "OPEN",
            "statement": "No actual run starts from the original finite blank machinery for a shared foundation Phi; candidates inherit preconstructed organization and finite fixtures.",
            "supports": "GAP-13/U10 remains OPEN; 9b/10 not passed.",
            "boundary": "Synthesis cannot substitute for original-blank natural-generation validation."
        },
    ]

    result = {
        "schema": "u1r-uh2-unified-combination-synthesis-v2-aud437-438",
        "material_domain_note": "state.py M=9, BORN=101; material fields are 9..100 inclusive (92 per slot), birth-time field 101 is non-material.",
        "zero_machine_transitions": True,
        "source_files": source_info,
        "normalization_correction": {
            "audit": "AUD-430-434",
            "finding_correction": "The prior finding text said 'full static next prediction are unchanged', which is contradicted by static_next_prediction_equal=false for both seeds. Correct statement: immediate processing projection is equal under normalization; full archived prediction summary is not equal because history bookkeeping fields latent_retained (both seeds) and latent_cleared (Ming) differ. No future-effective equivalence is claimed.",
            "seeds": norm_correction,
        },
        "actual_finite_runs": runs,
        "uh2_totals": {
            "candidate_plus_legacy_calls": uh2_total_calls,
            "candidate_calls": sum(runs[k]["paired_event_candidate_calls"] for k in uh2_keys),
            "legacy_calls": sum(runs[k]["paired_event_legacy_calls"] for k in uh2_keys),
            "candidate_total_charged_cost": sum(runs[k]["candidate_arm_total_charged_cost"] for k in uh2_keys),
            "legacy_total_cost": sum(runs[k]["legacy_arm_total_cost"] for k in uh2_keys),
            "all_candidate_commit": all(runs[k]["all_candidate_commit"] is True for k in uh2_keys),
            "distinct_delta_fields_across_uh2": sorted([list(x) for x in distinct_uh2_delta]),
            "distinct_delta_field_count": len(distinct_uh2_delta),
            "distinct_material_delta_fields_9_to_100_across_uh2": sorted([list(x) for x in distinct_uh2_material_delta]),
            "distinct_material_delta_field_count_9_to_100": len(distinct_uh2_material_delta),
            "composition_commit_count": sum(runs[k]["composition_commit_count"] for k in uh2_keys),
        },
        "all_composition_commits": all_composition_commits,
        "constraints": constraints,
        "boundaries": [
            "Zero-transition synthesis over committed archives only; no new machine call, candidate, budget, replay, or frozen-base modification.",
            "Finite actual results do not prove common Phi, natural formation, recursive accumulation, 9b or 10.",
            "History normalization is a same-snapshot analytical counterfactual; no full-state or future-effective equivalence claim.",
            "No arbitrary new scalar novelty or forced positive.",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({
        "out": str(OUT),
        "out_sha256": sha256_file(OUT),
        "norm": norm_correction,
        "uh2_totals": result["uh2_totals"],
        "runs": {k: {f: v[f] for f in ["paired_candidate_legacy_event_schema", "total_calls_field", "paired_event_candidate_calls", "paired_event_legacy_calls", "candidate_arm_total_charged_cost", "legacy_arm_total_cost", "candidate_arm_cost_not_derived_for_unpaired_schema", "derived_transition_record_count_not_authoritative", "composition_commit_count", "all_candidate_commit", "checks_all_true_if_present_strict"]} for k, v in runs.items()},
    }, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
