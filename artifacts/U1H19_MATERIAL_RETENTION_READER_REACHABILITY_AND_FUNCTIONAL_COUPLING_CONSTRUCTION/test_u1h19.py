#!/usr/bin/env python3
import json,unittest
from pathlib import Path
ART=Path(__file__).resolve().parent
class T(unittest.TestCase):
 @classmethod
 def setUpClass(cls): cls.r=json.loads((ART/'u1h19_analysis_result.json').read_text())
 def test_zero_transition_and_status(self):
  self.assertEqual(self.r['machine_transitions'],0); self.assertFalse(self.r['natural_run']); self.assertEqual(self.r['status'],'U1H19_ZERO_TRANSITION_STRUCTURAL_REACHABILITY_REFUTATION_FIXED_G1_NO_FUNCTIONAL_WINDOW')
 def test_fixed_evidence(self):
  e=self.r['fixed_evidence']['u1h17_idx72_last_tick_41064']; self.assertTrue(e['actual_qual_only_final_base_equal']); self.assertTrue(e['accepted_output_signature_equal']); self.assertEqual(len(e['read_only_differences']),1); self.assertEqual(e['tape_end_cursor'],e['tape_len'])
  h=self.r['fixed_evidence']['u1h18_idx124']; self.assertFalse(h['c6_output_difference']); self.assertIsNone(h['successor_step']); self.assertIsNone(h['second_production_step'])
if __name__=='__main__': unittest.main()
