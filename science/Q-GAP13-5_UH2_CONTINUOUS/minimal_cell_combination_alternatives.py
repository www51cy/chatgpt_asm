#!/usr/bin/env python3
"""Zero-transition mathematical comparison of minimal-cell combination alternatives.

Reads frozen source constants and committed actual archives only. Executes no
machine transition and creates no candidate.
"""
import ast
import hashlib
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "minimal_cell_combination_alternatives.json"
STATE_SRC = ROOT / "bases/U1-R/src/u1r/state.py"
UB1_SRC = ROOT / "bases/U1-R/src/u1r/unified_basis_v1.py"
ARCHIVES = {
    "ub1_16": "artifacts/U1_R_UNIFIED/unified_basis_v1/validation_16_result.json",
    "uh2_fixed8": "artifacts/U1_R_UNIFIED/unified_history_v2/validation_8_result.json",
    "uh2_continuous8": "artifacts/U1_R_UNIFIED/unified_history_v2/continuous_validation_8_result.json",
    "uh2_widechar6": "artifacts/U1_R_UNIFIED/unified_history_v2/widechar_validation_6_result.json",
    "widechar_synthesis": "science/Q-GAP13-5_UH2_CONTINUOUS/widechar_content_synthesis.json",
    "normalization_counterfactual": "science/Q-GAP13-5_UH2_CONTINUOUS/widechar_history_normalization_counterfactual.json",
}
VAL = (0, 1, 2)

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

def pair_op(w):
    def f(a, b):
        if a == b:
            return a
        return w[{(0, 1): 0, (0, 2): 1, (1, 2): 2}[tuple(sorted((a, b)))]]
    return f

def assoc(f):
    return all(f(f(a, b), c) == f(a, f(b, c))
               for a, b, c in itertools.product(VAL, repeat=3))

def novel(f):
    return any(f(a, b) not in (a, b) for a, b in [(0, 1), (0, 2), (1, 2)])

def main():
    st = read_constants(STATE_SRC, {"M", "BORN", "C", "GRANT"})
    M, BORN, C, GRANT = st["M"], st["BORN"], st["C"], st["GRANT"]
    material_fields = list(range(M, BORN))
    assert material_fields[0] == 9 and material_fields[-1] == 100 and len(material_fields) == 92
    # Verify UB1's TABLE_INDEX literal from source AST.
    ub = read_constants(UB1_SRC, {"TABLE_INDEX", "COMPOSE_FIELD_COST", "COMPOSE_VALUE_COST"})
    table_index = {tuple(k): v for k, v in ub["TABLE_INDEX"].items()}
    assert table_index == {(0, 1): 0, (0, 2): 1, (1, 2): 2, (0, 1, 2): 3}

    # Enumerate 27 commutative idempotent binary pair operations.
    ops = []
    for t in itertools.product(VAL, repeat=3):
        f = pair_op(t)
        ops.append({"tuple": list(t), "associative": assoc(f), "novel": novel(f)})
    counts = {
        "restricted_class": "commutative idempotent binary laws on {0,1,2} (diagonal fixed, three unordered off-diagonal pairs free; NOT all binary ternary laws)",
        "all_binary_ternary_laws": 3 ** 9,
        "all_commutative_binary_ternary_laws": 3 ** 6,
        "total_pair_ops": len(ops),
        "associative": sum(o["associative"] for o in ops),
        "associative_and_novel": sum(o["associative"] and o["novel"] for o in ops),
        "nonassociative": sum(not o["associative"] for o in ops),
        "novel": sum(o["novel"] for o in ops),
    }
    # 81 pair+triple tables: first three entries pair op, fourth triple entry free.
    full_tables = list(itertools.product(VAL, repeat=4))

    archives = {}
    observed = []
    composition_cost_records = []
    for name, rel in ARCHIVES.items():
        p = ROOT / rel
        archives[name] = {"path": rel, "sha256": sha(p)}
        if name in ("ub1_16", "uh2_fixed8", "uh2_continuous8", "uh2_widechar6"):
            d = json.loads(p.read_text(encoding="utf-8"))
            for ev_name, ev in d.get("events", {}).items():
                cands = as_list(ev.get("candidate")) if isinstance(ev, dict) and "candidate" in ev else []
                for c in cands:
                    ccs = as_list(c.get("composed_conflicts_committed"))
                    if ccs:
                        composition_cost_records.append({
                            "archive": name, "event": ev_name,
                            "composition_cost_requested": c.get("composition_cost_requested"),
                            "composition_cost_charged": c.get("composition_cost_charged"),
                            "conflict_count": len(ccs),
                            "conflict_value_set_sizes": [len(cc.get("values", [])) for cc in ccs],
                        })
                    for cc in as_list(c.get("composed_conflicts_committed")):
                        if "table_word" in cc:
                            tw = [int(x) for x in cc["table_word"]]
                            w = tuple(tw[:3])
                            f = pair_op(w)
                            observed.append({
                                "archive": name, "event": ev_name,
                                "field": cc["field"], "values": cc["values"],
                                "table_word": tw, "result": cc["result"],
                                "pair_op_tuple": list(w),
                                "associative": assoc(f), "novel": novel(f),
                                "table_index_used": table_index[tuple(sorted(cc["values"]))],
                            })
    distinct_ops = sorted({tuple(o["pair_op_tuple"]) for o in observed})
    witness_three_distinct = next((o for o in observed if len(set(o["pair_op_tuple"])) == 3), None)
    observed_min_cells = {
        "witness": ({"archive": witness_three_distinct["archive"],
                     "event": witness_three_distinct["event"],
                     "table_word": witness_three_distinct["table_word"],
                     "pair_op_tuple": witness_three_distinct["pair_op_tuple"]}
                    if witness_three_distinct else None),
        "min_ordinary_table_cells_for_that_observed_pair_table_conditional": (3 if witness_three_distinct else None),
        "reason": ("Conditional on direct ordinary ternary lookup with the three pair cases read from distinct table cells and no host per-case formula, the observed table has three distinct pair outputs so at least three cells are needed. Note only index0 was exercised in that event; the other entries are table content constraints, not three exercised conflicts." if witness_three_distinct else "no witness"),
        "three_distinct_value_entry_exercised": any(len(o["values"]) == 3 for o in observed),
        "min_cells_for_independent_arbitrary_triple_output_conditional": 4,
        "closure_note": "Four-cell lower bound is conditional on requiring an independent arbitrary triple-distinct-value output (81 maps); closure over triple values alone could use a constrained derived result or fallback, so four cells is not forced by closure alone. 92 divisible by 4 is implementation convenience, not scientific necessity.",
    }
    same_conflict = [o for o in observed if sorted(o["values"]) == [0, 1]]
    fixed_scalar_witness = {
        "conflict_values": [0, 1],
        "outcomes": [{"archive": o["archive"], "event": o["event"],
                      "table_word": o["table_word"], "result": o["result"]}
                     for o in same_conflict],
        "distinct_results": sorted({o["result"] for o in same_conflict}),
        "fixed_state_independent_scalar_law_possible": len({o["result"] for o in same_conflict}) <= 1,
    }
    assert fixed_scalar_witness["fixed_state_independent_scalar_law_possible"] is False

    # Wide-character input coupling to aligned 4-cell material windows.
    ws = json.loads((ROOT / ARCHIVES["widechar_synthesis"]).read_text(encoding="utf-8"))
    wc = {}
    for tok, info in ws["single_token_maps"].items():
        positions = info["changed_positions"]  # content indices 0..47 -> fields M..M+47
        windows = sorted({pos // 4 for pos in positions})
        wc[tok] = {
            "changed_content_positions": positions,
            "changed_field_count": len(positions),
            "aligned_4cell_windows_touched_relative": windows,
            "aligned_window_count": len(windows),
            "total_4cell_windows_in_slot": len(material_fields) // 4,
        }
    # Actual widechar result delta material fields and aligned windows.
    wres = json.loads((ROOT / ARCHIVES["uh2_widechar6"]).read_text(encoding="utf-8"))
    wc_actual = {}
    for ev_name, ev in wres["events"].items():
        c = as_list(ev.get("candidate"))[0]
        mats = sorted({(int(d[0][0]), int(d[0][1])) for d in as_list(c.get("delta"))
                       if 0 <= int(d[0][0]) < C and M <= int(d[0][1]) < BORN})
        wins = sorted({(a, (f - M) // 4) for a, f in mats})
        wc_actual[ev_name] = {
            "material_delta_field_count": len(mats),
            "material_delta_fields": [list(x) for x in mats],
            "aligned_4cell_windows_touched": [list(x) for x in wins],
            "aligned_window_count": len(wins),
            "composed_conflicts_committed_count": len(as_list(c.get("composed_conflicts_committed"))),
        }

    # Cell-count alternatives. No cell count is presupposed as necessary.
    alternatives = [
        {
            "id": "ALT-0-fixed-scalar-host-law",
            "cells_per_conflict_context": 0,
            "description": "One host-fixed commutative idempotent binary operation; no material table cell.",
            "representable_pair_ops": 1,
            "represents_all_27_pair_ops": False,
            "represents_triple_writer_case": "only if host defines it; fixed op value",
            "legality_resource": "no table read, host formula carries law; conflicts with ordinary-material/no-host-selector condition and is refuted by actual archives (same conflict {0,1} gives different results in different states).",
            "counterexample": "UB1 S_table_control_slot1 {0,1}->1 vs S_table_new_value/S_table_update_chain step2/UH2 fixed S_uh2_table_history_trigger {0,1}->2.",
        },
        {
            "id": "ALT-1-single-cell-selector",
            "cells_per_conflict_context": 1,
            "description": "One material cell selects one of three host-known operations.",
            "representable_pair_ops": 3,
            "represents_all_27_pair_ops": False,
            "represents_triple_writer_case": "host-defined only",
            "legality_resource": "1 cell read; requires host catalog of operations (host formula selection) and can address only 3 of 27 ops per selector value.",
            "counterexample": "Cannot realize all 27 pair laws with 3 values; actual observed archives alone require at least 6 distinct pair ops, so 1 cell (3 choices) is insufficient.",
        },
        {
            "id": "ALT-2-two-cell-table",
            "cells_per_conflict_context": 2,
            "description": "Two material trits as table entries with fixed host mapping from conflict case to cell.",
            "representable_pair_ops": 9,
            "represents_all_27_pair_ops": False,
            "represents_triple_writer_case": "no entry",
            "legality_resource": "3^2=9 fillings; three unordered pair cases cannot be assigned injectively to two cells; at most 9 laws under fixed case->cell map, fewer than 27.",
            "counterexample": "Pigeonhole: 3 pair cases into 2 cells forces two cases to share a result, so 18 of 27 pair laws are unreachable; misses observed distinct pair ops already 6.",
        },
        {
            "id": "ALT-3-three-cell-pair-table",
            "cells_per_conflict_context": 3,
            "description": "Three material trits indexed bijectively by the three unordered binary distinct-value sets, conditional on direct ordinary ternary lookup.",
            "representable_pair_ops": 27,
            "represents_all_27_pair_ops": True,
            "represents_three_distinct_value_case": "no fourth entry; requires fallback, constrained derived result, fixed result, or rejection for {0,1,2}",
            "legality_resource": "3^3=27 fillings cover 27 restricted commutative idempotent pair laws; table cost/read 3 cells plus 2*|V|; 92 material fields per slot has remainder 2 modulo 3 (implementation inconvenience, not scientific impossibility); 48 wide-content cells divide by 3 but align differently from 4-window layout.",
            "counterexample": "Three distinct proposed values {0,1,2} have no fourth entry; without an added rule/fallback the table is not closed over all legal distinct-value sets. Three writers proposing only two distinct values do not require the triple entry; no three-distinct-value case was observed in the 7 table archives, which does not prove it cannot occur.",
        },
        {
            "id": "ALT-4-four-cell-aligned-window-table-current-UB1-UH2",
            "cells_per_conflict_context": 4,
            "description": "Current UB1/UH2 law: aligned four-cell material window per field; index map {0,1}->0,{0,2}->1,{1,2}->2,{0,1,2}->3; ordinary material table.",
            "representable_pair_ops": 27,
            "pair_plus_independent_triple_tables": 81,
            "represents_all_27_pair_ops": True,
            "represents_independent_arbitrary_triple_output_case": True,
            "legality_resource": "3^4=81 legal ternary table fillings under independent arbitrary triple output; composition cost 4 + 2*|V| (8 for pair, 10 for triple); 92=23*4 per slot exactly (implementation convenience, not necessity), 276 material cells total on ordinary state carrier; HOLE result rejects whole writer.",
            "counterexample_or_limit": "Host holds fixed index map; aligned grouping couples four adjacent material fields, so ordinary writes and wide-character input to any cell in a window change that window's table. Actual widechar runs had zero composition commits, so coupling is a mathematical consequence, not an observed composition outcome change.",
        },
        {
            "id": "ALT-5-per-field-independent-table",
            "cells_per_conflict_context": "3 or 4 per field",
            "description": "Independent table per material field rather than one table shared by four aligned fields.",
            "representable_pair_ops": 27,
            "represents_all_27_pair_ops": True,
            "represents_triple_writer_case": True,
            "legality_resource": "Requires 3*92=276 to 4*92=368 dedicated table cells per slot (up to 1104 across 3 slots), increasing capacity/read cost; no predetermined cell count is assumed, but cost and legality must include every dedicated cell.",
            "counterexample_or_limit": "Removes neighbor coupling but enlarges material state and resource; cannot silently reuse existing 92 cells as both content and independent per-field tables.",
        },
        {
            "id": "ALT-6-single-global-table",
            "cells_per_conflict_context": 3,
            "description": "One shared 3-cell table for all conflicts in all fields/slots.",
            "representable_pair_ops": 27,
            "represents_all_27_pair_ops": True,
            "represents_triple_writer_case": "no entry unless 4 cells",
            "legality_resource": "Smallest field-independent table state; every conflict reads same table; wide input to slot0 may corrupt shared table if placed in content region.",
            "counterexample_or_limit": "Two conflicts in the same snapshot cannot use different field-local tables; actual archive does not record simultaneous conflicting fields requiring different tables, so not refuted by events, but loses context locality and triple coverage at 3 cells.",
        },
        {
            "id": "ALT-7-general-partial-assignment-context-revision",
            "cells_per_conflict_context": "unbounded finite positions; ≥3 or 4 for arbitrary ternary pair/triple tables",
            "description": "Finite partial-assignment revision algebra: positions store rules/conditions/contributions/history in one carrier; same-position conflicts resolved by ordinary material context.",
            "representable_pair_ops": 27,
            "represents_all_27_pair_ops": True,
            "represents_triple_writer_case": "context-dependent, requires enough finite positions to encode cases",
            "legality_resource": "Must declare finite position bound, alphabet, context read set and charge all reads/writes/conflict resolution; no arbitrary nested or host solver; current 4-window table is one finite encoding, not a privileged axiom.",
            "counterexample_or_limit": "Too unconstrained unless finite capacity/resource and functional-identity rules are fixed; cannot claim common Phi or history compression without total-behavior proof.",
        },
    ]

    # Historical state vs functional identity from normalization counterfactual.
    norm = json.loads((ROOT / ARCHIVES["normalization_counterfactual"]).read_text(encoding="utf-8"))
    processing_fields = ["offered", "committed_count", "relation_changes",
                         "composed_committed", "charged_cost", "credit_after", "status"]
    hist = {}
    for seed, v in norm["seeds"].items():
        po, pn = v["static_next_prediction_orig"], v["static_next_prediction_norm"]
        retained = [tuple(x) for x in v["retained_coords"]]
        proc_diff = [f for f in processing_fields if po.get(f) != pn.get(f)]
        full_diff = [f for f in po if po.get(f) != pn.get(f)]
        covered_windows = sorted({(a, (f - M) // 4) for a, f in retained if M <= f < BORN})
        potential_target_fields = sorted({(a, M + 4 * w + off) for a, w in covered_windows for off in range(4)
                                          if M <= M + 4 * w + off < BORN})
        # Each retained coordinate is inside an aligned 4-cell window; any future
        # material write to any of that window's four fields makes the coord an
        # effective read under the current UB1/UH2 rule (reachability OPEN).
        hist[seed] = {
            "retained_coordinate_count": len(retained),
            "retained_coords_in_material_domain_9_to_100": all(M <= f < BORN for _, f in retained),
            "retained_coords_aligned_windows": [list(x) for x in covered_windows],
            "retained_coords_aligned_window_count": len(covered_windows),
            "potential_material_target_fields_in_those_windows": [list(x) for x in potential_target_fields],
            "potential_material_target_field_count": len(potential_target_fields),
            "potential_future_effective_read_note": "If any future offered relation writes a material target in the same aligned window, UB1/UH2 effective reads include the retained coordinate; actual reachability and resulting delta/processing change are OPEN and were not executed.",
            "normalized_entries_count": v["normalized_entries_count"],
            "processing_projection_diff_fields": proc_diff,
            "processing_projection_equal": len(proc_diff) == 0,
            "full_archived_prediction_summary_diff_fields": full_diff,
            "full_archived_prediction_summary_equal": len(full_diff) == 0,
            "historical_state_differs": not v["static_next_prediction_equal"],
            "functional_identity_proven": False,
            "functional_identity_boundary": ("full-state/future-behavior equivalence is not established by one prepared preview; retained material coordinates can lie in aligned windows of future material targets, so no set compression/erasure is justified without a total-behavior argument"),
        }

    result = {
        "schema": "u1r-uh2-minimal-cell-combination-alternatives-v2-aud441-444",
        "zero_machine_transitions": True,
        "sources": archives,
        "state_constants": {
            "M": M, "BORN": BORN, "C": C, "GRANT": GRANT,
            "material_fields": "9..100 inclusive (92 per slot; 276 across 3 slots)",
            "birth_field_101_is_material": False,
            "aligned_4cell_windows_per_slot": len(material_fields) // 4,
            "material_fields_divisible_by_4": len(material_fields) % 4 == 0,
            "material_fields_divisible_by_3": len(material_fields) % 3 == 0,
            "total_material_cells_3_slots": C * len(material_fields),
        },
        "ternary_operation_enumeration": counts,
        "observed_composition_cost_records": {
            "records": composition_cost_records,
            "composition_commit_call_count": len(composition_cost_records),
            "composition_event_count": len(observed),
            "total_composition_cost_requested": sum(r["composition_cost_requested"] or 0 for r in composition_cost_records),
            "total_composition_cost_charged": sum(r["composition_cost_charged"] or 0 for r in composition_cost_records),
            "all_conflicts_distinct_value_set_size2": all(all(x == 2 for x in r["conflict_value_set_sizes"]) for r in composition_cost_records),
            "three_distinct_value_set_observed": any(any(x == 3 for x in r["conflict_value_set_sizes"]) for r in composition_cost_records),
            "three_distinct_value_set_absence_is_not_absence_of_three_writers": True,
            "triple_table_entry_index3_used_count": sum(1 for o in observed if o["table_index_used"] == 3),
            "cb1_four_composition_commits_outside_this_table_specific_count": True,
            "note": "All 7 archived table_word composition commits have conflict distinct-proposed-value sets of size 2 with charged cost 8 (4+2*2) and use indices 0..2. Conflict value-set size is not writer count: three writers can propose two distinct values. No three-distinct-value case was observed, which does not prove no three writers occurred. CB1's 4 composition commits lack table_word and are outside this table-specific count. Index 3 / three-distinct-value case is untested in these table archives.",
        },
        "observed_archived_tables": {
            "count": len(observed),
            "entries": observed,
            "distinct_pair_ops": [list(x) for x in distinct_ops],
            "distinct_pair_op_count": len(distinct_ops),
            "associative_observed_count": sum(o["associative"] for o in observed),
            "nonassociative_observed_count": sum(not o["associative"] for o in observed),
            "novel_observed_count": sum(o["novel"] for o in observed),
            "fixed_scalar_law_witness": fixed_scalar_witness,
            "observed_min_cells_witness": observed_min_cells,
        },
        "widechar_table_coupling": {
            "static_single_token_content_law": wc,
            "actual_widechar_material_deltas": wc_actual,
            "note": "Wide-character input changes slot0 ordinary material cells that are also aligned table cells; actual widechar runs had zero composition commits, so no composition outcome change was observed.",
        },
        "alternatives": alternatives,
        "historical_state_vs_functional_identity": hist,
        "counterexamples_and_boundaries": [
            "No fixed state-independent scalar ternary law fits all observed archive tables: same conflict {0,1} yields result 1 and result 2 in different archived states.",
            "Associativity cannot be imposed as a universal constraint on the observed combination tables: 0/7 observed archived table ops are associative, although 9/27 commutative idempotent pair ops are.",
            "1-cell and 2-cell tables cannot represent all 27 restricted commutative idempotent pair laws under fixed per-case cell addressing; 3-cell tables cover those 27 pair laws but not a three-distinct-value conflict without an added rule/fallback; 92 not divisible by 3 is implementation inconvenience, not scientific necessity.",
            "All 7 archived table compositions have distinct-proposed-value sets of size 2 with charged cost 8 and use table indices 0..2; value-set size is not writer count (three writers can propose two values). Absence of a three-distinct-value case does not prove no three writers; the {0,1,2} entry/index 3 is untested, so evidence cannot decide that case. Four cells conditional on independent arbitrary triple output, not closure alone.",
            "The current 4-cell aligned window is sufficient and combinatorially closed (81 pair+triple ternary tables) with exact 92-cell tiling, but its fixed host index map and neighbor coupling are engineering choices, not proved necessities; wide input and ordinary writes can modify table cells.",
            "Alternative per-field or global tables trade resource/context locality differently; none is selected as necessary without a new preregistered experiment and independent admission.",
            "Historical state differences after normalization are real in archived bookkeeping but functional identity is not disproved or proven by a single prepared preview; no history compression is justified without total-behavior equivalence.",
        ],
        "construction_implications_if_later_authorized": [
            "Preserve single U1-R package versioning and frozen bases; do not preinstall separate host mechanisms or formula selectors; 27-law enumeration is restricted to commutative idempotent binary ternary laws, not all binary laws.",
            "Declare finite cell/position counts, alphabet/HOLE legality, aligned or per-field addressing, and charge all reads/writes/conflict costs; do not leave dedicated table cells uncounted.",
            "If wide-character input is in scope, state explicitly whether input may modify table cells and measure actual consequences; same content carrier is not proof of one unified law.",
            "Keep rules, conditions, contributions, products and historical residuals in one declared carrier where possible; distinguish historical state from functional identity and require a total-behavior argument before compression.",
            "Any new candidate/experiment requires new preregistration, independent D admission and explicit user authorization; no new budget is authorized by this zero-transition analysis.",
        ],
        "boundaries": [
            "Zero machine transitions; read-only mathematical and archived-evidence comparison.",
            "Does not prove common Phi, natural formation, recursive accumulation, stages 9b/10, or a privileged minimal cell count.",
            "No new candidate, no new budget, no old replay, no frozen changes.",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({
        "out": str(OUT), "sha256": sha(OUT),
        "state_constants": result["state_constants"],
        "ternary_operation_enumeration": counts,
        "observed": {"count": len(observed), "distinct": len(distinct_ops),
                     "assoc": result["observed_archived_tables"]["associative_observed_count"],
                     "fixed_scalar_possible": fixed_scalar_witness["fixed_state_independent_scalar_law_possible"]},
        "widechar_windows": {k: (v["aligned_window_count"], v["total_4cell_windows_in_slot"]) for k, v in wc.items()},
        "history": {k: {"processing_equal": v["processing_projection_equal"],
                        "full_summary_equal": v["full_archived_prediction_summary_equal"],
                        "material": v["retained_coords_in_material_domain_9_to_100"]} for k, v in hist.items()},
    }, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
