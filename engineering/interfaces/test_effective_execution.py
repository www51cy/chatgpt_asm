"""Static unit tests for the E6-U1-SEMANTICS read-only decode + evidence checker.

Pure: no engine import, no machine step, no fetch. Mirrors the contract's
``acceptance`` section (S81, NEXT_REGRESSION, WRITE_NORMALIZATION,
SOURCE_ADDRESS, BRANCH, EVIDENCE_NEGATIVES). The native single-word fetch
cross-check lives in the experiment runner (it needs the frozen engine); this
file only validates the decoder arithmetic and the reusable checker.
"""
import unittest

import effective_execution as ee
import effective_execution_checker as chk

EXPECTED_IDENTITY = {"schema_version": "1", "task_id": "E6-U1-SEMANTICS", "arm": "A"}


class StaticDecodeTests(unittest.TestCase):
    def test_s81_all_81_words_unique_and_nine_per_op(self):
        words = ee.all_words()
        self.assertEqual(len(words), 81)
        self.assertEqual(len({w["raw"] for w in words}), 81)
        per_op = {}
        for w in words:
            per_op[w["op"]] = per_op.get(w["op"], 0) + 1
        self.assertEqual(set(per_op), set(range(9)))
        self.assertTrue(all(n == 9 for n in per_op.values()), per_op)
        for w in words:
            self.assertEqual(ee.decode_raw(w["raw"]),
                             (w["op"], w["raw_arg"]))
            self.assertEqual(ee.effective_word(w["op"], w["effective_arg"]),
                             w["effective_word"])
            self.assertTrue(0 <= w["effective_arg"] <= 8)

    def test_nonidempotent_normalization_requires_raw_decode(self):
        # decode the *raw* memory word, never the already-normalized one.
        self.assertEqual(ee.decode_effective("1001")["effective_arg"], 2)
        self.assertEqual(ee.decode_effective("1001")["effective_word"], "1002")
        # re-normalizing the encoded effective word drifts further (1002 -> 3)
        self.assertEqual(ee.decode_effective("1002")["effective_arg"], 3)

    def test_next_regression_vectors(self):
        vectors = [("1000", 3, 0, 0), ("1001", 3, 1, 2), ("1002", 3, 2, 3),
                   ("1010", 3, 3, 0), ("1011", 3, 4, 2), ("1012", 3, 5, 3),
                   ("1020", 3, 6, 0), ("1021", 3, 7, 2), ("1022", 3, 8, 3)]
        for raw, op, raw_arg, eff in vectors:
            d = ee.decode_effective(raw)
            self.assertEqual((d["op"], d["raw_arg"], d["effective_arg"]),
                             (op, raw_arg, eff), raw)
        # ptr rule depends on effective arg, not raw
        mem0_5 = [1, 2, 0, 0, 0]  # content address = 1 + 2*3 = 7
        self.assertEqual(ee.next_ptr(5, mem0_5, 0), (6, "increment"))
        self.assertEqual(ee.next_ptr(5, mem0_5, 2), (7, "content_address"))
        self.assertEqual(ee.next_ptr(5, mem0_5, 3), (0, "zero"))

    def test_write_normalization_vectors(self):
        for raw, op, raw_arg, eff in [("0200", 2, 0, 0), ("0201", 2, 1, 1),
                                      ("0222", 2, 8, 0)]:
            d = ee.decode_effective(raw)
            self.assertEqual((d["op"], d["raw_arg"], d["effective_arg"]),
                             (op, raw_arg, eff), raw)

    def test_source_address_record_differs_from_actual(self):
        # LOAD: address = arg when <=7 else ptr; record ptr never is the address
        self.assertEqual(ee.load_address(3, 73), 3)
        self.assertEqual(ee.load_address(8, 73), 73)
        d = ee.decode_effective("2000")  # op6 LOAD
        self.assertEqual(d["op"], 6)
        self.assertEqual(d["effective_arg"], 0)
        self.assertEqual(d["native_stream"], "trace")

    def test_branch_and_jump_vectors(self):
        # BRANCH raw 2101 -> op7 arg 1 (identity); hit iff reg==0
        self.assertEqual(ee.decode_effective("2101")["effective_arg"], 1)
        self.assertEqual(ee.branch_next(1, 0, 1), (True, 3))
        self.assertEqual(ee.branch_next(1, 1, 1), (False, 2))
        # JUMP raw 2212 -> op8 arg 5
        self.assertEqual(ee.decode_effective("2212")["effective_arg"], 5)
        self.assertEqual(ee.jump_next(10, 5), 5)

    def test_flow_ops_use_flow_stream(self):
        for op in (3, 7, 8):
            self.assertEqual(ee.native_stream(op), "flow_events")
        for op in (0, 1, 2, 4, 5, 6):
            self.assertEqual(ee.native_stream(op), "trace")

    def test_gate_fields_deterministic_and_bounded(self):
        a = ee.gate_fields([0] * 48)
        b = ee.gate_fields([0] * 48)
        self.assertEqual(a, b)
        self.assertEqual(len(a["digest"]), 64)
        self.assertIsInstance(a["trigger"], bool)
        self.assertTrue(0 <= a["address"] < ee.N)
        self.assertTrue(0 <= a["value"] < 3)
        with self.assertRaises(ValueError):
            ee.gate_fields([0] * 47)
        with self.assertRaises(ValueError):
            ee.gate_fields([3] * 48)

    def test_classify_gate_four_outcomes(self):
        self.assertEqual(ee.classify_gate(False, True, True, True, 0, 1), "NO_TRIGGER")
        self.assertEqual(ee.classify_gate(True, True, True, True, 0, 1), "BLOCKED")
        self.assertEqual(ee.classify_gate(True, True, True, True, 1, 1), "SAME_VALUE")
        self.assertEqual(ee.classify_gate(True, True, True, False, 0, 1), "CHANGED")
        self.assertEqual(ee.classify_gate(True, True, False, False, 0, 1), "CHANGED")

    def test_validate_word_rejects_bad_input(self):
        with self.assertRaises(ee.DecodeError):
            ee.validate_word("1230")
        with self.assertRaises(ee.DecodeError):
            ee.validate_word([0, 1, 2])
        with self.assertRaises(ee.DecodeError):
            ee.validate_word([0, 1, 2, True])


class CheckerTests(unittest.TestCase):
    def test_good_bundle_passes(self):
        rep = chk.validate_run(chk._good_bundle(), EXPECTED_IDENTITY)
        self.assertEqual(rep["status"], "PASS")

    def test_negative_battery_baseline_passes_all_tampers_rejected(self):
        results = chk.negative_battery(EXPECTED_IDENTITY)
        self.assertFalse(results["baseline_good"]["rejected"],
                         "self-consistent baseline must not be rejected")
        for name, r in results.items():
            if name == "baseline_good":
                continue
            self.assertTrue(r["rejected"], f"tamper {name} not rejected: {r}")

    def test_missing_field_is_open_not_fail(self):
        b = chk._good_bundle()
        del b["slots"][0]["reg_post"]
        rep = chk.validate_run(b, EXPECTED_IDENTITY)
        # missing required observation surfaces as OPEN, rollup is OPEN (not PASS)
        self.assertEqual(rep["status"], "OPEN")
        self.assertIn("REQUIRED_OBSERVATION_ABSENT",
                      {f["code"] for f in rep["findings"]})

    def test_unknown_provenance_never_passes(self):
        b = chk._good_bundle()
        b["slots"][0]["provenance"] = "UNKNOWN"
        rep = chk.validate_run(b, EXPECTED_IDENTITY)
        self.assertTrue(chk.is_rejected(rep))

    def test_over_budget_and_false_release_rejected(self):
        b = chk._good_bundle()
        b["budgets"] = {"total_steps": 999}
        self.assertTrue(chk.is_rejected(chk.validate_run(b, EXPECTED_IDENTITY)))
        b2 = chk._good_bundle()
        b2["status_notes"] = {"actual_dynamic_release": "PASS"}
        self.assertTrue(chk.is_rejected(chk.validate_run(b2, EXPECTED_IDENTITY)))

    def test_gate_suffix_reconciliation(self):
        # append-only: before_len prefix preserved, suffix equals endpoint
        chk_ok = chk.check_suffix(2, [1, 2, 3, 4], [3, 4])
        self.assertEqual(chk_ok[0]["status"], "PASS")
        chk_bad = chk.check_suffix(2, [1, 2, 3, 5], [3, 4])
        self.assertEqual(chk_bad[0]["status"], "FAIL")


if __name__ == "__main__":
    unittest.main()
