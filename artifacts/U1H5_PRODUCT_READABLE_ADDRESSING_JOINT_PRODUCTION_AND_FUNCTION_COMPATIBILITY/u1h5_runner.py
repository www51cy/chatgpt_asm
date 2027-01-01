#!/usr/bin/env python3
"""U1H5 pre-registered bounded engineering runner (18 transitions).

The pre-registration contract and candidate are committed BEFORE this runner
is executed.  No post-run search/extension/rerun is performed.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ART = HERE
for p in (str(ART), str(ART / "candidate"), str(ROOT / "bases/U1-R/src")):
    if p not in sys.path:
        sys.path.insert(0, p)

import u1r
from u1r import state as st
import candidate_rt1 as cand

G1_PATH = ROOT / "artifacts/U1_R_G1/world.jsonl.gz"
G1_SHA = "4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c"
SOURCE_PINS = {
    "bases/U1-R/src/u1r/state.py": "aa20dec2b941997ad3fd67b4aa14b88fe9a32c3e08f2a459c3900dd8a221e1c9",
    "bases/U1-R/src/u1r/relations.py": "431f3f6e51f93496fbaab65633b286a5345ba695ee580feb408c70097df24eeb",
    "bases/U1-R/src/u1r/transition.py": "fde052e5802c4b6ae91d1b385fe8557b4ab693182412fafac5348d9cd0f28a05",
    "bases/U1-R/src/u1r/physics.py": "2814b5ae1523ec64feb053beef6c67d6b6bf9040f8ecdeda04dab9e5d999c1ca",
    "bases/U1-R/src/u1r/resources.py": "64ea91b41d8c6b044f673a1301c47c1e373817f52363d9bd6e211f550929ce59",
    "bases/U1-R/src/u1r/observe.py": "ff3adbdb87454ca6c39cc388e3f7b37060b46d4fd0b736d73531a17118d377f4",
    "bases/U1-R/src/u1r/__init__.py": "c359377aab7371acfc99ce37dd5cdca28d90ddfbf7d38600a543c7679633b686",
}
OPENINGS = [
    {"idx": 257, "tick": 2242, "profile": "compat", "segment": "000000038081-000000038352"},
    {"idx": 288, "tick": 4449, "profile": "compat", "segment": "000000075617-000000075888"},
]
STEPS = 3
ARMS = ["baseline_current", "candidate_readthrough_actual", "candidate_readthrough_material_withheld"]


def sha_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_pins_fail_closed():
    g1 = sha_file(G1_PATH)
    sources = {rel: sha_file(ROOT / rel) for rel in SOURCE_PINS}
    ok = (g1 == G1_SHA and sources == SOURCE_PINS)
    info = {
        "g1_expected": G1_SHA, "g1_actual": g1, "g1_ok": g1 == G1_SHA,
        "sources_expected": SOURCE_PINS, "sources_actual": sources,
        "sources_ok": sources == SOURCE_PINS,
        "contract_sha256": sha_file(ART / "U1H5_PREREGISTRATION.md"),
        "candidate_sha256": sha_file(ART / "candidate/candidate_rt1.py"),
        "runner_sha256": sha_file(ART / "u1h5_runner.py"),
    }
    if not ok:
        raise SystemExit("U1H5_PREREG_FAILED_PINS " + json.dumps(info, sort_keys=True))
    return info


def restore_from_g1_record(rec):
    img = rec["image"]
    if img.get("schema") != "U1-R-G1/v1":
        raise ValueError("unexpected archive schema")
    base = st.World._from_image(img["base"])
    hist = tuple(tuple(row) for row in img["history"])
    return st.HistoryWorld(base, hist)


def run_arm(rec, arm):
    w = restore_from_g1_record(rec)
    events = []
    for _ in range(STEPS):
        if arm == "baseline_current":
            w, ev = u1r.step(w)
        elif arm == "candidate_readthrough_actual":
            w, ev = cand.evolve_rt1(w, mode="actual", record=True)
        elif arm == "candidate_readthrough_material_withheld":
            w, ev = cand.evolve_rt1(w, mode="withheld", record=True)
        else:
            raise ValueError(arm)
        events.append(ev)
    return events


def canon(x):
    return json.loads(json.dumps(x, sort_keys=True, ensure_ascii=False))


def compare_baseline_to_archive(events, g1, idx):
    out = []
    ok_all = True
    fields = ("tick", "before", "after", "status", "accepted", "offered",
              "relation_changes", "pre_rel", "activation", "conflict", "cost")
    for s, ev in enumerate(events):
        rec = g1[idx + 1 + s]
        checks = {}
        for k in fields:
            checks[k] = canon(ev.get(k)) == canon(rec.get(k))
        ok = all(checks.values())
        ok_all = ok_all and ok
        out.append({"step": s, "checks": checks, "ok": ok})
    return {"ok": ok_all, "per_step": out}


def compact_event(ev):
    rows = ev["image"]["base"]["rows"]
    return {
        "kind": "candidate" if "candidate_id" in ev else "baseline",
        "profile": ev.get("profile"), "tick": ev.get("tick"), "token": ev.get("token"),
        "before": ev.get("before"), "after": ev.get("after"),
        "status": ev.get("status"), "rt_status": ev.get("rt_status"),
        "cost": ev.get("cost"), "base_cost": ev.get("base_cost"),
        "compare_cost": ev.get("compare_cost"), "rt_extra_cost": ev.get("rt_extra_cost"),
        "active": ev.get("active"), "occupied": ev.get("occupied"),
        "accepted": ev.get("accepted"),
        "first_pass_accepted": ev.get("first_pass_accepted"),
        "relation_changes": ev.get("relation_changes"),
        "firstfill": ev.get("firstfill"),
        "allocation": ev.get("allocation"), "seal": ev.get("seal"),
        "released": ev.get("released"), "conflict": ev.get("conflict"),
        "rt_material_changed_fields": ev.get("rt_material_changed_fields"),
        "rt_second_pass_details": ev.get("rt_second_pass_details"),
        "rt_second_pass_accepted": ev.get("rt_second_pass_accepted"),
        "rt_second_pass_rejected": ev.get("rt_second_pass_rejected"),
        "rt_read_view_material_diff_count": ev.get("rt_read_view_material_diff_count"),
        "P0_after": [r[st.P0] for r in rows],
        "R0_after": [r[st.R0] for r in rows],
        "S_after": [r[st.S] for r in rows],
        "BORN_after": [r[st.BORN] for r in rows],
        "rows": rows,
        "history_after": ev["image"]["history"],
    }


def diff_event(actual, withheld):
    arows = actual["image"]["base"]["rows"]
    wrows = withheld["image"]["base"]["rows"]
    diffs = []
    for j in range(st.C):
        for k in range(len(arows[j])):
            if arows[j][k] != wrows[j][k]:
                diffs.append([j, k, wrows[j][k], arows[j][k]])
    return {
        "accepted_equal": canon(actual["accepted"]) == canon(withheld["accepted"]),
        "firstfill_equal": canon(actual["firstfill"]) == canon(withheld["firstfill"]),
        "seal_equal": canon(actual["seal"]) == canon(withheld["seal"]),
        "relation_changes_equal": canon(actual["relation_changes"]) == canon(withheld["relation_changes"]),
        "after_digest_equal": actual["after"] == withheld["after"],
        "state_diffs_withheld_to_actual": diffs,
    }


def evaluate_opening(idx, opening, g1, events_by_arm):
    actual = events_by_arm["candidate_readthrough_actual"]
    withheld = events_by_arm["candidate_readthrough_material_withheld"]
    base = events_by_arm["baseline_current"]
    diffs = [diff_event(a, w) for a, w in zip(actual, withheld)]
    # Material read-through steps in actual.
    read_steps = []
    for s, ev in enumerate(actual):
        accepted2 = ev.get("rt_second_pass_accepted", [])
        if not accepted2:
            continue
        details = {
            (d["actor"], d["address"]): d for d in ev.get("rt_second_pass_details", [])
        }
        for r in accepted2:
            d = details.get((r["actor"], r["address"]), {})
            if d.get("diff_material_reads"):
                read_steps.append({
                    "step": s, "tick": ev["tick"], "actor": r["actor"],
                    "address": r["address"], "kind": r["kind"],
                    "diff_material_reads": d["diff_material_reads"],
                    "writes": r["writes"], "rt_status": ev.get("rt_status"),
                })
    c1 = bool(read_steps)
    # C2 actual vs withheld distinguishable production consequence at same or later step
    c2 = []
    for rs in read_steps:
        s = rs["step"]
        if s < len(diffs) and (not diffs[s]["after_digest_equal"] or diffs[s]["state_diffs_withheld_to_actual"]
                               or not diffs[s]["accepted_equal"] or not diffs[s]["firstfill_equal"]
                               or not diffs[s]["seal_equal"]):
            c2.append({"step": s, "tick": actual[s]["tick"], "diff": diffs[s]})
    # C3 old accepted relations preserved in actual final accepted and equal first-pass baseline
    c3_old = []
    for s in range(STEPS):
        a = actual[s]; w = withheld[s]; b = base[s]
        a1 = canon(a.get("first_pass_accepted", []))
        wa1 = canon(w.get("first_pass_accepted", []))
        b_acc = canon(b.get("accepted", []))
        final_a = canon(a.get("accepted", []))
        preserved = all(rel in final_a for rel in a1) if isinstance(final_a, list) else False
        c3_old.append({
            "step": s, "first_pass_equals_baseline": a1 == b_acc,
            "withheld_first_pass_equals_baseline": wa1 == b_acc,
            "actual_final_contains_first_pass": preserved,
            "actual_first_pass_len": len(a1),
        })
    c3 = all(x["first_pass_equals_baseline"] and x["withheld_first_pass_equals_baseline"]
             and x["actual_final_contains_first_pass"] for x in c3_old)
    # C4 withheld preserves baseline final rows & accepted (material counterfactual old preserved)
    c4_checks = []
    for s in range(STEPS):
        w = withheld[s]; b = base[s]
        c4_checks.append({
            "step": s, "rows_equal_baseline": canon(w["image"]["base"]["rows"]) == canon(b["image"]["base"]["rows"]),
            "accepted_equal_baseline": canon(w["accepted"]) == canon(b["accepted"]),
            "withheld_second_accepted_empty": len(w.get("rt_second_pass_accepted", [])) == 0,
            "withheld_read_diff_zero": w.get("rt_read_view_material_diff_count") == 0,
        })
    c4 = all(all(v for k, v in x.items() if k != "step") for x in c4_checks)
    # C5 continuation after read-through step
    c5 = []
    for rs in read_steps:
        s = rs["step"]
        later = []
        for t in range(s + 1, STEPS):
            ev = actual[t]
            later.append({
                "step": t, "tick": ev["tick"],
                "accepted_count": len(ev["accepted"]),
                "write_count": sum(len(r.get("writes", [])) for r in ev["accepted"]),
                "relation_changes": ev["relation_changes"],
                "firstfill": ev["firstfill"],
            })
        c5.append({"source_step": s, "later": later,
                   "has_later_production": any(x["write_count"] > 0 for x in later)})
    c5_ok = bool(c5) and all(x["has_later_production"] for x in c5)
    positive = bool(c1 and c2 and c3 and c4 and c5_ok)
    return {
        "opening_idx": idx, "opening": opening,
        "baseline_identity_ok": None,
        "material_read_steps": read_steps,
        "c1_material_read": c1,
        "c2_successor_consequence": c2,
        "c3_old_relations_preserved": c3,
        "c3_details": c3_old,
        "c4_material_counterfactual": c4,
        "c4_details": c4_checks,
        "c5_continuation": c5,
        "c5_ok": c5_ok,
        "diffs_per_step": diffs,
        "pre_registered_positive_chain": positive,
    }


def main():
    pins = check_pins_fail_closed()
    with gzip.open(G1_PATH, "rt") as f:
        g1 = [json.loads(line) for line in f]
    if len(g1) != 320:
        raise AssertionError("G1 length")
    for op in OPENINGS:
        rec = g1[op["idx"]]
        if (rec["tick"] != op["tick"] or rec["profile"] != op["profile"]
                or op["segment"] not in rec["segment"]):
            raise AssertionError(("opening mismatch", op))
        base = rec["image"]["base"]
        if len(base["tape"]) - base["cursor"] < STEPS:
            raise AssertionError(("tape short", op))
        # Validate fixed legal opening before any transition.
        w0 = restore_from_g1_record(rec)
        if not st.legal(w0.base.rows, w0.base.tick) or not st.legal(w0.history, w0.base.tick):
            raise AssertionError(("opening illegal", op))
    ledger_path = ART / "u1h5_events.jsonl.gz"
    opening_results = []
    ledger_entries = []
    total_transitions = 0
    errors = []
    for opening in OPENINGS:
        idx = opening["idx"]
        rec = g1[idx]
        events_by_arm = {}
        for arm in ARMS:
            try:
                events = run_arm(rec, arm)
            except Exception as exc:  # record as-is and stop/do not rerun
                errors.append({"opening_idx": idx, "arm": arm, "error": repr(exc)})
                events = []
            events_by_arm[arm] = events
            total_transitions += len(events)
            for s, ev in enumerate(events):
                ledger_entries.append({
                    "opening_idx": idx, "opening": opening, "arm": arm,
                    "step": s, "event": ev,
                })
        if len(errors) == 0:
            baseline_id = compare_baseline_to_archive(events_by_arm["baseline_current"], g1, idx)
            res = evaluate_opening(idx, opening, g1, events_by_arm)
            res["baseline_identity_ok"] = baseline_id["ok"]
            res["baseline_identity"] = baseline_id
            res["arm_summaries"] = {
                arm: [compact_event(ev) for ev in events_by_arm[arm]]
                for arm in ARMS
            }
            opening_results.append(res)
    with gzip.GzipFile(filename=str(ledger_path), mode="wb", mtime=0) as gz:
        for entry in ledger_entries:
            gz.write(json.dumps(entry, separators=(",", ":"), sort_keys=True,
                                ensure_ascii=False, allow_nan=False).encode() + b"\n")
    ledger_sha = sha_file(ledger_path)
    positive = [r for r in opening_results if r["pre_registered_positive_chain"]]
    all_baseline_ok = bool(opening_results) and all(r["baseline_identity_ok"] for r in opening_results)
    if errors:
        status = "U1H5_EXECUTION_ERROR_REPORTED_AS_IS"
    elif positive:
        status = "U1H5_PREREGISTERED_PRODUCT_READABLE_CHAIN_POSITIVE"
    else:
        status = "U1H5_PREREGISTERED_MATRIX_NO_POSITIVE_CHAIN"
    result = {
        "task": "U1H5_PRODUCT_READABLE_ADDRESSING_JOINT_PRODUCTION_AND_FUNCTION_COMPATIBILITY",
        "role": "B/C/Codex",
        "input_baseline": "cc094d0d1adb243198973c208f9d5f9906b1dd7a",
        "pre_registration_separate_commit_sha": os.environ.get("U1H5_PREREG_COMMIT", "NOT_SET"),
        "deliverable_kind": "bounded fixed-input engineering computation on 2 committed G1 openings x 3 arms x 3 steps = 18 transitions, independent read-through candidate, no natural run/synthetic/executor gate",
        "natural_run": False,
        "ready_to_run": False,
        "old_algebra_rerun": False,
        "pins": pins,
        "matrix": {
            "openings": OPENINGS, "arms": ARMS, "steps_per_arm": STEPS,
            "total_engineering_transitions": total_transitions,
            "ledger_path": "artifacts/U1H5_PRODUCT_READABLE_ADDRESSING_JOINT_PRODUCTION_AND_FUNCTION_COMPATIBILITY/u1h5_events.jsonl.gz",
            "ledger_sha256": ledger_sha,
            "all_baseline_identity_ok": all_baseline_ok,
        },
        "candidate_rule": {
            "candidate_id": cand.CANDIDATE_ID,
            "law": cand.LAW_NAME,
            "file": "artifacts/U1H5_PRODUCT_READABLE_ADDRESSING_JOINT_PRODUCTION_AND_FUNCTION_COMPATIBILITY/candidate/candidate_rt1.py",
            "delta": "First pass exactly frozen G1; second pass re-derives relations on post-first-pass material rows and accepts only unaccepted nonconflicting relations whose reads include material (9<=field<101) changed by first-pass writes; old accepted priority; second-pass derivation/comparison cost charged explicitly; control 'withheld' reverts changed material fields to X only for second-pass read view.",
        },
        "openings": opening_results,
        "errors": errors,
        "summary": {
            "openings_count": len(opening_results),
            "positive_chain_openings": [r["opening_idx"] for r in positive],
            "positive_chain_count": len(positive),
            "no_positive_chain_in_preregistered_matrix": len(positive) == 0,
            "all_baseline_identity_ok": all_baseline_ok,
        },
        "boundaries": {
            "fixed_inputs_only": True,
            "separate_preregistration_commit_before_execution": True,
            "no_post_run_extension_or_rerun": True,
            "no_natural_original_opening_or_natural_lineage": True,
            "frozen_U1R_unmodified": True,
            "independent_candidate_module_only": True,
            "no_old_algebra_or_executor_gate": True,
            "stage9_10_not_passed": True,
        },
        "status": status,
    }
    (ART / "u1h5_result.json").write_text(
        json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n"
    )
    print(json.dumps({
        "status": status,
        "pins_ok": pins["g1_ok"] and pins["sources_ok"],
        "transitions": total_transitions,
        "all_baseline_identity_ok": all_baseline_ok,
        "positive": result["summary"]["positive_chain_openings"],
        "ledger_sha256": ledger_sha,
        "errors": errors,
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
