#!/usr/bin/env python3
"""D/user-gated fixed 16-call validation runner for U1-R-CB-1 v4.

No transition executes on import or without exact admission/authorization binding.
"""
if not __debug__:
    raise RuntimeError("assertions required")
import hashlib, json, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SRC = ROOT / "bases/U1-R/src/u1r"
PREREG = HERE / "candidate_prereg.json"
EXPECTED_PREREG_SHA256 = "a9e9449db336f1b207a1039ea92f514b9bac8fa322864e10274def77a7a4941f"
EXPECTED_SOURCE_SHA = "6b261bfd4cc1da9262358616925409f864569f9991493649f7c9312c755bf7fa"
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

def pairs(ev):
    return [[int(r["actor"]), int(r["address"]), r["kind"]] for r in ev["offered"]]

def changes(ev):
    return [[[int(k[0]), int(k[1])], int(x), int(y)] for k, x, y in ev["relation_changes"]]

def conflict(ev):
    return [[int(k[0]), int(k[1])] for k in ev["conflict"]]

def main():
    if len(sys.argv) != 7 or sys.argv[2] != "--execute-after-d-admission" or sys.argv[3] != "--d-admission-file" or sys.argv[5] != "--user-authorization-file":
        raise SystemExit("REFUSED: usage OUT --execute-after-d-admission --d-admission-file D --user-authorization-file U")
    out_path = pathlib.Path(sys.argv[1]); d_path = pathlib.Path(sys.argv[4]); u_path = pathlib.Path(sys.argv[6])
    raw = PREREG.read_bytes(); prereg_sha = hashlib.sha256(raw).hexdigest()
    if prereg_sha != EXPECTED_PREREG_SHA256:
        raise SystemExit("REFUSED: CB1 prereg SHA mismatch")
    if json.loads(raw).get("schema") != "u1r-cb1-base-composition-prereg-v4":
        raise SystemExit("REFUSED: unexpected CB1 prereg schema")
    for n, e in FROZEN.items():
        if hashlib.sha256((SRC / n).read_bytes()).hexdigest() != e:
            raise SystemExit(("REFUSED: frozen mismatch", n))
    if hashlib.sha256((SRC / "base_composition_v1.py").read_bytes()).hexdigest() != EXPECTED_SOURCE_SHA:
        raise SystemExit("REFUSED: CB1 source SHA mismatch")
    for rel, e in ROM.items():
        if hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() != e:
            raise SystemExit(("REFUSED: ROM mismatch", rel))
    if not d_path.is_file() or not u_path.is_file():
        raise SystemExit("REFUSED: D and user authorization files required")
    d = json.loads(d_path.read_text()); u = json.loads(u_path.read_text())
    executor_sha = hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()
    if (d.get("schema") != "u1r-cb1-d-admission-v4" or d.get("candidate_id") != "U1-R-CB-1" or
            d.get("decision") != "ADMIT_CB1_VALIDATION_16" or d.get("prereg_sha256") != prereg_sha or
            d.get("executor_sha256") != executor_sha or
            not re.fullmatch(r"[0-9a-f]{40}", str(d.get("d_audit_commit", ""))) or
            "CB1" not in str(d.get("scope", "")) or "16" not in str(d.get("scope", ""))):
        raise SystemExit("REFUSED: D admission does not bind CB1 prereg/executor/16 budget")
    if (u.get("schema") != "u1r-cb1-user-authorization-v4" or u.get("authorized") is not True or
            u.get("budget_calls") != 16 or u.get("prereg_sha256") != prereg_sha or
            "CB1" not in str(u.get("scope", "")) or "16" not in str(u.get("scope", ""))):
        raise SystemExit("REFUSED: explicit CB1/16 user authorization missing")
    sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
    import u1r
    from u1r import state as st
    from u1r import base_composition_v1 as clr
    data = json.loads(raw); progress = {"attempted": 0, "completed": 0}
    out = {"schema": "u1r-cb1-v4-validation-result-v1", "candidate_source_sha256": EXPECTED_SOURCE_SHA,
           "prereg_sha256": prereg_sha, "executor_sha256": executor_sha, "state": "FAILED",
           "executed": False, "events": {}}
    def seed(sid):
        s = data["seeds"][sid]
        rows = tuple(tuple(r) for r in s["rows"]); hist = tuple(tuple(r) for r in s["history_rows"])
        b = st.World(s["profile"], rows, int(s["tick"]), tuple(s["tape"]), int(s["cursor"]), int(s["credit"]))
        hw = st.HistoryWorld(b, hist); cw = clr.CB1World(hw)
        eq(cw.digest(), s["candidate_world_digest"], sid + ".digest")
        eq(clr.restore_cb1(clr.checkpoint_cb1(cw)), cw, sid + ".checkpoint")
        return cw
    def cstep(w, label):
        progress["attempted"] += 1
        a, e = clr.step_cb1(w); progress["completed"] += 1
        eq(e["before"], w.digest(), label + ".before_identity")
        eq(e["before_inner"], w.inner.digest(), label + ".before_inner")
        eq(e["after"], a.digest(), label + ".after_identity")
        return a, e
    def lstep(hw, label):
        progress["attempted"] += 1
        a, e = u1r.step(hw); progress["completed"] += 1
        return a, e
    try:
        single = {
            "S_conflict_compose_02": (2, [[[0, 9], 0, 2]], 24545, 28703, [[[0, 9], 2, 0]] if False else [], 24537, 28711),
            "S_no_conflict_control": (1, [[[0, 9], 0, 2]], 17869, 35379, [[[0, 9], 0, 2]], 17869, 35379),
            "S_comp_12_both": (2, [[[0, 9], 2, 0]], 24545, 28703, [], 24537, 28711),
            "S_comp_12_onlyA": (1, [[[0, 9], 2, 1]], 24525, 28723, [[[0, 9], 2, 1]], 24525, 28723),
            "S_comp_12_onlyB": (1, [], 24528, 28720, [], 24528, 28720),
            "S_nonmaterial_conflict_control": (0, [], 17877, 35371, [], 17877, 35371),
        }
        for sid, (ccount, cchg, ccost, ccredit, lchg, lcost, lcredit) in single.items():
            cw = seed(sid); hw = cw.inner; ca, ce = cstep(cw, sid + ".cand"); la, le = lstep(hw, sid + ".leg")
            eq(len(ce["committed_participating"]), ccount, sid + ".committed_count")
            eq(changes(ce), cchg, sid + ".cand_changes"); eq(changes(le), lchg, sid + ".leg_changes")
            eq(ce["charged_cost"], ccost, sid + ".cand_cost"); eq(ca.base.credit, ccredit, sid + ".cand_credit")
            eq(le["cost"], lcost, sid + ".leg_cost"); eq(la.base.credit, lcredit, sid + ".leg_credit")
            eq(pairs(ce), pairs(le), sid + ".offered_parity")
            if sid.startswith("S_comp_12") or sid == "S_conflict_compose_02":
                eq(conflict(le), [[0, 9]], sid + ".legacy_conflict")
                if sid != "S_conflict_compose_02":
                    eq(ce["composed_conflicts_committed"][0]["result"], 0 if "both" in sid else (1 if "onlyA" in sid else 2), sid + ".composed_result")
            if sid == "S_nonmaterial_conflict_control":
                eq(conflict(ce), [[0, 4]], sid + ".conflict"); eq(conflict(le), [[0, 4]], sid + ".legacy_conflict")
                eq(ce["nonternary_material_conflict"], [], sid + ".nonternary")
                eq(conflict(ce), conflict(le), sid + ".conflict_parity")
            out["events"][sid] = {"candidate": ce, "legacy": le}
        cw = seed("S_successor_chain"); hw = cw.inner
        c_events = []; l_events = []; c_credits = []; l_credits = []
        for step in (1, 2):
            cw, ce = cstep(cw, f"chain.c{step}"); hw, le = lstep(hw, f"chain.l{step}")
            eq(pairs(ce), pairs(le), f"chain.s{step}.offered_parity")
            c_events.append(ce); l_events.append(le)
            c_credits.append(cw.base.credit); l_credits.append(hw.base.credit)
        eq(len(c_events[0]["committed_participating"]), 2, "chain.s1.commit_count")
        eq(c_events[0]["composed_conflicts_committed"][0]["result"], 0, "chain.s1.result")
        eq(changes(c_events[0]), [[[0, 9], 2, 0]], "chain.s1.changes")
        eq(c_events[0]["charged_cost"], 31213, "chain.s1.cost")
        eq(c_credits, [22035, 22035], "chain.candidate_credits")
        eq(conflict(l_events[0]), [[0, 9]], "chain.s1.legacy_conflict"); eq(changes(l_events[0]), [], "chain.s1.legacy_changes")
        eq(len(c_events[1]["committed_participating"]), 3, "chain.s2.commit_count")
        eq(changes(c_events[1]), [[[0, 4], 2, 0]], "chain.s2.changes")
        eq(c_events[1]["charged_cost"], 31213, "chain.s2.cost")
        eq(l_events[0]["cost"], 31205, "chain.s1.legacy_cost")
        eq(l_events[1]["cost"], 31205, "chain.s2.legacy_cost")
        eq(l_credits, [22043, 22043], "chain.legacy_credits")
        eq(changes(l_events[1]), [], "chain.s2.legacy_changes")
        c_final = cw; l_final = hw
        eq(int(c_final.base.rows[0][st.M]), 0, "chain.final_cell0"); eq(int(c_final.base.rows[0][st.R0]), 0, "chain.final_R0")
        eq(int(l_final.base.rows[0][st.M]), 2, "chain.legacy_cell0"); eq(int(l_final.base.rows[0][st.R0]), 2, "chain.legacy_R0")
        eq(progress["completed"], 16, "total_calls")
        out["events"]["S_successor_chain"] = {"candidate": c_events, "legacy": l_events}
        out.update({"state": "PASS_CB1_VALIDATION_16", "executed": True,
                    "total_calls": progress["completed"], "calls_attempted": progress["attempted"],
                    "checks": {"offered_parity_all": True, "before_identity_all": True,
                               "composition_complementarity": True, "nonmaterial_rejection": True,
                               "successor_chain_read_write": True}})
    except Exception as exc:
        out.update({"state": "FAILED", "executed": False, "error": str(exc),
                    "error_type": type(exc).__name__, "calls_attempted": progress["attempted"],
                    "calls_completed": progress["completed"]})
        out_path.write_text(json.dumps(out, sort_keys=True, indent=2) + "\n")
        raise SystemExit(2)
    out_path.write_text(json.dumps(out, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: out[k] for k in ("state", "executed", "total_calls", "checks")}, sort_keys=True, indent=2))

if __name__ == "__main__":
    main()
