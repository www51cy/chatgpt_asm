#!/usr/bin/env python3
"""U1H4 pre-registered bounded engineering computation runner.

Runs exactly the 8 fixed G1 openings x 3 arms x 3 steps declared in
U1H4_CONTRACT.md.  No natural input is added; no search/extension is performed.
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
ART = HERE
CAND = ART / "candidate"
for p in (str(ART), str(CAND), str(ROOT / "bases/U1-R/src")):
    if p not in sys.path:
        sys.path.insert(0, p)

import u1r
from u1r import state as st
import candidate_wpc1 as cand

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
    {"idx": 8, "tick": 40881, "profile": "unified", "segment": "000000694961-000000695232"},
    {"idx": 240, "tick": 353, "profile": "compat", "segment": "000000005985-000000006256"},
    {"idx": 256, "tick": 2241, "profile": "compat", "segment": "000000038081-000000038352"},
    {"idx": 264, "tick": 2241, "profile": "unified", "segment": "000000038081-000000038352"},
    {"idx": 272, "tick": 4417, "profile": "compat", "segment": "000000075073-000000075344"},
    {"idx": 288, "tick": 4449, "profile": "compat", "segment": "000000075617-000000075888"},
    {"idx": 296, "tick": 4449, "profile": "unified", "segment": "000000075617-000000075888"},
    {"idx": 304, "tick": 4497, "profile": "compat", "segment": "000000076433-000000076704"},
]
STEPS = 3
ARMS = ["baseline_current", "candidate_actual", "candidate_control0"]


def sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_pins():
    g1 = sha256_file(G1_PATH)
    sources = {rel: sha256_file(ROOT / rel) for rel in SOURCE_PINS}
    return {
        "g1_path": "artifacts/U1_R_G1/world.jsonl.gz",
        "g1_sha256_expected": G1_SHA,
        "g1_sha256_actual": g1,
        "g1_ok": g1 == G1_SHA,
        "source_sha256_expected": SOURCE_PINS,
        "source_sha256_actual": sources,
        "sources_ok": sources == SOURCE_PINS,
    }


def restore_from_g1_record(rec):
    img = rec["image"]
    if img.get("schema") != "U1-R-G1/v1":
        raise ValueError("unexpected archive image schema")
    base = st.World._from_image(img["base"])
    hist = tuple(tuple(row) for row in img["history"])
    return st.HistoryWorld(base, hist)


def compact_event(ev):
    img = ev.get("image")
    after_rows = img["base"]["rows"] if img and img.get("schema") == "U1-R-G1/v1" else None
    before_image_rows = ev.get("pre_rel")
    return {
        "profile": ev.get("profile"),
        "tick": ev.get("tick"),
        "token": ev.get("token"),
        "before": ev.get("before"),
        "after": ev.get("after"),
        "status": ev.get("status"),
        "cost": ev.get("cost"),
        "base_cost": ev.get("base_cost"),
        "compare_cost": ev.get("compare_cost"),
        "candidate_id": ev.get("candidate_id"),
        "coupling_mode": ev.get("coupling_mode"),
        "active": ev.get("active"),
        "occupied": ev.get("occupied"),
        "delta_keys": [[list(k) for k in []]] if False else [list(k) for k in
                       ([tuple(x[0]) for x in ev.get("delta", [])] if ev.get("delta") and isinstance(ev["delta"][0], list) and False else [])],
        "delta_count": len(ev.get("delta", [])),
        "accepted": ev.get("accepted"),
        "activation_true": [list(a) for a in ev.get("activation", []) if a[3]],
        "relation_changes": ev.get("relation_changes"),
        "firstfill": ev.get("firstfill"),
        "allocation": ev.get("allocation"),
        "seal": ev.get("seal"),
        "released": ev.get("released"),
        "gate": ev.get("gate"),
        "P0_after": [row[st.P0] for row in after_rows] if after_rows else None,
        "R0_after": [row[st.R0] for row in after_rows] if after_rows else None,
        "S_after": [row[st.S] for row in after_rows] if after_rows else None,
    }


def state_signature(ev):
    """Selected full after rows for compact result comparisons (not replacing ledger)."""
    rows = ev["image"]["base"]["rows"]
    return {
        "P0": [r[st.P0] for r in rows],
        "R0": [r[st.R0] for r in rows],
        "rows_sha": hashlib.sha256(st.enc(rows)).hexdigest(),
    }


def run_arm(opening_rec, arm):
    w = restore_from_g1_record(opening_rec)
    events = []
    for s in range(STEPS):
        if arm == "baseline_current":
            w, ev = u1r.step(w)
        elif arm == "candidate_actual":
            w, ev = cand.evolve_candidate(w, mode="actual", record=True)
        elif arm == "candidate_control0":
            w, ev = cand.evolve_candidate(w, mode="zero", record=True)
        else:
            raise ValueError(arm)
        events.append(ev)
    return events, w


def compare_baseline_to_archive(events, archive_records, idx):
    expected = archive_records[idx + 1: idx + 1 + STEPS]
    per_step = []
    all_ok = True
    def canon(x):
        return json.loads(json.dumps(x, sort_keys=True, ensure_ascii=False))
    for s, (ev, rec) in enumerate(zip(events, expected)):
        # Archive record after digest and key event fields should match current frozen U1-R
        # after canonical JSON normalization (event tuples vs archived lists).
        checks = {
            "tick": ev["tick"] == rec["tick"],
            "before": ev["before"] == rec["before"],
            "after": ev["after"] == rec["after"],
            "status": ev["status"] == rec["status"],
            "accepted": canon(ev["accepted"]) == canon(rec["accepted"]),
            "offered": canon(ev["offered"]) == canon(rec["offered"]),
            "relation_changes": canon(ev["relation_changes"]) == canon(rec["relation_changes"]),
            "pre_rel": canon(ev["pre_rel"]) == canon(rec["pre_rel"]),
        }
        step_ok = all(checks.values())
        all_ok = all_ok and step_ok
        per_step.append({"step": s, "checks": checks, "ok": step_ok})
    return {"ok": all_ok, "per_step": per_step}


def accepted_writes(ev):
    out = {}
    for rel in ev.get("accepted", []):
        for f, v in rel.get("writes", []):
            out.setdefault((rel["actor"], rel["address"], rel["kind"]), []).append((tuple(f), v))
    return out


def diff_events(ea, ec):
    """Differences between actual vs control0 on the same opening/step."""
    out = {}
    out["accepted_equal"] = ea["accepted"] == ec["accepted"]
    out["relation_changes_equal"] = ea["relation_changes"] == ec["relation_changes"]
    out["after_equal"] = ea["after"] == ec["after"]
    out["P0_before_actual_from_pre"] = None
    P0a = [r[st.P0] for r in ea["image"]["base"]["rows"]]
    P0c = [r[st.P0] for r in ec["image"]["base"]["rows"]]
    out["P0_after_actual"] = P0a
    out["P0_after_control"] = P0c
    out["P0_diff_rows"] = [j for j in range(st.C) if P0a[j] != P0c[j]]
    R0a = [r[st.R0] for r in ea["image"]["base"]["rows"]]
    R0c = [r[st.R0] for r in ec["image"]["base"]["rows"]]
    out["R0_diff_rows"] = [j for j in range(st.C) if R0a[j] != R0c[j]]
    # Material/target/relation diff excluding P0/R0 registers.
    material_diffs = []
    for j in range(st.C):
        ra = ea["image"]["base"]["rows"][j]
        rc = ec["image"]["base"]["rows"][j]
        for k in range(len(ra)):
            if k in (st.P0, st.R0):
                continue
            if ra[k] != rc[k]:
                material_diffs.append([j, k, rc[k], ra[k]])
    out["non_P0_R0_state_diffs"] = material_diffs
    # Accepted writes differences
    wa = accepted_writes(ea)
    wc = accepted_writes(ec)
    out["accepted_write_keys_actual_only"] = [[*k, [list(f) for f, _ in wa[k]]] for k in sorted(wa.keys() - wc.keys())]
    out["accepted_write_keys_control_only"] = [[*k, [list(f) for f, _ in wc[k]]] for k in sorted(wc.keys() - wa.keys())]
    out["accepted_write_values_diff"] = [
        {"key": list(k), "actual": [[list(f), v] for f, v in wa[k]],
         "control": [[list(f), v] for f, v in wc[k]]}
        for k in sorted(wa.keys() & wc.keys()) if wa[k] != wc[k]
    ]
    out["firstfill_diff"] = {"actual": ea["firstfill"], "control": ec["firstfill"],
                             "equal": ea["firstfill"] == ec["firstfill"]}
    out["allocation_diff"] = {"actual": ea["allocation"], "control": ec["allocation"],
                              "equal": ea["allocation"] == ec["allocation"]}
    out["seal_diff"] = {"actual": ea["seal"], "control": ec["seal"], "equal": ea["seal"] == ec["seal"]}
    out["accepted_relation_changes_diff"] = (
        ea["relation_changes"] != ec["relation_changes"]
        or ea["accepted"] != ec["accepted"]
        or any(x for x in material_diffs)
    )
    return out


def evaluate_opening(idx, opening, archive_records, events_by_arm):
    actual = events_by_arm["candidate_actual"]
    control = events_by_arm["candidate_control0"]
    diffs = [diff_events(a, c) for a, c in zip(actual, control)]
    # Conditions per pre-registration.
    c1_steps = []
    for s in range(STEPS):
        ev = actual[s]
        for rel in ev["accepted"]:
            if rel["kind"] != "WRITE":
                continue
            vals = [v for f, v in rel["writes"] if f[0] == rel["actor"] and f[1] in (st.P0,)]
            # material write value v: writes may include P0 in candidate; material target is any field != P0
            mat_vals = [v for f, v in rel["writes"] if not (f == [rel["actor"], st.P0])]
            if not mat_vals:
                continue
            v = mat_vals[0]
            if v != 0 and rel["actor"] in diffs[s]["P0_diff_rows"]:
                c1_steps.append({"step": s, "tick": ev["tick"], "actor": rel["actor"],
                                 "address": rel["address"], "material_write_value": v,
                                 "P0_actual": diffs[s]["P0_after_actual"][rel["actor"]],
                                 "P0_control": diffs[s]["P0_after_control"][rel["actor"]]})
    c2_candidates = []
    for c1 in c1_steps:
        s = c1["step"]
        for later in range(s + 1, STEPS):
            d = diffs[later]
            if (not d["accepted_equal"] or not d["relation_changes_equal"]
                    or d["non_P0_R0_state_diffs"] or not d["firstfill_diff"]["equal"]
                    or not d["allocation_diff"]["equal"] or not d["seal_diff"]["equal"]):
                c2_candidates.append({"source_step": s, "diff_step": later,
                                      "tick": actual[later]["tick"],
                                      "P0_diff_rows": d["P0_diff_rows"],
                                      "accepted_equal": d["accepted_equal"],
                                      "relation_changes_equal": d["relation_changes_equal"],
                                      "non_P0_R0_state_diffs": d["non_P0_R0_state_diffs"],
                                      "firstfill_diff": d["firstfill_diff"],
                                      "allocation_diff": d["allocation_diff"],
                                      "seal_diff": d["seal_diff"],
                                      "accepted_write_values_diff": d["accepted_write_values_diff"]})
    # Old production: same accepted relation writes in actual and control at any step
    old_prod = []
    for s in range(STEPS):
        wa = accepted_writes(actual[s]); wc = accepted_writes(control[s])
        for k in sorted(wa.keys() & wc.keys()):
            # exactly same accepted relation key/writes in both arms
            if wa[k] == wc[k] and any(not (f[0] == k[0] and f[1] == st.P0) for f, v in wa[k]):
                old_prod.append({"step": s, "tick": actual[s]["tick"], "key": list(k),
                                 "writes": [[list(f), v] for f, v in wa[k]]})
    # Continuation: accepted relation/changed state after diff step
    continuation = []
    for s in range(STEPS):
        if actual[s]["accepted"]:
            continuation.append({"step": s, "tick": actual[s]["tick"],
                                 "accepted_count": len(actual[s]["accepted"]),
                                 "relation_changes": actual[s]["relation_changes"]})
    positive = bool(c1_steps and c2_candidates and old_prod)
    return {
        "opening_idx": idx,
        "opening": opening,
        "baseline_identity_ok": None,
        "diff_per_step": diffs,
        "c1_product_address_steps": c1_steps,
        "c2_successor_consumption_diffs": c2_candidates,
        "old_production_same_actual_control": old_prod,
        "accepted_continuation": continuation,
        "pre_registered_positive_chain": positive,
    }


def main():
    pins = check_pins()
    with gzip.open(G1_PATH, "rt") as f:
        g1 = [json.loads(line) for line in f]
    if len(g1) != 320:
        raise AssertionError(("G1 rows", len(g1)))
    # Validate exact fixed openings against archive indices and ticks.
    for op in OPENINGS:
        rec = g1[op["idx"]]
        if (rec["tick"] != op["tick"] or rec["profile"] != op["profile"] or
                op["segment"] not in rec["segment"]):
            raise AssertionError(("opening mismatch", op, rec["tick"], rec["profile"], rec["segment"]))
        base = rec["image"]["base"]
        if base["cursor"] != 1 or len(base["tape"]) - base["cursor"] < STEPS:
            raise AssertionError(("opening tape", op, base["cursor"], len(base["tape"])))
    ledger_path = ART / "u1h4_events.jsonl.gz"
    opening_results = []
    transitions = 0
    led_entries = []
    for opening in OPENINGS:
        idx = opening["idx"]
        opening_rec = g1[idx]
        events_by_arm = {}
        for arm in ARMS:
            events, final_world = run_arm(opening_rec, arm)
            events_by_arm[arm] = events
            transitions += len(events)
            for s, ev in enumerate(events):
                led_entries.append({
                    "opening_idx": idx,
                    "opening": opening,
                    "arm": arm,
                    "step": s,
                    "event": ev,
                })
        baseline_id = compare_baseline_to_archive(events_by_arm["baseline_current"], g1, idx)
        eval_res = evaluate_opening(idx, opening, g1, events_by_arm)
        eval_res["baseline_identity_ok"] = baseline_id["ok"]
        eval_res["baseline_identity"] = baseline_id
        eval_res["arm_summaries"] = {
            arm: [
                {
                    "step": s,
                    "event": compact_event(ev),
                    "state_signature": state_signature(ev),
                }
                for s, ev in enumerate(events_by_arm[arm])
            ]
            for arm in ARMS
        }
        opening_results.append(eval_res)
    # Write deterministic gzip ledger (mtime=0).
    with gzip.GzipFile(filename=str(ledger_path), mode="wb", mtime=0) as gz:
        for entry in led_entries:
            gz.write(json.dumps(entry, separators=(",", ":"), sort_keys=True, ensure_ascii=False, allow_nan=False).encode() + b"\n")
    ledger_sha = sha256_file(ledger_path)
    positive = [r for r in opening_results if r["pre_registered_positive_chain"]]
    result = {
        "task": "U1H4_PRODUCT_DRIVEN_SUCCESSOR_PROCESSING_RELATION_FORMATION_AND_INHERITANCE_COMPOSITION",
        "role": "B/C/Codex",
        "input_baseline": "25bd1c0c76d365bc1d227ce5296f075a03d324bb",
        "deliverable_kind": "bounded fixed-input engineering computation on 8 committed G1 openings x 3 arms x 3 steps, plus independent minimal candidate module; no new natural run/synthetic fixture/executor gate",
        "natural_run": False,
        "ready_to_run": False,
        "old_algebra_rerun": False,
        "pins": pins,
        "contract": str(HERE / "U1H4_CONTRACT.md"),
        "matrix": {
            "openings": OPENINGS,
            "arms": ARMS,
            "steps_per_arm": STEPS,
            "total_engineering_transitions": transitions,
            "ledger_path": "artifacts/U1H4_PRODUCT_DRIVEN_SUCCESSOR_PROCESSING_RELATION_FORMATION_AND_INHERITANCE_COMPOSITION/u1h4_events.jsonl.gz",
            "ledger_sha256": ledger_sha,
            "all_baseline_identity_ok": all(r["baseline_identity_ok"] for r in opening_results),
        },
        "candidate_rule": {
            "candidate_id": cand.CANDIDATE_ID,
            "law": cand.LAW_NAME,
            "file": "artifacts/U1H4_PRODUCT_DRIVEN_SUCCESSOR_PROCESSING_RELATION_FORMATION_AND_INHERITANCE_COMPOSITION/candidate/candidate_wpc1.py",
            "delta": "accepted WRITE(op=2) additionally proposes actor P0 := (P0 + written_material_value) mod 92; control0 uses contribution 0; all other frozen U1-R semantics inherited; existing whole-writer conflict rules apply.",
        },
        "openings": opening_results,
        "summary": {
            "openings_count": len(opening_results),
            "positive_chain_openings": [r["opening_idx"] for r in positive],
            "positive_chain_count": len(positive),
            "no_positive_chain_in_preregistered_matrix": len(positive) == 0,
            "all_baseline_identity_ok": all(r["baseline_identity_ok"] for r in opening_results),
        },
        "boundaries": {
            "fixed_inputs_only": True,
            "pre_registered_before_run": True,
            "no_search_or_extension": True,
            "no_natural_original_opening_or_natural_lineage": True,
            "frozen_U1R_unmodified": True,
            "no_old_algebra_or_executor_gate": True,
            "candidate_independent_module_only": True,
            "stage9_10_not_passed": True,
            "result_is_bounded_engineering_evidence_not_new_whole_machine_or_natural": True,
        },
        "status": (
            "U1H4_PREREGISTERED_BOUNDED_CHAIN_POSITIVE"
            if positive else "U1H4_PREREGISTERED_MATRIX_NO_POSITIVE_CHAIN"
        ),
    }
    result_path = ART / "u1h4_result.json"
    result_path.write_text(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n")
    print(json.dumps({
        "status": result["status"],
        "pins_ok": pins["g1_ok"] and pins["sources_ok"],
        "transitions": transitions,
        "all_baseline_identity_ok": result["matrix"]["all_baseline_identity_ok"],
        "positive": result["summary"]["positive_chain_openings"],
        "ledger_sha256": ledger_sha,
    }, indent=2, sort_keys=True))
    return result


if __name__ == "__main__":
    main()
