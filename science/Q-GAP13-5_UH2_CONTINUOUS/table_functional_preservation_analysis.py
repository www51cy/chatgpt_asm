#!/usr/bin/env python3
"""Zero-transition analysis of legal ternary table output invariance vs
functional identity/reachability, using abstract 81 tables and archived words.
Read-only archives; no machine step."""
import hashlib
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "table_functional_preservation_analysis.json"
ARCHIVES = {
    "ub1_16": "artifacts/U1_R_UNIFIED/unified_basis_v1/validation_16_result.json",
    "uh2_fixed8": "artifacts/U1_R_UNIFIED/unified_history_v2/validation_8_result.json",
    "uh2_continuous8": "artifacts/U1_R_UNIFIED/unified_history_v2/continuous_validation_8_result.json",
}
WIDE_SYNTH = "science/Q-GAP13-5_UH2_CONTINUOUS/widechar_content_synthesis.json"
TABLE_INDEX = {(0, 1): 0, (0, 2): 1, (1, 2): 2, (0, 1, 2): 3}
VAL = (0, 1, 2)

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def as_list(x):
    return [] if x is None else (x if isinstance(x, list) else [x])

def outcomes(word):
    out = {}
    for v in VAL:
        out[f"singleton_{v}"] = v  # singleton bypass: raw write value
    for k, idx in TABLE_INDEX.items():
        out["set_" + "".join(map(str, k))] = int(word[idx])
    return out

def multi_invariant(word):
    keys = ["set_" + "".join(map(str, k)) for k in TABLE_INDEX]
    return len({outcomes(word)[k] for k in keys}) == 1

def all_invariant(word):
    return len(set(outcomes(word).values())) == 1

def main():
    tables = list(itertools.product(VAL, repeat=4))
    assert len(tables) == 81
    multi_inv = [w for w in tables if multi_invariant(w)]
    all_inv = [w for w in tables if all_invariant(w)]
    assert len(multi_inv) == 3 and len(all_inv) == 0
    example_hist = {"word": [0, 1, 2, 2], "outcomes": outcomes([0, 1, 2, 2]),
                    "multi_invariant": multi_invariant([0, 1, 2, 2]),
                    "note": "triple subset result2; pair {0,1} result0; removing a writer changes output"}
    example_const = {"word": [2, 2, 2, 2], "outcomes": outcomes([2, 2, 2, 2]),
                     "multi_invariant": multi_invariant([2, 2, 2, 2]),
                     "all_invariant": all_invariant([2, 2, 2, 2]),
                     "note": "all multi-value subsets give2, but singleton bypass writes raw 0/1/2; multi-value invariance is not all-outcome invariance"}

    archived = []
    for name, rel in ARCHIVES.items():
        d = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        for ev_name, ev in d["events"].items():
            for c in as_list(ev.get("candidate")):
                for cc in as_list(c.get("composed_conflicts_committed")):
                    if "table_word" not in cc:
                        continue
                    a_idx, f_idx = [int(x) for x in cc["field"]]
                    bo = ((f_idx - 9) // 4) * 4
                    pre_word = [int(x) for x in c["pre_rel"][a_idx][9 + bo:9 + bo + 4]]
                    tw = [int(x) for x in cc["table_word"]]
                    vals = sorted(int(v) for v in cc["values"])
                    if len(vals) == 2:
                        tidx = TABLE_INDEX[tuple(vals)]
                    elif len(vals) == 3:
                        tidx = TABLE_INDEX[(0, 1, 2)]
                    else:
                        tidx = None
                    out_val = int(cc["result"])
                    preserving = [v for v in vals if v == out_val]
                    archived.append({
                        "archive": name, "event": ev_name, "field": cc["field"],
                        "values": vals, "table_word": tw,
                        "pre_rel_window_word": pre_word,
                        "pre_rel_window_matches_table_word": pre_word == tw,
                        "table_index": tidx,
                        "result": out_val,
                        "result_present_in_values": out_val in vals,
                        "preserving_singleton_values": preserving,
                        "preserving_singleton_count": len(preserving),
                        "all_ternary": all(v in (0, 1, 2) for v in tw),
                        "outcomes": outcomes(tw),
                        "multi_invariant": multi_invariant(tw),
                        "all_invariant": all_invariant(tw),
                    })
    assert len(archived) == 7 and all(a["all_ternary"] for a in archived)
    assert all(a["pre_rel_window_matches_table_word"] for a in archived)
    singleton_restrictions = sum(len(a["values"]) for a in archived)
    singleton_preserve = sum(a["preserving_singleton_count"] for a in archived)
    assert singleton_restrictions == 14 and singleton_preserve == 3
    archived_counts = {
        "count": len(archived),
        "all_ternary": sum(a["all_ternary"] for a in archived),
        "multi_invariant": sum(a["multi_invariant"] for a in archived),
        "all_invariant": sum(a["all_invariant"] for a in archived),
        "outputs_absent_from_values": sum(not a["result_present_in_values"] for a in archived),
        "exactly_one_preserving_singleton": sum(a["preserving_singleton_count"] == 1 for a in archived),
        "singleton_restrictions_total": singleton_restrictions,
        "singleton_restrictions_preserving": singleton_preserve,
        "singleton_restrictions_changing": singleton_restrictions - singleton_preserve,
        "note": "Singleton-value restrictions are not actual writer-removal interventions; multiplicity, eligibility, context, costs and other writes may change; emergent scalar results are not necessarily new functions.",
    }
    # Conditional theorem on singleton restrictions
    cond_singleton = {"pairs_tested": 0, "pair_outside_has_zero_preserving": 0,
                       "pair_inside_has_exactly_one": 0, "pair_both_preserving_cases": 0,
                       "triple_preserving_counts": []}
    for a, b in [(0, 1), (0, 2), (1, 2)]:
        for c in (0, 1, 2):
            cond_singleton["pairs_tested"] += 1
            pres = [v for v in (a, b) if v == c]
            if c not in (a, b):
                assert len(pres) == 0
                cond_singleton["pair_outside_has_zero_preserving"] += 1
            else:
                assert len(pres) == 1
                cond_singleton["pair_inside_has_exactly_one"] += 1
            if len(pres) == 2:
                cond_singleton["pair_both_preserving_cases"] += 1
    for c in (0, 1, 2):
        pres = [v for v in (0, 1, 2) if v == c]
        assert len(pres) == 1
        cond_singleton["triple_preserving_counts"].append(len(pres))
    assert cond_singleton["pairs_tested"] == 9 and cond_singleton["pair_both_preserving_cases"] == 0
    assert cond_singleton["triple_preserving_counts"] == [1, 1, 1]

    ws = json.loads((ROOT / WIDE_SYNTH).read_text(encoding="utf-8"))
    wide_static = {tok: {"changed_cells": len(info["changed_positions"]),
                         "is_identity": info["is_identity"]}
                   for tok, info in ws["single_token_maps"].items()}

    result = {
        "schema": "u1r-uh2-table-functional-preservation-analysis-v1",
        "zero_machine_transitions": True,
        "sources": {**{k: {"path": v, "sha256": sha(ROOT / v)} for k, v in ARCHIVES.items()},
                    "widechar_synthesis": {"path": WIDE_SYNTH, "sha256": sha(ROOT / WIDE_SYNTH)}},
        "abstract_81_legal_ternary_tables": {
            "count": len(tables),
            "multi_value_subset_invariant_tables": [list(w) for w in multi_inv],
            "multi_value_invariant_count": len(multi_inv),
            "all_outcomes_invariant_count": len(all_inv),
            "note": "Multi-value invariant tables are exactly the 3 constant tables (all0/all1/all2); singleton writes bypass table and can differ. No table is invariant when singletons are included.",
        },
        "examples": {"history_change_table": example_hist, "constant_table_singleton_bypass": example_const},
        "archived_table_words": {"counts": archived_counts, "entries": archived},
        "singleton_restriction_conditional_theorem": cond_singleton,
        "wider_input_coupling": {"static_token_maps": wide_static,
                                 "note": "Wide-character input changes slot0 material cells including possible table windows; actual widechar composition commits were 0, so table modification by input is static coupling not observed conflict outcome."},
        "distinctions": {
            "legality": "Native legal pre_rel theorem restricts distinct-value material conflict tables to S2/3 ternary material; all 81 legal ternary tables satisfy legality, abstract HOLE words excluded.",
            "output_invariance": "Multi-value subsets invariant only 3/81 constant tables; including singleton bypass 0/81; archived 7 tables multi-invariant count 0.",
            "functional_identity": "Output equality/invariance alone is not functional identity; functional identity need not require immediate next processing activation—conditional future availability may suffice under a defined behavior equivalence—but such equivalence remains OPEN here.",
            "reachability": "Abstract 81/192 enumeration is not native reachability/frequency; actual archived 7 tables all ternary; table content can be modified by ordinary content writes and wide input; no claim all tables reachable or stable.",
        },
        "conclusions": [
            "Legal ternary table validity does not imply functional preservation: writer removal can change output, and singletons bypass the table even for constant tables.",
            "Actual archived tables are all ternary and none is multi-value subset invariant; content formation can change table entries.",
            "Conditional theorem: for any distinct pair {a,b}, an output c outside the pair has zero preserving singleton restrictions, while c in the pair has exactly one; no table can preserve output under both singleton restrictions; for triple exactly one of three singleton values preserves any ternary output. Robust scalar preservation needs surviving-supply/organization constraints, not merely a better table; not a universal functional-preservation requirement.",
            "Study content formation/retention and wide input rather than preinstalling stable tables; no new run/grid/target mechanism.",
            "GAP13/U10/common Phi OPEN; 9b/10 not passed.",
        ],
        "boundaries": [
            "Zero machine transitions; read-only archive/table enumeration.",
            "Native legality proof conditional on legal pre_rel and derive; not full pre_rel preservation theorem.",
            "Output invariance is not functional identity; reachability not asserted for all abstract tables.",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({"out": str(OUT), "sha256": sha(OUT),
                      "multi_inv": [list(w) for w in multi_inv],
                      "archived_counts": archived_counts,
                      "examples": {"history": example_hist["outcomes"],
                                   "constant": example_const["outcomes"]}}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
