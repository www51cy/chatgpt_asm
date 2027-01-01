#!/usr/bin/env python3
"""Static independent checks for U1H7 zero-transition analysis.

No U1-R/U1H7 transition is executed.  The test reads the committed U1H6
ledger/result, frozen U1-R source and U1H7 analysis JSON, and independently
recomputes the fixed-ledger structural facts it asserts.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SRC = ROOT / "bases/U1-R/src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from u1r import state as st

U1H6 = ROOT / "artifacts/U1H6_PRODUCT_VALUE_DETERMINED_PROCESSING_MAPPING_AND_JOINT_FUNCTION_COMPATIBILITY"
LEDGER = U1H6 / "u1h6_events.jsonl.gz"
RESULT = HERE / "u1h7_analysis_result.json"
G1 = ROOT / "artifacts/U1_R_G1/world.jsonl.gz"


def sha_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_ledger():
    out = {}
    with gzip.open(LEDGER, "rt") as f:
        for line in f:
            e = json.loads(line)
            out[(e["arm"], e["step"])] = e["event"]
    return out


def closure_check(pre_rel, accepted):
    producers = {}
    for r in accepted:
        for f, v in r["writes"]:
            producers.setdefault((int(f[0]), int(f[1]), v), []).append(
                [r["actor"], r["address"]]
            )
    violations = []
    for r in accepted:
        for f, v in r["reads"]:
            j, k = int(f[0]), int(f[1])
            if pre_rel[j][k] == v:
                continue
            if (j, k, v) not in producers:
                violations.append({
                    "consumer": [r["actor"], r["address"]],
                    "read_field": [j, k],
                    "read_value": v,
                    "pre_rel_value": pre_rel[j][k],
                })
    return violations


def symmetric_rule(pre_rel, old_accepted, new_candidates, tick):
    pre_rel = tuple(tuple(r) for r in pre_rel)
    combined = [dict(r) for r in old_accepted] + [dict(r) for r in new_candidates]
    values = {}
    for r in combined:
        for f, v in r["writes"]:
            values.setdefault((int(f[0]), int(f[1])), set()).add(v)
    conflicts = sorted(f for f, vs in values.items() if len(vs) > 1)
    cset = set(conflicts)
    survivors, rejected = [], []
    for r in combined:
        hit = sorted({tuple(map(int, f)) for f, _ in r["writes"]} & cset)
        if hit:
            rejected.append([r["actor"], r["address"]])
        else:
            survivors.append(r)
    union = {}
    for r in survivors:
        for f, v in r["writes"]:
            key = (int(f[0]), int(f[1]))
            assert key not in union or union[key] == v
            union[key] = v
    rows = st.patch(pre_rel, union)
    if not st.legal(rows, tick):
        return pre_rel, [], survivors, rejected, conflicts, "Q_REJECT"
    return rows, [json.loads(json.dumps(r)) for r in survivors], survivors, rejected, conflicts, "COMMIT"


class U1H7StaticChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = json.loads(RESULT.read_text())
        cls.ledger = load_ledger()

    def test_01_zero_transition_and_input_binding(self):
        r = self.result
        self.assertEqual(r["machine_transitions"], 0)
        self.assertFalse(r["natural_run"])
        self.assertFalse(r["ready_to_run"])
        self.assertEqual(r["status"],
                         "U1H7_ZERO_TRANSITION_ANALYSIS_STRUCTURAL_GAPS_NO_POSITIVE_CHAIN")
        pins = json.loads((U1H6 / "u1h6_pins.json").read_text())
        self.assertEqual(r["inputs"]["g1_sha256"], sha_file(G1))
        self.assertEqual(r["inputs"]["g1_sha256"], pins["g1_sha256"])
        for relp, exp in pins["sources"].items():
            self.assertEqual(r["inputs"]["frozen_sources"][relp], exp)
            self.assertEqual(sha_file(ROOT / relp), exp)
        self.assertEqual(r["inputs"]["u1h6_candidate_sha256"], pins["candidate_sha256"])
        self.assertEqual(r["inputs"]["u1h6_contract_sha256"], pins["contract_sha256"])
        self.assertEqual(r["inputs"]["u1h6_runner_sha256"], pins["runner_sha256"])
        u6res = json.loads((U1H6 / "u1h6_result.json").read_text())
        self.assertEqual(r["inputs"]["u1h6_ledger_sha256"],
                         u6res["matrix"]["ledger_sha256"])
        self.assertEqual(sha_file(LEDGER), r["inputs"]["u1h6_ledger_sha256"])
        self.assertEqual(sha_file(U1H6 / "u1h6_result.json"),
                         r["inputs"]["u1h6_result_sha256"])

    def test_02_source_rule_content_boundary(self):
        sf = self.result["source_facts"]
        self.assertTrue(all(sf.values()))
        native = (ROOT / "bases/U1-R/src/u1r/relations.py").read_text()
        self.assertIn("word=tuple(cell(j,i) for i in range(k,k+4))", native)
        self.assertIn("addr(j,0,92)", native)
        self.assertIn("p=get(j,P0) if arg==8 else arg", native)
        self.assertNotIn("rows1", native)
        cand = (U1H6 / "candidate/candidate_mav1.py").read_text()
        self.assertIn("selected = actual_value if mode == \"actual\" else (actual_value + 1) % 3", cand)
        self.assertIn("reads[src] = view[src[0]][src[1]]", cand)
        self.assertIn("mapped = rel.Rel(", cand)

    def test_03_mapping_view_not_native_consumed_or_committed(self):
        mf = self.result["mapping_facts"]
        self.assertEqual(len(mf), 12)
        self.assertTrue(all(not m["source_in_native_consumed"] for m in mf))
        self.assertTrue(all(m["native_derived_equals_ledger_word"] for m in mf))
        self.assertTrue(all(m["final_rows_P0_actor"] != m["selected_value"] for m in mf))
        self.assertTrue(all(m["final_rows_source_value"] == 2 for m in mf))
        actual_selected = sorted({m["selected_value"] for m in mf
                                  if m["arm"] == "candidate_mav_actual"})
        variant_selected = sorted({m["selected_value"] for m in mf
                                   if m["arm"] == "candidate_mav_variant0"})
        self.assertEqual(actual_selected, [2])
        self.assertEqual(variant_selected, [0])
        mismatched_source = [m for m in mf if m["final_rows_source_value"] != m["selected_value"]]
        self.assertEqual(len(mismatched_source), 6)
        self.assertTrue(all(m["arm"] == "candidate_mav_variant0" for m in mismatched_source))
        sample = [m for m in mf if m["arm"] == "candidate_mav_actual" and m["step"] == 0
                  and m["address"] == 64][0]
        consumed_fields = [f[0] for f in sample["native_consumed_fields"]]
        self.assertNotIn([1, 27], consumed_fields)
        self.assertIn([1, 11], consumed_fields)
        self.assertEqual(sample["selected_value"], 2)
        self.assertEqual(sample["final_rows_P0_actor"], 18)

    def test_04_causal_closure_committed_violations_recomputed(self):
        total = 0
        violating = []
        for arm in ("baseline_current", "candidate_mav_actual", "candidate_mav_variant0"):
            for s in range(4):
                ev = self.ledger[(arm, s)]
                v = closure_check(ev["pre_rel"], ev["accepted"])
                total += len(v)
                if v:
                    violating.append((arm, s, len(v)))
        self.assertEqual(total, 15)
        self.assertEqual(violating, [
            ("candidate_mav_actual", 0, 3),
            ("candidate_mav_actual", 3, 3),
            ("candidate_mav_variant0", 0, 3),
            ("candidate_mav_variant0", 3, 6),
        ])
        rec = self.result["closure_checks_committed_events"]
        self.assertEqual(sum(len(x["violations"]) for x in rec), 15)
        self.assertTrue(all(x["closed"] for x in rec if x["arm"] == "baseline_current"))
        variant3 = [x for x in rec
                    if x["arm"] == "candidate_mav_variant0" and x["step"] == 3][0]
        self.assertTrue(any(v["read_field"] == [1, 56] and v["read_value"] == 0
                            and v["pre_rel_value"] == 1 for v in variant3["violations"]))
        actual0 = [x for x in rec
                   if x["arm"] == "candidate_mav_actual" and x["step"] == 0][0]
        self.assertTrue(any(v["read_field"] == [1, 2] and v["read_value"] == 2
                            and v["pre_rel_value"] == 18 for v in actual0["violations"]))

    def test_05_constructed_dangling_consumer_negative_control(self):
        X0 = self.ledger[("candidate_mav_actual", 0)]["pre_rel"]
        self.assertEqual(X0[1][27], 0)
        P = {"actor": 1, "address": 56, "kind": "WRITE", "reads": [],
             "writes": [[[1, 27], 2], [[0, 4], 0]]}
        Q = {"actor": 0, "address": 76, "kind": "LOAD", "reads": [],
             "writes": [[[0, 4], 1]]}
        C = {"actor": 1, "address": 64, "kind": "READ",
             "reads": [[[1, 27], 2]], "writes": [[[1, 4], 0]]}
        rows, acc, _, rejected, conflicts, status = symmetric_rule(
            X0, [P, Q], [C], 4450)
        self.assertEqual(status, "COMMIT")
        self.assertEqual(conflicts, [(0, 4)])
        self.assertEqual(rejected, [[1, 56], [0, 76]])
        self.assertEqual(len(acc), 1)
        self.assertEqual(acc[0]["actor"], 1)
        self.assertEqual(acc[0]["address"], 64)
        v = closure_check(X0, acc)
        self.assertTrue(any(x["read_field"] == [1, 27] and x["read_value"] == 2
                            for x in v))
        dc = self.result["constructed_dangling_consumer_negative_control"]
        self.assertTrue(dc["accepted_consumer_reads_dangling_source"])
        self.assertEqual(dc["status"], "COMMIT")
        self.assertEqual(dc["conflict_fields"], [[0, 4]])
        self.assertTrue(dc["note"].startswith("Constructed structural negative control"))

    def test_06_cross_tick_old_function_loss_recomputed(self):
        b1 = self.ledger[("baseline_current", 1)]
        a1 = self.ledger[("candidate_mav_actual", 1)]
        b_load = [r for r in b1["accepted"]
                  if r["actor"] == 1 and r["address"] == 76 and r["kind"] == "LOAD"]
        a_load = [r for r in a1["accepted"]
                  if r["actor"] == 1 and r["address"] == 76 and r["kind"] == "LOAD"]
        self.assertEqual(len(b_load), 1)
        self.assertEqual(len(a_load), 0)
        self.assertEqual(b_load[0]["writes"], [[[1, 4], 1]])
        act = [r for r in a1["activated"]
               if any(int(f[0]) == 1 and int(f[1]) == 4 for f, _ in r["writes"])]
        vals = sorted({v for r in act for f, v in r["writes"]
                       if int(f[0]) == 1 and int(f[1]) == 4})
        self.assertEqual(vals, [0, 1])
        self.assertIn([1, 4], a1["conflict"])
        ce = self.result["tick4451_old_function_loss"]
        self.assertTrue(ce["old_function_lost"])
        self.assertTrue(ce["baseline_has_LOAD76"])
        self.assertFalse(ce["actual_has_LOAD76"])
        lost = [x["lost_count"] for x in self.result["cross_tick_retention"]]
        self.assertEqual(lost, [0, 1, 1, 0])
        r1 = self.result["cross_tick_retention"][1]
        self.assertEqual(r1["lost_old_functions"][0]["address"], 76)
        self.assertEqual(r1["lost_old_functions"][0]["kind"], "LOAD")

    def test_07_rule_content_and_propositions_summary(self):
        rc = self.result["rule_content_assessment"]
        self.assertEqual(rc["published_mav1_mapping_count"], 12)
        self.assertEqual(rc["published_mav1_source_in_native_consumed_count"], 0)
        self.assertEqual(rc["published_mav1_final_source_not_selected_count"], 6)
        self.assertEqual(rc["published_mav1_selected_not_committed_P0_count"], 12)
        self.assertTrue(rc["native_material_word_decode"])
        self.assertTrue(rc["native_material_addr_set0_offsets_0_4"])
        self.assertTrue(rc["published_mav1_wrapper_formula_and_view"])
        props = self.result["propositions_and_minimal_changes"]
        self.assertIn("REFUTED_FOR_U1H6_MAV1", props["P1_rule_equals_content"]["status"])
        self.assertIn("STRUCTURAL_GAP", props["P2_causal_closure"]["status"])
        self.assertIn("REFUTED_ON_FIXED_U1H6_HISTORY",
                      props["P3_cross_tick_old_function_retention"]["status"])
        self.assertIn("FINITE_STRUCTURAL_LEMMA", props["P4_conflict_lemma"]["status"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
