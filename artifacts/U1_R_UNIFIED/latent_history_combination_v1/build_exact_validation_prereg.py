#!/usr/bin/env python3
"""Build exact, zero-transition CLR-1 finite validation preregistration.

Constructs fixed legal CLR1World seeds, verifies their legality and checkpoint
roundtrip, and writes exact_validation_prereg.json.  It never calls
step_latent/advance_latent/u1r.step/prepare/derive or executes transitions.
All expectations are static predictions; actual execution remains gated by
independent D admission and explicit user authorization.
"""
if not __debug__:
    raise RuntimeError("acceptance requires enabled assertions; do not use -O")
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
SRC = ROOT / "bases/U1-R/src/u1r"
CANDIDATE = SRC / "combination_v1.py"
FROZEN_SOURCE = {
    "__init__.py": "c359377aab7371acfc99ce37dd5cdca28d90ddfbf7d38600a543c7679633b686",
    "state.py": "aa20dec2b941997ad3fd67b4aa14b88fe9a32c3e08f2a459c3900dd8a221e1c9",
    "physics.py": "2814b5ae1523ec64feb053beef6c67d6b6bf9040f8ecdeda04dab9e5d999c1ca",
    "relations.py": "431f3f6e51f93496fbaab65633b286a5345ba695ee580feb408c70097df24eeb",
    "resources.py": "64ea91b41d8c6b044f673a1301c47c1e373817f52363d9bd6e211f550929ce59",
    "transition.py": "fde052e5802c4b6ae91d1b385fe8557b4ab693182412fafac5348d9cd0f28a05",
    "observe.py": "ff3adbdb87454ca6c39cc388e3f7b37060b46d4fd0b736d73531a17118d377f4",
}
FILTER = [2, 1, 0, 0]
READ_WORD = [0, 1, 0, 0]
WRITE_WORD = [0, 2, 0, 1]


def check_sources():
    for name, expected in FROZEN_SOURCE.items():
        actual = hashlib.sha256((SRC / name).read_bytes()).hexdigest()
        if actual != expected:
            raise SystemExit(("frozen source mismatch", name, actual))
    return hashlib.sha256(CANDIDATE.read_bytes()).hexdigest()


def active_row(st, p0=0, r0=0, window48=WRITE_WORD, window60=None):
    row = [0] * 102
    row[st.E] = 1
    row[st.S] = 2
    row[st.P0] = p0
    row[st.P1] = 0
    row[st.R0] = r0
    row[st.R1] = 0
    row[st.PARENT] = 0
    row[st.CHILD] = 0
    row[st.FAULT] = 0
    row[st.BORN] = 0
    cells = [0] * 48
    for base in range(48, 92, 4):
        cells.extend(FILTER)
    cells[48 + 0:48 + 4] = window48
    if window60 is not None:
        cells[60:64] = window60
    for i, value in enumerate(cells):
        row[st.M + i] = value
    return tuple(row)


def live_u10_row(epoch):
    return tuple([epoch, 2, 0, 0, 0, 0, 0, 0, 0] + [0] * 92 + [0])


def make_seed(st, clr, seed_id, rows, history_rows, profile="compat",
              token_seq=None):
    if token_seq is None:
        token_seq = (st.ABSENT, st.ABSENT, st.ABSENT)
    rows = tuple(tuple(r) for r in rows)
    history_rows = tuple(tuple(r) for r in history_rows)
    if not st.legal(rows, 0):
        raise AssertionError((seed_id, "base rows illegal"))
    if not st.legal(history_rows, 0):
        raise AssertionError((seed_id, "history rows illegal"))
    base = st.World(profile, rows, 0, tuple(token_seq), 0, 0)
    hw = st.HistoryWorld(base, history_rows)
    cw = clr.CLR1World(hw)
    if clr.restore_clr1(clr.checkpoint_clr1(cw)) != cw:
        raise AssertionError((seed_id, "candidate checkpoint mismatch"))
    return {
        "seed_id": seed_id,
        "profile": profile,
        "tick": 0,
        "tape": list(token_seq),
        "cursor": 0,
        "credit": 0,
        "rows": [list(r) for r in rows],
        "history_rows": [list(r) for r in history_rows],
        "legacy_historyworld_digest": hw.digest(),
        "candidate_world_digest": cw.digest(),
        "candidate_checkpoint_roundtrip": True,
    }


def main(outdir):
    out = pathlib.Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    candidate_sha = check_sources()
    sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
    from u1r import state as st
    from u1r import combination_v1 as clr

    free_rows = (st.free(0), st.free(0), st.free(0))
    seeds = {}
    seeds["S_free"] = make_seed(st, clr, "S_free", free_rows, free_rows)

    r = (st.free(0), active_row(st, p0=0, r0=0, window48=FILTER), st.free(0))
    h = [list(x) for x in r]
    h[1][st.M + 0] = 1
    seeds["S_latent_filler"] = make_seed(st, clr, "S_latent_filler", r, h)

    r = (st.free(0), active_row(st, p0=0, r0=0, window48=READ_WORD), st.free(0))
    h = [list(x) for x in r]
    h[1][st.M + 0] = 1
    seeds["S_same_value_read"] = make_seed(st, clr, "S_same_value_read", r, h)

    r = (st.free(0), active_row(st, p0=0, r0=2, window48=WRITE_WORD), st.free(0))
    h = [list(x) for x in r]
    h[1][st.P0] = 1
    seeds["S_write_regen"] = make_seed(st, clr, "S_write_regen", r, h)

    r = (st.free(0), active_row(st, p0=60, r0=2, window48=WRITE_WORD,
                                window60=[0, 0, 0, 0]), st.free(0))
    h = [list(x) for x in r]
    h[1][st.P0] = 61
    h[1][st.M + 0] = 1
    seeds["S_delayed_load_probe"] = make_seed(
        st, clr, "S_delayed_load_probe", r, h)

    rows = (live_u10_row(1), live_u10_row(2), live_u10_row(3))
    seeds["S_u10_69offer"] = make_seed(
        st, clr, "S_u10_69offer", rows, rows, profile="unified",
        token_seq=(0,))

    prereg = {
        "schema": "u1r-clr1-exact-validation-prereg-v1",
        "candidate_id": clr.CANDIDATE_ID,
        "status": "EXACT_SEEDS_FIXED_NO_TRANSITION_EXECUTED_PENDING_D_AND_USER_AUTH",
        "candidate_source_sha256": candidate_sha,
        "frozen_source_sha256": FROZEN_SOURCE,
        "transition_calls_executed": 0,
        "execution_authorized": False,
        "audit_conditions": {
            "AUD-161": (
                "Do not lower initial credit or patch GRANT to force rejection: "
                "candidate checks requested_cost > fixed GRANT. The exact U10 "
                "69-offer legal boundary seed S_u10_69offer is used unchanged; "
                "static cost prediction is requested=47291 <= 53248, so it is "
                "expected COMMIT (not CREDIT_REJECT). Rejection-path execution is "
                "not claimed from this seed; no test-only GRANT/override."
            ),
            "AUD-162": (
                "Compare old K/Y/D functionality separately from the declared "
                "+276 cost change. Do not require cost fields to be identical; "
                "real old capability loss caused by resource rejection is still "
                "counted and must be reported separately."
            ),
            "AUD-163": (
                "A same-value write/no-op still changes complete HistoryWorld H; "
                "record H before/after and latent_cleared/accepted_noop_write_keys; "
                "do not equate base relation_changes==[] with no full-state change."
            ),
            "AUD-164": (
                "Do not compare advance_latent event sequence (it emits no event) "
                "to step_latent events. Compare post-state/credit/checkpoint of "
                "observed vs unobserved paths; separately compare event sequences "
                "of restored-continuation observed path against uninterrupted."
            ),
            "AUD-165": (
                "Delayed activation/new accepted relation is not itself capability "
                "success. A positive production-contribution claim requires a "
                "fixed downstream base-state/production output diff from legacy "
                "under the same seed/input, then further participation in later "
                "processing; latent-count or accepted-kind diff alone is NEGATIVE."
            ),
        },
        "seeds": seeds,
        "tests": [
            {
                "id": "T1_latent_retention_without_consumer",
                "seed": "S_latent_filler",
                "arms": [
                    {"arm": "candidate", "entry": "step_latent", "steps": 1},
                    {"arm": "legacy", "entry": "u1r.step", "steps": 1},
                ],
                "static_prediction": {
                    "offered": [],
                    "accepted_kinds": [],
                    "base_relation_changes": [],
                    "candidate_latent_retained_contains": [[1, 9]],
                    "candidate_latent_cleared": [],
                    "legacy_history_cell0": 0,
                    "candidate_history_cell0": 1,
                    "candidate_requested_cost": 18136,
                    "candidate_charged_cost": 18136,
                    "candidate_credit_after": 35112,
                    "legacy_charged_cost": 17860,
                    "legacy_credit_after": 35388,
                    "status": "COMMIT",
                },
                "purpose": "Retention without relation/functional success; baseline boundary",
            },
            {
                "id": "T2_difference_boundary",
                "seed": "S_latent_filler",
                "arms": [
                    {"arm": "candidate", "entry": "step_latent", "steps": 1},
                    {"arm": "legacy", "entry": "u1r.step", "steps": 1},
                ],
                "purpose": (
                    "Record H/X delta boundaries: retention is only while H!=X "
                    "and stable; if a fixed step later gives X==H, delta must vanish "
                    "without consumption. No cancellation step is claimed by this "
                    "one-step seed; report boundary rather than claiming forever-retention."
                ),
            },
            {
                "id": "T3_same_value_read_clear",
                "seed": "S_same_value_read",
                "arms": [
                    {"arm": "candidate", "entry": "step_latent", "steps": 1},
                    {"arm": "legacy", "entry": "u1r.step", "steps": 1},
                ],
                "static_prediction": {
                    "offered_addresses_kinds": [[48, "READ"]],
                    "accepted_kinds": ["READ"],
                    "accepted_write_keys": [[1, 4]],
                    "accepted_noop_write_keys": [[1, 4]],
                    "base_relation_changes": [],
                    "candidate_latent_cleared_contains": [[1, 9]],
                    "candidate_history_cell0": 0,
                    "legacy_history_cell0": 0,
                    "candidate_requested_cost": 18145,
                    "candidate_charged_cost": 18145,
                    "candidate_credit_after": 35103,
                    "legacy_charged_cost": 17869,
                    "legacy_credit_after": 35379,
                    "status": "COMMIT",
                },
                "purpose": "Read-clear and no-op write are recorded; full H change is not ignored",
            },
            {
                "id": "T4_material_regeneration",
                "seed": "S_write_regen",
                "arms": [
                    {"arm": "candidate", "entry": "step_latent", "steps": 2},
                    {"arm": "legacy", "entry": "u1r.step", "steps": 2},
                ],
                "static_step1_prediction": {
                    "accepted_kinds": ["WRITE"],
                    "base_relation_changes": [[[1, 9], 0, 2]],
                    "candidate_charged_cost": 18145,
                    "candidate_credit_after": 35103,
                    "status": "COMMIT",
                },
                "step2_acceptance_condition": (
                    "Record actual physical X after INPUT/AGE/GATE. A cell0 delta "
                    "(H'=0 vs X=2) exists at step2 checkpoint only if next physical "
                    "preparation preserves cell0=2; if gate/input/lifecycle overwrites "
                    "it, absence of delta is expected. P3 is conditional, not assumed."
                ),
            },
            {
                "id": "T5_delayed_program_load_probe",
                "seed": "S_delayed_load_probe",
                "arms": [
                    {"arm": "candidate", "entry": "step_latent", "steps": 2},
                    {"arm": "legacy", "entry": "u1r.step", "steps": 2},
                ],
                "purpose": (
                    "Fixed two-step program-word change probe: step1 WRITE changes "
                    "window60 into LOAD; step2 compare full accepted/writes/base "
                    "output. Any difference alone is not capability; must pass T1 "
                    "production-contribution criterion."
                ),
            },
            {
                "id": "T6_u10_resource_boundary",
                "seed": "S_u10_69offer",
                "arms": [
                    {"arm": "candidate", "entry": "step_latent", "steps": 1},
                    {"arm": "legacy", "entry": "u1r.step", "steps": 1},
                ],
                "static_prediction": {
                    "offered_count": 69,
                    "base_cost": 45920,
                    "compare_cost": 483,
                    "candidate_requested_cost": 47291,
                    "candidate_charged_cost": 47291,
                    "candidate_credit_after": 5957,
                    "legacy_charged_cost": 47015,
                    "legacy_credit_after": 6233,
                    "candidate_status": "COMMIT",
                    "legacy_status": "COMMIT",
                    "accepted_kinds": [],
                    "base_relation_changes": [],
                },
                "purpose": (
                    "Fixed U10 69-offer legal boundary; checks initial-credit "
                    "irrelevance and requested/charged ledger. Under CLR-1 the "
                    "+276 charge stays below fixed GRANT; CREDIT_REJECT is not "
                    "exercised by this seed and no GRANT override is allowed."
                ),
            },
            {
                "id": "T7_observation_and_recovery",
                "seed": "S_write_regen",
                "arms": [
                    {"arm": "candidate_observed", "entry": "step_latent", "steps": 2},
                    {"arm": "candidate_unobserved", "entry": "advance_latent", "steps": 2},
                    {"arm": "restored_observed", "entry": "step_latent",
                     "restore_from_candidate_checkpoint_at_tick0": True, "steps": 2},
                ],
                "acceptance": (
                    "Observed and unobserved paths must have identical complete "
                    "CLR1World post-state/digests and credit; do NOT compare event "
                    "lists. Restored observed path must produce identical events "
                    "and states to uninterrupted observed path step-by-step."
                ),
            },
            {
                "id": "T8_old_F_retention",
                "external_fixed_tests": [
                    "frozen verify_single_engine.py",
                    "fixed Q-GAP13-2a 1040 states x 12 probes old K/Y/D domain",
                ],
                "acceptance": (
                    "Report old effective processing K/Y/D preservation separately "
                    "from the declared +276 cost change. Functional losses caused by "
                    "resource boundaries must be listed separately; no overall cost "
                    "identity requirement and no pass claim before actual run."
                ),
            },
        ],
        "transition_budget": {
            "candidate_legacy_new_calls": {
                "T1": 2, "T2": 2, "T3": 2, "T4": 4, "T5": 4, "T6": 2,
                "T7_observed": 2, "T7_unobserved": 2, "T7_restored": 2,
                "total": 22,
            },
            "old_F_existing_suite": "separate fixed regression run after D; no GRANT change",
            "once_only": True,
            "no_rerun_or_threshold_adjustment": True,
        },
        "global_stop_conditions": [
            "Any source/seed SHA or checkpoint mismatch",
            "Any illegal successor or cross-entry type acceptance",
            "Any static_prediction mismatch for fields explicitly predicted",
            "Any old-F functional loss not separately reported",
            "Any attempt to claim success from latency count, accepted-only diff, or unexecuted static reasoning",
            "Any unapproved transition, budget increase, rerun, or GRANT override",
        ],
        "boundary": (
            "Exact seeds and finite protocol fixed; zero transitions executed. "
            "Execution requires independent D admission artifact binding this "
            "prereg SHA plus explicit user authorization."
        ),
    }
    target = out / "exact_validation_prereg.json"
    target.write_text(json.dumps(prereg, sort_keys=True, indent=2) + "\n")
    print(json.dumps({
        "schema": prereg["schema"],
        "candidate_source_sha256": candidate_sha,
        "seed_ids": sorted(seeds),
        "seed_candidate_digests": {
            k: v["candidate_world_digest"] for k, v in sorted(seeds.items())},
        "transition_calls_executed": 0,
        "exact_validation_prereg_sha256": hashlib.sha256(
            target.read_bytes()).hexdigest(),
    }, sort_keys=True, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: build_exact_validation_prereg.py OUTDIR")
    main(sys.argv[1])
