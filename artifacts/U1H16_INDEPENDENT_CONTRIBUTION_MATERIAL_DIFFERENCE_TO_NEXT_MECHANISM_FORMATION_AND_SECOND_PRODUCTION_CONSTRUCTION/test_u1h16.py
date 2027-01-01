#!/usr/bin/env python3
import json,unittest
from pathlib import Path
ART=Path(__file__).resolve().parent
class T(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.r=json.loads((ART/'u1h16_result.json').read_text()); cls.o=cls.r['openings'][0]
 def test_status(self):
  self.assertEqual(self.r['status'],'U1H16_PREREGISTERED_MATRIX_NO_POSITIVE_CHAIN'); self.assertEqual(self.r['matrix']['total_engineering_transitions'],35); self.assertEqual(self.r['errors'],[])
 def test_criteria(self):
  for k in ['c1_committed_new_word_production','c2_function_persistence_successor','c3_staged_old_new_inheritance','c4_closure_controls_record_false_cost','c5_oldword_control']: self.assertTrue(self.o[k],k)
  self.assertFalse(self.o['c6_mechanism_reformation_second_production']); self.assertFalse(self.o['pre_registered_positive_chain'])
 def test_c6_horizon(self):
  d=self.o['c6_independent_contribution_counterfactual_details']; self.assertEqual(len(d),1)
  x=d[0]; self.assertEqual((x['step'],x['tick'],x['actual_new'],x['qual_only_new']),(5,40967,1,0))
  self.assertEqual(x['successor_step'],6); self.assertIsNone(x['second_production_step']); self.assertEqual(x['horizon_steps'],7)
if __name__=='__main__': unittest.main()
