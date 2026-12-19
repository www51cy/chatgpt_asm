"""Synthetic regression; no natural-history claim."""
import unittest
from test_reentry125 import fixture
from engineering.candidates.u1_transaction_control_lease import TransactionControlLeasePool
from engineering.candidates.u1_active_content_reentry import ActiveContentReentryPool
from checkpoint import capture_checkpoint,restore_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix

class ControlLease(unittest.TestCase):
    def test_actual_guards_and_scope(self):
        a,b=fixture(TransactionControlLeasePool),fixture(ActiveContentReentryPool)
        for p in (a,b):
            n=p.nodes[0];n.pc=5;n.mem[68:72]=[0,0,2,2];n.mem[72:76]=[1,1,1,2]
        key=(0,1);before=set(a.leases[key])
        for t in (7,8):
            for p in (a,b):p._instr_loop(t,[0])
        self.assertEqual(a.nodes[0].pc,b.nodes[0].pc);self.assertEqual(a.nodes[0].pc,7)
        self.assertEqual(a.nodes[1].mem,b.nodes[1].mem);self.assertEqual(a.copy_checks,b.copy_checks)
        self.assertEqual(a.leases[key]-before,{68,69,72,73});self.assertEqual(a.leases[key]-b.leases[key],{68,69,72,73})
        self.assertEqual([x['op'] for x in a.control_lease_events],[0,4]);self.assertEqual(a.soft_events,b.soft_events)
    def test_halt_and_unvalidated_excluded(self):
        a=fixture(TransactionControlLeasePool);n=a.nodes[0];n.pc=5;n.mem[68:72]=[1,2,0,0];before=set(a.leases[0,1]);a._instr_loop(7,[0]);self.assertEqual(a.leases[0,1],before);self.assertFalse(a.control_lease_events)
        a=fixture(TransactionControlLeasePool);a.validated.clear();n=a.nodes[0];n.pc=5;n.mem[68:72]=[0,0,0,0];a._instr_loop(7,[0]);self.assertFalse(a.control_lease_events)
    def test_checkpoint_matrix(self):
        a=fixture(TransactionControlLeasePool);n=a.nodes[0];n.pc=5;n.mem[68:72]=[0,0,2,2];a._instr_loop(7,[0]);cp=capture_checkpoint(a,run_id='127-test');b=restore_checkpoint(fixture(TransactionControlLeasePool),cp)
        m,_=capture_node_tables(b,run_id='127-test',tick=7);ids,mat=memory_rows_to_matrix(m);self.assertEqual(mat,tuple(tuple(b.nodes[u].mem) for u in ids));self.assertEqual(cp,capture_checkpoint(b,run_id='127-test'))
if __name__=='__main__':unittest.main()
