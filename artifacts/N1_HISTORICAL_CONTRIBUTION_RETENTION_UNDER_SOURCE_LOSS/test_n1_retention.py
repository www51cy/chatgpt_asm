#!/usr/bin/env python3
"""Tests for N1 synthetic source-loss retention prototype and provenance bound."""
from __future__ import annotations
import json, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import n1_retention_checker as n


def main():
    res = n.main()
    assert res['status'] == 'N1_SYNTHETIC_SOURCE_LOSS_RETENTION_WITH_PROVENANCE_BOUNDARY_DELIVERED'
    assert res['natural_run'] is False and res['ready_to_run'] is False
    assert res['new_whole_machine_candidate'] is False
    assert res['native_step_calls'] == 0 and res['fixed_archive_replay_steps'] == 0
    assert res['synthetic_fixture_cases'] == 54
    ev = res['evidence_gate']
    assert ev['ok'] is True
    assert ev['pins']['ok'] is True and ev['pins']['file_count'] == 47
    assert ev['actual_archive_gate']['ok'] is True
    assert ev['actual_archive_gate']['rows'] == 320
    for k, v in ev['engineering_negative_controls'].items():
        assert v is True, (k, v)
    dom = ev['strict_state_controls']
    assert dom['valid_base_restored'] and dom['all_d_h1_11_rejected']
    assert dom['all_extra_type_negatives_rejected'] and dom['all_nonfinite_rejected']
    assert dom['duplicate_key_rejected'] and dom['deep_freeze_isolated']
    ctr = res['formation_controls']
    assert ctr['third_complete_product_channel_rejected'] == 54
    assert ctr['tampered_source_product_rule_mismatch_rejected'] == 54
    assert ctr['wrong_actual_R_state_trials'] == 52
    assert ctr['wrong_actual_R_accepted'] == 0
    assert ctr['no_external_expected_R_parameter'] is True
    assert ctr['no_stored_R_material'] is True
    for key, formation_R, downstream_R in (
        ('R200_formation_2_0_0_downstream_0_0_1', [2, 0, 0], [0, 0, 1]),
        ('R100_formation_1_0_0_downstream_0_1_0', [1, 0, 0], [0, 1, 0]),
    ):
        x = res[key]
        assert x['variations'] == 27 and x['all_ok'] is True
        assert x['formation_R_actual_set'] == [formation_R]
        assert x['downstream_R_actual_set'] == [downstream_R]
        assert x['distinct_q_historical'] == 27
        assert x['distinct_historical_downstream_product'] == 27
        assert x['distinct_historical_downstream_material_product'] == 27
        assert x['all_product_cells_non_HOLE'] is True
        assert x['all_feedback_accepted'] is True
        assert x['direct_before_loss_equals_historical_count'] == 27
        assert x['direct_release_unavailable_count'] == 27
        assert x['direct_hole_unavailable_count'] == 27
        assert x['direct_replace_available_count'] == 27
        assert x['direct_replace_q_distinct'] == 1
        assert x['retention_removed_recognized_empty_all'] is True
        assert x['all_source_units_local_material_unchanged'] is True
        assert x['all_formation_and_loss_and_downstream_legal_checkpoint'] is True
        assert x['swap_changes_q_count'] == 26
        assert x['total_candidate_write_assignments_per_case']['total'] == 21
    prov = res['provenance_boundary']
    assert prov['ordered_product_pairs'] == 729 and prov['q_states'] == 27
    assert prov['fiber_sizes'] == [27]
    assert prov['missing_trits_to_identify_ordered_product_pair_beyond_q'] == 3
    assert prov['current_layout_free_trit_states'] == 9
    assert prov['q_cannot_authenticate_ordered_source_pair'] is True
    cost = res['cost_accounting_abstract_not_D04']
    assert cost['total_candidate_material_assignments_excluding_source_loss'] == 21
    assert cost['formation_marker_assignments_all6'] == 6
    assert cost['runtime_R_material_history_scan_per_evaluation'] == 184
    assert cost['R_scans_not_priced_in_M8'] is True
    b = res['boundary']
    assert 'provenance_not_solved' in b
    assert 'actual downstream' not in b['real_downstream_material_write'].lower()  # synthetic wording only
    json.loads(json.dumps(res, allow_nan=False))
    print('N1_TESTS_PASS')


if __name__ == '__main__':
    main()
