#!/usr/bin/env python3
"""Static checks for the executed U1H9 matrix (no new transitions).

Reads committed result/ledger/pins/G1 and verifies the as-is outcome,
including substantive step0 qualification, step1 conflict fallback, and the
two pre-registered criterion/record defects (C3 note field, C4 every-step
raw-change wording).  Does not modify/rerun execution.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
ART = HERE
RESULT = ART / "u1h9_result.json"
LEDGER = ART / "u1h9_events.jsonl.gz"
PINS = ART / "u1h9_pins.json"
G1 = ROOT / "artifacts/U1_R_G1/world.jsonl.gz"
PREREG_COMMIT = "2101b080bfc7b704c45b01340900f3abaf0f8bc1"
PREREG_FILES = [
    "artifacts/U1H9_MATERIAL_ORGANIZATION_LIFECYCLE_READER_AND_CONTINUOUS_PRODUCTION_COUPLING_CONSTRUCTION/U1H9_PREREGISTRATION.md",
    "artifacts/U1H9_MATERIAL_ORGANIZATION_LIFECYCLE_READER_AND_CONTINUOUS_PRODUCTION_COUPLING_CONSTRUCTION/candidate/candidate_mlc1.py",
    "artifacts/U1H9_MATERIAL_ORGANIZATION_LIFECYCLE_READER_AND_CONTINUOUS_PRODUCTION_COUPLING_CONSTRUCTION/u1h9_runner.py",
    "artifacts/U1H9_MATERIAL_ORGANIZATION_LIFECYCLE_READER_AND_CONTINUOUS_PRODUCTION_COUPLING_CONSTRUCTION/u1h9_pins.json",
]


def sha_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def canon(x):
    return json.loads(json.dumps(x, sort_keys=True, ensure_ascii=False))


class U1H9StaticChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = json.loads(RESULT.read_text())
        cls.pins = json.loads(PINS.read_text())
        with gzip.open(LEDGER, "rt") as f:
            entries = [json.loads(line) for line in f]
        cls.entries = entries
        cls.ev = {(e["arm"], e["step"]): e["event"] for e in entries}
        with gzip.open(G1, "rt") as f:
            cls.g1 = [json.loads(line) for line in f]

    def test_01_prereg_pins_and_as_is_status(self):
        self.assertEqual(self.result["status"], "U1H9_PREREGISTERED_MATRIX_NO_POSITIVE_CHAIN")
        self.assertEqual(self.result["matrix"]["total_engineering_transitions"], 9)
        self.assertEqual(self.result["errors"], [])
        self.assertTrue(self.result["matrix"]["all_baseline_identity_ok"])
        self.assertTrue(self.result["pins"]["pins_ok"])
        self.assertEqual(self.result["pre_registration_separate_commit_sha"], PREREG_COMMIT)
        self.assertFalse(self.result["natural_run"])
        self.assertFalse(self.result["ready_to_run"])
        self.assertEqual(len(self.entries), 9)
        for key in ("g1_sha256", "contract_sha256", "candidate_sha256", "runner_sha256"):
            self.assertIn(key, self.pins)
        self.assertEqual(sha_file(ART / "candidate/candidate_mlc1.py"), self.pins["candidate_sha256"])
        self.assertEqual(sha_file(ART / "u1h9_runner.py"), self.pins["runner_sha256"])
        self.assertEqual(sha_file(ART / "U1H9_PREREGISTRATION.md"), self.pins["contract_sha256"])
        subprocess.run(["git", "cat-file", "-e", PREREG_COMMIT + "^{commit}"],
                       cwd=ROOT, check=True, capture_output=True)
        diff = subprocess.run(["git", "diff", "--quiet", PREREG_COMMIT, "--", *PREREG_FILES],
                              cwd=ROOT, capture_output=True)
        self.assertEqual(diff.returncode, 0, "pre-registration files changed after prereg commit")
        self.assertEqual(self.result["matrix"]["ledger_sha256"], sha_file(LEDGER))

    def test_02_matrix_continuity_and_baseline_matches_g1(self):
        fields = ("tick", "before", "after", "status", "accepted", "offered",
                  "relation_changes", "pre_rel", "activation", "conflict", "cost")
        for arm in ("baseline_current", "candidate_mlc_actual", "candidate_mlc_oldword_control"):
            for s in range(3):
                ev = self.ev[(arm, s)]
                self.assertEqual(ev["tick"], 41062 + s)
                self.assertEqual(ev["profile"], "unified")
                self.assertEqual(ev["status"], "COMMIT")
                if s:
                    self.assertEqual(ev["before"], self.ev[(arm, s - 1)]["after"])
        for s in range(3):
            ev = self.ev[("baseline_current", s)]
            rec = self.g1[77 + s]
            for k in fields:
                self.assertEqual(canon(ev.get(k)), canon(rec.get(k)), (s, k))

    def test_03_actual_step0_real_material_word_qualification(self):
        ev = self.ev[("candidate_mlc_actual", 0)]
        base = self.ev[("baseline_current", 0)]
        self.assertEqual(ev["mlc_status"], "QUALIFICATION_COMMIT")
        self.assertEqual(ev["status"], "COMMIT")
        raw = ev["mlc_raw_word_changes"]
        self.assertEqual(len(raw), 1)
        self.assertEqual(raw[0]["actor"], 1)
        self.assertEqual(raw[0]["window"], 28)
        self.assertEqual(raw[0]["old_word"], [1, 2, 2, 2])
        self.assertEqual(raw[0]["new_word"], [1, 0, 2, 2])
        self.assertEqual(len(ev["mlc_qualifications"]), 1)
        q = ev["mlc_qualifications"][0]
        self.assertEqual(q["actor"], 1)
        self.assertEqual(q["rows1_S"], 3)
        self.assertEqual(q["final_S"], 2)
        self.assertEqual(q["final_FAULT"], 0)
        self.assertEqual(len(ev["mlc_new_accepted"]), 1)
        n = ev["mlc_new_accepted"][0]
        self.assertEqual((n["actor"], n["address"], n["relation"]["kind"]), (1, 28, "ZERO0"))
        self.assertEqual(n["new_word"], [1, 0, 2, 2])
        self.assertEqual(n["relation"]["writes"], [[[1, 2], 0]])
        sources = n["changed_material_read_sources"]
        self.assertEqual(len(sources), 1)
        self.assertEqual(sources[0]["field"], [1, 38])
        self.assertEqual(sources[0]["value"], 0)
        self.assertEqual(sorted(sources[0]["producers"]), ["S1:1:32", "S1:1:56"])
        accepted_keys = {(r["actor"], r["address"]) for r in ev["accepted"]}
        self.assertIn((1, 32), accepted_keys)
        self.assertIn((1, 56), accepted_keys)
        self.assertIn((1, 28), accepted_keys)
        self.assertTrue(any(r["actor"] == 1 and r["address"] == 28
                            and r["kind"] == "ZERO0" and r["writes"] == [[[1, 2], 0]]
                            for r in ev["accepted"]))
        # lifecycle state differs from baseline: S2 vs S3 and HALT functions superseded
        self.assertEqual(ev["image"]["base"]["rows"][1][1], 2)
        self.assertEqual(base["image"]["base"]["rows"][1][1], 3)
        self.assertEqual(len(ev["mlc_superseded"]), 4)
        self.assertEqual(sorted(x["producer_id"] for x in ev["mlc_superseded"]),
                         ["S1:1:0", "S1:1:28", "S1:1:72", "S1:1:80"])
        self.assertTrue(all(x["reasons"] for x in ev["mlc_superseded"]))
        self.assertIn([1, 4], ev["conflict"])
        self.assertTrue(self.result["openings"][0]["c1_material_word_qualification_production"])

    def test_04_actual_step1_conflict_fallback_and_step2_no_production(self):
        e1 = self.ev[("candidate_mlc_actual", 1)]
        self.assertEqual(e1["mlc_status"], "QUALIFICATION_FALLBACK_CONFLICT_OR_ILLEGAL")
        self.assertEqual(e1["mlc_raw_word_changes"][0]["old_word"], [1, 2, 2, 2])
        self.assertEqual(e1["mlc_raw_word_changes"][0]["new_word"], [0, 2, 2, 2])
        self.assertEqual(len(e1["mlc_attempts"]), 1)
        att = e1["mlc_attempts"][0]
        self.assertTrue(att["decision"])
        self.assertEqual(att["derived_kind"], "WRITE")
        self.assertEqual(att["derived_writes"], [[[0, 9], 1]])
        # old retained WRITE@76 writes conflicting [0,9]=0, causing fallback
        self.assertTrue(any(r["actor"] == 1 and r["address"] == 76
                            and r["writes"] == [[[0, 9], 0]] for r in e1["first_pass_accepted"]))
        self.assertEqual(e1["image"]["base"]["rows"][1][1], 3)
        self.assertEqual(e1["mlc_new_accepted"], [])
        self.assertEqual(e1["mlc_lifecycle_writes"], [])
        e2 = self.ev[("candidate_mlc_actual", 2)]
        self.assertEqual(e2["mlc_status"], "NO_RAW_WORD_CHANGE")
        self.assertEqual(e2["accepted"], [])
        self.assertEqual(e2["pre_rel"][1][1], 3)
        self.assertFalse(self.result["openings"][0]["c2_lifecycle_continuous_reader"])

    def test_05_c3_false_is_record_schema_not_kept_loss(self):
        op = self.result["openings"][0]
        self.assertFalse(op["c3_old_new_atomic_conflict"])
        for s, d in enumerate(op["c3_details"]):
            self.assertTrue(d["kept_present_in_final"])
            self.assertTrue(d["kept_writes_present"])
            self.assertTrue(d["conflicts_recorded"])
            self.assertGreater(d["kept_nonhalt_count"], 0)
            # runner required a "note" inside each mlc_superseded entry, but
            # candidate put note in mlc_conflicts; superseded entries only have
            # producer_id/reasons/relation.  This is the sole C3 false cause.
            self.assertFalse(d["supersede_records_complete"])
            ev = self.ev[("candidate_mlc_actual", d["step"])]
            self.assertTrue(all("reasons" in x and "relation" in x
                                for x in ev["mlc_superseded"]))
            self.assertTrue(all("note" in x for x in ev["mlc_conflicts"]))
            self.assertTrue(all("note" not in x for x in ev["mlc_superseded"]))

    def test_06_c4_false_is_every_step_wording_and_control_is_baseline_equal(self):
        op = self.result["openings"][0]
        self.assertFalse(op["c4_oldword_control"])
        c4 = op["c4_details"]
        self.assertTrue(c4[0]["ok"])
        self.assertFalse(c4[1]["ok"])
        self.assertFalse(c4[1]["raw_word_changes_present"])
        self.assertTrue(c4[2]["ok"])
        for s in range(3):
            c = self.ev[("candidate_mlc_oldword_control", s)]
            b = self.ev[("baseline_current", s)]
            self.assertEqual(c["mlc_qualifications"], [])
            self.assertEqual(c["mlc_new_accepted"], [])
            self.assertTrue(canon(c["accepted"]) == canon(b["accepted"]))
            self.assertTrue(canon(c["image"]["base"]["rows"]) == canon(b["image"]["base"]["rows"]))
        # baseline step1 genuinely has no raw accepted material-word change
        self.assertEqual(self.ev[("baseline_current", 1)]["accepted"], [])
        self.assertEqual(op["pre_registered_positive_chain"], False)

    def test_07_cost_explicit_and_no_positive_label(self):
        for arm in ("candidate_mlc_actual", "candidate_mlc_oldword_control"):
            for s in range(3):
                ev = self.ev[(arm, s)]
                self.assertEqual(
                    ev["cost"],
                    ev["base_cost"] + ev["history_fixed_cost"] + ev["compare_cost"]
                    + ev["mlc_scan_cost"] + ev["mlc_attempt_cost"]
                    + ev["mlc_lifecycle_cost"],
                )
        self.assertEqual(self.result["summary"]["positive_chain_count"], 0)
        self.assertTrue(self.result["summary"]["no_positive_chain_in_preregistered_matrix"])
        self.assertEqual(self.result["status"], "U1H9_PREREGISTERED_MATRIX_NO_POSITIVE_CHAIN")
        self.assertEqual(self.result["summary"]["positive_chain_openings"], [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
