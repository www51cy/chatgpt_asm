#!/usr/bin/env python3
"""Tests for P1 archive-edge audit and one-shot pre-registration package."""
from __future__ import annotations
import gzip, json, sys, tempfile
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import p1_edge_checker as p1


def main():
    res = p1.main()
    assert res['status'] == 'P1_STRICT_GAP_AND_ONE_SHOT_PREREGISTRATION_DELIVERED'
    assert res['natural_run'] is False and res['ready_to_run'] is False
    assert res['new_whole_machine_candidate'] is False
    assert res['native_step_calls'] == 0 and res['fixed_archive_replay_steps'] == 0
    ev = res['evidence_gate']
    assert ev['ok'] is True and ev['pins']['ok'] is True
    assert ev['pins']['file_count'] == 73
    for k, v in ev['engineering_negative_controls'].items():
        assert v is True, (k, v)
    dom = ev['strict_state_controls']
    assert dom['all_d_h1_11_rejected'] and dom['all_extra_type_negatives_rejected']
    assert dom['all_nonfinite_rejected'] and dom['duplicate_key_rejected']
    assert dom['frozen_historyworld_restore_legal']
    scan = res['archive_edge_scan']
    assert scan['total_archive_records'] == 320
    assert scan['within_window_transitions'] == 280
    assert scan['reconstructable_legal_prestates'] == 280
    assert scan['after_states_with_recognized_units'] == 1
    assert scan['prestates_with_recognized_units'] == 1
    assert scan['after_states_with_ge2_ready_complete_units'] == 0
    assert scan['prestates_with_ge2_ready_complete_units'] == 0
    assert scan['archived_legal_edges_hosting_joint_W_consumer'] == 0
    chain = res['m8_chain_completeness']
    assert chain['chain_steps'] == 9
    assert chain['entries_with_complete_state_fields'] == 0
    assert chain['base24_production_records'] == 6
    assert chain['complete_prestate_available'] is False
    pre = res['prestate_preflight']
    assert pre['ok'] and pre['checkpoint_roundtrip'] and pre['product_cells_all_HOLE']
    assert pre['units'] == [0, 12] and pre['P'] == [0, 2, 2] and pre['Q'] == [1, 1, 0]
    pkg = res['pre_registration_package']
    assert pkg['status'] == 'PRE_REGISTRATION_FOR_SEPARATE_A_USER_AUTHORIZATION_NOT_READY_TO_RUN'
    assert pkg['authorization_token_required'] is True
    assert pkg['unauthorized_call_rejected_before_step'] is True
    assert pkg['budget']['max_native_legacy_steps'] == 1
    assert pkg['budget']['max_total_native_steps'] == 1
    assert pkg['budget']['no_retry'] is True
    assert pkg['budget']['prestate_reset_forbidden'] is True
    assert pkg['budget']['reuse_old_68488_budget'] is False
    assert pkg['budget']['candidate_max_write_cells'] == 28
    assert len(pkg['stop_conditions']) >= 6 and len(pkg['acceptance_criteria']) >= 6
    ref = res['bounded_refutation']
    assert ref['existing_archive_has_complete_legal_edge_for_joint_W'] is False
    assert ref['m8_archived_chain_has_complete_state_edge'] is False
    assert ref['zero_native_legal_edge_deliverable_possible_from_fixed_evidence'] is False
    assert ref['not_general_impossibility'] is True
    # D-O1-03 regression: main-level loader with missing and first-row-only
    # archives returns structured failure, never FileNotFoundError.
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        missing = p1.main_with_archive(td / 'missing.gz')
        assert missing['status'] == 'P1_ARCHIVE_GATE_FAIL'
        assert missing['archive_gate']['error'] == 'archive_missing'
        first = td / 'first.jsonl.gz'
        with gzip.open(p1.ARCHIVE, 'rt') as f:
            line = f.readline()
        with gzip.open(first, 'wt', encoding='utf-8') as f:
            f.write(line)
        first_res = p1.main_with_archive(first)
        assert first_res['status'] == 'P1_ARCHIVE_GATE_FAIL'
        assert first_res['archive_gate']['ok'] is False
    json.loads(json.dumps(res, allow_nan=False))
    print('P1_TESTS_PASS')


if __name__ == '__main__':
    main()
