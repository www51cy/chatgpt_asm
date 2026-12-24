#!/usr/bin/env python3
"""D/user-gated fixed 14-call validation runner for U1-R-US-1.

Expected event values are read from the hash-bound prereg static predictions
rather than duplicated in the runner.  Budget: S_recombine_both 2 steps x2
arms (4) + onlyB 2x2 (4) + onlyC 2x2 (4) + no_conflict 1x2 (2) = 14 calls.
No transition executes on import or without exact admission/authorization.
"""
if not __debug__:
    raise RuntimeError("assertions required")
import hashlib
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SRC = ROOT / "bases/U1-R/src/u1r"
PREREG = HERE / "candidate_prereg.json"
EXPECTED_PREREG_SHA256 = "050314e4daa37179d4978d1056d49ce602b236a02c20349a8e8da4f365e920b9"
EXPECTED_SOURCE_SHA = "01d88beb59a78fd12dd93ffbad0b45acbd4b62c84df9861de0c49e2e40f19a97"
FROZEN = {
    "__init__.py": "c359377aab7371acfc99ce37dd5cdca28d90ddfbf7d38600a543c7679633b686",
    "state.py": "aa20dec2b941997ad3fd67b4aa14b88fe9a32c3e08f2a459c3900dd8a221e1c9",
    "physics.py": "2814b5ae1523ec64feb053beef6c67d6b6bf9040f8ecdeda04dab9e5d999c1ca",
    "relations.py": "431f3f6e51f93496fbaab65633b286a5345ba695ee580feb408c70097df24eeb",
    "resources.py": "64ea91b41d8c6b044f673a1301c47c1e373817f52363d9bd6e211f550929ce59",
    "transition.py": "fde052e5802c4b6ae91d1b385fe8557b4ab693182412fafac5348d9cd0f28a05",
    "observe.py": "ff3adbdb87454ca6c39cc388e3f7b37060b46d4fd0b736d73531a17118d377f4",
}
ROM = {
    "artifacts/D09_I08_ORIGIN144/unified/candidate/D04_MICROPROGRAM_CONTRACT.json":
        "10c07c4bf98bc32165f97db5b9d0e94d84ef0ee5fcda4a402f4812da34a12d4d",
    "design/D04_SHA48_MICROPROGRAM.json":
        "bb536f149291990824f22defcac6333af5b151636073141d8ef1e3155037b27f",
}


def eq(a, b, label):
    if a != b:
        raise AssertionError(f"{label}: actual={a!r} expected={b!r}")


def norm_pairs(items):
    return [[[int(k[0]), int(k[1])], int(v)] for k, v in items]


def norm_rel(r):
    return {"actor": int(r["actor"]), "address": int(r["address"]),
            "kind": r["kind"], "reads": norm_pairs(r["reads"]),
            "writes": norm_pairs(r["writes"])}


def norm_offered_pred(items):
    return [norm_rel(r) for r in items]


def norm_accepted_pred(items):
    return [norm_rel(r) for r in items]


def norm_conflict(items):
    return [[int(k[0]), int(k[1])] for k in items]


def norm_changes(items):
    return [[[int(k[0]), int(k[1])], int(x), int(y)] for k, x, y in items]


def norm_activation(items):
    out = []
    for actor, address, causes, decision in items:
        out.append([int(actor), int(address),
                    [[[int(k[0]), int(k[1])], int(h), int(x)]
                     for k, h, x in causes], bool(decision)])
    return out


def norm_rows(rows):
    return [[int(x) for x in r] for r in rows]


def expected_dependencies(pred):
    support = {(int(a), int(b)): (causes, bool(dec))
               for a, b, causes, dec in pred["activation"]}
    out = []
    for rel in pred["offered"]:
        actor = int(rel["actor"])
        address = int(rel["address"])
        causes, decision = support.get((actor, address), ([], False))
        out.append({
            "actor": actor,
            "address": address,
            "kind": rel["kind"],
            "read_keys": [[int(k[0]), int(k[1])] for k, _ in rel["reads"]],
            "read_values": norm_pairs(rel["reads"]),
            "trigger_causes": causes,
            "decision": decision,
            "output_writes": norm_pairs(rel["writes"]),
        })
    return out


def norm_dependencies(items):
    return [{
        "actor": int(d["actor"]),
        "address": int(d["address"]),
        "kind": d["kind"],
        "read_keys": [[int(k[0]), int(k[1])] for k in d["read_keys"]],
        "read_values": norm_pairs(d["read_values"]),
        "trigger_causes": norm_activation([[0, 0, d["trigger_causes"],
                                            d["decision"]]])[0][2],
        "decision": bool(d["decision"]),
        "output_writes": norm_pairs(d["output_writes"]),
    } for d in items]


def validate_prereg_sanity(data, prereg_sha):
    eq(data["schema"], "u1r-us1-unified-material-rule-substrate-prereg-v1", "prereg.schema")
    eq(data["candidate_source"]["sha256"], EXPECTED_SOURCE_SHA, "prereg.source_sha")
    eq(data["fixed_budget_calls"], 14, "prereg.budget")
    eq(data["candidate_transition_calls_executed"], 0, "prereg.zero_calls")
    expected_seeds = {"S_recombine_both", "S_recombine_onlyB",
                      "S_recombine_onlyC", "S_no_conflict_control"}
    eq(set(data["seeds"]), expected_seeds, "prereg.seeds")
    for sid in sorted(expected_seeds):
        if sid in data["static_chain_predictions"]:
            preds = data["static_chain_predictions"][sid]
            eq(len(preds["candidate"]), 2, sid + ".candidate_steps")
            eq(len(preds["legacy"]), 2, sid + ".legacy_steps")
        else:
            preds = {"candidate": [data["static_predictions"][sid]["candidate"]],
                     "legacy": [data["static_predictions"][sid]["legacy"]]}
        for arm in ("candidate", "legacy"):
            for step, p in enumerate(preds[arm], 1):
                eq(p["status"], "COMMIT", f"{sid}.{arm}.s{step}.status")
                for rel in p["offered"] + p["accepted"]:
                    eq(rel["kind"], "WRITE", f"{sid}.{arm}.s{step}.relation_kind")
    c1, c2 = data["static_chain_predictions"]["S_recombine_both"]["candidate"]
    l1, l2 = data["static_chain_predictions"]["S_recombine_both"]["legacy"]
    eq([(r["actor"], r["address"], r["kind"]) for r in c2["offered"]],
       [(0, 0, "WRITE"), (1, 48, "WRITE"), (2, 48, "WRITE")],
       "prereg.recombine_both.candidate.s2.offered")
    eq([(r["actor"], r["address"], r["kind"]) for r in l2["offered"]],
       [(1, 48, "WRITE"), (2, 48, "WRITE")],
       "prereg.recombine_both.legacy.s2.offered")
    eq(c2["relation_changes"], [[[0, 15], 0, 2]], "prereg.recombine_both.c2.changes")
    eq(l2["relation_changes"], [], "prereg.recombine_both.l2.changes")
    eq([(r["actor"], r["address"], r["kind"]) for r in c1["offered"]],
       [(1, 48, "WRITE"), (2, 48, "WRITE")], "prereg.recombine_both.c1.offered")
    eq(c1["relation_changes"], l1["relation_changes"], "prereg.recombine_both.s1.parity")


def compare_step(label, ev, after, pred, arm):
    eq(ev["status"], pred["status"], label + ".status")
    eq(norm_offered_pred(ev["offered"]), norm_offered_pred(pred["offered"]),
       label + ".offered")
    eq(norm_accepted_pred(ev["accepted"]), norm_accepted_pred(pred["accepted"]),
       label + ".accepted")
    eq(norm_conflict(ev["conflict"]), pred["conflict"], label + ".conflict")
    eq(norm_changes(ev["relation_changes"]), pred["relation_changes"], label + ".changes")
    eq(norm_activation(ev["activation"]), pred["activation"], label + ".activation")
    eq(ev["cost"], pred["charged_cost"], label + ".cost")
    eq(ev["base_cost"], pred["cost_components"]["base_cost"], label + ".base_cost")
    eq(ev["history_fixed_cost"], pred["cost_components"]["history_fixed_cost"],
       label + ".history_fixed_cost")
    eq(ev["compare_cost"], pred["cost_components"]["compare_cost"], label + ".compare_cost")
    eq(after.base.credit, pred["credit_after"], label + ".credit_after")
    eq(norm_rows(after.base.rows), pred["rows_out"], label + ".rows_out")
    eq(norm_rows(after.history), pred["history_next"], label + ".history_next")
    if arm == "candidate":
        eq(norm_dependencies(ev["dependencies"]), expected_dependencies(pred),
           label + ".dependencies")
    else:
        if "dependencies" in ev:
            raise AssertionError(label + ".legacy_unexpected_dependencies")


def main():
    if (len(sys.argv) != 7 or sys.argv[2] != "--execute-after-d-admission" or
            sys.argv[3] != "--d-admission-file" or
            sys.argv[5] != "--user-authorization-file"):
        raise SystemExit("REFUSED: usage OUT --execute-after-d-admission --d-admission-file D --user-authorization-file U")
    out_path = pathlib.Path(sys.argv[1])
    d_path = pathlib.Path(sys.argv[4])
    u_path = pathlib.Path(sys.argv[6])
    raw = PREREG.read_bytes()
    prereg_sha = hashlib.sha256(raw).hexdigest()
    if prereg_sha != EXPECTED_PREREG_SHA256:
        raise SystemExit("REFUSED: US1 prereg SHA mismatch")
    data = json.loads(raw)
    validate_prereg_sanity(data, prereg_sha)
    for name, expected in FROZEN.items():
        if hashlib.sha256((SRC / name).read_bytes()).hexdigest() != expected:
            raise SystemExit(("REFUSED: frozen mismatch", name))
    if hashlib.sha256((SRC / "unified_substrate_v1.py").read_bytes()).hexdigest() != EXPECTED_SOURCE_SHA:
        raise SystemExit("REFUSED: US1 source SHA mismatch")
    for rel_path, expected in ROM.items():
        if hashlib.sha256((ROOT / rel_path).read_bytes()).hexdigest() != expected:
            raise SystemExit(("REFUSED: ROM mismatch", rel_path))
    if not d_path.is_file() or not u_path.is_file():
        raise SystemExit("REFUSED: D and user authorization files required")
    d = json.loads(d_path.read_text())
    u = json.loads(u_path.read_text())
    executor_sha = hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()
    if (d.get("schema") != "u1r-us1-d-admission-v1" or
            d.get("candidate_id") != "U1-R-US-1" or
            d.get("decision") != "ADMIT_US1_VALIDATION_14" or
            d.get("prereg_sha256") != prereg_sha or
            d.get("executor_sha256") != executor_sha or
            not re.fullmatch(r"[0-9a-f]{40}", str(d.get("d_audit_commit", ""))) or
            "US1" not in str(d.get("scope", "")) or "14" not in str(d.get("scope", ""))):
        raise SystemExit("REFUSED: D admission does not bind US1 prereg/executor/14 budget")
    if (u.get("schema") != "u1r-us1-user-authorization-v1" or
            u.get("authorized") is not True or
            u.get("budget_calls") != 14 or
            u.get("prereg_sha256") != prereg_sha or
            "US1" not in str(u.get("scope", "")) or "14" not in str(u.get("scope", ""))):
        raise SystemExit("REFUSED: explicit US1/14 user authorization missing")

    sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
    import u1r
    from u1r import state as st
    from u1r import unified_substrate_v1 as us

    progress = {"attempted": 0, "completed": 0}
    out = {"schema": "u1r-us1-validation-result-v1",
           "candidate_source_sha256": EXPECTED_SOURCE_SHA,
           "prereg_sha256": prereg_sha,
           "executor_sha256": executor_sha,
           "state": "FAILED", "executed": False, "events": {}}

    def build_seed(sid, arm):
        s = data["seeds"][sid]
        rows = tuple(tuple(r) for r in s["rows"])
        hist = tuple(tuple(r) for r in s["history_rows"])
        profile = s["candidate_profile"] if arm == "candidate" else s["legacy_profile"]
        b = st.World(profile, rows, int(s["tick"]), tuple(s["tape"]),
                     int(s["cursor"]), int(s["credit"]))
        hw = st.HistoryWorld(b, hist)
        if arm == "candidate":
            w = us.US1World(hw)
            eq(w.digest(), s["candidate_world_digest"], sid + ".candidate_digest")
            eq(us.restore_us1(us.checkpoint_us1(w)), w, sid + ".checkpoint")
            return w
        eq(hw.digest(), s["legacy_inner_digest"], sid + ".legacy_digest")
        return hw

    def step_arm(w, arm, label, save):
        progress["attempted"] += 1
        if arm == "candidate":
            a, e = us.step_us1(w)
            progress["completed"] += 1
            save(e)
            eq(e["before"], w.digest(), label + ".candidate_before_identity")
            eq(e["before_inner"], w.inner.digest(), label + ".candidate_before_inner")
            eq(e["after"], a.digest(), label + ".candidate_after_identity")
            return a, e
        a, e = u1r.step(w)
        progress["completed"] += 1
        save(e)
        eq(e["before"], w.digest(), label + ".legacy_before_identity")
        eq(e["after"], a.digest(), label + ".legacy_after_identity")
        return a, e

    try:
        for sid in ("S_recombine_both", "S_recombine_onlyB", "S_recombine_onlyC"):
            rec = {"candidate": [], "legacy": []}
            out["events"][sid] = rec
            preds = data["static_chain_predictions"][sid]
            worlds = {arm: build_seed(sid, arm) for arm in ("candidate", "legacy")}
            for step in (1, 2):
                before_digests = {arm: worlds[arm].digest() for arm in ("candidate", "legacy")}
                for arm in ("candidate", "legacy"):
                    w, e = step_arm(worlds[arm], arm, f"{sid}.{arm}.s{step}",
                                    rec[arm].append)
                    worlds[arm] = w
                    compare_step(f"{sid}.{arm}.s{step}", e, w, preds[arm][step - 1], arm)
                for arm in ("candidate", "legacy"):
                    if step == 2:
                        eq(before_digests[arm], rec[arm][0]["after"],
                           f"{sid}.{arm}.s2_before_equals_s1_after")
                        eq(rec[arm][1]["before"], rec[arm][0]["after"],
                           f"{sid}.{arm}.s2_event_before")
            if sid == "S_recombine_both":
                c2 = rec["candidate"][1]
                l2 = rec["legacy"][1]
                eq([(int(r["actor"]), int(r["address"]), r["kind"]) for r in c2["offered"]],
                   [(0, 0, "WRITE"), (1, 48, "WRITE"), (2, 48, "WRITE")],
                   "recombine_both.c2.offered_writes")
                eq([(int(r["actor"]), int(r["address"]), r["kind"]) for r in l2["offered"]],
                   [(1, 48, "WRITE"), (2, 48, "WRITE")],
                   "recombine_both.l2.offered_writes")
                eq(int(worlds["candidate"].base.rows[0][st.M + 6]), 2,
                   "recombine_both.candidate_cell6")
                eq(int(worlds["legacy"].base.rows[0][st.M + 6]), 0,
                   "recombine_both.legacy_cell6")
                dm = { (int(d["actor"]), int(d["address"])): d
                       for d in c2["dependencies"] }
                d = dm[(0, 0)]
                eq(d["decision"], True, "recombine_both.dep.decision")
                eq(d["trigger_causes"], [[[0, 9], 2, 0], [[0, 12], 0, 1]],
                   "recombine_both.dep.triggers")
                eq(d["output_writes"], [[[0, 15], 2]], "recombine_both.dep.writes")
            else:
                for arm in ("candidate", "legacy"):
                    eq(int(worlds[arm].base.rows[0][st.M + 6]), 0,
                       f"{sid}.{arm}.final_cell6_zero")

        sid = "S_no_conflict_control"
        rec = {"candidate": [], "legacy": []}
        out["events"][sid] = rec
        preds = data["static_predictions"][sid]
        for arm in ("candidate", "legacy"):
            w = build_seed(sid, arm)
            w, e = step_arm(w, arm, f"{sid}.{arm}", rec[arm].append)
            compare_step(f"{sid}.{arm}", e, w, preds[arm], arm)
        eq(progress["completed"], 14, "total_calls")
        out.update({
            "state": "PASS_US1_VALIDATION_14",
            "executed": True,
            "total_calls": progress["completed"],
            "calls_attempted": progress["attempted"],
            "checks": {
                "before_identity_all": True,
                "event_matches_prereg_all": True,
                "offered_relation_kinds_WRITE": True,
                "recombination_joint_new_rule": True,
                "onlyB_no_new_rule": True,
                "onlyC_no_new_rule": True,
                "final_window0_write_condition": True,
                "dependency_partition_matches_prereg": True,
                "no_conflict_compat_semantics": True,
                "unified_resource_accounting": True,
            },
        })
    except Exception as exc:
        out.update({"state": "FAILED", "executed": False, "error": str(exc),
                    "error_type": type(exc).__name__,
                    "calls_attempted": progress["attempted"],
                    "calls_completed": progress["completed"]})
        out_path.write_text(json.dumps(out, sort_keys=True, indent=2) + "\n")
        raise SystemExit(2)
    out_path.write_text(json.dumps(out, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: out[k] for k in ("state", "executed", "total_calls", "checks")},
                     sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
