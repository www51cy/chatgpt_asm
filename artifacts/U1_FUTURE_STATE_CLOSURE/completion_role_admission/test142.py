"""Existing-machine slot fixtures, not a new whole-machine candidate."""
import unittest
from test_seal130 import fixture
from checkpoint import capture_checkpoint, restore_checkpoint
from state_matrix import capture_node_tables, memory_rows_to_matrix


class CompletionAdmission(unittest.TestCase):
    def test_native_completion_requires_native_seal(self):
        a, b = fixture(), fixture()
        for p in (a, b):
            p.nodes[1].mem = [0]*92
        b.nodes[0].mem[72:76] = [0,1,1,2]
        for p in (a, b):
            p._instr_loop(1, [0])
            self.assertFalse(p.inherited_seals)
        self.assertTrue(a.nodes[1].live)
        self.assertFalse(b.nodes[1].live)
        self.assertTrue(any(e[0]=='BIRTH' and e[1]==1 for e in a.events))
        self.assertFalse(any(e[0]=='BIRTH' and e[1]==1 for e in b.events))

    def test_grant_released_at_full_before_actual_seal(self):
        p=fixture();p._instr_loop(1,[0]);self.assertTrue(p.inherited_seals)
        p.nodes[1].mem=[0]*92;p._prune_seals(2)
        self.assertFalse(p.inherited_seals);self.assertFalse(p.nodes[1].live)
        cp=capture_checkpoint(p,run_id='142-fixture');q=restore_checkpoint(fixture(),cp)
        m,_=capture_node_tables(q,run_id='142-fixture',tick=2);ids,mat=memory_rows_to_matrix(m)
        self.assertEqual(mat,tuple(tuple(q.nodes[u].mem) for u in ids))
        self.assertEqual(cp,capture_checkpoint(q,run_id='142-fixture'))

    def test_preallocation_seal_does_not_grant(self):
        p=fixture();n=p.nodes[0];n.child=-1
        p._instr_loop(1,[0]);self.assertFalse(p.inherited_seals)
        self.assertTrue(any(e['op']==4 and e['tick']==1 for e in p.trace))
        n.child=1;n.mem[72:74]=[0,0];n.pc=6
        p._prune_seals(2);self.assertFalse(p.inherited_seals)


if __name__ == '__main__':
    unittest.main()
