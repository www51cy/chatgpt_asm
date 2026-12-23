#!/usr/bin/env python3
"""RM-1: versioned U1-R relation/material program candidate pre-registration.

Builds and statically validates a complete legal U1-R World/HistoryWorld seed
using the unchanged frozen kernel.  NO transition is executed here: this file
only constructs and validates the zero-step seed, records full source/ROM
identity, fixes matched engineering-control arms, and writes the prereg.
"""
if not __debug__:
    raise RuntimeError("acceptance requires enabled assertions; do not use -O")
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
from u1r import state as st  # noqa: E402

SRC = ROOT / "bases/U1-R/src/u1r"
EXPECTED_SOURCE = {
    "__init__.py": "c359377aab7371acfc99ce37dd5cdca28d90ddfbf7d38600a543c7679633b686",
    "state.py": "aa20dec2b941997ad3fd67b4aa14b88fe9a32c3e08f2a459c3900dd8a221e1c9",
    "physics.py": "2814b5ae1523ec64feb053beef6c67d6b6bf9040f8ecdeda04dab9e5d999c1ca",
    "relations.py": "431f3f6e51f93496fbaab65633b286a5345ba695ee580feb408c70097df24eeb",
    "resources.py": "64ea91b41d8c6b044f673a1301c47c1e373817f52363d9bd6e211f550929ce59",
    "transition.py": "fde052e5802c4b6ae91d1b385fe8557b4ab693182412fafac5348d9cd0f28a05",
    "observe.py": "ff3adbdb87454ca6c39cc388e3f7b37060b46d4fd0b736d73531a17118d377f4",
}
EXPECTED_ROM = {
    "artifacts/D09_I08_ORIGIN144/unified/candidate/D04_MICROPROGRAM_CONTRACT.json":
        "10c07c4bf98bc32165f97db5b9d0e94d84ef0ee5fcda4a402f4812da34a12d4d",
    "design/D04_SHA48_MICROPROGRAM.json":
        "bb536f149291990824f22defcac6333af5b151636073141d8ef1e3155037b27f",
}
FILLER = [2, 1, 0, 0]  # op 7 unsupported -> derive returns None
WRITE_WORD = [0, 2, 0, 1]   # op 2 WRITE, arg 1 (self target)
NEXT0_WORD = [1, 0, 0, 0]   # op 3 NEXT0, arg 0

# Engineering-control definitions fixed before any transition.  The first two
# are initial-seed interventions; the third is a post-step1 history reset
# intervention (explicitly not a natural lineage).
CONTROL_INITIAL_HISTORY_NO_DELTA = {
    "arm": "control_initial_history_no_delta",
    "kind": "engineering_initial_history_intervention",
    "modification": "history_rows := base_rows (removes seed field72=1 delta)",
    "natural": False,
    "steps": 3,
    "transition_calls": 3,
    "expected": [
        {
            "tick": 0, "status": "COMMIT", "cursor_after": 1,
            "offered": [[48, "WRITE"], [60, "NEXT0"]],
            "accepted_kinds": [], "delta": [], "relation_changes": [],
            "activation": [[1, 48, [], False], [1, 60, [], False]],
            "accepted_writes": [],
            "cost": 17876, "base_cost": 17248, "history_fixed_cost": 612,
            "compare_cost": 16, "credit_after": 35372,
        },
        {
            "tick": 1, "status": "COMMIT", "cursor_after": 2,
            "offered": [[48, "WRITE"], [60, "NEXT0"]],
            "accepted_kinds": [], "delta": [], "relation_changes": [],
            "activation": [[1, 48, [], False], [1, 60, [], False]],
            "accepted_writes": [],
            "cost": 17876, "base_cost": 17248, "history_fixed_cost": 612,
            "compare_cost": 16, "credit_after": 35372,
        },
        {
            "tick": 2, "status": "COMMIT", "cursor_after": 3,
            "offered": [[48, "WRITE"], [60, "NEXT0"]],
            "accepted_kinds": [], "delta": [], "relation_changes": [],
            "activation": [[1, 48, [], False], [1, 60, [], False]],
            "accepted_writes": [],
            "cost": 17876, "base_cost": 17248, "history_fixed_cost": 612,
            "compare_cost": 16, "credit_after": 35372,
        },
    ],
}

CONTROL_NO_FIRST_PROGRAM_WRITE = {
    "arm": "control_no_first_program_write",
    "kind": "engineering_initial_program_intervention",
    "modification": "initial base and seed-history program cells 48..51 := FILLER [2,1,0,0] (window48 WRITE removed); seed history field72=1 retained",
    "natural": False,
    "steps": 3,
    "transition_calls": 3,
    "expected": [
        {
            "tick": 0, "status": "COMMIT", "cursor_after": 1,
            "offered": [[60, "NEXT0"]],
            "accepted_kinds": ["NEXT0"],
            "delta": [[[1, 72], 1, 0]],
            "relation_changes": [[[1, 2], 63, 64]],
            "activation": [[1, 60, [[[1, 72], 1, 0]], True]],
            "accepted_writes": [[[1, 2], 64]],
            "cost": 17867, "base_cost": 17248, "history_fixed_cost": 612,
            "compare_cost": 7, "credit_after": 35381,
        },
        {
            "tick": 1, "status": "COMMIT", "cursor_after": 2,
            "offered": [[60, "NEXT0"]],
            "accepted_kinds": ["NEXT0"],
            "delta": [[[1, 2], 63, 64]],
            "relation_changes": [[[1, 2], 64, 65]],
            "activation": [[1, 60, [[[1, 2], 63, 64]], True]],
            "accepted_writes": [[[1, 2], 65]],
            "cost": 17867, "base_cost": 17248, "history_fixed_cost": 612,
            "compare_cost": 7, "credit_after": 35381,
        },
        {
            "tick": 2, "status": "COMMIT", "cursor_after": 3,
            "offered": [[60, "NEXT0"]],
            "accepted_kinds": ["NEXT0"],
            "delta": [[[1, 2], 64, 65]],
            "relation_changes": [[[1, 2], 65, 66]],
            "activation": [[1, 60, [[[1, 2], 64, 65]], True]],
            "accepted_writes": [[[1, 2], 66]],
            "cost": 17867, "base_cost": 17248, "history_fixed_cost": 612,
            "compare_cost": 7, "credit_after": 35381,
        },
    ],
}

CONTROL_STEP2_NO_NEW_RELATION_CONSUMPTION = {
    "arm": "control_step2_no_new_relation_consumption",
    "kind": "engineering_post_step1_history_reset_intervention",
    "modification": "after natural step1, set HistoryWorld(base=natural1.base, history=natural1.base.rows); removes step2 delta while retaining post-step1 base rows/tick/cursor/tape/credit",
    "natural": False,
    "steps_after_natural_step1": 2,
    "transition_calls": 2,
    "expected": [
        {
            "tick": 1, "status": "COMMIT", "cursor_after": 2,
            "offered": [[48, "WRITE"], [60, "ZERO0"]],
            "accepted_kinds": [], "delta": [], "relation_changes": [],
            "activation": [[1, 48, [], False], [1, 60, [], False]],
            "accepted_writes": [],
            "cost": 17876, "base_cost": 17248, "history_fixed_cost": 612,
            "compare_cost": 16, "credit_after": 35372,
        },
        {
            "tick": 2, "status": "COMMIT", "cursor_after": 3,
            "offered": [[48, "WRITE"], [60, "ZERO0"]],
            "accepted_kinds": [], "delta": [], "relation_changes": [],
            "activation": [[1, 48, [], False], [1, 60, [], False]],
            "accepted_writes": [],
            "cost": 17876, "base_cost": 17248, "history_fixed_cost": 612,
            "compare_cost": 16, "credit_after": 35372,
        },
    ],
}


def make_active_row():
    row = [0] * 102
    row[st.E] = 1
    row[st.S] = 2
    row[st.P0] = 63   # target cell index 63 -> absolute row field M+63=72
    row[st.P1] = 0
    row[st.R0] = 2    # WRITE value 2
    row[st.R1] = 0
    row[st.PARENT] = 0
    row[st.CHILD] = 0
    row[st.FAULT] = 0
    row[st.BORN] = 0
    cells = [0] * 92
    # program area cells 48..91: 11 four-trit words
    for base in range(48, 92, 4):
        cells[base:base + 4] = FILLER
    cells[48:52] = WRITE_WORD
    cells[60:64] = NEXT0_WORD
    for i, v in enumerate(cells):
        row[st.M + i] = v
    return tuple(row)


def main(outdir):
    out = pathlib.Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    src_hashes = {}
    for name, expected in EXPECTED_SOURCE.items():
        actual = hashlib.sha256((SRC / name).read_bytes()).hexdigest()
        if actual != expected:
            raise SystemExit(("source SHA mismatch", name))
        src_hashes[name] = actual
    rom_hashes = {}
    for rel, expected in EXPECTED_ROM.items():
        actual = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        if actual != expected:
            raise SystemExit(("fixed ROM SHA mismatch", rel))
        rom_hashes[rel] = actual

    active = make_active_row()
    rows = (st.free(0), active, st.free(0))
    # Seed history: only cell63 (absolute field M+63=72) differs (1 vs 0) to
    # provide a legal nonempty delta so both offered relations are activated
    # on step1.  This is an explicit public engineering seed, not natural origin.
    hist_rows = [list(r) for r in rows]
    hist_rows[1][st.M + 63] = 1
    history = tuple(tuple(r) for r in hist_rows)
    if not st.legal(rows, 0):
        raise AssertionError("base rows not legal")
    if not st.legal(history, 0):
        raise AssertionError("history rows not legal")
    tape = (st.ABSENT, st.ABSENT, st.ABSENT)
    base = st.World("compat", rows, 0, tape, 0, 0)
    hw = st.HistoryWorld(base, history)  # validates both rows and epoch range
    assert st.HistoryWorld.restore(hw.checkpoint()) == hw
    # zero-step assertions only: no evolve_history / u1r.step called
    natural_trace = [
        {
            "step": 1,
            "tick": 0, "status": "COMMIT", "cursor_after": 1,
            "offered": [[48, "WRITE"], [60, "NEXT0"]],
            "accepted_kinds": ["WRITE", "NEXT0"],
            "delta": [[[1, 72], 1, 0]],
            "relation_changes": [[[1, 2], 63, 64], [[1, 72], 0, 2]],
            "activation": [
                [1, 48, [[[1, 72], 1, 0]], True],
                [1, 60, [[[1, 72], 1, 0]], True],
            ],
            "accepted_writes": [[[1, 72], 2], [[1, 2], 64]],
            "cost": 17876, "base_cost": 17248, "history_fixed_cost": 612,
            "compare_cost": 16, "credit_after": 35372,
            "note": "WRITE window48 sets program cell63 (field72) 0->2; NEXT0 window60 sets P0 63->64; history delta field72 activates both",
        },
        {
            "step": 2,
            "tick": 1, "status": "COMMIT", "cursor_after": 2,
            "offered": [[48, "WRITE"], [60, "ZERO0"]],
            "accepted_kinds": ["WRITE", "ZERO0"],
            "delta": [[[1, 2], 63, 64], [[1, 72], 0, 2]],
            "relation_changes": [[[1, 2], 64, 0]],
            "activation": [
                [1, 48, [[[1, 2], 63, 64]], True],
                [1, 60, [[[1, 2], 63, 64], [[1, 72], 0, 2]], True],
            ],
            "accepted_writes": [[[1, 73], 2], [[1, 2], 0]],
            "cost": 17876, "base_cost": 17248, "history_fixed_cost": 612,
            "compare_cost": 16, "credit_after": 35372,
            "note": "cell63=2 changes window60 word to [1,0,0,2] ZERO0; ZERO0 sets P0 64->0; window48 writes cell64 field73=2 same-value no-op",
        },
        {
            "step": 3,
            "tick": 2, "status": "COMMIT", "cursor_after": 3,
            "offered": [[48, "WRITE"], [60, "ZERO0"]],
            "accepted_kinds": ["WRITE", "ZERO0"],
            "delta": [[[1, 2], 64, 0]],
            "relation_changes": [[[1, 9], 0, 2]],
            "activation": [
                [1, 48, [[[1, 2], 64, 0]], True],
                [1, 60, [[[1, 2], 64, 0]], True],
            ],
            "accepted_writes": [[[1, 9], 2], [[1, 2], 0]],
            "cost": 17876, "base_cost": 17248, "history_fixed_cost": 612,
            "compare_cost": 16, "credit_after": 35372,
            "note": "P0=0: window48 WRITE writes content cell0 (field9)=2; window60 ZERO0 is also eligible because its write-target old P0=0 is in delta (field2), but writes P0=0 as a no-op; actual relation_changes only field9",
        },
    ]
    prereg = {
        "schema": "u1r-rm1-relation-material-program-prereg-v2",
        "candidate_id": "RM-1",
        "status": "PREREGISTERED_NO_TRANSITION_EXECUTED_PENDING_INDEPENDENT_D_AND_USER_AUTH",
        "source_sha256": src_hashes,
        "fixed_rom_sha256": rom_hashes,
        "actual_entry": "u1r.step",
        "paired_unobserved_entry": "u1r.advance_state",
        "observer": "u1r.observe.observe_history",
        "resources": "u1r.resources.work_cost",
        "kernel_unchanged": True,
        "checkpoint_roundtrip_exact": True,
        "profile": "compat",
        "tick": 0,
        "tape": [st.ABSENT, st.ABSENT, st.ABSENT],
        "cursor": 0,
        "credit": 0,
        "base_rows": [list(r) for r in rows],
        "history_rows": [list(r) for r in history],
        "initial_world_digest": base.digest(),
        "initial_historyworld_digest": hw.digest(),
        "seed_program": {
            "active_slot": 1,
            "E": 1, "S": 2, "P0": 63, "R0": 2,
            "window48": {"word": WRITE_WORD, "op": 2, "arg": 1, "kind": "WRITE"},
            "window60_initial": {"word": NEXT0_WORD, "op": 3, "arg": 0, "kind": "NEXT0"},
            "window60_after_field72_2": {"word": [1, 0, 0, 2], "op": 3, "arg": 2, "kind": "ZERO0"},
            "filler_word": FILLER,
            "program_windows": list(range(48, 92, 4)),
        },
        "expected_unexecuted_trace": natural_trace,
        "observer_noninterference": {
            "required": True,
            "method": "paired u1r.step vs u1r.advance_state from same initial seed for 3 steps",
            "expected_after_each_step_equal": True,
            "expected_final_equal": True,
            "no_extra_state_mutation": True,
            "transition_calls": 3,
        },
        "transition_call_budget": {
            "natural_step": 3,
            "observer_paired_shadow": 3,
            "control_initial_history_no_delta": 3,
            "control_no_first_program_write": 3,
            "control_step2_no_new_relation_consumption": 2,
            "total": 14,
            "once_only": True,
            "note": "Exact upper bound fixed before D admission; controls are engineering interventions, not natural lineage.",
        },
        "control_arms": [
            CONTROL_INITIAL_HISTORY_NO_DELTA,
            CONTROL_NO_FIRST_PROGRAM_WRITE,
            CONTROL_STEP2_NO_NEW_RELATION_CONSUMPTION,
        ],
        "admission_requirements": {
            "exact_flag_required": "--execute-after-d-admission",
            "require_d_admission_file": True,
            "d_admission_schema": "u1r-rm1-d-admission-v1",
            "d_admission_required_fields": {
                "decision": "ADMIT_EXECUTION",
                "candidate": "RM-1",
                "prereg_sha256": "<must equal actual prereg file SHA256>",
                "d_audit_commit": "<40-hex git commit>",
                "scope": "natural 3 steps + paired observer check + registered control arms, once",
            },
            "require_user_authorization_file": True,
            "user_authorization_schema": "u1r-rm1-user-authorization-v1",
            "user_authorization_required_fields": {
                "authorized": True,
                "scope": "RM-1 admitted execution once",
                "reference": "<explicit user authorization reference>",
            },
            "runner_checks_prereg_file_sha256": True,
            "cli_flag_alone_insufficient": True,
            "no_execution_without_both_artifacts": True,
        },
        "stop_conditions": [
            "any source/ROM/prereg hash mismatch -> refuse before transition",
            "missing/mismatched D admission or user authorization -> refuse before transition",
            "any step status != COMMIT",
            "any accepted_kinds/delta/offered/activation/relation_changes/accepted_writes/cost/credit mismatch with this prereg",
            "checkpoint restore not byte-identical to in-memory HistoryWorld",
            "u1r.step vs u1r.advance_state paired state mismatch",
            "any control arm outcome mismatch",
            "on failure: write FAILED result with executed=false, stop without retry/retuning",
        ],
        "old_regression": {
            "kernel_unchanged": True,
            "verify_single_engine_suite_rerun_by_this_artifact": False,
            "status": "PENDING_ACTUAL_RERUN_AFTER_D_AND_USER_AUTHORIZATION; no pass claim here",
        },
        "boundary": (
            "RM-1 is a versioned engineering seed/program construction with public "
            "preloaded program words. It is not a natural blank-start origin, not a "
            "new mechanism, not proof of functional evolution, and not a new base "
            "machine. This construction performs zero U1-R transitions. Execution, "
            "including observation-paired runs and registered engineering controls, "
            "is forbidden until independent D admission, exact prereg hash binding, "
            "and explicit user authorization are recorded."
        ),
    }
    outfile = out / "rm1_prereg.json"
    outfile.write_text(json.dumps(prereg, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: prereg[k] for k in ("status", "profile", "initial_world_digest",
                                            "initial_historyworld_digest", "boundary")},
                     sort_keys=True, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: construct_rm1.py OUTDIR")
    main(sys.argv[1])
