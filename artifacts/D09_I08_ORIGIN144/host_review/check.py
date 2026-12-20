import hashlib,gzip,json,subprocess,sys
from pathlib import Path
if not __debug__:raise RuntimeError
d=Path(__file__).resolve().parent
assert subprocess.check_output([sys.executable,'-B',d/'review.py'])==(d/'review.json').read_bytes()
for n in [68,272]:
 r=json.loads((d/f'local{n}.json').read_bytes())
 with gzip.open(d.parent/'long/verified.jsonl.gz') as f:
  for i in range(n):last=f.readline()
 assert r['head']['unit']==hashlib.sha256(last).hexdigest()
 assert r['checkpoint']==json.loads(last)['state']['digest']
 assert r['head']['a']==n//272*272 and r['head']['u']==n and r['naturalUnits']==0
 assert r['head']['v']==2*n+n//272 and len(r['perUnit'])==n
 for i,s in enumerate(r['perUnit'],1):
  assert s['unit']==i and sum(s.values())-i==2*s['elapsedNs']
 for key,t in r['seconds'].items():
  assert sum(row.get(key,0) for row in r['perUnit'])/1e9==t
 print(n,'verified')
