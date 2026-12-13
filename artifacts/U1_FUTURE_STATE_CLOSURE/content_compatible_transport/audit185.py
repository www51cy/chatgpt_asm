"""Zero-step evidence audit, exact actual decisions and prior-target/band constraints."""
from run185 import *
from checkpoint import _decode
from engineering.candidates.u1_witnessed_production_roles import production_destination
from collections import defaultdict,Counter
import csv

def rows(cp):
    fields=('uid','parent','gen','mem','born','live','pc','ptr','reg','child','halt','fault')
    return [[_decode(n)[k] for k in fields] for n in cp['payload']['nodes']]

def main():
    spec=load(T/'protocol185.json');assert spec['source']==H((ROOT/'engineering/candidates/u1_content_compatible_transport.py').read_bytes()) and spec['runner']==H((T/'run185.py').read_bytes())
    start=load(O/'start.json.gz');base=load(B/'seg06/end.json.gz');assert start['sha256']==spec['start'] and base['sha256']==spec['prefix']; assert rows(start)==rows(base)
    x=dict(start['payload']['pool_state']['items']);y=dict(base['payload']['pool_state']['items']);assert _decode(x.pop('compatibility_events'))==[] and x==y and start['payload']['rng_state']==base['payload']['rng_state']
    old,prior,e=[load(q/'events.json.gz') for q in (P,B,O)]
    for k,v in y.items():
        a=_decode(v)
        if isinstance(a,list):assert enc(a)==enc(e[k][:len(a)]) and (k=='joint_transport_events' or enc(a)==enc(old[k][:len(a)]))
    qs=defaultdict(list); ts=defaultdict(list); ds=defaultdict(list); cpby=defaultdict(list)
    for r in e['compatibility_events']:qs[r['tick']].append(r)
    for r in e['trace']:
        if r['tick'] in qs:ts[r['tick']].append(r)
    last={}; pretarget={}
    for r in e['delivery_events']:
        if r['kind']=='advance':
            pair=tuple(r['pair']);pretarget[(r['tick'],pair,r['address'])]=last.get(pair);last[pair]=r
            if r['tick'] in qs:ds[r['tick']].append(r)
    for r in e['copy_checks']:cpby[r['tick']].append(r)
    contracts={tuple(r['pair']):r for r in e['production_role_events'] if r['kind']=='contract'}
    prev=rows(start); count=0; diff=0;first=None;out=[];peaks=[]
    with gzip.open(P/'states.jsonl.gz','rt') as f:
        for _ in range(bounds[0]):next(f)
        for i,(a,b) in enumerate(zip(bounds,bounds[1:])):
            d=O/f'seg{i:02d}';st=load(d/'status.json');assert (st['start'],st['done'])==(a,b);peaks.append(st['peak']);cp=load(d/'end.json.gz');assert cp['payload']['next_tick']==b
            with gzip.open(d/'attempts.jsonl.gz','rt') as log,gzip.open(d/'states.jsonl.gz','rt') as g:
                for t in range(a,b):
                    assert json.loads(next(log))==['attempt',t] and json.loads(next(log))==['done',t];count+=2
                    t0,actual=json.loads(next(g));t1,control=json.loads(next(f));assert t0==t1==t
                    if actual!=control:
                        if first is None:first=t
                        diff+=1
                    if t in qs:
                        mem={r[0]:r[3].copy() for r in prev};queue=qs[t].copy();deliveries=ds[t].copy()
                        for tr in ts[t]:
                            if (tr['op'],tr['arg'])!=(2,0):continue
                            child=tr['child'];uid=tr['uid'];addr=tr['ptr'];v=tr['reg'];pair=(uid,child)
                            if child not in mem:continue
                            if queue and queue[0]['pair']==list(pair) and queue[0]['actual']==addr:
                                q=queue.pop(0);assert q['value']==v
                                a0=production_destination(mem[child],q['cursor'],q['primary'],v,contracts[pair]['cells']);b0=production_destination(mem[child],q['cursor'],q['old'],v,contracts[pair]['cells']);assert (a0,b0)==(q['primary_address'],q['old_address'])
                                prior_delivery=pretarget[(t,pair,addr)];assert q['previous_target']==(prior_delivery['target'] if prior_delivery else None)
                                band=a0 is not None and b0 is not None and (a0<48)==(b0<48)
                                continuity=bool(prior_delivery and prior_delivery['target']==a0 and prior_delivery['stride']==q['primary'] and a0!=b0)
                                assert (band,continuity,band and not continuity)==(q['band_compatible'],q['continuation_required'],q['old_selected']);assert addr==(b0 if q['old_selected'] else a0)
                                m=next(r for r in deliveries if r['pair']==list(pair) and r['address']==addr and r['stride']==q['primary'] and r['source']['value']==v);assert m['target']==(addr+q['primary'])%92;deliveries.remove(m)
                                if addr>=48:assert any(r['writer']==uid and r['recipient']==child and r['ptr']==addr and r['source']==m['source'] for r in cpby[t])
                                out.append(dict(tick=t,pair=str(list(pair)),primary=a0,old=b0,actual=addr,band=band,continuity=continuity,old_selected=q['old_selected'],changed=addr!=a0,source_tick=m['source']['tick'],source_pc=m['source']['pc'],value=v))
                            mem[child][addr]=v
                        assert not queue
                    prev=actual
                assert not log.read() and not g.read() and prev==rows(cp)
            if i==len(bounds)-2:assert all(enc(_decode(dict(cp['payload']['pool_state']['items'])[k]))==enc(v) for k,v in e.items())
        assert not f.read()
    assert count==2*spec['budget'] and len(out)==len(e['compatibility_events'])
    births=lambda v:[r for r in v['events'] if r[0]=='BIRTH']; grants=lambda v:[r for r in v['delivery_events'] if r['kind']=='grant'];adv=lambda v:sum(r['kind']=='advance' for r in v['delivery_events']);fb=lambda v:sum(r['kind']=='consume' for r in v['feedback_events'])
    allv=(old,prior,e);matrix=[]
    ends=[rows(load(q)) for q in (P/'end.json.gz',B/'seg08/end.json.gz',O/'seg01/end.json.gz')]
    for uid in sorted(r[0] for r in ends[-1]):
        m=[next(r[3] for r in z if r[0]==uid) for z in ends];matrix.append(dict(uid=uid,mem=m,coverage=[sum(x is not None for x in z) for z in m],content=[sum(x is not None for x in z[:48]) for z in m],program=[sum(x is not None for x in z[48:]) for z in m],missing=[[i for i,x in enumerate(z) if x is None] for z in m],changes_vs_180=[sum(x!=y for x,y in zip(m[0],z)) for z in m]))
    role=contracts[(13,14)]['cells'];formation=[next(r for r in z['delivery_events'] if r['tick']==64579 and r['kind']=='advance') for z in allv]
    report=dict(steps=spec['budget'],attempt_done_rows=count,policy_verified=len(out),selected_old=sum(r['old_selected'] for r in out),changed=sum(r['changed'] for r in out),changed_by_pair=dict(Counter(r['pair'] for r in out if r['changed'])),band_reject=sum(not r['band'] for r in out),continuity_reject=sum(r['continuity'] for r in out),first_node_difference=first,different_node_ticks=diff,peak=max(peaks),births=[len(births(z)) for z in allv],birth_records_equal=all(births(z)==births(old) for z in allv),grants_equal=all(grants(z)==grants(old) for z in allv),roles_equal=all(z['production_role_events']==old['production_role_events'] for z in allv),resource_equal=all(z['resource_events']==old['resource_events'] for z in allv),advances=[adv(z) for z in allv],feedback=[fb(z) for z in allv],carry=[len(z['carry_events']) for z in allv],tokens=[[(r['tick'],r['token'][1]) for r in z['delivery_address_events']] for z in allv],formation_equal=all(z==formation[0] for z in formation),role_matches=[sum(m[i]==v for i,v in role) for m in matrix[-1]['mem']],terminal=[{k:v for k,v in r.items() if k!='mem'} for r in matrix],first_changed=next(r for r in out if r['changed']),boundary='Suffix candidate; two successful segments exact restore and matrix noninterference at execution. Local same-preimage choice not matched whole-trajectory ablation. External band/continuity admission, no new causal grant or birth; feedback regression persists.')
    write(T/'evidence185.json',report);write(T/'matrix185.json',matrix)
    with (T/'choices185.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
    with (O/'SHA256SUMS').open('w') as f:
        for q in sorted(O.rglob('*')):
            if q.is_file() and q.name!='SHA256SUMS':
                name=str(q.relative_to(O));b=q.read_bytes()
                if q.name in ('attempts.jsonl.gz','start.json.gz','end.json.gz'):name=name.removesuffix('.gz');b=gzip.decompress(b)
                f.write(H(b)+'  '+name+'\n')
    print(enc(report),flush=True)
if __name__=='__main__':main()
