"""Finite engineering fixtures, not natural evidence."""
import itertools
import random
import unittest
from asm_core.state import unpack, flat, candidate_step
from engineering.candidates.result_relay import relay_coordinates
from engineering.candidates.u1_result_relay import relay_step, relay_reference_step, ResultRelayPool
from asm_core.bootstrap import BootstrapPool

class TestRelay(unittest.TestCase):
    def test_summary_exhaustive(self):
        triples = list(itertools.product(range(3), repeat=3))
        for T, r, y in itertools.product(triples, repeat=3):
            z, delta = relay_coordinates(T, r, y)
            for i in range(3):
                expected = y[(i+1)%3] if T[i] == r[i] == 2 else 0
                self.assertEqual(delta[i], expected)
                self.assertEqual(z[i], (y[i]+expected)%3)

    def test_full_coordinates(self):
        rng = random.Random(67)
        for _ in range(512):
            old = unpack(tuple(rng.randrange(3) for _ in range(48)))
            ch = rng.choice("甲乙丙丁Aé🙂")
            native = candidate_step(old, ch)
            actual = relay_step(old, ch)
            self.assertEqual(actual, relay_reference_step(old, ch))
            a, b = flat(actual), flat(native)
            for i in range(3):
                d = native.base.sec[(i+1)%3][6] if old.base.T[i] == old.rule[i] == 2 else 0
                self.assertEqual(a[14*i+6], (b[14*i+6]+d)%3)
                self.assertEqual(a[42+i], (b[42+i]+d)%3)
            self.assertTrue(all(a[k]==b[k] for k in range(48) if k not in (6,20,34,42,43,44)))

    def test_pool(self):
        seed = "021200211200222202210201111101000121220222101102"
        p = ResultRelayPool(seed, budget=12, input_tape="甲乙丙丁"*3)
        q = ResultRelayPool(seed, budget=12, input_tape="甲乙丙丁"*3, reference=True)
        self.assertIsInstance(p, BootstrapPool)
        self.assertEqual(p.nodes[0].mem[48:], [0]*44)
        for i in range(12):
            p.step(i)
            q.step(i)
            self.assertEqual({u: n.mem for u,n in p.nodes.items()}, {u: n.mem for u,n in q.nodes.items()})
            self.assertEqual(p.events, q.events)
        self.assertFalse(p.profile_record()["configuration_matches_defaults"])

if __name__ == "__main__":
    unittest.main()
