"""Pure archived-byte reconciliation. Does not import window or any machine."""
from pathlib import Path
import json,hashlib,base64,gzip
if not __debug__:raise RuntimeError
d=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
load=lambda f:json.loads((d/f).read_bytes())
v=load('verified.json');seals=load('seals.json')
assert v['anchorChain']==H((d/'seals.json').read_bytes())
assert v['code']['driver']==H((d/'window.py').read_bytes())
assert v['code']['protocol']==H((d/'PROTOCOL.md').read_bytes())
assert v['code']['runner']==H((d/'../../D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE/natural_runner.py').read_bytes())
assert len(seals)==5
cuts=[48,272,1904,3585,4352];prior='0'*64;digest=hashlib.sha256()
i=0;records=[]
with gzip.open(d/'../long/verified.jsonl.gz') as rows:
 for end,x in zip(cuts,seals,strict=True):
  s=x['seal'];t=s['state']['token']
  assert s['prev']==prior and x['anchor']==H(J(s)) and s['code']==v['code']
  assert s['first']==i+1 and t['u']==end and t['v']==2*end+end//272 and t['a']==end//272*272
  assert s['status']==('FIXTURE_END' if end==4352 else 'PAUSED')
  while i<end:
   b=next(rows);digest.update(b);i+=1
  assert x['prefix']==digest.hexdigest() and H(b)==t['unit']
  raw=json.loads(b);cp=base64.b64decode(raw['state']['image'])
  assert s['state']['image']==H(cp)==raw['state']['digest'] and len(cp)==2079
  if end in (48,3585):
   grant,=[e for e in raw['events'] if e['op']=='GRANT']
   j=1 if end==48 else 2
   assert cp[543+512*j+4]==int(grant['relation'][3])==(91 if end==48 else 53)
   records.append([end,j,cp[543+512*j+4],H(cp)])
  prior=x['anchor']
 assert not rows.read(1)
assert v['rawSHA']==digest.hexdigest() and t==load('../long/result.json')['fixture']
assert records[1][3]==load('../metered/consumption.json')['start']
print(json.dumps(dict(grantSeals=records,bytesChain=digest.hexdigest(),units=i),indent=2))
