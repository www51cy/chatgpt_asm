"""Build the single M7-T-F2 approval from the 0dfdd6ef template and verified commits."""
import json, subprocess, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]
TEMPLATE = '0dfdd6ef4787b0068c4c1250a7af7195e4529d66:artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tf/authorization_parameters.json'
raw = subprocess.check_output(['git', '-C', str(REPO), 'show', TEMPLATE])
a = json.loads(raw)
a.pop('a_authorization_commit', None)
a['decision'] = 'A_STABLE_HOST_SLICE132_AFTER_D_READY'
a['failed_attempt_commit'] = '03ba1cb700823a6fe83dfa09ba3cf2a2e97fc119'
a['authorized_host'] = 'd282-run'
a['frozen_commit'] = '237c9ef36e1978da1ef29a8d5bc1b625b1f823bc'
a['stopped_d_commit'] = 'a0fcf339875d1254f4e3312c570c0d7e8c909ab5'
a['d_review_commit'] = 'a0fcf339875d1254f4e3312c570c0d7e8c909ab5'
a['a_authorization_commit'] = '8eb345e25706d78828e3e08f83faa823434befc0'
a['sha256']['slice132.py'] = 'f7b55af712d9a6299cc4132bf71da7ec8e100b42ef038b2e4ece4050b5b8ddf6'
a['sha256']['PROTOCOL.md'] = '6a0ad939ea067e25f3fd75fbd23f1f87139b45d77d4b2f6a4aeef2501c7df465'
out = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parent / 'logs' / 'approval.json')
with open(out, 'xb') as f:
    f.write((json.dumps(a, sort_keys=True, separators=(',', ':')) + '\n').encode())
print(out)
