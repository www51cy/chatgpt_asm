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
REL_SRC = ROOT / "bases/U1-R/src/u1r/relations.py"
PHYS_SRC = ROOT / "bases/U1-R/src/u1r/physics.py"
UH2_SRC = ROOT / "bases/U1-R/src/u1r/unified_history_v2.py"
UB1_SRC = ROOT / "bases/U1-R/src/u1r/unified_basis_v1.py"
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
    refinement = {"uh2_activation_rows": 0, "uh2_activation_mismatches": 0,
                  "uh2_activation_key_mismatches": 0, "uh2_activation_schema_errors": 0,
                  "uh2_delta_calls": 0, "uh2_delta_mismatches": 0,
                  "uh2_clear_calls": 0, "uh2_clear_mismatches": 0,
                  "offered_decode_total": 0, "offered_decode_kind_mismatches": 0,
                  "offered_decode_by_archive": {}}
    for name, rel in ARCHIVES.items():
        d = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        for ev_name, ev in d["events"].items():
            if not (isinstance(ev, dict) and "candidate" in ev and "legacy" in ev):
                raise AssertionError(f"missing paired arms {name}/{ev_name}")
            for c in as_list(ev.get("candidate")):
                X = c["pre_rel"]
                # decode all offered relation words from pre_rel
                decode_scope = refinement["offered_decode_by_archive"].setdefault(
                    name, {"total": 0, "mismatches": 0})
                for r in as_list(c.get("offered")):
                    ra, raddr = int(r["actor"]), int(r["address"])
                    word = [int(v) for v in X[ra][M + raddr:M + raddr + 4]]
                    refinement["offered_decode_total"] += 1
                    decode_scope["total"] += 1
                    if decode_word(word)["kind"] != r["kind"]:
                        refinement["offered_decode_kind_mismatches"] += 1
                        decode_scope["mismatches"] += 1
                def eff_impl(r):
                    reads = {(int(k[0][0]), int(k[0][1])) for k in r["reads"]}
                    for w in r["writes"]:
                        a, f = int(w[0][0]), int(w[0][1])
                        if M <= f < BORN:
                            base = ((f - M) // 4) * 4
                            reads |= {(a, M + base + i) for i in range(4)}
                    reads.add((int(r["actor"]), E))
                    return reads
                # UH2 strict schema, independently recomputed delta, full activation support and clear
                if name.startswith("uh2_"):
                    for req in ("history_before", "delta", "activation", "offered",
                                "latent_cleared", "committed_participating", "status"):
                        if req not in c:
                            raise AssertionError(f"missing {req} in {name}/{ev_name}")
                    hb = c["history_before"]
                    if not (isinstance(hb, list) and len(hb) == C and all(len(row) == BORN + 1 for row in hb)):
                        raise AssertionError(f"bad history_before in {name}/{ev_name}")
                    delta_calc = {}
                    for j in range(C):
                        for k in range(BORN + 1):
                            hv, xv = int(hb[j][k]), int(X[j][k])
                            if hv != xv:
                                delta_calc[(j, k)] = (hv, xv)
                    delta_arch = {}
                    for d in c["delta"]:
                        dk = (int(d[0][0]), int(d[0][1]))
                        if dk in delta_arch:
                            raise AssertionError(f"duplicate delta key {dk}")
                        delta_arch[dk] = (int(d[1]), int(d[2]))
                    refinement["uh2_delta_calls"] += 1
                    if delta_calc != delta_arch:
                        refinement["uh2_delta_mismatches"] += 1
                    delta_keys = set(delta_calc)
                    act_arch_rows = c["activation"]
                    offered_map = {(int(r["actor"]), int(r["address"])): r for r in c["offered"]}
                    if len(act_arch_rows) != len(c["offered"]):
                        refinement["uh2_activation_schema_errors"] += 1
                    act_arch = {}
                    for a in act_arch_rows:
                        if len(a) != 4:
                            refinement["uh2_activation_schema_errors"] += 1
                            continue
                        akey = (int(a[0]), int(a[1]))
                        if akey in act_arch:
                            refinement["uh2_activation_schema_errors"] += 1
                        support = {}
                        for item in a[2]:
                            kk = (int(item[0][0]), int(item[0][1]))
                            if kk in support:
                                refinement["uh2_activation_schema_errors"] += 1
                            support[kk] = (int(item[1]), int(item[2]))
                        act_arch[akey] = {"support": support, "decision": a[3]}
                    if set(act_arch) != set(offered_map):
                        refinement["uh2_activation_schema_errors"] += 1
                    for key, r in offered_map.items():
                        keys = eff_impl(r) & delta_keys
                        expected_support = {k: delta_calc[k] for k in keys}
                        dec = bool(as_list(r.get("writes")) and keys)
                        row = act_arch.get(key)
                        refinement["uh2_activation_rows"] += 1
                        if row is None:
                            refinement["uh2_activation_schema_errors"] += 1
                            refinement["uh2_activation_mismatches"] += 1
                            continue
                        if row["support"] != expected_support:
                            refinement["uh2_activation_key_mismatches"] += 1
                        if row["decision"] is not dec or row["decision"] != dec:
                            refinement["uh2_activation_mismatches"] += 1
                    cleared = set()
                    if c["status"] == "COMMIT":
                        for r in as_list(c["committed_participating"]):
                            cleared |= eff_impl(r) & delta_keys
                    arch_clear = {(int(k[0]), int(k[1])) for k in c["latent_cleared"]}
                    refinement["uh2_clear_calls"] += 1
                    if cleared != arch_clear:
                        refinement["uh2_clear_mismatches"] += 1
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
    assert refinement["uh2_activation_mismatches"] == 0
    assert refinement["uh2_activation_key_mismatches"] == 0
    assert refinement["uh2_activation_schema_errors"] == 0
    assert refinement["uh2_activation_rows"] == 24
    assert refinement["uh2_delta_mismatches"] == 0 and refinement["uh2_delta_calls"] == 11
    assert refinement["uh2_clear_mismatches"] == 0 and refinement["uh2_clear_calls"] == 11
    assert refinement["offered_decode_kind_mismatches"] == 0 and refinement["offered_decode_total"] == 40
    assert len(table_conflicts) == 7 and all(r["word_matches"] and r["result_matches"] for r in table_conflicts)
    assert len(pair_ops_witness) == 7 and all(r["all_entries_equal"] and r["all_differ_from_result"] for r in pair_ops_witness)

    # Coordinate assembly check from endpoint JSON (inherited actual word)
    endpoint = json.loads(ENDPOINT_JSON.read_text(encoding="utf-8"))
    asm = endpoint["coordinate_word_assembly_alternative"]
    assert decode_word(asm["call0_word_fields9_12"])["kind"] == "UNSUPPORTED"
    assert decode_word(asm["call1_word_fields9_12"]) == {"word": [0, 2, 0, 1], "op": 2, "arg": 1, "kind": "WRITE"}

    result = {
        "schema": "u1r-uh2-common-content-combination-law-v3-aud495-499",
        "zero_machine_transitions": True,
        "sources": {"archives": {k: {"path": v, "sha256": sha(ROOT / v)} for k, v in ARCHIVES.items()},
                    "endpoint_json": {"path": str(ENDPOINT_JSON.relative_to(ROOT)), "sha256": sha(ENDPOINT_JSON)},
                    "frozen_source": {"state.py": sha(STATE_SRC), "combination_v1.py": sha(COMB_SRC),
                                      "transition.py": sha(TRANS_SRC), "relations.py": sha(REL_SRC),
                                      "physics.py": sha(PHYS_SRC), "unified_history_v2.py": sha(UH2_SRC),
                                      "unified_basis_v1.py": sha(UB1_SRC)}},
        "law_name": "FCCL-1 descriptive finite content-combination specification (not proven genuine common primitive or native refinement)",
        "explicit_domain": {
            "status": "restricted finite projection, not full World domain",
            "positions": {"slots": C, "fields_per_slot": BORN + 1, "material_fields": [M, BORN - 1],
                          "material_count_per_slot": BORN - M, "total_material": C * (BORN - M),
                          "aligned_windows_per_slot": (BORN - M) // 4},
            "material_alphabet": [0, 1, 2, 3], "hole_symbol": 3, "absent_token": "0x110000",
            "hole_vs_absent_note": "HOLE=3 is state absence/non-value; ABSENT=0x110000 is a tape token. They are distinct and cannot be conflated.",
            "field_ranges_from_state_legal": {
                "E": "0..2^32-1 (MAX_EPOCH=2^32-1)", "S": "0..3 (4 states)",
                "P0,P1": "0..91 each", "R0,R1": "0..3 each",
                "PARENT,CHILD": "0 or handle <2^41 with slot/epoch constraints",
                "FAULT": "0 or 1", "material fields 9..100": "0..3 each (92 fields)",
                "BORN": "0..tick", "tick": "0..2^64-1",
                "tape": "tuple of valid tokens: ABSENT or Unicode scalar; length unbounded across worlds",
                "profile": "{compat, unified}; cursor 0..len(tape); credit 0..GRANT",
            },
            "declared_restricted_finite_domain": "Fix profile=unified, one fixed finite tape of length L, fixed tick bound T<2^64, cursor 0..L, credit 0..GRANT, legal rows and legal history with epoch difference base.E-history.E in {0,1}. On this restricted domain the field-specific product is finite; full worlds over arbitrary tapes/lengths are NOT uniformly finite. This finite subset is not necessarily invariant under successor at T or under EOF/physical boundary, and no closure is claimed.",
            "material_projection_bound_note": "Correct material projection (base+history material cells) is 4^(2*C*92)=4^552 (2*3*92=552 material entries); this bounds only the material projection, not the full state-domain cardinality. Control/meta fields have larger finite ranges and full worlds include unbounded tape lengths.",
            "legality_epoch": "state.legal(rows,tick) enforces full shapes/ranges/HOLE/status/reference constraints; HistoryWorld requires legal(history,tick) and 0<=base.E-history.E<=1 per slot. FCCL-1 below is a descriptive slice and does not prove legality/epoch closure for all states.",
            "relations": "derived offered relations have finite actor,address,word,reads,writes; eligibility uses effective reads and history delta",
            "cost": {"base_cost": "native base work taken as recorded for archived checks, NOT derived by FCCL-1",
                     "history_fixed_cost": FIXED, "latent_retention_cost": LATENT,
                     "compare_cost": "sum over offered relations of 1+|effective_reads(r)|",
                     "composition_cost": "sum over committed material conflicts of 4+2*|distinct_values|",
                     "budget": GRANT,
                     "commit_condition": "On COMMIT calls: requested=base_cost+612+compare+composition<=GRANT, charged=requested; verified on 11 archived COMMIT calls with archived base_cost.",
                     "credit_reject_branches": "Source _evolve_uh2: raw_total=base+612+compare+276. If raw_total>GRANT: status CREDIT_REJECT, requested=raw_total, charged=base+612+276 (compare and composition excluded, compare_charged false). Else preparation composition_cost computed from eligible; if raw_total+composition_cost>GRANT: status CREDIT_REJECT, requested=raw_total+composition_cost, charged=base+612+276, composition charged 0. If <=GRANT then composed; requested composition cost can differ from committed conflict cost on non-COMMIT/rejected conflicts. Not generally proved by 11 COMMIT calls.",
                     "other_boundaries": "EOF (cursor==len(tape) physical raises EOFError), CREDIT_REJECT, invalid/nonmaterial/nonternary conflict rejection and legality failures require separate handling; FCCL-1 does not prove totality or general cost law."},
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
            "Assuming preservation of each distinct-coordinate contribution, disjoint-coordinate contributions combine by coordinate patch; commutativity/idempotence alone does not force this (constant empty-map counterexample). Actual rule-word assembly realizes the patch-preserving mode.",
            "Same-key distinct-value resolution cannot be state-independent fixed scalar: archived same conflict {0,1} yields result 1 and 2 in different pre_rel states (7 snapshots).",
            "Same-key single-writer context is excluded on archived snapshots: in all 7 scenes all participating writer entries are equal and differ from archived result; any single-writer same-index selection fails.",
            "Post-eligibility context selection does not universally force cycles: monotone/stratified rules can be total. The parity-specific abstract three-writer schema has no fixed point (cycle 3<->7); FCCL-1 chooses pre-eligibility context for this descriptive slice only.",
            "For the current UH2 implementation, dependency closure uses actual read semantics: context cells of material write targets enter effective reads, activation, committed clear and compare cost; verified on all 11 archived UH2 COMMIT calls but not a universal necessity for all possible laws.",
            "History compression requires observation/input-relative behavioral congruence; delta-only compression has abstract counterexample; FCCL-1 keeps explicit retained history.",
            "Within frozen 276 material cells, independent per-field tables are capacity-impossible (828/1104 table entries); shared aligned context tiles 92=23*4 without extra cells.",
        ],
        "bounded_archive_refinement_checks": {
            "activation_rows_recomputed": refinement["uh2_activation_rows"],
            "activation_decision_mismatches": refinement["uh2_activation_mismatches"],
            "activation_support_key_mismatches": refinement["uh2_activation_key_mismatches"],
            "activation_schema_errors": refinement["uh2_activation_schema_errors"],
            "delta_calls_recomputed_from_history_before_and_pre_rel": refinement["uh2_delta_calls"],
            "delta_coordinate_and_old_new_value_mismatches": refinement["uh2_delta_mismatches"],
            "clear_calls_recomputed": refinement["uh2_clear_calls"],
            "clear_mismatches": refinement["uh2_clear_mismatches"],
            "offered_decode_total_all_archives": refinement["offered_decode_total"],
            "offered_decode_kind_mismatches": refinement["offered_decode_kind_mismatches"],
            "offered_decode_by_archive": refinement["offered_decode_by_archive"],
            "scope": "UH2 activation/delta/clear exact support checks on 11 archived COMMIT calls plus decode on all four archives including UB1 (40 offered); bounded empirical/descriptive correspondence, not general native refinement proof. UB1 has separate schema/cost/history; widechar physics.widened law not formalized; legality/epoch/EOF/rejection paths not proven.",
        },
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
            "FCCL-1 is a descriptive specification packaging patch, aligned table, decoder, activation/clear and conditional cost on a restricted finite projection; it is not proof of a genuine common primitive, general native refinement, new machine source, candidate execution or new empirical capability.",
            "Wide-character physics.widened input law is not formalized here; history update legality/epoch handling is stated only partially; source legality/EOF/rejection paths and base_cost derivation remain outside the verified slice.",
            "Derivation conditions and bounded impossibilities are explicit-domain statements, not universal theorems outside the declared restricted domain.",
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
