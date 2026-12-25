#!/usr/bin/env python3
"""Zero-transition bounded behavior-equivalence analysis of 9 native WRITE
word variants. Uses frozen derive/state legal/observe relation image; no step."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "write_word_behavior_equivalence.json"
M, BORN, C = 9, 101, 3

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def main():
    sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
    from u1r import state as st, relations as relmod, observe

    def build_state(word_at_48):
        rows = [list(st.free(0)) for _ in range(C)]
        r0 = rows[0]
        r0[st.E] = 1; r0[st.S] = 2; r0[st.P0] = 9; r0[st.R0] = 1; r0[st.BORN] = 0
        r0[st.CHILD] = st.handle(1, 1)
        for k in range(M, BORN):
            r0[k] = 0
        for i, v in enumerate(word_at_48):
            r0[M + 48 + i] = v
        r1 = rows[1]
        r1[st.E] = 1; r1[st.S] = 2; r1[st.P0] = 9; r1[st.R0] = 2; r1[st.BORN] = 0
        r1[st.PARENT] = st.handle(0, 1)
        for k in range(M, BORN):
            r1[k] = 0
        return tuple(tuple(r) for r in rows)

    variants = []
    for w2 in (0, 1, 2):
        for w3 in (0, 1, 2):
            word = (0, 2, w2, w3)
            arg = 3 * w2 + w3
            X = build_state(word)
            assert st.legal(X, 0)
            active = (0, 1); occ = (0, 1)
            rel = relmod.derive(X, 0, 48, 0, occ, active)
            assert rel is not None
            parity = "self" if arg % 2 == 1 else "child"
            read_keys = sorted({(int(k[0]), int(k[1])) for k, _ in rel.reads})
            read_values = sorted((int(k[0]), int(k[1]), int(v)) for k, v in rel.reads)
            writes = sorted(((int(k[0]), int(k[1])), int(v)) for k, v in rel.writes)
            # effective reads local (relation reads + actor E + target window for material writes)
            eff = set(read_keys) | {(rel.actor, 0)}
            for k, _ in rel.writes:
                if M <= k[1] < BORN:
                    bo = ((k[1] - M) // 4) * 4
                    eff |= {(k[0], M + bo + i) for i in range(4)}
            # successor rows via patch of rel writes (local, no step)
            rows_out = st.patch(X, {k: v for k, v in rel.writes})
            rel_obs = observe._relation_image(rel)
            variants.append({
                "word": list(word), "op": 2, "arg": arg, "parity_class": parity,
                "rel_kind": rel.kind,
                "read_keys": [list(k) for k in read_keys],
                "read_values": [list(k) for k in read_values],
                "writes": [{"field": list(k), "value": v} for k, v in writes],
                "effective_read_count": len(eff),
                "compare_width_1_plus_eff": 1 + len(eff),
                "rows_out": [list(r) for r in rows_out],
                "relation_image": rel_obs,
            })
    # Baseline class facts
    self_variants = [v for v in variants if v["parity_class"] == "self"]
    child_variants = [v for v in variants if v["parity_class"] == "child"]
    assert len(self_variants) == 4 and len(child_variants) == 5
    self_words = [v["word"] for v in self_variants]
    assert self_words == [[0, 2, 0, 1], [0, 2, 1, 0], [0, 2, 1, 2], [0, 2, 2, 1]]

    def class_summary(group, name):
        first = group[0]
        return {
            "parity_class": name, "count": len(group),
            "words": [v["word"] for v in group],
            "same_read_coordinate_keys": all(v["read_keys"] == first["read_keys"] for v in group),
            "same_writes": all(v["writes"] == first["writes"] for v in group),
            "same_rel_kind": all(v["rel_kind"] == first["rel_kind"] for v in group),
            "same_effective_read_count": all(v["effective_read_count"] == first["effective_read_count"] for v in group),
            "same_compare_width": all(v["compare_width_1_plus_eff"] == first["compare_width_1_plus_eff"] for v in group),
            "read_values_differ": len({tuple(map(tuple, v["read_values"])) for v in group}) > 1,
            "relation_images_differ": len({json.dumps(v["relation_image"], sort_keys=True) for v in group}) > 1,
            "successor_rows_differ": len({json.dumps(v["rows_out"]) for v in group}) > 1,
            "full_relation_identity_equal": all(v["relation_image"] == first["relation_image"] for v in group),
        }

    classes = {
        "self_odd_args": class_summary(self_variants, "self"),
        "child_even_args": class_summary(child_variants, "child"),
    }
    assert classes["self_odd_args"]["same_read_coordinate_keys"]
    assert classes["self_odd_args"]["same_writes"]
    assert classes["self_odd_args"]["same_effective_read_count"]
    assert classes["self_odd_args"]["read_values_differ"]
    assert classes["self_odd_args"]["successor_rows_differ"]
    assert not classes["self_odd_args"]["full_relation_identity_equal"]
    assert classes["child_even_args"]["same_read_coordinate_keys"]
    assert classes["child_even_args"]["same_writes"]
    assert classes["child_even_args"]["same_effective_read_count"]
    assert classes["child_even_args"]["read_values_differ"]
    assert classes["child_even_args"]["successor_rows_differ"]
    assert not classes["child_even_args"]["full_relation_identity_equal"]

    # Explicit discriminating contexts/counterexamples.
    self_a = next(v for v in self_variants if v["word"] == [0, 2, 0, 1])
    self_b = next(v for v in self_variants if v["word"] == [0, 2, 1, 0])
    child_a = child_variants[0]
    # Activation uses read coordinate keys; same delta key set gives same decision within class.
    delta_keys = {(0, 57)}
    act_self_a = bool(self_a["writes"] and (set(tuple(k) for k in self_a["read_keys"]) & delta_keys))
    act_self_b = bool(self_b["writes"] and (set(tuple(k) for k in self_b["read_keys"]) & delta_keys))
    assert act_self_a == act_self_b
    # Observation reading word/read values distinguishes; successor rows differ at word cells.
    diff_cells = []
    for j in range(C):
        for k in range(BORN + 1):
            if self_a["rows_out"][j][k] != self_b["rows_out"][j][k]:
                diff_cells.append([j, k])
    assert diff_cells and all(57 <= k <= 60 for j, k in diff_cells)
    cross_writes = self_a["writes"] != child_a["writes"]
    assert cross_writes

    result = {
        "schema": "u1r-uh2-write-word-behavior-equivalence-v1",
        "zero_machine_transitions": True,
        "sources": {"physics.py": sha(ROOT / "bases/U1-R/src/u1r/physics.py"),
                    "relations.py": sha(ROOT / "bases/U1-R/src/u1r/relations.py"),
                    "state.py": sha(ROOT / "bases/U1-R/src/u1r/state.py"),
                    "observe.py": sha(ROOT / "bases/U1-R/src/u1r/observe.py")},
        "conditional_local_theorem": {
            "scope": "Fixed actor/address and other snapshot fields; same legal state; native derive op2 WRITE.",
            "partition": "All odd args {1,3,5,7} select self; all even args {0,2,4,6,8} select child. 9 WRITE words partition 4/5.",
            "same_within_parity": "Rel.kind, read coordinate keys, write map, effective read count and compare width are same within each parity class (assuming child/self guards satisfied); read values/word differ.",
            "not_claimed": "Not full relation identity or future equivalence; word/read values differ, successor rows differ at word cells, and INPUT/GATE/other windows/observers may distinguish; not natural reachability/new machine run.",
        },
        "variants": variants,
        "classes": classes,
        "discriminating_contexts": {
            "same_activation_same_delta_keys_within_self_class": {
                "words": [[0, 2, 0, 1], [0, 2, 1, 0]], "delta_keys": [list(k) for k in delta_keys],
                "activation_a": act_self_a, "activation_b": act_self_b,
                "note": "Activation depends on read coordinate keys, which are same within parity class for same delta keys.",
            },
            "different_successor_rows_within_self_class": {
                "words": [[0, 2, 0, 1], [0, 2, 1, 0]], "differing_cells": diff_cells,
                "note": "Same local write map but successor rows differ in word cells 57..60; full state successor not equal.",
            },
            "different_observation_within_self_class": {
                "words": [[0, 2, 0, 1], [0, 2, 1, 0]],
                "relation_images_differ": self_a["relation_image"] != self_b["relation_image"],
                "note": "Observer reading relation image word/read values distinguishes words.",
            },
            "cross_parity_different_local_function": {
                "self_word": self_a["word"], "child_word": child_a["word"],
                "self_writes": self_a["writes"], "child_writes": child_a["writes"],
                "writes_differ": cross_writes,
                "note": "Odd selects self slot0 target; even selects child slot1 target; local write function differs.",
            },
        },
        "predicate_separation": {
            "same_local_action_or_kind_write_map_read_keys": True,
            "same_relation_identity": False,
            "same_activation_for_same_delta_keys": True,
            "same_compare_cost_width": True,
            "same_successor_rows": False,
            "same_relation_observation": False,
            "same_full_behavior_under_defined_observation": False,
            "note": "Local function equivalence is not full successor/behavior equivalence; observation-relative equivalence must declare observer and admissible inputs.",
        },
        "boundaries": [
            "Zero machine transitions; pure derive/state/observe calls on constructed legal snapshot.",
            "Constructed state not claimed reachable from archived seeds; no new machine run/budget/grid/target function.",
            "Not proof of common Phi, natural formation, recursive accumulation or functional identity.",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({"out": str(OUT), "sha256": sha(OUT),
                      "self_words": self_words,
                      "child_words": [v["word"] for v in child_variants],
                      "classes": classes,
                      "differing_cells": diff_cells}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
