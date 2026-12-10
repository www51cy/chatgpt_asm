import hashlib as H, gzip,json,sys
from pathlib import Path
p=Path('artifacts/U1_FUTURE_STATE_CLOSURE'); a=p/'u1_evo/runs75_A_replication'; b=p/'result_relay/runs68/base_u1'; P=json.loads((p/'u1_evo/natural75.json').read_text())
for line in (a/'SHA256SUMS').read_text().splitlines():
 h,f=line.split(); assert H.sha256((a/f).read_bytes()).hexdigest()==h
for f,k in [('base_u1_events.json.gz','events_hash'),('base_u1_states.jsonl.gz','states_hash')]: assert H.sha256(gzip.open(b/f).read()).hexdigest()==P['baseline'][k]
for rel,h in P['source_sha256'].items(): assert H.sha256(Path(rel).read_bytes()).hexdigest()==h
mf=Path('bases/U1/G14J_mirror.sha256'); assert H.sha256(mf.read_bytes()).hexdigest()==P['frozen_manifest_sha256']
for line in mf.read_text().splitlines():
 h,f=line.split();assert H.sha256((mf.parent/'G14J'/f).read_bytes()).hexdigest()==h
sys.path.insert(0,'bases/U1/G14J/source');sys.path.insert(0,'.')
from asm_core.state import candidate_step,reference_step,flat,unpack
from engineering.candidates.evo_collision import collision_update
T=Path(P['input']['path']).read_text();assert H.sha256(T.encode()).hexdigest()==P['input']['sha256']
E=json.load(gzip.open(a/'events.json.gz')); R=E['collision_events']; wanted={t+i for e in R for t in [e['tick']] for i in [-1,0,1]}; rows={}
for line in gzip.open(a/'states.jsonl.gz','rt'):
 t,ns=json.loads(line)
 if t in wanted:rows[t]={n[0]:n for n in ns}
def step(x,ch):
 y=flat(candidate_step(unpack(x),ch)); assert y==flat(reference_step(unpack(x),ch));return y
def gate(x):
 d=H.sha256(bytes(x)).digest();return [int.from_bytes(d[:8],'big')%27==0,int.from_bytes(d[8:16],'big')%92,int.from_bytes(d[16:24],'big')%3]
def donors(x):
 return [None if not x[42+i] or x[45+i]==2 else (i+(-1 if (x[42+i]==1)==(x[45+i]==0) else 1))%3 for i in range(3)]
def hd(a,b):return sum(x!=y for x,y in zip(a,b))
result=[]
for e in R:
 t,u=e['tick'],e['uid']; prev=rows[t-1][u]; z=step(prev[3][:48],T[t]); assert gate(z)==[True,e['rejected_address'],e['rejected_new']]; assert prev[3][e['rejected_address']]==e['rejected_old'];j,v=collision_update(z,e['rejected_old'],e['rejected_new']);assert [j,v]==[e['address'],e['new']];assert z[j]==e['old'];x=list(z);x[j]=v
 actual=rows[t][u][3][:48];assert list(x)==actual
 n0=step(z,T[t+1]);n1=step(x,T[t+1]);g0,g1=gate(n0),gate(n1)
 # Fixed three actual rejected proposals only. No address search, no full machine step.
 result.append(dict(tick=t,uid=u,reconstructed_gate=gate(z),collision_address=j,post_collision_matches=True,next_content_hamming=hd(n0,n1),next_donors_no_redirect=donors(n0),next_donors_redirect=donors(n1),next_diff_addresses=[i for i in range(48) if n0[i]!=n1[i]],next_gate_no_redirect=g0,next_gate_redirect=g1,next_gate_effective_equal=(not g0[0] and not g1[0]) or g0==g1,next_end_content_hamming=hd(n1,rows[t+1][u][3][:48]),next_actual_gate_records=[q for q in E['generic_writes']+E['blocks'] if q['tick']==t+1 and q['uid']==u]))
print(json.dumps(dict(input_commit='cb12158debc3aea57fbe69661c12c978563bf9fb',scope='three actual collisions, fixed next input, pure content law and gate projection, no machine step',hashes='119 frozen + 9 outputs + 2 baseline + 3 source + tape',results=result),indent=2))
