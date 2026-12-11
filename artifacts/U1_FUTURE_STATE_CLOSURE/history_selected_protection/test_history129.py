"""Synthetic engineering regression of the fixed conditional mode selection."""
import unittest
from engineering.candidates.test_content_relation_bootstrap import make
from engineering.candidates.u1_history_selected_protection import HistorySelectedProtectionPool
from checkpoint import capture_checkpoint,restore_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix

class HistorySelection(unittest.TestCase):
    def test_actual_bootstrap_and_pair_validation(self):
        p=make(HistorySelectedProtectionPool)
        p._instr_loop(0,[0]);p._select_protection(0,0);self.assertFalse(p.pair_only)
        p._instr_loop(1,[0]);p._select_protection(1,0);self.assertTrue(p.pair_only)
        self.assertEqual(len(p.protection_selection_events),1)
        for t in (2,3,4):p._instr_loop(t,[0]);p._select_protection(t,1)
        self.assertEqual(p.leases[0,1],set(range(52,56))|set(range(80,84)))
        self.assertTrue(p.copy_checks[-1]['actual_read']);self.assertEqual(len(p.protection_selection_events),1)
    def test_exclusions(self):
        for mode in ('old_receipt','active','changed_state','no_receipt'):
            p=make(HistorySelectedProtectionPool);p._instr_loop(0,[0]);p._instr_loop(1,[0]);off=0
            if mode=='old_receipt':off=1
            elif mode=='active':p.validated.add((0,1))
            elif mode=='changed_state':p.nodes[0].pc=3
            else:p.content_bootstrap_events.clear()
            p._select_protection(1,off);self.assertFalse(p.pair_only,mode)
    def test_checkpoint_matrix(self):
        p=make(HistorySelectedProtectionPool);p._instr_loop(0,[0]);p._instr_loop(1,[0]);p._select_protection(1,0)
        cp=capture_checkpoint(p,run_id='129-test');q=make(HistorySelectedProtectionPool);q.pair_only=True;q=restore_checkpoint(q,cp)
        m,_=capture_node_tables(q,run_id='129-test',tick=1);ids,mat=memory_rows_to_matrix(m);self.assertEqual(mat,tuple(tuple(q.nodes[u].mem) for u in ids));self.assertEqual(cp,capture_checkpoint(q,run_id='129-test'))
if __name__=='__main__':unittest.main()
