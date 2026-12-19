import json,unittest,copy
import run_l567,checkpoint_l567 as cp
class L567CheckpointTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with (run_l567.R/'fixtures/worlds.json').open(encoding='utf-8') as f: cls.tape=json.load(f)['worlds'][0]['tape']
 def run_to(self,cut):
  p=run_l567.make_pool(self.tape)
  for t in range(cut):p.step(t)
  return p
 def test_birth_and_ttl_boundary_resume_full_state(self):
  for cut in (281,282,566,567,568):
   with self.subTest(cut=cut):
    p=self.run_to(cut);q=cp.restore(cp.capture(p,'test'),self.tape,'test')
    self.assertEqual(cp.signature(p),cp.signature(q))
    for t in range(p._next_tick,len(self.tape)):
     p.step(t);q.step(t);self.assertEqual(cp.signature(p),cp.signature(q),f'tick {t}')
     if not p.nodes:break
    self.assertEqual(cp.signature(p),cp.signature(q))
 def test_input_mismatch_rejected(self):
  p=self.run_to(282);c=cp.capture(p,'test')
  with self.assertRaisesRegex(ValueError,'input tape mismatch'):cp.restore(c,self.tape+'x','test')
 def test_tamper_rejected(self):
  p=self.run_to(282);c=cp.capture(p,'test');c['payload']['next_tick']+=1
  with self.assertRaisesRegex(ValueError,'hash invalid'):cp.restore(c,self.tape,'test')
 def test_mid_tick_rejected(self):
  p=self.run_to(1);p._stepping=True
  with self.assertRaisesRegex(RuntimeError,'completed tick'):cp.capture(p,'test')
if __name__=='__main__':unittest.main(verbosity=2)
