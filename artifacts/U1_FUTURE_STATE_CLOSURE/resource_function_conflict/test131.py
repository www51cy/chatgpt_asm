import unittest
from run131 import GateCounterfactual,DIGEST
from engineering.candidates.test_content_relation_bootstrap import make
class TestVeto(unittest.TestCase):
    def test_exact_gate(self):
        a=make(GateCounterfactual);a.withdraw={"enabled":True}
        x=(0,20739,4,7,69,2,0,DIGEST,True)
        for i in range(1,len(x)):
            y=list(x);y[i]=None;self.assertFalse(a._veto_gate(*y))
        self.assertTrue(a._veto_gate(*x));self.assertEqual(len(a.withdrawals),1)
    def test_control_and_native_gate(self):
        a,b=make(GateCounterfactual),make(GateCounterfactual);b.withdraw={"enabled":True}
        x=(0,20739,4,7,69,2,0,DIGEST,True);self.assertFalse(a._veto_gate(*x))
        for p in (a,b):
            n=p.nodes[0];n.mem[:48]=list(map(int,'221212002200011101202210221210012010011221200201'));n.mem[69]=2;n.pc=7
        # Fixture UID0 is not the targeted historical UID4.
        self.assertEqual(a._gate_node(a.nodes[0],20739),b._gate_node(b.nodes[0],20739));self.assertEqual(a.nodes[0].mem,b.nodes[0].mem);self.assertFalse(b.withdrawals)
if __name__=='__main__':unittest.main()
