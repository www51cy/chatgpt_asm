#!/usr/bin/env python3
"""Zero-transition native comparison: how ordinary content can determine
combination context without a per-field fixed window.

Compares on actual archived pre_rel snapshots / table commits:
  C0 current fixed field-aligned four-cell window;
  C1 content-cell address (3 ordinary material cells, base-3 code mod 23);
  C2 conflict-value-indexed parity window (window = table_index % 2).
Exhaustively searches all ordered triples of material cells in the same slot
for C1. No machine step, import of runtime, candidate build or budget.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "ordinary_content_context_alternatives.json"
ARCHIVES = {
    "ub1_16": "artifacts/U1_R_UNIFIED/unified_basis_v1/validation_16_result.json",
    "uh2_fixed8": "artifacts/U1_R_UNIFIED/unified_history_v2/validation_8_result.json",
    "uh2_continuous8": "artifacts/U1_R_UNIFIED/unified_history_v2/continuous_validation_8_result.json",
    "widechar_synthesis": "science/Q-GAP13-5_UH2_CONTINUOUS/widechar_content_synthesis.json",
}
M = 9
WINDOW_COUNT = 23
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
    events = []
    expected = {"ub1_16": 5, "uh2_fixed8": 1, "uh2_continuous8": 1}
    seen = {}
    sources = {}
    for name, rel in ARCHIVES.items():
        p = ROOT / rel
        sources[name] = {"path": rel, "sha256": sha(p)}
        if name not in expected:
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        n = 0
        for ev_name, ev in d["events"].items():
            if not (isinstance(ev, dict) and "candidate" in ev and "legacy" in ev):
                raise AssertionError(f"missing paired arms {name}/{ev_name}")
            for c in as_list(ev["candidate"]):
                for cc in as_list(c.get("composed_conflicts_committed")):
                    if "table_word" not in cc:
                        raise AssertionError(f"missing table_word {name}/{ev_name}")
                    a, f = [int(x) for x in cc["field"]]
                    rows = c["pre_rel"]
                    if a != 0 or not (M <= f < 101):
                        raise AssertionError(f"unexpected field {a},{f}")
                    vals = tuple(sorted(int(v) for v in cc["values"]))
                    idx = TABLE_INDEX[vals]
                    tw = [int(v) for v in cc["table_word"]]
                    res = int(cc["result"])
                    row = [int(v) for v in rows[a][M:M + 92]]
                    events.append({"archive": name, "event": ev_name, "slot": a, "field": f,
                                   "values": list(vals), "index": idx, "table_word": tw,
                                   "result": res, "row": row})
                    n += 1
        seen[name] = n
    assert seen == expected and len(events) == 7

    # C0 fixed field-aligned window
    c0 = []
    for e in events:
        base = ((e["field"] - M) // 4) * 4
        win = e["row"][base:base + 4]
        c0.append({"event": e["event"], "window_base": base, "window": win,
                   "result": win[e["index"]],
                   "table_match": win == e["table_word"],
                   "result_match": win[e["index"]] == e["result"]})
    c0_summary = {"table_word_matches": sum(x["table_match"] for x in c0),
                  "result_matches": sum(x["result_match"] for x in c0), "entries": c0}

    # C2 conflict-value-indexed parity window: window = TABLE_INDEX[V] % 2
    c2 = []
    for e in events:
        widx = e["index"] % 2
        base = widx * 4
        win = e["row"][base:base + 4]
        c2.append({"event": e["event"], "index": e["index"], "selected_window_index": widx,
                   "window": win, "result": win[e["index"]],
                   "table_match": win == e["table_word"],
                   "result_match": win[e["index"]] == e["result"],
                   "same_as_fixed_field_window": base == ((e["field"] - M) // 4) * 4})
    c2_summary = {"table_word_matches": sum(x["table_match"] for x in c2),
                  "result_matches": sum(x["result_match"] for x in c2),
                  "same_as_C0_window_count": sum(x["same_as_fixed_field_window"] for x in c2),
                  "entries": c2}

    # C1 named content-cell addressing schemes
    def code3(row, pos):
        return (row[pos[0]] * 9 + row[pos[1]] * 3 + row[pos[2]]) % WINDOW_COUNT
    def addr5(cells):
        return sum(cells[i] * (3 ** i) for i in range(5)) % 92
    named = {
        "first3_cells": lambda e: code3(e["row"], (0, 1, 2)),
        "mid3_cells": lambda e: code3(e["row"], (45, 46, 47)),
        "last3_cells": lambda e: code3(e["row"], (89, 90, 91)),
        "native_addr5_material_first5": lambda e: addr5(e["row"][:5]) % WINDOW_COUNT,
    }
    named_res = {}
    for nm, fn in named.items():
        twm = rm = 0
        for e in events:
            base = (fn(e) % WINDOW_COUNT) * 4
            win = e["row"][base:base + 4]
            twm += (win == e["table_word"])
            rm += (win[e["index"]] == e["result"])
        named_res[nm] = {"table_word_matches": twm, "result_matches": rm}

    # Exhaustive ordered triples over the same slot's 92 material cells.
    result_ok = [[False] * WINDOW_COUNT for _ in events]
    table_ok = [[False] * WINDOW_COUNT for _ in events]
    for ei, e in enumerate(events):
        for s in range(WINDOW_COUNT):
            win = e["row"][4 * s:4 * s + 4]
            result_ok[ei][s] = win[e["index"]] == e["result"]
            table_ok[ei][s] = win == e["table_word"]
    assert not any(all(result_ok[i][s] for i in range(7)) for s in range(WINDOW_COUNT))
    assert not any(all(table_ok[i][s] for i in range(7)) for s in range(WINDOW_COUNT))
    cols = [[e["row"][i] for e in events] for i in range(92)]
    found_res = []  # store counts only; listing all would be huge if any
    found_tab = []
    max_res = 0
    for p0 in range(92):
        v0 = cols[p0]
        for p1 in range(92):
            v1 = cols[p1]
            for p2 in range(92):
                v2 = cols[p2]
                rr = tt = 0
                for i in range(7):
                    s = (v0[i] * 9 + v1[i] * 3 + v2[i]) % WINDOW_COUNT
                    rr += result_ok[i][s]
                    tt += table_ok[i][s]
                if rr > max_res:
                    max_res = rr
                if rr == 7:
                    found_res.append((p0, p1, p2))
                if tt == 7:
                    found_tab.append((p0, p1, p2))
    c1_summary = {
        "named_schemes": named_res,
        "ordered_triples_searched": 92 ** 3,
        "triples_matching_all_7_results": len(found_res),
        "triples_matching_all_7_table_words": len(found_tab),
        "max_result_matches_any_triple": max_res,
        "scope": "same slot material cells 0..91 (fields9..100), base-3 code mod23 selecting aligned four-cell window; exhaustive on these constraints only.",
    }

    # Effective footprint and wide-character overlap for C2.
    effective_rel_positions = sorted({(idx % 2) * 4 + idx for idx in range(4)})
    effective_fields = [M + p for p in effective_rel_positions]
    ws = json.loads((ROOT / ARCHIVES["widechar_synthesis"]).read_text(encoding="utf-8"))
    static_tokens = {}
    for tok, info in ws["single_token_maps"].items():
        changed_fields = {M + p for p in info["changed_positions"]}
        static_tokens[tok] = {
            "changed_slot0_material_fields": len(changed_fields),
            "changes_effective_C2_table_cells": [f for f in effective_fields if f in changed_fields],
            "effective_C2_table_cells_changed": sum(1 for f in effective_fields if f in changed_fields),
        }

    alternatives = {
        "C0_fixed_field_aligned_window": {
            "status_on_archive": c0_summary,
            "context_rule": "window base=4*((f-M)//4) for target material field f; per-field fixed.",
            "extra_state_cells": 0,
            "table_cells_possible_per_slot": 92,
            "read_cells_per_conflict": 4,
            "host_selector": "field-derived base and fixed TABLE_INDEX",
            "boundary": "Current UB1/UH2 law; reproduces all 7 archived table commits; wide input/ordinary writes to any window change its content.",
        },
        "C1_three_cell_content_address": {
            "status_on_archive": c1_summary,
            "context_rule": "read three ordinary material cells, base-3 code mod 23 selects aligned four-cell window independent of target field.",
            "extra_state_cells": 0,
            "extra_read_cells_per_conflict": 3,
            "read_cells_per_conflict": 7,
            "host_selector": "fixed base-3 address formula; no host per-case formula needed",
            "boundary": "Zero ordered triples in the same-slot base3-mod23 family match all 7 archived results or table words; best result match is 6/7 (not a claim every triple fails every event). Other slots/formulas not exhaustively searched.",
        },
        "C2_conflict_value_parity_window": {
            "status_on_archive": c2_summary,
            "context_rule": "window index = TABLE_INDEX[V] % 2; target field no longer selects table window; conflict distinct-value index selects window0/1, entry index unchanged.",
            "extra_state_cells": 0,
            "table_cells_possible_per_slot": 8,
            "effective_selected_cells_per_slot": 4,
            "effective_relative_positions": effective_rel_positions,
            "effective_fields_per_slot": effective_fields,
            "read_cells_per_conflict": 4,
            "host_selector": "fixed host parity mapping TABLE_INDEX[V]%2; explicitly a fixed host selector, not free ordinary-cell addressing",
            "widechar_static_effective_cell_overlap": static_tokens,
            "lookup_alternative_not_whole_machine": True,
            "four_effective_cells_vs_eight_window_read_cells": "effective selected entries 4/slot vs full two-window read cells 8/slot; original 92 material cells remain, so no storage saving",
            "no_cost_or_whole_state_equivalence_proof": True,
            "boundary": "Matches all 7 archived table words/results because archived conflict fields fall in windows0/1 consistent with parity; archives cannot distinguish C0/C2. Same conflict at a field whose fixed window differs, triple-value entry behavior, legality/HOLE, multi-conflict same snapshot, full read/activation/clear/cost closure and discriminating values must be preregistered/tested before acceptance.",
        },
    }

    result = {
        "schema": "u1r-uh2-ordinary-content-context-alternatives-v2-aud459-463",
        "zero_machine_transitions": True,
        "sources": sources,
        "archive_commits": {"count": len(events), "per_archive": seen,
                            "fields": [e["field"] for e in events],
                            "value_sets": [e["values"] for e in events]},
        "alternatives": alternatives,
        "inherited_witnesses": {
            "positive_7_table_commits": {
                "C0_table_result_matches": [7, 7],
                "C1_perfect_triple_match_counts": {"results": 0, "table_words": 0},
                "C1_max_result_matches_any_triple": 6,
                "C2_table_result_matches": [7, 7],
                "note": "C0/C2 7/7 are retrospective fits to seven archived commits, not validation of a new native law.",
            },
            "discriminating_native_scene_not_in_archive": "A pair {0,1} (index0 -> C2 window0) conflict at a material field whose fixed aligned window is not 0; C0 and C2 would read different tables. Archived fields are only 10(win0), 12(win0), 13(win1), all consistent with parity.",
            "negative_history_and_widechar": "C2 alters only the post-eligibility composition table lookup; history/activation rules unchanged. Actual widechar composition commits=0, so static overlap of 4 effective cells with input changes is a mathematical coupling, not observed functional use.",
        },
        "resource_legality": {
            "M": M, "material_fields": "9..100", "per_slot_windows": WINDOW_COUNT,
            "C0_reads": 4, "C1_reads_if_charged": 7, "C2_reads": 4,
            "C2_table_windows_used": 2, "C2_effective_cells_per_slot": 4,
            "C2_table_footprint_cells_total": 8 * 3,
            "note": "No new cost law is claimed; composition cost 8 recorded for archived pair conflicts is C0 native charge. Any C1/C2 implementation must preregister explicit reads/cost/rejection/legality; HOLE/nonternary table entries invalid.",
        },
        "boundaries": [
            "Zero machine transitions; reads committed archives and static frozen input law only.",
            "C0/C1/C2 are lookup alternatives, not whole-machine implementations; C2 is a retrospective seven-sample fit with fixed host selector, not endogenous addressing or a validated candidate.",
            "No common Phi, natural formation, recursive accumulation, candidate source/build, budget, replay or frozen change; new experiment requires prereg + independent D admission + user authorization.",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({
        "out": str(OUT), "sha256": sha(OUT),
        "C0": [c0_summary["table_word_matches"], c0_summary["result_matches"]],
        "C1_named": named_res,
        "C1_triples": {"found_res": len(found_res), "found_tab": len(found_tab), "max_res": max_res, "searched": 92 ** 3},
        "C2": [c2_summary["table_word_matches"], c2_summary["result_matches"], c2_summary["same_as_C0_window_count"]],
        "effective_fields": effective_fields,
        "static_tokens": {k: v["effective_C2_table_cells_changed"] for k, v in static_tokens.items()},
    }, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
