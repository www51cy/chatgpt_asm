#!/usr/bin/env python3
"""Tests for U1H1 zero-native historical mechanism/loss forensics checker."""
from __future__ import annotations
import json, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import u1h1_forensics_checker as u


def main():
    res = u.main()
    assert res['status'] == 'U1H1_HISTORICAL_MECHANISM_AND_LOSS_TRANSITIONS_VERIFIED'
    assert res['natural_run'] is False and res['ready_to_run'] is False
    assert res['native_step_calls'] == 0
    assert res['evidence_pins']['ok'] is True
    ai = res['archive_integrity']
    assert ai['ok'] and ai['g0_rows'] == 320 and ai['g1_rows'] == 320
    assert ai['unique_keys'] == [320, 320]
    A = res['instance_A_material_rule_origin_set0_halt_loss']
    for v in ('G0', 'G1'):
        x = A[v]
        assert x['word_formed'] and x['rule_executed_successor']
        assert x['carrier_halted_same_transition'] and x['halt_old_S_row0'] == 2
        assert x['no_further_accepted_relations'] and x['output_17_unconsumed']
        assert x['rule_state_not_same_next_pre'] and x['no_live_endpoint']
        assert x['pre_rel_word_296'] == [0, 0, 0, 1]
        assert x['after_word_296'] == [1, 0, 0, 1]
        assert x['pre_rel_word_297'] == [1, 0, 0, 1]
        assert x['after_P0_297'] == 17
    assert A['counterfactual_actual1_reverted0_removes_P0_17'] is True
    assert A['all_ok'] is True
    B = res['instance_B_R0_firstfill_overwrite_loss']
    assert B['step_354_writes_R0_2'] is True
    assert B['step_355_consumes_R0_2_writes_firstfill_2'] is True
    assert B['step_356_overwrites_firstfill_2_to_1'] is True
    assert B['counterfactual_R0_2_to_0_changes_firstfill'] is True
    assert B['no_nontarget_consumer_uses_value2'] is True
    assert B['row1_stays_pending_S1_at_window_end'] is True
    assert B['all_ok'] is True
    # result witness exact fields
    assert B['G1_result_witness_355'][0]['effect_lost'] == [[[1, 9], 2]]
    assert B['G1_result_witness_355'][0]['firstfill_lost'] == [[1, 1, 0, 2]]
    assert B['G1_result_witness_355'][0]['firstfill_gained'] == [[1, 1, 0, 0]]
    assert A['G1_result_witnesses_matching'][0]['effect_lost'] == [[[0, 2], 17], [[0, 4], 1]]
    hc = res['historical_evidence_class']
    assert hc['no_new_machine_run'] and hc['no_old_algebra_or_synthetic_fixture']
    d = res['derived_structural_constraints']
    assert all(k in d for k in ('C1_live_carrier_and_reentry', 'C2_output_consumption_or_persistent_state',
                                'C3_transient_material_rule_identity', 'D_T1_01_comparison'))
    assert len(res['falsifiable_predictions_for_future_machine']) == 4
    assert res['boundaries']['not_natural_lineage'] and res['boundaries']['no_92grid_conclusion']
    json.loads(json.dumps(res, allow_nan=False))
    print('U1H1_TESTS_PASS')


if __name__ == '__main__':
    main()
