#!/usr/bin/env python3
"""Tests for U1H3 zero-native fixed complete original-history checker."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import u1h3_checker as u


def main():
    res = u.main()
    assert res["status"] == "U1H3_FIXED_HISTORY_PRODUCT_TO_EXECUTABLE_FUNCTIONAL_ORGANIZATION_VERIFIED_BOUNDED"
    assert res["natural_run"] is False and res["ready_to_run"] is False
    assert res["native_step_calls"] == 0
    assert res["synthetic_fixtures"] == 0
    assert res["old_algebra_rerun"] is False
    assert res["evidence_pins"]["ok"] is True
    inv = res["inventory"]
    p = inv["primary_selected_original"]
    assert p["all_ok"]
    assert p["completeness"]["states_lines"] == 68488
    assert p["completeness"]["states_contiguous_ticks"] is True
    assert p["completeness"]["attempt_lines"] == 136976
    assert p["completeness"]["events_trace_rows"] == 34877
    assert p["completeness"]["births"] == 14
    assert p["completeness"]["alternate_branch_events"] == 0
    assert p["completeness"]["status_alternate"] == 0
    assert p["completeness"]["start_next_tick"] == 0
    assert p["completeness"]["end_next_tick"] == 68488
    d = inv["existing_derived_crosslink"]
    assert d["all_ok"]
    assert d["result"]["births"] == 14 and d["result"]["firstfills"] == 1290
    assert d["result"]["units_executed"] == 0
    assert d["births_csv_rows"] == 14
    assert d["result"]["source_sha256"]["states.jsonl"] == "7b2eb6c28c29c7416a2de4441817f18fae1e911df0412a53ba7501fec3f0e841"
    assert d["result"]["source_sha256"]["events.json"] == "d90db4e7d6fbdf3d8872b9af4feb94d2ef0dd34aa0211f6ff613258225dbf168"
    assert inv["existing_fixed_fixture_originals_inventory_only"]["all_ok"]
    ri = res["run200_integrity"]
    assert ri["all_ok"] and ri["manifest_ok"] and ri["raw_hashes_ok"]
    assert ri["alternate_branch_events"] == 0
    assert ri["raw_hashes"]["states.jsonl"] == "7b2eb6c28c29c7416a2de4441817f18fae1e911df0412a53ba7501fec3f0e841"
    assert ri["raw_hashes"]["attempts.jsonl"] == "fcd418c38b7389dce055f096f21bdd6aaedf50f34684dc0cbf086bc524f90002"
    ab = res["all_births_program_construction"]
    assert ab["all_ok"]
    assert ab["births_count"] == 14
    assert ab["all_14_children_alloc_empty"]
    assert ab["all_14_programs_written_by_sole_parent_44cells"]
    for row in ab["summary"]:
        assert row["unique_cells_written"] == 44
        assert row["sole_writer_is_parent"]
        assert row["all_cells_match_birth_program"]
        assert row["alloc_all_none"]
    c7 = res["candidate_child7_product_builds_READ_and_preserves_shared_loop"]
    assert c7["all_ok"]
    assert c7["alloc_tick"] == 22674 and c7["birth_tick"] == 23055
    assert c7["alloc_node_all_none"] and c7["alloc_node_live"] is False
    assert c7["pc0_parent"]["word"] == [1, 2, 0, 1]
    assert c7["pc0_parent"]["decoded"] == [5, 1]
    assert c7["pc0_child"]["word"] == [0, 1, 0, 1]
    assert c7["pc0_child"]["decoded"] == [1, 1]
    assert [d["pc"] for d in c7["program_comparison"]["diff_words"]] == [0, 8, 9]
    assert c7["program_comparison"]["shared_word_count"] == 8
    assert c7["first_child_trace_after_birth"]["tick"] == 23056
    assert c7["first_child_trace_after_birth"]["pc"] == 0
    assert c7["first_child_trace_after_birth"]["op"] == 1
    assert c7["first_child_trace_after_birth"]["arg"] == 1
    assert c7["child_postbirth_trace_count"] == 1152
    assert len(c7["child_births"]) == 1 and c7["child_births"][0][1] == 24230
    assert c7["parent_postbirth_trace_count"] == 445
    assert c7["parent_live_at_23853"] is True
    assert c7["parent_present_at_23854_after_halt"] is False
    assert len(c7["child_shared_instruction_pcs_executed"]) >= 3
    c9 = res["candidate_child9_product_builds_new_pc0_selfwrite_and_descendants"]
    assert c9["all_ok"]
    assert c9["alloc_tick"] == 24992 and c9["birth_tick"] == 25793
    assert c9["alloc_node_all_none"] and c9["alloc_node_live"] is False
    assert c9["provenance"]["program_write_entries"] == 46
    assert c9["provenance"]["unique_cells_written"] == 44
    assert c9["provenance"]["sole_writer_is_parent"]
    assert c9["provenance"]["last_write_per_cell_matches_birth_program"]
    assert c9["pc0_parent"]["word"] == [0, 1, 1, 2]
    assert c9["pc0_parent"]["decoded"] == [1, 5]
    assert c9["pc0_child"]["word"] == [0, 2, 1, 0]
    assert c9["pc0_child"]["decoded"] == [2, 3]
    assert c9["program_comparison"]["diff_cell_count"] == 16
    assert c9["program_comparison"]["diff_word_count"] == 10
    assert c9["program_comparison"]["shared_word_count"] == 1
    chain = c9["product_to_child_cell49_chain"]
    assert chain["parent_own_49_at_25582"] == 1
    assert chain["child_49_at_25582"] == 2
    assert chain["trace_25582"][0]["pc"] == 9 and chain["trace_25582"][0]["op"] == 2
    assert chain["trace_25582"][0]["ptr"] == 49
    assert chain["prov_25582_ptr49"][0]["new"] == 2
    assert c9["writes_where_source_differs_from_parent_same_cell_count"] == 16
    assert c9["first_child_trace_after_birth"]["tick"] == 25794
    assert c9["first_child_trace_after_birth"]["op"] == 2
    assert c9["first_child_trace_after_birth"]["arg"] == 1
    assert c9["child_mem0_at_birth"] == 2
    assert c9["child_mem0_after_first_trace"] == 0
    sw = c9["selfwrites_all_25794"][0]
    assert sw["band"] == "content" and sw["old"] == 2 and sw["new"] == 0 and sw["changed"] == 1
    assert c9["child_postbirth_trace_count"] == 3258
    assert [b[1] for b in c9["child_births"]] == [26182, 32624]
    assert [b[3] for b in c9["child_births"]] == [10, 11]
    assert c9["parent_postbirth_trace_count"] == 802
    assert c9["parent_present_at_27317"] and not c9["parent_present_at_27318_after_halt"]
    assert c9["child_live_at_27318"]
    v = res["verdict"]
    assert v["all_ok"]
    assert v["fixed_complete_original_history_verified"]
    assert v["product_to_successor_executable_program_material_verified"]
    assert v["changed_instruction_executed_and_consumed_verified"]
    assert v["old_function_locally_preserved_verified"]
    assert v["bounded_positive_fixed_history_evidence"]
    assert v["natural_lineage_or_minimal_U1R_strong_L4"] is False
    assert v["stage9_stage10"] == "not_passed"
    assert v["status_label"] == "U1H3_FIXED_HISTORY_PRODUCT_TO_EXECUTABLE_FUNCTIONAL_ORGANIZATION_VERIFIED_BOUNDED"
    assert len(res["falsifiable_predictions"]) == 5
    assert res["boundaries"]["not_natural_lineage"]
    assert res["boundaries"]["not_current_U1R_native"]
    assert res["boundaries"]["stage9_10_not_passed"]
    assert res["boundaries"]["no_new_synthetic_fixture"]
    assert res["boundaries"]["no_counterfactual_rerun"]
    result_file = HERE / "u1h3_result.json"
    if result_file.exists():
        assert json.loads(result_file.read_text()) == json.loads(json.dumps(res))
    json.loads(json.dumps(res, allow_nan=False))
    print("U1H3_TESTS_PASS")


if __name__ == "__main__":
    main()
