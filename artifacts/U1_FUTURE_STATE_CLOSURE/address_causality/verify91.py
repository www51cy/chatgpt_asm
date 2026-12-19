"""Offline verification of stopped factual replay and separately authorized removal."""
import gzip,hashlib,json
from pathlib import Path
p=Path(__file__).resolve().parent; a=p/'run91'; b=p/'remove91'; old=p.parent/'address_composition/original'
H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
for line in (p/'SHA256SUMS').read_text().splitlines():
 h,f=line.split(maxsplit=1);assert H(p/f)==h,f
for line in (old/'SHA256SUMS').read_text().splitlines():
 h,f=line.split();assert H(old/f)==h,f
pre,ret,rem=[json.loads(f.read_text())['payload'] for f in (a/'pre.json',a/'retain/start.json',b/'start.json')]
for x in (pre,ret,rem):x.pop('run_id')
assert pre==ret
r=dict(rem['pool_state']['items']);q=dict(pre['pool_state']['items']);assert q.pop('address_token')['items']==[[{'__asm_type__':'tuple','items':[1,3]},{'__asm_type__':'tuple','items':[11604,73]}]]
assert r.pop('address_token')['items']==[] and q==r
for x in (pre,rem):x.pop('pool_state')
assert pre==rem
for f,arms in [(a/'attempts.jsonl',[('prefix',4097,11604),('retain',11605,20180)]),(b/'attempts.jsonl',[('remove',11605,20180)])]:
 n=0
 with f.open() as z:
  for arm,lo,hi in arms:
   for t in range(lo,hi+1):
    n+=1;assert json.loads(next(z))==['attempt',arm,t,n];assert json.loads(next(z))==['done',arm,t,n]
  if f.parent==b:assert json.loads(next(z))==['end',n,n]
  assert not z.read()
assert 'AssertionError: seal_band' in (a/'failure.log').read_text()
rows=lambda f:dict(json.loads(l) for l in gzip.open(f,'rt'))
x=rows(old/'states.jsonl.gz');y=rows(a/'retain/states.jsonl.gz');z=rows(b/'states.jsonl.gz');prefix=rows(a/'prefix.jsonl.gz')
assert list(prefix)==list(range(4097,11605)) and list(y)==list(z)==list(range(11605,20181))
assert all(x[t]==v for t,v in prefix.items()) and all(x[t]==v for t,v in y.items())
diff=[t for t in y if y[t]!=z[t]]
e=json.load(gzip.open(old/'events.json.gz'));f=json.load(gzip.open(b/'events.json.gz'))
def tick(x):return x['tick'] if isinstance(x,dict) else x[1] if isinstance(x[0],str) else x[0]
e={k:[x for x in v if 11604<tick(x)<=20180] for k,v in e.items() if k!='seal_band'}
def stats(e):
 c=[x for x in e['copy_checks'] if x['actual_read']];a=e['address_events'];return dict(captures=sum(x['kind']=='capture' for x in a),consumes=sum(x['kind']=='consume' for x in a),checks=len(e['copy_checks']),actual_reads=len(c),addresses=len({x['ptr'] for x in c if x['writer']==1 and x['recipient']==3}),blocks=len(e['blocks']),composition_changes=sum(x['new']!=x['old'] for x in e['composition_events']),births=[x for x in e['events'] if x[0]=='BIRTH'],validation11608=[x for x in c if x['tick']==11608])
u,v=stats(e),stats(f);assert u['births']==v['births'] and y[20180]==z[20180]
assert u['validation11608'] and not v['validation11608']
print(json.dumps(dict(steps=24660,prefix=7508,retain=8576,remove=8576,different_rows=len(diff),first=diff[0],last=diff[-1],end_nodes_equal=True,retained=u,removed=v,start_only_token_diff=True,original_stopped='seal_band',offline_steps=0),sort_keys=True,separators=(',',':')))
