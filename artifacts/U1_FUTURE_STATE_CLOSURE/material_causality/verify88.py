"""Offline verify raw outputs and factorial outcomes; no machine steps."""
import gzip,hashlib,json,collections
from pathlib import Path
p=Path(__file__).resolve().parent; d=p/'run88'; old=p.parent/'material_composition/original'
H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
for root in (d,old):
 for l in (root/'SHA256SUMS').read_text().splitlines():
  h,f=l.split(maxsplit=1);assert H(root/f)==h,f
s=json.loads((d/'summary88.json').read_text());count=0
with (d/'attempts.jsonl').open() as f:
 for a,lo,hi in [('prefix',16385,58185)]+[(a,58186,68487) for a in ('11','00','01','10')]:
  for t in range(lo,hi+1):
   count+=1;assert json.loads(next(f))==dict(event='attempt',arm=a,tick=t,n=count);assert json.loads(next(f))==dict(event='done',arm=a,tick=t,n=count)
 assert json.loads(next(f))==dict(event='end',issued=count,done=count);assert not f.read()
assert count==83009==s['done']==s['issued']
oldcp=json.loads((old/'end.json').read_text());newcp=json.loads((d/'11/end.json').read_text());newcp['payload']['run_id']=oldcp['payload']['run_id'];assert newcp['payload']==oldcp['payload']
with gzip.open(old/'states.jsonl.gz','rt') as f,gzip.open(d/'11/states.jsonl.gz','rt') as g:
 for _ in range(58186):next(f)
 assert all(json.loads(l)==json.loads(r) for l,r in zip(f,g))
arms={}
for a in ('00','01','10','11'):
 e=json.load(gzip.open(d/a/'events.json.gz'));r=s['arms'][a];births=[x for x in e['events'] if x[0]=='BIRTH'];assert births==r['births'];assert len(births)==2
 c=[x for x in e['copy_checks'] if x['writer']==4 and x['recipient']!=4 and x['actual_read']];assert len(c)==r['uid4_checks']
 q=[x for x in e['blocks'] if x['uid']==4];assert len(q)==r['uid4_blocks']
 assert len({x['ptr'] for x in c})==44
 with gzip.open(d/a/'states.jsonl.gz','rt') as f:
  n=0
  for i,l in enumerate(f,58186):
   t,rows=json.loads(l);assert t==i and len(rows)<=3;n+=1
  assert n==10302
 arms[a]=dict(birth_ticks=[x[1] for x in births],birth_programs=[x[5] for x in births],uid4_checks=len(c),uid4_blocks=len(q),uid4_addresses=44,composition=len(e['composition_events']),terminal=r['terminal'])
for j in range(2):assert len({tuple(x['birth_programs'][j]) for x in arms.values()})==4
metrics={k:{a:(v['birth_ticks'][int(k[-1])]-58185 if k.startswith('birth') else v[k]) for a,v in arms.items()} for k in ('birth0','birth1','uid4_checks','uid4_blocks','composition')}
interaction={k:v['11']-v['10']-v['01']+v['00'] for k,v in metrics.items()}
print(json.dumps(dict(steps=count,prefix=41801,factual_terminal_payload_equal=True,arms=arms,interaction=interaction,raw_hashes_verified=True,offline_machine_steps=0),sort_keys=True,separators=(',',':')))
