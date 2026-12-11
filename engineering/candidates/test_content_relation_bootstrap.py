"""Synthetic engineering regression; no natural-history claims."""
import unittest
from asm_core._bootstrap.node import Node
from engineering.candidates.u1_source_continuation import SourceContinuationPool
from engineering.candidates.u1_content_relation_bootstrap import ContentRelationBootstrapPool,continuation
from checkpoint import capture_checkpoint,restore_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix


def make(cls=ContentRelationBootstrapPool):
    p=cls('0'*48,capacity=3,ttl=40000,budget=12,input_law='widened',reference=False,input_tape='甲乙丙丁'*3)
    n=p.nodes[0];n.ptr=43;n.mem[43]=1;n.mem[48:52]=[0,1,0,0];n.mem[52:56]=[0,2,2,0];n.mem[80:84]=[0,1,0,1];n.mem[84:88]=[2,2,0,2]
    p.nodes[1]=Node(1,0,1,[None]*92,0,live=False);n.child=1;p.nextid=2;p.parent_map[1]=(0,0,1);p.nodes[1].mem[43]=2;p.profile_record();return p


class TestBootstrap(unittest.TestCase):
    def test_native_write_and_real_next_program_transfer(self):
        a,b=make(),make(SourceContinuationPool)
        for p in (a,b):p._instr_loop(0,[0]);p._instr_loop(1,[0])
        self.assertEqual(a.nodes[1].mem,b.nodes[1].mem);self.assertEqual(a.nodes[1].mem[43],1)
        self.assertEqual(a.copy_checks,b.copy_checks);self.assertEqual(a.reg_source,b.reg_source);self.assertEqual(a.validated,b.validated)
        self.assertEqual(a.nodes[0].pc,8);target=a.nodes[0].ptr;self.assertIn(target,range(48,92));self.assertEqual(len(a.content_bootstrap_events),1)
        for t in (2,3,4):a._instr_loop(t,[0])
        self.assertEqual(a.nodes[1].mem[target],a.nodes[0].mem[target]);self.assertTrue(a.copy_checks[-1]['actual_read']);self.assertIn((0,1),a.validated)
    def test_no_source_no_change_no_existing_read(self):
        for mode in ('load','same','no_read','validated'):
            a=make();a._instr_loop(0,[0]);n=a.nodes[0]
            if mode=='load':a.reg_source[0]['op']=6
            elif mode=='same':a.nodes[1].mem[43]=1
            elif mode=='no_read':n.mem[80:84]=[2,0,0,0]
            else:a.validated.add((0,1))
            a._instr_loop(1,[0]);self.assertFalse(a.content_bootstrap_events,mode)
    def test_checkpoint_matrix(self):
        a=make();a._instr_loop(0,[0]);a._instr_loop(1,[0]);cp=capture_checkpoint(a,run_id='123-fixture');b=restore_checkpoint(make(),cp)
        self.assertEqual(cp,capture_checkpoint(b,run_id='123-fixture'));m,_=capture_node_tables(b,run_id='123-fixture',tick=1);ids,mat=memory_rows_to_matrix(m);self.assertEqual(mat,tuple(tuple(b.nodes[u].mem) for u in ids));self.assertEqual(cp,capture_checkpoint(b,run_id='123-fixture'))
if __name__=='__main__':unittest.main()
