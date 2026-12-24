#!/usr/bin/env python3
"""Zero-transition preregistration for U1-R-CB-1 v2 (material-only Z3 composition)."""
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
READ = [0, 1, 0, 0]
LOAD1 = [2, 0, 0, 1]


def row(p0=0, r0=0, window48=WRITE, born=0, child=0, content=None,
        window52=None, window60=None):
    r = [0] * 102
    r[0] = 1; r[1] = 2; r[2] = p0; r[4] = r0; r[7] = child; r[101] = born
    cells = list(content) if content is not None else [0] * 48
    for base in range(48, 92, 4):
        cells.extend(FILTER)
    cells[48:52] = window48
    if window52 is not None:
        cells[52:56] = window52
    if window60 is not None:
        cells[60:64] = window60
    for i, v in enumerate(cells):
        r[9 + i] = v
    return tuple(r)


def make_seed(st, clr, sid, rows, hist_rows):
    rows = tuple(tuple(r) for r in rows)
    hist = tuple(tuple(r) for r in hist_rows)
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
    seeds = {}

    # 1. {0,2} -> 2 material conflict composition (not complementarity proof).
    rows = (row(p0=0, r0=0, window48=WRITE, born=0),
            row(p0=0, r0=2, window48=WRITE_CHILD, born=0, child=st.handle(0, 1)),
            st.free(0))
    hist = [list(r) for r in rows]; hist[0][st.M] = 1
    seeds["S_conflict_compose_02"] = make_seed(st, clr, "S_conflict_compose_02", rows, hist)

    # 2. No-conflict control.
    rows = (row(p0=0, r0=2, window48=WRITE, born=0), st.free(0), st.free(0))
    hist = [list(r) for r in rows]; hist[0][st.M] = 1
    seeds["S_no_conflict_control"] = make_seed(st, clr, "S_no_conflict_control", rows, hist)

    # 3-5. Complementarity C({1,2})=0 with base cell0=2; controls only A/B.
    content = [2] + [0] * 47
    base_a = row(p0=0, r0=1, window48=WRITE, born=0, content=content)
    base_b = row(p0=0, r0=2, window48=WRITE_CHILD, born=0,
                 child=st.handle(0, 1))
    for name, wa, wb in (("S_comp_12_both", WRITE, WRITE_CHILD),
                         ("S_comp_12_onlyA", WRITE, FILTER),
                         ("S_comp_12_onlyB", FILTER, WRITE_CHILD)):
        ra = row(p0=0, r0=1, window48=wa, born=0, content=content)
        rb = row(p0=0, r0=2, window48=wb, born=0, child=st.handle(0, 1))
        rows = (ra, rb, st.free(0))
        hist = [list(r) for r in rows]
        hist[0][st.P0] = 1; hist[1][st.P0] = 1
        seeds[name] = make_seed(st, clr, name, rows, hist)

    # 6. Non-material conflict on R0: READ writes R0=2, LOAD writes R0=0.
    ra = row(p0=0, r0=0, window48=READ, born=0, content=[2, 0] + [0] * 46,
             window52=LOAD1)
    from_state = (ra, st.free(0), st.free(0))
    hist = [list(r) for r in from_state]
    hist[0][st.M + 0] = 1; hist[0][st.M + 1] = 1
    seeds["S_nonmaterial_conflict_control"] = make_seed(
        st, clr, "S_nonmaterial_conflict_control", from_state, hist)

    # 7. Continuous successor-consumption chain:
    # tick1 B/C compose A.cell0 {1,2}->0 while A READ is ineligible;
    # tick2 history delta A.cell0(2->0) makes A READ eligible, writing A.R0=0.
    ra = row(p0=0, r0=2, window48=FILTER, born=0,
             content=[2] + [0] * 47, window52=READ)
    rb = row(p0=0, r0=1, window48=WRITE_CHILD, born=0,
             child=st.handle(0, 1))
    rc = row(p0=0, r0=2, window48=WRITE_CHILD, born=0,
             child=st.handle(0, 1))
    rows_chain = (ra, rb, rc)
    hist_chain = [list(r) for r in rows_chain]
    hist_chain[1][st.P0] = 1; hist_chain[2][st.P0] = 1
    seeds["S_successor_chain"] = make_seed(
        st, clr, "S_successor_chain", rows_chain, hist_chain)

    # Strict single-window intervention metadata for complementarity controls.
    base_both = seeds["S_comp_12_both"]
    for ctrl, label, row_idx in (("S_comp_12_onlyA", "disable B window48", 1),
                                 ("S_comp_12_onlyB", "disable A window48", 0)):
        d = seeds[ctrl]
        def diffs(a, b):
            out = []
            for j in range(len(a)):
                for k in range(102):
                    if a[j][k] != b[j][k]:
                        out.append([j, k])
            return sorted(out)
        base_diff = diffs(base_both["rows"], d["rows"])
        hist_diff = diffs(base_both["history_rows"], d["history_rows"])
        exp = [[row_idx, 9 + 48 + i] for i in (0, 1, 3)]
        if base_diff != exp or hist_diff != exp:
            raise AssertionError((ctrl, "intervention diff mismatch", base_diff, hist_diff, exp))
        d["control_intervention"] = {
            "parent_seed": "S_comp_12_both",
            "engineering_counterfactual": True,
            "label": label,
            "changed_fields": base_diff,
            "changed_history_fields": hist_diff,
            "isolation": "only three non-equal program-trit cells in one actor row differ in base and history; all other fields identical",
        }

    preds = {
        "S_conflict_compose_02": {
            "attempted_participating_count": 2,
            "committed_participating_count": 2,
            "candidate_composed_conflicts_attempted": [
                {"field": [0, 9], "values": [0, 2], "result": 2}],
            "candidate_composed_conflicts_committed": [
                {"field": [0, 9], "values": [0, 2], "result": 2}],
            "candidate_conflict": [],
            "nonmaterial_conflict": [],
            "nonternary_material_conflict": [],
            "rejected_noncomposable_conflict_count": 0,
            "candidate_relation_changes": [[[0, 9], 0, 2]],
            "candidate_A_cell0_after": 2,
            "candidate_requested_cost": 24545,
            "candidate_charged_cost": 24545,
            "candidate_credit_after": 28703,
            "necessary_contributors": [
                {"field": [0, 9], "actor": 0, "address": 48, "raw_value": 0, "necessary": False},
                {"field": [0, 9], "actor": 1, "address": 48, "raw_value": 2, "necessary": True}],
            "legacy_participating_kinds": [],
            "legacy_conflict": [[0, 9]],
            "legacy_relation_changes": [],
            "legacy_A_cell0_after": 0,
            "legacy_charged_cost": 24537,
            "legacy_credit_after": 28711,
            "status": "COMMIT",
        },
        "S_no_conflict_control": {
            "attempted_participating_count": 1,
            "committed_participating_count": 1,
            "candidate_composed_conflicts_committed": [],
            "candidate_relation_changes": [[[0, 9], 0, 2]],
            "candidate_requested_cost": 17869,
            "candidate_charged_cost": 17869,
            "candidate_credit_after": 35379,
            "legacy_charged_cost": 17869,
            "legacy_credit_after": 35379,
            "status": "COMMIT",
        },
        "S_comp_12_both": {
            "attempted_participating_count": 2,
            "committed_participating_count": 2,
            "candidate_composed_conflicts_committed": [
                {"field": [0, 9], "values": [1, 2], "result": 0}],
            "candidate_relation_changes": [[[0, 9], 2, 0]],
            "candidate_A_cell0_after": 0,
            "necessary_both_true": [
                {"field": [0, 9], "actor": 0, "address": 48, "raw_value": 1, "necessary": True},
                {"field": [0, 9], "actor": 1, "address": 48, "raw_value": 2, "necessary": True}],
            "candidate_requested_cost": 24545,
            "candidate_credit_after": 28703,
            "legacy_conflict": [[0, 9]],
            "legacy_relation_changes": [],
            "legacy_A_cell0_after": 2,
            "legacy_charged_cost": 24537,
            "legacy_credit_after": 28711,
            "status": "COMMIT",
        },
        "S_comp_12_onlyA": {
            "attempted_participating_count": 1,
            "committed_participating_count": 1,
            "composed_committed": [],
            "relation_changes": [[[0, 9], 2, 1]],
            "A_cell0_after": 1,
            "charged_cost": 24525,
            "credit_after": 28723,
            "status": "COMMIT",
        },
        "S_comp_12_onlyB": {
            "attempted_participating_count": 1,
            "committed_participating_count": 1,
            "composed_committed": [],
            "relation_changes": [],
            "A_cell0_after": 2,
            "charged_cost": 24528,
            "credit_after": 28720,
            "status": "COMMIT",
        },
        "S_nonmaterial_conflict_control": {
            "candidate_conflict": [[0, 4]],
            "candidate_rejected_noncomposable_conflict_count": 2,
            "rejected_noncomposable_conflict_count": 2,
            "nonmaterial_conflict": [[0, 4]],
            "nonternary_material_conflict": [],
            "attempted_participating_count": 0,
            "committed_participating_count": 0,
            "candidate_relation_changes": [],
            "candidate_composed_conflicts_attempted": [],
            "charged_cost": 17877,
            "credit_after": 35371,
            "legacy_conflict": [[0, 4]],
            "legacy_participating_count": 0,
            "legacy_charged_cost": 17877,
            "legacy_credit_after": 35371,
            "status": "COMMIT",
        },
        "S_successor_chain": {
            "step1": {
                "candidate_attempted_participating_count": 2,
                "candidate_committed_participating_count": 2,
                "candidate_composed_conflicts_committed": [
                    {"field": [0, 9], "values": [1, 2], "result": 0}],
                "candidate_relation_changes": [[[0, 9], 2, 0]],
                "candidate_A_cell0_after": 0,
                "candidate_A_R0_after": 2,
                "candidate_charged_cost": 31213,
                "candidate_credit_after": 22035,
                "legacy_conflict": [[0, 9]],
                "legacy_relation_changes": [],
                "legacy_A_cell0_after": 2,
                "legacy_charged_cost": 31205,
                "legacy_credit_after": 22043,
                "status": "COMMIT",
            },
            "step2": {
                "candidate_attempted_participating_count": 3,
                "candidate_committed_participating_count": 3,
                "candidate_composed_conflicts_committed": [
                    {"field": [0, 9], "values": [1, 2], "result": 0}],
                "candidate_relation_changes": [[[0, 4], 2, 0]],
                "candidate_A_R0_after": 0,
                "candidate_A_cell0_after": 0,
                "candidate_charged_cost": 31213,
                "candidate_credit_after": 22035,
                "legacy_relation_changes": [],
                "legacy_A_R0_after": 2,
                "legacy_A_cell0_after": 2,
                "legacy_charged_cost": 31205,
                "legacy_credit_after": 22043,
                "status": "COMMIT",
            },
        },
    }

    prereg = {
        "schema": "u1r-cb1-base-composition-prereg-v4",
        "candidate_id": clr.CANDIDATE_ID,
        "status": "CONSTRUCTED_NO_TRANSITION_EXECUTED_PENDING_D_AND_USER_AUTH",
        "candidate_source": {"path": "bases/U1-R/src/u1r/base_composition_v1.py",
                             "sha256": csha},
        "frozen_source_sha256": FROZEN,
        "fixed_rom_sha256": ROM,
        "law_spec": clr.law_spec(),
        "state_schema_rows_unchanged": True,
        "candidate_checkpoint_schema": "U1-R-G1-CB1/v4",
        "current_u1r_step_unchanged": True,
        "seeds": seeds,
        "static_predictions": preds,
        "audit_boundaries": {
            "AUD-210": "C is commutative/idempotent on distinct values but NOT associative ((1*1)*2=0 != 1*(1*2)=1); no regrouping/recursive claim.",
            "AUD-216": "HOLE=3 is absence, not Z3; any material conflict containing non-{0,1,2} is non-composable and rejects all writers of the key. Under frozen legal derive, singleton ALLOC HOLE writes are possible but distinct HOLE material conflicts are not constructed by current derive; defensive rule remains.",
            "AUD-217": "local novelty/necessary contributor is not global functional necessity; downstream READ/WRITE and old-F tests remain unverified.",
            "AUD-218": "onlyA/onlyB controls are matched from same base/history with a single four-trit window intervention; they are labeled engineering counterfactuals, not natural branches.",
            "AUD-219": "CREDIT_REJECT/Q_REJECT distinguish attempted_participating vs committed_participating and composed attempted vs committed; Q_REJECT retains attempts but commits nothing; CREDIT_REJECT charges base+fixed only.",
            "AUD-211": "C({0,2})=2 is conflict-change test; complementarity uses C({1,2})=0 with only-A=1 and only-B=2 controls; still must prove downstream processing effect.",
            "AUD-212": "Composition strictly limited to material fields M..BORN-1; nonmaterial conflict keeps frozen rejection and rejects whole conflicting relations.",
            "AUD-213": "Event separates participating relations, raw writes, composed attempts/committed, committed writes, raw realization and necessary contributors; no accepted=realized conflation.",
            "AUD-214": "Requested/charged/compare/composition and attempted vs committed are explicit; cost 4+2|V| per composed material field is abstract envelope, not D04 proof; reject charges base+fixed only.",
            "AUD-215": "Prereg adds complementarity/necessity, nonmaterial, no-conflict and cost controls; old-F preservation remains unverified and requires separate admission.",
            "AUD-222": "Associativity is not assumed necessary for history-rich machine accumulation; CB-1 remains a one-step hypothesis, no V-semilattice substitution or CB-2.",
            "AUD-223": "Idempotent set composition loses multiplicity/order/partial history from one committed value; no history accumulation claim; multi-cell/history evidence still required.",
        },
        "candidate_transition_calls_executed": 0,
        "natural_run_authorized": False,
        "boundary": (
            "CB-1 v2 is a versioned source-level base-composition hypothesis in "
            "the existing U1-R package. Only same-snapshot material-cell distinct "
            "values compose via Z3 sum; nonmaterial fields retain frozen conflict "
            "rejection; no field/opcode/new machine is added. Zero transitions "
            "executed; no D admission, old-F preservation, capability or natural run."
        ),
    }
    (out / "candidate_prereg.json").write_text(json.dumps(prereg, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"candidate_id": clr.CANDIDATE_ID, "candidate_sha256": csha,
                      "seed_ids": sorted(seeds),
                      "seed_digests": {k: v["candidate_world_digest"] for k, v in seeds.items()},
                      "candidate_transition_calls_executed": 0}, sort_keys=True, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: construct_candidate.py OUTDIR")
    main(sys.argv[1])
