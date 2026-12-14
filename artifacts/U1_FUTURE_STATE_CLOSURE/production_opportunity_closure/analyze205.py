"""Zero-step analysis of §200/204: archived nodes and native events only."""
import collections as co
import csv, gzip, hashlib, json, sys
from pathlib import Path
from asm_core._bootstrap.isa import decode_code
R=Path(sys.argv[1]); O=Path(sys.argv[2]); O.mkdir(parents=True,exist_ok=True)
F=R/'artifacts/U1_FUTURE_STATE_CLOSURE'; A=F/'coexisting_branch_condition/run200'; B=F/'native_generator_product_reception'
def digest(b): return hashlib.sha256(b).hexdigest()
def check(p):
    n=0
    for line in (p/'SHA256SUMS').read_text().splitlines():
        h,name=line.split(None,1); q=p/name
        assert digest(q.read_bytes() if q.exists() else gzip.decompress((p/(name+'.gz')).read_bytes()))==h,name
        n+=1
    return n
def states(p):
    with gzip.open(p/'states.jsonl.gz','rt') as s,gzip.open(p/'attempts.jsonl.gz','rt') as a:
        out={}
        for line in s:
            t,rr=json.loads(line); assert json.loads(next(a))==['attempt',t] and json.loads(next(a))==['done',t]
            assert not out or t==next(reversed(out))+1
            out[t]={r[0]:r for r in rr}
        assert not a.read()
        return out
raw=check(A); assert raw==6
S=states(A); C=states(B/'run204/confirmed'); assert list(S)==list(range(68488)) and list(C)==list(range(27422,56094))
E=json.load(gzip.open(A/'events.json.gz','rt')); T=co.defaultdict(list)
for z in E['trace']+E['flow_events']: T[z['tick']].append(z)
life=E['events']; births={z[3]:z for z in life if z[0]=='BIRTH'}; alloc=[z for z in life if z[0]=='ALLOC']
# Every completed birth is linked to its actual allocation, without implying causality of individual roles.
assert len(births)==14 and len(alloc)==15
assert all(any(a[2:4]==b[2:4] and a[1]<b[1] for a in alloc) for b in births.values())
u=11; start=births[u][1]; cap=3
free=[t for t,s in S.items() if t>=start and u in s and len(s)<cap]
w=[]
for t in free:
    if not w or t!=w[-1][1]+1: w.append([t,t])
    else: w[-1][1]=t
rows=[]; windows=[]
for l,h in w:
    cnt=co.Counter(); slots=[]
    for t in range(l,h+1):
        r=S[t][u]; code=[decode_code(r[3][48+4*p:52+4*p]) for p in range(11)]
        ar=[p for p,(op,arg) in enumerate(code) if op==0]; active=bool(r[5] and not r[10] and not r[11]); roles=[bool(ar),any(op in (1,6) for op,arg in code),any(op==2 and arg%2==0 for op,arg in code),any(op==4 for op,arg in code),any(op==2 and arg%2==1 for op,arg in code)]
        v=[*map(int,roles),int(active),int(active and roles[0]),int(active and r[6] in ar),int(all(roles[:4])),int(all(roles)),int(active and all(roles[:4]))]
        keys=['A','R','W','S','G','active','active_A','ready_A','ARWS','GARWS','active_ARWS']; cnt.update(dict(zip(keys,v)))
        fs=[x for x in T[t+1] if x['uid']==u]; slots.extend(fs)
        rows.append([t,l,h,r[6],int(r[10]),int(r[11]),*v,len(fs),sum(x['op']==0 for x in fs)])
    closing=[a for a in alloc if a[1]==h+1]; assert len(closing)==1 and closing[0][2]!=u
    a=closing[0]; windows.append(dict(first=l,last=h,rows=h-l+1,counts=dict(cnt),fetches=len(slots),alloc_fetches=sum(z['op']==0 for z in slots),allocation=a,birth_tick=births[a[3]][1] if a[3] in births else None))
# The first observed cycle uses only relative jumps and fall-through LOAD.
l,h=w[0]; graph={0:5,5:6,6:4,4:0}; words={0:(8,4),5:(6,4),6:(8,8),4:(8,6)}
assert all((p+1+arg)%11==graph[p] if op==8 else (p+1)%11==graph[p] for p,(op,arg) in words.items())
for t in range(l,h+1):
    r=S[t][u]; c=[decode_code(r[3][48+4*p:52+4*p]) for p in range(11)]
    assert all(c[p]==word for p,word in words.items()) and [p for p,(op,arg) in enumerate(c) if op==0]==[3]
    assert r[6] in graph and not any(op in (2,4) for op,arg in c)
    for z in T[t+1]:
        if z['uid']==u: assert z['pc'] in graph and (z['op'],z['arg'])==words[z['pc']] and S[t+1][u][6]==graph[z['pc']]
assert sum(x['fetches'] for x in windows)==125 and sum(x['alloc_fetches'] for x in windows)==0
assert sum(x['counts']['active_A'] for x in windows)==53 and sum(x['counts']['ready_A'] for x in windows)==0
assert sum(x['counts']['active_ARWS'] for x in windows)==0
assert [x['allocation'][2:4] for x in windows]==[[10,12],[12,13],[13,14],[14,15]]
# In the already confirmed counterfactual, initial-value loss is not equality between arms.
addr=json.loads((B/'protocol204.json').read_text())['addresses']; assert len(addr)==29
same=co.Counter(); best=-1; best_t=None
for t in range(43054,56094):
    v=sum(S[t][u][3][a]==C[t][u][3][a] for a in addr); same[v]+=1
    if v>best: best,best_t=v,t
assert best==16 and same[29]==0
assert all(C[t][u][10] and len(C[t])<cap for t in range(l,h+1))
assert all(any(decode_code(C[t][u][3][48+4*p:52+4*p])[0]==0 for p in range(11)) for t in range(l,h+1))
result=dict(section=205,natural_rows=len(S),confirmed_rows=len(C),natural_logical_hashes=raw,machine_steps=0,windows=windows,first_cycle=graph,first_cycle_words=words,first_window_batch_halt_rows=h-l+1,batch_equal_cells_histogram=dict(sorted(same.items())),max_equal_batch_cells=best,max_equal_first_tick=best_t,all_batch_equal_rows=same[29])
(O/'evidence205.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
with (O/'opportunity205.csv').open('w',newline='') as f:
    wr=csv.writer(f,lineterminator='\n');wr.writerow(['tick','window_first','window_last','pc','halt','fault',*keys,'next_fetches','next_allocs']);wr.writerows(rows)
print(json.dumps(result,sort_keys=True))
