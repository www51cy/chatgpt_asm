import copy, unittest
from types import SimpleNamespace as NS
from engineering.candidates.u1_production_product_selfwrite import product_operand
from engineering.candidates.u1_product_feedback_consumer import combine


def fixture():
    n=NS(uid=1,live=True,halt=False,fault=False,pc=0,ptr=60,reg=1,child=2,mem=[0]*92)
    n.mem[48:52]=[0,2,0,1]
    c=NS(uid=2,parent=1,live=False,mem=[None]*92);c.mem[60]=2
    old=dict(tick=7,op=6,pc=2,ptr=40,value=2); cur=dict(tick=9,op=6,pc=3,ptr=12,value=1)
    pv=dict(writer=1,recipient=2,ptr=60,tick=8,instruction_pc=4,selfwrite=0,changed=1,new=2)
    q=dict(writer=1,recipient=2,ptr=60,tick=8,pc=4,source=old)
    trace=[dict(uid=1,tick=7,pc=2,op=6,arg=8,ptr=40,reg=0,child=2),dict(uid=1,tick=8,pc=4,op=2,arg=0,ptr=60,reg=2,child=2),dict(uid=1,tick=9,pc=3,op=6,arg=8,ptr=12,reg=2,child=2)]
    p=NS(pair_only=True,normalize_operands=True,mode='repair',nodes={1:n,2:c},reg_source={1:cur},provenance=[pv],copy_checks=[q],trace=trace,generic_writes=[])
    return p,n,c

class Contract(unittest.TestCase):
    def test_native(self):
        p,n,c=fixture();snapshot=copy.deepcopy(p);h=product_operand(p,n,10)
        self.assertIs(h[0],c);self.assertEqual(combine(n.reg,c.mem[n.ptr]),0);self.assertEqual(p,snapshot)
    def test_wrong_word(self):
        p,n,c=fixture();n.mem[51]=0;self.assertIsNone(product_operand(p,n,10))
    def test_live_child(self):
        p,n,c=fixture();c.live=True;self.assertIsNone(product_operand(p,n,10))
    def test_changed_product(self):
        p,n,c=fixture();c.mem[60]=1;self.assertIsNone(product_operand(p,n,10))
    def test_non_native(self):
        p,n,c=fixture();p.copy_checks[0]['source']['op']=1;self.assertIsNone(product_operand(p,n,10))
    def test_intervening_write(self):
        p,n,c=fixture();p.provenance.append(dict(p.provenance[0],tick=9,changed=0));self.assertIsNone(product_operand(p,n,10))
    def test_ambiguous_receipt(self):
        p,n,c=fixture();p.copy_checks.append(p.copy_checks[0]);self.assertIsNone(product_operand(p,n,10))
    def test_no_current_value(self):
        p,n,c=fixture();p.reg_source[1]['value']=2;self.assertIsNone(product_operand(p,n,10))
    def test_intervening_gate(self):
        p,n,c=fixture();p.generic_writes=[dict(uid=2,address=60,changed=1,tick=9)];self.assertIsNone(product_operand(p,n,10))
if __name__=='__main__':unittest.main()
