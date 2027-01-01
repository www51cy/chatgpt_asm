#!/usr/bin/env python3
"""Static checks for executed U1H10 V2 matrix (no new transitions)."""
from __future__ import annotations

import gzip
import hashlib
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = Path(__file__).resolve().parent
RESULT = ART / "u1h10_v2_result.json"
LEDGER = ART / "u1h10_v2_events.jsonl.gz"
PINS = ART / "u1h10_pins_v2.json"
G1 = ROOT / "artifacts/U1_R_G1/world.jsonl.gz"
PREREG_COMMIT = "a6779994b8302ebc32fddf4488942f48125ec597"
PREREG_FILES = [
    "artifacts/U1H10_CONTINUOUS_INPUT_FUNCTION_PERSISTENCE_REGENERATION_AND_STAGED_OLD_NEW_PRODUCTION_INHERITANCE_CONSTRUCTION/U1H10_PREREGISTRATION_V2.md",
    "artifacts/U1H10_CONTINUOUS_INPUT_FUNCTION_PERSISTENCE_REGENERATION_AND_STAGED_OLD_NEW_PRODUCTION_INHERITANCE_CONSTRUCTION/candidate/candidate_pci1.py",
    "artifacts/U1H10_CONTINUOUS_INPUT_FUNCTION_PERSISTENCE_REGENERATION_AND_STAGED_OLD_NEW_PRODUCTION_INHERITANCE_CONSTRUCTION/u1h10_runner_v2.py",
    "artifacts/U1H10_CONTINUOUS_INPUT_FUNCTION_PERSISTENCE_REGENERATION_AND_STAGED_OLD_NEW_PRODUCTION_INHERITANCE_CONSTRUCTION/u1h10_pins_v2.json",
]


def sha_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def canon(x):
    return json.loads(json.dumps(x, sort_keys=True, ensure_ascii=False))


class U1H10StaticChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = json.loads(RESULT.read_text())
        cls.pins = json.loads(PINS.read_text())
        with gzip.open(LEDGER, "rt") as f:
            cls.entries = [json.loads(line) for line in f]
        cls.ev = {(e["arm"], e["step"]): e["event"] for e in cls.entries}
        with gzip.open(G1, "rt") as f:
            cls.g1 = [json.loads(line) for line in f]

    def test_01_v2_prereg_pins_and_error_preserved(self):
        self.assertEqual(self.res["status"], "U1H10_PREREGISTERED_MATRIX_NO_POSITIVE_CHAIN")
        self.assertEqual(self.res["matrix"]["total_engineering_transitions"], 12)
        self.assertEqual(self.res["errors"], [])
        self.assertTrue(self.res["matrix"]["all_baseline_identity_ok"])
        self.assertTrue(self.res["pins"]["pins_ok"])
        self.assertEqual(self.res["pre_registration_separate_commit_sha"], PREREG_COMMIT)
        self.assertFalse(self.res["natural_run"])
        self.assertFalse(self.res["ready_to_run"])
        self.assertEqual(len(self.entries), 12)
        self.assertEqual(sha_file(ART / "U1H10_PREREGISTRATION_V2.md"), self.pins["contract_sha256"])
        self.assertEqual(sha_file(ART / "candidate/candidate_pci1.py"), self.pins["candidate_sha256"])
        self.assertEqual(sha_file(ART / "u1h10_runner_v2.py"), self.pins["runner_sha256"])
        self.assertEqual(self.res["matrix"]["ledger_sha256"], sha_file(LEDGER))
        # old error evidence and old prereg preserved
        old = json.loads((ART / "u1h10_error_result.json").read_text())
        self.assertEqual(old["transitions_executed"], 0)
        self.assertEqual(sha_file(ART / "u1h10_error_result.json"),
                         "5913eccb9a5de7161260dbbe94a7c4359dd0d9a9e2b81a55985b088767f8066e")
        self.assertEqual(sha_file(ART / "u1h10_pins.json"),
                         "3e48b54f5863301e8874712dc4e401fc70b95f2a08d69cf0009baaa12f562212")
        subprocess.run(["git", "cat-file", "-e", PREREG_COMMIT + "^{commit}"],
                       cwd=ROOT, check=True, capture_output=True)
        diff = subprocess.run(["git", "diff", "--quiet", PREREG_COMMIT, "--", *PREREG_FILES],
                              cwd=ROOT, capture_output=True)
        self.assertEqual(diff.returncode, 0)
        # corrected opening metadata
        self.assertEqual(self.g1[44]["segment"],
                         "store/writer/segments/000000696321-000000696592.jsonl.gz")
        self.assertEqual(self.ev[("baseline_current", 0)]["tick"], 40966)
        self.assertEqual(self.ev[("baseline_current", 1)]["tick"], 40967)
        self.assertEqual(self.ev[("baseline_current", 2)]["tick"], 40968)

    def test_02_matrix_baseline_g1_and_continuity(self):
        fields = ("tick", "before", "after", "status", "accepted", "offered",
                  "relation_changes", "pre_rel", "activation", "conflict", "cost")
        for arm in ("baseline_current", "candidate_pci_actual", "candidate_pci_oldword_control"):
            for s in range(3):
                ev = self.ev[(arm, s)]
                self.assertEqual(ev["tick"], 40966 + s)
                self.assertEqual(ev["profile"], "unified")
                self.assertEqual(ev["status"], "COMMIT")
                if s:
                    self.assertEqual(ev["before"], self.ev[(arm, s - 1)]["after"])
        for s in range(3):
            ev = self.ev[("baseline_current", s)]
            rec = self.g1[45 + s]
            for k in fields:
                self.assertEqual(canon(ev.get(k)), canon(rec.get(k)), (s, k))

    def test_03_actual_step1_material_word_proposal_and_old_new_conflict(self):
        self.assertEqual(self.ev[("candidate_pci_actual", 0)]["pci_status"], "NO_RAW_WORD_CHANGE")
        self.assertEqual(self.ev[("candidate_pci_actual", 0)]["accepted"], [])
        ev = self.ev[("candidate_pci_actual", 1)]
        base = self.ev[("baseline_current", 1)]
        self.assertEqual(ev["pci_status"], "FALLBACK_FINAL_UNION_WRITE_CONFLICT")
        prop = ev["pci_proposed"]
        self.assertEqual(len(prop["raw_word_changes"]), 1)
        rw = prop["raw_word_changes"][0]
        self.assertEqual((rw["actor"], rw["window"]), (1, 28))
        self.assertEqual(rw["old_word"], [1, 1, 0, 0])
        self.assertEqual(rw["new_word"], [1, 0, 0, 0])
        self.assertEqual(len(prop["attempts"]), 1)
        att = prop["attempts"][0]
        self.assertTrue(att["decision"])
        self.assertEqual(att["derived_kind"], "NEXT0")
        self.assertEqual(att["derived_writes"], [[[1, 2], 31]])
        self.assertEqual(att["changed_material_read_sources"][0]["field"], [1, 38])
        self.assertEqual(att["changed_material_read_sources"][0]["producers"], ["S1:1:32"])
        self.assertEqual(len(prop["new_accepted"]), 1)
        self.assertEqual(prop["new_accepted"][0]["relation"]["writes"], [[[1, 2], 31]])
        self.assertEqual(prop["conflict_fields"], [[1, 2]])
        self.assertTrue(ev["pci_global_validation"]["ok"])
        self.assertEqual(ev["pci_global_validation"]["root_reachable_count"],
                         ev["pci_global_validation"]["entry_count"])
        comm = ev["pci_committed"]
        self.assertFalse(comm["applied"])
        self.assertEqual(comm["fallback_reason"], "FINAL_UNION_WRITE_CONFLICT")
        self.assertEqual(comm["new_accepted"], [])
        self.assertEqual(comm["qualifications"], [])
        self.assertEqual(comm["superseded_ids"], [])
        self.assertEqual(comm["final_S"], [r[1] for r in ev["image"]["base"]["rows"]])
        self.assertEqual(ev["image"]["base"]["rows"][1][1], 3)
        # old accepted NEXT0@0 writes P0=30 retained; new NEXT0@28 proposed P0=31 conflict
        self.assertTrue(any(r["actor"] == 1 and r["address"] == 0 and r["kind"] == "NEXT0"
                            and r["writes"] == [[[1, 2], 30]] for r in ev["accepted"]))
        self.assertEqual(ev["accepted"], base["accepted"])
        self.assertEqual(canon(ev["image"]["base"]["rows"]), canon(base["image"]["base"]["rows"]))
        # staged versions record old/new conflict and read sources
        staged = prop["staged_versions"]
        self.assertEqual(sum(1 for x in staged if x["old_new_value_conflict"]), 2)
        self.assertTrue(any(x["field"] == [1, 2] and x["old_new_value_conflict"]
                            for x in staged))
        self.assertGreaterEqual(sum(1 for x in staged if x["read_by_proposed_new"]), 1)
        ev2 = self.ev[("candidate_pci_actual", 2)]
        self.assertEqual(ev2["pci_status"], "NO_RAW_WORD_CHANGE")
        self.assertEqual(ev2["accepted"], [])
        self.assertEqual(canon(ev2["image"]["base"]["rows"]),
                         canon(self.ev[("baseline_current", 2)]["image"]["base"]["rows"]))

    def test_04_criteria_official_and_c4_true(self):
        o = self.res["openings"][0]
        self.assertTrue(o["c1_proposed_local_decode"])
        self.assertFalse(o["c1_committed_new_word_production"])
        self.assertFalse(o["c2_function_persistence_successor"])
        self.assertFalse(o["c3_staged_old_new_inheritance"])
        self.assertTrue(o["c4_closure_controls_record_false_cost"])
        self.assertTrue(o["c5_oldword_control"])
        self.assertFalse(o["pre_registered_positive_chain"])
        self.assertEqual(self.res["summary"]["positive_chain_count"], 0)
        c4 = o["c4_details"]
        self.assertTrue(c4["record_false_equal"])
        for k in ("cycle_mutual_support", "dangling_rejected_producer",
                  "same_value_source_substitution"):
            self.assertTrue(c4["negative_controls"][k]["rejected"], k)
            self.assertFalse(c4["negative_controls"][k]["ok"], k)
        reasons = c4["negative_controls"]["cycle_mutual_support"]["reasons"]
        self.assertIn("cycle_dependency", reasons)
        self.assertIn("dangling_producer", c4["negative_controls"]["dangling_rejected_producer"]["reasons"])
        self.assertIn("same_value_source_substitution",
                      c4["negative_controls"]["same_value_source_substitution"]["reasons"])
        for d in c4["proposal_commit_separation"]:
            self.assertTrue(d["sep_ok"])
            self.assertTrue(d["cost_ok"])
        # record_false arm state digests equal actual after each step
        for s in range(3):
            silent = self.ev[("candidate_pci_actual_record_false", s)]
            actual = self.ev[("candidate_pci_actual", s)]
            self.assertEqual(silent["after"], actual["after"])
            self.assertEqual(canon(silent["rows"]), canon(actual["image"]["base"]["rows"]))
        # all actual/control rows equal baseline all three steps; candidate no state gain
        for arm in ("candidate_pci_actual", "candidate_pci_oldword_control"):
            for s in range(3):
                self.assertEqual(
                    canon(self.ev[(arm, s)]["image"]["base"]["rows"]),
                    canon(self.ev[("baseline_current", s)]["image"]["base"]["rows"]),
                )

    def test_05_control_oldword_and_cost_formula(self):
        c = self.ev[("candidate_pci_oldword_control", 1)]
        self.assertEqual(c["pci_status"], "PROPOSED_NO_VALID_QUALIFICATION")
        self.assertEqual(len(c["pci_proposed"]["raw_word_changes"]), 1)
        self.assertEqual(c["pci_proposed"]["attempts"][0]["reason"], "derive_none")
        self.assertFalse(c["pci_committed"]["applied"])
        self.assertEqual(c["pci_committed"]["new_accepted"], [])
        for arm in ("candidate_pci_actual", "candidate_pci_oldword_control"):
            for s in range(3):
                ev = self.ev[(arm, s)]
                self.assertEqual(
                    ev["cost"],
                    ev["base_cost"] + ev["history_fixed_cost"] + ev["compare_cost"]
                    + ev["pci_scan_cost"] + ev["pci_attempt_cost"]
                    + ev["pci_closure_cost"] + ev["pci_staged_cost"]
                    + ev["pci_lifecycle_cost"],
                )
        for s in range(3):
            c = self.ev[("candidate_pci_oldword_control", s)]
            b = self.ev[("baseline_current", s)]
            self.assertEqual(canon(c["accepted"]), canon(b["accepted"]))
            self.assertEqual(canon(c["image"]["base"]["rows"]), canon(b["image"]["base"]["rows"]))

    def test_06_structural_refutation_scope_and_no_natural(self):
        self.assertTrue(self.res["boundaries"]["fixed_inputs_only"])
        self.assertTrue(self.res["boundaries"]["separate_preregistration_commit_before_execution"])
        self.assertTrue(self.res["boundaries"]["pins_checked_fail_closed_including_runner"])
        self.assertTrue(self.res["boundaries"]["no_natural_original_opening_or_natural_lineage"])
        self.assertFalse(self.res["natural_run"])
        self.assertEqual(self.res["summary"]["positive_chain_count"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
