#!/usr/bin/env python3
import json,unittest
from pathlib import Path
ART=Path(__file__).resolve().parent
class T(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.r=json.loads((ART/'u1h13_result.json').read_text()); cls.o=cls.r['openings'][0]
 def test_status(self):
  self.assertEqual(self.r['status'],'U1H13_PREREGISTERED_MATRIX_NO_POSITIVE_CHAIN')
  self.assertEqual(self.r['matrix']['total_engineering_transitions'],24); self.assertEqual(self.r['errors'],[]); self.assertTrue(self.r['matrix']['all_baseline_identity_ok'])
 def test_criteria(self):
  for k in ['c1_proposed_local_decode','c1_committed_new_word_production','c3_staged_old_new_inheritance','c4_closure_controls_record_false_cost','c5_oldword_control']:
   self.assertTrue(self.o[k],k)
  self.assertFalse(self.o['c2_function_persistence_successor']); self.assertFalse(self.o['c6_mechanism_reformation_second_production']); self.assertFalse(self.o['pre_registered_positive_chain'])
 def test_controls(self):
  nc=self.o['c4_details']['negative_controls']; self.assertEqual(len(nc),5)
  for k,v in nc.items(): self.assertTrue(v['rejected'],k)
  self.assertTrue(self.o['c4_details']['record_false_equal'])
if __name__=='__main__': unittest.main()
