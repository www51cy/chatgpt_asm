#!/usr/bin/env python3
import json, subprocess, sys, unittest
from pathlib import Path
ART=Path(__file__).resolve().parent
class T(unittest.TestCase):
 def test_verify_script(self):
  p=subprocess.run([sys.executable,'-I',str(ART/'verify_assets_and_kernel.py')],capture_output=True,text=True)
  self.assertEqual(p.returncode,0,p.stderr)
  r=json.loads((ART/'asset_synthesis_result.json').read_text())
  self.assertEqual(r['status'],'M1R_ASSET_SYNTHESIS_AND_REFERENCE_KERNEL_VERIFIED')
  self.assertEqual(r['assets']['section163_evidence_csv']['address_diff'],91)
  self.assertEqual(r['assets']['section171_lineage_csv']['total_advances'],674)
  self.assertTrue(all(v['ok'] for v in r['m1r_kernel_checks'].values()))
if __name__=='__main__': unittest.main()
