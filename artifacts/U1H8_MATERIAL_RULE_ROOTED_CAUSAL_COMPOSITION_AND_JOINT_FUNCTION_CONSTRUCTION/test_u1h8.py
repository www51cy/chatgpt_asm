#!/usr/bin/env python3
"""Static checks for U1H8 concrete candidate MRR-1 and fixed-G1 refutation.

No U1H8/U1-R transition is executed.  Independent recomputation uses only the
fixed G1 archive records and frozen pure state/relations derive/patch/legal.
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
CANDDIR = HERE / "candidate"
for p in (str(SRC), str(CANDDIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from u1r import state as st
from u1r import relations as rel
import candidate_mrr1 as cand

G1 = ROOT / "artifacts/U1_R_G1/world.jsonl.gz"
RESULT = HERE / "u1h8_analysis_result.json"


def sha_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rel_from_image(d):
    return rel.Rel(
        int(d["actor"]), int(d["address"]), tuple(d["word"]), d["kind"],
        tuple(((int(f[0]), int(f[1])), v) for f, v in d["reads"]),
        tuple(((int(f[0]), int(f[1])), v) for f, v in d["writes"]),
    )


def derive_map(rows, active, occ, t, profile):
    windows = range(48 if profile == "compat" else 0, 92, 4)
    out = {}
    for j in active:
        for k in windows:
            r = rel.derive(rows, j, k, t, occ, active)
            if r is not None:
                out[(j, k)] = r
    return out


class U1H8StaticChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = json.loads(RESULT.read_text())
        with gzip.open(G1, "rt") as f:
            cls.g1 = [json.loads(line) for line in f]
        pins = json.loads((ROOT / "artifacts/U1H6_PRODUCT_VALUE_DETERMINED_PROCESSING_MAPPING_AND_JOINT_FUNCTION_COMPATIBILITY/u1h6_pins.json").read_text())
        cls.u1h6_pins = pins

    def test_01_zero_transition_status_and_input_binding(self):
        r = self.result
        self.assertEqual(r["machine_transitions"], 0)
        self.assertFalse(r["natural_run"])
        self.assertFalse(r["ready_to_run"])
        self.assertEqual(r["status"],
                         "U1H8_STRUCTURAL_REFUTATION_MRR1_FIXED_G1_NO_NEW_EXECUTABLE_RELATION")
        self.assertEqual(r["candidate_id"], cand.CANDIDATE_ID)
        self.assertEqual(r["candidate_sha256"], sha_file(CANDDIR / "candidate_mrr1.py"))
        self.assertEqual(r["inputs"]["g1_sha256"], sha_file(G1))
        self.assertEqual(r["inputs"]["g1_sha256"], self.u1h6_pins["g1_sha256"])
        for relp, exp in self.u1h6_pins["sources"].items():
            self.assertEqual(r["inputs"]["frozen_sources"][relp], exp)
            self.assertEqual(sha_file(ROOT / relp), exp)
        self.assertEqual(len(self.g1), 320)
        self.assertTrue(r["boundaries"]["zero_u1h8_machine_transitions"])
        self.assertTrue(r["boundaries"]["prohibited_u1h5_endpoint_flagged"])
        self.assertTrue(r["boundaries"]["no_claim_general_impossibility"])

    def test_02_candidate_source_is_concrete_material_staged_rule(self):
        src = (CANDDIR / "candidate_mrr1.py").read_text()
        for needle in (
            "def plan_stage2",
            "def validate_rooted_provenance",
            "def evolve_mrr1",
            "material_changed_fields",
            "same_value_source_substitution",
            "generation_order_violation",
            "dangling_producer",
            "cycle_dependency",
            "stage2",
        ):
            self.assertIn(needle, src)
        # no external value-mapping formula or temporary view in the candidate planner
        self.assertNotIn("(actual_value + 1) % 3", src)
        self.assertNotIn("_mapped_view", src)
        self.assertNotIn("actual_value", src)

    def test_03_independent_recompute_fixed_archive_scan(self):
        valid = 0
        old_total = new_total = 0
        word_changes = kind_changes = 0
        old_none_new = old_none_new_writes = 0
        mat_changes = 0
        candidates = 0
        state_changing = []
        word_touch = 0
        for ev_i in range(1, len(self.g1)):
            op = self.g1[ev_i - 1]
            ev = self.g1[ev_i]
            ib = op["image"]["base"]
            if ib["profile"] != ev["profile"] or ib["tick"] != ev["tick"]:
                continue
            rows0 = tuple(tuple(r) for r in ib["rows"])
            hist0 = tuple(tuple(r) for r in op["image"]["history"])
            if not st.legal(rows0, ib["tick"]) or not st.legal(hist0, ib["tick"]):
                continue
            if ev.get("status") != "COMMIT":
                continue
            valid += 1
            X = tuple(tuple(r) for r in ev["pre_rel"])
            active = tuple(ev["active"])
            occ = tuple(ev["occupied"])
            t = ev["tick"]
            profile = ev["profile"]
            acc = tuple(rel_from_image(x) for x in ev["accepted"])
            updates = {}
            for r in acc:
                for f, v in r.writes:
                    updates[(int(f[0]), int(f[1]))] = v
            rows1 = st.patch(X, updates)
            old = derive_map(X, active, occ, t, profile)
            new = derive_map(rows1, active, occ, t, profile)
            old_total += len(old)
            new_total += len(new)
            changed = {(j, k): (X[j][k], rows1[j][k])
                       for j in range(st.C) for k in range(st.M, st.BORN)
                       if X[j][k] != rows1[j][k]}
            if changed:
                mat_changes += 1
            windows = range(48 if profile == "compat" else 0, 92, 4)
            if any(j == f[0] and st.M + k <= f[1] < st.M + k + 4
                   for f in changed for j in active for k in windows):
                word_touch += 1
            for key, rnew in new.items():
                rold = old.get(key)
                if rold is None:
                    old_none_new += 1
                    if rnew.writes:
                        old_none_new_writes += 1
                else:
                    if list(rnew.word) != list(rold.word):
                        word_changes += 1
                    if rnew.kind != rold.kind:
                        kind_changes += 1
            first_keys = {(r.actor, r.address) for r in acc}
            producers = {}
            for r in acc:
                for f, v in r.writes:
                    producers[(int(f[0]), int(f[1]))] = v
            for r in sorted(new.values(), key=lambda x: (x.actor, x.address)):
                if (r.actor, r.address) in first_keys or not r.writes:
                    continue
                if not any((int(f[0]), int(f[1])) in changed
                           and (int(f[0]), int(f[1])) in producers
                           and v == rows1[int(f[0])][int(f[1])]
                           for f, v in r.reads):
                    continue
                candidates += 1
                effect = [[list(f), rows1[int(f[0])][int(f[1])], v]
                          for f, v in r.writes
                          if rows1[int(f[0])][int(f[1])] != v]
                if effect:
                    state_changing.append((ev_i - 1, ev_i, t, r.actor, r.address,
                                           list(r.word), r.kind, effect))
        scan = self.result["fixed_archive_scan"]
        self.assertEqual(scan["valid_opening_events_scanned"], valid)
        self.assertEqual(scan["old_derived_total"], old_total)
        self.assertEqual(scan["new_derived_total"], new_total)
        self.assertEqual(scan["word_changed_count"], word_changes)
        self.assertEqual(scan["kind_changed_count"], kind_changes)
        self.assertEqual(scan["old_none_new_relation_count"], old_none_new)
        self.assertEqual(scan["old_none_new_writes_count"], old_none_new_writes)
        self.assertEqual(scan["events_with_material_changes"], mat_changes)
        self.assertEqual(scan["accepted_material_writes_on_word_cells_count"], word_touch)
        self.assertEqual(scan["stage2_candidate_total"], candidates)
        self.assertEqual(scan["stage2_state_changing_total"], len(state_changing))
        self.assertEqual(valid, 280)
        self.assertEqual(word_changes, 0)
        self.assertEqual(kind_changes, 0)
        self.assertEqual(old_none_new, 0)
        self.assertEqual(old_none_new_writes, 0)
        self.assertEqual(candidates, 8)
        self.assertEqual(len(state_changing), 2)
        self.assertEqual([x[:7] for x in state_changing], [
            (258, 259, 2244, 0, 88, [1, 1, 0, 0], "SEAL"),
            (261, 262, 2247, 1, 84, [2, 0, 0, 0], "LOAD"),
        ])
        detail = self.result["state_changing_stage2_candidates"]
        self.assertEqual(len(detail), 2)
        self.assertTrue(all(x["in_or_adjacent_u1h5_opening257_chain"] for x in detail))
        self.assertTrue(all(x.get("word_kind_unchanged_from_old_offered") for x in detail))

    def test_04_word_cell_touch_never_creates_valid_changed_word(self):
        details = self.result["word_cell_touch_details"]
        self.assertEqual(len(details), 5)
        for d in details:
            old = d["old_relation"]
            new = d["new_relation"]
            self.assertFalse(
                new is not None and (old is None or new["word"] != old["word"]
                                     or new["kind"] != old["kind"]),
                d,
            )

    def test_05_provenance_validator_negative_controls_recompute(self):
        pre = {(0, 0): 0, (0, 1): 1}
        cycle = [
            {"id": "A", "stage": 2, "reads": [{"field": [0, 1], "value": 1, "source": "rel", "producers": ["B"]}], "writes": [[[0, 0], 0]]},
            {"id": "B", "stage": 2, "reads": [{"field": [0, 0], "value": 0, "source": "rel", "producers": ["A"]}], "writes": [[[0, 1], 1]]},
        ]
        dangling = [
            {"id": "C", "stage": 2, "reads": [{"field": [0, 1], "value": 1, "source": "rel", "producers": ["P_REJECTED"]}], "writes": [[[0, 0], 0]]},
        ]
        same = [
            {"id": "S1:0:0", "stage": 1, "reads": [{"field": [0, 1], "value": 1, "source": "pre", "producers": []}], "writes": [[[0, 0], 0]]},
            {"id": "S2:0:0", "stage": 2, "reads": [{"field": [0, 0], "value": 0, "source": "pre", "producers": []}], "writes": [[[0, 1], 1]]},
        ]
        out = {
            "cycle_mutual_support": cand.validate_rooted_provenance(cycle, pre, {}),
            "rejected_producer_dangling": cand.validate_rooted_provenance(dangling, pre, {}),
            "same_value_source_substitution": cand.validate_rooted_provenance(same, pre, {(0, 0): ["S1:0:0"]}),
        }
        rec = self.result["provenance_validator_negative_controls"]
        for k, v in out.items():
            self.assertFalse(v["ok"], k)
            self.assertTrue(rec[k]["rejected"], k)
            self.assertFalse(rec[k]["ok"], k)
        reasons = {x["reason"] for x in out["cycle_mutual_support"]["violations"]}
        self.assertIn("cycle_dependency", reasons)
        reasons = {x["reason"] for x in out["rejected_producer_dangling"]["violations"]}
        self.assertIn("dangling_producer", reasons)
        reasons = {x["reason"] for x in out["same_value_source_substitution"]["violations"]}
        self.assertIn("same_value_source_substitution", reasons)

    def test_06_structural_refutation_scope_not_overclaim(self):
        ref = self.result["structural_refutation"]
        self.assertIn("U1-R-MRR-1", ref["candidate_class"])
        self.assertIn("fixed G1", ref["domain"])
        self.assertIn("not a general impossibility", ref["not_claimed"].lower())
        self.assertTrue(self.result["boundaries"]["no_claim_general_impossibility"])
        self.assertFalse(self.result["natural_run"])
        self.assertEqual(self.result["machine_transitions"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
