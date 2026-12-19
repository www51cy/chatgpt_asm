import unittest
from asm_core.bootstrap import BootstrapPool
from engineering.adapters.u1_checkpoint import capture,restore

def full_state(pool):
    return capture(pool,run_id="identical-full-state")["payload"]

class U1CheckpointTests(unittest.TestCase):
    def test_restore_exact_full_state_and_continue(self):
        tape="乙丙丁甲"*80
        seed="0"*48
        a=BootstrapPool(seed,budget=len(tape),ttl=20,input_tape=tape)
        for t in range(35):
            a.step(t)
        cp=capture(a,run_id="u1-test")
        b=restore(state=seed,tape=tape,checkpoint=cp,ttl=20)
        self.assertEqual(full_state(a),full_state(b))
        for t in range(35,len(tape)):
            a.step(t)
            b.step(t)
            self.assertEqual(full_state(a),full_state(b),f"full checkpoint mismatch at tick {t}")
    def test_tamper_rejected(self):
        tape="乙丙丁甲"*2
        a=BootstrapPool("0"*48,budget=8,ttl=20,input_tape=tape)
        a.step(0)
        cp=capture(a,run_id="tamper")
        cp["payload"]["profile"]="L567"
        with self.assertRaises(ValueError):
            restore(state="0"*48,tape=tape,checkpoint=cp,ttl=20)

if __name__=="__main__":
    unittest.main()
