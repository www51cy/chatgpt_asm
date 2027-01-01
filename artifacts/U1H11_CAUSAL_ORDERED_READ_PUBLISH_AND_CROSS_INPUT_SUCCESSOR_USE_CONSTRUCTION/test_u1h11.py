#!/usr/bin/env python3
import gzip,json,hashlib,unittest
from pathlib import Path
ART=Path(__file__).resolve().parent; ROOT=ART.parents[1]
class T(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.r=json.loads((ART/'u1h11_v2_result.json').read_text()); cls.o=cls.r['openings'][0]
  cls.ev={}
  with gzip.open(ART/'u1h11_v2_events.jsonl.gz','rt') as f:
   for l in f:
    e=json.loads(l); cls.ev[(e['arm'],e['step'])]=e['event']
 def test_status(self):
  self.assertEqual(self.r['status'],'U1H11_PREREGISTERED_MATRIX_NO_POSITIVE_CHAIN')
  self.assertEqual(self.r['matrix']['total_engineering_transitions'],12)
  self.assertEqual(self.r['errors'],[]); self.assertTrue(self.r['matrix']['all_baseline_identity_ok'])
 def test_criteria_as_is(self):
  o=self.o
  self.assertTrue(o['c1_proposed_local_decode']); self.assertTrue(o['c1_committed_new_word_production'])
  self.assertTrue(o['c2_function_persistence_successor']); self.assertFalse(o['c3_staged_old_new_inheritance'])
  self.assertTrue(o['c4_closure_controls_record_false_cost']); self.assertTrue(o['c5_oldword_control'])
  self.assertFalse(o['pre_registered_positive_chain'])
 def test_ordered_commit(self):
  e=self.ev[('candidate_ord_actual',1)] if ('candidate_ord_actual',1) in self.ev else self.ev[('candidate_pci_actual',1)]
  self.assertEqual(e['ord_status'],'COMMIT_ORDERED_PUBLISH')
  self.assertEqual(e['image']['base']['rows'][1][2],31)
  ch=e.get('ord_ordered_chains',[])
  self.assertTrue(any(c['field']==[1,2] and c['terminal_value']==31 and len(c['path'])==2 for c in ch))
  self.assertTrue(e['ord_committed']['applied'])
  self.assertTrue(any(r['actor']==1 and r['address']==28 and r['kind']=='NEXT0' and r['writes']==[[[1,2],31]] for r in e['accepted']))
 def test_c4_four_controls(self):
  nc=self.o['c4_details']['negative_controls']
  for k in ['cycle_mutual_support','dangling_rejected_producer','independent_competing_write','same_value_source_substitution']:
   self.assertTrue(nc[k]['rejected'],k); self.assertFalse(nc[k]['committed'],k)
  self.assertTrue(self.o['c4_details']['record_false_equal'])
if __name__=='__main__': unittest.main()
