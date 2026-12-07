"""Relation R2 causal follow-through; original DriftProbe, no altered methods."""
import copy,json,sys
from pathlib import Path
from prior import DriftProbe
from run import tape
KEY=(3,4); CUTS={'control':42552,'CF1':61565}; END=80716

def state(p):
    return [(u,tuple(tuple(getattr(n,k)) if k=='mem' else getattr(n,k) for k in n.__slots__)) for u,n in p.nodes.items()]
def totals(p):
    return dict(births=[e[:5] for e in p.events if e[0]=='BIRTH'], writes=[e for e in p.copy_writes if e['writer']==3], removed=p.removed, validated=sorted(p.validated), leases=[(k,sorted(v)) for k,v in sorted(p.leases.items())], final_nodes=state(p))
p=DriftProbe(tape('T3'))
for t in range(20359):p.step(t)
q=copy.deepcopy(p);q.validated.remove((0,1))
result={}
for label,parent in [('control',p),('CF1',q)]:
    cut=CUTS[label]
    for t in range(20359,cut):parent.step(t)
    n=parent.nodes[3]; assert parent.active_key(n)==KEY
    address=69 if label=='control' else 66
    assert address in parent.leases[KEY]
    arms={k:copy.deepcopy(parent) for k in ('control','remove_relation','remove_lease','sham')}
    arms['remove_relation'].validated.remove(KEY)
    arms['remove_lease'].leases[KEY].remove(address)
    arms['sham'].leases[KEY].remove(address);arms['sham'].leases[KEY].add(address)
    r={k:dict(first_node_divergence=None,first_birth_divergence=None,first_event_divergence=None,first_tick=None) for k in arms}
    for t in range(cut,END):
        for k,x in arms.items():
            b=len(x.blocks);g=len(x.generic_writes);x.step(t)
            if t==cut:r[k]['first_tick']=dict(blocks=x.blocks[b:],gate_writes=x.generic_writes[g:],nodes=state(x),active=x.active_key(x.nodes[3]))
        c=arms['control']
        for k,x in arms.items():
            if r[k]['first_node_divergence'] is None and state(x)!=state(c):r[k]['first_node_divergence']=t
            if r[k]['first_event_divergence'] is None and x.events!=c.events:r[k]['first_event_divergence']=t
            if r[k]['first_birth_divergence'] is None and [e for e in x.events if e[0]=='BIRTH']!=[e for e in c.events if e[0]=='BIRTH']:r[k]['first_birth_divergence']=t
    for k,x in arms.items():r[k].update(totals(x))
    assert r['sham']['first_node_divergence'] is None and r['sham']['first_event_divergence'] is None
    assert r['remove_relation']['first_node_divergence']==cut and r['remove_lease']['first_node_divergence']==cut
    result[label]=dict(cut=cut,end=END,address=address,arms=r)
    print(label,cut,[(k,v['first_node_divergence'],v['first_birth_divergence'],len(v['births']),len(v['writes'])) for k,v in r.items()],flush=True)
Path(sys.argv[1]).write_text(json.dumps(result,indent=2))
