"""Offline causal evidence; zero added machine ticks."""
from run113 import *
fresh,cp,rows,sealed,manifest=prepare()
for l in (O/'SHA256SUMS').read_text().splitlines():
    h,f=l.split(maxsplit=1);assert H(O/f)==h,f
ident=json.loads((O/'identity.json').read_text());assert ident==dict(protocol=H(P/'protocol113.json'),runner=H(P/'run113.py'),dependencies=manifest)
n=0
with (O/'attempts.jsonl').open() as f:
    for a in ('control','remove'):
        for t in range(cut+1,end+1):
            n+=1;assert json.loads(next(f))==['attempt',a,t,n] and json.loads(next(f))==['done',a,t,n]
    assert n==4082 and json.loads(next(f))==['end',n,n] and not f.read()
S={};E={};C={};matrix=[];metrics=[]
def node(s,t,u):return next(x for x in s[t] if x[0]==u)
for a in ('control','remove'):
    d=O/a;_,start=arm_start(fresh,cp,a);assert start==read_checkpoint(d/'start.json')
    s=S[a]=dict(map(json.loads,gzip.open(d/'states.jsonl.gz','rt')));assert list(s)==list(range(cut+1,end+1)) and all(len(v)<=3 for v in s.values())
    e=E[a]=json.load(gzip.open(d/'events.json.gz'));ep=read_checkpoint(d/'end.json');q=fresh(ep);assert capture_checkpoint(q,run_id=a+'-end')==ep and ns(q)==s[end];C[a]=ep['payload']
    m,_=capture_node_tables(q,run_id=a,tick=end);ids,mat=memory_rows_to_matrix(m);assert capture_checkpoint(q,run_id=a+'-end')==ep and [list(v) for v in mat]==[x[3] for x in s[end]]
    if a=='control':assert s==rows and e==sealed and len(e)==24
    z=[x for x in e['copy_checks'] if x['actual_read'] and (x['writer'],x['recipient'])==(2,3)];births=[x for x in e['events'] if x[0]=='BIRTH'];alloc=[x for x in e['events'] if x[0]=='ALLOC']
    assert len(births)==len(alloc)==1 and births[0][:5]==['BIRTH',5198,2,3,3] and alloc[0]==['ALLOC',3897,2,3]
    assert node(s,end,3)[3][48:]==births[0][5] and node(s,end,3)[5]
    full=next(t for t in s if any(x[0]==3 and all(v is not None for v in x[3]) for x in s[t]));assert full==4904
    gate=[x for x in e['generic_writes'] if x['uid']==2 and x['tick']==5193 and x['address']==68];assert len(gate)==1 and (gate[0]['old'],gate[0]['new'])==(0,1)
    se=[x for x in e['trace'] if x['uid']==2 and x['tick']==5198];assert len(se)==1 and (se[0]['op'],se[0]['pc'],se[0]['child'])==(4,5,3)
    pc6=[x['tick'] for x in e['trace'] if x['uid']==2 and x['pc']==6 and x['op']==4];assert len(z)==70 and len({x['ptr'] for x in z})==44 and len(e['rule_carries'])==3
    metrics.append(dict(arm=a,alloc=3897,full=full,new_seal=5193,birth=5198,validated=len(z),addresses=44,carries=3,pc6_seals=len(pc6),pc6_first=pc6[0]))
    for t in (3328,3329,5198):
        for x in s[t]:matrix.append([a,t,x[0],x[5],x[6],x[8],x[3][72],sum(v is not None for v in x[3])])
X,Y=S.values();A,B=E.values();diff=[t for t in X if X[t]!=Y[t]];assert diff==list(range(3158,3329))
assert node(X,3328,2)[3][72]==1 and node(Y,3328,2)[3][72]==0 and X[3329]==Y[3329]
w=next(x for x in B['provenance'] if x['tick']==3329 and x['writer']==1 and x['recipient']==2 and x['ptr']==72);assert (w['old'],w['new'],w['changed'])==(0,1,1)
z=next(x for x in B['copy_checks'] if x['tick']==3329 and (x['writer'],x['recipient'],x['ptr'])==(1,2,72));assert z['actual_read'] and z['source']['tick']==3327 and z['source']['value']==1
tr=[x for x in B['trace'] if x['tick']==3329];i=next(i for i,x in enumerate(tr) if (x['uid'],x['op'],x['ptr'])==(1,2,72));j=next(i for i,x in enumerate(tr) if (x['uid'],x['op'],x['pc'])==(2,4,6));assert i<j and tr[j]['child']==-1
assert A['events']==B['events'] and A['copy_checks']==B['copy_checks'] and A['rule_carries']==B['rule_carries']
a,b=C.values();pd=[k for k in a if a[k]!=b[k]];v=dict(a['pool_state']['items']);u=dict(b['pool_state']['items']);sd=sorted(k for k in v if v[k]!=u[k]);assert pd==['pool_state','run_id'] and sd==['faults','generic_writes','provenance','soft_events','trace']
assert (v['faults'],u['faults'])==(595,580)
old=json.load(gzip.open(D/'events.json.gz'));post=[x for x in old['provenance'] if x['writer']==2 and x['recipient']==3 and x['tick']>end];assert len(post)==217 and not any(x['changed'] for x in post)
with (P/'matrix113.csv').open('w',newline='') as f:
    writer=csv.writer(f,lineterminator='\n');writer.writerow(['arm','tick','uid','live','pc','reg','cell72','filled']);writer.writerows(matrix)
print(enc(dict(steps=n,attempt_rows=2*n+1,matched_control_rows=len(X),matched_control_ledgers=len(A),different_node_rows=len(diff),persistent_node_convergence=3329,repair_write=w,repair_check=z,repair_dispatch=tr[j],end_payload_differences=pd,end_pool_differences=sd,fault_counts=[v['faults'],u['faults']],equal_ledgers=sorted(k for k in A if A[k]==B[k]),arms=metrics,matrix_rows=len(matrix),postbirth112_unchanged_writes=len(post),offline_steps=0)))
