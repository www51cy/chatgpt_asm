#!/usr/bin/env python3
"""Zero-transition construction/preregistration for U1-R-CB-1 base composition.

Builds two legal CB1World seeds, verifies checkpoint identity/roundtrip, and
writes candidate_prereg.json. Never calls step_cb1/advance_cb1/u1r.step/prepare/derive.
"""
if not __debug__:
    raise RuntimeError("assertions required")
import hashlib, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]
SRC = ROOT / "bases/U1-R/src/u1r"
CANDIDATE = SRC / "base_composition_v1.py"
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
FILTER = [2, 1, 0, 0]
WRITE = [0, 2, 0, 1]
WRITE_CHILD = [0, 2, 0, 2]


def row(p0=0, r0=0, window48=WRITE, born=0, child=0, window60=None):
    r = [0] * 102
    r[0] = 1; r[1] = 2; r[2] = p0; r[4] = r0; r[7] = child; r[101] = born
    cells = [0] * 48
    for base in range(48, 92, 4):
        cells.extend(FILTER)
    cells[48:52] = window48
    if window60 is not None:
        cells[60:64] = window60
    for i, v in enumerate(cells):
        r[9 + i] = v
    return tuple(r)


def make_seed(st, clr, sid, rows, hist):
    rows = tuple(tuple(r) for r in rows)
    hist = tuple(tuple(r) for r in hist)
    if not st.legal(rows, 0) or not st.legal(hist, 0):
        raise AssertionError((sid, "illegal seed"))
    base = st.World("compat", rows, 0, (st.ABSENT,) * 3, 0, 0)
    hw = st.HistoryWorld(base, hist)
    cw = clr.CB1World(hw)
    if clr.restore_cb1(clr.checkpoint_cb1(cw)) != cw:
        raise AssertionError((sid, "checkpoint mismatch"))
    return {"seed_id": sid, "profile": "compat", "tick": 0,
            "tape": [st.ABSENT] * 3, "cursor": 0, "credit": 0,
            "rows": [list(r) for r in rows],
            "history_rows": [list(r) for r in hist],
            "legacy_inner_digest": hw.digest(),
            "candidate_world_digest": cw.digest(),
            "candidate_checkpoint_roundtrip": True}


def main(outdir):
    out = pathlib.Path(outdir); out.mkdir(parents=True, exist_ok=True)
    for n, e in FROZEN.items():
        if hashlib.sha256((SRC / n).read_bytes()).hexdigest() != e:
            raise SystemExit(("frozen SHA mismatch", n))
    for rel, e in ROM.items():
        if hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() != e:
            raise SystemExit(("ROM SHA mismatch", rel))
    csha = hashlib.sha256(CANDIDATE.read_bytes()).hexdigest()
    sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
    from u1r import state as st
    from u1r import base_composition_v1 as clr

    # S_conflict_compose: A writes 0 and B(child=A) writes 2 to A.cell0.
    rows = (row(p0=0, r0=0, window48=WRITE, born=0),
            row(p0=0, r0=2, window48=WRITE_CHILD, born=0,
                child=st.handle(0, 1)), st.free(0))
    hist = [list(r) for r in rows]; hist[0][st.M] = 1
    conflict_seed = make_seed(st, clr, "S_conflict_compose", rows, hist)

    # S_no_conflict_control: only A WRITE 2 to A.cell0; same output as legacy.
    rows2 = (row(p0=0, r0=2, window48=WRITE, born=0), st.free(0), st.free(0))
    hist2 = [list(r) for r in rows2]; hist2[0][st.M] = 1
    control_seed = make_seed(st, clr, "S_no_conflict_control", rows2, hist2)

    prereg = {
        "schema": "u1r-cb1-base-composition-prereg-v1",
        "candidate_id": clr.CANDIDATE_ID,
        "status": "CONSTRUCTED_NO_TRANSITION_EXECUTED_PENDING_D_AND_USER_AUTH",
        "candidate_source": {"path": "bases/U1-R/src/u1r/base_composition_v1.py",
                             "sha256": csha},
        "frozen_source_sha256": FROZEN,
        "fixed_rom_sha256": ROM,
        "law_spec": clr.law_spec(),
        "state_schema_rows_unchanged": True,
        "candidate_checkpoint_schema": "U1-R-G1-CB1/v1",
        "current_u1r_step_unchanged": True,
        "seeds": {"S_conflict_compose": conflict_seed,
                  "S_no_conflict_control": control_seed},
        "static_predictions": {
            "S_conflict_compose": {
                "candidate_accepted_kinds": ["WRITE", "WRITE"],
                "candidate_composed_conflicts": [
                    {"field": [0, 9], "values": [0, 2], "result": 2}],
                "candidate_conflict": [],
                "candidate_relation_changes": [[[0, 9], 0, 2]],
                "candidate_A_cell0_after": 2,
                "candidate_cost": 24541,
                "candidate_credit_after": 28707,
                "legacy_accepted_kinds": [],
                "legacy_conflict": [[0, 9]],
                "legacy_relation_changes": [],
                "legacy_A_cell0_after": 0,
                "legacy_cost": 24537,
                "legacy_credit_after": 28711,
                "status": "COMMIT",
            },
            "S_no_conflict_control": {
                "candidate_and_legacy_accepted_kinds": ["WRITE"],
                "candidate_composed_conflicts": [],
                "candidate_and_legacy_relation_changes": [[[0, 9], 0, 2]],
                "candidate_and_legacy_cost": 17869,
                "candidate_and_legacy_credit_after": 35379,
                "status": "COMMIT",
            },
        },
        "candidate_transition_calls_executed": 0,
        "natural_run_authorized": False,
        "boundary": (
            "CB-1 is a versioned source-level base-composition construction in "
            "the existing U1-R package: unchanged state/physics/derive/activation/"
            "history/resources; only same-target distinct-value conflict becomes "
            "Z3 sum(V) mod 3 with fixed abstract +4 per composed field. Not executed, "
            "not D-admitted, not proof of capability/old-F preservation/natural."
        ),
    }
    (out / "candidate_prereg.json").write_text(json.dumps(prereg, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"candidate_id": clr.CANDIDATE_ID, "candidate_sha256": csha,
                      "seeds": {k: v["candidate_world_digest"] for k, v in prereg["seeds"].items()},
                      "candidate_transition_calls_executed": 0}, sort_keys=True, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: construct_candidate.py OUTDIR")
    main(sys.argv[1])
