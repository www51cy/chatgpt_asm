"""§63 real-engine fixtures; no natural comparison. Run only once under HANDOFF."""
import unittest
from unittest.mock import patch
from asm_core.bootstrap import BootstrapPool
from asm_core._bootstrap.node import Node
from engineering.candidates.u1_self_write_combine_v2 import SelfWriteCombinePoolV2
from engineering.candidates.test_self_write_combine_pool import make, write_word, LEDGERS, snapshot

# Record only real inherited fetch calls; never initiate a fetch from a test.
def probe(cls):
    class Probe(cls):
        def __init__(self, *a, **kw):
            super().__init__(*a, **kw)
            self.fetch_log = []
        def _fetch_code(self, n, pc):
            result = super()._fetch_code(n, pc)
            self.fetch_log.append((n.uid, pc, tuple(result)))
            return result
    return Probe

Native, Candidate = probe(BootstrapPool), probe(SelfWriteCombinePoolV2)
ATTEMPTS = 0

def execute(p):
    global ATTEMPTS
    ATTEMPTS += 1
    if ATTEMPTS > 128:
        raise RuntimeError("single-slot budget exhausted")
    p._instr_loop(0, [0])

def fixture(cls, word, old, reg, ptr=60, pending=True):
    assert len(word) == 4 and all(c in "012" for c in word)
    p = make(cls)
    n = p.nodes[0]
    n.pc, n.ptr, n.reg = 5, ptr, reg
    n.mem[ptr] = old if old is not None else 0
    write_word(n, 5, word)
    if pending:
        p.nodes[1] = Node(1, 0, 1, [None] * 92, 0, live=False)
        n.child = 1
        p.nextid = 2
        p.parent_map[1] = (0, 0, 1)
        p.nodes[1].mem[ptr] = old
        p.validated.add((0, 1))
    return p

class V2Fixtures(unittest.TestCase):
    def equal_shared(self, a, b):
        self.assertEqual(snapshot(a), snapshot(b))
        for key in LEDGERS:
            self.assertEqual(getattr(a, key), getattr(b, key), key)
        self.assertEqual(a.fetch_log, b.fetch_log)

    def test_true_combo_and_exact_fetch(self):
        for old in range(3):
            for r in range(3):
                a = fixture(Native, "0221", old, r)
                b = fixture(Candidate, "0221", old, r)
                execute(a); execute(b)
                self.assertEqual(a.fetch_log, b.fetch_log)
                self.assertEqual(len(b.fetch_log), 3)
                self.assertEqual(a.leases, b.leases)
                self.assertEqual(b.nodes[0].mem[60], (old+r)%3)
                self.assertEqual(b.nodes[0].reg, r)
                self.assertEqual(b.provenance[-1]["new"], (old+r)%3)
                self.assertEqual(b.selfwrites_all[-1]["new"], (old+r)%3)
                self.assertEqual(b.trace[-1]["reg"], r)
                self.assertEqual(b.combine_writes[-1]["old"], old)
                self.assertEqual(b.combine_writes[-1]["entry_reg"], r)
                self.assertEqual(b.validated, a.validated)
                self.assertEqual(b.checked, a.checked)

    def test_forced_identity_with_native_wrappers(self):
        with patch("engineering.candidates.u1_self_write_combine_v2.write_value", side_effect=lambda raw, old, reg: reg):
            for ptr in (10, 60, 69):
                a = fixture(Native, "0221", 1, 2, ptr)
                b = fixture(Candidate, "0221", 1, 2, ptr)
                execute(a); execute(b)
                self.equal_shared(a, b)
                self.assertEqual(len(b.fetch_log), 3)

    def test_all_other_legal_write_aliases(self):
        for raw in range(9):
            if raw == 7:
                continue
            word = "02" + str(raw//3) + str(raw%3)
            for old in ((None, 1) if raw%2 == 0 else (1,)):
                a = fixture(Native, word, old, 2)
                b = fixture(Candidate, word, old, 2)
                execute(a); execute(b)
                self.equal_shared(a, b)
                self.assertEqual(len(b.fetch_log), 3)
                self.assertEqual(b.combine_writes, [])

    def test_guard_paths(self):
        for word, reg, ptr, pending in (("0221",None,60,True),("0221",2,92,True),("0200",2,60,False)):
            a = fixture(Native, word, 1, reg, min(ptr,91), pending)
            b = fixture(Candidate, word, 1, reg, min(ptr,91), pending)
            for p in (a,b):
                p.nodes[0].ptr = ptr
            execute(a); execute(b)
            self.equal_shared(a,b)
            self.assertEqual(b.combine_writes, [])

if __name__ == "__main__":
    run = unittest.main(verbosity=2, exit=False)
    print("ACTUAL_SINGLE_SLOT_ATTEMPTS", ATTEMPTS)
    raise SystemExit(0 if run.result.wasSuccessful() else 1)
