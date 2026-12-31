#!/usr/bin/env python3
"""Assertions for F1 finite formal checker (no machine candidate/natural run)."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import f1_formal_checker as f


def main():
    r = f.main()
    assert r['status'] == 'F1_FORMAL_CHECKS_PASS'
    assert r['new_machine_candidate'] is False and r['natural_run'] is False
    c = r['checks']
    assert c['global_marker_degeneracy']['period_3_holds_all']
    assert c['global_marker_degeneracy']['distinct_marker_vectors'] == 3
    assert c['linear_zero_weight_degeneracy']['zero_indices_n7'] == [2, 5]
    assert c['function_family']['distinct_maps'] == 27
    assert c['function_family']['rank_distribution'] == {1: 3, 2: 15, 3: 9}
    assert c['d8_counterexample_verification']['marker_all_7_to_0']
    assert c['d8_counterexample_verification']['weighted_changed'] == 12
    assert c['d8_counterexample_verification']['weighted_unchanged'] == 18
    assert c['d8_counterexample_verification']['replacement_only_1_of_27_same']
    assert c['d8_counterexample_verification']['slot_permutation_asymmetry']
    assert c['d8_counterexample_verification']['marker_entry_conflicts_6']
    assert c['history_information_pigeonhole']['bounds'][0]['merged_exist_by_pigeonhole']
    assert c['locality_vs_global_gate']['local_predicate_preserved_by_outside_support_flip']
    assert c['locality_vs_global_gate']['global_gate_kill_witness']
    assert c['slot_equivariance']['local_law_equivariant']
    assert c['slot_equivariance']['row1_only_law_violates_equivariance']
    assert c['function_preservation']['equal_inputs_over_27'] == 1
    assert c['function_preservation']['old_function_in_after_multiset'] is False
    print('F1_FORMAL_TESTS_PASS')


if __name__ == '__main__':
    main()
