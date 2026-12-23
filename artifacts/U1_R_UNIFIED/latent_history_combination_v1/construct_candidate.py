#!/usr/bin/env python3
"""Zero-transition construction/preregistration for U1R-CLR-1 candidate.

This script verifies frozen source pins, imports the versioned candidate law
module (which performs no action at import), constructs two complete legal
U1-R HistoryWorld seeds using the unchanged state schema, and checks
checkpoint restore.  It never calls step_latent/advance_latent, u1r.step,
prepare, derive or any transition function.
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
FROZEN_ROM = {
    "artifacts/D09_I08_ORIGIN144/unified/candidate/D04_MICROPROGRAM_CONTRACT.json":
        "10c07c4bf98bc32165f97db5b9d0e94d84ef0ee5fcda4a402f4812da34a12d4d",
    "design/D04_SHA48_MICROPROGRAM.json":
        "bb536f149291990824f22defcac6333af5b151636073141d8ef1e3155037b27f",
}
EXPECTED_CORE_IMPORTS = (
    "state.py", "physics.py", "relations.py", "resources.py",
    "transition.py", "observe.py", "__init__.py",
)


def verify_frozen_identity():
    got = {}
    for name, expected in FROZEN_SOURCE.items():
        actual = hashlib.sha256((SRC / name).read_bytes()).hexdigest()
        if actual != expected:
            raise SystemExit(("frozen U1-R source SHA mismatch", name, actual))
        got[name] = actual
    for rel, expected in FROZEN_ROM.items():
        actual = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        if actual != expected:
            raise SystemExit(("fixed ROM SHA mismatch", rel, actual))
        got[rel] = actual
    return got


def main(outdir):
    out = pathlib.Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    frozen_hashes = verify_frozen_identity()
    candidate_sha = hashlib.sha256(CANDIDATE.read_bytes()).hexdigest()

    sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
    from u1r import state as st
    from u1r import combination_v1 as clr

    if clr.CANDIDATE_ID != "U1-R-CLR-1":
        raise AssertionError("unexpected candidate id")
    if clr.LATENT_RETENTION_COST != 276:
        raise AssertionError("unexpected latent retention cost")
    spec = clr.law_spec()
    if spec["new_fields"] != [] or spec["new_opcodes"] != []:
        raise AssertionError("candidate must not add fields/opcodes")
    if spec["checkpoint_state_rows_unchanged"] is not True:
        raise AssertionError("candidate must preserve state row schema")
    if spec["checkpoint_schema"] != "U1-R-G1-CLR1/v1":
        raise AssertionError("candidate checkpoint schema version missing")
    if spec["current_u1r_step_changed"] is not False:
        raise AssertionError("candidate must not replace current step")

    tape = (st.ABSENT, st.ABSENT, st.ABSENT)

    # Seed A: all slots free, empty latent history baseline.
    free_rows = (st.free(0), st.free(0), st.free(0))
    if not st.legal(free_rows, 0):
        raise AssertionError("free seed illegal")
    free_base = st.World("compat", free_rows, 0, tape, 0, 0)
    free_hw = st.HistoryWorld(free_base, free_rows)
    assert clr.restore_clr1(clr.checkpoint_clr1(free_hw)) == free_hw
    assert clr.checkpoint_clr1(free_hw) != free_hw.checkpoint()

    # Seed B: one legal active slot (E=1,S=2), all 92 cells zero, with one
    # latent material difference in history (cell0: base0 vs history1).
    active = [0] * 102
    active[st.E] = 1
    active[st.S] = 2
    active[st.P0] = 0
    active[st.P1] = 0
    active[st.R0] = 0
    active[st.R1] = 0
    active[st.PARENT] = 0
    active[st.CHILD] = 0
    active[st.FAULT] = 0
    active[st.BORN] = 0
    for i in range(92):
        active[st.M + i] = 0
    active_rows = (st.free(0), tuple(active), st.free(0))
    latent_rows = [list(r) for r in active_rows]
    latent_rows[1][st.M] = 1  # history cell0=1, base cell0=0
    latent_history = tuple(tuple(r) for r in latent_rows)
    if not st.legal(active_rows, 0):
        raise AssertionError("active seed illegal")
    if not st.legal(latent_history, 0):
        raise AssertionError("latent history seed illegal")
    active_base = st.World("compat", active_rows, 0, tape, 0, 0)
    active_hw = st.HistoryWorld(active_base, latent_history)
    assert clr.restore_clr1(clr.checkpoint_clr1(active_hw)) == active_hw
    assert clr.checkpoint_clr1(active_hw) != active_hw.checkpoint()

    prereg = {
        "schema": "u1r-clr1-candidate-prereg-v1",
        "candidate_id": clr.CANDIDATE_ID,
        "status": "CONSTRUCTED_NO_TRANSITION_EXECUTED_PENDING_INDEPENDENT_D_AND_USER_AUTH",
        "frozen_source_sha256": frozen_hashes,
        "candidate_source": {
            "path": "bases/U1-R/src/u1r/combination_v1.py",
            "sha256": candidate_sha,
        },
        "law_spec": spec,
        "state_schema_unchanged": True,
        "candidate_checkpoint_schema": "U1-R-G1-CLR1/v1",
        "legacy_checkpoint_schema": "U1-R-G1/v1",
        "current_u1r_step_unchanged": True,
        "frozen_core_source_pins_verified": True,
        "zero_transition_seeds": {
            "free_seed": {
                "profile": "compat",
                "tick": 0,
                "rows": [list(r) for r in free_rows],
                "history_rows": [list(r) for r in free_rows],
                "world_digest": free_base.digest(),
                "historyworld_digest": free_hw.digest(),
                "checkpoint_restore_exact": True,
            },
            "active_latent_seed": {
                "profile": "compat",
                "tick": 0,
                "rows": [list(r) for r in active_rows],
                "history_rows": [list(r) for r in latent_history],
                "world_digest": active_base.digest(),
                "historyworld_digest": active_hw.digest(),
                "checkpoint_restore_exact": True,
            },
        },
        "retained_structures": [
            "3 slots x 102 fields, 92 ternary material cells (48 content + 44 program)",
            "frozen physics INPUT/AGE/GATE and fixed ROM identities",
            "frozen derive offered relations and read/write footprints",
            "frozen activation condition reads intersect history delta",
            "frozen conflict rejection, union writes and Q legality",
            "frozen GRANT/finite resource envelope and abstract cost components",
            "full HistoryWorld state rows and observer projection; candidate checkpoint has distinct U1-R-G1-CLR1/v1 envelope and refuses legacy/unversioned checkpoints",
        ],
        "modified_structures": [
            "HistoryWorld.history is interpreted as a latent material baseline: unconsumed material-cell delta keys retain prior value across ticks; accepted relations consume delta keys in their read sets; controls/free/epoch-or-status-changed slots reset to current pre-composition X; fixed LATENT_RETENTION_COST=276 per transition"
        ],
        "dropped_structures": [],
        "new_structures": [],
        "old_function_plan": {
            "status": "PENDING_NOT_RUN",
            "required_after_admission": [
                "frozen python -I bases/U1-R/tests/verify_single_engine.py remains unchanged/passes",
                "candidate vs legacy K/Y/D on fixed Q-GAP13-2a 1040 states x 12 probes, losses/additions reported separately",
                "paired observation/non-observation equality under candidate entry",
                "save->restore->subsequent-step equality (not only state equality)",
                "full transition budget/cost/credit ledger and stop conditions frozen before execution",
            ],
        },
        "candidate_transition_calls_executed": 0,
        "natural_run_authorized": False,
        "boundary": (
            "U1R-CLR-1 is a versioned candidate base-combination law implemented "
            "in the existing U1-R package; frozen core source and current u1r.step "
            "are unchanged. This artifact executes zero transitions. It is not "
            "D-admitted, not a natural run, not old-F validation, and not a claim "
            "of new capability; execution and old-domain regression remain gated "
            "by independent D admission and explicit user authorization."
        ),
    }
    (out / "candidate_prereg.json").write_text(
        json.dumps(prereg, sort_keys=True, indent=2) + "\n")
    print(json.dumps({
        "candidate_id": prereg["candidate_id"],
        "status": prereg["status"],
        "candidate_sha256": candidate_sha,
        "seeds": {
            k: v["historyworld_digest"]
            for k, v in prereg["zero_transition_seeds"].items()
        },
        "candidate_transition_calls_executed":
            prereg["candidate_transition_calls_executed"],
    }, sort_keys=True, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: construct_candidate.py OUTDIR")
    main(sys.argv[1])
