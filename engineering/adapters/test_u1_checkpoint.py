import tempfile,unittest
from pathlib import Path
from asm_core.bootstrap import BootstrapPool
from engineering.adapters.u1_checkpoint import capture,restore
def state(p):
 return (p._next_tick,[(u,tuple(n.mem),n.pc,n.ptr,n.reg,n.child,n.live,n.halt,n.fault) for u,n in sorted(p.nodes.items())],list(p.events),list(p.removed),list(p.provenance),list(p.selfwrites_all),p.rng.getstate())
class U1CheckpointTests(unittest.TestCase):
 def test_restore_exact_full_state_and_continue(self):
  tape="乙丙丁甲"*80;seed="0"*48
  a=BootstrapPool(seed,budget=len(tape),ttl=20,input_tape=tape)
  for t in range(35):a.step(t)
  cp=capture(a,run_id="u1-test")
  b=restore(state=seed,tape=tape,checkpoint=cp,ttl=20)
  self.assertEqual(state(a),state(b))
  for t in range(35,len(tape)):
   a.step(t);b.step(t);self.assertEqual(state(a),state(b))
 def test_tamper_rejected(self):
  a=BootstrapPool("0"*48,budget=8,ttl=20,input_tape="乙丙丁甲"*2)
  a.step(0);cp=capture(a,run_id="tamper");cp["payload"]["profile"]="L567"
  with self.assertRaises(ValueError):restore(state="0"*48,tape="乙丙丁甲"*2,checkpoint=cp,ttl=20)
if __name__=="__main__":unittest.main()
