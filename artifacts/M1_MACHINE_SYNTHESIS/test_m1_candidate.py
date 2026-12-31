#!/usr/bin/env python3
"""Fast zero-native unit tests for M1-FFFM prototype candidate."""
import json, sys, unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import m1_candidate as M


def ev_map(events):
    out = {}
    prod = []
    fb = []
    for e in events:
        if e['kind'] == 'M1_PRODUCE':
            cells, vals = e['output_map']
            out.update(dict(zip(cells, vals)))
            prod.append(e['identity'])
        elif e['kind'] == 'M1_FEEDBACK':
            fb.append(e['identity'])
    return out, prod, fb


class TestM1Candidate(unittest.TestCase):
    def test_fixture_and_baseline(self):
        m = M.make_fixture(pair_bases=(0, 8))
        self.assertTrue(m.observe()['outputs'] == [0, 0, 0])
        m1, ev1 = m.step()
        mp, prod, fb = ev_map(ev1)
        self.assertEqual(mp, {80: 1, 81: 2, 82: 1})
        self.assertEqual(len(prod), 2)
        self.assertEqual(len(fb), 2)
        self.assertEqual(m1.material[0], 1)
        self.assertEqual(m1.material[8], 1)
        m2, ev2 = m1.step()
        self.assertEqual(ev_map(ev2)[0], mp)
        self.assertEqual(m2.material[80:83], (1, 2, 1))

    def test_source_position_suppression_keeps_map(self):
        m = M.make_fixture(pair_bases=(0, 8))
        cur = m
        for _ in range(3):
            cur, ev = cur.step(suppress_positions=(0, 4))
            mp, prod, fb = ev_map(ev)
            self.assertEqual(mp, {80: 1, 81: 2, 82: 1})
            self.assertEqual([p[1] for p in prod], [8])
            self.assertEqual([p[1] for p in fb], [12])
            self.assertEqual(cur.material[80:83], (1, 2, 1))

    def test_feedback_block_and_single_key_restore(self):
        m = M.make_fixture(pair_bases=(0, 8))
        m1, e1 = m.step(suppress_positions=(0, 4), block_feedback=(8,))
        mp1, p1, f1 = ev_map(e1)
        self.assertEqual(len(p1), 1)
        self.assertEqual(len(f1), 0)
        self.assertEqual(m1.material[8], 0)
        m2, e2 = m1.step(suppress_positions=(0, 4))
        mp2, p2, f2 = ev_map(e2)
        self.assertEqual(len(p2), 0)
        self.assertEqual(len(f2), 0)
        # material output values persist stale, but no production event
        self.assertEqual(m2.material[80:83], (1, 2, 1))
        m3 = m2.with_material_cell(8, 1)
        m4, e4 = m3.step(suppress_positions=(0, 4))
        mp4, p4, f4 = ev_map(e4)
        self.assertEqual(mp4, {80: 1, 81: 2, 82: 1})
        self.assertEqual(len(p4), 1)
        self.assertEqual(len(f4), 1)
        self.assertEqual(m4.material[8], 1)

    def test_conflict_fail_closed_and_no_token(self):
        no = M.make_fixture(pair_bases=(0, 8), producer_word=(0, 0, 0, 0))
        _, e = no.step()
        self.assertEqual(ev_map(e)[0], {})
        conf = M.make_fixture(pair_bases=(0, 8),
                              producer_words={0: (1, 0, 0, 0), 8: (1, 1, 0, 0)})
        _, ce = conf.step()
        self.assertTrue(any(x['kind'] == 'M1_OUTPUT_CONFLICT_REJECT' for x in ce))
        self.assertEqual(ev_map(ce)[0], {})

    def test_observer_checkpoint(self):
        m = M.make_fixture(pair_bases=(0, 8))
        d = m.state.digest(); cp = m.checkpoint()
        a = m.observe(); b = m.observe()
        self.assertEqual(a, b)
        self.assertEqual(d, m.state.digest())
        self.assertEqual(cp, m.checkpoint())
        mr = M.FFFMachine.restore(cp)
        self.assertEqual(cp, mr.checkpoint())
        s1, e1 = m.step(); s2, e2 = mr.step()
        self.assertEqual(s1.state.digest(), s2.state.digest())
        self.assertEqual(json.dumps(e1, sort_keys=True), json.dumps(e2, sort_keys=True))


if __name__ == '__main__':
    unittest.main(verbosity=2)
