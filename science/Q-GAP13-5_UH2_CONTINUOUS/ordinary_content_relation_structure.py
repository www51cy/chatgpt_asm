#!/usr/bin/env python3
"""Zero-transition native census: ordinary material content as relation words.

Reads frozen source constants/text and committed UB1/UH2 archives only.
Does not execute step/prepare/derive/advance; no candidate or budget.
"""
import ast
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "ordinary_content_relation_structure.json"
STATE_SRC = ROOT / "bases/U1-R/src/u1r/state.py"
REL_SRC = ROOT / "bases/U1-R/src/u1r/relations.py"
ARCHIVES = {
    "ub1_16": "artifacts/U1_R_UNIFIED/unified_basis_v1/validation_16_result.json",
    "uh2_fixed8": "artifacts/U1_R_UNIFIED/unified_history_v2/validation_8_result.json",
    "uh2_continuous8": "artifacts/U1_R_UNIFIED/unified_history_v2/continuous_validation_8_result.json",
    "uh2_widechar6": "artifacts/U1_R_UNIFIED/unified_history_v2/widechar_validation_6_result.json",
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

def decode_word(word):
    if len(word) != 4 or any(int(v) not in VAL for v in word):
        return None
    w = [int(v) for v in word]
    op = 3 * w[0] + w[1]
    arg = 3 * w[2] + w[3]
    if op == 0:
        return {"op": op, "arg": arg, "kind_class": "ALLOC", "control": True}
    if op == 1:
        return {"op": op, "arg": arg, "kind_class": "READ", "control": False}
    if op == 2:
        return {"op": op, "arg": arg, "kind_class": "WRITE", "control": False,
                "arg_parity": arg % 2}
    if op == 3:
        return {"op": op, "arg": arg,
                "kind_class": ("NEXT0", "SET0", "ZERO0")[arg % 3], "control": True,
                "arg_mod3": arg % 3}
    if op == 4:
        return {"op": op, "arg": arg, "kind_class": "SEAL", "control": True}
    if op == 5:
        return {"op": op, "arg": arg, "kind_class": "HALT", "control": True}
    if op == 6:
        return {"op": op, "arg": arg, "kind_class": "LOAD", "control": False}
    return {"op": op, "arg": arg, "kind_class": "UNSUPPORTED", "control": None}

def main():
    st = read_constants(STATE_SRC, {"M", "BORN", "C", "GRANT"})
    M, BORN, C, GRANT = st["M"], st["BORN"], st["C"], st["GRANT"]
    rel_text = REL_SRC.read_text(encoding="utf-8")
    assert "op=3*word[0]+word[1];arg=3*word[2]+word[3]" in rel_text
    assert "range(0,92,4)" in rel_text

    # 81-word catalog
    catalog = Counter()
    catalog_by_op = Counter()
    for a in VAL:
        for b in VAL:
            for c in VAL:
                for d in VAL:
                    info = decode_word((a, b, c, d))
                    catalog[info["kind_class"]] += 1
                    catalog_by_op[info["op"]] += 1
    assert sum(catalog.values()) == 81

    offered_total = 0
    kind_pairs = Counter()
    kind_mismatches = []
    distinct_words = set()
    window_addresses = Counter()
    material_writes = []
    overlap_examples = []
    overlap_count = 0
    overlap_changed_total = 0
    comp_commits = 0
    comp_cost = 0
    per_archive = {}
    for name, rel in ARCHIVES.items():
        p = ROOT / rel
        d = json.loads(p.read_text(encoding="utf-8"))
        arch = {"offered": 0, "distinct_words": set(), "material_writes": 0,
                "material_value_changes": 0, "material_same_value": 0,
                "overlap_writes_in_offered_windows": 0,
                "overlap_changed_writes": 0, "composition_commits": 0}
        for ev_name, ev in d.get("events", {}).items():
            if not (isinstance(ev, dict) and "candidate" in ev and "legacy" in ev):
                raise AssertionError(f"missing paired arms {name}/{ev_name}")
            for call in as_list(ev["candidate"]):
                X = call.get("pre_rel")
                if X is None:
                    raise AssertionError(f"missing pre_rel {name}/{ev_name}")
                if not (isinstance(X, list) and len(X) == C and all(len(r) == BORN + 1 for r in X)):
                    raise AssertionError(f"bad pre_rel shape {name}/{ev_name}")
                offered = as_list(call.get("offered"))
                offered_keys = set()
                for r in offered:
                    actor, address = int(r["actor"]), int(r["address"])
                    offered_keys.add((actor, address))
                    word = tuple(int(v) for v in X[actor][M + address:M + address + 4])
                    info = decode_word(word)
                    offered_total += 1
                    arch["offered"] += 1
                    distinct_words.add(word)
                    arch["distinct_words"].add(word)
                    window_addresses[(actor, address)] += 1
                    kind_pairs[(r["kind"], info["kind_class"])] += 1
                    if r["kind"] != info["kind_class"]:
                        kind_mismatches.append({"archive": name, "event": ev_name,
                                                "actor": actor, "address": address,
                                                "observed_kind": r["kind"],
                                                "decoded_kind": info["kind_class"], "word": list(word)})
                writes = as_list(call.get("committed_writes"))
                for cw in writes:
                    actor, field = [int(x) for x in cw["field"]]
                    if M <= field < BORN:
                        old_value = int(X[actor][field])
                        new_value = int(cw["value"])
                        changed_flag = (old_value != new_value)
                        material_writes.append({"archive": name, "event": ev_name,
                                                "slot": actor, "field": field,
                                                "relative": field - M,
                                                "old_value": old_value,
                                                "value": new_value,
                                                "changed": changed_flag})
                        arch["material_writes"] += 1
                        arch["material_value_changes" if changed_flag else "material_same_value"] += 1
                        relpos = field - M
                        hits = [list(k) for k in offered_keys
                                if k[0] == actor and k[1] <= relpos < k[1] + 4]
                        if hits:
                            overlap_count += 1
                            arch["overlap_writes_in_offered_windows"] += 1
                            if changed_flag:
                                arch["overlap_changed_writes"] += 1
                                overlap_changed_total += 1
                            if len(overlap_examples) < 10:
                                overlap_examples.append({"archive": name, "event": ev_name,
                                                         "write_slot": actor, "write_field": field,
                                                         "old_value": old_value,
                                                         "value": new_value,
                                                         "changed": changed_flag,
                                                         "offered_window_starts": hits})
                ccs = as_list(call.get("composed_conflicts_committed"))
                if ccs:
                    comp_commits += len(ccs)
                    comp_cost += int(call.get("composition_cost_charged") or 0)
                    arch["composition_commits"] += len(ccs)
        arch["distinct_words"] = len(arch["distinct_words"])
        per_archive[name] = arch
    assert not kind_mismatches, kind_mismatches

    result = {
        "schema": "u1r-uh2-ordinary-content-relation-structure-v2-aud471-474",
        "zero_machine_transitions": True,
        "sources": {k: {"path": v, "sha256": sha(ROOT / v)} for k, v in ARCHIVES.items()},
        "frozen_source_sha256": {"state.py": sha(STATE_SRC), "relations.py": sha(REL_SRC)},
        "state_constants": {"M": M, "BORN": BORN, "C": C, "GRANT": GRANT},
        "native_decode_rule": "op=3*word[0]+word[1]; arg=3*word[2]+word[3]; derive maps op 0 ALLOC,1 READ,2 WRITE,3 control NEXT0/SET0/ZERO0 by arg%3,4 SEAL,5 HALT,6 LOAD; 7/8 unsupported.",
        "word_catalog_81": {
            "total_4trit_words": 81,
            "kind_class_counts": dict(sorted(catalog.items())),
            "op_word_counts": {str(k): v for k, v in sorted(catalog_by_op.items())},
            "valid_op0_6_words": sum(v for k, v in catalog.items() if k != "UNSUPPORTED"),
            "unsupported_words": catalog.get("UNSUPPORTED", 0),
        },
        "archived_offered_relation_census": {
            "total_offered": offered_total,
            "distinct_material_words": len(distinct_words),
            "distinct_words": [list(w) for w in sorted(distinct_words)],
            "observed_kind_vs_decoded_kind": {f"{a}->{b}": n for (a, b), n in sorted(kind_pairs.items())},
            "kind_mismatches": kind_mismatches,
            "window_addresses_used": {f"{a},{k}": n for (a, k), n in sorted(window_addresses.items())},
            "per_archive": per_archive,
        },
        "ordinary_material_writes_and_rule_carrier": {
            "material_committed_writes": len(material_writes),
            "material_value_changes_relative_to_pre_rel": sum(1 for w in material_writes if w["changed"]),
            "material_same_value_records": sum(1 for w in material_writes if not w["changed"]),
            "distinct_material_fields_written": len({(w["slot"], w["field"]) for w in material_writes}),
            "distinct_relative_positions": len({w["relative"] for w in material_writes}),
            "writes_inside_currently_offered_relation_windows": overlap_count,
            "overlap_changed_count": overlap_changed_total,
            "overlap_examples": overlap_examples,
            "per_archive_changed_of_total": {k: f"{v['material_value_changes']}/{v['material_writes']}" for k, v in per_archive.items()},
            "note": "Only value changes relative to pre_rel alter current content; same-value records are not content rewrites, though no general future-effect absence is inferred from a same-value write. Both archived offered-window overlaps are same-value records.",
        },
        "composition_commits": {"count": comp_commits, "cost_total": comp_cost,
                                "note": "These 7 table-word commits are the native material conflict composition subset; not part of offered-relation count."},
        "findings": [
            "In all archived offered relations, the 4-trit material word at the relation address decodes to the observed relation kind with zero mismatches; ordinary content word directly determines relation kind class.",
            "The 81-word catalog partitions into fixed op/arg semantics; 63 words map to ops0..6 and 18 words to unsupported ops7/8, with control/material classes distinct.",
            "Committed material write records (204) include only 15 value changes relative to pre_rel and 189 same-value records; they touch 98 distinct slot/field keys and 92 relative positions. Two archived records lie inside an offered relation's current 4-cell word window, and both are same-value writes (field9 0->0 and field12 1->1). Do not describe all records as content rewrites or infer general no future effect from same-value writes.",
            "This returns the analysis to ordinary-content relation combination structure (content words -> relations -> writes/conflicts) rather than parity table-context tuning; it does not establish common Phi, natural formation, recursive accumulation or new candidate capability.",
        ],
        "boundaries": [
            "Zero machine transitions; read-only archive/constant census; no step/prepare/derive/advance executed and no candidate/budget/replay/frozen change.",
            "Actual archived offered set is limited (40 relations, 9 distinct words); catalog counts are static opcode-class counts (63 op0-6,18 op7-8), not legal-relation, reachability or expressive completeness evidence; actor state/guards matter.",
            "Carrier overlap is factual snapshot overlap, not proof that a specific write changes later relation formation or functional contribution.",
            "GAP-13/U10/common Phi OPEN, 9b/10 not passed; new experiment requires prereg + independent D admission + user authorization.",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({
        "out": str(OUT), "sha256": sha(OUT),
        "catalog": result["word_catalog_81"]["kind_class_counts"],
        "offered_total": offered_total, "distinct_words": len(distinct_words),
        "kind_pairs": result["archived_offered_relation_census"]["observed_kind_vs_decoded_kind"],
        "writes": len(material_writes), "distinct_fields": result["ordinary_material_writes_and_rule_carrier"]["distinct_material_fields_written"],
        "overlap": overlap_count, "overlap_examples": overlap_examples,
        "composition": result["composition_commits"],
    }, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
