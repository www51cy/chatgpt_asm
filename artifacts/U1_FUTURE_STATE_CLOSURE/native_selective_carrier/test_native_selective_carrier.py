#!/usr/bin/env python3
"""§61 NATIVE-SELECTIVE-CARRIER — minimal pure regression.

Uses the existing unittest interface (same style as engineering/candidates/
test_register_jump.py). It exercises (a) the fixed 81-word contract / NEXT alias
certification, (b) the pure consumer-classification rule on synthetic event
streams, and (c) the sealed-evidence facts of the read-only analysis. No engine
import, no machine step.

Run directly:
  PYTHONDONTWRITEBYTECODE=1 python3 \
    artifacts/U1_FUTURE_STATE_CLOSURE/native_selective_carrier/test_native_selective_carrier.py
or:
  PYTHONDONTWRITEBYTECODE=1 python3 -m unittest \
    test_native_selective_carrier  (from this directory)
"""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import analyze_native_selective_carrier as asc  # noqa: E402


class ContractTests(unittest.TestCase):
    def test_full_81_word_domain(self):
        m = asc.build_decode_map(asc.load_contract())
        self.assertEqual(len(m), 81)
        self.assertEqual(len(set(m)), 81)

    def test_next_alias_groups(self):
        groups = asc.certify_next_aliases(asc.build_decode_map(asc.load_contract()))
        self.assertEqual(groups, {
            0: ["1000", "1010", "1020"],
            2: ["1001", "1011", "1021"],
            3: ["1002", "1012", "1022"],
        })
        # within each group the third trit varies 0/1/2 and the rest is fixed
        for eff, raws in groups.items():
            self.assertEqual(len({r[2] for r in raws}), 3)
            self.assertEqual(len({r[:2] + r[3] for r in raws}), 1)

    def test_third_trit_does_not_change_effective_next(self):
        d = asc.build_decode_map(asc.load_contract())
        # 1000/1010/1020 all normalise to effective NEXT arg 0
        for raw in ("1000", "1010", "1020"):
            self.assertEqual(d[raw]["op"], 3)
            self.assertEqual(d[raw]["effective_arg"], 0)
        # changing only the third trit (raw[2]) leaves effective_arg unchanged
        for base in ("1001", "1011"):  # both effective_arg 2
            self.assertEqual(d[base]["effective_arg"], 2)


def _T(tick, **kw):
    e = {"tick": tick}
    e.update(kw)
    return ("T", e)


def _F(tick, **kw):
    e = {"tick": tick}
    e.update(kw)
    return ("F", e)


class ConsumerClassificationTests(unittest.TestCase):
    def test_sameptr_write_is_ordinary_copy(self):
        ordered = [_T(11, op=2, pc=6, arg=0, ptr=58, child=3)]
        r = asc.classify_consumer(ordered, 10, 58, {})
        self.assertEqual(r["type"], "WRITE_sameptr")

    def test_diffptr_write_is_distinct(self):
        ordered = [_T(11, op=2, pc=6, arg=0, ptr=0, child=3)]
        r = asc.classify_consumer(ordered, 10, 58, {})
        self.assertEqual(r["type"], "WRITE_diffptr")

    def test_branch_consumes_after_nonreg_ops(self):
        ordered = [
            _F(11, op=3, pc=7, arg=2),   # NEXT: preserves reg
            _F(12, op=8, pc=8, arg=7),   # JUMP: preserves reg
            _F(13, op=7, pc=5, arg=3),   # BRANCH: consumes reg
        ]
        r = asc.classify_consumer(ordered, 10, 58, {13: (True, 3)})
        self.assertEqual(r["type"], "BRANCH")
        self.assertEqual(r["hit"], True)

    def test_overwrite_ends_without_consumer(self):
        ordered = [_T(11, op=1, pc=5, ptr=50)]
        r = asc.classify_consumer(ordered, 10, 58, {})
        self.assertEqual(r["type"], "OVERWRITE")

    def test_halt_ends(self):
        ordered = [_T(11, op=5, pc=6)]
        r = asc.classify_consumer(ordered, 10, 58, {})
        self.assertEqual(r["type"], "HALT")


class SealedEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.facts = asc.compute()

    def test_verdict_is_not_identifiable(self):
        self.assertEqual(self.facts["summary"]["verdict"], "NOT_IDENTIFIABLE")
        self.assertEqual(self.facts["summary"]["n_distinct_consumer"], 0)

    def test_all_carrier_reads_are_pc5(self):
        reads = self.facts["carrier_reads"]
        self.assertEqual(len(reads), 104)
        self.assertEqual({c["read_pc"] for c in reads}, {5})

    def test_all_carrier_read_consumers_are_ordinary_sameptr_copies(self):
        for c in self.facts["carrier_reads"]:
            self.assertEqual(c["consumer"]["type"], "WRITE_sameptr")

    def test_same_version_candidates_replicate_into_uid3(self):
        rows = self.facts["same_version_candidates"]
        self.assertEqual(len(rows), 15)
        for c in rows:
            self.assertTrue(c["same_version"])
            self.assertTrue(c["word_is_next_alias"])
            self.assertEqual(c["consumer"]["type"], "WRITE_sameptr")
            self.assertEqual(c["consumer_recipient"], asc.TARGET_CHILD)  # 3
            self.assertTrue(c["consumer_enters_uid3"])
            self.assertTrue(c["old_next_role_persists_after"])

    def test_first_candidate_record(self):
        fc = self.facts["first_candidate_by_order"]
        self.assertEqual((fc["next_exec_tick"], fc["read_tick"], fc["carrier_pc"]),
                         (10236, 11587, 2))
        self.assertEqual(fc["third_trit_t2"], 2)
        self.assertEqual(fc["consumer"]["type"], "WRITE_sameptr")

    def test_self_referential_carrier_present(self):
        # pc7 NEXT @11705 (eff arg2) computes ptr=78 == 50+4*7 (its own third trit),
        # then a READ @11707 pc5 reads it. This is a natural selective-carrier slot,
        # but its only consumer is an ordinary same-address copy.
        rows = self.facts["same_version_candidates"]
        hit = [c for c in rows if c["next_exec_tick"] == 11705 and c["carrier_pc"] == 7]
        self.assertEqual(len(hit), 1)
        c = hit[0]
        self.assertEqual((c["carrier_ptr"], c["third_trit_t2"], c["read_tick"]), (78, 2, 11707))
        self.assertEqual(c["consumer"]["type"], "WRITE_sameptr")


if __name__ == "__main__":
    unittest.main()
