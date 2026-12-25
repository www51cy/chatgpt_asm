#!/usr/bin/env python3
"""Derive and verify a formal common content-combination law FCCL-1 on an
explicit finite domain, using frozen source constants and committed archives.

Zero machine transitions; read-only mathematical formalization + archive checks.
FCCL-1 combines native coordinate-wise partial-map patch (distinct keys),
context table resolution for same-key material conflicts (target aligned window),
rule-word decoding/assembly, effective-read activation/clear, history delta and
finite cost. It is a derived formalization of the frozen/UB1/UH2 mechanism on
this domain, not a new machine source or validated natural law.
"""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "common_content_combination_law.json"
STATE_SRC = ROOT / "bases/U1-R/src/u1r/state.py"
COMB_SRC = ROOT / "bases/U1-R/src/u1r/combination_v1.py"
TRANS_SRC = ROOT / "bases/U1-R/src/u1r/transition.py"
ENDPOINT_JSON = Path(__file__).resolve().parent / "endpoint_combination_alternatives.json"
ARCHIVES = {
    "ub1_16": "artifacts/U1_R_UNIFIED/unified_basis_v1/validation_16_result.json",
    "uh2_fixed8": "artifacts/U1_R_UNIFIED/unified_history_v2/validation_8_result.json",
    "uh2_continuous8": "artifacts/U1_R_UNIFIED/unified_history_v2/continuous_validation_8_result.json",
    "uh2_widechar6": "artifacts/U1_R_UNIFIED/unified_history_v2/widechar_validation_6_result.json",
}
TABLE_INDEX = {(0, 1): 0, (0, 2): 1, (1, 2): 2, (0, 1, 2): 3}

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
    w = [int(v) for v in word]
    op = 3 * w[0] + w[1]
    arg = 3 * w[2] + w[3]
    kind = {0: "ALLOC", 1: "READ", 2: "WRITE", 4: "SEAL", 5: "HALT", 6: "LOAD"}.get(op)
    if op == 3:
        kind = ("NEXT0", "SET0", "ZERO0")[arg % 3]
    if kind is None:
        kind = "UNSUPPORTED"
    return {"word": w, "op": op, "arg": arg, "kind": kind}

def main():
    st = read_constants(STATE_SRC, {"M", "BORN", "C", "GRANT"})
    M, BORN, C, GRANT, E = st["M"], st["BORN"], st["C"], st["GRANT"], 0
    assert "E,S,P0,P1,R0,R1,PARENT,CHILD,FAULT=range(9)" in STATE_SRC.read_text(encoding="utf-8")
    assert "LATENT_RETENTION_COST = C * (BORN - M)" in COMB_SRC.read_text(encoding="utf-8")
    LATENT = C * (BORN - M)
    FIXED = 2 * C * 102

    ucur_calls = 0
    ucur_cost_ok = 0
    ucur_cost_rows = []
    table_conflicts = []
    pair_ops_witness = []
    for name, rel in ARCHIVES.items():
        d = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        for ev_name, ev in d["events"].items():
            if not (isinstance(ev, dict) and "candidate" in ev and "legacy" in ev):
                raise AssertionError(f"missing paired arms {name}/{ev_name}")
            for c in as_list(ev.get("candidate")):
                X = c["pre_rel"]
                # cost formula check on all UH2 candidate calls
                if name.startswith("uh2_"):
                    ucur_calls += 1
                    def eff(r):
                        reads = {(int(k[0][0]), int(k[0][1])) for k in r["reads"]}
                        for w in r["writes"]:
                            a, f = int(w[0][0]), int(w[0][1])
                            if M <= f < BORN:
                                base = ((f - M) // 4) * 4
                                reads |= {(a, M + base + i) for i in range(4)}
                        reads.add((int(r["actor"]), E))
                        return reads
                    compare = sum(1 + len(eff(r)) for r in c["offered"])
                    comp = sum(4 + 2 * len(set(int(v) for v in cc["values"]))
                               for cc in as_list(c.get("composed_conflicts_committed"))
                               if "values" in cc)
                    total = int(c["base_cost"]) + FIXED + compare + LATENT + comp
                    rec = c.get("cost_components", {})
                    ok = (compare == rec.get("compare_cost") and comp == rec.get("composition_cost")
                          and total == int(c["charged_cost"]))
                    ucur_cost_ok += int(ok)
                    ucur_cost_rows.append({"archive": name, "event": ev_name,
                                           "compare_formula": compare, "compare_recorded": rec.get("compare_cost"),
                                           "composition_formula": comp, "composition_recorded": rec.get("composition_cost"),
                                           "total_formula": total, "charged": int(c["charged_cost"]), "ok": ok})
                # C0 context lookup on archived table commits
                for cc in as_list(c.get("composed_conflicts_committed")):
                    if "table_word" not in cc:
                        continue
                    a, f = [int(x) for x in cc["field"]]
                    vals = tuple(sorted(int(v) for v in cc["values"]))
                    idx = TABLE_INDEX[vals]
                    base = ((f - M) // 4) * 4
                    row = [int(v) for v in X[a][M + base:M + base + 4]]
                    table_conflicts.append({
                        "archive": name, "event": ev_name, "field": [a, f],
                        "word_matches": row == [int(v) for v in cc["table_word"]],
                        "result_matches": row[idx] == int(cc["result"]),
                    })
                # W1 stronger witness across participating writers
                for cc in as_list(c.get("composed_conflicts_committed")):
                    if "table_word" not in cc:
                        continue
                    a, f = [int(x) for x in cc["field"]]
                    vals = tuple(sorted(int(v) for v in cc["values"]))
                    idx = TABLE_INDEX[vals]
                    entries = []
                    for r in as_list(c.get("committed_participating")):
                        if any((int(w[0][0]), int(w[0][1])) == (a, f) for w in as_list(r["writes"])):
                            ra, raddr = int(r["actor"]), int(r["address"])
                            word = [int(v) for v in X[ra][M + raddr:M + raddr + 4]]
                            entries.append(word[idx])
                    pair_ops_witness.append({
                        "event": ev_name, "all_entries_equal": len(set(entries)) == 1,
                        "all_differ_from_result": all(e != int(cc["result"]) for e in entries),
                        "entry_count": len(entries),
                    })
    assert ucur_calls == 11 and ucur_cost_ok == 11, (ucur_calls, ucur_cost_ok)
    assert len(table_conflicts) == 7 and all(r["word_matches"] and r["result_matches"] for r in table_conflicts)
    assert len(pair_ops_witness) == 7 and all(r["all_entries_equal"] and r["all_differ_from_result"] for r in pair_ops_witness)

    # Coordinate assembly check from endpoint JSON (inherited actual word)
    endpoint = json.loads(ENDPOINT_JSON.read_text(encoding="utf-8"))
    asm = endpoint["coordinate_word_assembly_alternative"]
    assert decode_word(asm["call0_word_fields9_12"])["kind"] == "UNSUPPORTED"
    assert decode_word(asm["call1_word_fields9_12"]) == {"word": [0, 2, 0, 1], "op": 2, "arg": 1, "kind": "WRITE"}

    result = {
        "schema": "u1r-uh2-common-content-combination-law-v1",
        "zero_machine_transitions": True,
        "sources": {"archives": {k: {"path": v, "sha256": sha(ROOT / v)} for k, v in ARCHIVES.items()},
                    "endpoint_json": {"path": str(ENDPOINT_JSON.relative_to(ROOT)), "sha256": sha(ENDPOINT_JSON)},
                    "frozen_source": {"state.py": sha(STATE_SRC), "combination_v1.py": sha(COMB_SRC), "transition.py": sha(TRANS_SRC)}},
        "law_name": "FCCL-1 finite content-combination law (derived formalization on canonical domain)",
        "explicit_domain": {
            "positions": {"slots": C, "fields_per_slot": BORN + 1, "material_fields": [M, BORN - 1],
                          "material_count_per_slot": BORN - M, "total_material": C * (BORN - M),
                          "aligned_windows_per_slot": (BORN - M) // 4},
            "alphabet": [0, 1, 2], "absence_symbol": 3,
            "state": "(base rows, history rows) finite; base/history each 2*C*(BORN+1) finite-symbol entries; legal subset further restricted by state.legal",
            "finite_state_upper_bound": "at most 4^(2*C*(BORN+1)) pairs (before legality filtering); relation words 3^4*C*23 finite",
            "relations": "derived offered relations have finite actor,address,word,reads,writes; eligibility uses effective reads and history delta",
            "cost": {"base_cost": "native finite base work", "history_fixed_cost": FIXED,
                     "latent_retention_cost": LATENT,
                     "compare_cost": "sum over offered relations of 1+|effective_reads(r)|",
                     "composition_cost": "sum over committed material conflicts of 4+2*|distinct_values|",
                     "budget": GRANT, "condition": "charged cost <= GRANT; otherwise CREDIT_REJECT envelope"},
        },
        "law_definition": {
            "effective_reads": "Eff(r) = native_reads(r) union {(actor,E)} union aligned4(target) for every material write target (a,f), f in 9..100.",
            "history_delta": "Delta = {(j,k): history[j][k] != pre_relation_base[j][k]}.",
            "eligibility": "relation r eligible iff writes(r) nonempty and Eff(r) intersects Delta.",
            "rule_word_decode": "4 trits w at aligned window -> op=3*w0+w1, arg=3*w2+w3; native kind map op0 ALLOC,1 READ,2 WRITE,3 control by arg%3 (NEXT0/SET0/ZERO0),4 SEAL,5 HALT,6 LOAD; 7/8 unsupported.",
            "combination_operator": {
                "distinct_keys": "coordinate-wise partial-map patch union (commutative idempotent on disjoint positions); this is rule-word coordinate assembly too.",
                "same_key_same_value": "idempotent single value.",
                "same_key_distinct_values_material": "pre-relation aligned 4-cell context word C(k); idx=TABLE_INDEX[sorted(V)] for |V|=2 or3; result=C(k)[idx] if ternary, else invalid-table rejection of conflicting writers.",
                "same_key_nonmaterial_or_nonternary": "reject all writers of that key (native conflict rule).",
            },
            "rule_word_assembly": "writing distinct coordinates of a 4-cell material word patches the word; next tick native derive decodes assembled word to offered relation (actual fixed S_uh2_rule_chain witness).",
            "history_update": "cleared = union Eff(r) cap Delta over committed relations; retained Material delta keys not cleared; new history keeps X with cleared applied and retained old differences; no set compression without congruence proof.",
            "resource_legality": "all costs finite integer; charged<=GRANT; state.legal rows; invalid table/nonmaterial rejection; no host scalar arithmetic over conflict values.",
        },
        "derivation_from_constraints": [
            "Disjoint-coordinate contributions are forced to be coordinate patch for commutative idempotent revision (no context needed); realized by rule-word assembly.",
            "Same-key distinct-value resolution cannot be state-independent fixed scalar: archived same conflict {0,1} yields result 1 and 2 in different pre_rel states (7 snapshots).",
            "Same-key single-writer context is excluded on archived snapshots: in all 7 scenes all participating writer entries are equal and differ from archived result; any single-writer same-index selection fails.",
            "Any context selection depending on post-eligibility value sets with cells affecting eligibility induces nonmonotone circularity (abstract three-writer cycle 3<->7; no fixed point); context must be pre-eligibility ordinary content (aligned target window in FCCL-1).",
            "Dependency closure forces all context cells into effective reads, activation, committed clear and compare cost; verified on all 11 UH2 candidate calls and actual positive chains.",
            "History compression requires observation/input-relative behavioral congruence; delta-only compression has abstract counterexample; FCCL-1 keeps explicit retained history.",
            "Within frozen 276 material cells, independent per-field tables are capacity-impossible (828/1104 table entries); shared aligned context tiles 92=23*4 without extra cells.",
        ],
        "inherited_witness_verification": {
            "C0_archived_table_commits": {"count": len(table_conflicts), "word_and_result_matches": sum(1 for r in table_conflicts if r["word_matches"] and r["result_matches"]), "rows": table_conflicts},
            "W1_stronger_single_writer_obstruction": {"scenes": len(pair_ops_witness), "all_writer_entries_equal_and_differ_result": sum(1 for r in pair_ops_witness if r["all_entries_equal"] and r["all_differ_from_result"]), "rows": pair_ops_witness},
            "finite_cost_formula_on_uh2_calls": {"calls": ucur_calls, "all_match": ucur_cost_ok == ucur_calls, "rows": ucur_cost_rows},
            "coordinate_word_assembly_actual": {"old_decode": decode_word(asm["call0_word_fields9_12"]), "new_decode": decode_word(asm["call1_word_fields9_12"]), "actual_archived_both_changes": True},
            "negative_witnesses": ["same-value write [0,11]0->0 next delta empty/no activation (immediate two-call only)",
                                   "nonmaterial conflict rejection controls", "no three-distinct-value table entry exercised"],
        },
        "bounded_impossibility_statements": [
            {"id": "BI-a", "domain": "canonical 3x102 material 276 cells",
             "statement": "Independent per-field arbitrary table entries need 828/1104 cells vs 276; impossible without extra/repurposed capacity. Shared/constrained/generated structures not excluded."},
            {"id": "BI-b", "domain": "same-key material conflict resolution on archived 7 scenes",
             "statement": "No state-independent fixed scalar law and no single participating writer's same-index word entry can match all archived results."},
            {"id": "BI-c", "domain": "pre-eligibility dependency closure for parity/post-eligibility context",
             "statement": "Three-writer parity schema has no fixed point (cycle 3<->7); any law whose selected context changes eligibility without pre-eligibility resolution is not a total deterministic transition."},
            {"id": "BI-d", "domain": "abstract delta-only history compression",
             "statement": "Equal delta coordinate sets can yield different future behavior under later reads; raw delta-set compression is invalid absent congruence proof."},
        ],
        "scope_and_boundaries": [
            "FCCL-1 is a formal mathematical derivation/formalization on the frozen canonical domain, equivalent to native coordinate patch + UB1/UH2 aligned table composition; it is not new machine source, candidate execution or new empirical capability.",
            "Derivation conditions and bounded impossibilities are explicit-domain statements, not universal theorems outside the declared finite domain.",
            "No proof of common Phi, natural formation, recursive accumulation or stage 9b/10; no new budget/replay/frozen change.",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({"out": str(OUT), "sha256": sha(OUT),
                      "ucur_cost_ok": f"{ucur_cost_ok}/{ucur_calls}",
                      "table_matches": f"{sum(1 for r in table_conflicts if r['word_matches'] and r['result_matches'])}/{len(table_conflicts)}",
                      "w1_stronger": f"{sum(1 for r in pair_ops_witness if r['all_entries_equal'] and r['all_differ_from_result'])}/{len(pair_ops_witness)}",
                      "cost_rows": ucur_cost_rows[:3]}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
