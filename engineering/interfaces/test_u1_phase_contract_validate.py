"""Tests for the static U1 phase-state contract validator.

These assert structural identity is fully resolved and that each D-adjudicated
BLOCKER has a targeted check. They do NOT declare the contract semantically
complete: the seven contract-revision items remain OPEN until C revises the JSON.
C9.delta is an engineering-check item and is expected PASS once the manifest
replay cross-checks are in place.
"""
import json
import pathlib
import unittest

from u1_phase_contract_validate import validate, D_VERDICT, EXPECTED_IDS

ROOT = pathlib.Path(__file__).resolve().parents[2]
CONTRACT = ROOT / "science/U1_PHASE_STATE_CONTRACT.json"


class ContractValidatorTests(unittest.TestCase):
    def setUp(self):
        contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
        contract["_path"] = str(CONTRACT)
        self.report = validate(contract, ROOT)
        self.by_name = {c["check"]: c for c in self.report["checks"]}

    def test_stage_index_is_41_unique(self):
        self.assertEqual(self.report["stage_count"], 41)
        self.assertEqual(self.by_name["stage_ids_41_unique_in_order"]["status"], "PASS")

    def test_structural_identity_resolves(self):
        # Field/symbol/classification identity and path resolvability must all
        # hold. Blob identity is checked separately below: the authorized
        # C9.delta engineering fix edits incremental_checkpoint.py, so its pinned
        # pre-fix blob is intentionally stale and the contract owner must re-pin.
        for name in ("required_stage_fields_present", "source_refs_resolve",
                     "symbol_tokens_present", "classification_keys_present"):
            self.assertEqual(self.by_name[name]["status"], "PASS", name)
        resolve = self.by_name["source_refs_resolve"]["detail"]
        self.assertEqual(resolve["missing"], [])

    def test_only_authorized_source_blob_delta(self):
        detail = self.by_name["source_refs_identity"]["detail"]
        self.assertEqual(detail["missing"], [])
        self.assertEqual(
            {m["path"] for m in detail["blob_mismatches"]},
            {"engineering/interfaces/incremental_checkpoint.py"})
        self.assertEqual(
            self.report["source_repoint_required"],
            ["engineering/interfaces/incremental_checkpoint.py"])

    def test_eight_blockers_have_targeted_checks(self):
        self.assertEqual(sorted(self.report["blockers"]), sorted([
            "C0.init", "C0.local", "C6.write", "C6.live_child", "C8.seal",
            "C9.capture", "C9.restore", "C9.delta",
        ]))
        targeted = {
            "C0_init_write_set_exhaustive_or_summary",
            "C0_local_keeps_b_in_input_class",
            "C6_write_reads_old_max_nodes_and_len_nodes",
            "C6_live_child_analysis_not_fact_static",
            "C8_seal_reads_old_max_nodes_and_len_nodes",
            "C9_capture_guard_unambiguous",
            "C9_restore_declares_failure_semantics",
            "C9_delta_replay_checks_manifest_semantics",
        }
        self.assertTrue(targeted.issubset(self.by_name))

    def test_contract_revision_items_remain_open(self):
        # C has not revised the JSON; these stay OPEN and are the required
        # revision targets for the next C task.
        for name in ("C0_init_write_set_exhaustive_or_summary",
                     "C0_local_keeps_b_in_input_class",
                     "C6_write_reads_old_max_nodes_and_len_nodes",
                     "C6_live_child_analysis_not_fact_static",
                     "C8_seal_reads_old_max_nodes_and_len_nodes",
                     "C9_capture_guard_unambiguous",
                     "C9_restore_declares_failure_semantics"):
            self.assertEqual(self.by_name[name]["status"], "OPEN", name)

    def test_delta_replay_gap_closed_by_engineering_check(self):
        # After the minimal manifest-check fix this must PASS.
        self.assertEqual(
            self.by_name["C9_delta_replay_checks_manifest_semantics"]["status"],
            "PASS")

    def test_acceptance_matrix_covers_all_stages(self):
        matrix = self.report["acceptance_matrix"]
        self.assertEqual([row["id"] for row in matrix], EXPECTED_IDS)
        self.assertTrue(all(row["d_verdict"] == D_VERDICT[row["id"]] for row in matrix))

    def test_status_is_conditional_open(self):
        self.assertEqual(self.report["status"], "CONDITIONAL_OPEN")


if __name__ == "__main__":
    unittest.main()
