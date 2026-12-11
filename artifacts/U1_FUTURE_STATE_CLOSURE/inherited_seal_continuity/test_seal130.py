"""Synthetic fixtures, distinct from natural opening evidence."""
import unittest
from hashlib import sha256
from engineering.candidates.test_content_relation_bootstrap import make
from engineering.candidates.u1_inherited_seal_continuity import InheritedSealContinuityPool
from checkpoint import capture_checkpoint,restore_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix

def fixture():
    p=make(InheritedSealContinuityPool);n=p.nodes[0];n.parent=9;n.pc=6;n.mem[72:76]=[1,1,1,2]
    p.events.append(('BIRTH',0,9,0,1,list(n.mem[48:])))
    p.trace.append(dict(tick=0,uid=9,op=4,pc=6,child=0));return p

class Seal130(unittest.TestCase):
    def test_grant_before_validation_and_exact_restore(self):
        a=fixture();a._instr_loop(1,[0]);self.assertEqual(a.nodes[0].pc,7);self.assertEqual(a.inherited_seals,{(0,1,6):(0,1)});self.assertFalse(a.validated);self.assertFalse(a.leases)
        cp=capture_checkpoint(a,run_id='130-test');b=restore_checkpoint(fixture(),cp);m,_=capture_node_tables(b,run_id='130-test',tick=1);ids,mat=memory_rows_to_matrix(m);self.assertEqual(mat,tuple(tuple(b.nodes[u].mem) for u in ids));self.assertEqual(cp,capture_checkpoint(b,run_id='130-test'))
    def test_gate_and_release(self):
        a=fixture();a._instr_loop(1,[0]);n=a.nodes[0]
        for k in range(200000):
            z=k
            for j in range(12):n.mem[j]=z%3;z//=3
            d=sha256(bytes(n.mem[:48])).digest();addr=int.from_bytes(d[8:16],'big')%92;v=int.from_bytes(d[16:24],'big')%3
            if int.from_bytes(d[:8],'big')%27==0 and addr in (72,73) and v!=1:break
        else:self.fail('fixture not found')
        self.assertFalse(a._gate_node(n,2));self.assertEqual(n.mem[72:74],[1,1]);self.assertEqual(a.inherited_seal_events[-1]['kind'],'block');self.assertFalse(a.validated)
        a.nodes[1].mem=[0]*92;a._prune_seals(3);self.assertFalse(a.inherited_seals);self.assertEqual(a.inherited_seal_events[-1]['kind'],'release')
    def test_exclusions(self):
        for mode in ('no_birth','wrong_parent_pc','halt','no_child','full'):
            a=fixture();n=a.nodes[0]
            if mode=='no_birth':a.events.clear()
            elif mode=='wrong_parent_pc':a.trace[0]['pc']=5
            elif mode=='halt':n.mem[72:74]=[1,2]
            elif mode=='no_child':n.child=-1
            else:a.nodes[1].mem=[0]*92
            a._instr_loop(1,[0]);self.assertFalse(a.inherited_seals,mode)
if __name__=='__main__':unittest.main()
