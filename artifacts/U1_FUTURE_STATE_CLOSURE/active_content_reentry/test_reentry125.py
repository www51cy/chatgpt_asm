"""Synthetic engineering regression on a naturally formed fixture lease."""
import unittest
from engineering.candidates.test_content_relation_bootstrap import make
from engineering.candidates.u1_content_relation_bootstrap import ContentRelationBootstrapPool
from engineering.candidates.u1_active_content_reentry import ActiveContentReentryPool,reentry
from checkpoint import capture_checkpoint,restore_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix


def fixture(cls):
    p=make(cls);p.pair_only=True
    for t in range(5):p._instr_loop(t,[0])
    assert p.active_key(p.nodes[0])==(0,1)
    n=p.nodes[0];n.ptr=43;n.pc=8;n.mem[43]=2
    for t in (5,6):p._instr_loop(t,[0])
    assert n.pc==1 and p.reg_source[0]['pc']==8 and p.reg_source[0]['value']==2
    return p


class Reentry(unittest.TestCase):
    def test_native_changed_content_and_new_program_transfer(self):
        a,b=fixture(ActiveContentReentryPool),fixture(ContentRelationBootstrapPool)
        for p in (a,b):p._instr_loop(7,[0])
        self.assertEqual(a.nodes[1].mem,b.nodes[1].mem);self.assertEqual(a.copy_checks,b.copy_checks)
        self.assertEqual(a.nodes[0].reg,b.nodes[0].reg);self.assertEqual(a.reg_source,b.reg_source)
        self.assertEqual(len(a.active_reentry_events),1);self.assertEqual(a.nodes[0].pc,8)
        target=a.nodes[0].ptr;self.assertIn(target,range(48,92))
        for t in (8,9,10):a._instr_loop(t,[0])
        self.assertTrue(a.copy_checks[-1]['actual_read']);self.assertEqual(a.copy_checks[-1]['ptr'],target)
        self.assertEqual(a.nodes[1].mem[target],a.nodes[0].mem[target])
    def test_exclusions(self):
        for mode in ('same','source_pc','lease','mature'):
            a=fixture(ActiveContentReentryPool)
            if mode=='same':a.nodes[1].mem[43]=2
            elif mode=='source_pc':a.reg_source[0]['pc']=0
            elif mode=='lease':a.leases[0,1].remove(80)
            else:a.coverage_active.add((0,1))
            a._instr_loop(7,[0]);self.assertFalse(a.active_reentry_events,mode)
    def test_checkpoint_matrix(self):
        a=fixture(ActiveContentReentryPool);a._instr_loop(7,[0]);cp=capture_checkpoint(a,run_id='125-test')
        b=restore_checkpoint(fixture(ActiveContentReentryPool),cp);m,_=capture_node_tables(b,run_id='125-test',tick=7);ids,mat=memory_rows_to_matrix(m)
        self.assertEqual(mat,tuple(tuple(b.nodes[u].mem) for u in ids));self.assertEqual(cp,capture_checkpoint(b,run_id='125-test'))
if __name__=='__main__':unittest.main()
