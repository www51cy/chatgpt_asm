#!/usr/bin/env python3
"""Assertions for F2 fail-closed checker and inheritance semantics models."""
import gzip, json, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import f2_formal_checker as f


def main():
    r = f.main()
    assert r['status'] == 'F2_FORMAL_CHECKS_PASS', r['status']
    assert r['new_machine_candidate'] is False
    assert r['natural_run'] is False and r['ready_to_run'] is False
    assert r['evidence_gate']['ok'] is True
    assert r['negative_controls']['all_rejected'] is True
    assert all(c['rejected'] for c in r['negative_controls']['cases'])
    a = r['abstract_checks']
    assert a['E1_ALLOC_automorphism']['aut_is_identity_only'] is True
    assert a['E1_ALLOC_automorphism']['E1_equivariance_fails_for_transposition'] is True
    assert a['E2_E3_scheduling_mapping']['capability_iso_with_schedule_renaming'] is True
    assert a['E2_E3_scheduling_mapping']['differs_from_E1_raw_slot_identity'] is True
    assert a['history_right_congruence']['ever_seen_1_cases_length_0_to_8'] == 511
    assert a['history_right_congruence']['two_states_insufficient_for_raw_identity'] is True
    assert a['multi_source_taxonomy']['x_plus_y_input_pairs'] == 729
    assert a['multi_source_taxonomy']['outputs'] == 27
    assert a['multi_source_taxonomy']['preimages_each'] == [27]
    assert a['multi_source_taxonomy']['single_source_slices_injective'] is True
    assert a['multi_source_taxonomy']['joint_recoverable'] is False
    assert a['linear_weight_criterion']['zero_indices_n7'] == [2, 5]
    tb = a['resource_bounds']['tape_bounds']
    assert [x['packed_lower_bits'] for x in tb] == [21, 1286, 20567]
    assert a['resource_bounds']['material_XH_3_live_rows_lower_bits'] == 875
    assert a['resource_bounds']['material_lower_gt_676'] is True
    assert a['inheritance_relation_witnesses']['E1_implies_E2_E3_when_maps_identity'] is True
    assert a['inheritance_relation_witnesses']['E2_does_not_imply_E1_slot_renaming'] is True
    assert a['inheritance_relation_witnesses']['E2_static_capability_does_not_imply_E3_causal'] is True
    assert a['inheritance_relation_witnesses']['E3_functional_equivalence_does_not_imply_E1_state_identity'] is True
    # Fail-closed: corrupt/delete evidence must make overall status FAIL even
    # if abstract model checks still pass.
    raw = json.loads(gzip.decompress(f.D8_GZ.read_bytes()))
    with tempfile.TemporaryDirectory() as tmp:
        for name, mutate in [
            ('empty_marker', lambda d: d.__setitem__('marker_loss', [])),
            ('one_replacement', lambda d: d.__setitem__('replacement_full_maps', d['replacement_full_maps'][:1])),
            ('wrong_weight', lambda d: next(x for x in d['weighted_material_interventions']
                                            if x['changes_formation']).__setitem__('source_base', 12)),
        ]:
            d = json.loads(json.dumps(raw))
            mutate(d)
            p = Path(tmp) / (name + '.json.gz')
            p.write_bytes(gzip.compress(f.canon(d).encode(), mtime=0))
            rr = f.main(p)
            assert rr['status'] == 'F2_FORMAL_CHECKS_FAIL', (name, rr['status'])
            assert rr['evidence_gate']['ok'] is False
        missing = Path(tmp) / 'missing.json.gz'
        rr = f.main(missing)
        assert rr['status'] == 'F2_FORMAL_CHECKS_FAIL'
    print('F2_FORMAL_TESTS_PASS')


if __name__ == '__main__':
    main()
