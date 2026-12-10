"""Offline §110 verification; no machine steps, compare actual native ledgers and rule versions."""
import copy,gzip,json
from run108 import P,ROOT,H,enc,split,read_checkpoint
D=P/'run110';OLD=P/'run108';src=OLD/'106-105-106';cut=2880;end=3157
for d in (D,OLD):
    for line in (d/'SHA256SUMS').read_text().splitlines():
        h,f=line.split(maxsplit=1);assert H(d/f)==h,f
identity=json.loads((D/'identity.json').read_text())
assert identity==dict(protocol=H(P/'protocol110.json'),runner=H(P/'run110.py'),candidate=H(ROOT/'engineering/candidates/u1_rule_initialization.py'),dependency=H(OLD/'SHA256SUMS'))
with (D/'attempts.jsonl').open() as f:
    n=0
    for arm,a,b in [('prefix',2241,cut),('control',cut+1,end),('init',cut+1,end)]:
        for t in range(a,b+1):
            n+=1;assert json.loads(next(f))==['attempt',arm,t,n] and json.loads(next(f))==['done',arm,t,n]
    assert n==1194 and json.loads(next(f))==['end',n,n] and not f.read()
pre=read_checkpoint(D/'pre.json');assert pre==read_checkpoint(D/'control/start.json')
v=copy.deepcopy(read_checkpoint(D/'init/start.json')['payload']);old=pre['payload'];v['pool_state']['items']=[x for x in v['pool_state']['items'] if x[0]!='rule_initializations']
for k in ('pool_class','pool_mro','profile_record'):v[k]=old[k]
assert v==old
S=dict(map(json.loads,gzip.open(src/'states.jsonl.gz','rt')));E=json.load(gzip.open(src/'events.json.gz'))
X,Y=[dict(map(json.loads,gzip.open(D/a/'states.jsonl.gz','rt'))) for a in ('control','init')]
A,B=[json.load(gzip.open(D/a/'events.json.gz')) for a in ('control','init')]
assert list(X)==list(Y)==list(range(cut+1,end+1)) and all(X[t]==S[t] for t in X)
for k,v in A.items():assert v==E[k][len(split(k,E[k],cut,E)):],k
same=[k for k in A if A[k]==B[k]];assert len(same)==22 and set(A)-set(same)=={'rule_carries'} and set(B)-set(A)=={'rule_initializations'}
assert not A['rule_carries'];diff=[];rules=[None]*3;initial=B['rule_initializations'];carries=B['rule_carries'];assert len(initial)==3 and len(carries)==30
caps={(e['tick'],tuple(e['pair']),tuple(e['token'])) for e in B['address_events'] if e['kind']=='capture'}
checks={(e['tick'],e['writer'],e['recipient'],e['ptr']) for e in B['copy_checks'] if e['actual_read']}
for t in X:
    assert [n[0] for n in X[t]]==[n[0] for n in Y[t]]
    nodes={n[0]:n for n in Y[t]}
    changes=[(e['pair'],e['token'],e['rule'],None,e['value']) for e in initial if e['tick']==t]+[(e[1],e[2],e[3],e[4],e[5]) for e in carries if e[0]==t]
    for pair,token,r,before,after in changes:
        u,c=pair;assert (t,tuple(pair),tuple(token)) in caps and (t,u,c,token[1]) in checks and r==45+(token[1]-48)%3 and rules[r-45]==before and after==nodes[u][3][r];rules[r-45]=after
    assert nodes[2][3][45:48]==rules
    for a,b in zip(X[t],Y[t]):
        assert a[:3]+a[4:]==b[:3]+b[4:]
        for i,(x,y) in enumerate(zip(a[3],b[3])):
            if x!=y:assert a[0]==2 and i in (45,46,47);diff.append((t,a[0],i,x,y))
assert diff[0]==(2881,2,45,None,0) and rules==[1,2,1]
for a in ('control','init'):read_checkpoint(D/a/'end.json')
summary=json.loads((D/'summary.json').read_text());assert summary['done']==summary['issued']==1194
assert summary['arms']['control']['missing'][:-3]==summary['arms']['init']['missing'] and len(summary['arms']['init']['missing'])==21
print(enc(dict(steps=n,offline_steps=0,matched_control_rows=len(X),matched_control_ledgers=len(A),equal_inherited_ledgers=len(same),different_cell_rows=len(diff),first_difference=diff[0],distinct_different_cells=sorted({(u,i) for _,u,i,_,_ in diff}),initializations=initial,rule_carries=len(carries),final_rules=rules,remaining_nonrule_holes=summary['arms']['init']['missing'],births=[summary['arms'][a]['births'] for a in ('control','init')])))
