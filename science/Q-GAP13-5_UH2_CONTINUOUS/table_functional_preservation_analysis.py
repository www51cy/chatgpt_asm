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
                    tw = [int(x) for x in cc["table_word"]]
                    archived.append({
                        "archive": name, "event": ev_name, "field": cc["field"],
                        "values": cc["values"], "table_word": tw,
                        "all_ternary": all(v in (0, 1, 2) for v in tw),
                        "outcomes": outcomes(tw),
                        "multi_invariant": multi_invariant(tw),
                        "all_invariant": all_invariant(tw),
                    })
    assert len(archived) == 7 and all(a["all_ternary"] for a in archived)
    archived_counts = {
        "count": len(archived),
        "all_ternary": sum(a["all_ternary"] for a in archived),
        "multi_invariant": sum(a["multi_invariant"] for a in archived),
        "all_invariant": sum(a["all_invariant"] for a in archived),
    }

    ws = json.loads((ROOT / WIDE_SYNTH).read_text(encoding="utf-8"))
    wide_static = {tok: {"changed_cells": len(info["changed_positions"]),
                         "is_identity": info["is_identity"]}
                   for tok, info in ws["single_token_maps"].items()}

    result = {
        "schema": "u1r-uh2-table-functional-preservation-analysis-v1",
        "zero_machine_transitions": True,
        "sources": {k: {"path": v, "sha256": sha(ROOT / v)} for k, v in ARCHIVES.items()},
        "abstract_81_legal_ternary_tables": {
            "count": len(tables),
            "multi_value_subset_invariant_tables": [list(w) for w in multi_inv],
            "multi_value_invariant_count": len(multi_inv),
            "all_outcomes_invariant_count": len(all_inv),
            "note": "Multi-value invariant tables are exactly the 3 constant tables (all0/all1/all2); singleton writes bypass table and can differ. No table is invariant when singletons are included.",
        },
        "examples": {"history_change_table": example_hist, "constant_table_singleton_bypass": example_const},
        "archived_table_words": {"counts": archived_counts, "entries": archived},
        "wider_input_coupling": {"static_token_maps": wide_static,
                                 "note": "Wide-character input changes slot0 material cells including possible table windows; actual widechar composition commits were 0, so table modification by input is static coupling not observed conflict outcome."},
        "distinctions": {
            "legality": "Native legal pre_rel theorem restricts distinct-value material conflict tables to S2/3 ternary material; all 81 legal ternary tables satisfy legality, abstract HOLE words excluded.",
            "output_invariance": "Multi-value subsets invariant only 3/81 constant tables; including singleton bypass 0/81; archived 7 tables multi-invariant count 0.",
            "functional_identity": "Output equality/invariance alone is not functional identity; requires read/activation/consumption in next processing and remains OPEN.",
            "reachability": "Abstract 81/192 enumeration is not native reachability/frequency; actual archived 7 tables all ternary; table content can be modified by ordinary content writes and wide input; no claim all tables reachable or stable.",
        },
        "conclusions": [
            "Legal ternary table validity does not imply functional preservation: writer removal can change output, and singletons bypass the table even for constant tables.",
            "Actual archived tables are all ternary and none is multi-value subset invariant; content formation can change table entries.",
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
