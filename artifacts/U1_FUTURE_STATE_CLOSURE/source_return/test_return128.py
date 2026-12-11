"""Synthetic slot and checkpoint regression, not natural-history evidence."""
import unittest,itertools
from engineering.candidates.test_content_relation_bootstrap import make
from engineering.candidates.u1_transaction_control_lease import TransactionControlLeasePool
from engineering.candidates.u1_source_return import SourceReturnPool,return_pc
from checkpoint import capture_checkpoint,restore_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix


def fixture(cls):
    p=make(cls);p.pair_only=True;n=p.nodes[0];n.ptr=13;n.mem[13]=2;n.mem[14]=1
    n.mem[80:84]=[0,1,0,0];n.mem[84:88]=[1,0,0,0];n.mem[88:92]=[0,2,0,0];n.mem[48:52]=[2,2,2,1]
    # READ8, NEXT9, WRITE10, cyclic PC0 JUMP7 (skip 1..7) is not valid
    # use READ4, NEXT5, WRITE6, JUMP7 wrapping to5; source4 lies in skipped arc.
    n.mem[64:68]=[0,1,0,0];n.mem[68:72]=[1,0,0,0];n.mem[72:76]=[0,2,0,0];n.mem[76:80]=[2,2,2,2]
    n.pc=4
    for t in range(3):p._instr_loop(t,[0])
    assert n.pc==7 and n.ptr==14 and p.nodes[1].mem[14]==2 and p.reg_source[0]['pc']==4
    return p


class Return128(unittest.TestCase):
    def test_native_jump_and_actual_read(self):
        a,b=fixture(SourceReturnPool),fixture(TransactionControlLeasePool)
        for p in (a,b):p._instr_loop(3,[0])
        self.assertEqual(a.nodes[0].pc,4);self.assertEqual(b.nodes[0].pc,5)
        self.assertEqual(a.nodes[1].mem,b.nodes[1].mem);self.assertEqual(a.reg_source,b.reg_source)
        self.assertEqual(a.flow_events,b.flow_events);self.assertEqual(len(a.source_return_events),1)
        a._instr_loop(4,[0]);self.assertEqual(a.reg_source[0]['tick'],4);self.assertEqual(a.reg_source[0]['ptr'],14);self.assertEqual(a.nodes[0].reg,1)
    def test_exclusions(self):
        for mode in ('matching','load','no_read','validated','intervening','outside'):
            a=fixture(SourceReturnPool);n=a.nodes[0]
            if mode=='matching':a.reg_source[0]['ptr']=14
            elif mode=='load':a.reg_source[0]['op']=6
            elif mode=='no_read':n.mem[64:68]=[0,0,0,0]
            elif mode=='validated':a.validated.add((0,1))
            elif mode=='intervening':a.flow_events.append(dict(tick=2,uid=0))
            else:n.mem[76:80]=[2,2,0,1]
            a._instr_loop(3,[0]);self.assertFalse(a.source_return_events,mode)
    def test_checkpoint_matrix(self):
        a=fixture(SourceReturnPool);cp=capture_checkpoint(a,run_id='128-test');b=restore_checkpoint(fixture(SourceReturnPool),cp)
        m,_=capture_node_tables(b,run_id='128-test',tick=2);ids,mat=memory_rows_to_matrix(m);self.assertEqual(mat,tuple(tuple(b.nodes[u].mem) for u in ids));self.assertEqual(cp,capture_checkpoint(b,run_id='128-test'))
        for p in (a,b):p._instr_loop(3,[0]);p._instr_loop(4,[0])
        self.assertEqual(capture_checkpoint(a,run_id='128-test'),capture_checkpoint(b,run_id='128-test'))
if __name__=='__main__':unittest.main()
