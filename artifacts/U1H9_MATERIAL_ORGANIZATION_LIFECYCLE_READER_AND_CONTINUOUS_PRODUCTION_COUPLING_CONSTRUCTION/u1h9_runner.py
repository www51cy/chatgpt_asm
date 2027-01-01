#!/usr/bin/env python3
"""U1H9 pre-registered bounded continuous engineering runner (9 transitions).

Pre-registration (contract, candidate, runner, pins) is committed BEFORE this
script is executed.  It fails closed on pins/commit identity, runs one fixed
opening x 3 arms x 3 steps matrix once, and writes result/ledger as-is.
No post-run contract/criteria/parameter change, extension, or rerun.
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
import candidate_mlc1 as cand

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
    "idx": 76, "tick": 41061, "profile": "unified",
    "segment": "store/writer/segments/000000697953-000000698224.jsonl.gz",
}]
STEPS = 3
ARMS = ["baseline_current", "candidate_mlc_actual", "candidate_mlc_oldword_control"]
PREREG_FILES = [
    "artifacts/U1H9_MATERIAL_ORGANIZATION_LIFECYCLE_READER_AND_CONTINUOUS_PRODUCTION_COUPLING_CONSTRUCTION/U1H9_PREREGISTRATION.md",
    "artifacts/U1H9_MATERIAL_ORGANIZATION_LIFECYCLE_READER_AND_CONTINUOUS_PRODUCTION_COUPLING_CONSTRUCTION/candidate/candidate_mlc1.py",
    "artifacts/U1H9_MATERIAL_ORGANIZATION_LIFECYCLE_READER_AND_CONTINUOUS_PRODUCTION_COUPLING_CONSTRUCTION/u1h9_runner.py",
    "artifacts/U1H9_MATERIAL_ORGANIZATION_LIFECYCLE_READER_AND_CONTINUOUS_PRODUCTION_COUPLING_CONSTRUCTION/u1h9_pins.json",
]


def sha_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_pins_fail_closed():
    prereg_commit = os.environ.get("U1H9_PREREG_COMMIT", "")
    if len(prereg_commit) != 40 or any(c not in "0123456789abcdef" for c in prereg_commit):
        raise SystemExit("U1H9_PREREG_FAILED: missing/invalid U1H9_PREREG_COMMIT")
    cat = subprocess.run(["git", "cat-file", "-e", prereg_commit + "^{commit}"],
                         cwd=ROOT, capture_output=True, text=True)
    if cat.returncode != 0:
        raise SystemExit("U1H9_PREREG_FAILED: prereg commit absent")
    diff = subprocess.run(["git", "diff", "--quiet", prereg_commit, "--", *PREREG_FILES],
                          cwd=ROOT, capture_output=True, text=True)
    if diff.returncode != 0:
        raise SystemExit("U1H9_PREREG_FAILED: prereg files differ from pre-registration commit")
    pins_path = ART / "u1h9_pins.json"
    pins = json.loads(pins_path.read_text())
    g1 = sha_file(G1_PATH)
    sources = {rel: sha_file(ROOT / rel) for rel in SOURCE_PINS}
    actual = {
        "g1": g1,
        "sources": sources,
        "contract": sha_file(ROOT / PREREG_FILES[0]),
        "candidate": sha_file(ROOT / PREREG_FILES[1]),
        "runner": sha_file(ROOT / PREREG_FILES[2]),
    }
    expected = {
        "g1": pins["g1_sha256"],
        "sources": pins["sources"],
        "contract": pins["contract_sha256"],
        "candidate": pins["candidate_sha256"],
        "runner": pins["runner_sha256"],
    }
    ok = (actual == expected and g1 == G1_SHA and sources == SOURCE_PINS)
    info = {
        "prereg_commit": prereg_commit,
        "pins_path": str(pins_path.relative_to(ROOT)),
        "pins_sha256": sha_file(pins_path),
        "expected": expected, "actual": actual, "pins_ok": ok,
    }
    if not ok:
        raise SystemExit("U1H9_PREREG_FAILED_PINS " + json.dumps(info, sort_keys=True))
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
        elif arm == "candidate_mlc_actual":
            w, ev = cand.evolve_mlc1(w, mode="actual", record=True)
        elif arm == "candidate_mlc_oldword_control":
            w, ev = cand.evolve_mlc1(w, mode="oldword_control", record=True)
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
        checks = {k: canon(ev.get(k)) == canon(rec.get(k)) for k in fields}
        ok = all(checks.values())
        ok_all = ok_all and ok
        out.append({"step": s, "checks": checks, "ok": ok})
    return {"ok": ok_all, "per_step": out}


def compact_event(ev):
    rows = ev["image"]["base"]["rows"]
    keep = [
        "kind", "profile", "tick", "token", "before", "after", "status",
        "mlc_status", "cost", "base_cost", "compare_cost", "mlc_scan_cost",
        "mlc_attempt_cost", "mlc_lifecycle_cost", "mlc_extra_cost",
        "active", "occupied", "accepted", "first_pass_accepted",
        "relation_changes", "firstfill", "allocation", "seal", "released",
        "conflict", "mlc_raw_word_changes", "mlc_attempts",
        "mlc_qualifications", "mlc_superseded", "mlc_conflicts",
        "mlc_lifecycle_writes", "mlc_new_accepted",
    ]
    out = {k: ev.get(k) for k in keep if k in ev}
    out.update({
        "S_pre": [r[st.S] for r in ev.get("pre_rel", rows)],
        "S_after": [r[st.S] for r in rows],
        "P0_after": [r[st.P0] for r in rows],
        "R0_after": [r[st.R0] for r in rows],
        "BORN_after": [r[st.BORN] for r in rows],
        "rows": rows,
        "history_after": ev["image"]["history"],
    })
    if "candidate_id" not in ev:
        out["kind"] = "baseline"
    else:
        out["kind"] = "candidate"
    return out


def state_diff(a, b):
    """Rows diff: b is reference, a is actual; return [j,k,b_val,a_val]."""
    ar = a["image"]["base"]["rows"]
    br = b["image"]["base"]["rows"]
    return [[j, k, br[j][k], ar[j][k]] for j in range(st.C)
            for k in range(len(ar[j])) if ar[j][k] != br[j][k]]


def evaluate_opening(idx, opening, events_by_arm):
    actual = events_by_arm["candidate_mlc_actual"]
    control = events_by_arm["candidate_mlc_oldword_control"]
    base = events_by_arm["baseline_current"]
    # C1 material word change -> qualified new native relation actually consumed/produced.
    c1_steps = []
    for s, ev in enumerate(actual):
        if not ev.get("mlc_raw_word_changes"):
            continue
        for n in ev.get("mlc_new_accepted", []):
            relim = n["relation"]
            srcs = n.get("changed_material_read_sources", [])
            # producer survival in final accepted
            prod_ok = True
            for src in srcs:
                for pid in src.get("producers", []):
                    _, pa, pw = pid.split(":")
                    pa, pw = int(pa), int(pw)
                    if not any(r["actor"] == pa and r["address"] == pw
                               for r in ev.get("accepted", [])):
                        prod_ok = False
            final_rows = ev["image"]["base"]["rows"]
            writes_present = all(final_rows[int(f[0])][int(f[1])] == v
                                 for f, v in relim.get("writes", []))
            c1_steps.append({
                "step": s, "tick": ev["tick"], "actor": n["actor"],
                "address": n["address"], "old_word": n["old_word"],
                "new_word": n["new_word"], "kind": relim["kind"],
                "writes": relim["writes"],
                "changed_material_read_sources": srcs,
                "read_producers_survive": prod_ok,
                "writes_present_in_final_rows": writes_present,
                "ok": bool(srcs and all(st.M <= sc["field"][1] < st.BORN for sc in srcs)
                           and prod_ok and writes_present and relim.get("writes")),
            })
    c1 = bool(c1_steps) and all(x["ok"] for x in c1_steps)

    # C2 lifecycle qualification persists to later step actor live/production.
    c2 = []
    qual_steps = []
    for s, ev in enumerate(actual):
        if ev.get("mlc_qualifications"):
            qual_steps.append(s)
    for s in qual_steps:
        qs = actual[s].get("mlc_qualifications", [])
        later = []
        for t in range(s + 1, STEPS):
            ea = actual[t]
            later.append({
                "step": t, "tick": ea["tick"],
                "status": ea.get("status"),
                "active": ea.get("active"),
                "S_pre": [r[st.S] for r in ea["pre_rel"]],
                "accepted_count": len(ea.get("accepted", [])),
                "write_count": sum(len(r.get("writes", [])) for r in ea.get("accepted", [])),
                "accepted": ea.get("accepted"),
                "relation_changes": ea.get("relation_changes"),
                "mlc_status": ea.get("mlc_status"),
            })
        c2.append({
            "source_step": s, "qualifications": qs, "later": later,
            "ok": bool(later) and all(
                x["status"] == "COMMIT" and x["write_count"] > 0
                and any(x["S_pre"][q["actor"]] == 2 for q in qs)
                for x in later
            ),
        })
    c2_ok = bool(c2) and all(x["ok"] for x in c2)

    # C3 old/new atomic consistency + exact superseded conflict + at least one kept old non-S function.
    c3 = []
    for s, ev in enumerate(actual):
        if not ev.get("mlc_qualifications"):
            continue
        superseded = {x["producer_id"] for x in ev.get("mlc_superseded", [])}
        first = ev.get("first_pass_accepted", [])
        acc = ev.get("accepted", [])
        kept = [r for r in first if "S1:%d:%d" % (r["actor"], r["address"]) not in superseded]
        kept_present = all(any(r == kr for r in acc) for kr in kept)
        kept_writes_present = all(
            ev["image"]["base"]["rows"][f[0]][f[1]] == v
            for r in kept for f, v in r["writes"]
        )
        supersede_records_ok = all(
            x.get("reasons") and x.get("note") for x in ev.get("mlc_superseded", [])
        )
        conflict_recorded = bool(ev.get("mlc_conflicts"))
        kept_nonhalt = [r for r in kept if r.get("kind") != "HALT"]
        c3.append({
            "step": s, "tick": ev["tick"],
            "first_count": len(first), "superseded_count": len(superseded),
            "kept_count": len(kept), "kept_nonhalt_count": len(kept_nonhalt),
            "kept_present_in_final": kept_present,
            "kept_writes_present": kept_writes_present,
            "supersede_records_complete": supersede_records_ok,
            "conflicts_recorded": conflict_recorded,
            "conflict_fields": ev.get("conflict"),
            "ok": bool(kept_present and kept_writes_present
                       and supersede_records_ok and conflict_recorded
                       and len(kept_nonhalt) > 0),
        })
    c3_ok = bool(c3) and all(x["ok"] for x in c3)

    # C4 old-word control: same raw changes but no qualification/new relation and state rows equal baseline.
    c4 = []
    for s in range(STEPS):
        c = control[s]
        b = base[s]
        c4.append({
            "step": s, "tick": c["tick"],
            "raw_word_changes_present": bool(c.get("mlc_raw_word_changes")),
            "qualifications_empty": len(c.get("mlc_qualifications", [])) == 0,
            "new_accepted_empty": len(c.get("mlc_new_accepted", [])) == 0,
            "accepted_equal_baseline": canon(c.get("accepted")) == canon(b.get("accepted")),
            "rows_equal_baseline": canon(c["image"]["base"]["rows"]) == canon(b["image"]["base"]["rows"]),
            "ok": bool(c.get("mlc_raw_word_changes") and not c.get("mlc_qualifications")
                       and not c.get("mlc_new_accepted")
                       and canon(c.get("accepted")) == canon(b.get("accepted"))
                       and canon(c["image"]["base"]["rows"]) == canon(b["image"]["base"]["rows"])),
        })
    c4_ok = bool(c4) and all(x["ok"] for x in c4)

    positive = bool(c1 and c2_ok and c3_ok and c4_ok)
    return {
        "opening_idx": idx, "opening": opening,
        "baseline_identity_ok": None,
        "c1_material_word_qualification_production": c1,
        "c1_details": c1_steps,
        "c2_lifecycle_continuous_reader": c2_ok,
        "c2_details": c2,
        "c3_old_new_atomic_conflict": c3_ok,
        "c3_details": c3,
        "c4_oldword_control": c4_ok,
        "c4_details": c4,
        "diffs_actual_vs_baseline_per_step": [state_diff(actual[s], base[s]) for s in range(STEPS)],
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
    ledger_path = ART / "u1h9_events.jsonl.gz"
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
                ledger_entries.append({
                    "opening_idx": idx, "opening": opening, "arm": arm,
                    "step": s, "event": ev,
                })
        if len(errors) == 0:
            baseline_id = compare_baseline_to_archive(events_by_arm["baseline_current"], g1, idx)
            res = evaluate_opening(idx, opening, events_by_arm)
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
        status = "U1H9_EXECUTION_ERROR_REPORTED_AS_IS"
    elif positive:
        status = "U1H9_PREREGISTERED_LIFECYCLE_READER_COUPLING_POSITIVE"
    else:
        status = "U1H9_PREREGISTERED_MATRIX_NO_POSITIVE_CHAIN"
    result = {
        "task": "U1H9_MATERIAL_ORGANIZATION_LIFECYCLE_READER_AND_CONTINUOUS_PRODUCTION_COUPLING_CONSTRUCTION",
        "role": "B/C/Codex",
        "input_baseline": "412ecd5fd978bd2f1b6a37e4a014b0a362ab98ed",
        "pre_registration_separate_commit_sha": pins["prereg_commit"],
        "deliverable_kind": "bounded fixed-input continuous engineering computation on 1 committed G1 opening x 3 arms x 3 steps = 9 transitions, independent material-word lifecycle coupling candidate; no natural run/synthetic/executor gate",
        "natural_run": False,
        "ready_to_run": False,
        "old_algebra_rerun": False,
        "pins": pins,
        "matrix": {
            "openings": OPENINGS, "arms": ARMS, "steps_per_arm": STEPS,
            "total_engineering_transitions": total_transitions,
            "ledger_path": "artifacts/U1H9_MATERIAL_ORGANIZATION_LIFECYCLE_READER_AND_CONTINUOUS_PRODUCTION_COUPLING_CONSTRUCTION/u1h9_events.jsonl.gz",
            "ledger_sha256": ledger_sha,
            "all_baseline_identity_ok": all_baseline_ok,
        },
        "candidate_rule": {
            "candidate_id": cand.CANDIDATE_ID,
            "law": cand.LAW_NAME,
            "file": "artifacts/U1H9_MATERIAL_ORGANIZATION_LIFECYCLE_READER_AND_CONTINUOUS_PRODUCTION_COUPLING_CONSTRUCTION/candidate/candidate_mlc1.py",
            "delta": "Frozen G1 first pass. After accepted writes, raw changed material word windows of active actors whose S became 3 in same pass are generically qualification candidates; S-only restored view S=2 runs frozen derive on actual new word; valid new relation must be frozen-derivable, match actual new word, have nonempty writes with non-S production, reads material changed by accepted stage1 producers rooted preimage/stage1. Qualification supersedes old-word relation at changed window and all accepted S writers for that actor (recorded conflicts), writes generic lifecycle S=2/FAULT=0, keeps all other accepted relations; fallback to frozen first pass on conflict/illegal; explicit scan/attempt/lifecycle cost. oldword_control reverts word cells in qualification derive basis as diagnostic only, not positive.",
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
    (ART / "u1h9_result.json").write_text(
        json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n"
    )
    print(json.dumps({
        "status": status,
        "pins_ok": pins["pins_ok"],
        "transitions": total_transitions,
        "all_baseline_identity_ok": all_baseline_ok,
        "positive": result["summary"]["positive_chain_openings"],
        "ledger_sha256": ledger_sha,
        "errors": errors,
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
