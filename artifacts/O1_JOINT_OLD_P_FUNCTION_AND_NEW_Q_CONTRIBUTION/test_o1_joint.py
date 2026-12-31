#!/usr/bin/env python3
"""Tests for O1 joint old-P/new-q checker."""
from __future__ import annotations
import json, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import o1_joint_checker as o1


def main():
    res = o1.main()
    assert res['status'] == 'O1_SYNTHETIC_LOCAL_JOINT_CONSUMER_WITH_CAPACITY_AND_PROVENANCE_BOUNDARY_DELIVERED'
    assert res['natural_run'] is False and res['ready_to_run'] is False
    assert res['new_whole_machine_candidate'] is False
    assert res['native_step_calls'] == 0 and res['fixed_archive_replay_steps'] == 0
    ev = res['evidence_gate']
    assert ev['ok'] is True and ev['pins']['ok'] is True
    assert ev['pins']['file_count'] == 61
    assert ev['actual_archive_gate']['ok'] is True and ev['actual_archive_gate']['rows'] == 320
    for k, v in ev['engineering_negative_controls'].items():
        assert v is True, (k, v)
    dom = ev['strict_state_controls']
    assert dom['all_d_h1_11_rejected'] and dom['all_extra_type_negatives_rejected']
    assert dom['all_nonfinite_rejected'] and dom['duplicate_key_rejected']
    assert dom['frozen_historyworld_restore_legal']
    anch = res['archived_oldP_anchor']
    assert anch['formation_P_equals_022'] and anch['formation_q_equals_110']
    assert anch['later_production_records'] == 6
    assert anch['all_six_different'] and anch['all_six_base24_weights_zero']
    assert anch['D_result_anchor_match'] is True
    expected = {
        4: ([2, 1, 1], [1, 0, 2], [0, 0, 1]),
        5: ([2, 2, 2], [2, 0, 2], [1, 2, 1]),
        6: ([2, 1, 0], [2, 0, 2], [0, 2, 2]),
        7: ([2, 1, 1], [1, 0, 2], [0, 0, 1]),
        8: ([2, 2, 2], [2, 0, 2], [1, 2, 1]),
        9: ([2, 1, 0], [2, 0, 2], [0, 2, 2]),
    }
    for r in anch['recomputed_table']:
        R, po, qo = expected[r['archived_step']]
        assert r['R'] == R and r['P_formula_output'] == po and r['q_formula_output'] == qo
        assert r['matches_recorded'] and r['matches_D_hypothetical'] and r['different']
    alg = res['joint_algebra']
    assert alg['full_rank_R_count'] == 18
    assert alg['full_rank_joint_states_all_729_fiber1'] is True
    assert alg['full_rank_every_q_fiber_has_27_distinct_oldP'] is True
    wit = alg['collision_witness']
    assert wit['same_q'] and wit['different_P']
    assert wit['a_b_000'] == {'P': [0, 2, 1], 'q': [0, 0, 0]}
    assert wit['a_b_001'] == {'P': [0, 2, 0], 'q': [0, 0, 0]}
    af = res['archived_function_tests']
    assert af['all_ok'] is True
    for r in af['rows']:
        assert r['ok'] and r['oldP_matches_archived_record'] and r['newq_matches_D_hypothetical']
        assert r['oldP_q_differ'] and r['feedback_all_accepted']
        assert r['all_product_cells_non_HOLE'] and r['checkpoint_ok']
        assert r['q_release']['ok'] and r['q_release']['oldP_output_same']
        assert r['q_release']['consumer_output_same'] and r['q_release']['checkpoint_ok']
        assert r['q_release']['recognized'] == [0, 24]
    ctr = res['causal_controls']
    for k in ('passive_notready_q_rejected', 'passive_notready_oldP_rejected',
              'q_change_oldP_same', 'q_change_consumer_differs',
              'P_change_consumer_differs', 'P_change_oldP_differs',
              'collision_pair_checkpoints_differ',
              'collision_pair_oldP_outputs_differ',
              'collision_pair_consumer_outputs_differ',
              'swapped_order_changes_w'):
        assert ctr[k] is True, (k, ctr[k])
    sens = res['sensitivity']
    assert sens['distinct_consumer_outputs_for_27_q_by_R_count_distribution'] == {'1': 1, '3': 2, '9': 6, '27': 18}
    assert sens['q_removal_changes_consumer_output_R_count'] == 26
    assert sens['R_zero_consumer_insensitive'] is True
    resrc = res['resource_capacity_bound']
    assert resrc['joint_P_q_full_rank_states'] == 729
    assert resrc['joint_required_trits'] == 6
    assert resrc['q_additional_trits_needed'] == 3
    assert resrc['canonical7_free_cells'] == [90, 91]
    assert resrc['canonical7_free_trit_states'] == 9
    assert res['cost_accounting_abstract_not_D04']['total_assignments_per_archived_context'] == 33
    b = res['boundary']
    assert 'synthetic' in b['synthetic_only'].lower()
    assert 'no actual accepted' in b['incomplete_production_history'].lower()
    json.loads(json.dumps(res, allow_nan=False))
    print('O1_TESTS_PASS')


if __name__ == '__main__':
    main()
