#!/usr/bin/env python3
"""Zero-transition dependency-closure audit for content-dependent combination
context alternatives (C0/C1/C2) under UH2 reads/activation/clear/resource rules.

No machine step is executed. A bounded preview-only scan of archived seed
snapshots with alternative tape tokens measures whether a material conflict
with field-window != parity-window appears in this fixed zero-transition grid.
"""
import hashlib
import importlib.util
import json
import pathlib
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
    # Recompute archive fit facts from committed context JSON entries.
    c0 = ctx["alternatives"]["C0_fixed_field_aligned_window"]["status_on_archive"]
    c1 = ctx["alternatives"]["C1_three_cell_content_address"]["status_on_archive"]
    c2 = ctx["alternatives"]["C2_conflict_value_parity_window"]["status_on_archive"]
    assert c0["table_word_matches"] == 7 and c0["result_matches"] == 7
    assert c2["table_word_matches"] == 7 and c2["result_matches"] == 7
    assert c2["same_as_C0_window_count"] == 7
    assert c1["triples_matching_all_7_results"] == 0 and c1["triples_matching_all_7_table_words"] == 0
    assert c1["max_result_matches_any_triple"] == 6

    # Bounded preview-only grid on archived UB1/UH2 seed pre-states.
    HERE = ROOT / "artifacts/U1_R_UNIFIED/unified_history_v2"
    basec = loadmod("uh2c_closure_preview", HERE / "construct_candidate.py")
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
    grid = {"seeds": 0, "tokens": len(tokens), "previews": 0,
            "previews_with_composition_commits": 0,
            "composition_commits_in_previews": 0,
            "mismatches_field_window_vs_parity": 0,
            "examples": [], "scope": "archived prereg seed states x 11 tape tokens, one prepared preview only; zero machine transitions"}
    for pre_rel in seed_preregs:
        pr = json.loads((ROOT / pre_rel).read_text(encoding="utf-8"))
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
                p = basec.preview(st, tr, ub, clr, "unified", rows, hist, tick, tape, cursor, credit, "candidate")
                grid["previews"] += 1
                ccs = p.get("composed_committed", []) or []
                if ccs:
                    grid["previews_with_composition_commits"] += 1
                for cc in ccs:
                    grid["composition_commits_in_previews"] += 1
                    if "table_word" not in cc:
                        continue
                    a, f = cc["field"]
                    vals = tuple(sorted(cc["values"]))
                    idx = idxmap[vals]
                    fw = (f - 9) // 4
                    cw = idx % 2
                    if fw != cw:
                        grid["mismatches_field_window_vs_parity"] += 1
                        if len(grid["examples"]) < 10:
                            grid["examples"].append({"prereg": pre_rel, "seed": sid, "token": tn,
                                                     "field": [a, f], "values": list(vals),
                                                     "field_window": fw, "parity_window": cw})
    assert grid["previews"] == 110 and grid["mismatches_field_window_vs_parity"] == 0

    closure = {
        "C0_fixed_target_window": {
            "table_cells_read": "target aligned four-cell window",
            "dependency_declared_before_eligibility": True,
            "included_in_uh2_effective_reads": True,
            "activation_clear_cost_consistent": True,
            "native_archive_fit": "7/7 table words and results",
            "note": "C0 table cells are exactly the target window added to effective reads for every material write target; closure holds by current UH2 definition.",
        },
        "C1_three_cell_content_address": {
            "table_cells_read": "3 selector cells (pre-relation base content) + selected aligned four-cell window",
            "dependency_declared_before_eligibility": True,
            "included_in_uh2_effective_reads_required": True,
            "activation_clear_cost_consistent_if_declared": True,
            "required_changes": "effective reads must add selector and selected window cells; test independent writes/clear/cost; selector content is base X, independent of eligibility, so no circular selection.",
            "native_archive_fit": "0/7 table words and results (exhaustive same-slot base-3 mod23 triples); max6/7 results",
            "cost_effect": "up to 3 selector + 4 window extra read keys per material write relation; compare cost/clear/activation can change; untested native and not archive-fitting.",
        },
        "C2_conflict_value_parity_window_lookup_only": {
            "table_cells_read": "selected parity window post-eligibility",
            "dependency_declared_before_eligibility": False,
            "included_in_uh2_effective_reads_when_windows_differ": False,
            "activation_clear_cost_consistent": False,
            "obstruction": "When parity window != target aligned window, four parity-window cells can affect result without being in effective reads, activation, clear or compare cost: hidden dependencies and uncharged/un-cleared reads.",
            "archived_scene": "In all 7 archived commits parity window equals target window, so hidden dependency is masked; no archive evidence for closure.",
        },
        "C2_conflict_value_parity_window_with_pre_eligibility_closure": {
            "table_cells_read": "parity window included in effective reads before eligibility",
            "dependency_declared_before_eligibility": False,
            "activation_clear_cost_consistent": "only under an extra declared resolution rule",
            "obstruction": (
                "Selection depends on conflict value set V of eligible participants, but eligibility depends on effective reads containing the selected window. "
                "Formal dependency cycle: target field f=10 (target window0), two offered writers proposing {0,2} (index1 -> parity window1); if prepared delta hits a parity-window cell (e.g., field13) and no native/target-window delta exists, then excluding parity reads yields no eligible conflict (empty), while including parity reads makes both eligible and selects parity window1 -> self-consistent. Both outcomes are possible under the same selection description: non-unique fixed point."
            ),
            "pre_eligibility_offer_set_alternative": (
                "Selecting window from all offered writer values V_offer is deterministic before eligibility, but V_offer may differ from eligible V (e.g., V_offer={0,1,2} index3 -> window1; eligible {0,1} index0 -> original C2 window0). "
                "Window/entry semantics then change and need a newly declared law, not retrospective fit to C2."
            ),
            "resource_effect_if_closed": "Adding selected window (up to 4 new keys per material write relation when different from target/native reads) changes compare cost (1+len(effective reads)), activation and clear; archived cost 8 cannot be assumed; exact budget/legal closure untested.",
        },
    }

    result = {
        "schema": "u1r-uh2-content-context-dependency-closure-v1",
        "zero_machine_transitions": True,
        "sources": {
            "context_json": {"path": str(CONTEXT_JSON.relative_to(ROOT)), "sha256": sha(CONTEXT_JSON)},
            "context_script": {"path": str(CONTEXT_SCRIPT.relative_to(ROOT)), "sha256": sha(CONTEXT_SCRIPT)},
        },
        "archive_check": {"C0": [c0["table_word_matches"], c0["result_matches"]],
                          "C1_perfect": [c1["triples_matching_all_7_results"], c1["triples_matching_all_7_table_words"]],
                          "C1_max_result_matches": c1["max_result_matches_any_triple"],
                          "C2": [c2["table_word_matches"], c2["result_matches"]],
                          "C2_same_as_C0_window": c2["same_as_C0_window_count"]},
        "preview_discriminating_witness_grid": grid,
        "dependency_closure": closure,
        "conclusions": [
            "C0 is the only compared alternative whose table dependencies are already included in UH2 effective reads/activation/clear/cost and whose archive fit is 7/7.",
            "C1 can be made dependency-closed because selector content is available pre-eligibility, but it fails all 7 archived fits and increases reads/cost; untested native.",
            "C2 parity lookup is a retrospective 7/7 fit with fixed host selector; lookup-only breaks dependency closure in differing-window scenes, while adding window reads creates eligibility/selection circularity or requires a new pre-eligibility law with changed semantics.",
            "No discriminating conflict with field-window != parity-window appears in the bounded 110-preview archive-seed/token grid; this is bounded absence, not native reachability proof.",
            "No candidate promotion, no forced positive, no new budget/run/replay/frozen change; common Phi, 9b/10 remain OPEN/unpassed.",
        ],
        "boundaries": [
            "Zero machine transitions; preview (prepare+composition) only on archived seed snapshots with token substitutions; not counted as actual calls or natural history.",
            "Formal circularity example is a dependency-schema counterexample, not a demonstrated native reachable/eligible machine scene.",
            "Different window addresses alone do not guarantee different results; requires differing selected values and native reachable eligible conflict, absent from archives and grid.",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({"out": str(OUT), "sha256": sha(OUT),
                      "archive": result["archive_check"],
                      "grid": grid,
                      "conclusions": result["conclusions"][:4]}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
