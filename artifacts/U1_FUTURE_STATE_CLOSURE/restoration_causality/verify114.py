"""Offline verification of actual finite restoration intervention; zero machine steps."""
from run114 import *
fresh,cp,rows,sealed,manifest=prepare()
for l in (O/'SHA256SUMS').read_text().splitlines():
    h,f=l.split(maxsplit=1);assert H(O/f)==h,f
ident=json.loads((O/'identity.json').read_text());assert ident['protocol']==H(P/'protocol114.json') and ident['runner']==H(P/'run114.py') and all(manifest[f]==h for f,h in ident['dependencies'].items())
n=0
with (O/'attempts.jsonl').open() as f:
    for a,l,h in [('prefix',J['start']+1,cut),('control',cut+1,end),('suppress',cut+1,end)]:
        for t in range(l,h+1):
            n+=1;assert json.loads(next(f))==['attempt',a,t,n] and json.loads(next(f))==['done',a,t,n]
    assert n==3911 and json.loads(next(f))==['end',n,n] and not f.read()
common=read_checkpoint(O/'cut.json');q=fresh(common);assert capture_checkpoint(q,run_id='114-cut')==common and ns(q)==rows[cut]
S={};E={};C={};metrics=[];matrix=[]
def node(s,t,u):return next(x for x in s[t] if x[0]==u)
for a in ('control','suppress'):
    d=O/a;s=S[a]=dict(map(json.loads,gzip.open(d/'states.jsonl.gz','rt')));assert list(s)==list(range(cut+1,end+1)) and all(len(v)<=3 for v in s.values())
    e=E[a]=json.load(gzip.open(d/'events.json.gz'));ep=read_checkpoint(d/'end.json');q=fresh(ep);assert capture_checkpoint(q,run_id=a+'-end')==ep and ns(q)==s[end];C[a]=ep['payload']
    m,_=capture_node_tables(q,run_id=a,tick=end);ids,mat=memory_rows_to_matrix(m);assert capture_checkpoint(q,run_id=a+'-end')==ep and [list(v) for v in mat]==[x[3] for x in s[end]]
    if a=='control':assert s=={t:v for t,v in rows.items() if t>cut} and e=={k:v[len(prefix(k,v,sealed,cut)):] for k,v in sealed.items()} and len(e)==24
    rec=list(map(json.loads,(d/'receipts.jsonl').read_text().splitlines()));assert [r['tick'] for r in rec]==targets
    for r in rec:
        t=r['tick'];z=next(x for x in e['copy_checks'] if x['tick']==t and (x['writer'],x['recipient'],x['ptr'])==(1,2,72));w=next(x for x in e['provenance'] if x['tick']==t and (x['writer'],x['recipient'],x['ptr'])==(1,2,72));assert z['actual_read'] and z['source']==r['source'] and (w['old'],w['new'])==(r['old'],1) and r['native']==1 and r['retained']==node(s,t,2)[3][72]==(1 if a=='control' else 0)
        assert r['intervention']==(a=='suppress')
    z=[x for x in e['copy_checks'] if x['actual_read'] and (x['writer'],x['recipient'])==(2,3)];assert len(z)==70 and len({x['ptr'] for x in z})==44 and len(e['rule_carries'])==3
    full=next(t for t in s if any(x[0]==3 and all(v is not None for v in x[3]) for x in s[t]));assert full==4904
    birth=next(x for x in e['events'] if x[0]=='BIRTH');assert birth[:5]==['BIRTH',5198,2,3,3] and node(s,end,3)[3][48:]==birth[5] and node(s,end,3)[5]
    assert [x for x in e['events'] if x[0]=='ALLOC']==[['ALLOC',3897,2,3]]
    assert any(x['uid']==2 and x['tick']==5193 and x['address']==68 and x['old']==0 and x['new']==1 for x in e['generic_writes'])
    assert any(x['uid']==2 and x['tick']==5198 and x['op']==4 and x['pc']==5 for x in e['trace'])
    pc6=[x['tick'] for x in e['trace'] if x['uid']==2 and x['pc']==6 and x['op']==4];assert len(pc6)==(5 if a=='control' else 0)
    metrics.append(dict(arm=a,pc6_seals=len(pc6),alloc=3897,full=full,new_seal=5193,birth=5198,validated=len(z),addresses=44,carries=3))
    for t in (3329,3335,3377,3378,5198):
        for x in s[t]:matrix.append([a,t,x[0],x[5],x[6],x[8],x[3][72],sum(v is not None for v in x[3])])
X,Y=S.values();A,B=E.values();diff=[t for t in X if X[t]!=Y[t]];assert diff==list(range(3329,3378)) and X[end]==Y[end]
for e,old in [(A,1),(B,0)]:assert any(x['uid']==2 and x['tick']==3378 and x['address']==72 and x['old']==old and x['new']==2 for x in e['generic_writes'])
assert A['events']==B['events'] and A['copy_checks']==B['copy_checks'] and A['rule_carries']==B['rule_carries']
a,b=C.values();pd=[k for k in a if a[k]!=b[k]];v,u=[dict(x['pool_state']['items']) for x in (a,b)];sd=sorted(k for k in v if v[k]!=u[k]);assert pd==['pool_state','run_id'] and sd==['faults','generic_writes','provenance','soft_events','trace'] and (v['faults'],u['faults'])==(580,575)
with (P/'matrix114.csv').open('w',newline='') as f:
    writer=csv.writer(f,lineterminator='\n');writer.writerow(['arm','tick','uid','live','pc','reg','cell72','filled']);writer.writerows(matrix)
print(enc(dict(steps=n,attempt_rows=2*n+1,matched_control_rows=len(X),matched_control_ledgers=len(A),different_node_rows=len(diff),persistent_node_convergence=3378,equal_suffix_rows=end-3378+1,interventions=2,arms=metrics,end_payload_differences=pd,end_pool_differences=sd,fault_counts=[v['faults'],u['faults']],matrix_rows=len(matrix),offline_steps=0)))
