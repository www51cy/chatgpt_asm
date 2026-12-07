import tempfile,unittest
from pathlib import Path
from engineering.adapters.u1_g14j import run
class U1AdapterTests(unittest.TestCase):
 def test_small_real_run_and_exports(self):
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/"run"
   r=run(state="0"*48,tape="乙丙丁甲"*3,out=out,capacity=3,ttl=20)
   self.assertEqual(r["profile"],"U1/G14-J/historical-bootstrap-path-b")
   self.assertEqual(r["next_tick"],12)
   for name in ("memory.csv","execution.csv","input.csv","events.csv","result.json","manifest.json"):self.assertTrue((out/name).is_file())
 def test_rejects_bad_state(self):
  with tempfile.TemporaryDirectory() as d:
   with self.assertRaises(ValueError):run(state="0"*47,tape="甲",out=Path(d)/"bad")
if __name__=="__main__":unittest.main()
