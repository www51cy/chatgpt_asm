"""Zero-step comparison of sealed §138 and §143 raw receipts."""
import collections, gzip, hashlib, json
from pathlib import Path
P=Path(__file__).resolve().parent
A=P.parent/'allocation_arc_continuity/run138/arc'; B=P/'run143'

def load(p):
    with gzip.open(p/'states.jsonl.gz','rt') as f: states=dict(map(json.loads,f))
    with gzip.open(p/'events.json.gz','rt') as f: events=json.load(f)
    assert list(states)==list(range(22566,26246))
    with (p/'attempts.jsonl').open() as f:
        for tick in states:
            assert json.loads(next(f))==['attempt',tick] and json.loads(next(f))==['done',tick]
        assert not f.read()
    return states,events

def node(s,t,u): return next((n for n in s[t] if n[0]==u),None)

def summary(s,e):
    rows=[]
    for u,c in [(6,7),(7,8),(8,9)]:
        alloc=next(x[1] for x in e['events'] if x[0]=='ALLOC' and x[2:4]==[u,c])
        birth=next((x[1] for x in e['events'] if x[0]=='BIRTH' and x[2:4]==[u,c]),None)
        end=birth or max(s); child=node(s,end,c)
        checks=[x for x in e['copy_checks'] if x['writer']==u and x['recipient']==c and x['tick']<=end]
        last={x['ptr']:x for x in checks if x['ptr']>=48}
        verified=sum(x['actual_read'] and x['source']['ptr']==p and x['source']['value']==child[3][p] for p,x in last.items())
        full=next((t for t in s if node(s,t,c) and all(v is not None for v in node(s,t,c)[3])),None)
        rows.append(dict(pair=[u,c],allocation=alloc,birth=birth,first_full=full,
            checks=len(checks),true_checks=sum(x['actual_read'] for x in checks),verified_last_program=verified,
            content=sum(x is not None for x in child[3][:48]),program=sum(x is not None for x in child[3][48:]),
            seals=sum(x['uid']==u and x['child']==c and x['op']==4 and alloc<=x['tick']<=end for x in e['trace'])))
    return rows

def main():
    for line in (B/'SHA256SUMS').read_text().splitlines():
        h,name=line.split(); assert hashlib.sha256((B/name).read_bytes()).hexdigest()==h,name
    a,e=load(A); b,f=load(B)
    first=next(t for t in a if a[t]!=b[t]); assert first==25372
    diffs=[]
    for x,y in zip(a[first],b[first]):
        assert x[:3]+x[4:]==y[:3]+y[4:]
        diffs.extend([x[0],p,v,w] for p,(v,w) in enumerate(zip(x[3],y[3])) if v!=w)
    assert diffs==[[9,53,0,None]]
    offers=f['offer_refusals']; trace={(x['tick'],x['uid']) for x in f['trace']}
    coverage={(x['tick'],tuple(x['pair']),x['address'],x['target']) for x in f['coverage_events'] if x['kind']=='advance'}
    reads={(x['tick'],x['uid'],x['pc'],x['ptr']) for x in f['trace'] if x['op']==1}
    for x in offers:
        t,u,c,p=x['tick'],x['uid'],x['child'],x['ptr']; src=x['source']
        assert (t,u) not in trace and src['op']==1 and src['ptr']!=p
        assert (src['tick'],u,src['pc'],src['ptr']) in reads
        assert (t-1,(u,c),src['ptr'],p) in coverage
        assert node(b,t-1,c)[3][p] is None and node(b,t,c)[3][p] is None
        assert node(b,t,u)[6]==x['next_pc'] and node(b,t,u)[7]==p
        assert not any(y['tick']==t and y['writer']==u and y['recipient']==c for y in f['copy_checks'])
    old,new=summary(a,e),summary(b,f)
    assert old[:2]==new[:2] and old[2]['birth']==25793 and new[2]['birth'] is None
    assert old[2]['verified_last_program']==23 and new[2]['verified_last_program']==44
    assert new[2]['first_full']==25929 and new[2]['seals']==0 and len(offers)==56
    assert e['organization_events']==f['organization_events']
    parent_diff=next(t for t in a if node(a,t,8)!=node(b,t,8)); assert parent_diff==25461
    actual_gate=[x for x in e['generic_writes'] if x['uid']==8 and x['tick']==25791]; assert len(actual_gate)==1 and actual_gate[0]['address']==89
    assert not any(x['uid']==8 and x['tick']==25791 for x in f['generic_writes'])
    result=dict(new_steps=len(b),attempt_rows=2*len(b),first_node_diff=first,first_diff=diffs,first_uid8_diff=parent_diff,
                refusal_count=len(offers),refusal_bands=dict(collections.Counter('program' if x['ptr']>=48 else 'content' for x in offers)),
                original_gate=actual_gate[0],original=old,candidate=new,organization_events_equal=True,
                pending_program_end=node(b,26245,9)[3][48:],verdict='REJECT_REPLACEMENT')
    print(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2))
if __name__=='__main__': main()
