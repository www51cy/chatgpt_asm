import unittest
from engineering.candidates.u1_recipient_control_organization import reachable,choose_placement
class TestPlacement(unittest.TestCase):
 def setUp(self):
  # The actual full-coverage recipient word matrix from the §200 control, tick29137.
  self.mem=[0]*48+list(map(int,''.join(['0211','2222','2222','0022','2222','2021','2222','2222','1222','2222','2202'])))
  self.word=[2,0,0,0];self.protected=set(range(48,52))
 def test_actual_entry_graph(self):
  self.assertEqual(reachable(self.mem,0),[0,1,10,2]);self.assertEqual(choose_placement(self.mem,0,self.word,self.protected,0),(1,53,[0,1,10,2],[0,1,2]))
 def test_protected_graph(self):
  self.assertIsNone(choose_placement(self.mem,0,self.word,set(range(48,92)),0))
 def test_fixed_target_complete(self):
  for a in (53,54,55):
   self.assertEqual(choose_placement(self.mem,0,self.word,self.protected,0,1)[1],a);self.mem[a]=0
  self.assertIsNone(choose_placement(self.mem,0,self.word,self.protected,0,1))
 def test_preserve_reachable_reservations(self):
  # PC10 was reachable before replacement, so a placement at PC1 cannot
  # remove its reachability when its material is reserved.
  self.assertIsNone(choose_placement(self.mem,0,self.word,self.protected|set(range(88,92)),0,1))
if __name__=='__main__':unittest.main()
