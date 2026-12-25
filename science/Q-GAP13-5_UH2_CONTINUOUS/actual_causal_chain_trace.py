#!/usr/bin/env python3
"""Zero-transition causal-chain trace on existing multi-call archived events.

Reads committed UB1/UH2 archives only. Traces actual changed material writes in
call0 to call1 native delta/activation keys, offered relation words/reads,
composition table lookup, and call1 committed changes. No step execution.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "actual_causal_chain_trace.json"
ARCHIVES = {
    "ub1_16": "artifacts/U1_R_UNIFIED/unified_basis_v1/validation_16_result.json",
    "uh2_fixed8": "artifacts/U1_R_UNIFIED/unified_history_v2/validation_8_result.json",
    "uh2_continuous8": "artifacts/U1_R_UNIFIED/unified_history_v2/continuous_validation_8_result.json",
    "uh2_widechar6": "artifacts/U1_R_UNIFIED/unified_history_v2/widechar_validation_6_result.json",
}
M, BORN = 9, 101

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def as_list(x):
    return [] if x is None else (x if isinstance(x, list) else [x])

def changed_material_writes(call):
    X = call["pre_rel"]
    out = []
    for cw in as_list(call.get("committed_writes")):
        a, f = [int(v) for v in cw["field"]]
        if M <= f < BORN:
            old, new = int(X[a][f]), int(cw["value"])
            out.append({"slot": a, "field": f, "old": old, "new": new, "changed": old != new})
    return out

def trace_pair(call0, call1):
    ch0 = [w for w in changed_material_writes(call0) if w["changed"]]
    changed_keys = {(w["slot"], w["field"]) for w in ch0}
    delta_keys = set()
    for d in as_list(call1.get("delta")):
        delta_keys.add((int(d[0][0]), int(d[0][1])))
    act_keys = set()
    act_true_keys = set()
    act_true = 0
    act_entries = 0
    for a in as_list(call1.get("activation")):
        act_entries += 1
        keys = {(int(k[0][0]), int(k[0][1])) for k in as_list(a[2])}
        act_keys |= keys
        if bool(a[3]):
            act_true += 1
            act_true_keys |= keys
    offered0 = {(int(r["actor"]), int(r["address"])) for r in as_list(call0.get("offered"))}
    offered1 = {(int(r["actor"]), int(r["address"])) for r in as_list(call1.get("offered"))}
    new_offered = sorted(offered1 - offered0)
    X1 = call1["pre_rel"]
    new_offered_details = []
    read_changed = []
    for r in as_list(call1.get("offered")):
        a, addr = int(r["actor"]), int(r["address"])
        word_fields = [(a, M + addr + i) for i in range(4)]
        word_intersects = [f for f in word_fields if f in changed_keys]
        rel_reads = [(int(k[0][0]), int(k[0][1])) for k in as_list(r.get("reads"))]
        reads_changed = [f for f in rel_reads if f in changed_keys]
        writes = [(int(k[0][0]), int(k[0][1]), int(k[1])) for k in as_list(r.get("writes"))]
        if reads_changed:
            read_changed.append({"actor": a, "address": addr, "kind": r["kind"],
                                 "reads_changed_fields": [list(x) for x in sorted(set(reads_changed))],
                                 "writes": [list(x) for x in writes]})
        if (a, addr) in new_offered:
            new_offered_details.append({
                "actor": a, "address": addr, "kind": r["kind"],
                "word_at_call1_pre_rel_fields": [list(f) for f in word_fields],
                "word_values": [int(X1[a][M + addr + i]) for i in range(4)],
                "word_contains_call0_changed_fields": [list(x) for x in word_intersects],
                "relation_reads_changed_fields": [list(x) for x in sorted(set(reads_changed))],
                "relation_writes": [list(x) for x in writes],
            })
    comp = []
    for cc in as_list(call1.get("composed_conflicts_committed")):
        a, f = [int(x) for x in cc["field"]]
        tw = cc.get("table_window")
        win_fields = []
        if tw:
            start = int(tw[0])
            win_fields = [(a, M + start + i) for i in range(4)]
        comp.append({
            "field": [a, f], "values": cc.get("values"), "result": cc.get("result"),
            "table_word": cc.get("table_word"), "table_window": tw,
            "table_words_changed_intersection": [list(x) for x in win_fields if x in changed_keys],
        })
    ch1 = [w for w in changed_material_writes(call1) if w["changed"]]
    # direct read data from offered relations is archived reads; report changed field values in call1 X
    return {
        "call0_changed_material": ch0,
        "call0_changed_field_keys": [list(x) for x in sorted(changed_keys)],
        "call1_delta_keys": [list(x) for x in sorted(delta_keys)],
        "call1_delta_contains_call0_changed": [list(x) for x in sorted(changed_keys & delta_keys)],
        "call1_activation_entries": act_entries,
        "call1_activation_true_entries": act_true,
        "call1_activation_keys": [list(x) for x in sorted(act_keys)],
        "call1_activation_true_keys": [list(x) for x in sorted(act_true_keys)],
        "call1_activation_contains_call0_changed": [list(x) for x in sorted(changed_keys & act_keys)],
        "call1_activation_true_contains_call0_changed": [list(x) for x in sorted(changed_keys & act_true_keys)],
        "call0_offered_keys": [list(x) for x in sorted(offered0)],
        "call1_offered_keys": [list(x) for x in sorted(offered1)],
        "new_offered_in_call1": [list(x) for x in new_offered],
        "new_offered_details": new_offered_details,
        "relations_reading_call0_changed_fields": read_changed,
        "call1_composed_conflicts": comp,
        "call1_changed_material": ch1,
        "call1_changed_field_keys": [list(x) for x in sorted({(w["slot"], w["field"]) for w in ch1})],
        "call0_input_changes_count": len(as_list(call0.get("input_changes"))),
        "call1_input_changes_count": len(as_list(call1.get("input_changes"))),
    }

def main():
    per_archive = {}
    chains = []
    input_summary = {}
    for name, rel in ARCHIVES.items():
        p = ROOT / rel
        d = json.loads(p.read_text(encoding="utf-8"))
        arch = {"events": 0, "candidate_calls": 0, "multi_call_events": 0,
                "input_change_records": 0, "input_changed_cells": 0,
                "committed_material_records": 0, "committed_material_value_changes": 0,
                "committed_material_same_value": 0}
        for ev_name, ev in d["events"].items():
            if not (isinstance(ev, dict) and "candidate" in ev and "legacy" in ev):
                raise AssertionError(f"missing paired arms {name}/{ev_name}")
            cs = as_list(ev["candidate"])
            arch["events"] += 1
            arch["candidate_calls"] += len(cs)
            for c in cs:
                arch["input_change_records"] += 1 if as_list(c.get("input_changes")) else 0
                arch["input_changed_cells"] += len(as_list(c.get("input_changes")))
                ws = changed_material_writes(c)
                arch["committed_material_records"] += len(ws)
                arch["committed_material_value_changes"] += sum(w["changed"] for w in ws)
                arch["committed_material_same_value"] += sum(not w["changed"] for w in ws)
            if len(cs) >= 2:
                arch["multi_call_events"] += 1
                for i in range(len(cs) - 1):
                    trace = trace_pair(cs[i], cs[i + 1])
                    trace["archive"] = name
                    trace["event"] = ev_name
                    trace["call_pair"] = [i, i + 1]
                    chains.append(trace)
        per_archive[name] = arch

    # Expected totals from actual archive census
    total_records = sum(v["committed_material_records"] for v in per_archive.values())
    total_changed = sum(v["committed_material_value_changes"] for v in per_archive.values())
    total_same = sum(v["committed_material_same_value"] for v in per_archive.values())
    assert total_records == 204 and total_changed == 15 and total_same == 189
    assert {k: f"{v['committed_material_value_changes']}/{v['committed_material_records']}" for k, v in per_archive.items()} == {
        "ub1_16": "8/9", "uh2_continuous8": "2/4", "uh2_fixed8": "4/6", "uh2_widechar6": "1/185"}

    # Compact chain classification
    chain_summaries = []
    for tr in chains:
        new_rel = tr["new_offered_details"]
        new_rel_word_intersects = any(x["word_contains_call0_changed_fields"] for x in new_rel)
        new_rel_reads_changed = any(x["relation_reads_changed_fields"] for x in new_rel)
        comp_changed = any(x["table_words_changed_intersection"] for x in tr["call1_composed_conflicts"])
        direct_read_changed = bool(tr["relations_reading_call0_changed_fields"])
        chain_summaries.append({
            "archive": tr["archive"], "event": tr["event"], "call_pair": tr["call_pair"],
            "call0_changed_fields": tr["call0_changed_field_keys"],
            "call1_delta_contains_changed": tr["call1_delta_contains_call0_changed"],
            "call1_activation_true_contains_changed": tr["call1_activation_true_contains_call0_changed"],
            "new_offered_in_call1": tr["new_offered_in_call1"],
            "new_offered_word_contains_changed": new_rel_word_intersects,
            "new_offered_reads_changed": new_rel_reads_changed,
            "composed_table_word_contains_changed": comp_changed,
            "call1_changed_fields": tr["call1_changed_field_keys"],
            "input_changes_call0_call1": [tr["call0_input_changes_count"], tr["call1_input_changes_count"]],
            "classified": ("rule_word_change_to_new_offered_relation_and_new_write"
                           if new_rel_word_intersects and new_rel_reads_changed and tr["call1_changed_field_keys"]
                           else "machine_delta_to_composition_new_write"
                           if comp_changed and tr["call1_changed_field_keys"]
                           else "same_value_negative_next_step"
                           if not tr["call0_changed_field_keys"] and not tr["call1_changed_field_keys"] and not tr["call1_delta_keys"]
                           else "changed_activation_or_other"),
        })

    result = {
        "schema": "u1r-uh2-actual-causal-chain-trace-v1",
        "zero_machine_transitions": True,
        "sources": {k: {"path": v, "sha256": sha(ROOT / v)} for k, v in ARCHIVES.items()},
        "archive_totals": {
            "per_archive": per_archive,
            "committed_material_records": total_records,
            "changed_relative_to_pre_rel": total_changed,
            "same_value_records": total_same,
            "candidate_offered_relation_count": 40,
            "multi_call_chain_pairs": len(chains),
        },
        "chains": chains,
        "chain_summaries": chain_summaries,
        "causal_findings": [
            "UH2 fixed8 S_uh2_rule_chain: call0 changes material fields [0,9] 2->0 and [0,12] 0->1; call1 newly offers relation (0,0) whose material word window fields9..12 contains those changed cells, reads [0,9]=0 and [0,12]=1, and commits new material write [0,15] 0->2. This is an actual two-call ordinary-content rule-word change -> new offered relation -> new material change chain within one archived seed.",
            "UH2 continuous8 S_endogenous_cond_chain: call0 writes [0,11] 0->2; call1 carries delta key [0,11] (history-relative), all three offered relations activate, and call1 composition on [0,12] values{1,2} reads table_word [2,1,2,0] whose field11 entry is part of the changed window and commits [0,12] 0->2. This is the actual machine-produced condition -> composition -> new material change chain.",
            "UB1 update chain: call0 composed write changes [0,9]1->2,[0,10]0->1; call1 delta/activation includes changed keys and call1 composition using table_word [2,1,0,0] commits [0,10]1->2; separate UB1 candidate law, not UH2 cross-run sample.",
            "Continuous8 S_endogenous_no_table_write: call0 commits same-value [0,11]0->0; call1 delta empty, no activation, no committed changes. This is an immediate two-call negative control only; it does not prove same-value writes never have future effects.",
            "No multi-call chain has input_changes (0 in all call0/call1 pairs here); wide-character/input changes are confined to single-call events, kept separate from relation-write causal chains; no cross-run histories concatenated.",
        ],
        "bounded_conclusions": [
            "Actual archived causal chains are two-call finite chains inside four events; no third-call/downstream consumption of new fields [0,15]/[0,12]/[0,10] is archived.",
            "Traced chains show ordinary-content rule-word change and machine delta/composition to new material writes, but do not prove recursive accumulation, common Phi, functional necessity/contribution or natural formation.",
            "No repeated census/parity tuning; no new candidate, budget, replay, natural run or frozen change is authorized.",
        ],
        "boundaries": [
            "Zero machine transitions; read-only committed archive analysis; no preview/step/derive/advance.",
            "Same-value records are distinguished from value changes; no general no-future-effect claim from same-value writes or absence of archived chain.",
            "Cross-run samples and UB1 vs UH2 candidate laws are not concatenated into one natural lineage.",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({"out": str(OUT), "sha256": sha(OUT),
                      "totals": {k: result["archive_totals"][k] for k in ["committed_material_records", "changed_relative_to_pre_rel", "same_value_records", "multi_call_chain_pairs"]},
                      "summaries": chain_summaries}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
