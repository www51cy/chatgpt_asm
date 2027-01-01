#!/usr/bin/env python3
import json,unittest
from pathlib import Path
ART=Path(__file__).resolve().parent
class T(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.r=json.loads((ART/'u1h15_v2_result.json').read_text()); cls.o=cls.r['openings'][0]
 def test_positive(self):
  self.assertEqual(self.r['status'],'U1H15_PREREGISTERED_FUNCTION_INHERITANCE_POSITIVE')
  self.assertEqual(self.r['summary']['positive_chain_openings'],[44]); self.assertEqual(self.r['errors'],[])
  for k in ['c1_committed_new_word_production','c2_function_persistence_successor','c3_staged_old_new_inheritance','c4_closure_controls_record_false_cost','c5_oldword_control','c6_mechanism_reformation_second_production','pre_registered_positive_chain']: self.assertTrue(self.o[k],k)
 def test_c6_counterfactual(self):
  d=self.o['c6_independent_contribution_counterfactual_details']; self.assertEqual(len(d),1)
  self.assertEqual((d[0]['step'],d[0]['tick'],d[0]['actual_new'],d[0]['qual_only_new']),(1,40967,1,0))
  self.assertTrue(d[0]['same_step_rows_diff']); self.assertTrue(d[0]['later_rows_or_accepted_diff'])
 def test_v1_failed_runner_preserved(self):
  self.assertTrue((ART/'u1h15_runner.py').exists()); self.assertTrue((ART/'u1h15_runner_v2.py').exists()); self.assertTrue((ART/'u1h15_v2_events.jsonl.gz').exists())
if __name__=='__main__': unittest.main()
