#!/usr/bin/env python3
"""Tests for L1 synthetic material/consumer prototype and bounded capacity checker."""
from __future__ import annotations
import json, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import l1_consumer_checker as l1


def main():
    res = l1.main()
    assert res['status'] == 'L1_MATERIAL_CONSUMER_PROTOTYPE_AND_CAPACITY_BOUND_DELIVERED'
    assert res['natural_run'] is False and res['ready_to_run'] is False
    assert res['new_whole_machine_candidate'] is False
    assert res['native_step_calls'] == 0 and res['fixed_archive_replay_steps'] == 0
    assert res['synthetic_fixture_overlays'] == 54
    ev = res['evidence_gate']
    assert ev['ok'] is True and ev['pins']['ok'] is True
    assert ev['pins']['file_count'] == 37
    assert all(ev['engineering_negative_controls'].values())
    dom = ev['k1_strict_state_controls']
    assert dom['valid_base_restored'] and dom['all_d_h1_11_rejected']
    assert dom['all_extra_type_negatives_rejected']
    assert dom['all_nonfinite_rejected'] and dom['duplicate_key_rejected']
    assert dom['deep_freeze_isolated'] and dom['frozen_historyworld_restore_legal']
    lay = res['layout_resource_analysis']
    assert lay['inventory_cells_per_row'] == 92
    assert lay['seven_unit_layout_count'] == 36
    assert lay['canonical_seven_unit_layouts_without_marker_overlap'] == 1
    assert lay['canonical_layout']['bases'] == [0, 12, 24, 36, 48, 60, 72]
    assert lay['canonical_layout']['free_cells_outside_units_and_markers'] == [90, 91]
    assert lay['canonical_free_cell_trit_values'] == 9
    assert lay['noncanonical_seven_unit_layouts_total'] == 35
    assert lay['noncanonical_seven_unit_layouts_with_product_marker_overlap'] == 35
    assert lay['max_units_with_side9_block']['count'] == 6
    assert lay['max_units_with_side6_block']['count'] == 6
    assert lay['R_recompute_material_cell_scans'] == 184
    assert lay['Z_required_states'] == 27 and lay['R_required_states'] == 27
    proto = res['prototype']
    assert proto['side_block_cells'] == list(range(72, 81))
    assert proto['side_layout']['P'] == [72, 73, 74]
    assert proto['side_layout']['Z'] == [75, 76, 77]
    assert proto['side_layout']['R'] == [78, 79, 80]
    assert proto['cost_accounting_abstract_not_D04']['explicit_material_access_ops_excluding_scan'] == 37
    for key in ('R200', 'R100'):
        p = proto[key]
        assert p['variations'] == 27 and p['all_ok'] is True
        assert p['distinct_P'] == 1
        assert p['distinct_Z'] == 27
        assert p['distinct_q_x_plus_y'] == 27
        assert p['distinct_downstream_product'] == 27
        assert p['distinct_downstream_P_only_product'] == 1
        assert p['recognized_before_set'] == [[0, 12, 24]]
        assert p['recognized_after_set'] == [[0, 12, 24, 36]]
        assert p['downstream_bases'] == [36]
        assert p['downstream_writes_per_variation'] == [9]
        assert p['all_old_units_unchanged_except_markers'] is True
        assert p['all_old_units_still_recognized'] is True
        assert p['all_states_legal'] is True
        assert p['all_checkpoint_roundtrip'] is True
        assert all(p['negative_controls'].values())
    det = res['determination']
    assert 'not a general 92-grid-expansion conclusion' in det['bounded_resource_bound']
    assert 'no natural-history claim' in det['synthetic_construction']
    # Direct prototype negative controls with wrong R/P/Z.
    built = l1.build_material((2, 0, 0), (1, 1, 1), (1, 1, 1))
    bad = list(built['mat']); bad[l1.Z_CELLS[0]] = l1.m8.HOLE
    assert l1.consumer_relation(tuple(bad), expected_R=(2, 0, 0))['ok'] is False
    bad = list(built['mat']); bad[l1.R_CELLS[0]] = (bad[l1.R_CELLS[0]] + 1) % 3
    assert l1.consumer_relation(tuple(bad))['ok'] is False
    ok = l1.consumer_relation(built['mat'], expected_R=(2, 0, 0))
    assert ok['ok'] and ok['recognized_after'] == [0, 12, 24, 36]
    # Strict JSON serializable, no nonfinite values.
    json.loads(json.dumps(res, allow_nan=False))
    print('L1_TESTS_PASS')


if __name__ == '__main__':
    main()
