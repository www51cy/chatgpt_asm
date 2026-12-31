#!/usr/bin/env python3
"""Tests for K1 fixed-evidence reachability/consumer checker (zero new step)."""
from __future__ import annotations
import json, sys, tempfile
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import k1_contribution_checker as k1


def main():
    res = k1.main()
    assert res['status'] == 'K1_CONDITIONAL_REFUTATION_AND_REACHABILITY_GAP_DELIVERED'
    assert res['native_step_calls'] == 0
    assert res['fixed_archive_replay_steps'] == 0
    assert res['natural_run'] is False
    assert res['ready_to_run'] is False
    assert res['new_machine_candidate'] is False
    # Evidence gates bind actual files and hashes; missing/unrelated/empty fail.
    ev = res['evidence_gate']
    assert ev['ok'] is True
    assert ev['archive']['ok'] is True and ev['archive']['rows'] == 320
    assert ev['archive']['unique_keys'] == 320
    assert ev['m1_m8_binding']['ok'] is True
    assert all(s['ok'] and s['audit_ok'] and s['result_ok']
               for s in ev['m1_m8_binding']['stages'])
    for k, v in ev['engineering_negative_controls'].items():
        if isinstance(v, dict):
            assert v['ok'] is True, (k, v)
    # Direct engineering negative controls: missing archive is structured FAIL.
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        missing = k1.archive_reachability(td / 'missing.gz')
        assert missing['ok'] is False and 'error' in missing
        assert missing['error'] == 'archive_missing'
        ev_empty = k1.evidence_root_check(td / 'empty')
        assert ev_empty['ok'] is False
        rel = str((k1.SCI / 'D_M1_FFFM_INDEPENDENT_AUDIT.md').relative_to(k1.ROOT))
        target = td / 'fake' / rel
        target.parent.mkdir(parents=True)
        target.write_text('unrelated replacement text', encoding='utf-8')
        ev_fake = k1.evidence_root_check(td / 'fake')
        assert ev_fake['ok'] is False
        assert ev_fake['files'][rel]['sha_ok'] is False
    # Strict JSON/state/frozen controls.
    dom = res['embedded_engineering_controls']
    assert dom['valid_base_restored'] is True
    assert dom['all_d_h1_11_rejected'] is True
    assert len(dom['d_h1_11_state_negatives']) == 11
    assert dom['all_extra_type_negatives_rejected'] is True
    assert dom['all_nonfinite_rejected'] is True
    assert dom['duplicate_key_rejected'] is True
    assert dom['deep_freeze_isolated'] is True
    assert dom['frozen_historyworld_restore_legal'] is True
    # Reachability: cancellation R occur at archived runtime-condition level,
    # but not in existing M8 two-source formation chain.
    reach = res['archive_reachability']
    assert reach['ok'] is True
    assert reach['distinct_R_count'] == 26
    assert reach['cancellation_counts'] == {'R=(2,0,0)': 1, 'R=(1,0,0)': 28}
    hits200 = reach['cancellation_hits']['R=(2,0,0)']
    assert len(hits200) == 1 and hits200[0]['tick'] == 2246
    chain = res['m8_chain_evidence']
    assert chain['dual_source_count'] == 1
    assert chain['dual_source_formation_events'][0]['new_p'] == [1, 0, 2, 2]
    assert chain['cancellation_R_in_chain_runtime_operands'] is False
    assert chain['runtime_operands'] == [[2, 1, 0], [2, 1, 1], [2, 2, 0], [2, 2, 2]]
    det = res['reachability_determination']
    assert det['runtime_R_condition_observed_in_archived_legacy_transitions']['observed_boolean'] is True
    assert det['existing_M8_recorded_two_source_formation']['event_count'] == 1
    assert 'UNOBSERVED_EVIDENCE_GAP' in det['actual_M8_two_source_formation_and_consumer_at_cancellation_R']
    # Algebra and D J1 independent cross-check.
    alg = res['algebra_analysis']
    assert alg['evaluated_R_times_coefficient_pairs'] == 19683
    assert alg['groups_match_D_J1_expected'] is True
    groups = {g['rank_A_R']: g for g in alg['groups_rank_A_product_pairs_Pstates_minmax']}
    assert [groups[r]['R_count'] for r in range(4)] == [1, 2, 6, 18]
    assert [groups[r]['distinct_product_pairs'] for r in range(4)] == [1, 9, 81, 729]
    assert [groups[r]['max_distinct_pairs_per_P'] for r in range(4)] == [1, 3, 9, 27]
    cc = alg['cancellation_cases']
    assert cc['R=(2,0,0)']['distinct_varied_source_products'] == 27
    assert cc['R=(2,0,0)']['distinct_P_formed'] == 1
    assert cc['R=(2,0,0)']['formed_P_value'] == [2, 1, 0]
    assert cc['R=(1,0,0)']['distinct_varied_source_products'] == 27
    assert cc['R=(1,0,0)']['distinct_P_formed'] == 1
    assert cc['R=(1,0,0)']['formed_P_value'] == [1, 1, 0]
    kern = alg['coefficient_kernel_summary']
    assert kern['source0_complete_cancellation_R'] == [[2, 0, 0]]
    assert kern['source1_complete_cancellation_R'] == [[1, 0, 0]]
    assert kern['source0_kernel_dim_counts'] == {'0': 18, '1': 6, '2': 2, '3': 1}
    assert kern['source1_kernel_dim_counts'] == {'0': 18, '1': 6, '2': 2, '3': 1}
    prod = alg['product_only_sensitivity']
    assert prod['interventions'] == prod['changed'] == 8748
    assert prod['outputs'] == 27 and prod['fiber_sizes'] == [27]
    assert prod['recover_y_given_P_and_x'] == 729
    obs = alg['actual_consumer_observability']
    assert obs['R(2, 0, 0)'] == {'distinct_P': 27, 'distinct_P_x': 729,
                                'distinct_P_y': 27, 'distinct_P_x_y': 729,
                                'total_coefficient_pairs': 729}
    assert obs['R(1, 0, 0)'] == {'distinct_P': 27, 'distinct_P_x': 27,
                                'distinct_P_y': 729, 'distinct_P_x_y': 729,
                                'total_coefficient_pairs': 729}
    cross = res['d_j1_crosscheck']
    for k, v in cross.items():
        if k != 'd_j1_archived_two_source_events':
            assert v is True, (k, v)
    cons = res['consumer_refutation']
    assert cons['ok'] is True
    assert cons['theorem']['id'] == 'K1-P-ONLY-CONSUMER'
    assert len(cons['theorem']['required_changes_any_one_or_more']) == 4
    # Result is strict JSON serializable without non-finite numbers.
    json.loads(json.dumps(res, allow_nan=False))
    print('K1_TESTS_PASS')


if __name__ == '__main__':
    main()
