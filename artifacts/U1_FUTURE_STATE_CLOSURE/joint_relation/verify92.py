"""Offline matched-state and factorial result verification; zero machine steps."""
import gzip,hashlib,json,copy
from pathlib import Path
p=Path(__file__).resolve().parent;d=p/'run92';old=p.parent/'address_composition/original';H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
for base in (d,old):
 for l in (base/'SHA256SUMS').read_text().splitlines():
  h,f=l.split(maxsplit=1);assert H(base/f)==h,f
j=json.loads((p/'protocol92.json').read_text());i=json.loads((d/'identity.json').read_text());assert H(p/'protocol92.json')==i['protocol_sha256'] and H(p/'run92.py')==i['runner_sha256']
assert H(p.parent/'address_causality/run91/pre.json')==i['predecessor_sha256']
count=0
with (d/'attempts.jsonl').open() as f:
 for a,lo,hi in [('prefix',11605,12476)]+[(a,12477,20180) for a in j['arms']]:
  for t in range(lo,hi+1):
   count+=1;assert json.loads(next(f))==['attempt',a,t,count];assert json.loads(next(f))==['done',a,t,count]
 assert json.loads(next(f))==['end',count,count] and not f.read()
assert count==j['max_steps']==31688
pre=json.loads((d/'pre.json').read_text())['payload'];arms={};rows={};ends={}
sealed=dict(json.loads(l) for l in gzip.open(old/'states.jsonl.gz','rt'));oe=json.load(gzip.open(old/'events.json.gz'))
assert all(n==sealed[t] for t,n in (json.loads(l) for l in gzip.open(d/'prefix.jsonl.gz','rt')))
key={'__asm_type__':'tuple','items':[1,3]}
for a in j['arms']:
 start=json.loads((d/a/'start.json').read_text())['payload'];expected=copy.deepcopy(pre);expected['run_id']=start['run_id'];ps=dict(expected['pool_state']['items'])
 if a[0]=='0':next(v for k,v in ps['leases']['items'] if k==key)['items'].remove(80)
 if a[1]=='0':ps['address_token']['items']=[x for x in ps['address_token']['items'] if x[0]!=key]
 assert start==expected
 r=rows[a]=dict(json.loads(l) for l in gzip.open(d/a/'states.jsonl.gz','rt'));assert list(r)==list(range(12477,20181)) and all(len(n)<=3 for n in r.values())
 e=json.load(gzip.open(d/a/'events.json.gz'));ep=ends[a]=json.loads((d/a/'end.json').read_text())['payload'];assert ep['last_completed_tick']==20180
 if a=='11':
  assert all(n==sealed[t] for t,n in r.items())
  ps=dict(pre['pool_state']['items']);es=dict(ep['pool_state']['items'])
  for k,v in e.items():
   assert len(es[k]['items'])==len(ps[k]['items'])+len(v)
   assert v==oe[k][len(ps[k]['items']):len(es[k]['items'])],k
 def n(t,u):return next(n for n in r[t] if n[0]==u)
 block=[x for x in e['blocks'] if x['tick']==12477 and x['uid']==1];gate=[x for x in e['generic_writes'] if x['tick']==12477 and x['uid']==1]
 assert bool(block)==(a[0]=='1') and bool(gate)==(a[0]=='0')
 if gate:assert (gate[0]['address'],gate[0]['old'],gate[0]['new'])==(80,2,1)
 ptr=n(12477,1)[7];assert ptr==(51 if a[1]=='1' else 56)
 assert n(12477,1)[3][80]==(2 if a[0]=='1' else 1)
 halt=n(12478,1)[10];assert halt==(a[0]=='0')
 instr=[x for x in e['flow_events']+e['trace'] if x['uid']==1 and x['tick']==12478];assert len(instr)==1 and instr[0]['op']==(8 if a[0]=='1' else 5)
 c=[x for x in e['copy_checks'] if x['writer']==1 and x['recipient']==3 and x['actual_read']];birth=[x for x in e['events'] if x[0]=='BIRTH']
 assert len(c)==(314 if a[0]=='1' else 0) and bool(birth)==(a[0]=='1')
 arms[a]=dict(ptr=ptr,gate_block=bool(block),next_op=instr[0]['op'],halt=halt,actual_checks=len(c),addresses=len({x['ptr'] for x in c}),births=birth,child_fill=sum(v is not None for v in n(20180,3)[3]),total_blocks=len(e['blocks']))
assert arms['11']['births']==arms['10']['births'];assert rows['11'][20180]==rows['10'][20180]
pairs={}
for a,b in [('11','10'),('01','00')]:
 diff=[t for t in rows[a] if rows[a][t]!=rows[b][t]];pairs[a+'_'+b]=dict(count=len(diff),first=diff[0],last=diff[-1],end_equal=rows[a][20180]==rows[b][20180])
x,y=ends['11'],ends['10'];outer=[k for k in x if x[k]!=y[k]];xx,yy=dict(x['pool_state']['items']),dict(y['pool_state']['items']);different=[k for k in xx if xx[k]!=yy[k]]
print(json.dumps(dict(steps=count,arms=arms,pairs=pairs,end_payload_difference=outer,end_pool_difference=different,start_only_declared_edits=True,factual_nodes_and_ledger_slices=True,offline_steps=0),sort_keys=True,separators=(',',':')))
