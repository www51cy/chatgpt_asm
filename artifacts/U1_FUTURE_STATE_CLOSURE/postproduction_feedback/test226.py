"""Finite admission tests, not machine dynamics."""
import unittest
from types import SimpleNamespace as N
from engineering.candidates.u1_postproduction_feedback import postproduction_operand
from engineering.candidates.u1_product_feedback_consumer import combine

def fixture():
    n=N(uid=1,live=True,halt=False,fault=False,pc=1,ptr=48,reg=0,mem=[2]*92,child=2);n.mem[52:56]=[0,2,0,1]
    c=N(uid=2,parent=1,live=True,mem=[1]*92)
    src=dict(tick=10,op=1,pc=4,ptr=65,value=1);s=dict(tick=19,op=1,pc=9,ptr=58,value=0)
    read=dict(tick=10,uid=1,op=1,pc=4,ptr=65,arg=0,reg=0,child=2);write=dict(tick=10,uid=1,op=2,pc=5,ptr=48,arg=0,reg=1,child=2);native=dict(tick=19,uid=1,op=1,pc=9,ptr=58,arg=0,reg=2,child=2)
    p=N(pair_only=True,normalize_operands=True,mode='repair',nodes={1:n,2:c},events=[['BIRTH',15,1,2,2,[1]*44]],reg_source={1:s},trace=[read,write,native],provenance=[dict(writer=1,recipient=2,ptr=48,selfwrite=0,new=1,tick=10,instruction_pc=5,changed=1)],copy_checks=[dict(writer=1,recipient=2,ptr=48,tick=10,pc=5,source=src)],generic_writes=[],selfwrites_all=[])
    return p,n,c
class TestPostproduction(unittest.TestCase):
    def test_real_ordered_receipts(self):
        p,n,c=fixture();v=postproduction_operand(p,n,20);self.assertIsNotNone(v);self.assertEqual(combine(n.reg,c.mem[48]),1)
    def test_pending_rejected(self):
        p,n,c=fixture();c.live=False;self.assertIsNone(postproduction_operand(p,n,20))
    def test_no_birth(self):
        p,n,c=fixture();p.events=[];self.assertIsNone(postproduction_operand(p,n,20))
    def test_birth_cell(self):
        p,n,c=fixture();p.events[0][5][0]=2;self.assertIsNone(postproduction_operand(p,n,20))
    def test_same_tick_order(self):
        p,n,c=fixture();p.trace[0],p.trace[1]=p.trace[1],p.trace[0];self.assertIsNone(postproduction_operand(p,n,20))
    def test_changed_gate(self):
        p,n,c=fixture();p.generic_writes=[dict(uid=2,address=48,changed=1,tick=11)];self.assertIsNone(postproduction_operand(p,n,20))
    def test_postbirth_overwrite(self):
        p,n,c=fixture();p.provenance.append(dict(p.provenance[0],tick=16));self.assertIsNone(postproduction_operand(p,n,20))
    def test_composite_source(self):
        p,n,c=fixture();p.copy_checks[0]['source']['feedback_product']={};self.assertIsNone(postproduction_operand(p,n,20))
    def test_same_supplier(self):
        p,n,c=fixture();p.reg_source[1]['ptr']=65;p.trace[-1]['ptr']=65;self.assertIsNone(postproduction_operand(p,n,20))
if __name__=='__main__':unittest.main()
