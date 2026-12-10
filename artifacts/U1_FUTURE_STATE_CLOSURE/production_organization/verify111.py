"""Offline matched starts, native comparison, causal production endpoints; no steps."""
import copy,csv,gzip,json
from run111 import P,ROOT,OLD,D,SRC,J,cut,late,end,birth,H,enc,split,read_checkpoint
N=P/'run111'
for l in (N/'SHA256SUMS').read_text().splitlines():
    h,f=l.split(maxsplit=1);assert H(N/f)==h,f
ident=json.loads((N/'identity.json').read_text());assert ident['protocol']==H(P/'protocol111.json') and ident['runner']==H(P/'run111.py')
for f,h in ident['dependencies'].items():assert H(D/f)==h,f
assert ident['frozen']==H(ROOT/'bases/U1/G14J_mirror.sha256')
with (N/'attempts.jsonl').open() as f:
    n=0
    for a,l,h in [('prefix',birth+1,cut),('control',cut+1,end),('early_remove',cut+1,end),('late_remove',late+1,end)]:
        for t in range(l,h+1):
            n+=1;assert json.loads(next(f))==['attempt',a,t,n] and json.loads(next(f))==['done',a,t,n]
    assert n==1597 and json.loads(next(f))==['end',n,n] and not f.read()
S={};E={};start={};endpoint={};matrix=[]
for a in ('control','early_remove','late_remove'):
    d=N/a;lo=late if a=='late_remove' else cut
    start[a]=read_checkpoint(d/'start.json');endpoint[a]=read_checkpoint(d/'end.json')
    orig=read_checkpoint(N/('late.json' if a=='late_remove' else 'early.json'));v=copy.deepcopy(orig['payload'])
    if a!='control':dict(next(x for x in v['nodes'] if dict(x['items'])['uid']==1)['items'])['mem']['items'][72]=0
    assert start[a]['payload']==v
    S[a]=dict(map(json.loads,gzip.open(d/'states.jsonl.gz','rt')));E[a]=json.load(gzip.open(d/'events.json.gz'));assert list(S[a])==list(range(lo+1,end+1))
    for t,rows in S[a].items():
        assert [x[0] for x in rows]==[0,1,2]
    for label,cp,t in [('start',start[a],lo),('end',endpoint[a],end)]:
        for x in cp['payload']['nodes']:
            q=dict(x['items']);m=q['mem']['items'];matrix.append([a,label,t,q['uid'],q['live'],sum(z is not None for z in m[:48]),sum(z is not None for z in m[48:]),m[72]])
X=S['control'];Y=S['early_remove'];Z=S['late_remove'];A=E['control'];B=E['early_remove'];C=E['late_remove']
sealed=dict(map(json.loads,gzip.open(SRC/'states.jsonl.gz','rt')));old=json.load(gzip.open(SRC/'events.json.gz'))
assert all(v==sealed[t] for t,v in X.items()) and all(v==old[k][len(split(k,old[k],cut,old)): ] for k,v in A.items()) and len(A)==23
# Historical mutation actually copied into child memory in early arm; late arm retains all child material.
def node(s,t,u):return next(x for x in s[t] if x[0]==u)
def diffs(a,b):return [i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
assert all(node(X,t,1)[3][:48]==node(Y,t,1)[3][:48] and node(X,t,2)[3][:48]==node(Y,t,2)[3][:48] for t in X)
assert all(diffs(node(X,t,2)[3],node(Y,t,2)[3]) in ([],[72]) for t in X)
assert all(node(X,t,2)[3]==node(Z,t,2)[3] for t in Z)
assert all(node(X,t,1)[3][:48]==node(Z,t,1)[3][:48] for t in Z)
assert all(next(t for t in s if all(v is not None for v in node(s,t,2)[3]))==3148 for s in (X,Y))
assert all(all(v is not None for v in node(s,end,2)[3]) for s in (X,Y,Z))
assert [node(s,end,2)[5] for s in (X,Y,Z)]==[True,False,False]
assert diffs(node(X,end,2)[3],node(Y,end,2)[3])==[72]
assert [node(s,end,2)[3][72] for s in (X,Y,Z)]==[1,0,1]
assert A['rule_carries']==B['rule_carries'] and len(A['rule_carries'])==46 and A['coverage_events']==B['coverage_events']
assert A['address_events']==B['address_events'] and A['blocks']==B['blocks']
checks=lambda e:[x for x in e['copy_checks'] if x['actual_read'] and (x['writer'],x['recipient'])==(1,2)]
assert len(checks(A))==len(checks(B))==69 and {x['ptr'] for x in checks(A)}=={x['ptr'] for x in checks(B)}==set(range(48,92))
seals=lambda e:[x['tick'] for x in e['trace'] if x['uid']==1 and x['op']==4]
assert len(seals(A))==62 and not seals(B) and not seals(C)
assert [x[:5] for x in A['events'] if x[0]=='BIRTH']==[['BIRTH',3157,1,2,2]] and not any(x[0]=='BIRTH' for e in (B,C) for x in e['events'])
# Direct §110 contrast uses original pinned streams, not a replay.
d=OLD/'run110';m=dict((f,h) for h,f in (l.split(maxsplit=1) for l in (d/'SHA256SUMS').read_text().splitlines()))
for f in ('init/events.json.gz','init/states.jsonl.gz'):assert H(d/f)==m[f]
e=json.load(gzip.open(d/'init/events.json.gz'));s=dict(map(json.loads,gzip.open(d/'init/states.jsonl.gz','rt')))
assert len(s)==277 and not seals(e) and len({tuple(node(s,t,1)[3][48:]) for t in s})==1
with (P/'matrix111.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['arm','boundary','tick','uid','live','content_filled','program_filled','cell72']);w.writerows(matrix)
out=dict(steps=n,offline_steps=0,attempt_rows=2*n+1,matched_control_rows=len(X),matched_control_ledgers=len(A),equal_early_ledgers=sorted(k for k in A if A[k]==B[k]),early_child_diff=[72],late_child_diff=[],full_tick=3148,seal_counts=[len(seals(x)) for x in (A,B,C)],child_live=[node(s,end,2)[5] for s in (X,Y,Z)],rules=[node(s,end,2)[3][45:48] for s in (X,Y,Z)],section110=dict(rows=len(s),seals=len(seals(e)),parent_program_versions=1),matrix_rows=len(matrix))
print(enc(out))
