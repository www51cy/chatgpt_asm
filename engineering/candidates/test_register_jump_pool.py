"""Engineering fixtures only. Not natural-history or stage-9 evidence."""
import json
import tempfile
import unittest
from pathlib import Path
from asm_core.bootstrap import BootstrapPool
from asm_core._bootstrap.node import Node
from engineering.candidates.u1_register_jump import RegisterRelativeJumpPool, PROFILE
from engineering.candidates.retention_projection import export
from checkpoint import capture_checkpoint, restore_checkpoint, write_checkpoint, read_checkpoint
from state_matrix import capture_node_tables, write_table, read_memory_csv, MEMORY_FIELDS

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT/'artifacts/U1_FUTURE_STATE_CLOSURE/m52b_retention/evidence'

def pool(cls):
    return cls("0"*48, budget=12, ttl=40000, input_tape="乙丙丁甲"*3, input_law="widened")

def fixture(cls, op, arg, reg):
    p=pool(cls); n=p.nodes[0]; n.pc=5; n.ptr=48; n.reg=reg
    n.mem[68:72]=[op//3,op%3,arg//3,arg%3]
    p.nodes[1]=Node(1,0,1,[None]*92,0,live=False)
    n.child=1; p.nextid=2; p.parent_map[1]=(0,0,1)
    p.validated.add((0,1))
    return p

def snapshot(p):
    return [tuple(getattr(n,k) for k in n.__slots__) for _,n in sorted(p.nodes.items())]

class IntegrationTests(unittest.TestCase):
    def test_nonjump_inherited_dispatch(self):
        for op in range(8):
            for arg in range(9):
                a,b=fixture(BootstrapPool,op,arg,1),fixture(RegisterRelativeJumpPool,op,arg,1)
                a._instr_loop(0,[0]);b._instr_loop(0,[0])
                self.assertEqual(snapshot(a),snapshot(b),(op,arg))
                for key in ('events','trace','flow_events','leases','validated','copy_checks',
                            'active_steps','soft_events','provenance','reg_source'):
                    self.assertEqual(getattr(a,key),getattr(b,key),(op,arg,key))

    def test_actual_jump_consumes_register_and_keeps_fetch_lease(self):
        for reg,target in [(None,10),(0,10),(1,8),(2,6)]:
            a,b=fixture(BootstrapPool,8,4,reg),fixture(RegisterRelativeJumpPool,8,4,reg)
            a._instr_loop(0,[0]);b._instr_loop(0,[0])
            self.assertEqual(a.nodes[0].pc,10);self.assertEqual(b.nodes[0].pc,target)
            self.assertEqual(a.leases,b.leases)
            self.assertTrue(set(range(68,72))<=b.leases[(0,1)])
            self.assertEqual(a.active_steps,b.active_steps)
            self.assertEqual(b.flow_events[-1]['jump_reg'],reg)
            self.assertEqual(b.nodes[0].mem,a.nodes[0].mem)

    def test_existing_checkpoint_and_csv(self):
        a=pool(RegisterRelativeJumpPool)
        self.assertEqual(a.profile_record()['profile'],PROFILE)
        for t in range(4): a.step(t)
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)
            cp=capture_checkpoint(a,run_id='candidate-fixture')
            write_checkpoint(path/'checkpoint.json',cp)
            b=pool(RegisterRelativeJumpPool)
            restore_checkpoint(b,read_checkpoint(path/'checkpoint.json'))
            with self.assertRaises(TypeError):
                restore_checkpoint(pool(BootstrapPool),cp)
            for t in range(4,12):
                a.step(t);b.step(t)
                self.assertEqual(capture_checkpoint(a,run_id='pair'),capture_checkpoint(b,run_id='pair'))
            rows,_=capture_node_tables(a,run_id='pair',tick=11)
            write_table(path/'memory.csv',rows,MEMORY_FIELDS)
            uids,matrix=read_memory_csv(path/'memory.csv')
            self.assertEqual(uids,tuple(sorted(a.nodes)))
            self.assertEqual(matrix,tuple(tuple(a.nodes[u].mem) for u in uids))

    def test_archived_projection_uses_real_committed_inputs(self):
        with tempfile.TemporaryDirectory() as td:
            r=export(json.loads((EVIDENCE/'none0_summary.json').read_text()),
                     json.loads((EVIDENCE/'retention_facts.json').read_text()),td)
            self.assertEqual((r['rank_all'],r['rank_observed'],r['rank_outside']),(2,0,2))
            self.assertEqual(r['differences'],[[85],[72,74,81,82,84,85,86,87]])

if __name__=='__main__': unittest.main()
