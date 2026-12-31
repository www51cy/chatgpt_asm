#!/usr/bin/env python3
"""Fast unit tests for M2-IFM prototype."""
import json, sys, unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import m2_candidate as M
from u1r import state as st


def kinds(ev):
    return [e['kind'] for e in ev]


class TestM2Candidate(unittest.TestCase):
    def test_initial_blank_and_formation(self):
        m = M.make_fixture()
        obs = m.observe()
        self.assertTrue(all(v == 3 for v in obs['units']['8']['P'] + obs['units']['8']['F']))
        m1, ev = m.step()
        ks = kinds(ev)
        self.assertIn('M2_PRODUCE', ks)
        self.assertIn('M2_FORM', ks)
        self.assertIn('M2_FEEDBACK', ks)
        self.assertEqual(m1.observe()['outputs'], [1, 2, 1])
        self.assertTrue(all(v in (0, 1, 2) for v in m1.observe()['units']['8']['P'] +
                            m1.observe()['units']['8']['F']))
        # public output formation only (no private signal fields exist in law)

    def test_source_suppression_after_formation_and_from_start(self):
        m = M.make_fixture(); m1, _ = m.step()
        m2, ev2 = M.counterfactual_step(m1, suppress_positions=(0, 4))
        self.assertEqual(m2.observe()['outputs'], [1, 2, 1])
        self.assertTrue(any(e['kind'] == 'M2_PRODUCE' and e['identity'][1] == 8 for e in ev2))
        self.assertFalse(any(e['kind'] == 'M2_PRODUCE' and e['identity'][1] == 0 for e in ev2))
        m3, ev3 = M.counterfactual_step(m2, suppress_positions=(0, 4))
        self.assertEqual(m3.observe()['outputs'], [1, 2, 1])
        # from start no output/no formation
        ms, evs = M.counterfactual_step(m, suppress_positions=(0, 4))
        self.assertFalse(any(e['kind'] in ('M2_PRODUCE', 'M2_FORM', 'M2_FEEDBACK') for e in evs))
        self.assertEqual(ms.observe()['outputs'], [3, 3, 3])

    def test_public_output_controls_formation_and_feedback(self):
        m = M.make_fixture()
        m1, ev = M.counterfactual_step(m, public_output_override=(0, 0, 0))
        f = [e for e in ev if e['kind'] == 'M2_FORM']
        self.assertEqual(len(f), 1)
        self.assertEqual(f[0]['identity'][2], list(M._pword_for_map((0, 0, 0))))
        self.assertFalse(any(e['kind'] == 'M2_FEEDBACK' for e in ev))
        # block formation -> B blank; no replacement after source suppress
        mb, eb = M.counterfactual_step(m, block_formation=(8,))
        self.assertTrue(all(v == 3 for v in mb.observe()['units']['8']['P'] + mb.observe()['units']['8']['F']))
        ms, _ = M.counterfactual_step(mb, suppress_positions=(0, 4))
        self.assertEqual(ms.observe()['outputs'], [3, 3, 3])

    def test_feedback_block_and_true_single_key_restore(self):
        m = M.make_fixture(); m1, _ = m.step()
        mb, evb = M.counterfactual_step(m1, suppress_positions=(0, 4), block_feedback=(8,))
        self.assertEqual(mb.material[8], 0)
        m2, ev2 = M.counterfactual_step(mb, suppress_positions=(0, 4))
        self.assertFalse(any(e['kind'] == 'M2_PRODUCE' for e in ev2))
        self.assertEqual(m2.observe()['outputs'], [3, 3, 3])
        r = m2.with_material_cell(8, 1)
        self.assertEqual(m2.state.history, r.state.history)
        self.assertEqual(m2.state.base.credit, r.state.base.credit)
        r2, er2 = M.counterfactual_step(r, suppress_positions=(0, 4))
        self.assertEqual(r2.observe()['outputs'], [1, 2, 1])
        self.assertTrue(any(e['kind'] == 'M2_PRODUCE' for e in er2))
        self.assertTrue(any(e['kind'] == 'M2_FEEDBACK' for e in er2))

    def test_record_observer_credit_checkpoint(self):
        m = M.make_fixture()
        d = m.state.digest(); cp = m.checkpoint()
        self.assertEqual(m.observe(), m.observe())
        self.assertEqual(d, m.state.digest()); self.assertEqual(cp, m.checkpoint())
        a1, e1 = M.make_fixture().step(record=True)
        a0, e0 = M.make_fixture().step(record=False)
        self.assertEqual(a1.state.digest(), a0.state.digest())
        self.assertTrue(e1); self.assertEqual(e0, [])
        for rec in (True, False):
            with self.assertRaises(ValueError):
                M.make_fixture(credit=5).step(record=rec)
        self.assertEqual(M.M2World.restore(cp).checkpoint(), cp)
        with self.assertRaises(TypeError):
            M.M2World.step(m, pair_bases=(0,))
        tampered = json.loads(cp.decode())
        tampered['candidate']['law'] = 'WRONG'
        payload = M.canon(tampered['candidate'])
        tampered['sha256'] = M.sha(payload)
        with self.assertRaises(ValueError):
            M.M2World.restore(json.dumps(tampered, separators=(',', ':'), sort_keys=True).encode())

    def test_negative_controls(self):
        no = M.make_fixture(pair_base0_word=(0, 0, 0, 0))
        _, ev = no.step()
        self.assertFalse(any(e['kind'] == 'M2_PRODUCE' for e in ev))
        conf = M.make_fixture()
        for i, v in enumerate((1, 1, 0, 0, 1, 0, 0, 0)):
            conf = conf.with_material_cell(8 + i, v)
        _, ec = conf.step()
        self.assertTrue(any(e['kind'] == 'M2_OUTPUT_CONFLICT_REJECT' for e in ec))
        self.assertFalse(any(e['kind'] == 'M2_PRODUCE' for e in ec))


if __name__ == '__main__':
    unittest.main(verbosity=2)
