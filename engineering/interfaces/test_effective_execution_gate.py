"""Pure regression tests for E6-GATE-FIX (§54). No engine, no step, no fetch.

Every test here runs pure Python over dictionaries and an isolated temp
directory. The suite proves:

* D's concrete validator counterexamples are now FAIL/OPEN, never PASS;
* a deliberately complete *synthetic* bundle is the one PASS (clearly labelled
  synthetic, not real machine evidence);
* the real §53 ``evidence.json`` bundle is FAIL/OPEN under the strict checker;
* the persistent budget ledger enforces pre-call caps, survives restart,
  serialises concurrency, bills interruptions, and rejects corruption;
* importing/executing this suite never touches the engine.
"""
import copy
import hashlib
import json
import os
import sys
import tempfile
import threading
import unittest

import effective_execution as ee
import effective_execution_gate as eg
import budget_gate as bg

ADDR = os.path.dirname(os.path.abspath(__file__))
OLD_EVIDENCE = os.path.join(
    os.path.dirname(os.path.dirname(ADDR)),
    "artifacts/U1_FUTURE_STATE_CLOSURE/effective_execution/evidence.json",
)


def _hex(tag: str) -> str:
    return hashlib.sha256(tag.encode()).hexdigest()


EXPECTED = {
    "task_id": "E6-GATE-FIX-SYNTHETIC",
    "schema_version": "1.0",
    "fixture_sha256": _hex("fixture"),
    "tape_sha256": _hex("tape"),
    "source_manifest_sha256": _hex("source"),
}


def _find_preimage(trigger: bool, limit: int = 5000):
    for j in range(limit):
        mem = [0] * 48
        mem[0] = j % 3
        mem[1] = (j // 3) % 3
        mem[2] = (j // 9) % 3
        mem[3] = (j // 27) % 3
        f = ee.gate_fields(mem)
        if f["trigger"] == trigger:
            return mem, f
    raise RuntimeError("no preimage found")


def _gate_record(trigger: bool):
    mem, f = _find_preimage(trigger)
    rec = {
        "tick": 0, "uid": 0, "state48_before": mem,
        "digest": f["digest"], "trigger": f["trigger"],
        "address": f["address"], "value": f["value"],
    }
    if f["trigger"]:
        rec["outcome"] = "CHANGED"
        rec["write_native_ordinal"] = 0
    else:
        rec["outcome"] = "NO_TRIGGER"
    return rec


def _positive_bundle():
    """A complete, self-consistent *synthetic* bundle: the only admitting PASS."""
    word = ee.decode_effective("2101")  # op7 BRANCH, eff arg 1, flow_events
    slot = {
        "run_id": "synth", "arm": "A", "tick": 0, "uid": 0,
        "runnable_index": 0, "eligible_at_turn": True,
        "raw_word": "2101", "raw_op": word["op"], "raw_arg": word["raw_arg"],
        "effective_word": word["effective_word"], "effective_op": word["op"],
        "effective_arg": word["effective_arg"], "native_stream": word["native_stream"],
        "pc_pre": 1, "ptr_pre": 0, "reg_pre": 0, "child_pre": -1,
        "pc_post": 3, "ptr_post": 0, "reg_post": 0, "outcome": "EXECUTED",
        "provenance": "DIRECT", "direct_source": "synthetic:trace[0]",
    }
    gate = _gate_record(trigger=False)
    return {
        "scope": {"claim": "synthetic_positive",
                  "requires": {"slots": True, "gate": True, "budget": True,
                               "attempts": True, "streams": False}},
        "identity": dict(EXPECTED),
        "slots": [slot],
        "gate_records": [gate],
        "gate_opportunities": 1,
        "budgets": {"total_steps": 1, "fetches": 0, "arms": 1, "per_arm": {"A": 1}},
        "attempts": [{"attempt_ordinal": 1, "kind": "step", "arm": "A",
                      "instance": "A#1", "tick": 0, "uid": 0}],
        "streams": {},
        "status_notes": {},
    }


# --------------------------------------------------------------------------
class StrictCheckerTests(unittest.TestCase):
    def test_empty_bundle_and_empty_contract_fail(self):
        rep = eg.validate_run({}, {})
        self.assertEqual(rep["status"], "FAIL")
        self.assertFalse(eg.admit(rep))
        codes = eg.status_codes(rep)
        self.assertIn(eg.NO_SCOPE, codes)
        self.assertIn(eg.EMPTY_CONTRACT, codes)

    def test_empty_expected_contract_fails(self):
        rep = eg.validate_run(_positive_bundle(), {})
        self.assertEqual(rep["status"], "FAIL")
        self.assertIn(eg.EMPTY_CONTRACT, eg.status_codes(rep))

    def test_synthetic_positive_passes(self):
        rep = eg.validate_run(_positive_bundle(), EXPECTED)
        self.assertEqual(rep["status"], "PASS", rep["findings"])
        self.assertTrue(eg.admit(rep))

    def test_identity_pin_mismatch_fails(self):
        b = _positive_bundle()
        b["identity"]["tape_sha256"] = _hex("other")
        rep = eg.validate_run(b, EXPECTED)
        self.assertEqual(rep["status"], "FAIL")
        self.assertIn(eg.IDENTITY_MISMATCH, eg.status_codes(rep))

    def test_identity_pin_not_hex_fails(self):
        exp = dict(EXPECTED)
        exp["fixture_sha256"] = "not-a-real-hash"
        rep = eg.validate_run(_positive_bundle(), exp)
        self.assertEqual(rep["status"], "FAIL")
        self.assertIn(eg.IDENTITY_CONTRACT_UNBOUND, eg.status_codes(rep))

    def test_illegal_raw_word_fails(self):
        b = _positive_bundle()
        b["slots"][0]["raw_word"] = "9999"
        rep = eg.validate_run(b, EXPECTED)
        self.assertEqual(rep["status"], "FAIL")
        self.assertIn(eg.ILLEGAL_WORD, eg.status_codes(rep))

    def test_raw_effective_inconsistent_fails(self):
        b = _positive_bundle()
        b["slots"][0]["effective_arg"] = 8  # not the decode of 2101
        rep = eg.validate_run(b, EXPECTED)
        self.assertEqual(rep["status"], "FAIL")
        self.assertIn(eg.RAW_EFFECTIVE_INCONSISTENT, eg.status_codes(rep))

    def test_fabricated_direct_without_source_is_open(self):
        b = _positive_bundle()
        del b["slots"][0]["direct_source"]
        rep = eg.validate_run(b, EXPECTED)
        self.assertEqual(rep["status"], "OPEN")
        self.assertIn(eg.FABRICATED_DIRECT, eg.status_codes(rep))
        self.assertFalse(eg.admit(rep))

    def test_reconstructed_direct_fails(self):
        b = _positive_bundle()
        b["slots"][0]["reconstructed"] = True
        rep = eg.validate_run(b, EXPECTED)
        self.assertEqual(rep["status"], "FAIL")
        self.assertIn(eg.DERIVED_AS_DIRECT, eg.status_codes(rep))

    def test_duplicate_slot_fails(self):
        b = _positive_bundle()
        b["slots"].append(copy.deepcopy(b["slots"][0]))
        # keep attempts/budget honest so only the duplicate is the failure
        b["budgets"]["total_steps"] = 2
        b["attempts"].append({"attempt_ordinal": 2, "kind": "step", "arm": "A",
                              "instance": "A#1", "tick": 1, "uid": 0})
        rep = eg.validate_run(b, EXPECTED)
        self.assertEqual(rep["status"], "FAIL")
        self.assertIn(eg.SCHEMA_INVALID_OR_DUPLICATE_KEY, eg.status_codes(rep))

    def test_untriggered_record_without_outcome_is_open(self):
        b = _positive_bundle()
        self.assertFalse(b["gate_records"][0]["trigger"])
        del b["gate_records"][0]["outcome"]
        rep = eg.validate_run(b, EXPECTED)
        self.assertEqual(rep["status"], "OPEN")
        self.assertIn(eg.REQUIRED_OBSERVATION_ABSENT, eg.status_codes(rep))

    def test_forged_outcome_on_untriggered_fails(self):
        b = _positive_bundle()
        self.assertFalse(b["gate_records"][0]["trigger"])
        b["gate_records"][0]["outcome"] = "CHANGED"
        rep = eg.validate_run(b, EXPECTED)
        self.assertEqual(rep["status"], "FAIL")
        self.assertIn(eg.FORGED_OUTCOME, eg.status_codes(rep))

    def test_trigger_true_but_no_trigger_outcome_fails(self):
        b = _positive_bundle()
        b["gate_records"] = [_gate_record(trigger=True)]
        b["gate_records"][0]["outcome"] = "NO_TRIGGER"
        rep = eg.validate_run(b, EXPECTED)
        self.assertEqual(rep["status"], "FAIL")
        self.assertIn(eg.FORGED_OUTCOME, eg.status_codes(rep))

    def test_missing_gate_preimage_field_is_open(self):
        b = _positive_bundle()
        del b["gate_records"][0]["digest"]
        rep = eg.validate_run(b, EXPECTED)
        self.assertEqual(rep["status"], "OPEN")
        self.assertIn(eg.REQUIRED_OBSERVATION_ABSENT, eg.status_codes(rep))

    def test_wrong_gate_digest_fails(self):
        b = _positive_bundle()
        b["gate_records"][0]["digest"] = "00" * 32
        rep = eg.validate_run(b, EXPECTED)
        self.assertEqual(rep["status"], "FAIL")
        self.assertIn(eg.HASH_MISMATCH, eg.status_codes(rep))

    def test_opportunity_count_mismatch_fails(self):
        b = _positive_bundle()
        b["gate_opportunities"] = 5
        rep = eg.validate_run(b, EXPECTED)
        self.assertEqual(rep["status"], "FAIL")
        self.assertIn(eg.OPPORTUNITY_COUNT_MISMATCH, eg.status_codes(rep))

    def test_missing_attempts_is_open(self):
        b = _positive_bundle()
        del b["attempts"]
        rep = eg.validate_run(b, EXPECTED)
        self.assertEqual(rep["status"], "OPEN")
        self.assertIn(eg.ATTEMPTS_ABSENT, eg.status_codes(rep))

    def test_count_inconsistency_fails(self):
        b = _positive_bundle()
        b["budgets"]["total_steps"] = 5  # but only 1 attempt / 1 slot step
        rep = eg.validate_run(b, EXPECTED)
        self.assertEqual(rep["status"], "FAIL")
        self.assertIn(eg.COUNT_INCONSISTENT, eg.status_codes(rep))

    def test_over_budget_fails(self):
        b = _positive_bundle()
        b["budgets"]["fetches"] = 999
        rep = eg.validate_run(b, EXPECTED)
        self.assertEqual(rep["status"], "FAIL")
        self.assertIn(eg.BUDGET_OR_CURSOR_VIOLATION, eg.status_codes(rep))

    def test_release_pass_without_release_evidence_is_open(self):
        b = _positive_bundle()
        b["status_notes"] = {"dynamic_release": "PASS"}
        rep = eg.validate_run(b, EXPECTED)
        self.assertEqual(rep["status"], "OPEN")
        self.assertIn(eg.CLAIM_WITHOUT_EVIDENCE, eg.status_codes(rep))

    def test_release_pass_independent_of_trigger_count(self):
        # a release PASS is NOT downgraded merely because there were 0 triggers:
        # it is satisfied by release evidence, independent of the gate.
        b = _positive_bundle()
        b["status_notes"] = {"dynamic_release": "PASS"}
        b["releases"] = [{"tick": 0, "uid": 0, "reason": "full_release"}]
        rep = eg.validate_run(b, EXPECTED)
        self.assertNotIn(eg.CLAIM_WITHOUT_EVIDENCE, eg.status_codes(rep))
        self.assertEqual(rep["status"], "PASS", rep["findings"])

    def test_gate_order_pass_with_zero_triggers_is_open(self):
        b = _positive_bundle()
        b["status_notes"] = {"gate_order": "PASS"}  # but the one record is untriggered
        rep = eg.validate_run(b, EXPECTED)
        self.assertEqual(rep["status"], "OPEN")
        self.assertIn(eg.CLAIM_WITHOUT_EVIDENCE, eg.status_codes(rep))

    def test_missing_stream_when_required_is_open(self):
        b = _positive_bundle()
        b["scope"]["requires"]["streams"] = True
        rep = eg.validate_run(b, EXPECTED)
        self.assertEqual(rep["status"], "OPEN")
        self.assertIn(eg.REQUIRED_OBSERVATION_ABSENT, eg.status_codes(rep))

    def test_no_scope_is_fail(self):
        b = _positive_bundle()
        del b["scope"]
        rep = eg.validate_run(b, EXPECTED)
        self.assertEqual(rep["status"], "FAIL")
        self.assertIn(eg.NO_SCOPE, eg.status_codes(rep))

    @unittest.skipUnless(os.path.exists(OLD_EVIDENCE), "old E6 evidence not present")
    def test_real_old_e6_evidence_is_not_pass(self):
        rep = eg.validate_old_e6_evidence(OLD_EVIDENCE)
        self.assertIn(rep["status"], ("FAIL", "OPEN"), rep["status"])
        self.assertFalse(eg.admit(rep))
        s = rep["old_bundle_summary"]
        self.assertFalse(s["has_top_level_scope"])
        self.assertFalse(s["has_top_level_identity"])
        self.assertFalse(s["has_attempts"])
        self.assertGreater(s["gate_records_without_outcome"], 0)
        self.assertGreater(s["slots_direct_without_source"], 0)


# --------------------------------------------------------------------------
class BudgetGateTests(unittest.TestCase):
    def _gate(self, d, authz="authz1", manifest=None):
        manifest = manifest or {"total_cap": 5, "per_arm_cap": {"A": 5, "B": 5},
                                 "fetch_cap": 5}
        return bg.BudgetGate(authz, manifest, d)

    def test_reserve_within_cap(self):
        with tempfile.TemporaryDirectory() as d:
            g = self._gate(d)
            rid = g.reserve("step", "A", "A#1", 1)
            self.assertEqual(rid, 1)
            self.assertEqual(g.usage()["total"], 1)

    def test_reject_before_exceed_does_not_charge(self):
        with tempfile.TemporaryDirectory() as d:
            g = self._gate(d)
            for _ in range(5):
                g.reserve("step", "A", "A#1", 1)
            before = g.usage()
            with self.assertRaises(bg.BudgetExceeded):
                g.reserve("step", "A", "A#1", 1)
            after = g.usage()
            self.assertEqual(before["total"], after["total"])
            self.assertEqual(after["total"], 5)

    def test_per_arm_cap_across_instances(self):
        with tempfile.TemporaryDirectory() as d:
            g = self._gate(d, manifest={"total_cap": 100,
                                        "per_arm_cap": {"A": 2}, "fetch_cap": 100})
            g.reserve("step", "A", "A#1", 1)
            g.reserve("step", "A", "A#2", 1)
            with self.assertRaises(bg.BudgetExceeded):
                g.reserve("step", "A", "A#3", 1)

    def test_unknown_arm_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            g = self._gate(d)
            with self.assertRaises(bg.BudgetExceeded):
                g.reserve("step", "Z", "Z#1", 1)

    def test_fetch_cap(self):
        with tempfile.TemporaryDirectory() as d:
            g = self._gate(d, manifest={"total_cap": 100,
                                        "per_arm_cap": {"A": 100}, "fetch_cap": 2})
            g.reserve("fetch", "A", "A#1", 2)
            with self.assertRaises(bg.BudgetExceeded):
                g.reserve("fetch", "A", "A#1", 1)

    def test_restart_persists_and_cannot_reset(self):
        with tempfile.TemporaryDirectory() as d:
            g1 = self._gate(d)
            g1.reserve("step", "A", "A#1", 1)
            g1.reserve("step", "A", "A#1", 1)
            # a fresh instance (new "process") reads the same persisted usage
            g2 = self._gate(d)
            self.assertEqual(g2.usage()["total"], 2)
            g2.reserve("step", "A", "A#1", 1)
            self.assertEqual(g2.usage()["total"], 3)

    def test_interruption_stays_billed(self):
        with tempfile.TemporaryDirectory() as d:
            g = self._gate(d)
            g.reserve("step", "A", "A#1", 1)  # "crash" before mark
            # no settle call: charge must persist on disk
            g2 = self._gate(d)
            self.assertEqual(g2.usage()["total"], 1)

    def test_concurrency_never_exceeds(self):
        with tempfile.TemporaryDirectory() as d:
            cap = 10
            manifest = {"total_cap": cap,
                        "per_arm_cap": {"A": cap}, "fetch_cap": cap}

            def worker(i):
                g = bg.BudgetGate("authz1", manifest, d)
                try:
                    g.reserve("step", "A", f"A#{i}", 1)
                    return True
                except bg.BudgetExceeded:
                    return False

            results = []
            lock = threading.Lock()

            def run(i):
                ok = worker(i)
                with lock:
                    results.append(ok)

            threads = [threading.Thread(target=run, args=(i,)) for i in range(30)]
            for t in threads:
                t.start()
            for t in threads:
                t.join()
            self.assertEqual(sum(1 for r in results if r), cap)
            self.assertEqual(self._gate(d, manifest=manifest).usage()["total"], cap)

    def test_corrupt_state_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            g = self._gate(d)
            g.reserve("step", "A", "A#1", 1)
            with open(os.path.join(d, "authz1.state.json"), "w") as fh:
                fh.write("{ not valid json ")
            with self.assertRaises(bg.BudgetStateError):
                g.reserve("step", "A", "A#1", 1)

    def test_missing_state_under_manifest_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            g = self._gate(d)
            g.reserve("step", "A", "A#1", 1)
            os.remove(os.path.join(d, "authz1.state.json"))
            with self.assertRaises(bg.BudgetStateError):
                self._gate(d)

    def test_authz_mismatch_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            self._gate(d, manifest={"total_cap": 5, "per_arm_cap": {"A": 5},
                                    "fetch_cap": 5})
            with self.assertRaises(bg.BudgetStateError):
                self._gate(d, manifest={"total_cap": 6, "per_arm_cap": {"A": 6},
                                        "fetch_cap": 6})

    def test_orphan_state_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "authz1.state.json"), "w") as fh:
                json.dump({"reservations": []}, fh)
            with self.assertRaises(bg.BudgetStateError):
                self._gate(d)


# --------------------------------------------------------------------------
class NoEngineTests(unittest.TestCase):
    MODULES = ("effective_execution_gate.py", "budget_gate.py",
               "effective_execution.py")

    def test_no_engine_import_at_module_level(self):
        forbidden = ("import asm_core", "from asm_core", "import bases",
                     "from bases", "import _bootstrap", "from _bootstrap")
        for name in self.MODULES:
            path = os.path.join(ADDR, name)
            with open(path, "r", encoding="utf-8") as fh:
                src = fh.read()
            for line in src.splitlines():
                stripped = line.strip()
                for bad in forbidden:
                    self.assertFalse(stripped.startswith(bad),
                                     f"{name}: engine import {bad!r}")

    def test_no_engine_module_loaded(self):
        # running these pure modules must not have imported the engine
        loaded = [m for m in sys.modules
                  if m == "asm_core" or m.startswith("asm_core.")
                  or m == "bases" or m.startswith("bases.")]
        self.assertEqual(loaded, [], f"engine modules loaded: {loaded}")


if __name__ == "__main__":
    unittest.main()
