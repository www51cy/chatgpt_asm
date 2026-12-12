"""Read-only source-fixed projection of successor relation compilation.
No step, actual birth, or dynamic intervention. Uses the existing §163 preflight
and actual §161 trace, §162 address projections, and native compiler methods.
"""
import csv, json
from math import gcd
from run163 import preflight, B, P, canon
from engineering.candidates.u1_effective_source_inheritance import effective_source_address


def main():
    ctx = preflight()
    e, pair = ctx['events'], ctx['pair']
    a = [x for x in e['delivery_events'] if x['kind']=='advance' and tuple(x['pair'])==pair]
    with (B/'relation162.csv').open() as f:
        rows = list(csv.DictReader(f))
    checks = [x for x in e['copy_checks'] if (x['writer'],x['recipient'])==pair]
    trace = [x for x in e['trace'] if x['uid']==pair[0] and x['op']==2 and x['arg']==0 and x['child']==pair[1]]
    assert len(a)==len(rows)==len(trace)==92
    observed = [(x['tick'],x['ptr'],x['pc'],x['source']) for x in checks]
    assert len(observed)==44
    assert observed==[(x['tick'],x['address'],z['pc'],x['source']) for x,z in zip(a,trace,strict=True) if x['address']>=48]
    grant, = [x for x in e['delivery_events'] if x['kind']=='grant' and x['uid']==pair[1] and x['producer']==pair[0]]
    records=[]; result={}
    for mode,col in [('joint','joint_address'),('stride','stride_only_address'),('native','native_ptr')]:
        m=ctx['fresh'](); m.trace=e['trace']
        # Source-fixed grant compiler fixture, not a reconstructed live node.
        # In native mode no stride or delivery count is installed.
        if mode!='native':
            m.delivery_stride[pair[0]]=ctx['stride']; m.delivery_counts[pair]=len(a)
        for x,y,z in zip(a,rows,trace,strict=True):
            assert x['tick']==int(y['tick'])==z['tick'] and x['source']['value']==int(y['value'])==z['reg']
            assert x['address']==int(y['joint_address'])==z['ptr']
            dst=int(y[col]); c=dict(writer=pair[0],recipient=pair[1],tick=x['tick'],pc=z['pc'],ptr=dst,source=x['source'],actual_read=False)
            src=effective_source_address(c,m.trace); assert src is not None
            stride=(dst-src)%92; eligible=48<=dst<92 and gcd(stride,92)==1
            m._update_relation_builder(c)
            builder=m.relation_builders.get(pair,{})
            if dst>=48: assert (dst in builder)==eligible
            records.append([mode,x['tick'],x['source']['tick'],src,dst,x['source']['value'],stride,int(eligible)])
        builder=m.relation_builders.get(pair,{})
        count=len(builder); assert m._next_tick==0
        # Invoke the existing compiler, conditional on the factual birth event;
        # this call emits a synthetic grant only, not a birth or a trajectory.
        m._grant_birth_relation(grant['tick'],*pair)
        assert m._next_tick==0
        result[mode]=dict(eligible_final_cells=count,projected_grant=canon(m.delivery_events[0]) if m.delivery_events else None,unique_addresses=len({int(y[col]) for y in rows}))
    assert result['joint']['projected_grant']==grant
    assert result['joint']['eligible_final_cells']==result['stride']['eligible_final_cells']==21
    s=result['stride']['projected_grant']; assert (s['relation_tick'],s['source'],s['destination'],s['stride'])==(26151,6,83,77)
    assert result['native']['projected_grant'] is None and result['native']['eligible_final_cells']==0
    out=dict(machine_steps=0,source_fixed=True,actual_factual_grant=grant,actual_program_checks=44,actual_supply_rows=92,results=result,boundary='Conditional compiler outputs with factual source receipts and hypothetical destinations; birth held fixed for compiler call, not a new native birth, dynamic counterfactual, or proof of preserved efficacy. Suppression bypasses whole writer-specific routing including empty-cell scan, not only reserved-word priority.')
    with (P/'successor_relation163.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['mode','write_tick','source_tick','effective_source_address','destination','value','candidate_stride','eligible']);w.writerows(records)
    (P/'successor_relation163.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
    print(json.dumps(out,sort_keys=True))

if __name__=='__main__': main()
