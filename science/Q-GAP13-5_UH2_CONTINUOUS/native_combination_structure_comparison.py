#!/usr/bin/env python3
"""Zero-transition concrete native comparison of combination structures.

Uses frozen source constants/source text and committed UB1/UH2 archives only.
Does not import or execute the machine step.
"""
import ast
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "native_combination_structure_comparison.json"
STATE_SRC = ROOT / "bases/U1-R/src/u1r/state.py"
REL_SRC = ROOT / "bases/U1-R/src/u1r/relations.py"
TRANS_SRC = ROOT / "bases/U1-R/src/u1r/transition.py"
UB1_SRC = ROOT / "bases/U1-R/src/u1r/unified_basis_v1.py"
ARCHIVES = {
    "ub1_16": "artifacts/U1_R_UNIFIED/unified_basis_v1/validation_16_result.json",
    "uh2_fixed8": "artifacts/U1_R_UNIFIED/unified_history_v2/validation_8_result.json",
    "uh2_continuous8": "artifacts/U1_R_UNIFIED/unified_history_v2/continuous_validation_8_result.json",
    "uh2_widechar6": "artifacts/U1_R_UNIFIED/unified_history_v2/widechar_validation_6_result.json",
    "widechar_synthesis": "science/Q-GAP13-5_UH2_CONTINUOUS/widechar_content_synthesis.json",
}

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def read_constants(path, names):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id in names:
                    try:
                        out[t.id] = ast.literal_eval(node.value)
                    except Exception:
                        pass
    return out

def as_list(x):
    return [] if x is None else (x if isinstance(x, list) else [x])

def main():
    st = read_constants(STATE_SRC, {"M", "BORN", "C", "GRANT"})
    M, BORN, C, GRANT = st["M"], st["BORN"], st["C"], st["GRANT"]
    ub = read_constants(UB1_SRC, {"TABLE_INDEX", "COMPOSE_FIELD_COST", "COMPOSE_VALUE_COST"})
    table_index = {tuple(sorted(k)): v for k, v in ub["TABLE_INDEX"].items()}
    rel_text = REL_SRC.read_text(encoding="utf-8")
    trans_text = TRANS_SRC.read_text(encoding="utf-8")
    # AUD-455: derive validates window start; transition.prepare selects scan windows.
    derive_validation_literal_present = "range(0,92,4)" in rel_text
    prepare_scan_expression_present = "windows=range(48 if w.profile=='compat' else 0,92,4)" in trans_text
    assert derive_validation_literal_present and prepare_scan_expression_present
    material_per_slot = BORN - M
    total_material = C * material_per_slot
    windows_per_slot = material_per_slot // 4
    assert material_per_slot == 92 and total_material == 276 and windows_per_slot == 23

    expected = {
        "ub1_16": {"candidate_calls": 8, "composition_commits": 5},
        "uh2_fixed8": {"candidate_calls": 4, "composition_commits": 1},
        "uh2_continuous8": {"candidate_calls": 4, "composition_commits": 1},
        "uh2_widechar6": {"candidate_calls": 3, "composition_commits": 0},
    }
    verified = []
    reject_counts = {"CREDIT_REJECT": 0, "invalid_table_conflict_events": 0,
                     "nonternary_material_conflict_events": 0, "nonmaterial_conflict_events": 0,
                     "other_status": []}
    composition_costs = []
    observed_counts = {}
    total_composition_commits = 0
    for name, rel in ARCHIVES.items():
        if not name.startswith(("ub1_", "uh2_")):
            continue
        d = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        calls_seen = 0
        commits_seen = 0
        for ev_name, ev in d.get("events", {}).items():
            if not (isinstance(ev, dict) and "candidate" in ev and "legacy" in ev):
                raise AssertionError(f"missing paired arm in {name}/{ev_name}")
            cands = as_list(ev.get("candidate"))
            for c in cands:
                calls_seen += 1
                if "status" not in c or "charged_cost" not in c:
                    raise AssertionError(f"missing strict field in {name}/{ev_name}")
                if c["status"] == "CREDIT_REJECT":
                    reject_counts["CREDIT_REJECT"] += 1
                elif c["status"] != "COMMIT":
                    reject_counts["other_status"].append([name, ev_name, c["status"]])
                if c.get("invalid_table_conflict"):
                    reject_counts["invalid_table_conflict_events"] += 1
                if c.get("nonternary_material_conflict"):
                    reject_counts["nonternary_material_conflict_events"] += 1
                if c.get("nonmaterial_conflict"):
                    reject_counts["nonmaterial_conflict_events"] += 1
                ccs = as_list(c.get("composed_conflicts_committed"))
                if not ccs:
                    continue
                commits_seen += 1
                total_composition_commits += 1
                req, chg = c.get("composition_cost_requested"), c.get("composition_cost_charged")
                if req is None or chg is None:
                    raise AssertionError(f"missing composition cost in {name}/{ev_name}")
                composition_costs.append({
                    "archive": name, "event": ev_name,
                    "requested": req, "charged": chg,
                })
                X = c.get("pre_rel")
                if not (isinstance(X, list) and len(X) == C and all(len(r) == 102 for r in X)):
                    raise AssertionError(f"invalid pre_rel in {name}/{ev_name}")
                for cc in ccs:
                    a, f = [int(x) for x in cc["field"]]
                    assert 0 <= a < C and M <= f < BORN, (a, f)
                    base = ((f - M) // 4) * 4
                    window = [int(v) for v in X[a][M + base:M + base + 4]]
                    idx = table_index[tuple(sorted(int(v) for v in cc["values"]))]
                    native_result = window[idx]
                    verified.append({
                        "archive": name, "event": ev_name, "field": [a, f],
                        "window_relative_base": base,
                        "window": window,
                        "values": cc["values"],
                        "index": idx,
                        "archived_table_word": cc.get("table_word"),
                        "archived_result": cc.get("result"),
                        "computed_result_from_pre_rel": native_result,
                        "table_word_matches_pre_rel_window": cc.get("table_word") == window,
                        "result_matches": cc.get("result") == native_result,
                    })
        observed_counts[name] = {"candidate_calls": calls_seen, "composition_commits": commits_seen}
    assert observed_counts == expected, (observed_counts, expected)
    assert len(verified) == 7 and len(composition_costs) == 7
    assert all(c["requested"] == 8 and c["charged"] == 8 for c in composition_costs)
    assert all(v["table_word_matches_pre_rel_window"] and v["result_matches"] for v in verified)
    assert reject_counts["CREDIT_REJECT"] == 0 and reject_counts["other_status"] == []

    # Wide-character input coupling to native aligned windows.
    ws = json.loads((ROOT / ARCHIVES["widechar_synthesis"]).read_text(encoding="utf-8"))
    wc_tokens = {}
    for tok, info in ws["single_token_maps"].items():
        pos = info["changed_positions"]
        wins = sorted({p // 4 for p in pos})
        wc_tokens[tok] = {"changed_slot0_material_cells": len(pos),
                          "aligned_4cell_windows_touched": len(wins),
                          "windows_total_slot0": windows_per_slot}
    wres = json.loads((ROOT / ARCHIVES["uh2_widechar6"]).read_text(encoding="utf-8"))
    wc_actual = {}
    for ev_name, ev in wres["events"].items():
        c = as_list(ev.get("candidate"))[0]
        mats = sorted({(int(d[0][0]), int(d[0][1])) for d in as_list(c.get("delta"))
                       if M <= int(d[0][1]) < BORN})
        wins = sorted({(a, (f - M) // 4) for a, f in mats})
        wc_actual[ev_name] = {
            "material_delta_cell_count": len(mats),
            "aligned_4cell_windows_touched": len(wins),
            "composition_commit_count": len(as_list(c.get("composed_conflicts_committed"))),
        }

    capacity = {
        "material_cells_per_slot": material_per_slot,
        "slots": C,
        "total_material_cells": total_material,
        "native_aligned_4cell_windows_per_slot": windows_per_slot,
        "native_aligned_4cell_windows_total": windows_per_slot * C,
        "native_four_cell_grid_and_prepare_scan": "grid range(0,92,4), 23 aligned four-cell windows per active slot; prepare scans all grid windows of active slots (max 69 when all 3 active)",
        "current_4cell_window_table": {
            "extra_cells_required": 0,
            "table_cells_coincide_with_native_windows_and_material_content": True,
            "capacity_within_frozen_3x102": True,
        },
        "three_cell_table": {
            "aligned_3_partition_remainder": material_per_slot % 3,
            "aligns_with_native_4cell_windows": False,
            "reuse_first3_of_native4_window": "capacity fits and pairs match, but fourth triple entry unavailable; needs triple fallback/derived rule; native window coincidence partial",
            "independent_per_field_3cell_table_cells_required_total": 3 * material_per_slot * C,
            "table_only_deficit_vs_existing_276_material_cells": 3 * material_per_slot * C - total_material,
            "additive_total_if_276_original_content_tr_s_preserved_in_addition": total_material + 3 * material_per_slot * C,
            "independent_per_field_with_all_content_preserved_possible_in_frozen_capacity": False,
        },
        "four_cell_independent_per_field_table": {
            "cells_required_total": 4 * material_per_slot * C,
            "table_only_deficit_vs_existing_276_material_cells": 4 * material_per_slot * C - total_material,
            "additive_total_if_276_original_content_tr_s_preserved_in_addition": total_material + 4 * material_per_slot * C,
            "possible_without_adding_fields_or_repurposing_content": False,
        },
        "global_shared_table": {
            "cells_required_3_or_4": [3, 4],
            "fits_capacity": True,
            "limitation": "all slots/fields share one table; simultaneous different-field conflicts not exercised in archives; if placed in slot0 content region wide input can modify it",
        },
    }

    bounded = [
        {
            "id": "BI-1-independent-per-field-tables-exceed-native-capacity",
            "grade": "BOUNDED_IMPOSSIBILITY_WITHIN_FROZEN_STATE",
            "statement": "Within unchanged canonical 3x102 state (276 material trits total), independent per-field tables alone need 828 table entries (3/field) or 1104 (4/field), exceeding existing material capacity by 552 or 828. If all 276 original content trits are preserved in addition, additive total is 1104 or 1380. This is a table-only deficit distinction; shared/constrained/generated/extra-capacity structures are not generally impossible.",
            "boundary": "Does not forbid adding fields/capacity in a future versioned candidate, or sharing tables; those would be different legal/design changes requiring separate prereg/admission.",
        },
        {
            "id": "BI-2-three-cell-alignment-not-native",
            "grade": "NATIVE_STRUCTURAL_CONSTRAINT",
            "statement": "Native derive scans aligned four-cell windows range(0,92,4) (23 per slot). A 3-cell table partition does not align (92 mod3=2); reusing the first three cells of each native four-cell window preserves pair matching but leaves no independent fourth triple entry.",
            "boundary": "Alignment is native to current frozen derive/law; a future candidate could define different windows, but then it changes native rule-window structure and must be preregistered.",
        },
        {
            "id": "BI-3-current-four-cell-table-reproduces-all-archived-table-commits",
            "grade": "FACT_FINITE_NATIVE_ARCHIVE",
            "statement": "All 7 archived UB1/UH2 table composition commits are reproduced exactly from their archived native pre_rel snapshots by aligned four-cell lookup: table_word equals pre_rel window, index from sorted values, result equals archived result; all charged composition cost 8 (total 56).",
            "boundary": "Only 7 fixed archived commits; all have distinct-value set size2; no three-distinct-value entry exercised; does not prove universal sufficiency or natural formation.",
        },
        {
            "id": "BI-4-fixed-scalar-law-excluded",
            "grade": "FACT_FINITE_NATIVE_ARCHIVE",
            "statement": "Same conflict {0,1} yields archived result 1 and 2 in different states, so no state-independent fixed scalar binary law fits these native table commits.",
            "boundary": "Restricted to observed conflict scenes; state-dependent ordinary-material context is indicated.",
        },
        {
            "id": "BI-6-global-shared-table-capacity-only",
            "grade": "OPEN_NATIVE_BEHAVIOR",
            "statement": "A global shared 3- or 4-cell table fits raw material capacity, but capacity alone does not prove legality, multi-field conflict behavior, history interaction or resource accounting; archives do not exercise simultaneous different-field conflicts, and if located in slot0 content region wide input can modify it.",
            "boundary": "Requires explicit native law/prereg/simulation before any acceptance.",
        },
        {
            "id": "BI-5-delta-only-compression-not-proven-native",
            "grade": "OPEN_NATIVE",
            "statement": "Abstract finite counterexample (AUD-450) shows delta-set-only compression can fail when exact retained values later interact with base writes. It is not a refinement of native UH2; native transfer requires native admissible-input simulation proof including resource/rejection/lifecycle, not yet provided.",
            "boundary": "No native history erasure/compression authorized; remaining history coordinates stay explicit.",
        },
    ]

    result = {
        "schema": "u1r-uh2-native-combination-structure-comparison-v2-aud453-457",
        "zero_machine_transitions": True,
        "sources": {k: {"path": v, "sha256": sha(ROOT / v)} for k, v in ARCHIVES.items()},
        "frozen_source_sha256": {"state.py": sha(STATE_SRC), "relations.py": sha(REL_SRC), "transition.py": sha(TRANS_SRC), "unified_basis_v1.py": sha(UB1_SRC)},
        "state_constants": {"M": M, "BORN": BORN, "C": C, "GRANT": GRANT},
        "native_window_alignment": {
            "derive_validation_literal_present": derive_validation_literal_present,
            "derive_semantics_note": "relations.derive validates k in range(0,92,4); it does not itself scan all windows.",
            "prepare_scan_expression_present": prepare_scan_expression_present,
            "prepare_scan_semantics": "transition.prepare selects windows=range(48 if profile=='compat' else 0,92,4): 11 compat or 23 unified windows per active slot; 69 is unified maximum across 3 active slots, not always actual scan.",
            "ub1_lookup_note": "UB1 table base=4*((f-M)//4) aligns with this four-cell window grid.",
        },
        "strict_archive_accounting": {
            "expected_counts": expected,
            "observed_counts": observed_counts,
            "all_expected_match": observed_counts == expected,
            "strict_fields_required": ["status", "charged_cost", "composition_cost_requested", "composition_cost_charged", "pre_rel"],
            "missing_cost_defaulted_to_zero": False,
            "missing_arms_silently_skipped": False,
        },
        "verified_native_table_commits": {
            "count": len(verified),
            "entries": verified,
            "all_table_words_match_pre_rel_windows": all(v["table_word_matches_pre_rel_window"] for v in verified),
            "all_results_match": all(v["result_matches"] for v in verified),
            "composition_call_count": total_composition_commits,
            "composition_cost_records": composition_costs,
            "total_composition_cost_charged": sum(x["charged"] or 0 for x in composition_costs),
            "rejection_scan": reject_counts,
        },
        "widechar_native_coupling": {
            "static_tokens": wc_tokens,
            "actual_widechar_runs": wc_actual,
            "delta_semantics_note": "Actual candidate delta is history-relative pre-relation difference, not isolated INPUT effect; static pure input maps, actual delta and retained history are distinct. Zero composition commits in these widechar runs does not establish functional table use.",
        },
        "capacity_comparison": capacity,
        "bounded_impossibility_and_constraints": bounded,
        "boundaries": [
            "Zero machine transitions; reads frozen source text/constants and committed archives only.",
            "Does not import/execute u1r step; no new candidate, budget, natural run, or replay.",
            "Bounded impossibility is relative to frozen 3x102 state capacity, native four-cell alignment and cited fixed archives; future versioned changes require preregistration and independent D admission/user authorization.",
            "No common Phi, natural formation, recursive accumulation, stages 9b/10 proof.",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({
        "out": str(OUT), "sha256": sha(OUT),
        "verified_count": len(verified),
        "all_match": all(v["table_word_matches_pre_rel_window"] and v["result_matches"] for v in verified),
        "cost": sum(x["charged"] or 0 for x in composition_costs),
        "rejections": reject_counts,
        "capacity": capacity,
    }, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
