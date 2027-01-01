#!/usr/bin/env python3
"""Tests for U1H2 zero-native fixed-history checker."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import u1h2_checker as u


def main():
    res = u.main()
    assert res["status"] == "U1H2_L3_TO_L4_ENTRY_CANDIDATE_AND_STRONG_L4_GAP_VERIFIED"
    assert res["natural_run"] is False and res["ready_to_run"] is False
    assert res["native_step_calls"] == 0
    assert res["synthetic_fixtures"] == 0
    assert res["old_algebra_rerun"] is False
    assert res["evidence_pins"]["ok"] is True
    ai = res["archive_integrity"]
    assert ai["ok"] and ai["g0_rows"] == 320 and ai["g1_rows"] == 320
    assert ai["unique_keys"] == [320, 320]
    assert ai["g1_after_digest_matches_image_all"]
    assert ai["g1_block_after_before_continuity"]
    assert ai["g1_history_equals_previous_pre_rel_all"]
    assert ai["g1_blocks"] == 40
    assert ai["g0_logical_sha256"] == "f176b136956e3afe1020589e0d25fadd0a5d796b84e424739deb222d57e234ae"
    assert ai["g1_logical_sha256"] == "519b0ad2ba027f3aaaaa5a7f233427808ce6cf781aeae931a89763293747fa80"
    s = res["classification_summary"]
    assert s["accepted_relations"] == 355
    assert s["accepted_relations_with_nonempty_history_causes"] == 355
    assert s["changed_accepted_writes_nested"] == 309
    assert s["changed_accepted_field_events_unique"] == 154
    assert s["same_value_accepted_writes_nested"] == 558
    assert s["same_value_accepted_field_events_unique"] == 224
    assert s["distinct_new_material_events_count"] == 41
    assert len(s["pure_same_value_activation_records"]) == 4
    assert {r["tick"] for r in s["pure_same_value_activation_records"]} == {40885, 360, 2242, 4504}
    succ = res["successor_and_rule_window_analysis"]
    assert succ["direct_successor_read_count"] == 15
    assert len({
        (e["source_record_index"], tuple(e["field"]))
        for e in succ["direct_successor_read_events"]
    }) == 10
    assert succ["rule_window_persist_count"] == 1
    assert succ["rule_window_persist_events"][0]["source_tick"] == 4449
    assert succ["rule_window_persist_events"][0]["field"] == [0, 9]
    assert succ["rule_window_persist_events"][0]["successor_tick"] == 4450
    st = res["status_enabling_analysis"]
    assert st["status_enabling_events_count"] == 2 and st["all_ok"]
    B = res["instance_B_firstfill_cycle_not_strong_L4"]
    assert B["all_ok"]
    assert B["G1_355"]["firstfill"] == [[1, 0, 2]]
    assert B["G1_357"]["cause_actor0_addr56"] == [[[1, 9], 2, 1]]
    assert B["G1_357"]["same_value_write_only_for_child"]
    assert B["G1_360"]["relation_changes"] == []
    assert B["G1_360"]["history_reset_differences"] == []
    assert B["G1_360"]["pure_same_value_activation"]
    assert B["G1_358"]["numerical_recurrence_of_355_value"]
    assert B["G0_355_same_firstfill"] and B["G0_355_write_child9_2"]
    A = res["instance_A_rule_window_successor_and_halt_gap"]
    assert A["all_ok"]
    assert A["G1_4449"]["word_pre"] == [0, 0, 0, 1]
    assert A["G1_4449"]["word_after"] == [1, 0, 0, 1]
    assert A["G1_4450"]["set0_addresses"] == [0, 44]
    assert A["G1_4450"]["after_P0"] == 17
    assert A["G1_4450"]["after_S_row0"] == 3
    assert A["G1_result_witness_4450_field0_9"][0]["effect_lost"] == [[[0, 2], 17], [[0, 4], 1]]
    assert A["no_later_accepted_or_offered_relations_after_4450"]
    assert A["P0_17_persists_base_and_history_but_unconsumed"]
    assert A["D_correction_G0_G1_differences"]["G0_after_4449_P0"] == 1
    assert A["D_correction_G0_G1_differences"]["G1_after_4449_P0"] == 0
    assert A["D_correction_G0_G1_differences"]["G0_4450_firstfill"] == [[2, 1, 0]]
    assert A["D_correction_G0_G1_differences"]["G1_4450_firstfill"] == []
    assert A["D_correction_G0_G1_differences"]["G0_4450_child_material_0_1"] == [1, 0]
    assert A["D_correction_G0_G1_differences"]["G1_4450_child_material_0_1"] == [0, 3]
    C = res["instance_C_candidate_38081_compat"]
    assert C["all_ok"]
    assert C["tick2244_write_child0"]["causes_actor0_addr56"] == [[[0, 4], 2, 0]]
    assert C["tick2244_write_child0"]["after_child_field1_9"] == 0
    assert C["tick2245_SEAL"]["SEAL_causes"] == [[[1, 9], 2, 0]]
    assert C["tick2245_SEAL"]["child_S_pre"] == 1
    assert C["tick2245_SEAL"]["child_S_after"] == 2
    assert C["tick2245_SEAL"]["history_reset_after_row1_E_S"] == [1, 1]
    assert C["tick2245_SEAL"]["history_reset_after_row1_BORN"] == 0
    assert C["tick2246_child_first_processing"]["relation_changes"] == [
        [[0, 4], 2, 1], [[1, 2], 0, 1], [[1, 4], 0, 2]
    ]
    assert C["tick2247_child_self_delta"]["accepted_actor1"] == [
        {"address": 88, "kind": "NEXT0", "writes": [[[1, 2], 2]]}
    ]
    assert C["tick2248_child_sustained"]["relation_changes"] == [
        [[1, 2], 2, 3], [[1, 4], 2, 0]
    ]
    assert C["tick2248_child_sustained"]["child_S_after_window"] == 2
    assert C["program_window_retained_to_window_end"]
    assert C["child_writes_only_registers"]
    assert C["no_external_consumer_of_child_P0_R0"]
    assert C["G0_counterpart"]["G0_2241_seal_row1"]
    assert C["G0_counterpart"]["G0_after_2241_row1_S"] == 2
    assert C["G0_counterpart"]["G0_2242_actor1_accepted_count"] >= 1
    v = res["verdict"]
    assert v["all_ok"]
    assert v["L3_history_differential_activation_confirmed"]
    assert v["L3_only_same_value_confirmed"]
    assert v["L3_plus_local_new_productive_write_confirmed"]
    assert v["L4_entry_candidate_confirmed_in_archive"]
    assert v["strong_L4_mechanism_formation_confirmed"] is False
    assert v["strong_L4_status"] == "STRONG_L4_NO_NEW_INCREMENT_NEGATIVE_PAUSE"
    assert "strong_L4_evidence_gap" in v and v["strong_L4_evidence_gap"]
    assert len(res["falsifiable_predictions"]) == 5
    assert res["boundaries"]["not_natural_lineage"]
    assert res["boundaries"]["no_92grid_expansion"]
    assert res["boundaries"]["no_auto_native_or_synthetic"]
    result_file = HERE / "u1h2_result.json"
    if result_file.exists():
        assert json.loads(result_file.read_text()) == json.loads(json.dumps(res))
    json.loads(json.dumps(res, allow_nan=False))
    print("U1H2_TESTS_PASS")


if __name__ == "__main__":
    main()
