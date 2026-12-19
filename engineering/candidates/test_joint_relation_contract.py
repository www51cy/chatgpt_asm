"""Finite engineering regression, not a natural-history certificate."""
import csv, itertools, tempfile, unittest
from unittest.mock import patch
from pathlib import Path
from asm_core._bootstrap.node import Node
from engineering.candidates.u1_joint_rule_response import JointRuleResponsePool
from engineering.candidates.u1_joint_relation_branch import JointRelationBranchPool
from engineering.candidates.u1_relation_branch import RelationBranchPool
from checkpoint import capture_checkpoint, restore_checkpoint
from state_matrix import capture_node_tables, write_table, read_memory_csv, MEMORY_FIELDS

def make(cls):
    return cls('0'*48, capacity=3, ttl=40000, budget=12, input_law='widened', reference=False, input_tape='甲乙丙丁'*3)

def fixture(cls,r,c,eligible):
    p=make(cls);n=p.nodes[0];n.pc=9;n.ptr=64;n.reg=r;n.mem[84:88]=[2,1,0,2]
    p.nodes[1]=Node(1,0,1,[None]*92,0,live=False);n.child=1;p.nextid=2;p.parent_map[1]=(0,0,1);p.nodes[1].mem[64]=c
    if eligible:p.validated.add((0,1))
    return p

class Contract(unittest.TestCase):
    def test_exact_mro(self):
        self.assertEqual(JointRelationBranchPool.__mro__[1:3],(RelationBranchPool,JointRuleResponsePool))
    def test_truth_table(self):
        for r,c,eligible in itertools.product(range(3),range(3),(False,True)):
            with self.subTest(r=r,c=c,eligible=eligible):
                p=fixture(JointRelationBranchPool,r,c,eligible);q=fixture(JointRuleResponsePool,r,c,eligible)
                p._instr_loop(0,[0]);q._instr_loop(0,[0]);a,b=p.nodes[0],q.nodes[0]
                self.assertEqual(a.pc,1 if (r==c if eligible else r==0) else 10)
                self.assertEqual(b.pc,1 if r==0 else 10)
                self.assertEqual(a.reg,b.reg);self.assertEqual(a.mem,b.mem);self.assertEqual(p.nodes[1].mem,q.nodes[1].mem)
                self.assertEqual(p.reg_source,q.reg_source);self.assertEqual(p.joint_token,q.joint_token);self.assertEqual(p.leases,q.leases)
                self.assertEqual(len(p.relation_branch_events),int(eligible))
    def test_archived_relation_predicate(self):
        path=Path(__file__).resolve().parents[2]/'artifacts/U1_FUTURE_STATE_CLOSURE/joint_relation_consumer/branch119.csv'
        with path.open(newline='') as f:rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),75)
        changed=0
        for x in rows:
            r,c=int(x['reg']),int(x['value']);d=(c!=0 and r in (0,c))
            self.assertEqual(x['native_hit'],str(r==0));self.assertEqual(x['relation_hit'],str(r==c));self.assertEqual(x['changed'],str(d));changed+=d
        self.assertEqual(changed,34)
    def test_withdrawal_dispatch(self):
        for r,c in itertools.product(range(3),repeat=2):
            p=fixture(JointRelationBranchPool,r,c,True);q=fixture(JointRuleResponsePool,r,c,True)
            with patch.object(RelationBranchPool,'_instr_loop',lambda self,t,order:super(RelationBranchPool,self)._instr_loop(t,order)):
                p._instr_loop(0,[0])
            q._instr_loop(0,[0]);self.assertEqual(p.nodes[0].pc,q.nodes[0].pc);self.assertEqual(p.reg_source,q.reg_source);self.assertEqual(p.joint_token,q.joint_token);self.assertFalse(p.relation_branch_events)
    def test_cold_profile_cache_boundary(self):
        p=make(JointRelationBranchPool);a=capture_checkpoint(p,run_id='cold');b=capture_checkpoint(p,run_id='cold')
        x,y=a['payload'],b['payload'];self.assertEqual([k for k in x if x[k]!=y[k]],['pool_state'])
        aa,bb=dict(x['pool_state']['items']),dict(y['pool_state']['items']);self.assertEqual(set(bb)-set(aa),{'input_tape_sha256'});self.assertEqual(aa,{k:bb[k] for k in aa})
        self.assertEqual(b,capture_checkpoint(restore_checkpoint(make(JointRelationBranchPool),b),run_id='cold'))
    def test_nonempty_token_checkpoint_csv(self):
        p=fixture(JointRelationBranchPool,0,1,True);p.nodes[1].live=True;p.nodes[1].mem=[0]*92;p.joint_token[(0,1)]=(0,0,1)
        # The frozen BootstrapPool uses cached_property for the input hash.
        p.profile_record()
        cp=capture_checkpoint(p,run_id='synthetic');q=restore_checkpoint(make(JointRelationBranchPool),cp)
        self.assertEqual(cp,capture_checkpoint(q,run_id='synthetic'))
        rows,_=capture_node_tables(q,run_id='synthetic',tick=0)
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'memory.csv';write_table(path,rows,MEMORY_FIELDS)
            ids,mat=read_memory_csv(path);self.assertEqual(ids,tuple(sorted(q.nodes)));self.assertEqual(mat,tuple(tuple(q.nodes[u].mem) for u in ids))
        self.assertEqual(cp,capture_checkpoint(q,run_id='synthetic'))
if __name__=='__main__':unittest.main()
