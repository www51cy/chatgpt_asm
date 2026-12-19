import unittest
from test132 import fixture
from engineering.candidates.u1_organization_factorial import FactorialOrganizationPool
from checkpoint import capture_checkpoint,restore_checkpoint

class Factorial(unittest.TestCase):
    def test_four_switch_combinations(self):
        for a,b in [(0,0),(0,1),(1,0),(1,1)]:
            p=fixture();p.__class__=FactorialOrganizationPool;p.factorial={'retain':bool(a),'route':bool(b)}
            self.assertEqual(p._veto_gate(0,4,0,6,69,2,0,'fixture',True),bool(a))
            p.capacity=3
            for t in (4,5,6):p._instr_loop(t,[0])
            self.assertEqual(p.nodes[0].pc,9 if b else 5)
            self.assertEqual(p.nodes[0].child,-1)
    def test_flags_restore(self):
        p=fixture();p.__class__=FactorialOrganizationPool;p.factorial={'retain':True,'route':False}
        cp=capture_checkpoint(p,run_id='134-test');q=restore_checkpoint(p,cp);self.assertEqual(cp,capture_checkpoint(q,run_id='134-test'))
