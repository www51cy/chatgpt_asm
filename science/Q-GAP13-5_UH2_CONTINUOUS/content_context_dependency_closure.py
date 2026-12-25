#!/usr/bin/env python3
"""Zero-transition dependency-closure audit for content-dependent combination
context alternatives (C0/C1/C2) under UH2 reads/activation/clear/resource rules.

No machine step is executed. Includes:
  * corrected closure wording (native reads may already cover some selected cells;
    up to four selected dependency cells can be absent, not all four universally);
  * abstract three-writer nonmonotone counterexample (no fixed point, cycle 3<->7);
  * bounded preview-only 110-preview grid with per-preview ledger and dependency
    hashes (UH2 preview used even for UB1 prereg seeds; not C2 execution).
"""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "content_context_dependency_closure.json"
CONTEXT_JSON = Path(__file__).resolve().parent / "ordinary_content_context_alternatives.json"
CONTEXT_SCRIPT = Path(__file__).resolve().parent / "ordinary_content_context_alternatives.py"

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def loadmod(n, p):
    spec = importlib.util.spec_from_file_location(n, p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

def main():
    ctx = json.loads(CONTEXT_JSON.read_text(encoding="utf-8"))
    c0 = ctx["alternatives"]["C0_fixed_field_aligned_window"]["status_on_archive"]
    c1 = ctx["alternatives"]["C1_three_cell_content_address"]["status_on_archive"]
    c2 = ctx["alternatives"]["C2_conflict_value_parity_window"]["status_on_archive"]
    assert c0["table_word_matches"] == 7 and c0["result_matches"] == 7
    assert c2["table_word_matches"] == 7 and c2["result_matches"] == 7
    assert c2["same_as_C0_window_count"] == 7
    assert c1["triples_matching_all_7_results"] == 0 and c1["triples_matching_all_7_table_words"] == 0
    assert c1["max_result_matches_any_triple"] == 6

    # Abstract three-writer nonmonotone fixed-point counterexample.
    # Writers: i=0 value0, i=1 value1 (both independently eligible by native
    # delta); i=2 value2 has no native/target-window delta, only a delta in
    # window0. Convention: no conflict (fewer than two distinct eligible
    # values) adds no extra read/window. For eligible distinct value set V,
    # parity window = TABLE_INDEX[V] % 2; window0 activates writer2, window1
    # does not.
    TABLE_INDEX = {(0, 1): 0, (0, 2): 1, (1, 2): 2, (0, 1, 2): 3}
    values = (0, 1, 2)
    def next_mask(mask):
        # Eligibility mask -> recomputed eligibility mask.
        # Writers 0,1 are independently eligible; writer2 eligibility is
        # recomputed from the window selected by the current eligible value set.
        elig_vals = [values[i] for i in range(3) if mask & (1 << i)]
        vset = tuple(sorted(set(elig_vals)))
        if len(vset) < 2:
            w2 = False
        else:
            win = TABLE_INDEX[vset] % 2
            w2 = (win == 0)
        return 0b011 | (0b100 if w2 else 0)
    all_masks = {}
    for m in range(8):
        all_masks[m] = next_mask(m)
    fixed = [m for m in range(8) if next_mask(m) == m]
    orbit3 = []
    cur = 3
    for _ in range(6):
        orbit3.append(cur)
        cur = next_mask(cur)
    orbit7 = []
    cur = 7
    for _ in range(6):
        orbit7.append(cur)
        cur = next_mask(cur)
    assert fixed == [] and orbit3[:4] == [3, 7, 3, 7] and orbit7[:4] == [7, 3, 7, 3]

    # Bounded preview-only grid on archived UB1/UH2 seed pre-states.
    HERE = ROOT / "artifacts/U1_R_UNIFIED/unified_history_v2"
    helper = HERE / "construct_candidate.py"
    basec = loadmod("uh2c_closure_preview", helper)
    sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
    from u1r import state as st, transition as tr, unified_basis_v1 as ub, combination_v1 as clr
    tokens = {"ABSENT": st.ABSENT, "A": ord("A"), "B": ord("B"), "0": ord("0"),
              "1": ord("1"), "2": ord("2"), "x": ord("x"), "明": ord("明"),
              "中": ord("中"), "Ω": ord("Ω"), "😀": ord("😀")}
    idxmap = {(0, 1): 0, (0, 2): 1, (1, 2): 2, (0, 1, 2): 3}
    seed_preregs = [
        "artifacts/U1_R_UNIFIED/unified_basis_v1/candidate_prereg.json",
        "artifacts/U1_R_UNIFIED/unified_history_v2/candidate_prereg.json",
    ]
    dep_files = [
        "bases/U1-R/src/u1r/state.py",
        "bases/U1-R/src/u1r/transition.py",
        "bases/U1-R/src/u1r/relations.py",
        "bases/U1-R/src/u1r/physics.py",
        "bases/U1-R/src/u1r/unified_basis_v1.py",
        "bases/U1-R/src/u1r/combination_v1.py",
        "bases/U1-R/src/u1r/unified_history_v2.py",
        "bases/U1-R/src/u1r/observe.py",
        "bases/U1-R/src/u1r/resources.py",
        "artifacts/U1_R_UNIFIED/unified_history_v2/construct_candidate.py",
    ] + seed_preregs
    dependency_hashes = {f: sha(ROOT / f) for f in dep_files}
    grid = {"seeds": 0, "tokens": len(tokens), "previews": 0,
            "previews_with_composition_commits": 0,
            "composition_commits_in_previews": 0,
            "table_word_commits_in_previews": 0,
            "tableless_composition_commits_in_previews": 0,
            "preview_envelope_errors": 0,
            "mismatches_field_window_vs_parity": 0,
            "examples": [], "ledger": [],
            "scope": ("archived UB1+UH2 prereg seed states x 11 tape tokens, one prepared preview only; "
                      "UH2 preview helper used for all seeds including UB1 prereg seeds; not UB1 candidate semantics, "
                      "not C2 execution, not all offers/conflicts, zero actual machine transitions")}
    for pre_rel in seed_preregs:
        pr = json.loads((ROOT / pre_rel).read_text(encoding="utf-8"))
        group = "ub1_prereg_seeds" if "unified_basis" in pre_rel else "uh2_prereg_seeds"
        for sid, seed in pr["seeds"].items():
            grid["seeds"] += 1
            rows = [[int(x) for x in r] for r in seed["rows"]]
            hist = [[int(x) for x in r] for r in seed["history_rows"]]
            tick, cursor, credit = int(seed["tick"]), int(seed["cursor"]), int(seed["credit"])
            tape0 = [int(x) for x in seed["tape"]]
            for tn, tok in tokens.items():
                tape = list(tape0)
                if cursor < len(tape):
                    tape[cursor] = tok
                else:
                    tape.append(tok)
                rec = {"group": group, "seed": sid, "token": tn,
                       "status": None, "composition_commits": 0, "table_word_commits": 0,
                       "tableless_commits": 0, "mismatch": 0, "error": None}
                try:
                    p = basec.preview(st, tr, ub, clr, "unified", rows, hist, tick, tape, cursor, credit, "candidate")
                except Exception as exc:
                    grid["preview_envelope_errors"] += 1
                    rec["error"] = f"{type(exc).__name__}: {exc}"
                    grid["previews"] += 1
                    grid["ledger"].append(rec)
                    continue
                grid["previews"] += 1
                rec["status"] = p.get("status")
                ccs = p.get("composed_committed", []) or []
                if ccs:
                    grid["previews_with_composition_commits"] += 1
                rec["composition_commits"] = len(ccs)
                for cc in ccs:
                    grid["composition_commits_in_previews"] += 1
                    if "table_word" not in cc:
                        grid["tableless_composition_commits_in_previews"] += 1
                        rec["tableless_commits"] += 1
                        continue
                    grid["table_word_commits_in_previews"] += 1
                    rec["table_word_commits"] += 1
                    a, f = cc["field"]
                    vals = tuple(sorted(cc["values"]))
                    idx = idxmap[vals]
                    fw = (f - 9) // 4
                    cw = idx % 2
                    if fw != cw:
                        grid["mismatches_field_window_vs_parity"] += 1
                        rec["mismatch"] = 1
                        if len(grid["examples"]) < 10:
                            grid["examples"].append({"prereg": pre_rel, "seed": sid, "token": tn,
                                                     "field": [a, f], "values": list(vals),
                                                     "field_window": fw, "parity_window": cw})
                grid["ledger"].append(rec)
    assert grid["previews"] == 110 and grid["mismatches_field_window_vs_parity"] == 0
    assert grid["preview_envelope_errors"] == 0

    closure = {
        "C0_fixed_target_window": {
            "table_cells_read": "target aligned four-cell window",
            "dependency_declared_before_eligibility": True,
            "included_in_uh2_effective_reads": True,
            "activation_clear_compare_consistent_for_table_cells": True,
            "notes": ("C0 table cells are exactly the target window added to effective reads for every material write target; "
                      "the same effective reads feed activation, compare cost and committed clear. This is table-dependency closure only, "
                      "not full Q/legality/resource proof."),
            "native_archive_fit": "7/7 table words and results",
        },
        "C1_three_cell_content_address": {
            "table_cells_read": "3 selector cells (pre-relation base content) + selected aligned four-cell window",
            "dependency_declared_before_eligibility": True,
            "included_in_uh2_effective_reads_required": True,
            "activation_clear_compare_consistent_if_declared": True,
            "required_changes": "effective reads must add selector and selected window cells; selector content is base X, independent of eligibility, so no circular selection; history/cost changes must be tested.",
            "native_archive_fit": "zero perfect triples; best result match 6/7; table-word perfect matches 0",
            "cost_effect": "up to 3 selector + 4 window extra read keys per material write relation; compare cost/clear/activation can change; untested native and not archive-fitting.",
        },
        "C2_conflict_value_parity_window_lookup_only": {
            "table_cells_read": "selected parity window post-eligibility",
            "dependency_declared_before_eligibility": False,
            "included_in_uh2_effective_reads_when_windows_differ": False,
            "activation_clear_compare_consistent": False,
            "obstruction": ("When parity window != target aligned window, up to four selected cell dependencies can be absent from effective reads, "
                            "activation, clear and compare cost. Native relation reads may already cover some or all selected window cells in a given scene; "
                            "absence of all four is not universal and must be checked per scene."),
            "archived_scene": "In all 7 archived commits parity window equals target window, so any missing selected dependency is masked; no archive evidence for closure.",
        },
        "C2_conflict_value_parity_window_with_eligibility_dependent_reads": {
            "table_cells_read": "parity window included in effective reads before eligibility",
            "dependency_declared_before_eligibility": False,
            "activation_clear_compare_consistent": "not well-defined without extra total resolution",
            "three_writer_no_fixed_point_counterexample": {
                "schema": "abstract dependency schema, not native reachable scene",
                "assumptions": "target in fixed window2; three offered writers values 0,1,2; writers0/1 independently eligible by native delta; writer2 has no native/target-window delta, only window0 delta; no-conflict (fewer than two distinct eligible values) adds no extra window read; parity window=TABLE_INDEX[V]%2.",
                "transition_matrix_eligibility_mask_to_next_mask": {str(k): v for k, v in all_masks.items()},
                "fixed_point_masks": fixed,
                "cycle_from_3": orbit3,
                "cycle_from_7": orbit7,
                "result": "No fixed point; masks 3<->7 cycle. Least/greatest fixed-point selection alone cannot resolve this nonmonotone dependency.",
                "resolution_requirement": "Must specify a total deterministic pre-eligibility dependency rule (or other total resolution) and test semantics/resource; not silent selection.",
            },
            "pre_eligibility_offer_set_alternative": (
                "Selecting window from all offered writer values V_offer is deterministic before eligibility, but V_offer may differ from eligible V "
                "(e.g., V_offer={0,1,2} index3 -> window1; eligible {0,1} index0 -> window0). Window/entry semantics then change and need a newly declared law."
            ),
            "resource_effect_if_closed": "Adding selected window (up to 4 new keys per material write relation when not already covered by native/target reads) changes compare cost (1+len(effective_reads)), activation and clear; archived cost 8 cannot be assumed; exact budget/legal closure untested.",
        },
    }

    result = {
        "schema": "u1r-uh2-content-context-dependency-closure-v2-aud465-469",
        "zero_machine_transitions": True,
        "sources": {
            "context_json": {"path": str(CONTEXT_JSON.relative_to(ROOT)), "sha256": sha(CONTEXT_JSON)},
            "context_script": {"path": str(CONTEXT_SCRIPT.relative_to(ROOT)), "sha256": sha(CONTEXT_SCRIPT)},
            "dependency_hashes": dependency_hashes,
        },
        "archive_check": {"C0": [c0["table_word_matches"], c0["result_matches"]],
                          "C1_perfect": [c1["triples_matching_all_7_results"], c1["triples_matching_all_7_table_words"]],
                          "C1_max_result_matches": c1["max_result_matches_any_triple"],
                          "C2": [c2["table_word_matches"], c2["result_matches"]],
                          "C2_same_as_C0_window": c2["same_as_C0_window_count"]},
        "abstract_three_writer_counterexample": closure["C2_conflict_value_parity_window_with_eligibility_dependent_reads"]["three_writer_no_fixed_point_counterexample"],
        "preview_discriminating_witness_grid": grid,
        "dependency_closure": closure,
        "conclusions": [
            "C0 has table-cell dependencies in UH2 effective reads/activation/clear/compare and a 7/7 archive fit; this is not full Q/resource closure.",
            "C1 could be declared dependency-closed pre-eligibility, but zero same-slot base3-mod23 triples match all 7 archived results/table words; best result match 6/7; extra reads/cost change untested.",
            "C2 parity lookup is a fixed-host-selector retrospective 7/7 fit; lookup-only can omit up to four selected dependencies (native reads may cover some; not universally all), while eligibility-dependent read inclusion has an abstract three-writer no-fixed-point cycle 3<->7; pre-eligibility V_offer changes semantics.",
            "The 110-preview grid has a per-preview ledger and dependency hashes; it uses UH2 preview on both seed sets, first snapshot only, not C2 execution or all offers/conflicts, and finds no field-window!=parity-window conflict (bounded absence, not native reachability).",
            "No candidate promotion, no forced positive, no new budget/run/replay/frozen change; common Phi, 9b/10 remain OPEN/unpassed.",
        ],
        "boundaries": [
            "Zero machine transitions; preview helper (prepare+composition) only on archived seed snapshots with token substitutions; not actual calls or natural history.",
            "Abstract no-fixed-point counterexample is a dependency schema, not demonstrated native reachability/eligibility; assumptions stated.",
            "Different window addresses alone do not guarantee different results; requires differing selected values and native reachable eligible conflict.",
            "Preview helper may raise on raw envelope where real UH2 returns CREDIT_REJECT; this grid records errors (0 in tested grid) and does not exercise that path.",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({"out": str(OUT), "sha256": sha(OUT),
                      "abstract_fixed": fixed, "orbit3": orbit3[:4],
                      "grid_summary": {k: v for k, v in grid.items() if k not in ("ledger", "examples")},
                      "ledger_len": len(grid["ledger"])}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
