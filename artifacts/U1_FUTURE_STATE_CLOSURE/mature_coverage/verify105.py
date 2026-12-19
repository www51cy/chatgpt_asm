"""Offline checks of §105 raw outputs and direct §90 comparison; zero new steps."""
import collections,csv,gzip,hashlib,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[2]
for x in (ROOT,ROOT/'bases/U1/G14J/source',ROOT/'engineering/interfaces'):sys.path.insert(0,str(x))
from engineering.candidates.u1_mature_coverage import MatureCoveragePool
from engineering.candidates.u1_verified_coverage_cursor import next_empty
from checkpoint import read_checkpoint,restore_checkpoint,capture_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix
H=lambda b:hashlib.sha256(b).hexdigest()
J=json.loads((P/'protocol105.json').read_text()); spec=J['inputs']['original'];tape=(ROOT/spec['path']).read_text();assert H(tape.encode())==spec['sha256']
for f,h in J['source_sha256'].items():assert H((ROOT/f).read_bytes())==h,f
mf=ROOT/'bases/U1/G14J_mirror.sha256';assert H(mf.read_bytes())==J['frozen_manifest_sha256']
for l in mf.read_text().splitlines():
 h,f=l.split(maxsplit=1);assert H((ROOT/'bases/U1/G14J'/f.strip()).read_bytes())==h,f
R=[];E=[];S=[]
for d in (P/'original',P.parent/'address_composition/original'):
 for l in (d/'SHA256SUMS').read_text().splitlines():
  h,f=l.split();assert H((d/f).read_bytes())==h,f
 r=json.loads((d/'result.json').read_text());R.append(r);assert r['done']==r['issued'] and r['failure'] is None
 assert json.loads((d/'identity.json').read_text())['input_sha']==spec['sha256']
 for f,k in [('states.jsonl.gz','states_hash'),('events.json.gz','events_hash')]:assert H(gzip.open(d/f).read())==r[k]
 E.append(json.load(gzip.open(d/'events.json.gz')));S.append([json.loads(l) for l in gzip.open(d/'states.jsonl.gz','rt')]);assert len(S[-1])==r['done']
 with (d/'attempts.jsonl').open() as f:
  for t in range(r['done']):
   assert json.loads(next(f))==dict(event='attempt',tick=t,n=t+1);assert json.loads(next(f))==dict(event='done',tick=t,n=t+1)
   assert S[-1][t][0]==t and len(S[-1][t][1])<=3
  assert json.loads(next(f))==dict(event='arm_end',status=r['status'],issued=r['issued'],done=r['done']) and not f.read()
A,B=E;X,Y=S;r=R[0];common=min(map(len,S));first=next(t for t in range(common) if X[t]!=Y[t]);assert r['done']==66246 and r['status']=='NO_LIVE'
def node(t,u):return next(n for n in X[t][1] if n[0]==u)
def holes(n):return [i for i,v in enumerate(n[3]) if v is None]
def fills(n):return [sum(x is not None for x in n[3][:48]),sum(x is not None for x in n[3][48:])]
checks={(e['tick'],e['writer'],e['recipient'],e['ptr']):e for e in A['copy_checks'] if e['actual_read'] and e['writer']!=e['recipient']}
caps={(e['tick'],tuple(e['pair'])):e for e in A['address_events'] if e['kind']=='capture'}
active=set();stats={};aligned=[]
for e in A['coverage_events']:
 t=e['tick'];k=tuple(e['pair']);u,c=k;kind=e['kind']
 if kind=='activate':
  p=e['address'];cap=caps[t,k];v=checks[t,u,c,p]['source']['value'];old=cap['replaced'];assert old[1]==p and old[0]<t and (old[0],u,c,p) in checks and node(t-1,c)[3][p]==v
  assert k not in active;active.add(k);stats[k]=dict(pair=k,activate=t,start_fills=fills(node(t,c)),advances=0,targets=set(),next_verified_target=0,next_verified_other=0,no_next_verified=0,same_tick_rule_carries=0)
 elif kind=='release':
  assert k in active;active.remove(k);stats[k].update(release=t,end_fills=fills(node(t,c)))
 else:
  p,q=e['address'],e['target'];assert k in active and p>=48 and (t,u,c,p) in checks
  n,m=node(t,u),node(t,c);assert n[7]==q and m[3][q] is None and next_empty(m[3],p,n[3][45+p%3])==q
  nxt=next((x for x in checks.values() if (x['writer'],x['recipient'])==k and x['tick']>t),None)
  s=stats[k];s['advances']+=1;s['targets'].add(q);s['same_tick_rule_carries']+=sum(x[0]==t and tuple(x[1])==k for x in A['rule_carries']);s['next_verified_target' if nxt and nxt['ptr']==q else 'next_verified_other' if nxt else 'no_next_verified']+=1
  aligned.append([t,u,c,p,q,checks[t,u,c,p]['source']['tick'],m[3][p],*fills(m),nxt['tick'] if nxt else '',nxt['ptr'] if nxt else ''])
assert not active and node(357,0)[7]==0 and fills(node(357,1))==[1,0]
for k,s in stats.items():s['targets']=len(s['targets']);s['births']=[b[1] for b in r['births'] if tuple(b[2:4])==k]
with (P/'aligned105.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['tick','writer','recipient','verified_address','selected_hole','read_tick','written_value','content_filled','program_filled','next_verified_tick','next_verified_address']);w.writerows(aligned)
mat=[]
for name,t in [('cp_4096',4096),('cp_16384',16384),('end',r['done']-1)]:
 cp=read_checkpoint(P/'original'/f'{name}.json');pool=MatureCoveragePool(J['shared']['seed'],capacity=3,ttl=40000,budget=len(tape),input_law='widened',reference=False,input_tape=tape);restore_checkpoint(pool,cp);rid=cp['payload']['run_id'];assert capture_checkpoint(pool,run_id=rid)==cp
 mem,_=capture_node_tables(pool,run_id=rid,tick=t);uids,rows=memory_rows_to_matrix(mem);assert capture_checkpoint(pool,run_id=rid)==cp
 assert list(uids)==[n[0] for n in X[t][1]] and [list(row) for row in rows]==[n[3] for n in X[t][1]]
 for u,row in zip(uids,rows):mat.append([name,t,u,sum(v is not None for v in row[:48]),sum(v is not None for v in row[48:]),json.dumps([i for i,v in enumerate(row[:48]) if v is None]),json.dumps([i for i in range(48,92) if row[i] is None])])
 del cp,pool
with (P/'matrix105.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['checkpoint','tick','uid','content_filled','program_filled','missing_content','missing_program']);w.writerows(mat)
births=[]
for b in r['births']:
 _,t,u,c,g,program=b;n=node(t,c);assert n[3][48:]==program and not holes(n) and n[5]
 z=[x for x in checks.values() if (x['writer'],x['recipient'])==(u,c) and x['tick']<=t];births.append(dict(event=b[:5],verified=len(z),verified_addresses=len({x['ptr'] for x in z}),program_trit_counts=[program.count(i) for i in range(3)]))
f=json.loads((P/'fixture105.json').read_text());assert f['isa_slots']==195 and f['candidate']['final_missing']==0 and f['control']['repeat_ptr']==53
out=dict(steps=r['done'],status=r['status'],first_diff_vs90=first,baseline90_common_births=sum(b[1]<common for b in R[1]['births']),births=births,actual_checks=sum(x['actual_read'] for x in A['copy_checks']),rule_carries=len(A['rule_carries']),address_counts=dict(collections.Counter(x['kind'] for x in A['address_events'])),coverage=list(stats.values()),advances=len(aligned),matrix_rows=len(mat),checkpoint_roundtrips=3,terminal_fills=[fills(n) for n in r['terminal']],attempt_rows=2*sum(r['done'] for r in R)+2,offline_machine_steps=0)
print(json.dumps(out,sort_keys=True,separators=(',',':')))
