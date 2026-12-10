"""Read-only §106 evidence, direct §105 comparator and UID matrices."""
import csv,collections,gzip,hashlib,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[2]
for x in (ROOT,ROOT/'bases/U1/G14J/source',ROOT/'engineering/interfaces'):sys.path.insert(0,str(x))
from engineering.candidates.u1_read_boundary_coverage import ReadBoundaryCoveragePool
from checkpoint import read_checkpoint,restore_checkpoint,capture_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix
H=lambda b:hashlib.sha256(b).hexdigest()
J=json.loads((P/'protocol106.json').read_text());spec=J['inputs']['original'];tape=(ROOT/spec['path']).read_text();assert H(tape.encode())==spec['sha256']
for f,h in J['source_sha256'].items():assert H((ROOT/f).read_bytes())==h,f
mf=ROOT/'bases/U1/G14J_mirror.sha256';assert H(mf.read_bytes())==J['frozen_manifest_sha256']
for l in mf.read_text().splitlines():
 h,f=l.split(maxsplit=1);assert H((ROOT/'bases/U1/G14J'/f.strip()).read_bytes())==h,f
R=[];E=[];S=[]
for d in (P/'original',P.parent/'mature_coverage/original'):
 for l in (d/'SHA256SUMS').read_text().splitlines():
  h,f=l.split();assert H((d/f).read_bytes())==h,f
 r=json.loads((d/'result.json').read_text());R.append(r);assert r['issued']==r['done'] and r['failure'] is None
 assert json.loads((d/'identity.json').read_text())['input_sha']==spec['sha256']
 for f,k in [('states.jsonl.gz','states_hash'),('events.json.gz','events_hash')]:assert H(gzip.open(d/f).read())==r[k]
 E.append(json.load(gzip.open(d/'events.json.gz')));S.append([json.loads(l) for l in gzip.open(d/'states.jsonl.gz','rt')]);assert len(S[-1])==r['done']
 with (d/'attempts.jsonl').open() as f:
  for t in range(r['done']):
   assert json.loads(next(f))==dict(event='attempt',tick=t,n=t+1);assert json.loads(next(f))==dict(event='done',tick=t,n=t+1)
   assert S[-1][t][0]==t and len(S[-1][t][1])<=3
  assert json.loads(next(f))==dict(event='arm_end',status=r['status'],issued=r['issued'],done=r['done']) and not f.read()
A,B=E;X,Y=S;common=min(map(len,S));first=next(t for t in range(common) if X[t]!=Y[t])
def node(rows,t,u):return next((n for n in rows[t][1] if n[0]==u),None)
def fills(n):return [sum(v is not None for v in n[3][:48]),sum(v is not None for v in n[3][48:])]
checks=[x for x in A['copy_checks'] if x['actual_read']];aligned=[];active=set();periods=[]
for e in A['coverage_events']:
 t=e['tick'];u,c=e['pair'];k=(u,c);kind=e['kind']
 if kind=='activate':
  assert k not in active;active.add(k);periods.append(dict(pair=k,activate=t,start_fills=fills(node(X,t,c))))
 elif kind=='release':
  assert k in active;active.remove(k);periods[-1].update(release=t,end_fills=fills(node(X,t,c)))
 elif kind=='next_priority':
  assert k in active and any(x['uid']==u and x['tick']==t and x['op']==3 for x in A['flow_events'])
 else:
  p,q=e['address'],e['target'];assert k in active and p!=q
  assert node(X,t-1,c)[3][q] is None and node(X,t,c)[3][q] is None
  assert any(x['uid']==u and x['tick']==t and x['op']==1 and x['ptr']==q for x in A['trace'])
  nxt=next((x for x in checks if x['writer']==u and x['recipient']==c and x['tick']>t),None)
  hit=bool(nxt and nxt['ptr']==q);continuity=bool(hit and all(node(X,i,u) is not None and node(X,i,u)[7]==q for i in range(t,nxt['tick']+1)))
  if hit:assert node(X,nxt['tick'],c)[3][q]==nxt['source']['value']
  aligned.append([t,u,c,p,q,nxt['tick'] if nxt else '',nxt['ptr'] if nxt else '',nxt['source']['tick'] if nxt else '',hit,continuity,bool(hit and nxt['source']['tick']==t)])
assert not active
with (P/'aligned106.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['tick','writer','recipient','redundant_address','selected_hole','next_verified_tick','next_verified_address','actual_source_tick','hit','pointer_continuity','redirect_read_is_source']);w.writerows(aligned)
mat=[]
for name,t in [('cp_4096',4096),('cp_16384',16384),('end',R[0]['done']-1)]:
 cp=read_checkpoint(P/'original'/f'{name}.json');pool=ReadBoundaryCoveragePool(J['shared']['seed'],capacity=3,ttl=40000,budget=len(tape),input_law='widened',reference=False,input_tape=tape);restore_checkpoint(pool,cp);rid=cp['payload']['run_id'];assert capture_checkpoint(pool,run_id=rid)==cp
 mem,_=capture_node_tables(pool,run_id=rid,tick=t);uids,rows=memory_rows_to_matrix(mem);assert capture_checkpoint(pool,run_id=rid)==cp
 assert list(uids)==[n[0] for n in X[t][1]] and [list(row) for row in rows]==[n[3] for n in X[t][1]]
 for u,row in zip(uids,rows):mat.append([name,t,u,sum(v is not None for v in row[:48]),sum(v is not None for v in row[48:]),json.dumps([i for i,v in enumerate(row[:48]) if v is None]),json.dumps([i for i in range(48,92) if row[i] is None])])
with (P/'matrix106.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['checkpoint','tick','uid','content_filled','program_filled','missing_content','missing_program']);w.writerows(mat)
metrics=[]
for r,e,rows in zip(R,E,S):
 c=[x for x in e['copy_checks'] if x['tick']<common];births=[]
 for b in r['births']:
  _,t,u,v,g,program=b;n=node(rows,t,v);assert n[3][48:]==program and n[5]
  z=[x for x in c if x['actual_read'] and (x['writer'],x['recipient'])==(u,v) and x['tick']<=t];births.append(dict(event=b[:5],verified=len(z),addresses=len({x['ptr'] for x in z})))
 metrics.append(dict(done=r['done'],status=r['status'],births=births,checks=len(c),actual_reads=sum(x['actual_read'] for x in c),read_source_ptr_mismatch=sum(not x['actual_read'] and bool(x['source']) and x['source']['op']==1 and x['source']['ptr']!=x['ptr'] for x in c),write_ptr_changed_at_tick_end=sum(bool(node(rows,x['tick'],x['uid'])) and node(rows,x['tick'],x['uid'])[7]!=x['ptr'] for x in e['trace'] if x['op']==2 and x['tick']<common),blocks=sum(x['tick']<common for x in e['blocks']),address_events=dict(collections.Counter(x['kind'] for x in e['address_events'] if x['tick']<common)),rule_carries=sum(x[0]<common for x in e['rule_carries']),terminal_fills=[fills(n) for n in r['terminal']]))
f=json.loads((P/'fixture106.json').read_text());assert f['isa_slots']==18 and f['candidate']['first_checks']==[[89,True]]*3 and f['control']['first_checks'][-1]==[90,False]
out=dict(common=common,first_diff=first,arms=metrics,coverage=dict(collections.Counter(x['kind'] for x in A['coverage_events'])),periods=periods,hit=sum(x[8] for x in aligned),continuous=sum(x[9] for x in aligned),direct_source=sum(x[10] for x in aligned),matrix_rows=len(mat),checkpoint_roundtrips=3,attempt_rows=2*sum(r['done'] for r in R)+2,offline_machine_steps=0)
print(json.dumps(out,sort_keys=True,separators=(',',':')))
