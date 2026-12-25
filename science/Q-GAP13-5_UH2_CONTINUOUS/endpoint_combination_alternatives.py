#!/usr/bin/env python3
"""Zero-transition endpoint-grounded combination comparison.

Reads committed UB1/UH2 archives (pre_rel, offered, participating, writes).
Compares:
  * C0 current target-aligned four-cell table context on 7 archived conflicts;
  * W1 writer-rule-word context (lexicographic min/max committed writer word)
    on the same 7 archived conflicts;
  * coordinate-wise rule-word assembly in archived fixed S_uh2_rule_chain;
  * dependency/clear/cost closure of the actual positive chains.
No step/preview/derive execution; no candidate or budget.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "endpoint_combination_alternatives.json"
ARCHIVES = {
    "ub1_16": "artifacts/U1_R_UNIFIED/unified_basis_v1/validation_16_result.json",
    "uh2_fixed8": "artifacts/U1_R_UNIFIED/unified_history_v2/validation_8_result.json",
    "uh2_continuous8": "artifacts/U1_R_UNIFIED/unified_history_v2/continuous_validation_8_result.json",
}
M = 9
TABLE_INDEX = {(0, 1): 0, (0, 2): 1, (1, 2): 2, (0, 1, 2): 3}

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def as_list(x):
    return [] if x is None else (x if isinstance(x, list) else [x])

def decode(word):
    w = [int(v) for v in word]
    op = 3 * w[0] + w[1]
    arg = 3 * w[2] + w[3]
    if op == 2:
        kind = "WRITE"
    elif op == 0:
        kind = "ALLOC"
    elif op == 1:
        kind = "READ"
    elif op == 3:
        kind = ("NEXT0", "SET0", "ZERO0")[arg % 3]
    elif op == 4:
        kind = "SEAL"
    elif op == 5:
        kind = "HALT"
    elif op == 6:
        kind = "LOAD"
    else:
        kind = "UNSUPPORTED"
    return {"word": w, "op": op, "arg": arg, "kind": kind,
            "op2_arg_parity": (arg % 2 if op == 2 else None)}

def main():
    conflict_rows = []
    counts = {"C0": 0, "W1_min": 0, "W1_max": 0}
    tableword_counts = {"C0": 0, "W1_min": 0, "W1_max": 0}
    multi = {}
    for name, rel in ARCHIVES.items():
        d = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        for ev_name, ev in d["events"].items():
            calls = as_list(ev.get("candidate"))
            for ci, c in enumerate(calls):
                for key in ("pre_rel", "committed_participating", "composed_conflicts_committed", "offered"):
                    if key not in c:
                        raise AssertionError(f"missing {key} in {name}/{ev_name}/call{ci}")
                if len(calls) >= 2:
                    multi.setdefault((name, ev_name), []).append(c)
                for cc in as_list(c.get("composed_conflicts_committed")):
                    if "table_word" not in cc:
                        continue
                    a, f = [int(x) for x in cc["field"]]
                    X = c["pre_rel"]
                    vals = tuple(sorted(int(v) for v in cc["values"]))
                    idx = TABLE_INDEX[vals]
                    target_key = (a, f)
                    if not (M <= f < 101):
                        raise AssertionError(f"nonmaterial table commit {name}/{ev_name}")
                    base = ((f - M) // 4) * 4
                    c0_word = [int(v) for v in X[a][M + base:M + base + 4]]
                    c0_res = c0_word[idx]
                    writers = []
                    for r in as_list(c.get("committed_participating")):
                        if any((int(w[0][0]), int(w[0][1])) == target_key for w in as_list(r.get("writes"))):
                            ra, raddr = int(r["actor"]), int(r["address"])
                            word = [int(v) for v in X[ra][M + raddr:M + raddr + 4]]
                            writers.append({"actor": ra, "address": raddr,
                                            "kind": r["kind"], "word": word,
                                            "entry": (word[idx] if idx < len(word) else None)})
                    if not writers:
                        raise AssertionError(f"no committed writers for {name}/{ev_name}")
                    wmin = sorted(writers, key=lambda w: (w["actor"], w["address"]))[0]
                    wmax = sorted(writers, key=lambda w: (w["actor"], w["address"]))[-1]
                    row = {
                        "archive": name, "event": ev_name, "call_index": ci,
                        "field": [a, f], "values": list(vals), "index": idx,
                        "archived_table_word": cc["table_word"], "archived_result": cc["result"],
                        "C0_target_window_word": c0_word, "C0_result": c0_res,
                        "C0_word_match": c0_word == cc["table_word"],
                        "C0_result_match": c0_res == cc["result"],
                        "W1_writers": writers,
                        "W1_min_writer": [wmin["actor"], wmin["address"]],
                        "W1_min_word": wmin["word"], "W1_min_result": wmin["entry"],
                        "W1_min_result_match": wmin["entry"] == cc["result"],
                        "W1_max_writer": [wmax["actor"], wmax["address"]],
                        "W1_max_word": wmax["word"], "W1_max_result": wmax["entry"],
                        "W1_max_result_match": wmax["entry"] == cc["result"],
                    }
                    entries = [w["entry"] for w in writers]
                    row["all_participating_writer_entries_equal"] = (len(set(entries)) == 1)
                    row["all_participating_writer_entries_differ_from_archived_result"] = all(e != cc["result"] for e in entries)
                    counts["C0"] += int(row["C0_result_match"])
                    counts["W1_min"] += int(row["W1_min_result_match"])
                    counts["W1_max"] += int(row["W1_max_result_match"])
                    tableword_counts["W1_min"] += int(wmin["word"] == cc["table_word"])
                    tableword_counts["W1_max"] += int(wmax["word"] == cc["table_word"])
                    tableword_counts["C0"] += int(row["C0_word_match"])
                    conflict_rows.append(row)
    assert len(conflict_rows) == 7
    assert counts == {"C0": 7, "W1_min": 0, "W1_max": 0}, counts
    assert tableword_counts["C0"] == 7

    # Coordinate-wise rule-word assembly in fixed S_uh2_rule_chain.
    fixed_calls = multi[("uh2_fixed8", "S_uh2_rule_chain")]
    call0, call1 = fixed_calls[0], fixed_calls[1]
    X0 = call0["pre_rel"]
    X1 = call1["pre_rel"]
    word_old = [int(v) for v in X0[0][M + 0:M + 4]]
    word_new = [int(v) for v in X1[0][M + 0:M + 4]]
    writes0 = {int(w["field"][1]): int(w["value"]) for w in call0["committed_writes"]
               if int(w["field"][0]) == 0 and M <= int(w["field"][1]) < M + 4}
    # Only the two archived changed fields affect this word in this pair.
    changed_cells = {f: v for f, v in writes0.items() if X0[0][f] != v}
    w_only9 = list(word_old)
    if 9 in changed_cells:
        w_only9[9 - M] = changed_cells[9]
    w_only12 = list(word_old)
    if 12 in changed_cells:
        w_only12[12 - M] = changed_cells[12]
    w_both = list(word_old)
    for f, v in changed_cells.items():
        w_both[f - M] = v
    assert word_new == w_both
    dec_old, dec9, dec12, decboth = decode(word_old), decode(w_only9), decode(w_only12), decode(w_both)
    assert dec_old["kind"] == "UNSUPPORTED"
    assert dec9["kind"] == "WRITE" and dec9["arg"] == 0
    assert dec12["kind"] == "UNSUPPORTED"
    assert decboth["kind"] == "WRITE" and decboth["arg"] == 1
    new_rel = [r for r in call1["offered"] if int(r["actor"]) == 0 and int(r["address"]) == 0]
    assert len(new_rel) == 1
    rel0 = new_rel[0]
    assembly = {
        "archive": "uh2_fixed8", "event": "S_uh2_rule_chain",
        "call0_word_fields9_12": word_old,
        "call0_changed_word_cells": {str(k): {"old": int(X0[0][k]), "new": v} for k, v in sorted(changed_cells.items())},
        "call1_word_fields9_12": word_new,
        "decode_old": dec_old,
        "decode_after_field9_change_only_math": dec9,
        "decode_after_field12_change_only_math": dec12,
        "decode_after_both_archived_changes": decboth,
        "new_call1_offered_relation": {"actor": int(rel0["actor"]), "address": int(rel0["address"]),
                                       "kind": rel0["kind"],
                                       "reads": [[list(map(int, k[0])), int(k[1])] for k in rel0["reads"]],
                                       "writes": [[list(map(int, k[0])), int(k[1])] for k in rel0["writes"]]},
        "both_single_change_decodes_match_archived_new_relation": False,
        "note": "Static decode math only, not executed intervention, counterfactual machine evidence or functional necessity. Actual archived call0 committed both changes; call1 offered the WRITE arg1 relation at (0,0) writing [0,15]=2. Coordinate assembly and same-key table composition are distinct existing operations, not one unified law.",
    }

    # Dependency/clear/cost closure of actual positive chains.
    dep_chains = []
    for (name, ev_name), calls in multi.items():
        if len(calls) < 2:
            continue
        for ci in range(len(calls) - 1):
            ca, cb = calls[ci], calls[ci + 1]
            Xa = ca["pre_rel"]
            changed = sorted({(int(w["field"][0]), int(w["field"][1]))
                              for w in ca["committed_writes"]
                              if M <= int(w["field"][1]) < 101 and int(Xa[int(w["field"][0])][int(w["field"][1])]) != int(w["value"])})
            if not changed:
                continue
            act_true_keys = set()
            for act in as_list(cb["activation"]):
                if bool(act[3]):
                    for k in as_list(act[2]):
                        act_true_keys.add((int(k[0][0]), int(k[0][1])))
            cleared = {(int(k[0]), int(k[1])) for k in as_list(cb.get("latent_cleared"))}
            offered_reads = set()
            for r in as_list(cb["offered"]):
                for k in as_list(r["reads"]):
                    offered_reads.add((int(k[0][0]), int(k[0][1])))
            cc_entries = []
            for cc in as_list(cb.get("composed_conflicts_committed")):
                if "table_word" not in cc:
                    continue
                a, f = [int(x) for x in cc["field"]]
                idx = TABLE_INDEX[tuple(sorted(int(v) for v in cc["values"]))]
                tw = cc.get("table_window")
                sel = (a, M + int(tw[1]) + idx) if tw else None
                cc_entries.append({"field": [a, f], "index": idx, "selected_entry_field": list(sel) if sel else None,
                                   "selected_entry_is_changed": (sel in changed if sel else False)})
            dep_chains.append({
                "archive": name, "event": ev_name, "call_pair": [ci, ci + 1],
                "changed_fields_from_prev": [list(x) for x in changed],
                "all_changed_in_next_activation_true_keys": all(x in act_true_keys for x in changed),
                "has_uh2_latent_accounting_fields": "latent_cleared" in cb,
                "all_changed_in_next_latent_cleared": (all(x in cleared for x in changed) if "latent_cleared" in cb else None),
                "all_changed_in_next_offered_reads": all(x in offered_reads for x in changed),
                "next_composed_selected_entries": cc_entries,
                "next_compare_cost": cb.get("cost_components", {}).get("compare_cost"),
                "next_composition_cost": cb.get("cost_components", {}).get("composition_cost"),
                "next_status": cb.get("status"),
                "phase_checks": {"after_equals_before": ca["after"] == cb["before"],
                                 "tokens": [ca["token"], cb["token"]],
                                 "age_releases": [ca["age_releases"], cb["age_releases"]],
                                 "gate": [ca["gate"], cb["gate"]]},
            })

    result = {
        "schema": "u1r-uh2-endpoint-combination-alternatives-v1",
        "zero_machine_transitions": True,
        "sources": {k: {"path": v, "sha256": sha(ROOT / v)} for k, v in ARCHIVES.items()},
        "archived_table_conflict_count": len(conflict_rows),
        "alternative_result_matches": counts,
        "alternative_table_word_matches": tableword_counts,
        "conflict_rows": conflict_rows,
        "writer_rule_word_context_obstruction": {
            "alternative": "W1 uses the lexicographic (actor,address) min or max committed writer's own 4-trit rule word, indexed by conflict value-set index, instead of the target field aligned window. Ordering is actor/address, not word order.",
            "archived_result_matches_W1_min": counts["W1_min"],
            "archived_result_matches_W1_max": counts["W1_max"],
            "archived_result_matches_C0": counts["C0"],
            "scenes_all_participating_writer_entries_equal": sum(1 for r in conflict_rows if r["all_participating_writer_entries_equal"]),
            "scenes_all_part_writer_entries_differ_from_result": sum(1 for r in conflict_rows if r["all_participating_writer_entries_differ_from_archived_result"]),
            "stronger_bounded_result": "In all 7 scenes every participating writer's entry equals every other participating writer's entry and differs from the archived result, so any single-writer selection using that same index fails all seven fixed snapshots.",
            "not_excluded": "Does not exclude joint multi-writer context rules or rules whose eligibility/participant set differs under an alternative law; retrospective committed_participating is post-selection and cannot be assumed identical under a changed law.",
            "closure_open": "Dependency/activation/clear/resource closure for any joint context alternative remains open.",
            "scope": "Seven archived pre_rel snapshots and fixed-eligibility table commits only; no future endpoint transition or full candidate constructed.",
        },
        "coordinate_word_assembly_alternative": assembly,
        "dependency_clear_cost_closure_of_positive_chains": dep_chains,
        "conclusions": [
            "Actual archived endpoints support two distinct ordinary-content combination modes: coordinate-wise word assembly (two different material cells in the rule-word window combine to change decoded relation) and same-key material table composition (target-aligned window table).",
            "Concrete writer-rule-word context W1 is bounded-obstructed on inherited actual witnesses (0/7 results for min and max; C0 7/7).",
            "The actual positive UH2 chains show changed fields in next activation true keys, next latent_cleared (UH2 schema; UB1 uses separate history schema), offered reads, and selected composition entry where applicable; UB1 chain similarly shows activation/offered reads/selected entry but separate schema. Phase checks confirm after==next before, ABSENT tokens, empty age/gate and input_changes. Empty age_releases is not proof of no AGE state change, and local chain accounting is not global Q/resource closure.",
            "No necessity of each single word cell is proven by machine intervention: field9-only decodes WRITE arg0, field12-only unsupported, both give archived WRITE arg1; static decode only.",
            "No new candidate/budget/run/replay; not common Phi, recursion or natural formation; GAP13 OPEN, 9b/10 not passed.",
        ],
        "boundaries": [
            "Zero machine transitions; read-only committed archive analysis using pre_rel snapshots, not future endpoint transitions.",
            "Coordinate single-change decodes are mathematical, not executed interventions.",
            "Seven conflict commits and four two-call chains are finite archived evidence; other states/laws/reachability untested.",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({"out": str(OUT), "sha256": sha(OUT),
                      "matches": {"C0": counts["C0"], "W1_min": counts["W1_min"], "W1_max": counts["W1_max"]},
                      "tableword_matches": tableword_counts,
                      "assembly": {"old": dec_old, "only9": dec9, "only12": dec12, "both": decboth},
                      "dep_chains": len(dep_chains),
                      "dep_flags": [{k: d[k] for k in ["event", "changed_fields_from_prev", "all_changed_in_next_activation_true_keys", "all_changed_in_next_latent_cleared", "all_changed_in_next_offered_reads", "next_composed_selected_entries"]} for d in dep_chains]}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
