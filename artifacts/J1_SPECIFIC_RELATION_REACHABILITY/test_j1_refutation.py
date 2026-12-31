#!/usr/bin/env python3
"""Assertions for J1 specific relation refutation and strict domain/evidence controls."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import j1_refutation_checker as j


def main():
    r = j.main()
    assert r['status'] == 'J1_SPECIFIC_RELATION_REFUTATION_PASS', r
    assert r['new_machine_candidate'] is False
    assert r['natural_run'] is False and r['ready_to_run'] is False
    c = r['selected_relation']['cardinality']
    assert c['source_single_states'] == 27
    assert c['two_source_pairs'] == 729
    assert c['rule_word_states'] == 27
    assert c['injective_possible_by_cardinality'] is False
    assert c['min_max_preimage_size'] == 27
    assert c['required_carrier_states'] == 729
    assert c['required_trits_log3'] == 6
    assert r['selected_relation']['x_plus_y_collision_classes'] == 27
    assert r['selected_relation']['x_plus_y_preimage_sizes'] == [27]
    assert r['selected_relation']['m8_zero_indices_0based'] == [2, 5]
    ae = r['archive_evidence']
    assert ae['archive']['ok'] and ae['archive']['rows'] == 320 and ae['archive']['unique_keys'] == 320
    assert ae['all_pins_ok'] and ae['m1_m8_dirs_nonempty']
    assert r['empty_evidence_root_control']['ok'] is False
    dom = r['strict_state_controls']
    assert dom['valid_base_restored']
    assert dom['all_state_negatives_rejected']
    assert len(dom['state_negative_controls']) == 11
    assert all(not x['accepted'] for x in dom['state_negative_controls'])
    assert dom['all_nonfinite_rejected'] and dom['duplicate_key_rejected']
    assert dom['deep_freeze_isolated']
    se = r['exact_schema_evidence']
    assert se['equals_4347'] and se['archive_distinct_schema_keys'] == 217
    assert se['keys_multiple_payloads'] == 48
    assert se['archive_offered'] == 964 and se['archive_accepted'] == 355
    print('J1_TESTS_PASS')


if __name__ == '__main__':
    main()
