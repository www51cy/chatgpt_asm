import unittest
from types import SimpleNamespace as NS
from engineering.candidates.u1_cross_source_generator import cross_source_operand
from engineering.candidates.u1_product_feedback_consumer import combine

def fixture():
    n=NS(uid=1,live=True,halt=False,fault=False,pc=9,ptr=82,reg=2,mem=[0]*92,child=2);n.mem[84:88]=[0,2,0,1];n.mem[80:84]=[2,0,0,1]
    c=NS(uid=2,live=False,parent=1,mem=[None]*92);c.mem[82]=2
    s=dict(op=6,pc=8,ptr=82,tick=12,value=2);a=dict(op=1,pc=0,ptr=79,tick=5,value=2)
    p=dict(writer=1,recipient=2,ptr=82,tick=9,instruction_pc=5,new=2,changed=1,selfwrite=0)
    q=dict(writer=1,recipient=2,ptr=82,tick=9,pc=5,source=a)
    tr=[dict(uid=1,tick=5,pc=0,op=1,ptr=79,arg=0,child=2,reg=0),dict(uid=1,tick=9,pc=5,op=2,arg=0,ptr=82,child=2,reg=2),dict(uid=1,tick=12,pc=8,op=6,arg=1,ptr=82,child=2,reg=0)]
    return NS(pair_only=True,normalize_operands=True,mode='repair',nodes={1:n,2:c},reg_source={1:s},trace=tr,provenance=[p],copy_checks=[q],generic_writes=[]),n,c
class Test224(unittest.TestCase):
    def test_valid(self):
        p,n,c=fixture();self.assertIsNotNone(cross_source_operand(p,n,13));self.assertEqual(combine(n.reg,c.mem[82]),1)
    def test_noop(self):
        p,n,c=fixture();n.mem[82]=2;self.assertIsNone(cross_source_operand(p,n,13))
    def test_child_live(self):
        p,n,c=fixture();c.live=True;self.assertIsNone(cross_source_operand(p,n,13))
    def test_composite(self):
        p,n,c=fixture();p.copy_checks[0]['source']['feedback_product']={};self.assertIsNone(cross_source_operand(p,n,13))
    def test_wrong_supply(self):
        p,n,c=fixture();p.copy_checks[0]['source']['op']=6;self.assertIsNone(cross_source_operand(p,n,13))
    def test_missing_receipt(self):
        p,n,c=fixture();p.trace.pop(1);self.assertIsNone(cross_source_operand(p,n,13))
    def test_overwritten(self):
        p,n,c=fixture();p.generic_writes.append(dict(uid=2,address=82,changed=1,tick=10));self.assertIsNone(cross_source_operand(p,n,13))
    def test_equal_source(self):
        p,n,c=fixture();p.trace[2]['arg']=8;p.reg_source[1]['ptr']=79;p.trace[2]['ptr']=79;self.assertIsNone(cross_source_operand(p,n,13))
if __name__=='__main__':unittest.main()
