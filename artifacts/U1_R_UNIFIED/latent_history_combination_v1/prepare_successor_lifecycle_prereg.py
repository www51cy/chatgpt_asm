#!/usr/bin/env python3
"""Read-only SCI-AUD-187 lifecycle boundary extraction and one-step prereg.

No machine transition is executed: restores archived T5 final checkpoint,
records fields, and fixes the pending direct-continuation test expectation.
"""
if not __debug__:
    raise RuntimeError("assertions required")
import hashlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CHECKPOINT = HERE / "small_validation_21_t5_final_checkpoint.json"
EXPECTED_CK_SHA = "a07d456afd481ca8e4d64e427a7baf6df43a204595565573c2589bcd4b519e11"
EXPECTED_DIGEST = "c2705c20aedf76bfe22559d76f28bf687adbb63fc81d1eaa54a55d95a0f29340"


def main():
    sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
    from u1r import state as st
    from u1r import combination_v1 as clr

    raw = CHECKPOINT.read_bytes()
    ck_sha = hashlib.sha256(raw).hexdigest()
    assert ck_sha == EXPECTED_CK_SHA
    w = clr.restore_clr1(raw)
    assert w.digest() == EXPECTED_DIGEST
    b = w.base
    rows = b.rows
    assert b.tick == 40001 and b.cursor == 2 and b.credit == 28447
    assert len(b.tape) == 3 and b.tape[b.cursor] == st.ABSENT
    a = rows[0]
    assert a[st.E] == 1 and a[st.S] == 2 and a[st.BORN] == 1
    assert a[st.M + 0] == 2 and w.history[0][st.M] == 0
    assert rows[1][st.S] == 0 and rows[2][st.S] == 0
    age = b.tick - a[st.BORN]
    assert age == st.TTL == 40000 and age >= st.TTL

    evidence = {
        "schema": "u1r-clr1-successor-lifecycle-evidence-v1",
        "checkpoint_sha256": ck_sha,
        "checkpoint_digest": w.digest(),
        "tick": b.tick,
        "cursor": b.cursor,
        "tape": list(b.tape),
        "next_token": "ABSENT",
        "credit": b.credit,
        "slot_states": [int(r[st.S]) for r in rows],
        "A": {
            "E": int(a[st.E]), "S": int(a[st.S]), "BORN": int(a[st.BORN]),
            "age_at_checkpoint": age, "TTL": int(st.TTL),
            "cell0_current": int(a[st.M + 0]),
            "cell0_history_baseline": int(w.history[0][st.M]),
            "at_or_after_ttl_age": age >= st.TTL,
        },
        "interpretation": (
            "SCI-AUD-187 confirmed statically from archived complete state: "
            "A is LIVE at tick40001 with BORN1, age40000=TTL40000, so the next "
            "normal physical AGE releases slot0 before new relation composition; "
            "the material value2 does not yet have a verified successor-consumption "
            "opportunity. No transition was executed."
        ),
    }
    (HERE / "small_validation_21_successor_lifecycle_evidence.json").write_text(
        json.dumps(evidence, sort_keys=True, indent=2) + "\n")

    prereg = {
        "schema": "u1r-clr1-successor-lifecycle-prereg-v2",
        "status": "PREREGISTERED_NO_TRANSITION_EXECUTED_PENDING_INDEPENDENT_D_AND_USER_AUTH",
        "checkpoint_source": {
            "path": "artifacts/U1_R_UNIFIED/latent_history_combination_v1/small_validation_21_t5_final_checkpoint.json",
            "sha256": ck_sha, "digest": w.digest(),
        },
        "fixed_arms": [
            {"arm": "candidate", "entry": "u1r.combination_v1.step_latent", "input_type": "CLR1World (restored exact checkpoint)", "transition_calls": 1},
            {"arm": "legacy", "entry": "u1r.step",
             "input_type": "HistoryWorld obtained by exact type projection: candidate_checkpoint.inner",
             "state_preservation": "all base rows, history rows, profile, tick, tape, cursor and credit preserved unchanged",
             "control_boundary": "same complete state under a different physical law; NOT a continuous history of legacy U1-R itself",
             "transition_calls": 1},
        ],
        "executor": {
            "path": "artifacts/U1_R_UNIFIED/latent_history_combination_v1/run_successor_lifecycle_after_admission.py",
            "admission_schema": "u1r-clr1-lifecycle-d-admission-v1",
            "admission_decision": "ADMIT_LIFECYCLE_BOUNDARY_2",
            "user_authorization_schema": "u1r-clr1-lifecycle-user-authorization-v1",
            "required_d_admission_fields": ["schema", "candidate_id", "decision", "prereg_sha256", "executor_sha256", "d_audit_commit", "scope"],
            "required_user_fields": ["schema", "authorized", "scope", "prereg_sha256", "budget_calls"],
            "budget": 2,
        },
        "transition_budget": 2,
        "expected_static": {
            "tick": 40001,
            "token": "ABSENT",
            "cursor_after": 3,
            "age_releases": [0],
            "offered_count": 0,
            "accepted_kinds": [],
            "input_changes": [],
            "gate": [],
            "firstfill": [],
            "base_relation_changes": [],
            "status": "COMMIT",
            "base_rows_after_slot_status": [0, 0, 0],
            "base_rows_after_E": [1, 1, 0],
            "A_cell0_after": 3,
            "A_material2_erased_by_AGE": True,
            "candidate_requested_cost": 18136,
            "candidate_charged_cost": 18136,
            "candidate_credit_after": 35112,
            "legacy_charged_cost": 17860,
            "legacy_credit_after": 35388,
            "history_after_equals_X_free_rows": True,
        },
        "scientific_boundary": (
            "Direct continuation from the archived T5 final checkpoint cannot be "
            "claimed as positive successor reuse: fixed INPUT->AGE->GATE-LIFECYCLE "
            "order predicts A release at the next transition and loss of value2 "
            "before composition. This test can only confirm that boundary/NEGATIVE. "
            "Do not modify archived BORN/TTL/tape/program material to obtain a "
            "positive while claiming continuity from the original checkpoint; any "
            "new versioned candidate or engineering counterfactual must be labeled, "
            "re-pre-registered, old-F/TTL-regressed, and independently admitted."
        ),
        "execution_authorized": False,
        "transition_calls_executed": 0,
    }
    (HERE / "successor_lifecycle_prereg.json").write_text(
        json.dumps(prereg, sort_keys=True, indent=2) + "\n")
    print(json.dumps(evidence, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
