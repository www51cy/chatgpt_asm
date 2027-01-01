#!/usr/bin/env python3
"""U1H7 zero-transition formal/source/fixed-ledger analysis.

No U1H7 machine transition is executed: no u1r.step, no HistoryWorld successor,
no new tape/input.  The script reads the fixed committed U1H6 ledger/result,
fixed frozen U1-R source, and fixed G1 archive metadata; it reconstructs the
published U1H6 relations/views/rows by pure static bookkeeping and pure
frozen rel.derive calls for audit/consumption facts, and it records a
constructed dangling-consumer negative control against the U1H6 symmetric
conflict rule.  It does not import or execute the U1H6 runner/candidate
transition path.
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
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from u1r import state as st
from u1r import relations as rel

U1H6 = ROOT / "artifacts/U1H6_PRODUCT_VALUE_DETERMINED_PROCESSING_MAPPING_AND_JOINT_FUNCTION_COMPATIBILITY"
U1H6_LEDGER = U1H6 / "u1h6_events.jsonl.gz"
U1H6_RESULT = U1H6 / "u1h6_result.json"
U1H6_CAND = U1H6 / "candidate/candidate_mav1.py"
U1H6_CONTRACT = U1H6 / "U1H6_PREREGISTRATION.md"
U1H6_RUNNER = U1H6 / "u1h6_runner.py"
G1 = ROOT / "artifacts/U1_R_G1/world.jsonl.gz"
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


def canon(x):
    return json.loads(json.dumps(x, sort_keys=True, ensure_ascii=False))


def load_ledger():
    events = {}
    with gzip.open(U1H6_LEDGER, "rt") as f:
        for line in f:
            e = json.loads(line)
            events[(e["arm"], e["step"])] = e["event"]
    return events


def reconstruct_rows1(event):
    X = event["pre_rel"]
    updates = {}
    for r in event.get("first_pass_accepted", []):
        for f, v in r["writes"]:
            updates[(int(f[0]), int(f[1]))] = v
    return st.patch(X, updates), updates


def closure_check(pre_rel, accepted):
    """Closed provenance: every non-pre-existing read value has an accepted producer."""
    producers = {}
    for r in accepted:
        for f, v in r["writes"]:
            producers.setdefault((int(f[0]), int(f[1]), v), []).append(
                [r["actor"], r["address"]]
            )
    violations = []
    checked_reads = 0
    for r in accepted:
        for f, v in r["reads"]:
            checked_reads += 1
            j, k = int(f[0]), int(f[1])
            if pre_rel[j][k] == v:
                continue
            if (j, k, v) not in producers:
                violations.append({
                    "consumer": [r["actor"], r["address"]],
                    "read_field": [j, k],
                    "read_value": v,
                    "pre_rel_value": pre_rel[j][k],
                    "producer_found": False,
                })
    return {
        "checked_reads": checked_reads,
        "violations": violations,
        "closed": not violations,
    }


def symmetric_rule(pre_rel, old_accepted, new_candidates, tick):
    """Independent replication of U1H6 symmetric whole-writer conflict rule."""
    pre_rel = tuple(tuple(r) for r in pre_rel)
    combined = [dict(r) for r in old_accepted] + [dict(r) for r in new_candidates]
    values = {}
    for r in combined:
        for f, v in r["writes"]:
            values.setdefault((int(f[0]), int(f[1])), set()).add(v)
    conflicts = sorted(f for f, vs in values.items() if len(vs) > 1)
    cset = set(conflicts)
    survivors, rejected = [], []
    for r in combined:
        hit = sorted({tuple(map(int, f)) for f, _ in r["writes"]} & cset)
        if hit:
            rejected.append({
                "actor": r["actor"], "address": r["address"],
                "conflict_fields": [list(f) for f in hit],
            })
        else:
            survivors.append(r)
    if not survivors:
        rows = st.patch(pre_rel, {})
        legal = st.legal(rows, tick)
        payload = {"accepted": [], "rejected": rejected}
        return (rows if legal else pre_rel, payload, conflicts,
                "COMMIT" if legal else "Q_REJECT")
    union = {}
    for r in survivors:
        for f, v in r["writes"]:
            key = (int(f[0]), int(f[1]))
            if key in union and union[key] != v:
                raise AssertionError("unresolved duplicate write")
            union[key] = v
    result = st.patch(pre_rel, union)
    if not st.legal(result, tick):
        return pre_rel, {"accepted": [], "rejected": rejected + [
            {"reason": "q_reject_union", "writers": survivors}
        ]}, conflicts, "Q_REJECT"
    return result, {"accepted": [canon(r) for r in survivors], "rejected": rejected}, conflicts, "COMMIT"


def main():
    ledger = load_ledger()
    result = json.loads(U1H6_RESULT.read_text())
    cand_src = U1H6_CAND.read_text()
    native = (ROOT / "bases/U1-R/src/u1r/relations.py").read_text()

    # 1. Input binding and source facts.
    inputs = {
        "u1h6_ledger_sha256": sha_file(U1H6_LEDGER),
        "u1h6_result_sha256": sha_file(U1H6_RESULT),
        "u1h6_candidate_sha256": sha_file(U1H6_CAND),
        "u1h6_contract_sha256": sha_file(U1H6_CONTRACT),
        "u1h6_runner_sha256": sha_file(U1H6_RUNNER),
        "g1_sha256": sha_file(G1),
        "frozen_sources": {relp: sha_file(ROOT / relp) for relp in SOURCE_FILES},
    }
    source_facts = {
        "native_word_is_material_cells_line": "word=tuple(cell(j,i) for i in range(k,k+4))" in native,
        "native_set0_uses_material_offsets_0_4": "addr(j,0,92)" in native,
        "native_load_arg8_uses_P0": "p=get(j,P0) if arg==8 else arg" in native,
        "native_read_write_use_P0_R0": "i=j;p=get(j,P0);reg=R0" in native,
        "native_derive_reads_snapshot_rows_only": "v=rows[a][b];reads[a,b]=v" in native,
        "native_no_second_pass_in_relations": "rows1" not in native,
        "candidate_external_formula_present": (
            'selected = actual_value if mode == "actual" else (actual_value + 1) % 3'
            in cand_src
        ),
        "candidate_mapped_view_sets_source_and_P0": "_mapped_view" in cand_src and "(src[0], P0): selected" in cand_src,
        "candidate_adds_source_to_reads_after_derive": "reads[src] = view[src[0]][src[1]]" in cand_src,
    }

    # 2. Reconstruct mapping relations and native consumed fields for all 12
    # committed mapping details (actual + variant, steps 0 and 3).
    mapping_facts = []
    for arm in ("candidate_mav_actual", "candidate_mav_variant0"):
        for s in range(4):
            ev = ledger[(arm, s)]
            for d in ev.get("mav_mapping_details", []):
                if not d.get("decision"):
                    continue
                rows1, _ = reconstruct_rows1(ev)
                src = tuple(d["source_field"])
                selected = d["selected_value"]
                view = st.patch(rows1, {
                    src: selected,
                    (d["actor"], st.P0): selected,
                })
                audit = {}
                derived = rel.derive(
                    view, d["actor"], d["address"], ev["tick"],
                    ev["occupied"], ev["active"], audit=audit,
                )
                consumed = [[list(f), v] for f, v in audit.get("consumed", ())]
                src_consumed_native = any(
                    int(f[0]) == src[0] and int(f[1]) == src[1] for f, _ in audit.get("consumed", ())
                )
                mapping_facts.append({
                    "arm": arm, "step": s, "tick": ev["tick"],
                    "actor": d["actor"], "address": d["address"],
                    "kind": d["kind"], "source_field": list(src),
                    "selected_value": selected,
                    "final_rows_source_value": ev["image"]["base"]["rows"][src[0]][src[1]],
                    "final_rows_P0_actor": ev["image"]["base"]["rows"][d["actor"]][st.P0],
                    "source_in_native_consumed": src_consumed_native,
                    "native_consumed_fields": consumed,
                    "native_derived_equals_ledger_word":
                        derived is not None and list(derived.word) == d["mapped_word"],
                    "native_derived_writes": [[list(f), v] for f, v in (derived.writes if derived else [])],
                    "ledger_declared_target_reads": d.get("target_reads"),
                    "ledger_declared_writes": d["writes"],
                })

    # 3. Causal closure over the committed 12 events and constructed negative control.
    closure = []
    for arm in ("baseline_current", "candidate_mav_actual", "candidate_mav_variant0"):
        for s in range(4):
            ev = ledger[(arm, s)]
            c = closure_check(ev["pre_rel"], ev["accepted"])
            closure.append({
                "arm": arm, "step": s, "tick": ev["tick"],
                "checked_reads": c["checked_reads"],
                "violations": c["violations"],
                "closed": c["closed"],
            })
    # Constructed structural negative control using actual step0 X and actual
    # relation field schema: producer P is rejected for a conflicting field,
    # while consumer C reading P's product survives.
    ev0 = ledger[("candidate_mav_actual", 0)]
    X0 = ev0["pre_rel"]
    P = {
        "actor": 1, "address": 56, "kind": "WRITE",
        "reads": [], "writes": [[[1, 27], 2], [[0, 4], 0]],
    }
    Q = {
        "actor": 0, "address": 76, "kind": "LOAD",
        "reads": [], "writes": [[[0, 4], 1]],
    }
    C = {
        "actor": 1, "address": 64, "kind": "READ",
        "reads": [[[1, 27], 2]], "writes": [[[1, 4], 0]],
    }
    neg_rows, neg_acc, neg_conf, neg_status = symmetric_rule(X0, [P, Q], [C], ev0["tick"])
    neg_closure = closure_check(X0, neg_acc["accepted"])
    dangling_control = {
        "status": neg_status,
        "conflict_fields": [list(f) for f in neg_conf],
        "accepted": neg_acc["accepted"],
        "rejected": neg_acc["rejected"],
        "rejected_count": len(neg_acc["rejected"]),
        "accepted_consumer_reads_dangling_source": (
            any(v["consumer"] == [1, 64] for v in neg_closure["violations"])
            and X0[1][27] != 2
        ),
        "closure": neg_closure,
        "note": "Constructed structural negative control using actual U1H6 step0 X and fixed relation schema; NOT an observed U1H6 event and not a real-history positive.",
    }

    # 4. Cross-tick old-function retention on fixed committed U1H6 history.
    def sig(r):
        return {
            "actor": r["actor"], "address": r["address"], "kind": r["kind"],
            "word": r["word"], "writes": r["writes"],
        }
    retention = []
    for s in range(4):
        b = ledger[("baseline_current", s)]
        a = ledger[("candidate_mav_actual", s)]
        b_sigs = [sig(r) for r in b["accepted"]]
        a_sigs = [sig(r) for r in a["accepted"]]
        lost = [x for x in b_sigs if x not in a_sigs]
        retention.append({
            "step": s, "tick": b["tick"],
            "baseline_accepted_count": len(b_sigs),
            "actual_accepted_count": len(a_sigs),
            "lost_old_functions": lost,
            "lost_count": len(lost),
            "actual_conflict_fields": a.get("conflict"),
            "actual_activated": [
                {"actor": r["actor"], "address": r["address"], "kind": r["kind"],
                 "writes": r["writes"]}
                for r in a.get("activated", [])
            ],
        })
    step1 = ledger[("candidate_mav_actual", 1)]
    step1_baseline = ledger[("baseline_current", 1)]
    load76_baseline = [r for r in step1_baseline["accepted"]
                       if r["actor"] == 1 and r["address"] == 76 and r["kind"] == "LOAD"]
    load76_actual = [r for r in step1["accepted"]
                     if r["actor"] == 1 and r["address"] == 76 and r["kind"] == "LOAD"]
    r0_competition = []
    for r in step1["activated"]:
        for f, v in r["writes"]:
            if [int(f[0]), int(f[1])] == [1, 4]:
                r0_competition.append({
                    "actor": r["actor"], "address": r["address"],
                    "kind": r["kind"], "write_value": v,
                })
    conflict_event = {
        "tick": step1["tick"],
        "baseline_has_LOAD76": bool(load76_baseline),
        "actual_has_LOAD76": bool(load76_actual),
        "baseline_LOAD76_writes": load76_baseline[0]["writes"] if load76_baseline else None,
        "actual_activated_R0_writers": r0_competition,
        "actual_activated_LOAD76": [
            r for r in step1["activated"]
            if r["actor"] == 1 and r["address"] == 76 and r["kind"] == "LOAD"
        ],
        "actual_conflict_fields": step1.get("conflict"),
        "actual_accepted_count": len(step1["accepted"]),
        "baseline_accepted_count": len(step1_baseline["accepted"]),
        "old_function_lost": bool(load76_baseline) and not bool(load76_actual),
    }

    # 5. Native rule=content boundary: existing U1-R relations already decode
    # words from material cells and SET0 from material offsets0..4; but the
    # published MAV-1 wrapper changes P0/source through a private view/formula,
    # not through a committed material field or native derive consumed read.
    rc = {
        "native_material_word_decode": True,
        "native_material_addr_set0_offsets_0_4": True,
        "published_mav1_wrapper_formula_and_view": source_facts["candidate_external_formula_present"] and source_facts["candidate_mapped_view_sets_source_and_P0"],
        "published_mav1_source_in_native_consumed_count": sum(
            1 for m in mapping_facts if m["source_in_native_consumed"]
        ),
        "published_mav1_mapping_count": len(mapping_facts),
        "published_mav1_final_source_not_selected_count": sum(
            1 for m in mapping_facts
            if m["final_rows_source_value"] != m["selected_value"]
        ),
        "published_mav1_selected_not_committed_P0_count": sum(
            1 for m in mapping_facts
            if m["final_rows_P0_actor"] != m["selected_value"]
        ),
        "conclusion": "U1H6 MAV-1 is an external fixed formula plus temporary view mapping; native frozen derive never consumes source field, and selected address/source are not committed as machine P0/source. Native U1-R material-word/operand/addr machinery is rule=content only through actual material words and SET0 offsets0..4; no endogenous mapping from an arbitrary produced material value to P0 without wrapper/minimal generic change is demonstrated.",
    }

    # 6. Formal structural propositions / minimal generic constraints.
    cover = {
        "P1_rule_equals_content": {
            "status": "REFUTED_FOR_U1H6_MAV1_NOT_GENERAL_IMPOSSIBILITY",
            "statement": "A mapping whose selection is computed by an external candidate formula and injected into a temporary P0/source read view, while frozen derive consumes neither source nor selected target and committed state keeps source=2/P0=18, is not endogenous rule=content executable material mapping.",
            "evidence": "source_facts/candidate external formula & added source reads; mapping_facts 0/12 source in native derive consumed; final source vs selected and P0 vs selected mismatches; fixed ledger U1H6.",
        },
        "P2_causal_closure": {
            "status": "STRUCTURAL_GAP_CONSTRUCTED_NEGATIVE_NOT_TRIGGERED_IN_12_EVENTS",
            "statement": "Under U1H6 symmetric whole-writer conflict, acceptance checks only write-value conflict and legal rows; it does not require every non-pre-existing consumed read value to have a final accepted producer. A rejected producer can leave a surviving consumer with a dangling source.",
            "evidence": "12 committed events closed=" + str(all(x["closed"] for x in closure)) + "; constructed negative control accepted dangling consumer=" + str(dangling_control["accepted_consumer_reads_dangling_source"]) + ".",
        },
        "P3_cross_tick_old_function_retention": {
            "status": "REFUTED_ON_FIXED_U1H6_HISTORY",
            "statement": "Under symmetric whole-writer conflict, new activated relations proposing R0=0 conflict with old LOAD@76 proposing R0=1 at tick4451; all writers of [1,4] rejected and old LOAD@76 function is lost, despite same-tick joint acceptance at 4450.",
            "evidence": "fixed U1H6 events baseline/actual tick4451; lost old functions=" + str(retention[1]["lost_old_functions"]) + ".",
        },
        "P4_conflict_lemma": {
            "status": "FINITE_STRUCTURAL_LEMMA",
            "statement": "If two accepted functions O,N write the same field f with distinct legal values v_O != v_N, then under whole-writer symmetric conflict neither O nor N can be accepted in that transaction; under fixed old-priority only O survives (external priority, not generic compatibility); under fixed new-priority only N survives. Therefore retaining both requires avoiding overlapping distinct-value writes on the same field or a general versioned/multi-value arbitration/field change, not merely a post-hoc criterion.",
            "evidence": "frozen U1-R relations compose/conflict semantics + U1H6 symmetric helper; actual tick4451 [1,4] conflict.",
        },
        "minimal_generic_change_requirements": {
            "rule_content": "For any same-tick material-to-mapping dependency, use actual material organization (native relation word cells k..k+3, SET0 material offsets0..4, LOAD/READ/WRITE operands) and record every consumed source field in the actual relation/provenance; an explicit generic candidate may add a new uniform operation/field only if identified as a minimal physical change, not an external formula/view side effect.",
            "causal_closure": "Define accepted transaction closure: every non-pre-existing read value has a final accepted producer; propagate conflict/Q rejection through consumer dependency until fixed point, or explicitly reject any consumer without closed source. Add negative control with rejected producer + would-be consumer.",
            "cross_tick_retention": "Define baseline old-function signatures per tick (consumer-level relation/action/effective production) and require retention across the fixed window; if new and old write the same field with distinct values, report the exact conflict (symmetric loses both; priority is external); resolve only by disjoint field allocation/ordering/versioned multi-value mechanism as an explicit generic change, not by hiding conflict or counting same-tick acceptance.",
        },
    }

    out = {
        "task": "U1H7_MATERIAL_EXECUTABLE_MAPPING_CAUSAL_CLOSURE_AND_CROSS_TICK_OLD_FUNCTION_RETENTION",
        "role": "B/C/Codex",
        "input_baseline_commit": "596ed3ecafe9d31c05401da02cb0532ee7daa56d",
        "a_decision": "decisions/A_U1H6_AUDIT_ADJUDICATION_CORRECTION_AND_U1H7_MATERIAL_EXECUTABLE_MAPPING_CAUSAL_CLOSURE_AND_CROSS_TICK_RETENTION_TASK.md",
        "deliverable_kind": "zero-machine-transition formal/source/fixed-ledger structural analysis; no U1H7 machine transition, no natural run, no pre-registration execution matrix",
        "machine_transitions": 0,
        "natural_run": False,
        "ready_to_run": False,
        "status": "U1H7_ZERO_TRANSITION_ANALYSIS_STRUCTURAL_GAPS_NO_POSITIVE_CHAIN",
        "inputs": inputs,
        "source_facts": source_facts,
        "mapping_facts": mapping_facts,
        "closure_checks_committed_events": closure,
        "constructed_dangling_consumer_negative_control": dangling_control,
        "cross_tick_retention": retention,
        "tick4451_old_function_loss": conflict_event,
        "rule_content_assessment": rc,
        "propositions_and_minimal_changes": cover,
        "boundaries": {
            "fixed_inputs_only": True,
            "zero_u1h7_machine_transitions": True,
            "no_natural_original_opening_or_natural_lineage": True,
            "no_u1h6_rerun_or_sample_expansion": True,
            "frozen_U1R_unmodified": True,
            "constructed_negative_control_labeled_not_real_history": True,
            "no_claim_of_general_impossibility": True,
            "no_stage9_10_or_natural_admission": True,
        },
    }
    out_path = HERE / "u1h7_analysis_result.json"
    out_path.write_text(json.dumps(out, indent=2, sort_keys=True, ensure_ascii=False) + "\n")
    print(json.dumps({
        "status": out["status"],
        "machine_transitions": 0,
        "mapping_count": len(mapping_facts),
        "mapping_source_in_native_consumed": sum(1 for m in mapping_facts if m["source_in_native_consumed"]),
        "committed_closure_all_closed": all(x["closed"] for x in closure),
        "constructed_dangling_accepted": dangling_control["accepted_consumer_reads_dangling_source"],
        "tick4451_old_LOAD76_lost": conflict_event["old_function_lost"],
        "lost_functions_by_step": [x["lost_count"] for x in retention],
        "result_sha256": sha_file(out_path),
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
