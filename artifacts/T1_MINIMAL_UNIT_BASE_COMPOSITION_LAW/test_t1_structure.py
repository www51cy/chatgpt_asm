#!/usr/bin/env python3
"""Tests for T1 structural composition-law checker."""
from __future__ import annotations
import json, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import t1_structure_checker as t1


def main():
    res = t1.main()
    assert res['status'] == 'T1_BASE_COMPOSITION_LAW_STRUCTURAL_CHARACTERIZATION_DELIVERED'
    assert res['natural_run'] is False and res['ready_to_run'] is False
    assert res['native_step_calls'] == 0
    assert res['evidence_pins']['ok'] is True
    assert len(res['evidence_pins']['files']) == 10
    a = res['abstract_composition_law']
    assert a['abstract_carrier_declared_classes'] == 9
    assert a['joint_consumer_injective'] is True
    assert a['single_channel_projection_injective'] is False
    assert a['single_channel_kernel_fibers'] == {
        '0': [[0, 0], [0, 1], [0, 2]],
        '1': [[1, 0], [1, 1], [1, 2]],
        '2': [[2, 0], [2, 1], [2, 2]],
    }
    assert a['old_function_preserved_after_source_clear'] is True
    assert a['direct_source_reader_unavailable_after_clear'] is True
    assert a['combine_preserves_first_old_projection'] is True
    assert a['combine_adds_second_new_contribution'] is True
    assert a['recursive_formation_consumer_closure'] is True
    assert a['reentry_state_count'] == 9
    assert a['single_ternary_channel_impossible_by_cardinality'] is True
    assert a['minimal_ternary_channels_for_joint_pair'] == 2
    assert a['abstract_law_satisfies_five_properties'] is True
    assert res['retention_path']['ok'] is True
    th = res['structural_theorems']
    assert set(th) == {'factorization_kernel', 'retention_path', 'joint_coexistence', 'recursive_accumulation'}
    b = res['boundaries']
    assert b['not_machine_implementation'] and b['no_native_or_synthetic_fixture']
    assert b['abstract_witness_not_natural'] and b['no_92grid_conclusion']
    assert b['stage9_10_not_passed']
    json.loads(json.dumps(res, allow_nan=False))
    print('T1_TESTS_PASS')


if __name__ == '__main__':
    main()
