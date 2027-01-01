#!/usr/bin/env python3
"""U1H10 pre-registered bounded continuous engineering runner (12 transitions).

Matrix: 1 fixed G1 opening (idx44) x 4 arms x 3 steps = 12 calls.
Pre-registration files are committed BEFORE execution; fail-closed pins;
one execution; results/ledger written as-is; no post-run changes/rerun.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import os
import subprocess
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
import candidate_ord6 as cand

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
OPENINGS = [{
    "idx": 40, "tick": 40961, "profile": "unified",
    "segment": "store/writer/segments/000000696321-000000696592.jsonl.gz",
}]
STEPS = 7
ARMS = ["baseline_current", "candidate_ord_actual", "candidate_ord_qual_only", "candidate_ord_oldword_control", "candidate_ord_actual_record_false"]
PREREG_FILES = [
    "artifacts/U1H16_INDEPENDENT_CONTRIBUTION_MATERIAL_DIFFERENCE_TO_NEXT_MECHANISM_FORMATION_AND_SECOND_PRODUCTION_CONSTRUCTION/U1H16_PREREGISTRATION.md",
    "artifacts/U1H16_INDEPENDENT_CONTRIBUTION_MATERIAL_DIFFERENCE_TO_NEXT_MECHANISM_FORMATION_AND_SECOND_PRODUCTION_CONSTRUCTION/candidate/candidate_ord6.py",
    "artifacts/U1H16_INDEPENDENT_CONTRIBUTION_MATERIAL_DIFFERENCE_TO_NEXT_MECHANISM_FORMATION_AND_SECOND_PRODUCTION_CONSTRUCTION/u1h16_runner.py",
    "artifacts/U1H16_INDEPENDENT_CONTRIBUTION_MATERIAL_DIFFERENCE_TO_NEXT_MECHANISM_FORMATION_AND_SECOND_PRODUCTION_CONSTRUCTION/u1h16_pins.json",
]


def sha_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_pins_fail_closed():
    prereg_commit = os.environ.get("U1H16_PREREG_COMMIT", "")
    if len(prereg_commit) != 40 or any(c not in "0123456789abcdef" for c in prereg_commit):
        raise SystemExit("U1H16_PREREG_FAILED: missing/invalid U1H16_PREREG_COMMIT")
    cat = subprocess.run(["git", "cat-file", "-e", prereg_commit + "^{commit}"],
                         cwd=ROOT, capture_output=True, text=True)
    if cat.returncode != 0:
        raise SystemExit("U1H16_PREREG_FAILED: prereg commit absent")
    diff = subprocess.run(["git", "diff", "--quiet", prereg_commit, "--", *PREREG_FILES],
                          cwd=ROOT, capture_output=True, text=True)
    if diff.returncode != 0:
        raise SystemExit("U1H16_PREREG_FAILED: prereg files differ from pre-registration commit")
    pins_path = ART / "u1h16_pins.json"
    pins = json.loads(pins_path.read_text())
    g1 = sha_file(G1_PATH)
    sources = {rel: sha_file(ROOT / rel) for rel in SOURCE_PINS}
    actual = {
        "g1": g1, "sources": sources,
        "contract": sha_file(ROOT / PREREG_FILES[0]),
        "candidate": sha_file(ROOT / PREREG_FILES[1]),
        "runner": sha_file(ROOT / PREREG_FILES[2]),
    }
    expected = {
        "g1": pins["g1_sha256"], "sources": pins["sources"],
        "contract": pins["contract_sha256"],
        "candidate": pins["candidate_sha256"],
        "runner": pins["runner_sha256"],
    }
    ok = (actual == expected and g1 == G1_SHA and sources == SOURCE_PINS)
    info = {"prereg_commit": prereg_commit,
            "pins_path": str(pins_path.relative_to(ROOT)),
            "pins_sha256": sha_file(pins_path),
            "expected": expected, "actual": actual, "pins_ok": ok}
    if not ok:
        raise SystemExit("U1H16_PREREG_FAILED_PINS " + json.dumps(info, sort_keys=True))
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
            events.append(ev)
        elif arm == "candidate_ord_actual":
            w, ev = cand.evolve_ord6(w, mode="actual", record=True)
            events.append(ev)
        elif arm == "candidate_ord_qual_only":
            w, ev = cand.evolve_ord6(w, mode="qual_only", record=True)
            events.append(ev)
        elif arm == "candidate_ord_oldword_control":
            w, ev = cand.evolve_ord6(w, mode="oldword_control", record=True)
            events.append(ev)
        elif arm == "candidate_ord_actual_record_false":
            w, ev = cand.evolve_ord6(w, mode="actual", record=False)
            events.append({"kind": "candidate_record_false", "after": w.digest(),
                           "rows": w.base.rows, "tick": w.base.tick})
        else:
            raise ValueError(arm)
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
        checks = {k: canon(ev.get(k)) == canon(rec.get(k)) for k in fields}
        ok = all(checks.values())
        ok_all = ok_all and ok
        out.append({"step": s, "checks": checks, "ok": ok})
    return {"ok": ok_all, "per_step": out}


def compact_event(ev):
    rows = ev["image"]["base"]["rows"]
    keep = [
        "kind", "profile", "tick", "token", "before", "after", "status",
        "ord_status", "cost", "base_cost", "compare_cost", "ord_scan_cost",
        "ord_attempt_cost", "ord_closure_cost", "ord_staged_cost",
        "ord_lifecycle_cost", "ord_extra_cost", "active", "occupied",
        "accepted", "first_pass_accepted", "relation_changes", "firstfill",
        "allocation", "seal", "released", "conflict", "ord_global_validation",
        "ord_proposed", "ord_committed",
    ]
    out = {k: ev.get(k) for k in keep if k in ev}
    out.update({
        "S_pre": [r[st.S] for r in ev.get("pre_rel", rows)],
        "S_after": [r[st.S] for r in rows],
        "P0_after": [r[st.P0] for r in rows],
        "R0_after": [r[st.R0] for r in rows],
        "BORN_after": [r[st.BORN] for r in rows],
        "rows": rows, "history_after": ev["image"]["history"],
        "kind": "baseline" if "candidate_id" not in ev else "candidate",
    })
    return out


def rows_diff(a, b):
    ar = a["image"]["base"]["rows"]
    br = b["image"]["base"]["rows"]
    return [[j, k, br[j][k], ar[j][k]] for j in range(st.C)
            for k in range(len(ar[j])) if ar[j][k] != br[j][k]]


def provenance_negative_controls(preimage_rows):
    pre = tuple(tuple(x) for x in preimage_rows)
    tick = 40966
    # a) cycle mutual support
    cyc = [
        {"id": "A", "stage": 2, "reads": [{"field": [1, 38], "value": 1, "source": "stage1", "producers": ["B"]}], "writes": [[[1, 39], 0]]},
        {"id": "B", "stage": 2, "reads": [{"field": [1, 39], "value": 0, "source": "stage1", "producers": ["A"]}], "writes": [[[1, 38], 1]]},
    ]
    # b) rejected producer dangling
    dang = [{"id": "C", "stage": 2, "reads": [{"field": [1, 38], "value": 1, "source": "stage1", "producers": ["P_REJECTED"]}], "writes": [[[1, 39], 0]]}]
    # c) same-value source substitution (stage1 writes [0,38]=0 equal preimage, stage2 claims pre)
    same = [
        {"id": "S1:0:0", "stage": 1, "reads": [{"field": [0, 0], "value": pre[0][0], "source": "pre", "producers": []}], "writes": [[[0, 38], pre[0][38]]]},
        {"id": "S2:0:0", "stage": 2, "reads": [{"field": [0, 38], "value": pre[0][38], "source": "pre", "producers": []}], "writes": [[[0, 39], 0]]},
    ]
    # d) independent competing writes (no read dependency, different values)
    indep = [
        {"id": "S1:1:0", "stage": 1, "reads": [{"field": [1, 38], "value": pre[1][38], "source": "pre", "producers": []}], "writes": [[[1, 2], 30]]},
        {"id": "S2:1:28", "stage": 2, "reads": [{"field": [1, 38], "value": pre[1][38], "source": "pre", "producers": []}], "writes": [[[1, 2], 31]]},
    ]
    oldonly = [
        {"id": "S1:1:0", "stage": 1, "reads": [{"field": [1, 38], "value": pre[1][38], "source": "pre", "producers": [], "consumed": True}], "writes": [[[1, 2], 30]]},
        {"id": "S2:1:28", "stage": 2, "reads": [{"field": [1, 2], "value": 30, "source": "stage1", "producers": ["S1:1:0"], "consumed": False}], "writes": [[[1, 2], 0]]},
    ]
    cases = {"cycle_mutual_support": cyc, "dangling_rejected_producer": dang,
             "same_value_source_substitution": same, "independent_competing_write": indep,
             "old_only_pseudo_dependency": oldonly}
    out = {}
    for k, entries in cases.items():
        res = cand.commit_probe(pre, entries, {}, tick)
        out[k] = {"committed": res["committed"], "rejected": not res["committed"],
                  "reason": res.get("reason"),
                  "violation_reasons": sorted({v.get("reason") for v in res.get("violations", []) if v.get("reason")}),
                  "unresolved_fields": res.get("unresolved_fields", [])}
    return out

def evaluate_opening(idx, opening, events_by_arm, preimage_rows):
    actual = events_by_arm["candidate_ord_actual"]
    control = events_by_arm["candidate_ord_oldword_control"]
    base = events_by_arm["baseline_current"]
    silent = events_by_arm["candidate_ord_actual_record_false"]
    qual = events_by_arm["candidate_ord_qual_only"]
    # C1 proposed local material-word decode/read evidence
    c1_prop = []
    for s, ev in enumerate(actual):
        prop = ev.get("ord_proposed", {})
        if not prop.get("raw_word_changes"):
            continue
        for a in prop.get("attempts", []):
            if a.get("decision"):
                c1_prop.append({"step": s, "tick": ev["tick"], "actor": a["actor"],
                                "window": a["window"], "actual_new_word": a["actual_new_word"],
                                "derived_kind": a.get("derived_kind"),
                                "derived_writes": a.get("derived_writes"),
                                "changed_material_read_sources": a.get("changed_material_read_sources")})
    c1_proposed_ok = bool(c1_prop)
    # C1 committed new word relation really read/produced and all producers survive globally
    c1_commit = []
    for s, ev in enumerate(actual):
        comm = ev.get("ord_committed", {})
        if not comm.get("applied"):
            continue
        acc = ev.get("accepted", [])
        rows = ev["image"]["base"]["rows"]
        for n in comm.get("new_accepted", []):
            srcs = n.get("changed_material_read_sources", [])
            prod_ok = True
            for src in srcs:
                for pid in src.get("producers", []):
                    _, pa, pw = pid.split(":")
                    if not any(r["actor"] == int(pa) and r["address"] == int(pw) for r in acc):
                        prod_ok = False
            writes_present = all(rows[int(f[0])][int(f[1])] == v for f, v in n["relation"].get("writes", []))
            c1_commit.append({
                "step": s, "tick": ev["tick"], "actor": n["actor"],
                "address": n["address"], "old_word": n["old_word"],
                "new_word": n["new_word"], "kind": n["relation"]["kind"],
                "writes": n["relation"]["writes"],
                "changed_material_read_sources": srcs,
                "producers_survive": prod_ok, "writes_present": writes_present,
                "ok": bool(srcs and all(st.M <= x["field"][1] < st.BORN for x in srcs)
                           and prod_ok and writes_present and n["relation"].get("writes")),
            })
    c1_commit_ok = bool(c1_commit) and all(x["ok"] for x in c1_commit)
    # C2 cross-tick function persistence/regeneration under continuous input + successor use
    c2 = []
    for s, ev in enumerate(actual):
        comm = ev.get("ord_committed", {})
        if not comm.get("applied") or not comm.get("new_accepted"):
            continue
        later = []
        for t in range(s + 1, STEPS):
            ea = actual[t]
            later.append({
                "step": t, "tick": ea["tick"], "status": ea.get("status"),
                "ord_status": ea.get("ord_status"),
                "accepted_count": len(ea.get("accepted", [])),
                "write_count": sum(len(r.get("writes", [])) for r in ea.get("accepted", [])),
                "accepted": ea.get("accepted"),
                "rows": ea["image"]["base"]["rows"],
                "raw_word_changes": ea.get("ord_proposed", {}).get("raw_word_changes", []),
            })
        c2.append({"source_step": s, "later": later,
                   "ok": bool(later) and all(
                       x["status"] == "COMMIT" and x["write_count"] > 0
                       and (x.get("ord_status") == "COMMIT_QUALIFICATION" or bool(x["accepted"]))
                       for x in later)})
    c2_ok = bool(c2) and all(x["ok"] for x in c2)
    # C3 staged old/new version traceability + actual old/new joint production & successor consumption
    c3 = []
    for s, ev in enumerate(actual):
        comm = ev.get("ord_committed", {})
        prop = ev.get("ord_proposed", {})
        if prop.get("raw_word_changes") or comm.get("applied"):
            staged = prop.get("staged_versions", [])
            old_reads = [x for x in staged if x.get("read_by_proposed_new")]
            conflicts = [x for x in staged if x.get("old_new_value_conflict")]
            c3.append({
                "step": s, "tick": ev["tick"], "applied": bool(comm.get("applied")),
                "ord_status": ev.get("ord_status"),
                "staged_count": len(staged),
                "fields_with_old_new_conflict": len(conflicts),
                "old_version_read_by_new_count": len(old_reads),
                "committed_new_count": len(comm.get("new_accepted", [])),
                "committed_superseded_count": len(comm.get("superseded_ids", [])),
                "ok": bool(comm.get("applied") and old_reads and comm.get("new_accepted")
                           and comm.get("superseded_ids")),
            })
    c3_ok = bool(c3) and any(x["ok"] for x in c3)
    # C4 closure/negative controls/record_false/proposal-commit separation/cost
    neg = provenance_negative_controls(preimage_rows)
    neg_ok = all(v["rejected"] for v in neg.values())
    recfalse_ok = all(
        actual[s]["after"] == silent[s]["after"]
        and canon(actual[s]["image"]["base"]["rows"]) == canon(silent[s]["rows"])
        for s in range(STEPS)
    )
    sep_ok = True
    sep_details = []
    for s, ev in enumerate(actual):
        comm = ev.get("ord_committed", {})
        prop = ev.get("ord_proposed", {})
        rows = ev["image"]["base"]["rows"]
        if not comm.get("applied"):
            ok = (not comm.get("new_accepted") and not comm.get("qualifications")
                  and not comm.get("superseded_ids") and not comm.get("lifecycle_writes")
                  and [r[st.S] for r in rows] == comm.get("final_S"))
        else:
            ok = (rows[1][st.S] == comm.get("qualifications", [{}])[0].get("proposed_S")
                  if comm.get("qualifications") else True)
        cost_ok = (ev["cost"] == ev["base_cost"] + ev["history_fixed_cost"]
                   + ev["compare_cost"] + ev["ord_scan_cost"] + ev["ord_attempt_cost"]
                   + ev["ord_closure_cost"] + ev["ord_staged_cost"] + ev["ord_lifecycle_cost"])
        sep_ok = sep_ok and ok and cost_ok
        sep_details.append({"step": s, "applied": bool(comm.get("applied")),
                            "ord_status": ev.get("ord_status"),
                            "proposal_records": bool(prop.get("raw_word_changes") or prop.get("attempts")),
                            "fallback_reason": comm.get("fallback_reason"),
                            "sep_ok": ok, "cost_ok": cost_ok})
    c4_ok = bool(neg_ok and recfalse_ok and sep_ok)
    # C5 oldword control: rows/accepted equal baseline every step, no committed gains
    c5 = []
    for s in range(STEPS):
        c = control[s]
        b = base[s]
        c5.append({
            "step": s, "tick": c["tick"],
            "rows_equal_baseline": canon(c["image"]["base"]["rows"]) == canon(b["image"]["base"]["rows"]),
            "accepted_equal_baseline": canon(c.get("accepted")) == canon(b.get("accepted")),
            "committed_applied": bool(c["ord_committed"]["applied"]),
            "committed_new_empty": not c["ord_committed"]["new_accepted"],
            "raw_changes_recorded": len(c["ord_proposed"]["raw_word_changes"]),
            "ok": bool(canon(c["image"]["base"]["rows"]) == canon(b["image"]["base"]["rows"])
                       and canon(c.get("accepted")) == canon(b.get("accepted"))
                       and not c["ord_committed"]["applied"]
                       and not c["ord_committed"]["new_accepted"]),
        })
    c5_ok = all(x["ok"] for x in c5)
    raw_actual = [len(ev.get("ord_proposed", {}).get("raw_word_changes", [])) for ev in actual]
    raw_control = [len(ev.get("ord_proposed", {}).get("raw_word_changes", [])) for ev in control]
    c6_details = []
    for s in range(STEPS):
        a = actual[s]; q = qual[s]
        if not a.get("ord_committed", {}).get("applied"):
            continue
        a_new = len(a["ord_committed"].get("new_accepted", []))
        q_new = len(q["ord_committed"].get("new_accepted", []))
        same_diff = canon(a["image"]["base"]["rows"]) != canon(q["image"]["base"]["rows"])
        # successor production step strictly after commit where actual vs qual_only accepted/rows differ and actual consumes committed value
        succ = None
        for t in range(s + 1, STEPS):
            if (canon(actual[t]["image"]["base"]["rows"]) != canon(qual[t]["image"]["base"]["rows"])
                    or canon(actual[t].get("accepted")) != canon(qual[t].get("accepted"))):
                succ = t
                break
        second = None
        if succ is not None:
            # require later step u>succ where actual accepted reads/consumes a field written by successor t and produces nonempty writes differing from qual_only
            prev_changed = {tuple(x[0]) for x in actual[succ].get("relation_changes", [])}
            for u in range(succ + 1, STEPS):
                cons = any(
                    any(tuple(f) in prev_changed for f, v in r.get("reads", []))
                    and r.get("writes")
                    for r in actual[u].get("accepted", [])
                )
                diff_u = (canon(actual[u]["image"]["base"]["rows"]) != canon(qual[u]["image"]["base"]["rows"])
                          or canon(actual[u].get("accepted")) != canon(qual[u].get("accepted")))
                if cons and diff_u:
                    second = u
                    break
        c6_details.append({"step": s, "tick": a["tick"], "actual_new": a_new,
                           "qual_only_new": q_new, "same_step_rows_diff": same_diff,
                           "successor_step": succ, "second_production_step": second,
                           "horizon_steps": STEPS,
                           "ok": bool(a_new > 0 and q_new == 0 and succ is not None and second is not None)})
    c6_ok = bool(c6_details) and all(x["ok"] for x in c6_details)
    positive = bool(c1_commit_ok and c2_ok and c3_ok and c4_ok and c5_ok and c6_ok)
    return {
        "opening_idx": idx, "opening": opening,
        "baseline_identity_ok": None,
        "c1_proposed_local_decode": c1_proposed_ok,
        "c1_proposed_details": c1_prop,
        "c1_committed_new_word_production": c1_commit_ok,
        "c1_commit_details": c1_commit,
        "c2_function_persistence_successor": c2_ok,
        "c2_details": c2,
        "c3_staged_old_new_inheritance": c3_ok,
        "c3_details": c3,
        "c4_closure_controls_record_false_cost": c4_ok,
        "c4_details": {"negative_controls": neg, "record_false_equal": recfalse_ok,
                       "proposal_commit_separation": sep_details},
        "c5_oldword_control": c5_ok,
        "c5_details": c5,
        "c6_mechanism_reformation_second_production": c6_ok,
        "c6_independent_contribution_counterfactual_details": c6_details,
        "raw_word_change_counts_actual_vs_control": [raw_actual, raw_control],
        "rows_diff_actual_vs_baseline_per_step": [rows_diff(actual[s], base[s]) for s in range(STEPS)],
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
        w0 = restore_from_g1_record(rec)
        if not st.legal(w0.base.rows, w0.base.tick) or not st.legal(w0.history, w0.base.tick):
            raise AssertionError(("opening illegal", op))
    ledger_path = ART / "u1h16_events.jsonl.gz"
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
            except Exception as exc:
                errors.append({"opening_idx": idx, "arm": arm, "error": repr(exc)})
                events = []
            events_by_arm[arm] = events
            total_transitions += len(events)
            for s, ev in enumerate(events):
                ledger_entries.append({"opening_idx": idx, "opening": opening,
                                       "arm": arm, "step": s, "event": ev})
        if len(errors) == 0:
            baseline_id = compare_baseline_to_archive(events_by_arm["baseline_current"], g1, idx)
            res = evaluate_opening(idx, opening, events_by_arm, g1[idx]["image"]["base"]["rows"])
            res["baseline_identity_ok"] = baseline_id["ok"]
            res["baseline_identity"] = baseline_id
            res["arm_summaries"] = {
                arm: ([compact_event(ev) if "image" in ev else ev for ev in events_by_arm[arm]])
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
        status = "U1H16_EXECUTION_ERROR_REPORTED_AS_IS"
    elif positive:
        status = "U1H16_PREREGISTERED_FUNCTION_INHERITANCE_POSITIVE"
    else:
        status = "U1H16_PREREGISTERED_MATRIX_NO_POSITIVE_CHAIN"
    result = {
        "task": "U1H16_INDEPENDENT_CONTRIBUTION_MATERIAL_DIFFERENCE_TO_NEXT_MECHANISM_FORMATION_AND_SECOND_PRODUCTION_CONSTRUCTION",
        "role": "B/C/Codex",
        "input_baseline": "34042a63c8a2becf604f97a65b347c3570dbee64",
        "pre_registration_separate_commit_sha": pins["prereg_commit"],
        "deliverable_kind": "bounded fixed-input continuous engineering computation on 1 committed G1 opening x 4 arms x 3 steps = 12 calls, independent persistence/closure/inheritance candidate; no natural run/synthetic/executor gate",
        "natural_run": False, "ready_to_run": False, "old_algebra_rerun": False,
        "pins": pins,
        "matrix": {
            "openings": OPENINGS, "arms": ARMS, "steps_per_arm": STEPS,
            "total_engineering_transitions": total_transitions,
            "ledger_path": "artifacts/U1H16_INDEPENDENT_CONTRIBUTION_MATERIAL_DIFFERENCE_TO_NEXT_MECHANISM_FORMATION_AND_SECOND_PRODUCTION_CONSTRUCTION/u1h16_events.jsonl.gz",
            "ledger_sha256": ledger_sha,
            "all_baseline_identity_ok": all_baseline_ok,
        },
        "candidate_rule": {
            "candidate_id": cand.CANDIDATE_ID, "law": cand.LAW_NAME,
            "file": "artifacts/U1H16_INDEPENDENT_CONTRIBUTION_MATERIAL_DIFFERENCE_TO_NEXT_MECHANISM_FORMATION_AND_SECOND_PRODUCTION_CONSTRUCTION/candidate/candidate_ord6.py",
            "delta": "Frozen first pass; generic raw material word change qualification (S restored only for decode view; actual changed word; non-S production; stage1 changed-material source); global read-source/stage/cycle/root validator over ALL kept+new entries; staged old/new version records; proposal vs committed separated; fallback baseline on conflict/illegal/validation; record=False same state; explicit scan/attempt/closure/staged/lifecycle cost; no cross-step private version store/input override.",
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
            "pins_checked_fail_closed_including_runner": True,
            "no_post_run_extension_or_rerun": True,
            "no_natural_original_opening_or_natural_lineage": True,
            "frozen_U1R_unmodified": True,
            "independent_candidate_module_only": True,
            "no_old_algebra_or_executor_gate": True,
            "stage9_10_not_passed": True,
        },
        "status": status,
    }
    (ART / "u1h16_result.json").write_text(
        json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n")
    print(json.dumps({
        "status": status, "pins_ok": pins["pins_ok"],
        "transitions": total_transitions,
        "all_baseline_identity_ok": all_baseline_ok,
        "positive": result["summary"]["positive_chain_openings"],
        "ledger_sha256": ledger_sha, "errors": errors,
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
