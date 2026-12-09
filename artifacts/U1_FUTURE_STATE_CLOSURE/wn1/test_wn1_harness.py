"""Pure-simulation tests for the WN1 harness (Codex, §55 step 1).

These tests exercise ONLY the pure control layer of ``run_wn1`` — the one-time
start marker, the per-step ordinal+tick ledger, the fixed-count budget gate and
the stop / exception logs — using fakes. They never call ``real_main`` and never
load ``asm_core``/``bases``. They exist so D can verify, with no real engine:

* duplicate start is refused;
* an over-cap step is rejected *before* it can run;
* an interruption is billed and never continued;
* an illegal ordinal / tick is rejected;
* a missing / changed pre-registration binding is refused (missing state);
* importing the runner does not pull in the engine at module top level.

No gate-preimage enumeration is performed anywhere here (the §54 synthetic
preimage search was an un-pre-exempted deviation; WN1 forbids it).
"""
import ast
import os
import sys
import tempfile
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import run_wn1 as w  # noqa: E402


class _FakeNode:
    def __init__(self, live=True):
        self.live = live


class _FakePool:
    def __init__(self, n=1, live=True, raise_at=None):
        self.nodes = {i: _FakeNode(live) for i in range(n)}
        self.step_calls = []
        self.raise_at = raise_at

    def step(self, t):
        self.step_calls.append(t)
        if self.raise_at is not None and t == self.raise_at:
            raise RuntimeError("boom")


class NoEngineTests(unittest.TestCase):
    def test_module_top_level_has_no_engine_import(self):
        with open(w.RUNNER_PATH, "r", encoding="utf-8") as fh:
            tree = ast.parse(fh.read(), filename=w.RUNNER_PATH)
        bad = ("asm_core", "bases")
        for node in tree.body:  # ONLY module top level; lazy imports inside
            if isinstance(node, ast.Import):          # functions are allowed
                for alias in node.names:
                    self.assertFalse(alias.name.split(".")[0] in bad,
                                     f"top-level import {alias.name}")
            elif isinstance(node, ast.ImportFrom):
                mod = (node.module or "").split(".")[0]
                self.assertFalse(mod in bad, f"top-level from-import {node.module}")

    def test_no_engine_module_loaded(self):
        loaded = [m for m in sys.modules
                  if m == "asm_core" or m.startswith("asm_core.")
                  or m == "bases" or m.startswith("bases.")]
        self.assertEqual(loaded, [], f"engine modules loaded: {loaded}")


class ConstantsTests(unittest.TestCase):
    def test_frozen_constants(self):
        self.assertEqual(w.CAP, 3)
        self.assertEqual(w.TTL, 20000)
        self.assertEqual(w.BUDGET, 60000)
        self.assertEqual(w.MAX_STEP_ATTEMPTS, 60000)
        self.assertEqual(w.MAX_LIVE_OPPORTUNITIES, 180000)
        self.assertEqual(w.INPUT_LAW, "historical")
        self.assertIs(w.REFERENCE, False)
        self.assertTrue(os.path.isabs(w.RUN_DIR))
        self.assertTrue(w.RUN_DIR.startswith(w.WN1_DIR))


class PathRejectionTests(unittest.TestCase):
    def test_frozen_run_dir_accepted(self):
        w.assert_authorized_paths(w.RUN_DIR)  # no raise

    def test_other_absolute_dir_rejected(self):
        with self.assertRaises(w.BlockedError):
            w.assert_authorized_paths("/tmp/wn1-elsewhere")

    def test_relative_dir_rejected(self):
        with self.assertRaises(w.BlockedError):
            w.assert_authorized_paths("relative/run")


class StartMarkerTests(unittest.TestCase):
    def test_duplicate_start_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            m = w.OneTimeStartMarker(d, "authz-test")
            m.begin({"x": 1})
            self.assertTrue(m.exists())
            with self.assertRaises(w.AlreadyStarted):
                m.begin({"x": 2})


class LedgerTests(unittest.TestCase):
    def test_illegal_ordinal_and_tick_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            led = w.StepLedger(os.path.join(d, "led.jsonl"))
            led.open_exclusive()
            with self.assertRaises(w.LedgerError):
                led.before_step(2, 0)          # ordinal gap
            led.before_step(1, 0)              # ok
            with self.assertRaises(w.LedgerError):
                led.before_step(3, 1)          # ordinal gap (expected 2)
            with self.assertRaises(w.LedgerError):
                led.before_step(2, 5)          # tick != ordinal-1
            led.close()

    def test_reopen_with_records_refused(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "led.jsonl")
            led = w.StepLedger(path)
            led.open_exclusive()
            led.before_step(1, 0)
            led.close()
            with self.assertRaises(w.LedgerError):
                w.StepLedger(path).open_exclusive()   # missing-state guard


class HarnessTests(unittest.TestCase):
    def _harness(self, d, **kw):
        marker = w.OneTimeStartMarker(d, "authz-test")
        marker.begin({"x": 1})
        led = w.StepLedger(os.path.join(d, "led.jsonl"))
        led.open_exclusive()
        self.addCleanup(led.close)
        log = w.RunLogger(d, "authz-test")
        h = w.FixedRunHarness(marker, led, log, **kw)
        return marker, led, log, h

    def test_reject_before_exceed(self):
        with tempfile.TemporaryDirectory() as d:
            _, led, _, h = self._harness(d, max_attempts=3)
            pool = _FakePool(n=1)
            result = h.run(pool, start_tick=0)
            self.assertEqual(result, "CAP")
            self.assertEqual(pool.step_calls, [0, 1, 2])   # 4th never attempted
            self.assertEqual(led.count, 3)
            self.assertEqual(h.attempts, 3)

    def test_no_live_stops_without_step(self):
        with tempfile.TemporaryDirectory() as d:
            _, _, _, h = self._harness(d, max_attempts=10)
            pool = _FakePool(n=2, live=False)
            result = h.run(pool, start_tick=0)
            self.assertEqual(result, "NO_LIVE")
            self.assertEqual(pool.step_calls, [])

    def test_interruption_billed_and_not_continued(self):
        with tempfile.TemporaryDirectory() as d:
            marker, led, log, h = self._harness(d, max_attempts=10)
            pool = _FakePool(n=1, raise_at=2)
            with self.assertRaises(RuntimeError):
                h.run(pool, start_tick=0)
            self.assertEqual(pool.step_calls, [0, 1, 2])   # attempted, then stop
            self.assertEqual(led.count, 3)                 # the failed attempt billed
            self.assertTrue(os.path.exists(log.exc_path))
            import json
            with open(log.stop_path, encoding="utf-8") as fh:
                stop = json.load(fh)
            self.assertEqual(stop["reason"], "EXCEPTION")
            # a restart is refused: no continue / retry
            with self.assertRaises(w.AlreadyStarted):
                marker.begin({"x": 2})

    def test_live_opportunity_cap(self):
        with tempfile.TemporaryDirectory() as d:
            _, _, _, h = self._harness(d, max_attempts=100, max_live_opportunities=5)
            pool = _FakePool(n=3)              # 3 live each tick
            result = h.run(pool, start_tick=0)
            self.assertEqual(result, "LIVE_CAP")
            self.assertEqual(pool.step_calls, [0])         # stops before 6 > 5
            self.assertGreater(h.live_opportunities, 5)


class BindingTests(unittest.TestCase):
    def test_matching_and_tampered_and_missing(self):
        with tempfile.TemporaryDirectory() as d:
            a = os.path.join(d, "a.txt")
            with open(a, "w", encoding="utf-8") as fh:
                fh.write("hello")
            good = w._hash_file(a)
            paths = {"a": a}
            self.assertEqual(w.check_binding({"a": good}, paths), [])
            self.assertTrue(w.check_binding({"a": "00" * 32}, paths))
            self.assertEqual(w.check_binding({"missing": good},
                                             {"missing": os.path.join(d, "nope")}),
                             [("missing", "absent")])

    def test_missing_prereg_is_blocked(self):
        with self.assertRaises(w.BlockedError):
            w.verify_prereg_binding("/no/such/PREREG.json")

    @unittest.skipUnless(os.path.exists(w.PREREG_PATH), "PREREG not present")
    def test_real_prereg_binding_ok(self):
        p = w.verify_prereg_binding()
        self.assertEqual(p["task"], "WN1")
        self.assertEqual(p["authz_id"], "WN1-NATURAL-ORG-2026-12")


class StaticIdentityTests(unittest.TestCase):
    @unittest.skipUnless(os.path.exists(w.TAPE_PATH), "tape not present")
    def test_tape_stats(self):
        t = w.tape_identity()
        self.assertEqual(t["scalars"], 60000)
        self.assertEqual(t["distinct_scalars"], 64)
        self.assertEqual(t["distinct_effective_classes"], 63)
        self.assertEqual(t["bit_lengths"], [24])
        self.assertFalse(t["has_newline"])
        self.assertEqual(t["sha256_utf8"], w.EXPECTED_TAPE_SHA256)

    @unittest.skipUnless(os.path.exists(w.MIRROR_PATH), "mirror not present")
    def test_mirror_119_original_bytes(self):
        m = w.mirror_identity()
        self.assertEqual(m["entries"], 119)
        self.assertEqual(m["present"], 119)
        self.assertEqual(m["absent"], [])
        self.assertEqual(m["mismatch"], [])


if __name__ == "__main__":
    unittest.main()
