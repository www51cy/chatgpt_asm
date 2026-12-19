"""Zero-step causal witness verification; original §138 and exact §147 ablation."""
import collections,csv,gzip,hashlib,json
from pathlib import Path
import run147 as q
P=Path(__file__).resolve().parent
EXPECTED={'attempts.jsonl':'2c6c48a8e582a220013046d356c7bb49dcc309215dc6bd1e03f3c3d64132fe4b','end.json':'ac89ef132b10db29b518a3990457d8c2a0e4599c8adc9d42a46b743717b21d14','events.json.gz':'6cbcb0875f1fd546881545bcedc82319ac81fe14cc338f3ca46c53a68f5ad652','start.json':'2606d045890fe24e0f2393f8df93aa43af5da18744b713d0872315b7efb67e5b','states.jsonl.gz':'bb83f68b2b0b0f741c6ec9a32c283c4dcf579f1e1cf4e3150c562cef7e073864'}

def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):
    with gzip.open(p/'states.jsonl.gz','rt') as h:s=dict(map(json.loads,h))
    with gzip.open(p/'events.json.gz','rt') as h:e=json.load(h)
    assert list(s)==list(range(q.CUT+1,q.END+1))
    with (p/'attempts.jsonl').open() as h:
        for t in s:assert json.loads(next(h))==['attempt',t] and json.loads(next(h))==['done',t]
        assert not h.read()
    return s,e

def main():
    for name,h in EXPECTED.items():assert H(q.SOURCE/name)==h,name
    for line in (q.OUT/'SHA256SUMS').read_text().splitlines():
        h,name=line.split();assert H(q.OUT/name)==h,name
    a,e=load(q.SOURCE);b,f=load(q.OUT)
    receipts=f['ablation_events'];assert len(receipts)==2
    for r,t,pc,old in zip(receipts,(26047,26048),(8,9),(2,0)):
        assert (r['tick'],r['uid'],r['child'],r['pc'],r['address'],r['before'],r['native_after'],r['restored'])==(t,8,9,pc,24,old,2,old)
        assert r['changed']==(old!=2) and r['trace'] in e['trace'] and r['trace'] in f['trace']
    rows=[]
    for t in a:
        x={n[0]:n for n in a[t]};y={n[0]:n for n in b[t]};assert x.keys()==y.keys()
        if t<26048:assert x==y;continue
        assert x.keys()=={5,8,9} and x[5]==y[5] and x[8]==y[8]
        n,m=x[9],y[9];assert n[:3]==m[:3]
        content=[j for j in range(48) if n[3][j]!=m[3][j]]
        program=[j for j in range(48,92) if n[3][j]!=m[3][j]]
        fields=[j for j in range(4,len(n)) if n[j]!=m[j]]
        assert content or program or fields
        rows.append(dict(tick=t,content_diff=len(content),program_diff=len(program),execution_fields=fields))
        if t==26048:assert content==[24] and not program and not fields and (n[3][24],m[3][24])==(2,0)
    assert len(rows)==198 and rows[0]['tick']==26048
    first_program=next(r for r in rows if r['program_diff']);assert first_program['tick']==26056
    first_execution=next(r for r in rows if r['execution_fields']);assert first_execution['tick']==26076
    assert e['events']==f['events'] and e['organization_events']==f['organization_events']
    assert all(len(s)<=3 for s in b.values())
    traces=lambda z:{x['tick']:x for x in z['trace'] if x['uid']==9 and x['tick']>=26048}
    u,v=traces(e),traces(f);first_trace=next(t for t in sorted(u.keys()|v.keys()) if u.get(t)!=v.get(t))
    assert first_trace==26066 and u[first_trace]['op']==0 and v[first_trace]['op']==2
    assert len(u)==93 and len(v)==176
    assert not any(x[0] in ('ALLOC','BIRTH') and x[1]>=26048 for x in f['events'])
    assert all(x['op']!=1 for x in v.values())
    with (P/'propagation147.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    result=dict(new_steps=len(b),attempt_rows=2*len(b),equal_prefix_rows=3482,receipts=receipts,differing_rows=len(rows),first_node_diff=26048,first_program_diff=first_program,first_execution_diff=first_execution,first_trace_diff=dict(tick=first_trace,original=u[first_trace],ablation=v[first_trace]),end=rows[-1],original_trace_count=len(u),ablation_trace_count=len(v),original_ops=dict(collections.Counter(x['op'] for x in u.values())),ablation_ops=dict(collections.Counter(x['op'] for x in v.values())),events_equal=True,organization_events_equal=True,other_nodes_equal=True,new_allocations=0,new_births=0,verdict='CAUSAL_STATE_AND_EXECUTION_EFFECT_NOT_PRODUCTIVE_NECESSITY')
    print(json.dumps(result,sort_keys=True,indent=2))
if __name__=='__main__':main()
