"""Finite synthetic ISA tests, not evidence of natural production."""
import unittest,itertools,tempfile
from pathlib import Path
from asm_core._bootstrap.node import Node
from engineering.candidates.u1_source_continuation import SourceContinuationPool,read_continuation
from engineering.candidates.u1_joint_relation_branch import JointRelationBranchPool
from checkpoint import capture_checkpoint,restore_checkpoint
from state_matrix import capture_node_tables,write_table,read_memory_csv,MEMORY_FIELDS


def fixture(cls, raw=6, target_read=True, valid=False):
    p=cls('0'*48,capacity=3,ttl=40000,budget=12,input_law='widened',reference=False,input_tape='甲乙丙丁'*3)
    n=p.nodes[0]; n.ptr=66; n.mem[66]=1;n.mem[3]=2;n.mem[48:52]=[2,0,1,0];n.mem[52:56]=[0,2,raw//3,raw%3]
    target=(2+raw)%11
    if target not in (0,1):n.mem[48+4*target:52+4*target]=[0,1,0,0] if target_read else [2,0,0,0]
    p.nodes[1]=Node(1,0,1,[None]*92,0,live=False);n.child=1;p.nextid=2;p.parent_map[1]=(0,0,1)
    if valid:p.validated.add((0,1))
    p.profile_record();return p


class TestSourceContinuation(unittest.TestCase):
    def test_formula_all_operands(self):
        for pc,raw,match in itertools.product(range(11),range(9),(False,True)):
            mem=[0]*92;target=(pc+1+raw)%11;mem[48+4*target:52+4*target]=[0,1,0,0];mem[48+4*pc:52+4*pc]=[0,2,raw//3,raw%3]
            source=dict(op=1 if match else 6,ptr=66,value=1)
            self.assertEqual(read_continuation(mem,pc,source,66,1),target if raw and raw%2==0 and not match else None)
    def test_actual_write_and_next_read(self):
        a,b=fixture(SourceContinuationPool),fixture(JointRelationBranchPool)
        for p in (a,b):p._instr_loop(0,[0]);p._instr_loop(1,[0])
        self.assertEqual(a.nodes[0].pc,8);self.assertEqual(b.nodes[0].pc,2)
        self.assertEqual(a.nodes[1].mem,b.nodes[1].mem);self.assertEqual(a.nodes[1].mem[66],2)
        self.assertEqual(a.copy_checks,b.copy_checks);self.assertFalse(a.copy_checks[-1]['actual_read']);self.assertEqual(a.reg_source,b.reg_source)
        self.assertEqual(a.nodes[0].reg,2);self.assertEqual(len(a.source_continuation_events),1)
        a._instr_loop(2,[0]);self.assertEqual(a.trace[-1]['op'],1);self.assertEqual(a.reg_source[0]['op'],1);self.assertEqual(a.nodes[0].reg,1)
    def test_exclusion_cases(self):
        for opts in (dict(raw=0),dict(raw=7),dict(target_read=False),dict(valid=True)):
            a,b=fixture(SourceContinuationPool,**opts),fixture(JointRelationBranchPool,**opts)
            for p in (a,b):p._instr_loop(0,[0]);p._instr_loop(1,[0])
            self.assertEqual(a.nodes[0].pc,b.nodes[0].pc,opts);self.assertEqual(a.nodes[1].mem,b.nodes[1].mem);self.assertFalse(a.source_continuation_events)
    def test_native_matched_read_not_redirected(self):
        p=fixture(SourceContinuationPool);p.nodes[0].mem[48:52]=[0,1,0,0]
        p._instr_loop(0,[0]);p._instr_loop(1,[0]);self.assertTrue(p.copy_checks[-1]['actual_read']);self.assertFalse(p.source_continuation_events)
    def test_checkpoint_matrix_after_event(self):
        p=fixture(SourceContinuationPool);p._instr_loop(0,[0]);p._instr_loop(1,[0]);cp=capture_checkpoint(p,run_id='121-fixture');q=restore_checkpoint(fixture(SourceContinuationPool),cp)
        self.assertEqual(cp,capture_checkpoint(q,run_id='121-fixture'))
        m,_=capture_node_tables(q,run_id='121-fixture',tick=1)
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'matrix.csv';write_table(path,m,MEMORY_FIELDS);ids,mat=read_memory_csv(path);self.assertEqual(mat,tuple(tuple(q.nodes[u].mem) for u in ids))
        self.assertEqual(cp,capture_checkpoint(q,run_id='121-fixture'))
if __name__=='__main__':unittest.main()
