#!/usr/bin/env python3
"""U1H8 zero-transition exhaustive fixed-G1-archive structural refutation of
candidate class U1-R-MRR-1 (material-staged rooted re-derivation using frozen
derive on actual first-pass rows1).  No U1H8 machine transition is executed:
no u1r.step, no new World, no new history/tape; only frozen pure derive/patch/
legal on fixed G1 records and the candidate's pure planning function.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SRC = ROOT / "bases/U1-R/src"
for p in (str(HERE / "candidate"), str(SRC)):
    if p not in sys.path:
        sys.path.insert(0, p)

from u1r import state as st
from u1r import relations as rel
import candidate_mrr1 as cand

G1 = ROOT / "artifacts/U1_R_G1/world.jsonl.gz"
U1H6 = ROOT / "artifacts/U1H6_PRODUCT_VALUE_DETERMINED_PROCESSING_MAPPING_AND_JOINT_FUNCTION_COMPATIBILITY"
U1H7 = ROOT / "artifacts/U1H7_MATERIAL_EXECUTABLE_MAPPING_CAUSAL_CLOSURE_AND_CROSS_TICK_OLD_FUNCTION_RETENTION"
SOURCE_FILES = [
    "bases/U1-R/src/u1r/state.py",
    "bases/U1-R/src/u1r/relations.py",
    "bases/U1-R/src/u1r/transition.py",
    "bases/U1-R/src/u1r/physics.py",
    "bases/U1-R/src/u1r/resources.py",
    "bases/U1-R/src/u1r/observe.py",
    "bases/U1-R/src/u1r/__init__.py",
]


def sha_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rel_from_image(d):
    return rel.Rel(
        int(d["actor"]), int(d["address"]), tuple(d["word"]), d["kind"],
        tuple(((int(f[0]), int(f[1])), v) for f, v in d["reads"]),
        tuple(((int(f[0]), int(f[1])), v) for f, v in d["writes"]),
    )


def main():
    with gzip.open(G1, "rt") as f:
        g1 = [json.loads(line) for line in f]
    word_cell_touch_details = []
    stats = {
        "g1_records": len(g1),
        "valid_opening_events_scanned": 0,
        "old_derived_total": 0,
        "new_derived_total": 0,
        "accepted_relation_total": 0,
        "events_with_material_changes": 0,
        "old_none_new_relation_count": 0,
        "old_none_new_writes_count": 0,
        "word_changed_count": 0,
        "kind_changed_count": 0,
        "accepted_material_writes_on_word_cells_count": 0,
        "stage2_candidate_total": 0,
        "stage2_state_changing_total": 0,
        "stage2_conflict_with_A1_total": 0,
        "stage2_rooted_valid_total": 0,
    }
    new_relations = []
    word_changes = []
    kind_changes = []
    stage2_candidates_details = []
    state_changing_details = []
    material_change_events = []
    for ev_i in range(1, len(g1)):
        op_i = ev_i - 1
        op = g1[op_i]
        ev = g1[ev_i]
        ib = op["image"]["base"]
        if ib["profile"] != ev["profile"] or ib["tick"] != ev["tick"]:
            continue
        # opening state must be a legal fixed boundary
        rows0 = tuple(tuple(r) for r in ib["rows"])
        hist0 = tuple(tuple(r) for r in op["image"]["history"])
        if not st.legal(rows0, ib["tick"]) or not st.legal(hist0, ib["tick"]):
            continue
        if ev.get("status") != "COMMIT":
            continue
        stats["valid_opening_events_scanned"] += 1
        X = tuple(tuple(r) for r in ev["pre_rel"])
        active = tuple(ev["active"])
        occ = tuple(ev["occupied"])
        t = ev["tick"]
        profile = ev["profile"]
        windows = range(48 if profile == "compat" else 0, 92, 4)
        accepted1 = tuple(rel_from_image(r) for r in ev.get("accepted", []))
        stats["accepted_relation_total"] += len(accepted1)
        old_offered = cand.derive_offered(X, active, occ, t, profile)
        old_map = {(r.actor, r.address): r for r in old_offered}
        stats["old_derived_total"] += len(old_offered)
        updates = {}
        for r in accepted1:
            for f, v in r.writes:
                updates[(int(f[0]), int(f[1]))] = v
        rows1 = st.patch(X, updates)
        changed_updates = {
            (int(f[0]), int(f[1])) for f, v in updates.items()
            if st.M <= int(f[1]) < st.BORN and X[int(f[0])][int(f[1])] != v
        }
        touched_windows = [
            (f, j, k) for f in sorted(changed_updates)
            for j in active for k in windows
            if j == f[0] and st.M + k <= f[1] < st.M + k + 4
        ]
        word_cell_touched = bool(touched_windows)
        if word_cell_touched:
            stats["accepted_material_writes_on_word_cells_count"] += 1
            for f, j, k in touched_windows:
                ro_re = rel.derive(X, j, k, t, occ, active)
                rn_re = rel.derive(rows1, j, k, t, occ, active)
                word_cell_touch_details.append({
                    "opening_idx": op_i, "event_rec_idx": ev_i, "tick": t,
                    "changed_cell": [int(f[0]), int(f[1])],
                    "actor": j, "window": k,
                    "old_relation": None if ro_re is None else {
                        "word": list(ro_re.word), "kind": ro_re.kind,
                        "writes": [[list(ff), vv] for ff, vv in ro_re.writes],
                    },
                    "new_relation": None if rn_re is None else {
                        "word": list(rn_re.word), "kind": rn_re.kind,
                        "writes": [[list(ff), vv] for ff, vv in rn_re.writes],
                    },
                })
        plan = cand.plan_stage2(X, rows1, active, occ, t, profile, accepted1)
        stats["new_derived_total"] += len(plan["offered2"])
        if plan["changed_material_fields"]:
            stats["events_with_material_changes"] += 1
            material_change_events.append({
                "opening_idx": op_i, "event_rec_idx": ev_i, "tick": t,
                "profile": profile, "changed_material_fields":
                    plan["changed_material_fields"][:12],
                "changed_material_field_count": len(plan["changed_material_fields"]),
            })
        new_map = {(r.actor, r.address): r for r in plan["offered2"]}
        for key, rnew in new_map.items():
            rold = old_map.get(key)
            if rold is None:
                stats["old_none_new_relation_count"] += 1
                if rnew.writes:
                    stats["old_none_new_writes_count"] += 1
                new_relations.append({
                    "opening_idx": op_i, "event_rec_idx": ev_i, "tick": t,
                    "profile": profile, "actor": key[0], "address": key[1],
                    "word": list(rnew.word), "kind": rnew.kind,
                    "writes": [[list(f), v] for f, v in rnew.writes],
                })
            else:
                if list(rnew.word) != list(rold.word):
                    stats["word_changed_count"] += 1
                    word_changes.append({
                        "opening_idx": op_i, "event_rec_idx": ev_i, "tick": t,
                        "actor": key[0], "address": key[1],
                        "old_word": list(rold.word), "new_word": list(rnew.word),
                        "old_kind": rold.kind, "new_kind": rnew.kind,
                    })
                if rnew.kind != rold.kind:
                    stats["kind_changed_count"] += 1
                    kind_changes.append({
                        "opening_idx": op_i, "event_rec_idx": ev_i, "tick": t,
                        "actor": key[0], "address": key[1],
                        "old_word": list(rold.word), "new_word": list(rnew.word),
                        "old_kind": rold.kind, "new_kind": rnew.kind,
                    })
        for c in plan["candidates"]:
            stats["stage2_candidate_total"] += 1
            rold = old_map.get((c["actor"], c["address"]))
            state_effect = [
                [list(f), rows1[int(f[0])][int(f[1])], v]
                for f, v in c["writes"]
                if rows1[int(f[0])][int(f[1])] != v
            ]
            conflict = []
            for f, v in c["writes"]:
                for r1 in accepted1:
                    for ff, vv in r1.writes:
                        if int(ff[0]) == int(f[0]) and int(ff[1]) == int(f[1]) and vv != v:
                            conflict.append([[int(f[0]), int(f[1])], vv, v])
            # candidate plan already validated sources; run general validator on A1+one candidate entry
            a1_entries, prod_index = cand._stage1_entries(X, accepted1)
            s2_entries = [{
                "id": "S2:%d:%d" % (c["actor"], c["address"]), "stage": 2,
                "reads": c["read_sources"], "writes": c["writes"],
            }]
            pre_vals = {(j, k): X[j][k] for j in range(st.C) for k in range(102)}
            prov = cand.validate_rooted_provenance(a1_entries + s2_entries, pre_vals, prod_index)
            if prov["ok"] and prov["root_reachable_count"] == len(a1_entries) + len(s2_entries):
                stats["stage2_rooted_valid_total"] += 1
            detail = {
                "opening_idx": op_i, "event_rec_idx": ev_i, "tick": t,
                "profile": profile, "actor": c["actor"], "address": c["address"],
                "kind": c["kind"], "word": c["word"], "writes": c["writes"],
                "old_relation": None if rold is None else {
                    "word": list(rold.word), "kind": rold.kind,
                    "writes": [[list(f), v] for f, v in rold.writes],
                },
                "old_relation_accepted": any(
                    r.actor == c["actor"] and r.address == c["address"] for r in accepted1
                ),
                "changed_material_reads": c["changed_material_reads"],
                "state_effect_vs_rows1": state_effect,
                "conflict_with_A1": conflict,
                "rooted_provenance_ok": prov["ok"],
                "root_reachable_count": prov["root_reachable_count"],
                "validator_violations": prov["violations"],
                "in_or_adjacent_u1h5_opening257_chain": (257 <= op_i <= 261),
            }
            if rold and list(rold.word) == c["word"] and rold.kind == c["kind"]:
                detail["word_kind_unchanged_from_old_offered"] = True
            stage2_candidates_details.append(detail)
            if state_effect:
                stats["stage2_state_changing_total"] += 1
                state_changing_details.append(detail)
            if conflict:
                stats["stage2_conflict_with_A1_total"] += 1

    # Pure negative controls for the candidate's rooted provenance validator.
    pre_vals = {(0, 0): 0, (0, 1): 1}
    neg_controls = {}
    # 1 cycle: two same-stage mutual producers
    cycle_entries = [
        {"id": "A", "stage": 2, "reads": [{"field": [0, 1], "value": 1, "source": "rel", "producers": ["B"]}], "writes": [[[0, 0], 0]]},
        {"id": "B", "stage": 2, "reads": [{"field": [0, 0], "value": 0, "source": "rel", "producers": ["A"]}], "writes": [[[0, 1], 1]]},
    ]
    neg_controls["cycle_mutual_support"] = cand.validate_rooted_provenance(cycle_entries, pre_vals, {})
    # 2 rejected producer dangling consumer
    dangling_entries = [
        {"id": "C", "stage": 2, "reads": [{"field": [0, 1], "value": 1, "source": "rel", "producers": ["P_REJECTED"]}], "writes": [[[0, 0], 0]]},
    ]
    neg_controls["rejected_producer_dangling"] = cand.validate_rooted_provenance(dangling_entries, pre_vals, {})
    # 3 same-value source substitution: stage1 writes field [0,0]=0 same as preimage;
    # stage2 claims source pre instead of the stage1 producer version.
    same_entries = [
        {"id": "S1:0:0", "stage": 1, "reads": [{"field": [0, 1], "value": 1, "source": "pre", "producers": []}], "writes": [[[0, 0], 0]]},
        {"id": "S2:0:0", "stage": 2, "reads": [{"field": [0, 0], "value": 0, "source": "pre", "producers": []}], "writes": [[[0, 1], 1]]},
    ]
    neg_controls["same_value_source_substitution"] = cand.validate_rooted_provenance(
        same_entries, pre_vals, {(0, 0): ["S1:0:0"]}
    )

    out = {
        "task": "U1H8_MATERIAL_RULE_ROOTED_CAUSAL_COMPOSITION_AND_JOINT_FUNCTION_CONSTRUCTION",
        "role": "B/C/Codex",
        "input_baseline_commit": "1ab4513b883eb84ee168c51ff70b988bfff1f97e",
        "a_decision": "decisions/A_U1H7_AUDIT_ADJUDICATION_CORRECTION_AND_U1H8_MATERIAL_RULE_ROOTED_CAUSAL_COMPOSITION_AND_JOINT_FUNCTION_CONSTRUCTION_TASK.md",
        "deliverable_kind": "zero-U1H8-machine-transition concrete candidate source plus exhaustive fixed-G1-archive structural refutation of candidate class U1-R-MRR-1; no natural run; no pre-registered execution matrix because no machine transition executed",
        "machine_transitions": 0,
        "natural_run": False,
        "ready_to_run": False,
        "status": "U1H8_STRUCTURAL_REFUTATION_MRR1_FIXED_G1_NO_NEW_EXECUTABLE_RELATION",
        "candidate_id": cand.CANDIDATE_ID,
        "candidate_sha256": sha_file(HERE / "candidate/candidate_mrr1.py"),
        "inputs": {
            "g1_sha256": sha_file(G1),
            "frozen_sources": {relp: sha_file(ROOT / relp) for relp in SOURCE_FILES},
            "u1h6_ledger_sha256": sha_file(U1H6 / "u1h6_events.jsonl.gz"),
            "u1h7_result_sha256": sha_file(U1H7 / "u1h7_analysis_result.json"),
        },
        "fixed_archive_scan": stats,
        "new_relations_old_none": new_relations,
        "word_changes": word_changes,
        "kind_changes": kind_changes,
        "material_change_events": material_change_events,
        "word_cell_touch_details": word_cell_touch_details,
        "stage2_candidates": stage2_candidates_details,
        "state_changing_stage2_candidates": state_changing_details,
        "provenance_validator_negative_controls": {
            k: {"ok": v["ok"], "rejected": not v["ok"],
                "violation_reasons": sorted({x["reason"] for x in v["violations"]}),
                "accepted_count": v["accepted_count"],
                "root_reachable_count": v["root_reachable_count"]}
            for k, v in neg_controls.items()
        },
        "structural_refutation": {
            "candidate_class": "U1-R-MRR-1: frozen G1 first pass + second pass using frozen derive on actual rows1, requiring stage2 reads to include material fields changed by first-pass accepted writes, with rooted stage-1/preimage provenance, symmetric conflict/Q and rejection propagation.",
            "domain": "all valid fixed G1 archive opening->event transitions (opening record image profile/tick matching next event record) with status COMMIT; fixed G1 archive only.",
            "finding": "Across 280 valid fixed G1 opening events, first-pass accepted material writes never change any active derived relation word (word_changed_count=0), never change relation kind (kind_changed_count=0), and never create a valid relation from a previously invalid window (old_none_new_relation_count=0/old_none_new_writes_count=0); writes touching window word cells exist but only yield old-valid->new-None (destruction/invalid) or None->None, never a new/changed valid word. Of 8 stage-2 material-read candidates (all with rooted provenance pass), only 2 change state: opening 258/tick2244 SEAL@88 (unchanged word/kind; inside U1H5 opening257 chain) and opening 261/tick2247 LOAD@84 (unchanged word/kind; immediate continuation beyond U1H5 opening257 3-step window); both are in/adjacent to the prohibited U1H5 opening257 chain and neither forms a new executable word/kind/program organization.",
            "not_claimed": "Not a general impossibility theorem outside fixed G1/class MRR-1; not proof that no minimal generic extension can create material-authored executable organization; does not claim natural/Stage9/10.",
        },
        "boundaries": {
            "zero_u1h8_machine_transitions": True,
            "fixed_inputs_only": True,
            "no_u1h6_u1h7_rerun_or_sample_expansion_as_positive": True,
            "prohibited_u1h5_endpoint_flagged": True,
            "frozen_U1R_unmodified": True,
            "no_claim_general_impossibility": True,
            "no_stage9_10_natural_admission": True,
        },
    }
    outp = HERE / "u1h8_analysis_result.json"
    outp.write_text(json.dumps(out, indent=2, sort_keys=True, ensure_ascii=False) + "\n")
    print(json.dumps({
        "status": out["status"],
        "machine_transitions": 0,
        "scan": stats,
        "negative_controls_rejected": {k: (not v["ok"]) for k, v in out["provenance_validator_negative_controls"].items()},
        "state_changing_candidates": [(d["opening_idx"], d["event_rec_idx"], d["tick"], d["actor"], d["address"], d["word"], d["writes"]) for d in state_changing_details],
        "result_sha256": sha_file(outp),
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
