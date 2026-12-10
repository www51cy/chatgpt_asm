"""Offline verification of crossed birth content, no machine steps."""
import gzip,hashlib,json,copy
from pathlib import Path
p=Path(__file__).resolve().parent;d=p/'run94';H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
for l in (d/'SHA256SUMS').read_text().splitlines():
 h,f=l.split();assert H(d/f)==h,f
id=json.loads((d/'identity.json').read_text());assert id['protocol']==H(p/'protocol94.json') and id['runner']==H(p/'run94.py')
assert (p/'preflight_failed/attempts.jsonl').stat().st_size==0
s=json.loads((d/'summary.json').read_text());arms=['90-90','90-93','93-90','93-93'];n=0
with (d/'attempts.jsonl').open() as f:
 for a,lo,hi in [('90-prefix',0,2245),('93-prefix',0,2245)]+[(a,2246,20180) for a in arms]:
  for t in range(lo,hi+1):
   n+=1;assert json.loads(next(f))==dict(event='attempt',arm=a,tick=t,n=n);assert json.loads(next(f))==dict(event='done',arm=a,tick=t,n=n)
 assert json.loads(next(f))==dict(event='end',issued=n,done=n) and not f.read()
assert n==s['done']==s['issued']==76232
C={b:json.loads((d/(b+'-birth.json')).read_text())['payload'] for b in ('90','93')}
def node(cp,u):return next(dict(v['items']) for v in cp['nodes'] if dict(v['items'])['uid']==u)
content={b:node(c,1)['mem']['items'][:48] for b,c in C.items()};assert [i for i,(a,b) in enumerate(zip(content['90'],content['93'])) if a!=b]==[13,17,23,25,27,29,30,33,36,40]
S={};E={};out={}
for a in arms:
 bg,donor=a.split('-');cp=json.loads((d/a/'start.json').read_text())['payload'];expected=copy.deepcopy(C[bg]);expected['run_id']=cp['run_id'];node(expected,1)['mem']['items'][:48]=content[donor];assert expected==cp
 S[a]=dict(json.loads(l) for l in gzip.open(d/a/'states.jsonl.gz','rt'));E[a]=e=json.load(gzip.open(d/a/'events.json.gz'));assert list(S[a])==list(range(2246,20181))
 x=[x for x in e['copy_checks'] if x['writer']==1 and x['actual_read'] and x['recipient']!=1];b=[x for x in e['events'] if x[0]=='BIRTH'];r=s['arms'][a]
 assert r['births']==[v[:5] for v in b] and r['uid1_actual']==len(x) and r['uid1_addresses']==len({v['ptr'] for v in x}) and r['uid1_token_consumes']==sum(v['kind']=='consume' and v['pair'][0]==1 for v in e['address_events'])
 assert r['uid1_blocks']==sum(v['uid']==1 for v in e['blocks'])
 if bg==donor:
  old=p.parent/({'90':'address_composition','93':'dual_consumer'}[bg])/'original';oldrows=dict(json.loads(l) for l in gzip.open(old/'states.jsonl.gz','rt'));oldlogs=json.load(gzip.open(old/'events.json.gz'));pool=dict(C[bg]['pool_state']['items']);assert all(v==oldrows[t] for t,v in S[a].items())
  for k,v in e.items():offset=len(pool[k]['items']);assert v==oldlogs[k][offset:offset+len(v)],k
 out[a]=dict(first_verified=x[0],first_gate=next(v for v in e['generic_writes'] if v['uid']==1),births=r['births'],uid1_actual=len(x),uid1_addresses=r['uid1_addresses'],uid1_blocks=r['uid1_blocks'],uid1_token_consumes=r['uid1_token_consumes'],dual_nonzero=sum(v['old']!=v['new'] for v in e.get('dual_events',[])))
assert S['90-93']==S['93-93'];assert all(E['90-93'][k]==E['93-93'][k] for k in E['90-93'])
assert [x for x in E['90-90']['events'] if x[0]=='BIRTH']==[x for x in E['93-90']['events'] if x[0]=='BIRTH']
def row(u,t,a):return next((v for v in S[a][t] if v[0]==u),None)
diff={str(u):sum(row(u,t,'90-90')!=row(u,t,'93-90') for t in S['90-90']) for u in (0,1,2,3)};assert diff=={'0':0,'1':0,'2':17380,'3':0}
print(json.dumps(dict(steps=n,arms=out,successful_donor_node_diff=diff,failed_donor_rows_equal=17935,failed_donor_common_ledgers_equal=21,raw_hashes_verified=True,offline_steps=0),sort_keys=True,separators=(',',':')))
