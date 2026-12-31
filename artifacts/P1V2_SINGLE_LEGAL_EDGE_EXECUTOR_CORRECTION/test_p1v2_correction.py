#!/usr/bin/env python3
"""Tests for P1-v2 zero-native one-shot/evidence/credit correction checker."""
from __future__ import annotations
import json, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import p1v2_correction_checker as p1v2


def main():
    res = p1v2.main()
    assert res['status'] == 'P1V2_EXECUTOR_CORRECTION_AND_MOCK_CONTROL_FLOW_DELIVERED'
    assert res['natural_run'] is False and res['ready_to_run'] is False
    assert res['native_step_calls'] == 0
    assert res['real_u1r_step_forbidden_calls'] == 0
    assert res['physics_execution'] is False
    ev = res['evidence_gate']
    assert ev['ok'] is True and ev['pins']['ok'] is True
    assert ev['pins']['file_count'] == 88
    assert ev['manifest_pin_count'] == 84
    for k, v in ev['engineering_negative_controls'].items():
        assert v is True, (k, v)
    dom = ev['strict_state_controls']
    assert dom['all_d_h1_11_rejected'] and dom['all_extra_type_negatives_rejected']
    assert dom['all_nonfinite_rejected'] and dom['duplicate_key_rejected']
    ctr = res['mock_control_tests']
    pos = ctr['positive_and_durability']
    assert pos['first_status'] == 'P1V2_COMPLETED'
    assert pos['second_status'] == 'P1V2_ALREADY_CONSUMED'
    assert pos['mode'] == 'MOCK_STUB_NOT_PHYSICS_CONTROL_ONLY'
    assert pos['physics_execution'] is False
    assert pos['step_function_calls'] == 1
    assert pos['native_step_calls'] == 0
    assert pos['stage1_ledger_entries'] == 2
    assert pos['stage1_all_accepted'] is True
    assert pos['q_changes_consumer_product'] is True
    assert pos['state_legal'] and pos['post_checkpoint_restore']
    assert pos['old_accepted_fields_preserved'] and pos['post_row_scope_ok']
    assert pos['protected_material_preserved']
    assert pos['recognized_final'] == [0, 12, 24]
    assert pos['evidence_on_disk'] and pos['checkpoints_restorable']
    assert pos['receipt_a_deleted_status'] == 'P1V2_ALREADY_CONSUMED'
    assert pos['sentinel_deleted_status'] == 'P1V2_SENTINEL_INVALID_OR_MISSING'
    assert pos['sentinel_deleted_error'] == 'sentinel_missing'
    assert pos['sentinel_corrupted_status'] == 'P1V2_SENTINEL_INVALID_OR_MISSING'
    assert pos['no_additional_stub_calls_after_tamper'] is True
    assert pos['unique_material_cells'] == 28
    assert pos['explicit_assignment_count'] == 33
    cost = pos['resource_cost']
    assert cost['legacy_credit'] == 53248 and cost['candidate_cost'] == 33
    assert cost['credit_after'] == 53215 and cost['d04_closed'] is False
    ex = pos['mock_evidence_export_example']
    assert ex['prestate_checkpoint_b64'] and ex['legacy_after_checkpoint_b64']
    assert ex['poststate_checkpoint_b64']
    assert len(ex['stage1_ledger']) == 2 and ex['stage2_ledger']['reads']
    assert ctr['forged_receipt']['status'] == 'P1V2_CLAIM_FAIL_CLOSED'
    assert ctr['forged_receipt']['stub_calls'] == 0
    assert ctr['forged_sentinel_auth']['tampered_sentinel_status'] == 'P1V2_SENTINEL_INVALID_OR_MISSING'
    assert ctr['forged_sentinel_auth']['wrong_auth_exception'] == 'PermissionError'
    assert ctr['forged_sentinel_auth']['stub_calls'] == 0
    assert ctr['exception_consumes']['first_status'] == 'P1V2_STOP_LEGACY_EXCEPTION'
    assert ctr['exception_consumes']['second_status'] == 'P1V2_ALREADY_CONSUMED'
    assert ctr['exception_consumes']['stub_calls'] == 1
    assert ctr['exception_consumes']['evidence_present'] is True
    assert ctr['protected_conflict']['first_status'] == 'P1V2_STOP_PROTECTED_CONFLICT_ATOMIC'
    assert ctr['protected_conflict']['conflict_cells'] == [84]
    assert ctr['protected_conflict']['second_status'] == 'P1V2_ALREADY_CONSUMED'
    assert ctr['protected_conflict']['stub_calls'] == 1
    stg = ctr['staged_controls']
    assert stg['blocked_q_status'] == 'P1V2_STOP_MISSING_Q_ACCEPTED_PRODUCTION'
    assert stg['blocked_q_has_no_q_accepted'] is True
    assert stg['material_mismatch_status'] == 'P1V2_STOP_STAGE2_READ_OR_LEDGER'
    assert stg['material_mismatch_error'] == 'stage2_material_ledger_mismatch'
    assert stg['insensitive_completion_gate_status'] == 'P1V2_STOP_NEGATIVE_COMPLETION_GATE_FAIL'
    assert stg['insensitive_completion_failed_check'] == 'q_changes_consumer_product'
    guards = ctr['entry_guards']
    assert guards['mock_mode_refuses_real_u1r_step'] == 'PermissionError'
    assert guards['production_wrong_auth'] == 'PermissionError'
    assert guards['live_sentinel_absent'] is True and guards['template_present'] is True
    pkg = res['corrected_preregistration_package']
    assert pkg['native_run_authorized'] is False
    assert pkg['live_sentinel_prepared'] is False
    assert pkg['budget']['candidate_credit_debit'] == 33
    assert pkg['budget']['max_native_legacy_steps'] == 1
    assert pkg['budget']['d04_closed'] is False
    assert 'V=X_actual+2*Y_actual' in pkg['explicit_relation_change_declared']
    json.loads(json.dumps(res, allow_nan=False))
    print('P1V2_TESTS_PASS')


if __name__ == '__main__':
    main()
