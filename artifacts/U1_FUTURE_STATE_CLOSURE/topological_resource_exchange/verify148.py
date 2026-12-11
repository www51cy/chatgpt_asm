"""Zero-step verification of topology exchange and matched suffix; no fresh dynamics."""
import collections,csv,gzip,hashlib,json
from pathlib import Path
import run148 as q
from engineering.candidates.u1_resource_succession import demand_triplet
P=Path(__file__).resolve().parent
EXPECTED={'attempts.jsonl':'2c6c48a8e582a220013046d356c7bb49dcc309215dc6bd1e03f3c3d64132fe4b','end.json':'ac89ef132b10db29b518a3990457d8c2a0e4599c8adc9d42a46b743717b21d14','events.json.gz':'6cbcb0875f1fd546881545bcedc82319ac81fe14cc338f3ca46c53a68f5ad652','start.json':'2606d045890fe24e0f2393f8df93aa43af5da18744b713d0872315b7efb67e5b','states.jsonl.gz':'bb83f68b2b0b0f741c6ec9a32c283c4dcf579f1e1cf4e3150c562cef7e073864'}

def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p,start):
    with gzip.open(p/'states.jsonl.gz','rt') as h:s=dict(map(json.loads,h))
    with gzip.open(p/'events.json.gz','rt') as h:e=json.load(h)
    assert list(s)==list(range(start,q.END+1))
    with (p/'attempts.jsonl').open() as h:
        for t in s:assert json.loads(next(h))==['attempt',t] and json.loads(next(h))==['done',t]
        assert not h.read()
    return s,e

def node(s,t,u):return next(n for n in s[t] if n[0]==u)
def edges(ns):
    ids={n[0] for n in ns}
    return sorted((n[0],n[9]) for n in ns if n[9] in ids)
def writes(s,e,initial):
    soft={(x['tick'],x['uid'],x['pc']) for x in e['soft_events']};rows=[];src=initial
    for x in e['trace']:
        if x['uid']!=9 or x['tick']<=25800:continue
        t=x['tick'];p=x['ptr']
        if x['op'] in (1,6):src=(x,node(s,t,9)[8])
        if x['op']==2 and x['arg']==0 and x['child']==10 and (t,9,x['pc']) not in soft:
            old=node(s,t-1,10)[3][p];new=node(s,t,10)[3][p];assert not node(s,t,10)[5] and new==x['reg']
            # first write may consume the checkpoint's pre-split source; it is checked in main
            v,val=src;assert v['op']==6 and val==new
            address=v['ptr'] if v['arg']==8 else v['arg']
            rows.append(dict(tick=t,address=p,old=old,new=new,source_tick=v['tick'],source_op=v['op'],source_address=address,source_value=val))
    return rows

def main():
    for name,h in EXPECTED.items():assert H(q.SOURCE/name)==h,name
    for line in (q.OUT/'SHA256SUMS').read_text().splitlines():
        h,name=line.split();assert H(q.OUT/name)==h,name
    a,e=load(q.SOURCE,q.CUT+1);b,f=load(q.OUT/'exchange',q.CUT+1);c,g=load(q.OUT/'ablation',25801)
    first=next(t for t in a if a[t]!=b[t]);assert first==25800
    r,=f['exchange_events'];assert (r['tick'],r['parent'],r['child'],r['retired'],r['retired_child'])==(25800,8,9,5,6)
    assert b[first]==[n for n in a[first] if n[0]!=5] and edges(a[first])==edges(b[first])==[(8,9)]
    assert ['RECLAIM',23854,6] in e['events'] and r['retired_last'] in e['trace']
    soft={(x['tick'],x['uid'],x['pc']) for x in e['soft_events']};assert (25800,5,6) in soft
    assert demand_triplet(r['demand'],soft,r['refusal'],r['source'])==0 and all(x in e['trace'] for x in r['demand'])
    assert all(len(ns)<=3 for ns in b.values()) and all(len(ns)<=3 for ns in c.values())
    births=lambda x:[z for z in x['events'] if z[0]=='BIRTH']
    assert births(e)==births(f) and not births(g) and e['organization_events']==f['organization_events'] and not g['organization_events']
    assert ['ALLOC',25801,9,10] in f['events'] and ['ALLOC',25801,9,10] in g['events']
    assert [z for z in f['events'] if z[1]>25800]==g['events']
    for x,y,t,old in zip(f['contribution_events'],g['contribution_events'],(26047,26048),(2,0)):
        assert x['tick']==y['tick']==t and x['trace']==y['trace'] and x['before']==y['before']==old and x['actual_after']==2 and y['actual_after']==old and x['native_after']==y['native_after']==2
    assert len(f['contribution_events'])==len(g['contribution_events'])==2
    assert all(node(b,t,8)==node(a,t,8) for t in range(25800,26246))
    assert all(node(b,t,8)==node(c,t,8) for t in c)
    assert all(b[t]==c[t] for t in c if t<26048)
    diff=[t for t in c if b[t]!=c[t]];assert diff==list(range(26048,26246))
    assert [i for i in range(92) if node(b,26048,9)[3][i]!=node(c,26048,9)[3][i]]==[24]
    first_program=next(t for t in c if node(b,t,9)[3][48:]!=node(c,t,9)[3][48:]);assert first_program==26056
    first_child=next(t for t in c if node(b,t,10)!=node(c,t,10));assert first_child==26066
    assert node(b,26066,10)[3][19]==0 and node(c,26066,10)[3][19]==1
    tt=lambda z,t:next(x for x in z['trace'] if x['uid']==9 and x['tick']==t)
    assert tt(f,26066)['op']==0 and tt(g,26066)['op']==2
    wb,wc=writes(b,f,(r['demand'][0],r['source']['value'])),writes(c,g,(r['demand'][0],r['source']['value']));assert (len(wb),len(wc))==(78,102)
    assert r['source']['value']==0 and r['source']['tick']==25798
    for label,rows in [('exchange',wb),('ablation',wc)]:
        with (P/(label+'_writes148.csv')).open('w',newline='') as h:
            w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    summary=lambda s,rows:dict(writes=len(rows),first_fills=sum(x['old'] is None for x in rows),changed=sum(x['old']!=x['new'] for x in rows),content=sum(x is not None for x in node(s,26245,10)[3][:48]),program=sum(x is not None for x in node(s,26245,10)[3][48:]),new_births=0)
    sb,sc=summary(b,wb),summary(c,wc);assert (sb['content'],sc['content'])==(27,36) and sb['program']==sc['program']==0
    assert not any(x['writer']==9 for x in f['copy_checks']+g['copy_checks'])
    lost=dict(slots=sum(x['uid']==5 and x['tick']>25800 for x in e['trace']),refusals=sum(x['uid']==5 and x['tick']>25800 for x in e['refusal_events']),changed_gate_writes=sum(x['uid']==5 and x['tick']>25800 and x['changed'] for x in e['generic_writes']))
    assert lost==dict(slots=387,refusals=27,changed_gate_writes=14)
    result=dict(new_steps=len(b)+len(c),candidate_steps=len(b),ablation_steps=len(c),first_exchange=first,release=r,edge_preserved=True,birth_ticks=[x[1] for x in births(f)],contribution=f['contribution_events'],ablation_contribution=g['contribution_events'],first_material_diff=26048,first_program_diff=first_program,first_grandchild_diff=first_child,grandchild_first_difference=dict(address=19,exchange=0,ablation=1,exchange_trace=tt(f,26066),ablation_trace=tt(g,26066)),differing_rows=len(diff),exchange=sb,ablation=sc,lost_retired_node=lost,verdict='JOINT_EXPRESSION_CAUSAL_CONFLICT_REJECT_REPLACEMENT')
    print(json.dumps(result,sort_keys=True,indent=2))
if __name__=='__main__':main()
