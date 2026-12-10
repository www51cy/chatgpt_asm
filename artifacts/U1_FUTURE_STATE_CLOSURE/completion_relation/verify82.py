"""Offline verification of §82 and its sealed comparator, zero machine steps."""
import gzip,json,hashlib,itertools
from pathlib import Path
p=Path(__file__).resolve().parent;a=p/'candidate';b=p.parent/'organization_expression/candidate'
H=lambda x:hashlib.sha256(x).hexdigest()
R=[];E=[];S=[]
for d in (a,b):
 for l in (d/'SHA256SUMS').read_text().splitlines():
  h,f=l.split();assert H((d/f).read_bytes())==h,f
 r=json.loads((d/'result.json').read_text());R.append(r)
 for name,key in [('states.jsonl.gz','states_hash'),('events.json.gz','events_hash')]:assert H(gzip.open(d/name).read())==r[key]
 S.append([json.loads(l) for l in gzip.open(d/'states.jsonl.gz','rt')]);E.append(json.load(gzip.open(d/'events.json.gz')))
 assert len(S[-1])==r['done']==r['issued'] and all(i==t and len(n)<=3 for i,(t,n) in enumerate(S[-1]))
 with (d/'attempts.jsonl').open() as f:
  for t in range(r['done']):
   assert json.loads(next(f))==dict(event='attempt',tick=t,n=t+1)
   assert json.loads(next(f))==dict(event='done',tick=t,n=t+1)
  assert json.loads(next(f))==dict(event='arm_end',status=r['status'],issued=r['issued'],done=r['done']);assert not f.read()
A,B=E; X,Y=S; common=min(len(X),len(Y));diff=[t for t in range(common) if X[t]!=Y[t]]
assert R[0]['births'][0]==R[1]['births'][0]
def node(rows,t,u):return next(n for n in rows[t][1] if n[0]==u)
first=diff[0]; u=A['completion_relation_events'][0]['child']; assert first==A['completion_relation_events'][0]['tick']
n,m=node(X,first,u),node(Y,first,u);assert [i for i,(v,w) in enumerate(zip(n,m)) if v!=w]==[7]
assert [n for n in X[first][1] if n[0]!=u]==[n for n in Y[first][1] if n[0]!=u]
witness=[]
for e in A['completion_relation_events']:
 t=e['tick'];u=e['child'];parent=e['uid'];old=node(X,t-1,u);new=node(X,t,u)
 assert old[3].count(None)==1 and new[3].count(None)==0 and not new[5]
 assert e['addresses']==list(range(48,92)) and e['ptr']==48+e['selector']%44
 birth=next(x for x in R[0]['births'] if x[3]==u);bt=birth[1]
 assert all(node(X,i,u)[7]==e['ptr'] for i in range(t,bt+1))
 read=next(x for x in A['trace'] if x['uid']==u);assert read['tick']==bt+1 and read['op']==1 and read['ptr']==e['ptr']
 post=node(X,read['tick'],u);assert post[8]==post[3][e['ptr']]
 writes=[x for x in A['copy_checks'] if x['writer']==u and x['actual_read']]; final=[x for x in A['copy_checks'] if x['tick']==t and x['recipient']==u and x['actual_read']];assert len(final)==1
 witness.append(dict(activation=e,birth=birth[:5],first_read=read,post_reg=post[8],final_write=final[0],first_validated_write=writes[0] if writes else None,validated_writer_checks=len(writes)))
firstbirth=R[0]['births'][0][1];assert node(X,firstbirth,1)[3]==node(Y,firstbirth,1)[3]
base_read=next(x for x in B['trace'] if x['uid']==1);assert base_read['tick']==firstbirth+1
base_post=node(Y,base_read['tick'],1)
f=json.loads((p/'fixture82.json').read_text());assert f['isa_slots']==24 and f['candidate']['child_reg']==1 and f['control']['child_reg']==f['removal']['child_reg']==0
out=dict(raw_hashes_verified=True,common=common,equal_rows=common-len(diff),first_diff=first,first_birth_material_equal=True,base_first_read=base_read,base_first_read_reg=base_post[8],witness=witness,arms=[dict(done=r['done'],status=r['status'],births=[x[:5] for x in r['births']],common_checks=sum(x['tick']<common for x in e['copy_checks']),common_actual_reads=sum(x['tick']<common and x['actual_read'] for x in e['copy_checks']),common_blocks=sum(x['tick']<common for x in e['blocks'])) for r,e in zip(R,E)],fixture_slots=24,machine_steps=0)
print(json.dumps(out,sort_keys=True,separators=(',',':')))
