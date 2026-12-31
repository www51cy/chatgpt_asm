#!/usr/bin/env python3
"""Assertions for H1 strict structural refutation and inherited gates."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import h1_refutation_checker as h


def main():
    r = h.run()
    assert r['refutation_status'] == 'H1_STRUCTURAL_REFUTATION_PASS', r
    assert r['new_machine_candidate'] is False and r['natural_run'] is False
    assert r['archive_identity_gate']['ok'] is True
    assert r['archive_identity_gate']['rows'] == 320
    assert r['archive_identity_gate']['unique_record_keys'] == 320
    assert r['duplicate_archive_control']['rejected_by_hash'] is True
    assert r['duplicate_archive_control']['unique_keys_if_hash_ignored'] == 8
    assert r['header_malformed_controls']['all_rejected'] is True
    rs = r['relation_schema_closure']
    assert rs['bounds_ok'] and rs['observed_kinds_subset_of_frozen_source_kinds']
    assert rs['frozen_source_kinds_present_in_code']
    assert rs['frozen_relation_identity_schema_universe'] == 3 * 23 * 9 * 81
    assert rs['frozen_field_universe'] == 3 * 102
    ec = r['E1_reachability_closure']
    assert ec['number_of_projected_L_maps_equal_to_T_on_reachable'] == 1
    assert ec['violator_differs'] is True
    ss = r['strict_state_domain_controls']
    assert ss['all_malformed_rejected'] and ss['duplicate_json_key_rejected']
    assert r['m1_m8_assets_present'] is True
    print('H1_TESTS_PASS')


if __name__ == '__main__':
    main()
