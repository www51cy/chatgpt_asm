import copy,gzip,json,unittest
from pathlib import Path
from engineering.candidates.u1_ancestral_relation_composition import ancestral_paths

class AncestryContract(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with gzip.open(Path(__file__).resolve().parent.parent/'coexisting_branch_condition/run200/events.json.gz','rt') as f:cls.e=json.load(f)
  cls.b=next(b for b in cls.e['events'] if b[0]=='BIRTH' and b[3]==4)
 def paths(self,e=None,program=None):
  return ancestral_paths(self.e if e is None else e,*self.b[1:4],self.b[5] if program is None else program)
 def specific(self,e=None,program=None):
  return [x for x in self.paths(e,program) if x['destination']==70]
 def test_actual_chain(self):
  x,=self.specific();self.assertEqual((x['source'],x['intermediate'],x['destination'],x['stride'],x['origin_tick'],x['tick']),(69,70,70,1,16218,20354))
 def test_parent_overwrite(self):
  e=dict(self.e,generic_writes=self.e['generic_writes']+[dict(uid=3,address=70,changed=1,tick=20008)]);self.assertEqual(self.specific(e),[])
 def test_child_overwrite(self):
  e=dict(self.e,generic_writes=self.e['generic_writes']+[dict(uid=4,address=70,changed=1,tick=20555)]);self.assertEqual(self.specific(e),[])
 def test_source_absent(self):
  e=dict(self.e,trace=[x for x in self.e['trace'] if not (x['uid']==2 and x['tick']==16213 and x['op']==1)]);self.assertEqual(self.specific(e),[])
 def test_composite_veto(self):
  e=dict(self.e,copy_checks=[dict(x,source=dict(x['source'],feedback_product=True)) if x['recipient']==3 and x['ptr']==70 and x['tick']==16218 else x for x in self.e['copy_checks']]);self.assertEqual(self.specific(e),[])
 def test_birth_material(self):
  m=list(self.b[5]);m[70-48]=0;self.assertEqual(self.specific(program=m),[])
 def test_invalid_prior_birth(self):
  e=dict(self.e,events=[b for b in self.e['events'] if not (b[0]=='BIRTH' and b[3]==3)]);self.assertEqual(self.paths(e),[])
 def test_ambiguous_source(self):
  r=next(x for x in self.e['trace'] if x['uid']==3 and x['tick']==20352 and x['op']==1);e=dict(self.e,trace=self.e['trace']+[r]);self.assertEqual(self.specific(e),[])
if __name__=='__main__':unittest.main()
