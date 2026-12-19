"""Offline check of crossed addresses; no machine steps."""
import gzip,hashlib,json,itertools
from pathlib import Path
p=Path(__file__).resolve().parent;d=p/'run89';old=p.parent/'material_causality/run88'
H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
for l in (d/'SHA256SUMS').read_text().splitlines():
 h,f=l.split(maxsplit=1);assert H(d/f)==h,f
identity=json.loads((d/'identity.json').read_text())
for f,h in identity['dependencies'].items():assert H(old/f)==h,f
assert H(p/'protocol89.json')==identity['protocol_sha256'] and H(p/'run89.py')==identity['runner_sha256']
s=json.loads((d/'summary89.json').read_text());n=0
with (d/'attempts.jsonl').open() as f:
 for bg in ('00','11'):
  for a,lo,hi in [(bg+'-prefix',58186,58202),(bg+'-30',58203,58319),(bg+'-83',58203,58319)]:
   for t in range(lo,hi+1):
    n+=1;assert json.loads(next(f))==dict(event='attempt',arm=a,tick=t,n=n);assert json.loads(next(f))==dict(event='done',arm=a,tick=t,n=n)
 assert json.loads(next(f))==dict(event='end',issued=n,done=n) and not f.read()
assert n==s['issued']==s['done']==502
out={}
for bg in ('00','11'):
 native={'00':83,'11':30}[bg];expected=dict(json.loads(l) for l in gzip.open(old/bg/'states.jsonl.gz','rt'));oldlog=json.load(gzip.open(old/bg/'events.json.gz'))
 for ptr in (30,83):
  a=bg+'-'+str(ptr);e=json.load(gzip.open(d/a/'events.json.gz'));r=s['arms'][a];rows=dict(json.loads(l) for l in gzip.open(d/a/'states.jsonl.gz','rt'))
  assert list(rows)==list(range(58203,58320)) and all(len(v)<=3 for v in rows.values())
  if native==ptr:
   assert all(v==expected[t] for t,v in rows.items())
   for k,v in e.items():assert v==[x for x in oldlog[k] if 58202<(x['tick'] if isinstance(x,dict) else x[1] if isinstance(x[0],str) else x[0])<=58319],k
  def node(t,u):return next(x for x in rows[t] if x[0]==u)
  read=next(x for x in e['trace'] if x['uid']==4 and x['tick']==58204);write=next(x for x in e['trace'] if x['uid']==4 and x['tick']==58208)
  assert (read['op'],read['ptr'],write['op'],write['arg']%2,write['ptr'],write['child'])==(1,ptr,2,0,ptr,5)
  value=node(58204,4)[8];assert node(58208,5)[3][ptr]==value==write['reg']
  c=[x for x in e['copy_checks'] if x['writer']==4 and x['recipient']==5 and x['actual_read']];b=[x for x in e['blocks'] if x['uid']==4]
  assert c==r['checks'] and b==r['blocks']
  at=[x for x in c if x['tick']==58208];assert bool(at)==(ptr==83)
  if at:assert at[0]['source']['tick']==58204 and at[0]['source']['value']==value and at[0]['ptr']==ptr
  sample=next(x for x in r['samples'] if x['tick']==58208);assert sample['active']==([4,5] if ptr==83 else None) and sample['child_cell']==value
  out[a]=dict(read_value=value,write_address=ptr,validation_at_58208=bool(at),first_validation=c[0]['tick'],checks=len(c),blocks=len(b),lease_end=len(r['samples'][-1]['lease']),active_at_58208=sample['active'],native_match=native==ptr,ledgers=len(e))
assert [out[a]['checks'] for a in ('00-30','00-83','11-30','11-83')]==[4,5,8,9]
assert [out[a]['blocks'] for a in ('00-30','00-83','11-30','11-83')]==[0,0,1,1]
assert out['00-83']['read_value']==out['11-83']['read_value']==1
print(json.dumps(dict(steps=n,arms=out,raw_hashes_verified=True,offline_machine_steps=0),sort_keys=True,separators=(',',':')))
