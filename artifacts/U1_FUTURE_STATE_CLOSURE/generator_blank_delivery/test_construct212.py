import unittest
from types import SimpleNamespace as S
from engineering.candidates.u1_generator_blank_delivery import blank_destination,generator_witness,GeneratorBlankDeliveryPool
class TestConstruction(unittest.TestCase):
 def test_empty(self):
  m=[None]*92;w=[0,2,2,1];self.assertEqual(blank_destination(m,84,w,2),85);m[85]=2;self.assertEqual(blank_destination(m,84,w,2),86)
 def test_no_overwrite(self):
  m=[None]*92;m[84]=1;self.assertIsNone(blank_destination(m,84,[0,2,2,1],2))
 def test_no_writer_zero(self):
  self.assertIsNone(blank_destination([None]*92,84,[0,2,2,0],2))
 def test_no_match(self):
  m=[None]*92;m[85]=2;m[86]=2;self.assertIsNone(blank_destination(m,84,[0,2,2,1],2))
 def fixture(self):
  m=[0]*92;m[84:88]=[0,2,2,1];m[56:60]=[0,2,1,1];z=dict(tick=2,writer=1,changed=1,band='program',pc=9,ptr=79,new=2,old=0);n=S(uid=1,mem=m);p=S(selfwrites_all=[z],generic_writes=[],provenance=[],trace=[dict(tick=2,uid=1,pc=9,op=2,arg=1,ptr=79,reg=2)]);return p,n,z
 def test_witness(self):
  p,n,z=self.fixture();self.assertEqual(list(generator_witness(p,n,3)),[(z,84,[0,2,2,1])]);self.assertEqual(list(generator_witness(p,n,2)),[])
 def test_version_gate(self):
  p,n,z=self.fixture();p.generic_writes=[dict(uid=1,changed=1,address=87,tick=3)];self.assertEqual(list(generator_witness(p,n,4)),[])
 def test_version_parent(self):
  p,n,z=self.fixture();p.provenance=[dict(recipient=1,changed=1,ptr=86,tick=2)];self.assertEqual(list(generator_witness(p,n,4)),[])
 def test_witness_missing(self):
  p,n,z=self.fixture();p.trace=[];self.assertEqual(list(generator_witness(p,n,4)),[])
if __name__=='__main__':unittest.main()
