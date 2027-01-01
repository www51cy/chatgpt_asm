#!/usr/bin/env python3
"""U1H6 pre-registered bounded engineering runner (12 transitions).

The pre-registration contract, candidate, runner and pins are committed BEFORE
this runner is executed.  It fails closed on pins/commit identity, runs the
fixed 1 opening x 3 arms x 4 steps matrix exactly once, and writes result and
ledger as-is.  No post-run search/extension/rerun is performed.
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
import candidate_mav1 as cand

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
    {"idx": 288, "tick": 4449, "profile": "compat", "segment": "000000075617-000000075888"},
]
STEPS = 4
ARMS = ["baseline_current", "candidate_mav_actual", "candidate_mav_variant0"]
PREREG_FILES = [
    "artifacts/U1H6_PRODUCT_VALUE_DETERMINED_PROCESSING_MAPPING_AND_JOINT_FUNCTION_COMPATIBILITY/U1H6_PREREGISTRATION.md",
    "artifacts/U1H6_PRODUCT_VALUE_DETERMINED_PROCESSING_MAPPING_AND_JOINT_FUNCTION_COMPATIBILITY/candidate/candidate_mav1.py",
    "artifacts/U1H6_PRODUCT_VALUE_DETERMINED_PROCESSING_MAPPING_AND_JOINT_FUNCTION_COMPATIBILITY/u1h6_runner.py",
    "artifacts/U1H6_PRODUCT_VALUE_DETERMINED_PROCESSING_MAPPING_AND_JOINT_FUNCTION_COMPATIBILITY/u1h6_pins.json",
]


def sha_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_pins_fail_closed():
    prereg_commit = os.environ.get("U1H6_PREREG_COMMIT", "")
    if len(prereg_commit) != 40 or any(c not in "0123456789abcdef" for c in prereg_commit):
        raise SystemExit("U1H6_PREREG_FAILED: missing/invalid U1H6_PREREG_COMMIT")
    cat = subprocess.run(["git", "cat-file", "-e", prereg_commit + "^{commit}"],
                         cwd=ROOT, capture_output=True, text=True)
    if cat.returncode != 0:
        raise SystemExit("U1H6_PREREG_FAILED: prereg commit absent")
    diff = subprocess.run(["git", "diff", "--quiet", prereg_commit, "--", *PREREG_FILES],
                          cwd=ROOT, capture_output=True, text=True)
    if diff.returncode != 0:
        raise SystemExit("U1H6_PREREG_FAILED: prereg files differ from pre-registration commit")
    pins_path = ART / "u1h6_pins.json"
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
        raise SystemExit("U1H6_PREREG_FAILED_PINS " + json.dumps(info, sort_keys=True))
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
        elif arm == "candidate_mav_actual":
            w, ev = cand.evolve_mav1(w, mode="actual", record=True)
        elif arm == "candidate_mav_variant0":
            w, ev = cand.evolve_mav1(w, mode="variant", record=True)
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
    return {
        "kind": "candidate" if "candidate_id" in ev else "baseline",
        "profile": ev.get("profile"), "tick": ev.get("tick"), "token": ev.get("token"),
        "before": ev.get("before"), "after": ev.get("after"),
        "status": ev.get("status"), "mav_status": ev.get("mav_status"),
        "cost": ev.get("cost"), "base_cost": ev.get("base_cost"),
        "compare_cost": ev.get("compare_cost"), "mav_extra_cost": ev.get("mav_extra_cost"),
        "active": ev.get("active"), "occupied": ev.get("occupied"),
        "accepted": ev.get("accepted"),
        "first_pass_accepted": ev.get("first_pass_accepted"),
        "relation_changes": ev.get("relation_changes"),
        "firstfill": ev.get("firstfill"),
        "allocation": ev.get("allocation"), "seal": ev.get("seal"),
        "released": ev.get("released"), "conflict": ev.get("conflict"),
        "mav_material_changed_fields": ev.get("mav_material_changed_fields"),
        "mav_mapping_details": ev.get("mav_mapping_details"),
        "mav_second_pass_accepted": ev.get("mav_second_pass_accepted"),
        "mav_rejected": ev.get("mav_rejected"),
        "P0_after": [r[st.P0] for r in rows],
        "R0_after": [r[st.R0] for r in rows],
        "S_after": [r[st.S] for r in rows],
        "BORN_after": [r[st.BORN] for r in rows],
        "rows": rows,
        "history_after": ev["image"]["history"],
    }


def row_diff(a, b):
    ar = a["image"]["base"]["rows"]
    br = b["image"]["base"]["rows"]
    return [
        [j, k, br[j][k], ar[j][k]]
        for j in range(st.C) for k in range(len(ar[j])) if ar[j][k] != br[j][k]
    ]


def mapping_records(ev):
    return [d for d in ev.get("mav_mapping_details", []) if d.get("decision")]


def diff_records(actual, variant):
    amap = {(d["actor"], d["address"]): d for d in mapping_records(actual)}
    vmap = {(d["actor"], d["address"]): d for d in mapping_records(variant)}
    out = []
    for key in sorted(set(amap) & set(vmap)):
        a = amap[key]
        v = vmap[key]
        out.append({
            "actor": a["actor"], "address": a["address"], "kind": a["kind"],
            "source_field": a["source_field"],
            "actual_source_consumed": a["source_consumed"],
            "variant_source_consumed": v["source_consumed"],
            "actual_selected_value": a["selected_value"],
            "variant_selected_value": v["selected_value"],
            "actual_mapped_word": a["mapped_word"],
            "variant_mapped_word": v["mapped_word"],
            "actual_writes": a["writes"],
            "variant_writes": v["writes"],
            "actual_target_reads": a["target_reads"],
            "variant_target_reads": v["target_reads"],
            "selected_values_differ": a["selected_value"] != v["selected_value"],
            "source_values_differ": a["source_consumed"][1] != v["source_consumed"][1],
            "target_reads_differ": canon(a["target_reads"]) != canon(v["target_reads"]),
            "writes_differ": canon(a["writes"]) != canon(v["writes"]),
        })
    return out


def evaluate_opening(idx, opening, g1, events_by_arm):
    actual = events_by_arm["candidate_mav_actual"]
    variant = events_by_arm["candidate_mav_variant0"]
    base = events_by_arm["baseline_current"]
    map_steps = []
    for s, ev in enumerate(actual):
        recs = mapping_records(ev)
        if recs:
            map_steps.append({
                "step": s, "tick": ev["tick"], "mav_status": ev.get("mav_status"),
                "records": recs, "extra_cost": ev.get("mav_extra_cost"),
            })
    # C1 genuine consumed material value and mapped target.
    c1_checks = []
    for ms in map_steps:
        s = ms["step"]
        ev = actual[s]
        accepted_keys = {(r["actor"], r["address"]) for r in ev["accepted"]}
        for d in ms["records"]:
            src = d["source_field"]
            src_val = actual[s]["pre_rel"][src[0]][src[1]]
            fp_union = {}
            for fr in actual[s].get("first_pass_accepted", []):
                for ff, vv in fr.get("writes", []):
                    fp_union[tuple(ff)] = vv
            rows1_expected = st.patch(actual[s]["pre_rel"], fp_union)
            rows1_val = rows1_expected[src[0]][src[1]]
            offered_match = any(
                r["actor"] == d["actor"] and r["address"] == d["address"]
                and any(f == src for f, vv in r["reads"])
                for r in actual[s]["offered"]
            )
            target_ok = any(
                len(tr) == 2 and tr[0] == [src[0], st.M + d["selected_value"]]
                for tr in d.get("target_reads", [])
            )
            source_changed = rows1_val != src_val
            c1_checks.append({
                "step": s, "actor": d["actor"], "address": d["address"],
                "source_field": src, "source_value_pre": src_val,
                "source_value_rows1_expected": rows1_val,
                "source_value_consumed": d["source_consumed"][1],
                "selected_value": d["selected_value"],
                "source_is_material": st.M <= src[1] < st.BORN,
                "source_was_changed_by_first_pass": source_changed,
                "source_consumed_equals_rows1_value": d["source_consumed"][1] == rows1_val,
                "source_consumed_equals_selected": d["source_consumed"][1] == d["selected_value"],
                "offered_relation_read_source": offered_match,
                "accepted_relation_present": (d["actor"], d["address"]) in accepted_keys,
                "target_read_uses_selected_address": target_ok,
                "mapped_writes_nonempty": bool(d["writes"]),
                "all_ok": bool(
                    st.M <= src[1] < st.BORN and source_changed and offered_match
                    and d["source_consumed"][1] == rows1_val
                    and (d["actor"], d["address"]) in accepted_keys and target_ok
                    and bool(d["writes"])
                ),
            })
    c1 = bool(c1_checks) and all(x["all_ok"] for x in c1_checks)

    # C2 effective value-dependent production consequence: actual vs variant state rows differ
    c2 = []
    for ms in map_steps:
        s = ms["step"]
        if s >= len(actual) or s >= len(variant):
            continue
        diffs = row_diff(actual[s], variant[s])
        diffs_base = row_diff(actual[s], base[s]) if s < len(base) else []
        drecs = diff_records(actual[s], variant[s])
        c2.append({
            "step": s, "tick": actual[s]["tick"],
            "actual_vs_variant_state_diffs": diffs,
            "actual_vs_baseline_state_diffs": diffs_base,
            "actual_vs_variant_mapping_diffs": drecs,
            "actual_vs_variant_firstfill_differ":
                canon(actual[s].get("firstfill")) != canon(variant[s].get("firstfill")),
            "actual_vs_variant_relation_changes_differ":
                canon(actual[s].get("relation_changes")) != canon(variant[s].get("relation_changes")),
            "ok": bool(diffs) and bool(drecs) and all(
                x["selected_values_differ"] and x["source_values_differ"]
                and x["target_reads_differ"] and x["writes_differ"] for x in drecs
            ),
        })
    c2_ok = bool(c2) and all(x["ok"] for x in c2)

    # C3 old effective relations remain accepted and produce old writes under generic rules
    c3 = []
    for s in range(STEPS):
        a = actual[s]
        b = base[s]
        a_final = canon(a.get("accepted", []))
        a_first = canon(a.get("first_pass_accepted", []))
        b_acc = canon(b.get("accepted", []))
        first_equals_baseline = a_first == b_acc
        first_equals_baseline_required = (s in {ms["step"] for ms in map_steps})
        final_has_first = all(rel in a_final for rel in a_first)
        rejected_conflict = [r for r in a.get("mav_rejected", [])
                             if r.get("reason") == "symmetric_writer_conflict"]
        # Old writes of first-pass accepted relations must survive in rows if no conflict.
        old_writes_present = True
        rows_a = a["image"]["base"]["rows"]
        for r in a.get("first_pass_accepted", []):
            for f, v in r.get("writes", []):
                if rows_a[f[0]][f[1]] != v:
                    old_writes_present = False
        c3.append({
            "step": s, "tick": a["tick"],
            "first_pass_equals_baseline": first_equals_baseline,
            "first_pass_equals_baseline_required": first_equals_baseline_required,
            "final_contains_first_pass": final_has_first,
            "old_writes_present_in_final_rows": old_writes_present,
            "old_relations_rejected_by_conflict": rejected_conflict,
            "ok": (first_equals_baseline or not first_equals_baseline_required)
                  and final_has_first and old_writes_present
                  and not rejected_conflict,
        })
    # Generic symmetric rule self-check (pure, no machine state): old and new both rejected.
    from u1r.relations import Rel
    r_old = Rel(0, 0, (0, 0, 0, 0), "WRITE", (), (((0, st.M + 20), 1),))
    r_new = Rel(0, 4, (0, 0, 0, 0), "WRITE", (), (((0, st.M + 20), 2),))
    _, acc_sym, conf_sym, st_sym, rej_sym = cand._symmetric_compose(
        base[0]["pre_rel"], (r_old,), (r_new,), base[0]["tick"]
    )
    symmetric_rule_check = {
        "both_writers_rejected": len(acc_sym) == 0 and len(rej_sym) == 2,
        "conflict_fields": [[int(f[0]), int(f[1])] for f in conf_sym],
        "status": st_sym,
        "no_old_priority": len(acc_sym) == 0,
    }
    c3_ok = all(x["ok"] for x in c3) and symmetric_rule_check["no_old_priority"]

    # C4 material-value counterfactual v1 != v2 with identical opening/old relations.
    c4 = []
    for ms in map_steps:
        s = ms["step"]
        a = actual[s]
        v = variant[s]
        drecs = diff_records(a, v)
        pre_equal = canon(a.get("pre_rel")) == canon(v.get("pre_rel"))
        history_equal = canon(a.get("history")) == canon(v.get("history"))
        delta_equal = canon(a.get("delta")) == canon(v.get("delta"))
        active_equal = canon(a.get("active")) == canon(v.get("active"))
        first_equal = canon(a.get("first_pass_accepted")) == canon(v.get("first_pass_accepted"))
        rows_diff = row_diff(a, v)
        old_ok_a = all(
            any(rel == x for x in canon(a.get("accepted", [])))
            for rel in canon(a.get("first_pass_accepted", []))
        )
        old_ok_v = all(
            any(rel == x for x in canon(v.get("accepted", [])))
            for rel in canon(v.get("first_pass_accepted", []))
        )
        old_values_same = canon(a.get("first_pass_accepted")) == canon(v.get("first_pass_accepted"))
        c4.append({
            "step": s, "tick": a["tick"],
            "pre_rel_equal": pre_equal,
            "history_equal": history_equal,
            "delta_equal": delta_equal,
            "active_equal": active_equal,
            "first_pass_accepted_equal": first_equal,
            "old_relations_present_actual": old_ok_a,
            "old_relations_present_variant": old_ok_v,
            "old_first_pass_identical": old_values_same,
            "state_diffs_actual_vs_variant": rows_diff,
            "mapping_counterfactual_diffs": drecs,
            "ok": bool(
                pre_equal and history_equal and delta_equal and active_equal
                and first_equal and old_ok_a and old_ok_v and old_values_same
                and rows_diff and drecs
                and all(x["selected_values_differ"] and x["source_values_differ"]
                        and x["writes_differ"] for x in drecs)
            ),
        })
    c4_ok = bool(c4) and all(x["ok"] for x in c4)

    # C5 finite successor continuation in the same continuous legal history.
    c5 = []
    for ms in map_steps:
        s = ms["step"]
        later = []
        for t in range(s + 1, STEPS):
            ea = actual[t]
            ev = variant[t]
            writes_a = sum(len(r.get("writes", [])) for r in ea.get("accepted", []))
            writes_v = sum(len(r.get("writes", [])) for r in ev.get("accepted", []))
            later.append({
                "step": t, "tick": ea["tick"],
                "before_chain_actual": ea.get("before") == actual[t - 1].get("after"),
                "before_chain_variant": ev.get("before") == variant[t - 1].get("after"),
                "status_actual": ea.get("status"),
                "status_variant": ev.get("status"),
                "accepted_count_actual": len(ea.get("accepted", [])),
                "accepted_count_variant": len(ev.get("accepted", [])),
                "write_count_actual": writes_a,
                "write_count_variant": writes_v,
                "relation_changes_actual": ea.get("relation_changes"),
                "relation_changes_variant": ev.get("relation_changes"),
                "firstfill_actual": ea.get("firstfill"),
                "firstfill_variant": ev.get("firstfill"),
            })
        c5.append({
            "source_step": s,
            "later": later,
            "ok": bool(later) and all(
                x["before_chain_actual"] and x["before_chain_variant"]
                and x["status_actual"] == "COMMIT" and x["status_variant"] == "COMMIT"
                and x["write_count_actual"] > 0 and x["write_count_variant"] > 0
                for x in later
            ),
        })
    c5_ok = bool(c5) and all(x["ok"] for x in c5)

    positive = bool(c1 and c2_ok and c3_ok and c4_ok and c5_ok)
    return {
        "opening_idx": idx, "opening": opening,
        "baseline_identity_ok": None,
        "mapping_steps": map_steps,
        "c1_material_value_consumed_read": c1,
        "c1_details": c1_checks,
        "c2_effective_consequence": c2_ok,
        "c2_details": c2,
        "c3_old_relations_generic_compat": c3_ok,
        "c3_details": c3,
        "c3_symmetric_rule_check": symmetric_rule_check,
        "c4_material_value_counterfactual": c4_ok,
        "c4_details": c4,
        "c5_continuation": c5_ok,
        "c5_details": c5,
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
    ledger_path = ART / "u1h6_events.jsonl.gz"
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
        status = "U1H6_EXECUTION_ERROR_REPORTED_AS_IS"
    elif positive:
        status = "U1H6_PREREGISTERED_MATERIAL_VALUE_MAPPING_POSITIVE"
    else:
        status = "U1H6_PREREGISTERED_MATRIX_NO_POSITIVE_CHAIN"
    result = {
        "task": "U1H6_PRODUCT_VALUE_DETERMINED_PROCESSING_MAPPING_AND_JOINT_FUNCTION_COMPATIBILITY",
        "role": "B/C/Codex",
        "input_baseline": "9c74e4cd052588cbb79ad747be29e139ccc33d51",
        "pre_registration_separate_commit_sha": pins["prereg_commit"],
        "deliverable_kind": "bounded fixed-input engineering computation on 1 committed G1 opening x 3 arms x 4 steps = 12 transitions, independent material-value mapping candidate; reuses fixed opening 288 without adding U1H5 sample points; no natural run/synthetic/executor gate",
        "natural_run": False,
        "ready_to_run": False,
        "old_algebra_rerun": False,
        "pins": pins,
        "matrix": {
            "openings": OPENINGS, "arms": ARMS, "steps_per_arm": STEPS,
            "total_engineering_transitions": total_transitions,
            "ledger_path": "artifacts/U1H6_PRODUCT_VALUE_DETERMINED_PROCESSING_MAPPING_AND_JOINT_FUNCTION_COMPATIBILITY/u1h6_events.jsonl.gz",
            "ledger_sha256": ledger_sha,
            "all_baseline_identity_ok": all_baseline_ok,
        },
        "candidate_rule": {
            "candidate_id": cand.CANDIDATE_ID,
            "law": cand.LAW_NAME,
            "file": "artifacts/U1H6_PRODUCT_VALUE_DETERMINED_PROCESSING_MAPPING_AND_JOINT_FUNCTION_COMPATIBILITY/candidate/candidate_mav1.py",
            "delta": "Frozen G1 first pass; if COMMIT and material changed, unaccepted first-pass READ/WRITE reading a changed material source field is re-derived on a view whose source material field and P0 address are set to the selected value (actual observed value, or variant (value+1)%3). Source field is retained in reads, mapped writes/word arise from changed target selection; symmetric whole-writer conflict rejects all old/new conflicting writers, illegal union Q-rejects; explicit extra cost sum(1+len(reads)) over mapping candidates.",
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
            "no_u1h5_sample_expansion": True,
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
    (ART / "u1h6_result.json").write_text(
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
