#!/usr/bin/env python3
"""Build exact, zero-transition CLR-1 finite validation preregistration v2.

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
FIXED_ROM = {
    "artifacts/D09_I08_ORIGIN144/unified/candidate/D04_MICROPROGRAM_CONTRACT.json":
        "10c07c4bf98bc32165f97db5b9d0e94d84ef0ee5fcda4a402f4812da34a12d4d",
    "design/D04_SHA48_MICROPROGRAM.json":
        "bb536f149291990824f22defcac6333af5b151636073141d8ef1e3155037b27f",
}
FILTER = [2, 1, 0, 0]
READ_WORD = [0, 1, 0, 0]
WRITE_WORD = [0, 2, 0, 1]
WRITE_CHILD_WORD = [0, 2, 0, 2]
CANCEL_PATTERN = [
    0, 0, 0, 0, 2, 2, 2, 0, 2, 2, 0, 0, 1, 0, 2, 2,
    2, 2, 0, 0, 2, 0, 2, 0, 1, 2, 0, 0, 2, 0, 2, 0,
    2, 2, 0, 0, 2, 0, 2, 0, 0, 2, 2, 0, 2, 2, 1, 1,
]


def check_sources():
    for name, expected in FROZEN_SOURCE.items():
        actual = hashlib.sha256((SRC / name).read_bytes()).hexdigest()
        if actual != expected:
            raise SystemExit(("frozen source mismatch", name, actual))
    for rel, expected in FIXED_ROM.items():
        actual = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        if actual != expected:
            raise SystemExit(("fixed ROM mismatch", rel, actual))
    return hashlib.sha256(CANDIDATE.read_bytes()).hexdigest()


def active_row(st, p0=0, r0=0, window48=WRITE_WORD, window60=None,
               content=None, born=0, child=0):
    row = [0] * 102
    row[st.E] = 1
    row[st.S] = 2
    row[st.P0] = p0
    row[st.P1] = 0
    row[st.R0] = r0
    row[st.R1] = 0
    row[st.PARENT] = 0
    row[st.CHILD] = child
    row[st.FAULT] = 0
    row[st.BORN] = born
    cells = list(content) if content is not None else [0] * 48
    for base in range(48, 92, 4):
        cells.extend(FILTER)
    cells[48:52] = window48
    if window60 is not None:
        cells[60:64] = window60
    for i, value in enumerate(cells):
        row[st.M + i] = value
    return tuple(row)


def live_u10_row(epoch):
    return tuple([epoch, 2, 0, 0, 0, 0, 0, 0, 0] + [0] * 92 + [0])


def make_seed(st, clr, seed_id, rows, history_rows, profile="compat",
              token_seq=None, tick=0):
    if token_seq is None:
        token_seq = (st.ABSENT, st.ABSENT, st.ABSENT)
    rows = tuple(tuple(r) for r in rows)
    history_rows = tuple(tuple(r) for r in history_rows)
    if not st.legal(rows, tick):
        raise AssertionError((seed_id, "base rows illegal"))
    if not st.legal(history_rows, tick):
        raise AssertionError((seed_id, "history rows illegal"))
    base = st.World(profile, rows, tick, tuple(token_seq), 0, 0)
    hw = st.HistoryWorld(base, history_rows)
    cw = clr.CLR1World(hw)
    if clr.restore_clr1(clr.checkpoint_clr1(cw)) != cw:
        raise AssertionError((seed_id, "candidate checkpoint mismatch"))
    return {
        "seed_id": seed_id,
        "profile": profile,
        "tick": tick,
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

    r = (st.free(0), active_row(st, p0=1, r0=2, window48=WRITE_WORD,
                                content=CANCEL_PATTERN), st.free(0))
    h = [list(x) for x in r]
    h[1][st.P0] = 2
    h[1][st.M + 0] = 1
    seeds["S_cancel_probe"] = make_seed(st, clr, "S_cancel_probe", r, h)

    r = (active_row(st, p0=0, r0=2, window48=WRITE_WORD, born=1),
         active_row(st, p0=0, r0=1, window48=WRITE_CHILD_WORD, born=0,
                    child=st.handle(0, 1)),
         st.free(0))
    h = [list(x) for x in r]
    h[0][st.M + 0] = 1
    seeds["S_isolated_latent_write"] = make_seed(
        st, clr, "S_isolated_latent_write", r, h, tick=39999)

    rows = (live_u10_row(1), live_u10_row(2), live_u10_row(3))
    seeds["S_u10_69offer"] = make_seed(
        st, clr, "S_u10_69offer", rows, rows, profile="unified",
        token_seq=(0,))

    static_tests = [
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
                "candidate_latent_retained": [[1, 9]],
                "legacy_history_cell0": 0,
                "candidate_history_cell0": 1,
                "candidate_charged_cost": 18136,
                "candidate_credit_after": 35112,
                "legacy_charged_cost": 17860,
                "legacy_credit_after": 35388,
                "status": "COMMIT",
            },
            "purpose": "Retention with no consumer; not capability success.",
        },
        {
            "id": "T2_difference_cancellation",
            "seed": "S_cancel_probe",
            "arms": [
                {"arm": "candidate", "entry": "step_latent", "steps": 2},
                {"arm": "legacy", "entry": "u1r.step", "steps": 2},
            ],
            "static_prediction": {
                "step1": {
                    "offered_count": 1,
                    "accepted_kinds": ["WRITE"],
                    "base_relation_changes": [[[1, 10], 0, 2]],
                    "candidate_history_after_cell0": 1,
                    "legacy_history_after_cell0": 0,
                    "candidate_charged_cost": 18145,
                    "candidate_credit_after": 35103,
                    "legacy_charged_cost": 17869,
                    "legacy_credit_after": 35379,
                    "status": "COMMIT",
                },
                "step2": {
                    "gate": [[1, 0, 0, 1]],
                    "candidate_history_before_cell0": 1,
                    "candidate_history_after_cell0": 1,
                    "legacy_history_before_cell0": 0,
                    "legacy_history_after_cell0": 1,
                    "candidate_delta_contains_cell0": False,
                    "legacy_delta_contains_cell0": True,
                    "accepted_kinds_both": ["WRITE"],
                    "base_relation_changes_both": [],
                    "candidate_charged_cost": 18145,
                    "candidate_credit_after": 35103,
                    "legacy_charged_cost": 17869,
                    "legacy_credit_after": 35379,
                    "status": "COMMIT",
                },
                "note": "AUD-172 time fields explicit: legacy history_before.cell0=0, delta includes cell0, history_after.cell0=1 (history becomes current physical snapshot X even though delta was not read-cleared). Candidate history_before=after=1 and delta cell0 absent. Base relation_changes=[] for both; gate wrote cell0=1.",
            },
        },
        {
            "id": "T3_same_value_read_clear",
            "seed": "S_same_value_read",
            "arms": [
                {"arm": "candidate", "entry": "step_latent", "steps": 1},
                {"arm": "legacy", "entry": "u1r.step", "steps": 1},
            ],
            "static_prediction": {
                "offered_pairs": [[48, "READ"]],
                "accepted_kinds": ["READ"],
                "accepted_write_keys": [[1, 4]],
                "accepted_noop_write_keys": [[1, 4]],
                "base_relation_changes": [],
                "candidate_latent_cleared": [[1, 9]],
                "candidate_history_after_cell0": 0,
                "legacy_history_after_cell0": 0,
                "candidate_charged_cost": 18145,
                "candidate_credit_after": 35103,
                "legacy_charged_cost": 17869,
                "legacy_credit_after": 35379,
                "status": "COMMIT",
            },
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
            "step2_condition": "Cell0 delta at step2 exists only if next physical INPUT/AGE/GATE preserves X cell0=2 vs H'=0; record actual override case; never assume P3 unconditional.",
        },
        {
            "id": "T5_isolated_clr1_contribution",
            "seed": "S_isolated_latent_write",
            "arms": [
                {"arm": "candidate", "entry": "step_latent", "steps": 2},
                {"arm": "legacy", "entry": "u1r.step", "steps": 2},
            ],
            "static_prediction": {
                "step1": {
                    "offered_pairs": [[0, 48, "WRITE"], [1, 48, "WRITE"]],
                    "accepted_kinds": [],
                    "conflict": [[0, 9]],
                    "base_relation_changes": [],
                    "candidate_history_A_cell0": 1,
                    "legacy_history_A_cell0": 0,
                    "candidate_charged_cost": 24813,
                    "candidate_credit_after": 28435,
                    "legacy_charged_cost": 24537,
                    "legacy_credit_after": 28711,
                    "status": "COMMIT",
                },
                "step2": {
                    "age_releases": [1],
                    "offered_pairs": [[0, 48, "WRITE"]],
                    "candidate_delta_contains_A_cell0": True,
                    "legacy_delta_contains_A_cell0": False,
                    "candidate_accepted_kinds": ["WRITE"],
                    "legacy_accepted_kinds": [],
                    "candidate_base_relation_changes": [[[0, 9], 0, 2]],
                    "legacy_base_relation_changes": [],
                    "candidate_charged_cost": 24801,
                    "candidate_credit_after": 28447,
                    "legacy_charged_cost": 24525,
                    "legacy_credit_after": 28723,
                    "status": "COMMIT",
                },
                "isolation": "A program word/P0/R0/control unchanged; B release changes only B fields not read by A; only candidate latent A cell0 is in A read set.",
            },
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
                "candidate_charged_cost": 47291,
                "candidate_credit_after": 5957,
                "legacy_charged_cost": 47015,
                "legacy_credit_after": 6233,
                "candidate_status": "COMMIT",
                "legacy_status": "COMMIT",
                "accepted_kinds": [],
                "base_relation_changes": [],
            },
        },
        {
            "id": "T7_observation_and_dynamic_recovery",
            "seed": "S_isolated_latent_write",
            "arms": [
                {"arm": "candidate_observed_reference", "reference_test": "T5_candidate_steps2"},
                {"arm": "candidate_unobserved", "entry": "advance_latent", "steps": 2},
                {"arm": "restored_after_latent_formed", "entry": "step_latent",
                 "restore_checkpoint": "T5 candidate state after step1 (tick40000, latent A cell0=1)",
                 "steps": 1},
            ],
            "acceptance": [
                "unobserved per-step complete CLR1World state/digest and credit equal observed reference at steps1,2",
                "restored state roundtrip exact and post-restore step2 observed event+state equal uninterrupted T5 candidate step2",
                "do not compare unobserved event list with observed events",
            ],
        },
        {
            "id": "T8_old_F_retention",
            "executor": "artifacts/U1_R_UNIFIED/latent_history_combination_v1/t8_old_f_runner.py",
            "domain": "Q-GAP13-2a fixed 1040 unique states x 12 fixed probes; G1/formation law labels preserved",
            "budget": {
                "archive_state_reconstruction_transitions": 920,
                "probe_pairs": 12480,
                "candidate_calls": 12480,
                "legacy_calls": 12480,
                "total_calls": 25880,
                "once_only": True,
            },
            "acceptance": "report K_old/Y_old/D_old differences and declared +276 cost separately; no cost equality requirement; any old functional loss blocks acceptance and is listed.",
            "frozen_verify_single_engine": "existing frozen suite runs separately after D; old entry does not import candidate; no pre-claimed pass.",
        },
    ]

    prereg = {
        "schema": "u1r-clr1-exact-validation-prereg-v3",
        "candidate_id": clr.CANDIDATE_ID,
        "status": "EXACT_SEEDS_V3_FIXED_NO_TRANSITION_EXECUTED_PENDING_SEPARATE_D_AND_USER_AUTH",
        "candidate_source_sha256": candidate_sha,
        "frozen_source_sha256": FROZEN_SOURCE,
        "fixed_rom_sha256": FIXED_ROM,
        "transition_calls_executed": 0,
        "execution_authorized": False,
        "audit_conditions": {
            "AUD-161": "No low-credit or GRANT override; U10 69-offer legal seed fixed; CLR1 requested=47291<=53248 => COMMIT; rejection path not exercised/claimed.",
            "AUD-162": "Separate old K/Y/D functionality from declared +276 cost; resource-induced old loss still counted.",
            "AUD-163": "Same-value write changes complete H; record H, latent_cleared, accepted_noop_write_keys.",
            "AUD-164": "Compare observed/unobserved complete post-state+credit; restored observed events separately.",
            "AUD-165": "Latent/accepted-only diff not success; require legacy-impossible downstream production/participation.",
            "AUD-166": "T5 uses S_isolated_latent_write: tick1 conflict rejects both writes leaving latent A cell0 only in CLR-1; tick2 B TTL release changes non-read B fields and removes conflict; unchanged A WRITE is activated only by retained A cell0 in candidate; legacy accepts nothing.",
            "AUD-167": "Duplicate T1/T2 runs removed: T1 one-step retention; T2 separate two-step cancellation seed.",
            "AUD-168": "T2 uses fixed S_cancel_probe static SHA48 pattern: tick1 gate no-write + WRITE cell1=2; tick2 gate writes cell0=1 matching retained H in candidate -> cell0 delta disappears without read-clear; legacy delta cell0 persists.",
            "AUD-169": "T7 restores candidate checkpoint at post-T5-step1 where latent A cell0 is actually retained, continues one step, compares event/state to uninterrupted T5 step2.",
            "AUD-170": "T8 fixed executor and budget: 920 archive-state replay + 1040x12x2=24960 probe transitions = 25880; separate cost/functional reporting.",
            "AUD-171": "Fixed ROM SHA256 values directly included and verified in prereg.",
            "AUD-172": "T2 time fields explicit: legacy history_before=0, delta contains cell0, history_after=1; candidate before=after=1 and delta lacks cell0.",
            "AUD-173": "T5 confirms limited delayed latent retention causing a new accepted write; it does not prove downstream reuse, mechanism retention, recombination or recursive accumulation.",
            "AUD-174": "T8 reports G1-public and formation-asset comparisons separately; formation_trial includes permit/128 reserve, so differences there are not attributed solely to CLR-1.",
            "AUD-175": "T8 reports complete difference counters separately from saved examples.",
            "AUD-176": "T8 stops on any exception and writes partial failure evidence; no continue-on-error.",
            "AUD-177": "T8 runner directly verifies both fixed ROM SHA256 before transitions.",
            "AUD-178": "One-shot execution and authorization authenticity remain external trust/commit boundaries; not cryptographically proven by CLI files.",
        },
        "scientific_scope": "T5 positive only establishes finite delayed latent retention activates an otherwise ineligible WRITE and changes base material; no mechanism reuse/recombination/recursive accumulation claim (AUD-173).",
        "independent_admission_units": {
            "small_validation_21": {
                "tests": ["T1", "T2", "T3", "T4", "T5", "T6", "T7"],
                "new_candidate_legacy_calls": 21,
                "eligible_for_independent_D_admission": True,
                "T8_does_not_block": True,
            },
            "T8_old_f_25880": {
                "test": "T8",
                "calls": 25880,
                "bytes_executor": "artifacts/U1_R_UNIFIED/latent_history_combination_v1/t8_old_f_runner.py",
                "requires_separate_independent_D": True,
                "formation_comparison_boundary": "formation states compare against formation_trial law (includes permit/128 reserve), must be reported separately from G1-public comparison and not used alone for CLR-1 causality",
            },
        },
        "seeds": seeds,
        "tests": static_tests,
        "transition_budget": {
            "T1": 2,
            "T2_cancel_two_steps": 4,
            "T3": 2,
            "T4": 4,
            "T5_isolated_two_steps": 4,
            "T6": 2,
            "T7_unobserved_two_steps": 2,
            "T7_restore_after_step1_one_step": 1,
            "new_candidate_legacy_calls_total": 21,
            "T8_total_calls_separate": 25880,
            "once_only": True,
            "no_rerun_or_threshold_adjustment": True,
        },
        "global_stop_conditions": [
            "Any source/ROM/seed SHA or checkpoint mismatch",
            "Any illegal successor or cross-entry type acceptance",
            "Any static_prediction mismatch",
            "Any old-F functional loss not separately reported",
            "Any claim from latent count, accepted-only diff, or unexecuted static reasoning",
            "Any unapproved transition, budget increase, rerun, or GRANT override",
        ],
        "boundary": (
            "Exact v2 seeds/controls/budget and cancellation/isolated contribution "
            "fixtures fixed; zero transitions executed. Execution requires independent "
            "D admission binding this prereg SHA and explicit user authorization."
        ),
    }
    target = out / "exact_validation_prereg.json"
    target.write_text(json.dumps(prereg, sort_keys=True, indent=2) + "\n")
    print(json.dumps({
        "schema": prereg["schema"],
        "candidate_source_sha256": candidate_sha,
        "fixed_rom_sha256": FIXED_ROM,
        "seed_ids": sorted(seeds),
        "seed_candidate_digests": {
            k: v["candidate_world_digest"] for k, v in sorted(seeds.items())},
        "transition_calls_executed": 0,
        "new_candidate_legacy_calls_total": 21,
        "T8_total_calls_separate": 25880,
        "exact_validation_prereg_sha256": hashlib.sha256(
            target.read_bytes()).hexdigest(),
    }, sort_keys=True, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: build_exact_validation_prereg.py OUTDIR")
    main(sys.argv[1])
