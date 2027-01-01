#!/usr/bin/env python3
"""Static independent checks for U1H6 result, ledger, pins and criteria.

Reads committed/fixed result+ledger+pins+G1; does NOT execute any U1H6 or
U1-R machine transition.  Records the executed result as-is, including the
runner C1 list/tuple comparison bug and the over-broad all-mapping-steps
application at step 3.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = Path(__file__).resolve().parent
RESULT = ART / "u1h6_result.json"
LEDGER = ART / "u1h6_events.jsonl.gz"
PINS = ART / "u1h6_pins.json"
G1 = ROOT / "artifacts/U1_R_G1/world.jsonl.gz"
PREREG_COMMIT = "a53351fb1b7578cdd6ed35d7d3625b335392c50f"
PREREG_FILES = [
    "artifacts/U1H6_PRODUCT_VALUE_DETERMINED_PROCESSING_MAPPING_AND_JOINT_FUNCTION_COMPATIBILITY/U1H6_PREREGISTRATION.md",
    "artifacts/U1H6_PRODUCT_VALUE_DETERMINED_PROCESSING_MAPPING_AND_JOINT_FUNCTION_COMPATIBILITY/candidate/candidate_mav1.py",
    "artifacts/U1H6_PRODUCT_VALUE_DETERMINED_PROCESSING_MAPPING_AND_JOINT_FUNCTION_COMPATIBILITY/u1h6_runner.py",
    "artifacts/U1H6_PRODUCT_VALUE_DETERMINED_PROCESSING_MAPPING_AND_JOINT_FUNCTION_COMPATIBILITY/u1h6_pins.json",
]


def sha_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def canon(x):
    return json.loads(json.dumps(x, sort_keys=True, ensure_ascii=False))


def load():
    result = json.loads(RESULT.read_text())
    pins = json.loads(PINS.read_text())
    with gzip.open(LEDGER, "rt") as f:
        entries = [json.loads(line) for line in f]
    by_arm = {}
    for e in entries:
        by_arm.setdefault(e["arm"], {})[e["step"]] = e["event"]
    return result, pins, entries, by_arm


class U1H6StaticChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result, cls.pins, cls.entries, cls.by_arm = load()
        with gzip.open(G1, "rt") as f:
            cls.g1 = [json.loads(line) for line in f]

    def test_01_pins_and_prereg_commit(self):
        self.assertTrue(self.pins["g1_sha256"] == sha_file(G1))
        self.assertEqual(self.pins["contract_sha256"], sha_file(ROOT / PREREG_FILES[0]))
        self.assertEqual(self.pins["candidate_sha256"], sha_file(ROOT / PREREG_FILES[1]))
        self.assertEqual(self.pins["runner_sha256"], sha_file(ROOT / PREREG_FILES[2]))
        for rel, exp in self.pins["sources"].items():
            self.assertEqual(sha_file(ROOT / rel), exp)
        self.assertEqual(self.result["pre_registration_separate_commit_sha"], PREREG_COMMIT)
        self.assertTrue(self.result["pins"]["pins_ok"])
        subprocess.run(["git", "cat-file", "-e", PREREG_COMMIT + "^{commit}"],
                       cwd=ROOT, check=True, capture_output=True)
        diff = subprocess.run(["git", "diff", "--quiet", PREREG_COMMIT, "--", *PREREG_FILES],
                              cwd=ROOT, capture_output=True)
        self.assertEqual(diff.returncode, 0, "prereg files changed after pre-registration")

    def test_02_result_ledger_hashes_and_matrix(self):
        self.assertEqual(self.result["matrix"]["ledger_sha256"], sha_file(LEDGER))
        self.assertEqual(self.result["matrix"]["total_engineering_transitions"], 12)
        self.assertEqual(len(self.entries), 12)
        self.assertEqual(self.result["status"], "U1H6_PREREGISTERED_MATRIX_NO_POSITIVE_CHAIN")
        self.assertEqual(self.result["summary"]["positive_chain_count"], 0)
        self.assertEqual(self.result["errors"], [])
        self.assertTrue(self.result["summary"]["all_baseline_identity_ok"])
        self.assertFalse(self.result["natural_run"])
        self.assertFalse(self.result["ready_to_run"])
        for arm in ("baseline_current", "candidate_mav_actual", "candidate_mav_variant0"):
            self.assertEqual(sorted(self.by_arm[arm]), [0, 1, 2, 3])
            for s in range(4):
                ev = self.by_arm[arm][s]
                self.assertEqual(ev["tick"], 4450 + s)
                self.assertEqual(ev["status"], "COMMIT")
                if s:
                    self.assertEqual(ev["before"], self.by_arm[arm][s - 1]["after"])

    def test_03_baseline_ledger_equals_g1_archive(self):
        fields = ("tick", "before", "after", "status", "accepted", "offered",
                  "relation_changes", "pre_rel", "activation", "conflict", "cost")
        for s in range(4):
            ev = self.by_arm["baseline_current"][s]
            rec = self.g1[288 + 1 + s]
            for k in fields:
                self.assertEqual(canon(ev[k]), canon(rec[k]), (s, k))

    def test_04_acceptance_and_symmetric_conflict_no_old_priority(self):
        for arm in ("candidate_mav_actual", "candidate_mav_variant0"):
            for s in range(4):
                ev = self.by_arm[arm][s]
                fp = canon(ev["first_pass_accepted"])
                acc = canon(ev["accepted"])
                self.assertTrue(all(r in acc for r in fp))
                # Accepted writes are internally consistent and present in final rows.
                vals = {}
                for r in acc:
                    for f, v in r["writes"]:
                        ft = tuple(f)
                        if ft in vals:
                            self.assertEqual(vals[ft], v)
                        vals[ft] = v
                rows = ev["image"]["base"]["rows"]
                for ft, v in vals.items():
                    self.assertEqual(rows[ft[0]][ft[1]], v)
                self.assertEqual([r for r in ev.get("mav_rejected", [])
                                  if r.get("reason") == "symmetric_writer_conflict"], [])
        sym = self.result["openings"][0]["c3_symmetric_rule_check"]
        self.assertTrue(sym["both_writers_rejected"])
        self.assertTrue(sym["no_old_priority"])
        src = (ROOT / PREREG_FILES[1]).read_text()
        self.assertIn("symmetric_writer_conflict", src)
        self.assertNotIn("conflict_with_first_pass", src)

    def test_05_step0_material_value_consumed_and_target_mapping(self):
        a = self.by_arm["candidate_mav_actual"][0]
        v = self.by_arm["candidate_mav_variant0"][0]
        self.assertEqual(a["mav_status"], "COMMIT_VALUE_MAPPING")
        amap = {d["address"]: d for d in a["mav_mapping_details"] if d["decision"]}
        vmap = {d["address"]: d for d in v["mav_mapping_details"] if d["decision"]}
        self.assertEqual(sorted(amap), [64, 68, 72])
        self.assertEqual(sorted(vmap), [64, 68, 72])
        # Reconstruct first-pass rows1 from pre_rel + first_pass accepted writes.
        fp_rows = [list(r) for r in a["pre_rel"]]
        for r in a["first_pass_accepted"]:
            for f, val in r["writes"]:
                fp_rows[f[0]][f[1]] = val
        self.assertEqual(a["pre_rel"][1][27], 0)
        self.assertEqual(fp_rows[1][27], 2)
        offered = {(r["actor"], r["address"]): r for r in a["offered"]}
        for addr in (64, 68, 72):
            d = amap[addr]
            dv = vmap[addr]
            self.assertEqual(d["source_field"], [1, 27])
            self.assertEqual(d["actual_value"], 2)
            self.assertEqual(d["selected_value"], 2)
            self.assertEqual(d["source_consumed"], [[1, 27], 2])
            self.assertEqual(d["target_reads"], [[[1, 11], 0]])
            self.assertEqual(d["writes"], [[[1, 4], 0]])
            self.assertEqual(dv["selected_value"], 0)
            self.assertEqual(dv["source_consumed"], [[1, 27], 0])
            self.assertEqual(dv["target_reads"], [[[1, 9], 2]])
            self.assertEqual(dv["writes"], [[[1, 4], 2]])
            # Original offered relation actually read the source material field.
            self.assertIn([[1, 27], 0], offered[(1, addr)]["reads"])
            # New mapped relation is accepted and retained.
            self.assertTrue(any(r["actor"] == 1 and r["address"] == addr
                                and r["kind"] == "READ" and r["writes"] == d["writes"]
                                for r in a["accepted"]))
            self.assertTrue(any(r["actor"] == 1 and r["address"] == addr
                                and r["writes"] == dv["writes"]
                                for r in v["accepted"]))

    def test_06_runner_c1_bug_disclosed_not_hidden(self):
        op = self.result["openings"][0]
        self.assertFalse(op["c1_material_value_consumed_read"])
        for d in op["c1_details"]:
            self.assertFalse(d["offered_relation_read_source"])
            self.assertTrue(d["source_is_material"])
            self.assertTrue(d["source_was_changed_by_first_pass"])
            self.assertTrue(d["source_consumed_equals_rows1_value"])
            self.assertTrue(d["source_consumed_equals_selected"])
            self.assertTrue(d["accepted_relation_present"])
            self.assertTrue(d["target_read_uses_selected_address"])
            self.assertTrue(d["mapped_writes_nonempty"])
        # Independent evidence from ledger: offered reads do contain [1,27].
        a0 = self.by_arm["candidate_mav_actual"][0]
        offered = {(r["actor"], r["address"]): r for r in a0["offered"]}
        for addr in (64, 68, 72):
            self.assertIn([[1, 27], 0], offered[(1, addr)]["reads"])
        # Thus C1 false is a runner in-memory list/tuple comparison bug.
        # Substantive C1 properties hold in ledger, but official pre-registered
        # result stays false/as-is; no rerun or posthoc criterion change.

    def test_07_value_counterfactual_and_old_production(self):
        a = self.by_arm["candidate_mav_actual"][0]
        v = self.by_arm["candidate_mav_variant0"][0]
        b = self.by_arm["baseline_current"][0]
        self.assertEqual(canon(a["pre_rel"]), canon(v["pre_rel"]))
        self.assertEqual(canon(a["history"]), canon(v["history"]))
        self.assertEqual(canon(a["first_pass_accepted"]), canon(v["first_pass_accepted"]))
        self.assertEqual(canon(a["first_pass_accepted"]), canon(b["accepted"]))
        self.assertEqual(canon(a["first_pass_accepted"]), [
            canon(r) for r in a["first_pass_accepted"]
        ])
        ar, vr, br = (a["image"]["base"]["rows"], v["image"]["base"]["rows"],
                      b["image"]["base"]["rows"])
        self.assertEqual(ar[1][4], 0)
        self.assertEqual(vr[1][4], 2)
        self.assertEqual(br[1][4], 2)
        self.assertEqual(vr, br)
        self.assertEqual(a["relation_changes"],
                         [[[1, 4], 2, 0], [[1, 27], 0, 2], [[2, 9], 1, 0]])
        self.assertEqual(v["relation_changes"],
                         [[[1, 27], 0, 2], [[2, 9], 1, 0]])
        # Old first-pass writes survive in both candidate arms.
        self.assertEqual(ar[1][27], 2)
        self.assertEqual(vr[1][27], 2)
        self.assertEqual(ar[2][9], 0)
        self.assertEqual(vr[2][9], 0)
        self.assertTrue(self.result["openings"][0]["c2_effective_consequence"])
        c4 = self.result["openings"][0]["c4_details"]
        self.assertTrue(c4[0]["ok"])
        self.assertFalse(c4[1]["ok"])
        self.assertTrue(c4[1]["pre_rel_equal"] is False)

    def test_08_all_mapping_steps_overbreadth_at_step3(self):
        op = self.result["openings"][0]
        # Step0 satisfies C1 substantive (bug aside), C2, C3, C4, C5.
        self.assertTrue(op["c3_details"][0]["ok"])
        self.assertTrue(op["c4_details"][0]["ok"])
        self.assertTrue(op["c5_details"][0]["ok"])
        # Step3 also maps but is already post-divergence and terminal in window.
        self.assertFalse(op["c3_details"][3]["ok"])
        self.assertTrue(op["c3_details"][3]["first_pass_equals_baseline_required"])
        self.assertFalse(op["c3_details"][3]["first_pass_equals_baseline"])
        self.assertTrue(op["c3_details"][3]["final_contains_first_pass"])
        self.assertFalse(op["c4_details"][1]["ok"])
        self.assertFalse(op["c5_details"][1]["ok"])
        self.assertEqual(op["c5_details"][1]["later"], [])
        self.assertFalse(op["pre_registered_positive_chain"])

    def test_09_cost_formula_and_extra_cost(self):
        for s in range(4):
            a = self.by_arm["candidate_mav_actual"][s]
            v = self.by_arm["candidate_mav_variant0"][s]
            b = self.by_arm["baseline_current"][s]
            self.assertEqual(a["cost"], a["base_cost"] + a["history_fixed_cost"]
                             + a["compare_cost"] + a["mav_extra_cost"])
            self.assertEqual(v["cost"], v["base_cost"] + v["history_fixed_cost"]
                             + v["compare_cost"] + v["mav_extra_cost"])
            self.assertEqual(a["compare_cost"], a["compare_cost"])  # charged field present
            expected_extra = sum(
                1 + len(d["reads"]) for d in a.get("mav_mapping_details", [])
                if d.get("decision")
            )
            self.assertEqual(a["mav_extra_cost"], expected_extra)
            self.assertEqual(v["mav_extra_cost"], sum(
                1 + len(d["reads"]) for d in v.get("mav_mapping_details", [])
                if d.get("decision")
            ))
        a0, b0 = self.by_arm["candidate_mav_actual"][0], self.by_arm["baseline_current"][0]
        self.assertEqual(a0["mav_extra_cost"], 30)
        self.assertEqual(a0["cost"] - b0["cost"], 30)
        self.assertEqual(self.by_arm["candidate_mav_actual"][1]["mav_extra_cost"], 0)
        self.assertEqual(self.by_arm["candidate_mav_actual"][2]["mav_extra_cost"], 0)
        self.assertEqual(self.by_arm["candidate_mav_actual"][3]["mav_extra_cost"], 30)

    def test_10_finite_continuation_after_step0(self):
        c5 = self.result["openings"][0]["c5_details"][0]
        self.assertTrue(c5["ok"])
        for later in c5["later"]:
            self.assertTrue(later["before_chain_actual"])
            self.assertTrue(later["before_chain_variant"])
            self.assertGreater(later["write_count_actual"], 0)
            self.assertGreater(later["write_count_variant"], 0)
        self.assertEqual(self.by_arm["candidate_mav_actual"][1]["accepted"] and True, True)
        self.assertEqual(self.by_arm["candidate_mav_actual"][3]["accepted"] and True, True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
