"""§62 SELF-WRITE-COMBINE — engineering fixtures (real engine, bounded).

These are ENGINEERING fixtures, not natural-history or stage-9 evidence. They
run the real inherited engine on single-slot fixtures and a few short step
fixtures. The 6 pure algebra tests are inherited directly from
``test_self_write_combine``.

Budget (§62 HANDOFF): single-slot fixtures use at most 128 actual single-UID
``_instr_loop`` calls total; complete step fixtures use at most 64 ``step``
calls total. Every attempt is charged, whether pass or fail.
"""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (ROOT, ROOT / "bases/U1/G14J/source", ROOT / "mathematics",
          ROOT / "engineering/interfaces", HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from asm_core.bootstrap import BootstrapPool
from asm_core._bootstrap.node import Node
from engineering.candidates.u1_self_write_combine import SelfWriteCombinePool, PROFILE
from engineering.candidates.self_write_combine import write_value
import engineering.candidates.u1_self_write_combine as usc

# Inherit the 6 pure algebra tests directly (discovered as part of this module).
from test_self_write_combine import AlgebraTests  # noqa: F401,E402

CONTRACT = ROOT / "science/U1_EFFECTIVE_EXECUTION_CONTRACT.json"

# ledger / counter keys shared by native and candidate (candidate-only
# `combine_writes` is excluded from equivalence on purpose).
LEDGERS = ("events", "trace", "flow_events", "provenance", "copy_checks",
           "generic_writes", "soft_events", "branches", "blocks", "validated",
           "selfwrites_all", "removed", "reg_source", "active_steps", "leases",
           "entries", "exploration_entries", "revivals", "wraps",
           "full_snapshots")


def make(cls, budget=6, tape="乙丙丁甲" * 2):
    return cls("0" * 48, capacity=3, budget=budget, ttl=40000,
               input_tape=tape, input_law="widened", reference=False)


def write_word(n, pc, raw):
    n.mem[48 + 4 * pc:52 + 4 * pc] = [int(c) for c in raw]


def snapshot(p):
    return [tuple(getattr(n, k) for k in n.__slots__)
            for _, n in sorted(p.nodes.items())]


def self_fixture(cls, old=1, reg=1, pc=5, ptr=10, validated=False):
    """A single live founder that will execute the raw word ``0221`` at ``pc``."""
    p = make(cls)
    n = p.nodes[0]
    n.pc, n.ptr, n.reg = pc, ptr, reg
    n.mem[ptr] = old
    write_word(n, pc, "0221")
    if validated:
        p.nodes[1] = Node(1, 0, 1, [None] * 92, 0, live=False)
        n.child = 1
        p.nextid = 2
        p.parent_map[1] = (0, 0, 1)
        p.validated.add((0, 1))
    return p


class StaticMappingTests(unittest.TestCase):
    """All 81 raw words: only 0221 is intercepted; the write family maps exactly."""

    def test_contract_has_exactly_one_raw7_word(self):
        import json
        words = json.loads(CONTRACT.read_text(encoding="utf-8"))["decode"]["words"]
        self.assertEqual(len(words), 81)
        self.assertEqual(len({w["raw"] for w in words}), 81)
        raw7 = [w for w in words if w["op"] == 2 and w["raw_arg"] == 7]
        self.assertEqual([w["raw"] for w in raw7], ["0221"])
        self.assertEqual(raw7[0]["effective_arg"], 1)  # self alias

    def test_interception_is_single_word(self):
        import json
        words = json.loads(CONTRACT.read_text(encoding="utf-8"))["decode"]["words"]
        intercepted = [w["raw"] for w in words if w["op"] == 2 and w["raw_arg"] == 7]
        delegated = [w["raw"] for w in words if not (w["op"] == 2 and w["raw_arg"] == 7)]
        self.assertEqual(intercepted, ["0221"])
        self.assertEqual(len(delegated), 80)

    def test_write_family_value_mapping(self):
        # child aliases (raw 0,2,4,6,8): write_value == reg, None hole allowed -> 60 cases
        n_child = 0
        for raw in (0, 2, 4, 6, 8):
            for old in (None, 0, 1, 2):
                for reg in (0, 1, 2):
                    self.assertEqual(write_value(raw, old, reg), reg)
                    n_child += 1
        self.assertEqual(n_child, 60)
        # other self aliases (raw 1,3,5): write_value == reg -> 27 cases
        n_self = 0
        for raw in (1, 3, 5):
            for old in (0, 1, 2):
                for reg in (0, 1, 2):
                    self.assertEqual(write_value(raw, old, reg), reg)
                    n_self += 1
        self.assertEqual(n_self, 27)
        # combined alias (raw 7): (old+reg)%3 -> 9 combinations
        n_new = 0
        for old in (0, 1, 2):
            for reg in (0, 1, 2):
                self.assertEqual(write_value(7, old, reg), (old + reg) % 3)
                n_new += 1
        self.assertEqual(n_new, 9)


class CombineValueTests(unittest.TestCase):
    """9 legal new-mode combinations at the real write point."""

    def test_nine_combinations_store_combined_value(self):
        calls = 0
        for old in (0, 1, 2):
            for reg in (0, 1, 2):
                p = self_fixture(SelfWriteCombinePool, old=old, reg=reg, ptr=60)
                p._instr_loop(0, [0]); calls += 1
                n = p.nodes[0]
                self.assertEqual(n.mem[60], (old + reg) % 3, (old, reg))
                self.assertEqual(n.pc, 6)
                self.assertEqual(n.reg, reg)  # register itself unchanged
                self.assertEqual(len(p.combine_writes), 1)
                rec = p.combine_writes[0]
                self.assertEqual((rec["old"], rec["entry_reg"], rec["value"]),
                                 (old, reg, (old + reg) % 3))
                self.assertEqual((rec["raw_word"], rec["raw_arg"]), ("0221", 7))
                self.assertEqual(rec["target_uid"], 0)
                # program-region write -> provenance + selfwrite ledger
                prov = p.provenance[-1]
                self.assertEqual((prov["old"], prov["new"], prov["source"],
                                  prov["source_value"], prov["selfwrite"],
                                  prov["recipient"]),
                                 (old, (old + reg) % 3, "TEST x5", reg, 1, 0))
                sw = p.selfwrites_all[-1]
                self.assertEqual((sw["old"], sw["new"], sw["reg"]),
                                 (old, (old + reg) % 3, reg))
                tr = p.trace[-1]
                self.assertEqual((tr["op"], tr["arg"], tr["ptr"], tr["reg"], tr["child"]),
                                 (2, 1, 60, reg, -1))
        self.assertEqual(calls, 9)

    def test_content_target_has_no_provenance(self):
        p = self_fixture(SelfWriteCombinePool, old=2, reg=1, ptr=10)
        p._instr_loop(0, [0])
        self.assertEqual(p.nodes[0].mem[10], 0)
        self.assertEqual(p.provenance, [])
        self.assertEqual(p.copy_checks, [])
        self.assertEqual(len(p.trace), 1)
        self.assertEqual(len(p.combine_writes), 1)


class InheritedDispatchTests(unittest.TestCase):
    """Differential proof: forcing the combination value to `reg` recovers the
    frozen base byte-for-byte (node state + every shared ledger)."""

    def _compare(self, native, cand):
        self.assertEqual(snapshot(native), snapshot(cand))
        for key in LEDGERS:
            self.assertEqual(getattr(native, key), getattr(cand, key), key)

    def test_forced_identity_matches_native(self):
        real = usc.write_value
        usc.write_value = lambda raw_arg, old, reg: reg  # force frozen semantics
        try:
            # raw7 self-write: content and program targets, several (old,reg)
            for old, reg, ptr in [(0, 0, 10), (1, 2, 60), (2, 1, 10), (0, 2, 60)]:
                a = self_fixture(BootstrapPool, old=old, reg=reg, ptr=ptr)
                b = self_fixture(SelfWriteCombinePool, old=old, reg=reg, ptr=ptr)
                a._instr_loop(0, [0]); b._instr_loop(0, [0])
                self._compare(a, b)
            # raw7 with an active validated lease (exercise fetch/lease side-effect)
            a = self_fixture(BootstrapPool, old=1, reg=2, ptr=60, validated=True)
            b = self_fixture(SelfWriteCombinePool, old=1, reg=2, ptr=60, validated=True)
            a._instr_loop(0, [0]); b._instr_loop(0, [0])
            self._compare(a, b)
        finally:
            usc.write_value = real

    def test_forced_identity_through_full_step_pipeline(self):
        # Same proof but driven through step(): state law + gate + scheduler +
        # ISA. With the value forced to `reg` the pools must stay byte-identical.
        real = usc.write_value
        usc.write_value = lambda raw_arg, old, reg: reg
        try:
            a = make(BootstrapPool, budget=4, tape="乙丙丁甲")
            b = make(SelfWriteCombinePool, budget=4, tape="乙丙丁甲")
            for p in (a, b):
                n = p.nodes[0]; n.pc, n.ptr, n.reg = 5, 60, 2
                n.mem[60] = 1
                write_word(n, 5, "0221")
            for t in range(3):
                a.step(t); b.step(t)
                self.assertEqual(snapshot(a), snapshot(b), t)
                for key in LEDGERS:
                    self.assertEqual(getattr(a, key), getattr(b, key), (t, key))
        finally:
            usc.write_value = real

    def test_other_write_aliases_unchanged(self):
        # raw 1/3/5 self aliases delegate to inherited dispatch: candidate and
        # native are identical with no forcing needed.
        for raw in ("0201", "0203", "0205"):  # op2 raw 1,3,5 (self)
            a = make(BootstrapPool); b = make(SelfWriteCombinePool)
            for p in (a, b):
                n = p.nodes[0]; n.pc, n.ptr, n.reg = 5, 60, 2
                n.mem[60] = 1
                write_word(n, 5, raw)
            a._instr_loop(0, [0]); b._instr_loop(0, [0])
            self._compare(a, b)


class GuardPathTests(unittest.TestCase):
    """Illegal / faulting entries stay entirely in the inherited implementation."""

    def test_none_register_faults(self):
        a = make(BootstrapPool); b = make(SelfWriteCombinePool)
        for p in (a, b):
            n = p.nodes[0]; n.pc, n.ptr, n.reg = 5, 60, None
            write_word(n, 5, "0221")
        a._instr_loop(0, [0]); b._instr_loop(0, [0])
        # soft_failures=True: the guard faults and is softly consumed (recorded,
        # fault reset, pc advanced) identically in both pools.
        self.assertEqual(b.combine_writes, [])
        self.assertEqual((a.faults, a.soft_events), (b.faults, b.soft_events))
        self.assertEqual(len(b.soft_events), 1)
        self.assertFalse(b.nodes[0].fault)
        self.assertEqual(a.nodes[0].pc, b.nodes[0].pc)

    def test_out_of_range_ptr_faults(self):
        a = make(BootstrapPool); b = make(SelfWriteCombinePool)
        for p in (a, b):
            n = p.nodes[0]; n.pc, n.ptr, n.reg = 5, 92, 1
            write_word(n, 5, "0221")
        a._instr_loop(0, [0]); b._instr_loop(0, [0])
        self.assertEqual(b.combine_writes, [])
        self.assertEqual((a.faults, a.soft_events), (b.faults, b.soft_events))
        self.assertEqual(len(b.soft_events), 1)

    def test_child_write_none_hole_fill_preserved(self):
        # even raw arg -> child assignment; None hole is filled with reg (native).
        a = make(BootstrapPool); b = make(SelfWriteCombinePool)
        for p in (a, b):
            p.nodes[1] = Node(1, 0, 1, [None] * 92, 0, live=False)
            n = p.nodes[0]; n.pc, n.ptr, n.reg, n.child = 5, 60, 2, 1
            p.nextid = 2; p.parent_map[1] = (0, 0, 1)
            write_word(n, 5, "0200")  # op2 raw 0 -> child assignment
        a._instr_loop(0, [0]); b._instr_loop(0, [0])
        self.assertEqual(a.nodes[1].mem[60], 2)
        self.assertEqual(b.nodes[1].mem[60], 2)
        self.assertEqual(b.combine_writes, [])
        for key in LEDGERS:
            self.assertEqual(getattr(a, key), getattr(b, key), key)


class StepAndInterfaceTests(unittest.TestCase):
    """Checkpoint / CSV reuse + a short no-raw7 step run must stay inherited."""

    def test_checkpoint_roundtrip_and_cross_class_reject(self):
        import tempfile
        from checkpoint import capture_checkpoint, restore_checkpoint
        p = make(SelfWriteCombinePool, budget=12, tape="乙丙丁甲" * 3)
        for t in range(3):
            p.step(t)
        cp = capture_checkpoint(p, run_id="§62-fixture")
        q = make(SelfWriteCombinePool, budget=12, tape="乙丙丁甲" * 3)
        with tempfile.TemporaryDirectory() as td:
            from checkpoint import write_checkpoint, read_checkpoint
            write_checkpoint(Path(td) / "cp.json", cp)
            restore_checkpoint(q, read_checkpoint(Path(td) / "cp.json"))
            for t in range(3, 9):
                p.step(t); q.step(t)
                self.assertEqual(capture_checkpoint(p, run_id="pair"),
                                 capture_checkpoint(q, run_id="pair"))
        with self.assertRaises(TypeError):
            restore_checkpoint(make(BootstrapPool, budget=12, tape="乙丙丁甲" * 3), cp)

    def test_csv_matrix_roundtrip(self):
        import tempfile
        from state_matrix import capture_node_tables, write_table, read_memory_csv, MEMORY_FIELDS
        p = make(SelfWriteCombinePool, budget=6, tape="乙丙丁甲" * 2)
        for t in range(3):
            p.step(t)
        with tempfile.TemporaryDirectory() as td:
            rows, _ = capture_node_tables(p, run_id="csv", tick=3)
            write_table(Path(td) / "m.csv", rows, MEMORY_FIELDS)
            uids, matrix = read_memory_csv(Path(td) / "m.csv")
        expected = tuple(tuple(p.nodes[u].mem) for u in tuple(sorted(p.nodes)))
        self.assertEqual(matrix, expected)

    def test_no_raw7_step_run_is_byte_identical(self):
        # all-zero program: no 0221 word in the first steps -> fully inherited.
        a = make(BootstrapPool, budget=6, tape="乙丙丁甲" * 2)
        b = make(SelfWriteCombinePool, budget=6, tape="乙丙丁甲" * 2)
        for t in range(6):
            a.step(t); b.step(t)
            self.assertEqual(snapshot(a), snapshot(b), t)
            for key in LEDGERS:
                self.assertEqual(getattr(a, key), getattr(b, key), (t, key))
        self.assertEqual(b.combine_writes, [])

    def test_profile_is_independent(self):
        rec = make(SelfWriteCombinePool).profile_record()
        self.assertEqual(rec["profile"], PROFILE)
        self.assertEqual(rec["parent_profile"], "historical-bootstrap-path-b")
        self.assertFalse(rec["configuration_matches_defaults"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
