#!/usr/bin/env python3
"""Tests for P1-v3 narrow exact-identity and failure-evidence correction."""
from __future__ import annotations
import json, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import p1v3_correction_checker as p1v3


def main():
    res = p1v3.main()
    assert res['status'] == 'P1V3_EXACT_IDENTITY_AND_FAILURE_EVIDENCE_CORRECTION_DELIVERED'
    assert res['natural_run'] is False and res['ready_to_run'] is False
    assert res['native_step_calls'] == 0 and res['real_u1r_step_forbidden_calls'] == 0
    assert res['physics_execution'] is False
    ev = res['evidence_gate']
    assert ev['ok'] is True and ev['pins']['ok'] is True
    assert ev['pins']['file_count'] == 110
    ident = res['identity_binding']
    assert ident['manifest_entries'] == 106
    assert ident['frozen_u1r_source_paths'] == 18
    assert ident['frozen_microprogram_paths'] == 2
    assert ident['expected_all_frozen_files'] == 20
    assert ident['expected_loaded_core_pins'] == 9
    assert ident['loaded_core_pins_equal_expected'] is True
    assert ident['single_buffer_verify_ok'] is True
    assert ident['pin_check']['u1r_loaded_core_pins_external_match'] is True
    assert ident['prestate_bytes_restored_same_buffer'] is True
    ctr = res['mock_fault_and_regression_controls']
    n = ctr['normal']
    assert n['first_status'] == 'P1V3_COMPLETED'
    assert n['second_status'] == 'P1V3_ALREADY_CONSUMED'
    assert n['mode'] == 'MOCK_STUB_NOT_PHYSICS_CONTROL_ONLY'
    assert n['step_function_attempts'] == 1 and n['step_function_completions'] == 1
    assert n['stub_calls_total'] == 1
    assert n['final_receipt_persisted'] and n['result_evidence_persisted']
    assert n['all_evidence_on_disk'] and n['checkpoints_restorable']
    assert n['state_legal'] and n['post_checkpoint_restore']
    assert n['old_accepted_fields_preserved'] and n['post_row_scope_ok']
    assert n['protected_material_preserved'] and n['recognized_final'] == [0, 12, 24]
    assert n['q_changes_consumer_product'] is True
    assert n['stage1_ledger_entries'] == 2
    assert n['unique_material_cells'] == 28 and n['explicit_assignment_count'] == 33
    assert n['resource_cost']['credit_after'] == 53215
    assert n['evidence_names'] == ['legacy_after.checkpoint', 'legacy_obs.json',
                                   'poststate.checkpoint', 'prestate.checkpoint', 'result.json']
    t = ctr['post_consume_tamper']
    assert t['receipt_a_deleted_status'] == 'P1V3_ALREADY_CONSUMED'
    assert t['sentinel_deleted_status'] == 'P1V3_SENTINEL_INVALID_OR_MISSING'
    assert t['sentinel_deleted_error'] == 'sentinel_missing'
    assert t['sentinel_corrupt_status'] == 'P1V3_SENTINEL_INVALID_OR_MISSING'
    assert t['stub_calls_total'] == 1
    assert ctr['forged_receipt']['status'] == 'P1V3_CLAIM_FAIL_CLOSED'
    assert ctr['forged_receipt']['stub_calls'] == 0
    idv = ctr['identity_violations']
    for k in ('wrong_commit', 'wrong_host', 'placeholder_authority',
              'placeholder_commit', 'wrong_frozen_expected_sha'):
        assert idv[k]['status'] == 'P1V3_SENTINEL_INVALID_OR_MISSING', (k, idv[k])
        assert idv[k]['stub_calls'] == 0
    lci = ctr['loaded_core_pin_mismatch']
    assert lci['status'] == 'P1V3_STOP_PIN_OR_PRESTATE_FAIL'
    assert lci['error'] == 'u1r_loaded_core_pins_external_expected_mismatch'
    assert lci['stub_calls'] == 0 and lci['second_status'] == 'P1V3_ALREADY_CONSUMED'
    se = ctr['step_exception']
    assert se['status'] == 'P1V3_STOP_LEGACY_EXCEPTION'
    assert se['attempts'] == 1 and se['completions'] == 0
    assert se['evidence_names'] == ['prestate.checkpoint', 'result.json']
    assert se['final_receipt_persisted'] and se['second_status'] == 'P1V3_ALREADY_CONSUMED'
    assert se['stub_calls'] == 1
    pe = ctr['post_step_overlay_exception']
    assert pe['status'] == 'P1V3_STOP_UNEXPECTED_EXCEPTION'
    assert pe['attempts'] == 1 and pe['completions'] == 1
    assert pe['pre_legacy_obs_present'] and pe['final_receipt_persisted']
    assert pe['second_status'] == 'P1V3_ALREADY_CONSUMED' and pe['stub_calls'] == 1
    lc = ctr['legacy_checkpoint_export_fail']
    assert lc['status'] == 'P1V3_STOP_EVIDENCE_EXPORT_FAIL'
    assert 'legacy_after.checkpoint' in lc['export_errors']
    assert lc['final_receipt_persisted']
    assert 'poststate.checkpoint' in lc['evidence_names']
    assert lc['second_status'] == 'P1V3_ALREADY_CONSUMED' and lc['stub_calls'] == 1
    fr = ctr['final_receipt_append_failure']
    assert fr['status'] == 'P1V3_STOP_FINAL_RECEIPT_FAIL'
    assert fr['final_receipt_persisted'] is False
    assert 'mock_final_receipt_append_failure' in fr['final_receipt_error']
    assert fr['receipt_b_lines'] == 1
    assert 'result.json' in fr['evidence_names']
    assert fr['second_status'] == 'P1V3_ALREADY_CONSUMED' and fr['stub_calls'] == 1
    pc = ctr['protected_conflict']
    assert pc['status'] == 'P1V3_STOP_PROTECTED_CONFLICT_ATOMIC'
    assert pc['conflict_cells'] == [84]
    assert pc['second_status'] == 'P1V3_ALREADY_CONSUMED' and pc['stub_calls'] == 1
    p2 = ctr['p1v2_controls']
    assert p2['blocked_q_status'] == 'P1V2_STOP_MISSING_Q_ACCEPTED_PRODUCTION'
    assert p2['material_mismatch_status'] == 'P1V2_STOP_STAGE2_READ_OR_LEDGER'
    assert p2['material_mismatch_error'] == 'stage2_material_ledger_mismatch'
    assert p2['insensitive_gate_status'] == 'P1V2_STOP_NEGATIVE_COMPLETION_GATE_FAIL'
    assert p2['insensitive_gate_failed_check'] == 'q_changes_consumer_product'
    eg = ctr['entry_guards']
    assert eg['mock_refuses_real_u1r_step'] == 'PermissionError'
    assert eg['production_wrong_auth'] == 'PermissionError'
    assert eg['template_present'] and eg['template_rejected_for_placeholders']
    assert eg['live_sentinel_absent'] is True
    pkg = res['corrected_preregistration_package']
    assert pkg['native_run_authorized'] is False
    assert pkg['live_sentinel_created'] is False
    assert pkg['template_placeholders_rejected'] is True
    assert pkg['manifest_sha256'] == '14b968f73d2ce5c7580953d7464eca707f51bc8753a79d4ff79ad7a9c258c2a3'
    assert pkg['frozen_expected_sha256'] == 'a90954b7cd3f06838200e73f04a6753ca4c70d981d69209f008d46ea4758ed86'
    json.loads(json.dumps(res, allow_nan=False))
    print('P1V3_TESTS_PASS')


if __name__ == '__main__':
    main()
