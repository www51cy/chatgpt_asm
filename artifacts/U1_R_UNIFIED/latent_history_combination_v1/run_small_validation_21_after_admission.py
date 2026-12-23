#!/usr/bin/env python3
"""Strict D/user-gated runner for CLR-1 exact v3 small_validation_21 (T1-T7).

No transition is executed unless exact prereg SHA, frozen/ROM/candidate pins,
independent D admission, and explicit user authorization all bind this run.
Budget is fixed at 21 candidate/legacy transitions; failure stops immediately
and writes partial evidence.
"""
if not __debug__:
    raise RuntimeError("acceptance requires enabled assertions; do not use -O")
import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
HERE = pathlib.Path(__file__).parent
EXACT = HERE / "exact_validation_prereg.json"
EXPECTED_PREREG_SHA256 = "6e1d08504ad8d375604e8fcbf706bb197b028a99fe48712eec38de204994cb73"
CANDIDATE_SHA = "6b4306a8b3297bad335e204a4c8f136bee9ee592dd06345f3fd7b542bfcfec18"
SRC = ROOT / "bases/U1-R/src/u1r"
FROZEN = {
    "__init__.py": "c359377aab7371acfc99ce37dd5cdca28d90ddfbf7d38600a543c7679633b686",
    "state.py": "aa20dec2b941997ad3fd67b4aa14b88fe9a32c3e08f2a459c3900dd8a221e1c9",
    "physics.py": "2814b5ae1523ec64feb053beef6c67d6b6bf9040f8ecdeda04dab9e5d999c1ca",
    "relations.py": "431f3f6e51f93496fbaab65633b286a5345ba695ee580feb408c70097df24eeb",
    "resources.py": "64ea91b41d8c6b044f673a1301c47c1e373817f52363d9bd6e211f550929ce59",
    "transition.py": "fde052e5802c4b6ae91d1b385fe8557b4ab693182412fafac5348d9cd0f28a05",
    "observe.py": "ff3adbdb87454ca6c39cc388e3f7b37060b46d4fd0b736d73531a17118d377f4",
}
ROMS = {
    "artifacts/D09_I08_ORIGIN144/unified/candidate/D04_MICROPROGRAM_CONTRACT.json":
        "10c07c4bf98bc32165f97db5b9d0e94d84ef0ee5fcda4a402f4812da34a12d4d",
    "design/D04_SHA48_MICROPROGRAM.json":
        "bb536f149291990824f22defcac6333af5b151636073141d8ef1e3155037b27f",
}


def eq(actual, expected, label):
    if actual != expected:
        raise AssertionError(f"{label}: actual={actual!r} expected={expected!r}")


def checkpoint_sha(w, clr):
    return hashlib.sha256(clr.checkpoint_clr1(w)).hexdigest()


def offered_actor_addr_kind(ev):
    return [[int(r["actor"]), int(r["address"]), r["kind"]] for r in ev["offered"]]


def offered_addr_kind(ev):
    return [[int(r["address"]), r["kind"]] for r in ev["offered"]]


def accepted_kinds(ev):
    return [r["kind"] for r in ev["accepted"]]


def base_changes(ev):
    return [[[int(k[0]), int(k[1])], int(x), int(y)]
            for k, x, y in ev["relation_changes"]]


def keys_norm(seq):
    return [[int(k[0]), int(k[1])] for k in seq]


def delta_keys(ev):
    return [[int(k[0]), int(k[1])] for k, _h, _x in ev["delta"]]


def conflict_norm(ev):
    return [[int(k[0]), int(k[1])] for k in ev["conflict"]]


def main():
    if len(sys.argv) != 7:
        raise SystemExit("REFUSED: usage OUT --execute-after-d-admission --d-admission-file D --user-authorization-file U")
    out_path = pathlib.Path(sys.argv[1])
    if (sys.argv[2] != "--execute-after-d-admission" or
            sys.argv[3] != "--d-admission-file" or
            sys.argv[5] != "--user-authorization-file"):
        raise SystemExit("REFUSED: exact gated CLI required")
    d_path, u_path = pathlib.Path(sys.argv[4]), pathlib.Path(sys.argv[6])
    prereg_bytes = EXACT.read_bytes()
    prereg_sha = hashlib.sha256(prereg_bytes).hexdigest()
    if prereg_sha != EXPECTED_PREREG_SHA256:
        raise SystemExit("REFUSED: exact prereg SHA mismatch")
    data = json.loads(prereg_bytes)
    if data.get("schema") != "u1r-clr1-exact-validation-prereg-v3":
        raise SystemExit("REFUSED: unexpected prereg schema")
    for name, expected in FROZEN.items():
        if hashlib.sha256((SRC / name).read_bytes()).hexdigest() != expected:
            raise SystemExit(("REFUSED: frozen source mismatch", name))
    if hashlib.sha256((SRC / "combination_v1.py").read_bytes()).hexdigest() != CANDIDATE_SHA:
        raise SystemExit("REFUSED: candidate source mismatch")
    for rel, expected in ROMS.items():
        if hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() != expected:
            raise SystemExit(("REFUSED: fixed ROM mismatch", rel))
    if not d_path.is_file() or not u_path.is_file():
        raise SystemExit("REFUSED: both D admission and user authorization files required")
    d = json.loads(d_path.read_text())
    u = json.loads(u_path.read_text())
    if (d.get("schema") != "u1r-clr1-exact-d-admission-v3" or
            d.get("candidate_id") != "U1-R-CLR-1" or
            d.get("decision") != "ADMIT_SMALL_VALIDATION_21" or
            d.get("prereg_sha256") != prereg_sha or
            not re.fullmatch(r"[0-9a-f]{40}", str(d.get("d_audit_commit", ""))) or
            "small_validation_21" not in str(d.get("scope", ""))):
        raise SystemExit("REFUSED: D admission does not bind small_validation_21")
    if (u.get("schema") != "u1r-clr1-user-authorization-v1" or
            u.get("authorized") is not True or
            "small_validation_21" not in str(u.get("scope", "")) or
            not str(u.get("reference", "")).strip()):
        raise SystemExit("REFUSED: explicit user authorization missing")

    sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
    import u1r
    from u1r import state as st
    from u1r import combination_v1 as clr

    tests = {t["id"]: t for t in data["tests"]}
    progress = {"calls": 0, "events": {}, "states": {}}
    out_doc = {
        "schema": "u1r-clr1-small-validation-21-result-v1",
        "candidate_source_sha256": CANDIDATE_SHA,
        "prereg_sha256": prereg_sha,
        "state": "FAILED",
        "executed": False,
        "boundary": data["boundary"],
        "scientific_scope": data.get("scientific_scope"),
    }

    def check_candidate_state(w):
        if type(w) is not clr.CLR1World:
            raise AssertionError("candidate arm returned non-CLR1World")
        if not st.legal(w.base.rows, w.base.tick) or not st.legal(w.history, w.base.tick):
            raise AssertionError("candidate successor illegal")
        if clr.restore_clr1(clr.checkpoint_clr1(w)) != w:
            raise AssertionError("candidate checkpoint roundtrip mismatch")
        return w

    def step_candidate(w, label):
        if type(w) is not clr.CLR1World:
            raise AssertionError((label, "not CLR1World"))
        progress["calls"] += 1
        after, ev = clr.step_latent(w)
        check_candidate_state(after)
        return after, ev

    def step_legacy(hw, label):
        progress["calls"] += 1
        after, ev = u1r.step(hw)
        if type(after) is not st.HistoryWorld:
            raise AssertionError((label, "legacy type"))
        if st.HistoryWorld.restore(after.checkpoint()) != after:
            raise AssertionError((label, "legacy checkpoint"))
        return after, ev

    def advance_candidate(w, label):
        if type(w) is not clr.CLR1World:
            raise AssertionError((label, "not CLR1World"))
        progress["calls"] += 1
        after = clr.advance_latent(w)
        check_candidate_state(after)
        return after

    def build_seed(seed_id):
        s = data["seeds"][seed_id]
        rows = tuple(tuple(r) for r in s["rows"])
        hist = tuple(tuple(r) for r in s["history_rows"])
        base = st.World(s["profile"], rows, int(s["tick"]), tuple(s["tape"]),
                        int(s["cursor"]), int(s["credit"]))
        hw = st.HistoryWorld(base, hist)
        eq(hw.digest(), s["legacy_historyworld_digest"], f"{seed_id}.legacy_digest")
        cw = clr.CLR1World(hw)
        eq(cw.digest(), s["candidate_world_digest"], f"{seed_id}.candidate_digest")
        eq(clr.restore_clr1(clr.checkpoint_clr1(cw)), cw, f"{seed_id}.checkpoint")
        return cw

    try:
        # Verify all fixed seeds before any transition.
        for sid in sorted(data["seeds"]):
            build_seed(sid)

        # T1
        t1 = tests["T1_latent_retention_without_consumer"]["static_prediction"]
        c0 = build_seed("S_latent_filler")
        ca1, ce1 = step_candidate(c0, "T1.candidate")
        la1, le1 = step_legacy(c0.inner, "T1.legacy")
        eq(ce1["offered"], t1["offered"], "T1.candidate.offered")
        eq(le1["offered"], t1["offered"], "T1.legacy.offered")
        eq(accepted_kinds(ce1), t1["accepted_kinds"], "T1.candidate.accepted")
        eq(accepted_kinds(le1), t1["accepted_kinds"], "T1.legacy.accepted")
        eq(base_changes(ce1), t1["base_relation_changes"], "T1.candidate.changes")
        eq(base_changes(le1), t1["base_relation_changes"], "T1.legacy.changes")
        eq(keys_norm(ce1["latent_retained"]), t1["candidate_latent_retained"], "T1.latent_retained")
        eq(ca1.history[1][st.M], t1["candidate_history_cell0"], "T1.cand_hist_cell0")
        eq(la1.history[1][st.M], t1["legacy_history_cell0"], "T1.leg_hist_cell0")
        eq(ce1["charged_cost"], t1["candidate_charged_cost"], "T1.cand_cost")
        eq(ce1["status"], t1["status"], "T1.cand_status")
        eq(le1["cost"], t1["legacy_charged_cost"], "T1.leg_cost")
        eq(la1.base.credit, t1["legacy_credit_after"], "T1.leg_credit")
        eq(ca1.base.credit, t1["candidate_credit_after"], "T1.cand_credit")
        progress["events"]["T1_candidate"] = ce1
        progress["events"]["T1_legacy"] = le1
        progress["states"]["T1_candidate_digest"] = ca1.digest()
        progress["states"]["T1_legacy_digest"] = la1.digest()

        # T2
        t2 = tests["T2_difference_cancellation"]["static_prediction"]
        c0 = build_seed("S_cancel_probe")
        c1, ce1 = step_candidate(c0, "T2.candidate.step1")
        l1, le1 = step_legacy(c0.inner, "T2.legacy.step1")
        e2a = t2["step1"]
        eq(len(ce1["offered"]), e2a["offered_count"], "T2.s1.cand_offered")
        eq(len(le1["offered"]), e2a["offered_count"], "T2.s1.leg_offered")
        eq(accepted_kinds(ce1), e2a["accepted_kinds"], "T2.s1.cand_accepted")
        eq(accepted_kinds(le1), e2a["accepted_kinds"], "T2.s1.leg_accepted")
        eq(base_changes(ce1), e2a["base_relation_changes"], "T2.s1.cand_changes")
        eq(base_changes(le1), e2a["base_relation_changes"], "T2.s1.leg_changes")
        eq(ce1["charged_cost"], e2a["candidate_charged_cost"], "T2.s1.cand_cost")
        eq(le1["cost"], e2a["legacy_charged_cost"], "T2.s1.leg_cost")
        eq(c1.base.credit, e2a["candidate_credit_after"], "T2.s1.cand_credit")
        eq(l1.base.credit, e2a["legacy_credit_after"], "T2.s1.leg_credit")
        eq(ce1["status"], e2a["status"], "T2.s1.cand_status")
        eq(c1.history[1][st.M], e2a["candidate_history_after_cell0"], "T2.s1.cand_hist")
        eq(l1.history[1][st.M], e2a["legacy_history_after_cell0"], "T2.s1.leg_hist")

        c_before2, l_before2 = c1, l1
        c2, ce2 = step_candidate(c1, "T2.candidate.step2")
        l2, le2 = step_legacy(l1, "T2.legacy.step2")
        e2b = t2["step2"]
        eq(ce2["gate"], e2b["gate"], "T2.s2.cand_gate")
        eq(le2["gate"], e2b["gate"], "T2.s2.leg_gate")
        eq(c_before2.history[1][st.M], e2b["candidate_history_before_cell0"], "T2.s2.cand_hist_before")
        eq(l_before2.history[1][st.M], e2b["legacy_history_before_cell0"], "T2.s2.leg_hist_before")
        eq(c2.history[1][st.M], e2b["candidate_history_after_cell0"], "T2.s2.cand_hist_after")
        eq(l2.history[1][st.M], e2b["legacy_history_after_cell0"], "T2.s2.leg_hist_after")
        eq([1, 9] in delta_keys(ce2), e2b["candidate_delta_contains_cell0"], "T2.s2.cand_delta")
        eq([1, 9] in delta_keys(le2), e2b["legacy_delta_contains_cell0"], "T2.s2.leg_delta")
        for ev, who in ((ce2, "cand"), (le2, "leg")):
            eq(accepted_kinds(ev), e2b["accepted_kinds_both"], f"T2.s2.{who}_accepted")
            eq(base_changes(ev), e2b["base_relation_changes_both"], f"T2.s2.{who}_changes")
            eq(ev["status"], e2b["status"], f"T2.s2.{who}_status")
        eq(ce2["charged_cost"], e2b["candidate_charged_cost"], "T2.s2.cand_cost")
        eq(le2["cost"], e2b["legacy_charged_cost"], "T2.s2.leg_cost")
        eq(c2.base.credit, e2b["candidate_credit_after"], "T2.s2.cand_credit")
        eq(l2.base.credit, e2b["legacy_credit_after"], "T2.s2.leg_credit")
        progress["events"]["T2_candidate"] = [ce1, ce2]
        progress["events"]["T2_legacy"] = [le1, le2]
        progress["states"]["T2_candidate_digests"] = [c1.digest(), c2.digest()]
        progress["states"]["T2_legacy_digests"] = [l1.digest(), l2.digest()]

        # T3
        t3 = tests["T3_same_value_read_clear"]["static_prediction"]
        c0 = build_seed("S_same_value_read")
        c1, ce1 = step_candidate(c0, "T3.candidate")
        l1, le1 = step_legacy(c0.inner, "T3.legacy")
        eq(offered_addr_kind(ce1), t3["offered_pairs"], "T3.cand_offered")
        eq(offered_addr_kind(le1), t3["offered_pairs"], "T3.leg_offered")
        for ev, who in ((ce1, "cand"), (le1, "leg")):
            eq(accepted_kinds(ev), t3["accepted_kinds"], f"T3.{who}_accepted")
            eq(base_changes(ev), t3["base_relation_changes"], f"T3.{who}_changes")
            eq(ev["status"], t3["status"], f"T3.{who}_status")
        eq(keys_norm(ce1["accepted_write_keys"]), t3["accepted_write_keys"], "T3.write_keys")
        eq(keys_norm(ce1["accepted_noop_write_keys"]), t3["accepted_noop_write_keys"], "T3.noop_keys")
        eq(keys_norm(ce1["latent_cleared"]), t3["candidate_latent_cleared"], "T3.cleared")
        eq(c1.history[1][st.M], t3["candidate_history_after_cell0"], "T3.cand_hist")
        eq(l1.history[1][st.M], t3["legacy_history_after_cell0"], "T3.leg_hist")
        eq(ce1["charged_cost"], t3["candidate_charged_cost"], "T3.cand_cost")
        eq(le1["cost"], t3["legacy_charged_cost"], "T3.leg_cost")
        eq(c1.base.credit, t3["candidate_credit_after"], "T3.cand_credit")
        eq(l1.base.credit, t3["legacy_credit_after"], "T3.leg_credit")
        progress["events"]["T3_candidate"] = ce1
        progress["events"]["T3_legacy"] = le1
        progress["states"]["T3_digests"] = [c1.digest(), l1.digest()]

        # T4
        t4 = tests["T4_material_regeneration"]
        c0 = build_seed("S_write_regen")
        c1, ce1 = step_candidate(c0, "T4.candidate.step1")
        l1, le1 = step_legacy(c0.inner, "T4.legacy.step1")
        e4 = t4["static_step1_prediction"]
        eq(accepted_kinds(ce1), e4["accepted_kinds"], "T4.s1.cand_accepted")
        eq(accepted_kinds(le1), e4["accepted_kinds"], "T4.s1.leg_accepted")
        eq(base_changes(ce1), e4["base_relation_changes"], "T4.s1.cand_changes")
        eq(base_changes(le1), e4["base_relation_changes"], "T4.s1.leg_changes")
        eq(ce1["charged_cost"], e4["candidate_charged_cost"], "T4.s1.cand_cost")
        eq(c1.base.credit, e4["candidate_credit_after"], "T4.s1.cand_credit")
        eq(ce1["status"], e4["status"], "T4.s1.status")
        c2, ce2 = step_candidate(c1, "T4.candidate.step2")
        l2, le2 = step_legacy(l1, "T4.legacy.step2")
        progress["events"]["T4_candidate"] = [ce1, ce2]
        progress["events"]["T4_legacy"] = [le1, le2]
        progress["states"]["T4_digests"] = [c1.digest(), c2.digest(), l1.digest(), l2.digest()]
        progress["states"]["T4_step2_delta_candidate"] = delta_keys(ce2)
        progress["states"]["T4_step2_delta_legacy"] = delta_keys(le2)

        # T5
        t5 = tests["T5_isolated_clr1_contribution"]["static_prediction"]
        c0 = build_seed("S_isolated_latent_write")
        c1, ce1 = step_candidate(c0, "T5.candidate.step1")
        l1, le1 = step_legacy(c0.inner, "T5.legacy.step1")
        e5a, e5b = t5["step1"], t5["step2"]
        for ev, who in ((ce1, "cand"), (le1, "leg")):
            eq(offered_actor_addr_kind(ev), e5a["offered_pairs"], f"T5.s1.{who}_offered")
            eq(accepted_kinds(ev), e5a["accepted_kinds"], f"T5.s1.{who}_accepted")
            eq(conflict_norm(ev), e5a["conflict"], f"T5.s1.{who}_conflict")
            eq(base_changes(ev), e5a["base_relation_changes"], f"T5.s1.{who}_changes")
            eq(ev["status"], e5a["status"], f"T5.s1.{who}_status")
        eq(c1.history[0][st.M], e5a["candidate_history_A_cell0"], "T5.s1.cand_histA")
        eq(l1.history[0][st.M], e5a["legacy_history_A_cell0"], "T5.s1.leg_histA")
        eq(ce1["charged_cost"], e5a["candidate_charged_cost"], "T5.s1.cand_cost")
        eq(le1["cost"], e5a["legacy_charged_cost"], "T5.s1.leg_cost")
        eq(c1.base.credit, e5a["candidate_credit_after"], "T5.s1.cand_credit")
        eq(l1.base.credit, e5a["legacy_credit_after"], "T5.s1.leg_credit")

        c2, ce2 = step_candidate(c1, "T5.candidate.step2")
        l2, le2 = step_legacy(l1, "T5.legacy.step2")
        for ev, who in ((ce2, "cand"), (le2, "leg")):
            eq(list(map(int, ev["age_releases"])), e5b["age_releases"], f"T5.s2.{who}_releases")
            eq(offered_actor_addr_kind(ev), e5b["offered_pairs"], f"T5.s2.{who}_offered")
            eq(ev["status"], e5b["status"], f"T5.s2.{who}_status")
        eq([0, 9] in delta_keys(ce2), e5b["candidate_delta_contains_A_cell0"], "T5.s2.cand_delta")
        eq([0, 9] in delta_keys(le2), e5b["legacy_delta_contains_A_cell0"], "T5.s2.leg_delta")
        eq(accepted_kinds(ce2), e5b["candidate_accepted_kinds"], "T5.s2.cand_accepted")
        eq(accepted_kinds(le2), e5b["legacy_accepted_kinds"], "T5.s2.leg_accepted")
        eq(base_changes(ce2), e5b["candidate_base_relation_changes"], "T5.s2.cand_changes")
        eq(base_changes(le2), e5b["legacy_base_relation_changes"], "T5.s2.leg_changes")
        eq(ce2["charged_cost"], e5b["candidate_charged_cost"], "T5.s2.cand_cost")
        eq(le2["cost"], e5b["legacy_charged_cost"], "T5.s2.leg_cost")
        eq(c2.base.credit, e5b["candidate_credit_after"], "T5.s2.cand_credit")
        eq(l2.base.credit, e5b["legacy_credit_after"], "T5.s2.leg_credit")
        progress["events"]["T5_candidate"] = [ce1, ce2]
        progress["events"]["T5_legacy"] = [le1, le2]
        progress["states"]["T5_candidate_digests"] = [c1.digest(), c2.digest()]
        progress["states"]["T5_legacy_digests"] = [l1.digest(), l2.digest()]
        progress["states"]["T5_candidate_after1"] = c1
        progress["states"]["T5_candidate_after2"] = c2
        progress["events"]["T5_candidate_event2"] = ce2
        t5_c1, t5_c2, t5_ce2 = c1, c2, ce2

        # T6
        t6 = tests["T6_u10_resource_boundary"]["static_prediction"]
        c0 = build_seed("S_u10_69offer")
        c1, ce1 = step_candidate(c0, "T6.candidate")
        l1, le1 = step_legacy(c0.inner, "T6.legacy")
        eq(len(ce1["offered"]), t6["offered_count"], "T6.cand_offered")
        eq(len(le1["offered"]), t6["offered_count"], "T6.leg_offered")
        eq(ce1["base_cost"], t6["base_cost"], "T6.base_cost")
        eq(ce1["compare_cost"], t6["compare_cost"], "T6.compare_cost")
        eq(ce1["charged_cost"], t6["candidate_charged_cost"], "T6.cand_cost")
        eq(le1["cost"], t6["legacy_charged_cost"], "T6.leg_cost")
        eq(c1.base.credit, t6["candidate_credit_after"], "T6.cand_credit")
        eq(l1.base.credit, t6["legacy_credit_after"], "T6.leg_credit")
        eq(ce1["status"], t6["candidate_status"], "T6.cand_status")
        eq(le1["status"], t6["legacy_status"], "T6.leg_status")
        for ev, who in ((ce1, "cand"), (le1, "leg")):
            eq(accepted_kinds(ev), t6["accepted_kinds"], f"T6.{who}_accepted")
            eq(base_changes(ev), t6["base_relation_changes"], f"T6.{who}_changes")
        progress["events"]["T6_candidate"] = ce1
        progress["events"]["T6_legacy"] = le1
        progress["states"]["T6_digests"] = [c1.digest(), l1.digest()]

        # T7 unobserved and dynamic restore
        c0 = build_seed("S_isolated_latent_write")
        u1 = advance_candidate(c0, "T7.unobserved.step1")
        eq(u1.digest(), progress["states"]["T5_candidate_digests"][0], "T7.unobserved.step1_digest")
        eq(u1.base.credit, t5_c1.base.credit, "T7.unobserved.step1_credit")
        u2 = advance_candidate(u1, "T7.unobserved.step2")
        eq(u2.digest(), progress["states"]["T5_candidate_digests"][1], "T7.unobserved.step2_digest")
        eq(u2.base.credit, t5_c2.base.credit, "T7.unobserved.step2_credit")

        snap = progress["states"]["T5_candidate_after1"]
        cp = clr.checkpoint_clr1(snap)
        restored = clr.restore_clr1(cp)
        eq(type(restored) is clr.CLR1World, True, "T7.restored_type")
        eq(restored, snap, "T7.restored_state")
        restored_after, restored_ev = step_candidate(restored, "T7.restored.step2")
        eq(restored_after.digest(), t5_c2.digest(), "T7.restored_after_digest")
        eq(restored_after.base.credit, t5_c2.base.credit, "T7.restored_credit")
        eq(json.dumps(restored_ev, sort_keys=True), json.dumps(t5_ce2, sort_keys=True), "T7.restored_event_equality")
        progress["states"]["T7_restored_after_digest"] = restored_after.digest()
        progress["events"]["T7_restored_event"] = restored_ev

        eq(progress["calls"], 21, "total_calls")
        out_doc.update({
            "state": "PASS_SMALL_VALIDATION_21",
            "executed": True,
            "total_calls": progress["calls"],
            "events": progress["events"],
            "states": {k: v for k, v in progress["states"].items()
                       if not isinstance(v, (clr.CLR1World,))},
            "checks": {
                "all_seeds_identity_verified": True,
                "all_static_predictions_verified": True,
                "candidate_checkpoint_restore_exact": True,
                "observation_state_credit_paired_equal": True,
                "restored_after_latent_formed_event_state_equal": True,
            },
        })
    except Exception as exc:
        out_doc.update({
            "state": "FAILED",
            "executed": False,
            "error": str(exc),
            "error_type": type(exc).__name__,
            "calls_attempted": progress["calls"],
            "events": progress["events"],
            "states": {k: v for k, v in progress["states"].items()
                       if not isinstance(v, (clr.CLR1World,))},
        })
        out_path.write_text(json.dumps(out_doc, sort_keys=True, indent=2) + "\n")
        raise SystemExit(2)

    out_path.write_text(json.dumps(out_doc, sort_keys=True, indent=2) + "\n")
    print(json.dumps({
        "state": out_doc["state"],
        "executed": out_doc["executed"],
        "total_calls": out_doc["total_calls"],
        "checks": out_doc["checks"],
        "out": str(out_path),
    }, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
