#!/usr/bin/env python3
"""D/user-gated fixed 14-call validation runner for U1-R-US-1.

Budget: S_recombine_both 2 steps x2 arms (4) + onlyB 2x2 (4) +
onlyC 2x2 (4) + no_conflict 1x2 (2) = 14 calls.  No transition executes on
import or without exact admission/authorization binding.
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


def changes(ev):
    return [[[int(k[0]), int(k[1])], int(x), int(y)]
            for k, x, y in ev["relation_changes"]]


def offered_structure(ev):
    return [[int(r["actor"]), int(r["address"]), r["kind"]] for r in ev["offered"]]


def offered_full(ev):
    return [{"actor": int(r["actor"]), "address": int(r["address"]), "kind": r["kind"],
             "word": [int(x) for x in r["word"]],
             "reads": [[[int(k[0]), int(k[1])], int(v)] for k, v in r["reads"]],
             "writes": [[[int(k[0]), int(k[1])], int(v)] for k, v in r["writes"]]}
            for r in ev["offered"]]


def accepted_count(ev, arm):
    # US-1 preserves the frozen observe_history event schema: accepted relations
    # are in ev["accepted"] for both candidate and legacy arms.
    return len(ev["accepted"])


def deps(ev):
    out = {}
    for d in ev.get("dependencies", []):
        out[(int(d["actor"]), int(d["address"]))] = d
    return out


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
    if json.loads(raw).get("schema") != "u1r-us1-unified-material-rule-substrate-prereg-v1":
        raise SystemExit("REFUSED: unexpected US1 prereg schema")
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

    data = json.loads(raw)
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
            eq(len(e["dependencies"]), len(e["offered"]), label + ".dependencies_len")
            return a, e
        a, e = u1r.step(w)
        progress["completed"] += 1
        save(e)
        eq(e["before"], w.digest(), label + ".legacy_before_identity")
        eq(e["after"], a.digest(), label + ".legacy_after_identity")
        return a, e

    try:
        summary = {
            "S_recombine_both": {
                "candidate": [
                    (2, [[[0, 9], 2, 0], [[0, 12], 0, 1]], 40412, 12836),
                    (3, [[[0, 15], 0, 2]], 40421, 12827),
                ],
                "legacy": [
                    (2, [[[0, 9], 2, 0], [[0, 12], 0, 1]], 31196, 22052),
                    (2, [], 31196, 22052),
                ],
            },
            "S_recombine_onlyB": {
                "candidate": [
                    (1, [[[0, 9], 2, 0]], 40400, 12848),
                    (1, [], 40400, 12848),
                ],
                "legacy": [
                    (1, [[[0, 9], 2, 0]], 31184, 22064),
                    (1, [], 31184, 22064),
                ],
            },
            "S_recombine_onlyC": {
                "candidate": [
                    (1, [[[0, 12], 0, 1]], 40400, 12848),
                    (1, [], 40400, 12848),
                ],
                "legacy": [
                    (1, [[[0, 12], 0, 1]], 31184, 22064),
                    (1, [], 31184, 22064),
                ],
            },
        }
        for sid in ("S_recombine_both", "S_recombine_onlyB", "S_recombine_onlyC"):
            rec = {"candidate": [], "legacy": []}
            out["events"][sid] = rec
            worlds = {arm: build_seed(sid, arm) for arm in ("candidate", "legacy")}
            for step in (1, 2):
                before_digests = {arm: worlds[arm].digest() for arm in ("candidate", "legacy")}
                for arm in ("candidate", "legacy"):
                    w, e = step_arm(worlds[arm], arm, f"{sid}.{arm}.s{step}",
                                    rec[arm].append)
                    worlds[arm] = w
                    count, chg, cost, credit = summary[sid][arm][step - 1]
                    eq(len(e["offered"]), count if arm == "candidate" else count,
                       f"{sid}.{arm}.s{step}.offered_count")
                    eq(accepted_count(e, arm), count,
                       f"{sid}.{arm}.s{step}.accepted_count")
                    eq(changes(e), chg, f"{sid}.{arm}.s{step}.changes")
                    got_cost = e["cost"]
                    eq(got_cost, cost, f"{sid}.{arm}.s{step}.cost")
                    eq(w.base.credit, credit, f"{sid}.{arm}.s{step}.credit")
                if step == 2:
                    for arm in ("candidate", "legacy"):
                        eq(before_digests[arm], rec[arm][0]["after"],
                           f"{sid}.{arm}.s2_before_equals_s1_after")
                        eq(rec[arm][1]["before"], rec[arm][0]["after"],
                           f"{sid}.{arm}.s2_event_before")
            if sid == "S_recombine_both":
                c1, c2 = rec["candidate"]
                l1, l2 = rec["legacy"]
                eq(offered_full(c1), offered_full(l1), "recombine_both.s1.offered_parity")
                eq(len(c2["offered"]), 3, "recombine_both.s2.candidate_offers3")
                eq(offered_structure(c2), [[0, 0, "WRITE"], [1, 48, "WRITE_CHILD"],
                                           [2, 48, "WRITE_CHILD"]], "recombine_both.s2.structure")
                eq(offered_structure(l2), [[1, 48, "WRITE_CHILD"], [2, 48, "WRITE_CHILD"]],
                   "recombine_both.s2.legacy_structure")
                dmap = deps(c2)
                d = dmap[(0, 0)]
                eq(d["kind"], "WRITE", "recombine.dep.kind")
                eq(d["decision"], True, "recombine.dep.decision")
                eq(d["read_keys"],
                   [[0, 1], [0, 2], [0, 4], [0, 9], [0, 10],
                    [0, 11], [0, 12], [0, 15]],
                   "recombine.dep.reads")
                eq(d["output_writes"], [[[0, 15], 2]], "recombine.dep.writes")
                eq(d["trigger_causes"], [[[0, 9], 2, 0], [[0, 12], 0, 1]],
                   "recombine.dep.triggers")
                eq(worlds["candidate"].base.rows[0][st.M:st.M + 4], (0, 2, 0, 1),
                   "recombine.final_window0")
                eq(int(worlds["candidate"].base.rows[0][st.M + 6]), 2, "recombine.cand_cell6")
                eq(int(worlds["legacy"].base.rows[0][st.M + 6]), 0, "recombine.leg_cell6")
                eq(int(worlds["legacy"].base.rows[0][st.M]), 0, "recombine.leg_cell0")
                eq(int(worlds["legacy"].base.rows[0][st.M + 3]), 1, "recombine.leg_cell3")
            else:
                for arm in ("candidate", "legacy"):
                    eq(int(worlds[arm].base.rows[0][st.M + 6]), 0,
                       f"{sid}.{arm}.final_cell6_zero")
                    eq(len(rec[arm][1]["offered"]), 1, f"{sid}.{arm}.s2_offers1")

        sid = "S_no_conflict_control"
        rec = {"candidate": [], "legacy": []}
        out["events"][sid] = rec
        for arm in ("candidate", "legacy"):
            w = build_seed(sid, arm)
            w, e = step_arm(w, arm, f"{sid}.{arm}", rec[arm].append)
            exp_cost, exp_credit = (27085, 26163) if arm == "candidate" else (17869, 35379)
            eq(len(e["offered"]), 1, f"{sid}.{arm}.offers")
            eq(accepted_count(e, arm), 1, f"{sid}.{arm}.accepted")
            eq(changes(e), [[[0, 11], 0, 2]], f"{sid}.{arm}.changes")
            got_cost = e["cost"]
            eq(got_cost, exp_cost, f"{sid}.{arm}.cost")
            eq(w.base.credit, exp_credit, f"{sid}.{arm}.credit")
        eq(offered_full(rec["candidate"][0]), offered_full(rec["legacy"][0]),
           "no_conflict.offered_parity")
        eq(progress["completed"], 14, "total_calls")
        out.update({
            "state": "PASS_US1_VALIDATION_14",
            "executed": True,
            "total_calls": progress["completed"],
            "calls_attempted": progress["attempted"],
            "checks": {
                "before_identity_all": True,
                "offered_structures_expected": True,
                "recombination_joint_new_rule": True,
                "onlyB_no_new_rule": True,
                "onlyC_no_new_rule": True,
                "final_window0_write_condition": True,
                "dependency_partition_recorded": True,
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
