#!/usr/bin/env python3
"""Zero-transition discriminating construction: exhaustive value-only binary
primitive impossibility and contextual guarded-revision primitive witness on
actual archived conflict scenes. Read-only archives; no machine step."""
import hashlib
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "value_only_impossibility_and_contextual_primitive.json"
ARCHIVES = {
    "ub1_16": "artifacts/U1_R_UNIFIED/unified_basis_v1/validation_16_result.json",
    "uh2_fixed8": "artifacts/U1_R_UNIFIED/unified_history_v2/validation_8_result.json",
    "uh2_continuous8": "artifacts/U1_R_UNIFIED/unified_history_v2/continuous_validation_8_result.json",
}
M = 9
VAL = (0, 1, 2)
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
    scenes = []
    for name, rel in ARCHIVES.items():
        d = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        for ev_name, ev in d["events"].items():
            for c in as_list(ev.get("candidate")):
                X = c["pre_rel"]
                for cc in as_list(c.get("composed_conflicts_committed")):
                    if "table_word" not in cc:
                        continue
                    a, f = [int(v) for v in cc["field"]]
                    for req in ("pre_rel", "committed_participating", "composed_conflicts_committed"):
                        if req not in c:
                            raise AssertionError(f"missing {req} in {name}/{ev_name}")
                    writers = []
                    for r in as_list(c.get("committed_participating")):
                        for w in as_list(r.get("writes")):
                            if (int(w[0][0]), int(w[0][1])) == (a, f):
                                writers.append((int(r["actor"]), int(r["address"]), int(w[1])))
                    if len({w[0] for w in writers}) != len(writers):
                        raise AssertionError("duplicate writer actors in archived conflict")
                    writers.sort(key=lambda x: (x[0], x[1]))  # actor/address order; actors distinct here
                    vals = tuple(v for _, _, v in writers)
                    base = ((f - M) // 4) * 4
                    context_word = [int(v) for v in X[a][M + base:M + base + 4]]
                    idx = TABLE_INDEX[tuple(sorted(set(vals)))]
                    scenes.append({
                        "archive": name, "event": ev_name, "field": [a, f],
                        "writer_actor_address_value_triples": [list(x) for x in writers],
                        "writer_sort_key": "actor,address (actors distinct in all archived scenes; actor/value sort would give same order here)",
                        "ordered_writer_values": list(vals),
                        "unordered_value_set": sorted(set(vals)),
                        "pre_rel_context_word": context_word,
                        "table_index": idx,
                        "archived_result": int(cc["result"]),
                        "C0_context_entry": context_word[idx],
                        "archived_table_word_matches_context": ([int(v) for v in cc["table_word"]] == context_word),
                        "C0_context_entry_matches_result": (context_word[idx] == int(cc["result"])),
                        "writers_entries_equal_context_entry": all(
                            int(X[ra][M + raddr:M + raddr + 4][idx]) == int(cc["result"])
                            for ra, raddr in [(int(r["actor"]), int(r["address"]))
                                              for r in as_list(c.get("committed_participating"))
                                              if any((int(w[0][0]), int(w[0][1])) == (a, f) for w in as_list(r.get("writes")))]),
                    })
    assert len(scenes) == 7
    assert all(s["archived_table_word_matches_context"] and s["C0_context_entry_matches_result"] for s in scenes)

    # Enumerate all arbitrary ordered binary functions f:VAL^2->VAL (3^9).
    pairs_needed = sorted({tuple(s["ordered_writer_values"]) for s in scenes})
    pair_to_results = {}
    for s in scenes:
        pair_to_results.setdefault(tuple(s["ordered_writer_values"]), set()).add(s["archived_result"])
    conflict_pair = next(k for k, v in pair_to_results.items() if len(v) > 1)
    all_binary_fit = 0
    idempotent_fit = 0
    commutative_idempotent_fit = 0
    for table in itertools.product(VAL, repeat=9):
        def f(a, b, table=table):
            return table[3 * a + b]
        if all(f(*k) in pair_to_results[k] for k in pair_to_results):
            # must fit all scenes per pair; check per scene explicitly
            if all(f(*s["ordered_writer_values"]) == s["archived_result"] for s in scenes):
                all_binary_fit += 1
        if all(f(x, x) == x for x in VAL):
            if all(f(*s["ordered_writer_values"]) == s["archived_result"] for s in scenes):
                idempotent_fit += 1
            if all(f(a, b) == f(b, a) for a in VAL for b in VAL):
                if all(f(*s["ordered_writer_values"]) == s["archived_result"] for s in scenes):
                    commutative_idempotent_fit += 1
    assert all_binary_fit == 0 and idempotent_fit == 0 and commutative_idempotent_fit == 0

    # Actual discriminating witness pair: identical ordered writer values, different context.
    witness_pair = [s for s in scenes if tuple(s["ordered_writer_values"]) == conflict_pair]
    assert len(witness_pair) >= 2
    w0, w1 = witness_pair[0], witness_pair[1]
    assert w0["pre_rel_context_word"] != w1["pre_rel_context_word"]
    assert w0["archived_result"] != w1["archived_result"]
    assert w0["field"] == w1["field"]
    assert w0["writer_actor_address_value_triples"] == w1["writer_actor_address_value_triples"]

    # Guarded revision primitive demonstration.
    primitive = {
        "name": "GCR-1 guarded contextual coordinate revision primitive (schema, not machine source)",
        "state": "finite map M: P->A on ordinary positions",
        "contribution": "partial map c: subset(P)->A, preserving coordinate contributions",
        "operation": {
            "distinct_positions": "patch/union contributions preserving every distinct-coordinate value",
            "single_same_position": "idempotent value",
            "multiple_same_position_distinct": "read declared context Ctx(M,p,V) from ordinary state positions; return ternary value or reject; value-only Ctx (constant/ignores M) is a strict special case",
        },
        "instantiation_C0": "Ctx(M,(a,f),V)=aligned four-cell material word at f in M, entry TABLE_INDEX[sorted(V)]",
        "reproduces_archived_conflicts": sum(1 for s in scenes if s["C0_context_entry"] == s["archived_result"]),
        "reproduces_coordinate_rule_assembly": "not executed by GCR-1 schema; actual archived fixed chain coordinate assembly is verified separately in endpoint_combination_alternatives.json",
        "distinguishing_witness": {
            "pair_same_ordered_writer_values": list(conflict_pair),
            "scene_1": {"event": w0["event"], "target": w0["field"],
                        "writer_actor_address_value_triples": w0["writer_actor_address_value_triples"],
                        "context_word": w0["pre_rel_context_word"], "result": w0["archived_result"]},
            "scene_2": {"event": w1["event"], "target": w1["field"],
                        "writer_actor_address_value_triples": w1["writer_actor_address_value_triples"],
                        "context_word": w1["pre_rel_context_word"], "result": w1["archived_result"]},
            "conclusion": "Target and writer actor/address/value tuples are identical in both scenes but archived results are 1 and 2; any fixed deterministic function of that tuple fails. This does not exclude full writer state, history, time or other context; one bit of distinguishing context suffices for this pair only, not general machine.",
        },
        "lower_class_exclusions": {
            "arbitrary_ordered_binary_functions": 3 ** 9,
            "matching_all_7_archived_scenes": all_binary_fit,
            "idempotent_ordered_binary_functions": 3 ** 6,
            "commutative_idempotent_binary_functions": 3 ** 3,
            "matching_all_7_for_idempotent_or_commutative": 0,
            "coordinate_only_with_conflict_reject": "reproduces coordinate assembly but commits 0/7 archived material table conflicts (cannot resolve same-position distinct values)",
            "ordered_conflict_pair_with_two_results": [list(conflict_pair), sorted(pair_to_results[conflict_pair])],
        },
    }
    result = {
        "schema": "u1r-uh2-value-only-impossibility-contextual-primitive-v2-aud501-505",
        "zero_machine_transitions": True,
        "sources": {k: {"path": v, "sha256": sha(ROOT / v)} for k, v in ARCHIVES.items()},
        "scenes": scenes,
        "exhaustive_value_only_impossibility": {
            "ordered_pair_to_results": {str(list(k)): sorted(v) for k, v in pair_to_results.items()},
            "arbitrary_binary_functions_tested": 3 ** 9,
            "arbitrary_binary_functions_matching_all_7": all_binary_fit,
            "idempotent_binary_functions_tested": 3 ** 6,
            "idempotent_binary_functions_matching_all_7": idempotent_fit,
            "commutative_idempotent_tested": 3 ** 3,
            "commutative_idempotent_matching_all_7": commutative_idempotent_fit,
            "statement": "No binary function of the ordered pair of writer values (commutative or ordered, idempotent or not) can reproduce all 7 archived material conflict results, because the same ordered pair (0,1) has archived results 1 and 2. Any common combination primitive must condition on state/context beyond writer values.",
        },
        "contextual_primitive": primitive,
        "scope_and_boundaries": [
            "Exhaustive impossibility is over value-only binary functions on two ternary writer values for the 7 archived conflict scenes; stronger actual witness also excludes fixed functions of target plus writer actor/address/value tuples. Larger arity, full writer state, history, time or other context are outside this excluded class.",
            "GCR-1 is a discriminating schema and actual-witness construction, not proof of a unique primitive, common Phi, natural formation, native refinement or new machine capability.",
            "Zero machine transitions; no budget/replay/candidate/frozen change; GAP13/U10/common Phi OPEN, 9b/10 not passed.",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({"out": str(OUT), "sha256": sha(OUT),
                      "ordered_pair_results": {str(list(k)): sorted(v) for k, v in pair_to_results.items()},
                      "all_binary_fit": all_binary_fit, "idempotent_fit": idempotent_fit,
                      "comm_fit": commutative_idempotent_fit,
                      "witness_pair": [w0["event"], w1["event"], w0["archived_result"], w1["archived_result"]],
                      "contexts": [w0["pre_rel_context_word"], w1["pre_rel_context_word"]]}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
