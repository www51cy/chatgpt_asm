#!/usr/bin/env python3
"""D/user-gated 2-call lifecycle boundary runner for CLR-1 T5 final checkpoint.

No transition is executed on import, without exact prereg/executor/source
binding, or without independent D admission and explicit user authorization.
"""
if not __debug__:
    raise RuntimeError("acceptance requires enabled assertions; do not use -O")
import hashlib
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SRC = ROOT / "bases/U1-R/src/u1r"
PREREG = HERE / "successor_lifecycle_prereg.json"
CHECKPOINT = HERE / "small_validation_21_t5_final_checkpoint.json"
EXPECTED_PREREG_SHA256 = "1fceb025dc8deb18e378443ff4a769a96732297994e1668ae34f8c7f11c0ffe9"
EXPECTED_CHECKPOINT_SHA256 = "a07d456afd481ca8e4d64e427a7baf6df43a204595565573c2589bcd4b519e11"
EXPECTED_DIGEST = "c2705c20aedf76bfe22559d76f28bf687adbb63fc81d1eaa54a55d95a0f29340"
CANDIDATE_SHA = "6b4306a8b3297bad335e204a4c8f136bee9ee592dd06345f3fd7b542bfcfec18"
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


def eq(a, b, label):
    if a != b:
        raise AssertionError(f"{label}: actual={a!r} expected={b!r}")


def main():
    if len(sys.argv) != 7:
        raise SystemExit("REFUSED: usage OUT --execute-after-d-admission --d-admission-file D --user-authorization-file U")
    out_path = pathlib.Path(sys.argv[1])
    if (sys.argv[2] != "--execute-after-d-admission" or
            sys.argv[3] != "--d-admission-file" or
            sys.argv[5] != "--user-authorization-file"):
        raise SystemExit("REFUSED: exact gated CLI required")
    d_path, u_path = pathlib.Path(sys.argv[4]), pathlib.Path(sys.argv[6])
    prereg_raw = PREREG.read_bytes()
    prereg_sha = hashlib.sha256(prereg_raw).hexdigest()
    if prereg_sha != EXPECTED_PREREG_SHA256:
        raise SystemExit("REFUSED: lifecycle prereg SHA mismatch")
    prereg = json.loads(prereg_raw)
    if prereg.get("schema") != "u1r-clr1-successor-lifecycle-prereg-v2":
        raise SystemExit("REFUSED: unexpected lifecycle prereg schema")
    if hashlib.sha256(CHECKPOINT.read_bytes()).hexdigest() != EXPECTED_CHECKPOINT_SHA256:
        raise SystemExit("REFUSED: checkpoint SHA mismatch")
    for name, expected in FROZEN.items():
        if hashlib.sha256((SRC / name).read_bytes()).hexdigest() != expected:
            raise SystemExit(("REFUSED: frozen source mismatch", name))
    if hashlib.sha256((SRC / "combination_v1.py").read_bytes()).hexdigest() != CANDIDATE_SHA:
        raise SystemExit("REFUSED: candidate source mismatch")
    for rel, expected in ROMS.items():
        if hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() != expected:
            raise SystemExit(("REFUSED: fixed ROM mismatch", rel))
    if not d_path.is_file() or not u_path.is_file():
        raise SystemExit("REFUSED: D admission and user authorization files required")
    d = json.loads(d_path.read_text())
    u = json.loads(u_path.read_text())
    executor_sha = hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()
    if (d.get("schema") != "u1r-clr1-lifecycle-d-admission-v1" or
            d.get("candidate_id") != "U1-R-CLR-1" or
            d.get("decision") != "ADMIT_LIFECYCLE_BOUNDARY_2" or
            d.get("prereg_sha256") != prereg_sha or
            d.get("executor_sha256") != executor_sha or
            not re.fullmatch(r"[0-9a-f]{40}", str(d.get("d_audit_commit", ""))) or
            not isinstance(d.get("scope"), str) or
            "lifecycle" not in d["scope"].lower() or
            "2" not in d["scope"]):
        raise SystemExit("REFUSED: D admission does not bind lifecycle prereg/executor/budget")
    if (u.get("schema") != "u1r-clr1-lifecycle-user-authorization-v1" or
            u.get("authorized") is not True or
            u.get("prereg_sha256") != prereg_sha or
            u.get("budget_calls") != 2 or
            not isinstance(u.get("scope"), str) or
            "lifecycle" not in u["scope"].lower() or
            "2" not in u["scope"]):
        raise SystemExit("REFUSED: explicit lifecycle prereg/2-call user authorization missing")

    sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
    import u1r
    from u1r import state as st
    from u1r import combination_v1 as clr

    progress = {"calls_attempted": 0, "calls_completed": 0}
    out = {
        "schema": "u1r-clr1-successor-lifecycle-result-v1",
        "candidate_source_sha256": CANDIDATE_SHA,
        "prereg_sha256": prereg_sha,
        "checkpoint_sha256": EXPECTED_CHECKPOINT_SHA256,
        "executor_sha256": executor_sha,
        "state": "FAILED",
        "executed": False,
        "boundary": prereg["scientific_boundary"],
    }
    try:
        w = clr.restore_clr1(CHECKPOINT.read_bytes())
        eq(w.digest(), EXPECTED_DIGEST, "checkpoint_digest")
        legacy_inner = w.inner
        eq(type(legacy_inner) is st.HistoryWorld, True, "legacy_inner_type")
        eq(legacy_inner.base, w.base, "legacy_projection_base_equal")
        eq(legacy_inner.history, w.history, "legacy_projection_history_equal")

        progress["calls_attempted"] += 1
        ca, ce = clr.step_latent(w)
        progress["calls_completed"] = 1
        progress["calls_attempted"] += 1
        la, le = u1r.step(legacy_inner)
        progress["calls_completed"] = 2
        eq(type(ca) is clr.CLR1World, True, "candidate_successor_type")
        eq(ca.base.tick, 40002, "candidate_tick_after")
        eq(la.base.tick, 40002, "legacy_tick_after")
        eq(ca.base.cursor, 3, "candidate_cursor_after")
        eq(la.base.cursor, 3, "legacy_cursor_after")
        exp_rows = (st.free(1), st.free(1), st.free(0))
        eq(ca.base.rows, exp_rows, "candidate_rows")
        eq(la.base.rows, exp_rows, "legacy_rows")
        eq(ca.history, exp_rows, "candidate_history_after")
        eq(la.history, exp_rows, "legacy_history_after")
        eq([int(r[st.S]) for r in ca.base.rows], [0, 0, 0], "candidate_slot_status")
        eq([int(r[st.E]) for r in ca.base.rows], [1, 1, 0], "candidate_slot_E")
        eq(int(ca.base.rows[0][st.M]), 3, "A_cell0_after_HOLE")
        eq(ce["tick"], 40001, "candidate_event_tick")
        eq(le["tick"], 40001, "legacy_event_tick")
        eq(ce["token"], st.ABSENT, "candidate_token")
        eq(le["token"], st.ABSENT, "legacy_token")
        eq(list(map(int, ce["age_releases"])), [0], "candidate_age_releases")
        eq(list(map(int, le["age_releases"])), [0], "legacy_age_releases")
        eq(ce["offered"], [], "candidate_offered")
        eq(le["offered"], [], "legacy_offered")
        eq([r["kind"] for r in ce["accepted"]], [], "candidate_accepted")
        eq([r["kind"] for r in le["accepted"]], [], "legacy_accepted")
        eq(ce["relation_changes"], [], "candidate_relation_changes")
        eq(le["relation_changes"], [], "legacy_relation_changes")
        eq(ce["input_changes"], [], "candidate_input_changes")
        eq(le["input_changes"], [], "legacy_input_changes")
        eq(ce["gate"], [], "candidate_gate")
        eq(le["gate"], [], "legacy_gate")
        eq(ce["firstfill"], [], "candidate_firstfill")
        eq(le["firstfill"], [], "legacy_firstfill")
        eq(ce["status"], "COMMIT", "candidate_status")
        eq(le["status"], "COMMIT", "legacy_status")
        eq(ce["requested_cost"], 18136, "candidate_requested_cost")
        eq(ce["charged_cost"], 18136, "candidate_charged_cost")
        eq(ca.base.credit, 35112, "candidate_credit")
        eq(le["cost"], 17860, "legacy_charged_cost")
        eq(la.base.credit, 35388, "legacy_credit")
        eq(clr.restore_clr1(clr.checkpoint_clr1(ca)), ca, "candidate_checkpoint_roundtrip")
        eq(st.HistoryWorld.restore(la.checkpoint()), la, "legacy_checkpoint_roundtrip")
        eq(progress["calls_completed"], 2, "total_calls")
        out.update({
            "state": "PASS_LIFECYCLE_BOUNDARY_2",
            "executed": True,
            "total_calls": progress["calls_completed"],
            "calls_attempted": progress["calls_attempted"],
            "legacy_projection": "candidate_checkpoint.inner complete HistoryWorld; same state/different physical law; not legacy natural history",
            "events": {"candidate": ce, "legacy": le},
            "states": {"candidate_digest": ca.digest(), "legacy_digest": la.digest()},
            "checks": {"all_static_predictions_verified": True,
                       "age_before_derive_confirmed": True,
                       "material2_erased_as_HOLE": True},
        })
    except Exception as exc:
        out.update({"state": "FAILED", "executed": False, "error": str(exc),
                    "error_type": type(exc).__name__,
                    "calls_attempted": progress["calls_attempted"],
                    "calls_completed": progress["calls_completed"]})
        out_path.write_text(json.dumps(out, sort_keys=True, indent=2) + "\n")
        raise SystemExit(2)
    out_path.write_text(json.dumps(out, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: out[k] for k in (
        "state", "executed", "total_calls", "checks")}, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
