"""Synthetic local regression of the inherited pair-only mode."""
import unittest
from engineering.candidates.test_content_relation_bootstrap import make
from checkpoint import capture_checkpoint,restore_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix

class PairProtection(unittest.TestCase):
    def test_native_formation_and_fetch_scope(self):
        p,q=make(),make();q.pair_only=True
        for t in range(5):
            for x in (p,q):x._instr_loop(t,[0])
        self.assertEqual(p.copy_checks,q.copy_checks);self.assertEqual(p.validated,q.validated)
        self.assertEqual(p.nodes[1].mem,q.nodes[1].mem);self.assertTrue(q.copy_checks[-1]['actual_read'])
        self.assertEqual(q.leases[0,1],set(range(52,56))|set(range(80,84)))
        self.assertEqual(q._fetch_code(q.nodes[0],2),p._fetch_code(p.nodes[0],2))
        self.assertTrue(set(range(56,60))<=p.leases[0,1]);self.assertTrue(set(range(56,60)).isdisjoint(q.leases[0,1]))
    def test_exact_restore_and_matrix(self):
        p=make();p.pair_only=True
        for t in range(5):p._instr_loop(t,[0])
        cp=capture_checkpoint(p,run_id='124-test');q=make();q.pair_only=True;q=restore_checkpoint(q,cp)
        m,_=capture_node_tables(q,run_id='124-test',tick=4);ids,mat=memory_rows_to_matrix(m)
        self.assertEqual(mat,tuple(tuple(q.nodes[u].mem) for u in ids));self.assertEqual(cp,capture_checkpoint(q,run_id='124-test'))
if __name__=='__main__':unittest.main()
