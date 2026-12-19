"""Read-only full projection and birth-boundary response audit."""
import collections,csv,gzip,hashlib,json
from pathlib import Path
import run145 as q
from asm_core.state import unpack,flat,candidate_step
from engineering.candidates.u1_rule_superposition import response
P=Path(__file__).resolve().parent

def load(p):
    with gzip.open(p/'states.jsonl.gz','rt') as f: states=dict(map(json.loads,f))
    with gzip.open(p/'events.json.gz','rt') as f: events=json.load(f)
    assert list(states)==list(range(q.CUT+1,q.END+1))
    with (p/'attempts.jsonl').open() as f:
        for t in states: assert json.loads(next(f))==['attempt',t] and json.loads(next(f))==['done',t]
        assert not f.read()
    return states,events

def main():
    for line in (q.OUT/'SHA256SUMS').read_text().splitlines():
        h,name=line.split(); assert hashlib.sha256((q.OUT/name).read_bytes()).hexdigest()==h,name
    expected={'attempts.jsonl':'2c6c48a8e582a220013046d356c7bb49dcc309215dc6bd1e03f3c3d64132fe4b','end.json':'ac89ef132b10db29b518a3990457d8c2a0e4599c8adc9d42a46b743717b21d14','events.json.gz':'6cbcb0875f1fd546881545bcedc82319ac81fe14cc338f3ca46c53a68f5ad652','start.json':'2606d045890fe24e0f2393f8df93aa43af5da18744b713d0872315b7efb67e5b','states.jsonl.gz':'bb83f68b2b0b0f741c6ec9a32c283c4dcf579f1e1cf4e3150c562cef7e073864'}
    for name,h in expected.items(): assert hashlib.sha256((q.SOURCE/name).read_bytes()).hexdigest()==h,name
    a,e=load(q.SOURCE); b,f=load(q.OUT)
    assert a==b
    assert set(f)==set(e)|{'boundary_events'} and all(f[k]==v for k,v in e.items())
    old=q.r.read_checkpoint(q.SOURCE/'end.json')['payload']; new=q.r.read_checkpoint(q.OUT/'end.json')['payload']
    old_state=dict(old['pool_state']['items']);new_state=dict(new['pool_state']['items'])
    assert new_state.keys()-old_state.keys()=={'pending_history','delivered_history','boundary_events'} and all(new_state[k]==v for k,v in old_state.items())
    identity_fields={'pool_class','pool_mro','pool_state','profile_record','run_id'}
    assert all(old[k]==new[k] for k in old if k not in identity_fields)
    events=f['boundary_events'];counts=collections.Counter(x['kind'] for x in events)
    assert counts=={'capture':16,'deliver':1,'consume':1}
    caps=[x for x in events if x['kind']=='capture']; latest={}
    for x in caps:
        t,i,extra,donor,receipt=x['token']
        assert [t,x['pair'],receipt,45+i,extra,donor] in e['rule_carries']
        latest[i]=x['token']
    delivery=next(x for x in events if x['kind']=='deliver');cons=next(x for x in events if x['kind']=='consume');t=delivery['tick'];p,c=delivery['pair']
    assert delivery['tokens']==[latest[i] for i in sorted(latest)]
    assert any(x[:4]==['BIRTH',t,p,c] for x in e['events']) and cons['tick']==t+1 and cons['pair']==delivery['pair']
    node=next(x for x in a[t] if x[0]==c); z=unpack(node[3][:48]); tape=old_state['_input_tape']; ch=tape[t+1]
    base=flat(candidate_step(z,ch)); assert list(base)==cons['before']==cons['after']
    assert all(z.rule[token[1]]==token[3] for token in delivery['tokens'])
    rows=[]
    for i in range(3):
        for extra in range(3):
            proposal,o,n,terms=response(z,ch,i,extra)
            eligible=o is not None and n is not None and o!=n and terms[o]!=0 and terms[n]!=0
            rows.append(dict(section=i,selector=z.base.T[i],native_rule=z.rule[i],extra=extra,native_route=o,extra_route=n,terms=list(terms),eligible=eligible,delta=[(proposal[j]-base[j])%3 for j in (14*i+6,42+i)]))
    assert not any(x['eligible'] for x in rows)
    for term in cons['terms']:
        _,i,extra,donor,_=term['token']; r=next(r for r in rows if r['section']==i and r['extra']==extra)
        assert (r['native_route'],r['extra_route'],r['terms'],r['eligible'])==(term['old_route'],term['new_route'],term['terms'],term['accepted'])
    with (P/'birth_response145.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    ops=collections.Counter(x['op'] for x in f['trace'] if x['uid']==c)
    allocs=[x for x in f['events'] if x[0]=='ALLOC' and x[2]==c]; births=[x[:5] for x in f['events'] if x[0]=='BIRTH']
    result=dict(new_steps=len(b),attempt_rows=2*len(b),equal_node_rows=len(b),equal_inherited_ledgers=len(e),equal_old_pool_fields=len(old_state),old_checkpoint_projection_equal=True,boundary_events=dict(counts),births=births,delivery=delivery,consume=cons,selector=list(z.base.T),rule=list(z.rule),all_extra_rule_cases=rows,eligible_cases=sum(r['eligible'] for r in rows),child_ops=dict(ops),child_successful_allocations=len(allocs),child_new_organizations=sum(x['uid']==c and x['kind']=='grant' for x in f['organization_events']),verdict='NO_NEW_EFFECTIVE_RESPONSE')
    print(json.dumps(result,sort_keys=True,indent=2))
if __name__=='__main__':main()
