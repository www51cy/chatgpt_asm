#!/usr/bin/env python3
"""D/user-gated fixed 16-call validation runner for U1-R-UB-1.

No transition executes on import or without exact admission/authorization binding.
The fixed budget is 16 calls: six single-step seeds x candidate/legacy (12) plus
the two-step S_table_update_chain x both arms (4).  Events are saved immediately
after each completed transition, before assertions.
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
EXPECTED_PREREG_SHA256 = "4842dbab02a4c911b57972fd34cb324fbbd2a3a02ca3b64a5c01fb26a3c18f7e"
EXPECTED_SOURCE_SHA = "6d29d53d905734f4f379a0689808b459194c6fc67f24e670eddce5088fb8d63c"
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


def offered_structure(ev):
    return [[int(r["actor"]), int(r["address"]), r["kind"]] for r in ev["offered"]]


def offered_full(ev):
    return [{
        "actor": int(r["actor"]),
        "address": int(r["address"]),
        "kind": r["kind"],
        "word": [int(x) for x in r["word"]],
        "reads": [[[int(k[0]), int(k[1])], int(v)] for k, v in r["reads"]],
        "writes": [[[int(k[0]), int(k[1])], int(v)] for k, v in r["writes"]],
    } for r in ev["offered"]]


def changes(ev):
    return [[[int(k[0]), int(k[1])], int(x), int(y)]
            for k, x, y in ev["relation_changes"]]


def conflict(ev):
    return [[int(k[0]), int(k[1])] for k in ev["conflict"]]


def delta(ev):
    return [[[int(k[0]), int(k[1])], int(h), int(x)]
            for k, h, x in ev["delta"]]


def committed_writes(ev):
    return [{"field": [int(w["field"][0]), int(w["field"][1])],
             "value": int(w["value"])} for w in ev["committed_writes"]]


def table_lookup_key(ev, field):
    f = [int(field[0]), int(field[1])]
    matches = [x for x in ev.get("material_table_lookups", [])
               if [int(x["field"][0]), int(x["field"][1])] == f]
    eq(len(matches), 1, f"table_lookup.{f}.unique")
    x = matches[0]
    return {"field": f, "values": [int(v) for v in x["values"]],
            "table_window": [int(x["table_window"][0]), int(x["table_window"][1])],
            "table_word": [int(v) for v in x["table_word"]],
            "table_index": int(x["table_index"]),
            "result": int(x["result"])}


def rel_matching(ev, field, actor, address, kind):
    matches = [r for r in ev[field]
               if int(r["actor"]) == actor and int(r["address"]) == address
               and r["kind"] == kind]
    eq(len(matches), 1, f"{field}.{actor}.{address}.{kind}.unique")
    return matches[0]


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
        raise SystemExit("REFUSED: UB1 prereg SHA mismatch")
    if json.loads(raw).get("schema") != "u1r-ub1-material-defined-window-composition-prereg-v1":
        raise SystemExit("REFUSED: unexpected UB1 prereg schema")
    for name, expected in FROZEN.items():
        if hashlib.sha256((SRC / name).read_bytes()).hexdigest() != expected:
            raise SystemExit(("REFUSED: frozen mismatch", name))
    if hashlib.sha256((SRC / "unified_basis_v1.py").read_bytes()).hexdigest() != EXPECTED_SOURCE_SHA:
        raise SystemExit("REFUSED: UB1 source SHA mismatch")
    for rel_path, expected in ROM.items():
        if hashlib.sha256((ROOT / rel_path).read_bytes()).hexdigest() != expected:
            raise SystemExit(("REFUSED: ROM mismatch", rel_path))
    if not d_path.is_file() or not u_path.is_file():
        raise SystemExit("REFUSED: D and user authorization files required")
    d = json.loads(d_path.read_text())
    u = json.loads(u_path.read_text())
    executor_sha = hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()
    if (d.get("schema") != "u1r-ub1-d-admission-v1" or
            d.get("candidate_id") != "U1-R-UB-1" or
            d.get("decision") != "ADMIT_UB1_VALIDATION_16" or
            d.get("prereg_sha256") != prereg_sha or
            d.get("executor_sha256") != executor_sha or
            not re.fullmatch(r"[0-9a-f]{40}", str(d.get("d_audit_commit", ""))) or
            "UB1" not in str(d.get("scope", "")) or
            "16" not in str(d.get("scope", ""))):
        raise SystemExit("REFUSED: D admission does not bind UB1 prereg/executor/16 budget")
    if (u.get("schema") != "u1r-ub1-user-authorization-v1" or
            u.get("authorized") is not True or
            u.get("budget_calls") != 16 or
            u.get("prereg_sha256") != prereg_sha or
            "UB1" not in str(u.get("scope", "")) or
            "16" not in str(u.get("scope", ""))):
        raise SystemExit("REFUSED: explicit UB1/16 user authorization missing")

    sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
    import u1r
    from u1r import state as st
    from u1r import unified_basis_v1 as ub

    data = json.loads(raw)
    progress = {"attempted": 0, "completed": 0}
    out = {
        "schema": "u1r-ub1-validation-result-v1",
        "candidate_source_sha256": EXPECTED_SOURCE_SHA,
        "prereg_sha256": prereg_sha,
        "executor_sha256": executor_sha,
        "state": "FAILED",
        "executed": False,
        "events": {},
    }

    def seed(sid):
        s = data["seeds"][sid]
        rows = tuple(tuple(r) for r in s["rows"])
        hist = tuple(tuple(r) for r in s["history_rows"])
        b = st.World(s["profile"], rows, int(s["tick"]),
                     tuple(s["tape"]), int(s["cursor"]), int(s["credit"]))
        hw = st.HistoryWorld(b, hist)
        cw = ub.UB1World(hw)
        eq(cw.digest(), s["candidate_world_digest"], sid + ".digest")
        eq(hw.digest(), s["legacy_inner_digest"], sid + ".legacy_inner_digest")
        eq(ub.restore_ub1(ub.checkpoint_ub1(cw)), cw, sid + ".checkpoint")
        return cw

    def cstep(w, label, save):
        progress["attempted"] += 1
        a, e = ub.step_ub1(w)
        progress["completed"] += 1
        save(e)
        eq(e["before"], w.digest(), label + ".before_identity")
        eq(e["before_inner"], w.inner.digest(), label + ".before_inner")
        eq(e["after"], a.digest(), label + ".after_identity")
        return a, e

    def lstep(hw, label, save):
        progress["attempted"] += 1
        a, e = u1r.step(hw)
        progress["completed"] += 1
        save(e)
        return a, e

    try:
        single = {
            "S_table_new_value": {
                "cc": 2, "cchg": [[[0, 10], 0, 2]], "ccost": 24545, "ccredit": 28703,
                "lconf": [[0, 10]], "lchg": [], "lcost": 24537, "lcredit": 28711,
                "composed": [{"field": [0, 10], "values": [0, 1],
                              "table_window": [0, 0], "table_word": [2, 0, 0, 0],
                              "table_index": 0, "result": 2}],
            },
            "S_table_control_slot1": {
                "cc": 2, "cchg": [[[0, 10], 2, 1]], "ccost": 24545, "ccredit": 28703,
                "lconf": [[0, 10]], "lchg": [], "lcost": 24537, "lcredit": 28711,
                "composed": [{"field": [0, 10], "values": [0, 1],
                              "table_window": [0, 0], "table_word": [1, 2, 0, 0],
                              "table_index": 0, "result": 1}],
            },
            "S_table_set02_index1": {
                "cc": 2, "cchg": [[[0, 13], 0, 1]], "ccost": 24545, "ccredit": 28703,
                "lconf": [[0, 13]], "lchg": [], "lcost": 24537, "lcredit": 28711,
                "composed": [{"field": [0, 13], "values": [0, 2],
                              "table_window": [0, 4], "table_word": [0, 1, 0, 0],
                              "table_index": 1, "result": 1}],
            },
            "S_no_conflict_control": {
                "cc": 1, "cchg": [[[0, 10], 0, 2]], "ccost": 17869, "ccredit": 35379,
                "lconf": [], "lchg": [[[0, 10], 0, 2]], "lcost": 17869, "lcredit": 35379,
                "composed": [],
            },
            "S_nonmaterial_conflict_control": {
                "cc": 0, "cchg": [], "ccost": 17877, "ccredit": 35371,
                "lconf": [[0, 4]], "lchg": [], "lcost": 17877, "lcredit": 35371,
                "composed": [],
            },
            "S_unified_content_rule": {
                "cc": 1, "cchg": [[[0, 15], 0, 2]], "ccost": 27085, "ccredit": 26163,
                "lconf": [], "lchg": [[[0, 15], 0, 2]], "lcost": 27085, "lcredit": 26163,
                "composed": [],
            },
        }
        for sid, exp in single.items():
            rec = {}
            out["events"][sid] = rec
            cw = seed(sid)
            hw = cw.inner
            ca, ce = cstep(cw, sid + ".cand",
                           lambda e, rec=rec: rec.__setitem__("candidate", e))
            la, le = lstep(hw, sid + ".leg",
                           lambda e, rec=rec: rec.__setitem__("legacy", e))
            eq(len(ce["committed_participating"]), exp["cc"], sid + ".committed_count")
            eq(changes(ce), exp["cchg"], sid + ".cand_changes")
            eq(changes(le), exp["lchg"], sid + ".leg_changes")
            eq(ce["charged_cost"], exp["ccost"], sid + ".cand_cost")
            eq(ca.base.credit, exp["ccredit"], sid + ".cand_credit")
            eq(le["cost"], exp["lcost"], sid + ".leg_cost")
            eq(la.base.credit, exp["lcredit"], sid + ".leg_credit")
            eq(offered_structure(ce), offered_structure(le), sid + ".offered_structure_parity")
            eq(offered_full(ce), offered_full(le), sid + ".offered_full_parity")
            eq(conflict(le), exp["lconf"], sid + ".legacy_conflict")
            eq(ce["composed_conflicts_committed"], exp["composed"], sid + ".composed_committed")
            eq(ce["composed_conflicts_attempted"], exp["composed"], sid + ".composed_attempted")
            eq([dict(x) for x in ce["material_table_lookups"]], exp["composed"],
               sid + ".table_lookups")
            if sid == "S_table_new_value":
                eq(conflict(ce), [], sid + ".candidate_noncomposable_conflict")
                eq(table_lookup_key(ce, [0, 10])["result"], 2, sid + ".table_result")
                eq(table_lookup_key(ce, [0, 10])["table_word"], [2, 0, 0, 0], sid + ".table_word")
            elif sid == "S_table_control_slot1":
                eq(table_lookup_key(ce, [0, 10])["table_word"], [1, 2, 0, 0], sid + ".table_word")
                eq(table_lookup_key(ce, [0, 10])["result"], 1, sid + ".table_result")
            elif sid == "S_table_set02_index1":
                eq(table_lookup_key(ce, [0, 13])["table_index"], 1, sid + ".table_index")
                eq(table_lookup_key(ce, [0, 13])["table_window"], [0, 4], sid + ".table_window")
            elif sid == "S_nonmaterial_conflict_control":
                eq(conflict(ce), [[0, 4]], sid + ".conflict")
                eq(ce["nonternary_material_conflict"], [], sid + ".nonternary")
                eq(ce["material_table_lookups"], [], sid + ".no_table_lookup")
                eq(conflict(ce), conflict(le), sid + ".conflict_parity")
            elif sid == "S_no_conflict_control":
                eq(conflict(ce), [], sid + ".conflict")
                eq(ce["material_table_lookups"], [], sid + ".no_table_lookup")
            elif sid == "S_unified_content_rule":
                eq(offered_structure(ce), [[0, 0, "WRITE"]], sid + ".content_window_offer")
                eq(committed_writes(ce), [{"field": [0, 15], "value": 2}],
                   sid + ".committed_writes")

        cw = seed("S_table_update_chain")
        hw = cw.inner
        chain_rec = {"candidate": [], "legacy": []}
        out["events"]["S_table_update_chain"] = chain_rec
        c_events = chain_rec["candidate"]
        l_events = chain_rec["legacy"]
        c_befores = []
        l_befores = []
        c_credits = []
        l_credits = []
        for step in (1, 2):
            c_befores.append(cw.digest())
            l_befores.append(hw.digest())
            cw, ce = cstep(cw, f"chain.c{step}", c_events.append)
            hw, le = lstep(hw, f"chain.l{step}", l_events.append)
            c_credits.append(cw.base.credit)
            l_credits.append(hw.base.credit)
            eq(offered_structure(ce), offered_structure(le),
               f"chain.s{step}.offered_structure_parity")
            if step == 1:
                eq(offered_full(ce), offered_full(le), "chain.s1.offered_full_parity")
            elif offered_full(ce) == offered_full(le):
                raise AssertionError("chain.s2.offered_full_must_reflect_state_difference")

        eq(len(c_events[0]["committed_participating"]), 3, "chain.s1.commit_count")
        eq(c_events[0]["composed_conflicts_committed"],
           [{"field": [0, 10], "values": [0, 1], "table_window": [0, 0],
             "table_word": [1, 0, 0, 0], "table_index": 0, "result": 1}],
           "chain.s1.composed")
        eq(changes(c_events[0]), [[[0, 9], 1, 2], [[0, 10], 0, 1]], "chain.s1.changes")
        eq(committed_writes(c_events[0]),
           [{"field": [0, 9], "value": 2}, {"field": [0, 10], "value": 1}],
           "chain.s1.committed_writes")
        eq(c_events[0]["charged_cost"], 31213, "chain.s1.cos")
        eq(c_credits, [22035, 22035], "chain.candidate_credits")
        eq(conflict(l_events[0]), [[0, 10]], "chain.s1.legacy_conflict")
        eq(changes(l_events[0]), [[[0, 9], 1, 2]], "chain.s1.legacy_changes")
        eq(len(l_events[0]["accepted"]), 1, "chain.s1.legacy_accepted_count")
        eq(l_events[0]["cost"], 31205, "chain.s1.legacy_cost")
        eq(l_events[1]["cost"], 31205, "chain.s2.legacy_cost")

        eq(len(c_events[1]["committed_participating"]), 3, "chain.s2.commit_count")
        eq(c_events[1]["composed_conflicts_committed"],
           [{"field": [0, 10], "values": [0, 1], "table_window": [0, 0],
             "table_word": [2, 1, 0, 0], "table_index": 0, "result": 2}],
           "chain.s2.composed")
        eq(changes(c_events[1]), [[[0, 10], 1, 2]], "chain.s2.changes")
        eq(committed_writes(c_events[1]),
           [{"field": [0, 9], "value": 2}, {"field": [0, 10], "value": 2}],
           "chain.s2.committed_writes")
        eq(c_events[1]["charged_cost"], 31213, "chain.s2.cost")
        eq(delta(c_events[1]), [[[0, 9], 1, 2], [[0, 10], 0, 1]], "chain.s2.delta")
        eq(table_lookup_key(c_events[1], [0, 10])["table_word"], [2, 1, 0, 0],
           "chain.s2.table_word")
        eq(table_lookup_key(c_events[1], [0, 10])["result"], 2, "chain.s2.table_result")
        eq(conflict(l_events[1]), [], "chain.s2.legacy_conflict")
        eq(changes(l_events[1]), [], "chain.s2.legacy_changes")
        eq(len(l_events[1]["accepted"]), 1, "chain.s2.legacy_accepted_count")
        eq(l_credits, [22043, 22043], "chain.legacy_credits")
        eq(c_befores[1], c_events[0]["after"], "chain.c_before_equals_s1_after")
        eq(c_events[1]["before"], c_events[0]["after"], "chain.c_event_before")
        eq(l_befores[1], l_events[0]["after"], "chain.l_before_equals_s1_after")
        eq(l_events[1]["before"], l_events[0]["after"], "chain.l_event_before")
        c_rel = rel_matching(c_events[0], "committed_participating", 2, 48, "WRITE")
        eq([[[int(k[0]), int(k[1])], int(v)] for k, v in c_rel["writes"]],
           [[[0, 9], 2]], "chain.s1.table_writer_write")
        eq(int(cw.base.rows[0][st.M]), 2, "chain.final_cell0")
        eq(int(cw.base.rows[0][st.M + 1]), 2, "chain.final_cell1")
        eq(int(hw.base.rows[0][st.M]), 2, "chain.legacy_final_cell0")
        eq(int(hw.base.rows[0][st.M + 1]), 0, "chain.legacy_final_cell1")
        eq(progress["completed"], 16, "total_calls")
        out.update({
            "state": "PASS_UB1_VALIDATION_16",
            "executed": True,
            "total_calls": progress["completed"],
            "calls_attempted": progress["attempted"],
            "checks": {
                "offered_structure_parity_all": True,
                "offered_full_parity_single_and_s1": True,
                "offered_full_step2_state_difference": True,
                "before_identity_all": True,
                "material_table_composition_new_value": True,
                "table_content_control": True,
                "table_index_set02": True,
                "nonmaterial_rejection": True,
                "unified_content_window_rule": True,
                "table_write_changes_next_composition": True,
                "successor_chain_consumption": True,
            },
        })
    except Exception as exc:
        out.update({
            "state": "FAILED", "executed": False, "error": str(exc),
            "error_type": type(exc).__name__,
            "calls_attempted": progress["attempted"],
            "calls_completed": progress["completed"],
        })
        out_path.write_text(json.dumps(out, sort_keys=True, indent=2) + "\n")
        raise SystemExit(2)
    out_path.write_text(json.dumps(out, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: out[k] for k in ("state", "executed", "total_calls", "checks")},
                     sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
