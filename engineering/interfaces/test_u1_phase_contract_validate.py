"""Tests for the static U1 phase-state contract validator.

Two layers:

* Real-contract structural tests: the 41-stage index, the per-ref completeness,
  path resolution, symbol definitions, classification, the eight blockers'
  targeted checks, and the acceptance matrix. These do NOT lock which specific
  checks are OPEN nor the exact stale-pin path -- C may revise/re-pin any of them.

* Independent correct/wrong samples: for each strengthened check a deep copy of
  the contract is mutated into a *correct* shape (check must PASS) and a *wrong*
  shape (check must OPEN). ``delta_evidence`` is exercised against synthetic
  roots with and without the required production guards / regression tests.

They do NOT declare the contract semantically complete: the contract-revision
items remain OPEN until C revises the JSON.
"""
import copy
import json
import pathlib
import tempfile
import unittest

from u1_phase_contract_validate import (
    validate, delta_evidence, D_VERDICT, EXPECTED_IDS,
)

ROOT = pathlib.Path(__file__).resolve().parents[2]
CONTRACT = ROOT / "science/U1_PHASE_STATE_CONTRACT.json"


def _load_contract():
    contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
    contract["_path"] = str(CONTRACT)
    return contract


def _run(mutator=None):
    contract = _load_contract()
    if mutator is not None:
        mutator(contract)
    report = validate(contract, ROOT)
    return report, {c["check"]: c for c in report["checks"]}


def _stage(contract, sid):
    return next(s for s in contract["stages"] if s["id"] == sid)


def _append_read(stage, field, source):
    stage.setdefault("read_set", []).append({"field": field, "source": dict(source)})


class RealContractStructureTests(unittest.TestCase):
    def setUp(self):
        self.report, self.by_name = _run()

    def test_stage_index_is_41_unique(self):
        self.assertEqual(self.report["stage_count"], 41)
        self.assertEqual(self.by_name["stage_ids_41_unique_in_order"]["status"], "PASS")

    def test_structural_identity_is_complete(self):
        # Every field ref carries path+blob, every path resolves, every symbol
        # resolves to an actual definition, and classification keys are present.
        for name in ("source_refs_complete", "source_refs_resolve",
                     "symbol_definitions_present",
                     "classification_keys_present"):
            self.assertEqual(self.by_name[name]["status"], "PASS", name)
        self.assertEqual(self.by_name["source_refs_complete"]["detail"]["incomplete"], [])

    def test_eight_blockers_have_targeted_checks(self):
        self.assertEqual(sorted(self.report["blockers"]), sorted([
            "C0.init", "C0.local", "C6.write", "C6.live_child", "C8.seal",
            "C9.capture", "C9.restore", "C9.delta",
        ]))
        targeted = {
            "C0_init_write_set_exhaustive_or_summary",
            "C0_local_input_class_is_residue_and_bitlen",
            "C6_write_reads_old_max_nodes_and_len_nodes",
            "C6_live_child_analysis_not_fact_static",
            "C8_seal_reads_old_max_nodes_and_len_nodes",
            "C9_capture_guard_double_negation",
            "C9_restore_declares_failure_semantics",
            "C9_delta_replay_checks_manifest_semantics",
        }
        self.assertTrue(targeted.issubset(self.by_name))

    def test_acceptance_matrix_covers_all_stages(self):
        matrix = self.report["acceptance_matrix"]
        self.assertEqual([row["id"] for row in matrix], EXPECTED_IDS)
        self.assertTrue(all(row["d_verdict"] == D_VERDICT[row["id"]] for row in matrix))

    def test_status_matches_open_checks(self):
        # Invariant, not a locked verdict: CONDITIONAL_OPEN iff some check is OPEN.
        expected = "CONDITIONAL_OPEN" if self.report["open_checks"] else "STRUCTURAL_PASS"
        self.assertEqual(self.report["status"], expected)

    def test_delta_pass_bound_to_test_evidence(self):
        self.assertEqual(
            self.by_name["C9_delta_replay_checks_manifest_semantics"]["status"], "PASS")


class CorrectWrongSampleTests(unittest.TestCase):
    """Each strengthened check has an independent correct (PASS) and wrong (OPEN)
    sample built by mutating a deep copy of the contract."""

    def _source_of_first_ref(self, contract):
        for s in contract["stages"]:
            for e in (s.get("read_set") or []):
                if isinstance(e, dict) and e.get("source"):
                    return e["source"]
        raise AssertionError("no source ref found")

    def test_c0_local_input_class_residue_and_bitlen(self):
        src = self._source_of_first_ref(_load_contract())

        def correct(c):
            st = _stage(c, "C0.local")
            _append_read(st, "n mod 2187", src)
            _append_read(st, "b", src)

        _, ok = _run(correct)
        self.assertEqual(ok["C0_local_input_class_is_residue_and_bitlen"]["status"], "PASS")

        # Wrong: only residue, no bit length -> OPEN.
        def wrong(c):
            st = _stage(c, "C0.local")
            _append_read(st, "n mod 2187", src)

        _, bad = _run(wrong)
        self.assertEqual(bad["C0_local_input_class_is_residue_and_bitlen"]["status"], "OPEN")

    def test_c6_and_c8_read_both_max_nodes_and_len_nodes(self):
        src = self._source_of_first_ref(_load_contract())

        def correct(c):
            for sid in ("C6.write", "C8.seal"):
                st = _stage(c, sid)
                _append_read(st, "max_nodes", src)
                _append_read(st, "len(nodes)", src)

        _, ok = _run(correct)
        for sid in ("C6_write", "C8_seal"):
            self.assertEqual(
                ok[f"{sid}_reads_old_max_nodes_and_len_nodes"]["status"], "PASS", sid)

        # Wrong: only max_nodes -> OPEN (len(nodes) missing).
        def wrong(c):
            for sid in ("C6.write", "C8.seal"):
                _append_read(_stage(c, sid), "max_nodes", src)

        _, bad = _run(wrong)
        for sid in ("C6_write", "C8_seal"):
            self.assertEqual(
                bad[f"{sid}_reads_old_max_nodes_and_len_nodes"]["status"], "OPEN", sid)

    def test_c9_capture_double_negation(self):
        def correct(c):
            _stage(c, "C9.capture")["guards"] = "not stepping and not ran"

        _, ok = _run(correct)
        self.assertEqual(ok["C9_capture_guard_double_negation"]["status"], "PASS")

        def wrong(c):
            _stage(c, "C9.capture")["guards"] = "not stepping or ran"

        _, bad = _run(wrong)
        self.assertEqual(bad["C9_capture_guard_double_negation"]["status"], "OPEN")

    def test_source_refs_complete(self):
        def wrong(c):
            # Drop a blob from one field ref -> incomplete.
            for s in c["stages"]:
                for e in (s.get("read_set") or []):
                    if isinstance(e, dict) and e.get("source"):
                        e["source"].pop("blob", None)
                        return

        _, bad = _run(wrong)
        self.assertEqual(bad["source_refs_complete"]["status"], "OPEN")
        self.assertEqual(bad["source_refs_identity"]["status"], "OPEN")

    def test_symbol_definitions(self):
        def wrong(c):
            for s in c["stages"]:
                for e in (s.get("read_set") or []):
                    if isinstance(e, dict) and e.get("symbol"):
                        e["symbol"] = e["symbol"].rsplit(".", 1)[0] + ".definitely_undefined_xyz"
                        return

        _, bad = _run(wrong)
        self.assertEqual(bad["symbol_definitions_present"]["status"], "OPEN")


class DeltaEvidenceTests(unittest.TestCase):
    PROD = (
        'x = manifest.get("run_id")\n'
        'raise ValueError("manifest segment row count disagrees with delta file content")\n'
        'raise ValueError("manifest segment endpoints disagree with delta file content")\n'
        'raise ValueError("delta segment ordinals are not contiguous within a group")\n'
        'y = result["payload"]["next_tick"] != manifest["current_next_tick"]\n'
        '# reconstructed final boundary check\n'
    )
    TEST_OK = (
        'class ManifestMetadataTamperTests:\n'
        '    # run_id\n'
        '    # endpoints disagree\n'
        '    # row count disagrees\n'
        '    def test_multi_group_segment_replays(self):\n'
        '        replay_from_manifest(out)\n'
    )

    def _root(self, tmp, *, prod, test):
        base = pathlib.Path(tmp) / "engineering" / "interfaces"
        base.mkdir(parents=True)
        (base / "incremental_checkpoint.py").write_text(prod, encoding="utf-8")
        (base / "test_incremental_checkpoint.py").write_text(test, encoding="utf-8")
        return pathlib.Path(tmp)

    def test_correct_sample_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._root(tmp, prod=self.PROD, test=self.TEST_OK)
            self.assertTrue(delta_evidence(root)["ok"])

    def test_missing_test_evidence_opens(self):
        with tempfile.TemporaryDirectory() as tmp:
            # Production guards present, but no multi-group regression test.
            root = self._root(tmp, prod=self.PROD,
                              test="class ManifestMetadataTamperTests:\n    pass\n")
            ev = delta_evidence(root)
            self.assertFalse(ev["ok"])
            self.assertTrue(ev["production_guards"]["endpoints"])
            self.assertFalse(ev["test_evidence"]["multi_group"])

    def test_missing_production_guard_opens(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._root(tmp, prod="# nothing here\n", test=self.TEST_OK)
            ev = delta_evidence(root)
            self.assertFalse(ev["ok"])
            self.assertFalse(ev["production_guards"]["endpoints"])


if __name__ == "__main__":
    unittest.main()
