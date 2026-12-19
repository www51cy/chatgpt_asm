"""Zero-step comparison of finite product withdrawal arms, including latent builder state."""
from run186 import *
from checkpoint import _decode,_canonical_bytes

def nodes(cp):return {_decode(n)['uid']:_decode(n) for n in verify_checkpoint(cp)['nodes']}
def pool(cp):return _decode(verify_checkpoint(cp)['pool_state'])
def projection(e):return [(r['tick'],r['uid'],r['pc'],r['op'],r['arg'],r['ptr'],r['child']) for r in e['trace']]
def token(e):return [(x['tick'],x['pair'],x['token']) for x in e['delivery_address_events']]
def carry(e):return [{k:v for k,v in x.items() if k!='source'} for x in e['carry_events']]
def advances(e):return [r for r in e['delivery_events'] if r['kind']=='advance']
def main():
    spec=load(P); assert H((T/'run186.py').read_bytes())==spec['runner']; old=load(RAW/'events.json.gz'); bcp=load(O/'keep/end.json.gz'); b=load(O/'keep/events.json.gz'); assert enc(b)==enc(old) and _canonical_bytes(bcp)==_canonical_bytes(load(RAW/'end.json.gz'))
    bn=nodes(bcp);bs=pool(bcp); out=[]; count=0; matrices=[]; rows=[]
    for arm in ['keep',*map(str,CUTS)]:
        d=O/arm;st=load(d/'status.json');start=load(d/'start.json.gz');cp=load(d/'end.json.gz');s=pool(cp);ns=nodes(cp);e=load(d/'events.json.gz');assert all(enc(s[k])==enc(v) for k,v in e.items());assert cp['payload']['next_tick']==END
        if arm!='keep':
            c=load(O/'keep'/f'cut{arm}.json.gz');x=pool(c);y=pool(start);p=x.pop('feedback_products'); assert len(p)==1 and next(iter(p.values()))['tick']==int(arm) and y.pop('feedback_products')=={} and x==y and c['payload']['nodes']==start['payload']['nodes'] and c['payload']['rng_state']==start['payload']['rng_state']
        with gzip.open(d/'attempts.jsonl.gz','rt') as f,gzip.open(d/'states.jsonl.gz','rt') as g:
            for t in range(st['start'],END):assert json.loads(next(f))==['attempt',t] and json.loads(next(f))==['done',t]; q=json.loads(next(g));assert q[0]==t;count+=2
            assert not f.read() and not g.read()
        assert q[1]==[[n[k] for k in ('uid','parent','gen','mem','born','live','pc','ptr','reg','child','halt','fault')] for n in ns.values()]
        a0,a1=advances(b),advances(e);assert [(r['tick'],r['pair'],r['address'],r['target'],r['stride']) for r in a0]==[(r['tick'],r['pair'],r['address'],r['target'],r['stride']) for r in a1]
        assert token(b)==token(e) and carry(b)==carry(e) and projection(b)==projection(e) and b['flow_events']==e['flow_events'] and b['resource_events']==e['resource_events'] and b['events']==e['events']
        assert [(r['tick'],r['next_pc']) for r in b['relation_branch_events']]==[(r['tick'],r['next_pc']) for r in e['relation_branch_events']]
        vd=[dict(tick=x['tick'],address=x['address'],before=x['source']['value'],after=y['source']['value']) for x,y in zip(a0,a1) if x['source']['value']!=y['source']['value']]
        md=[dict(uid=i,address=j,before=a,after=z) for i in bn for j,(a,z) in enumerate(zip(bn[i]['mem'],ns[i]['mem'])) if a!=z]
        bd=[dict(tick=x['tick'],before=x['relation_hit'],after=y['relation_hit'],next_pc=x['next_pc']) for x,y in zip(b['relation_branch_events'],e['relation_branch_events']) if x['relation_hit']!=y['relation_hit']]
        builders0=bs['relation_builders'];builders1=s['relation_builders'];delta=[]
        for k in builders0.keys()|builders1.keys():
            for j in builders0.get(k,{}).keys()|builders1.get(k,{}).keys():
                x=builders0.get(k,{}).get(j);y=builders1.get(k,{}).get(j)
                if x!=y:delta.append(dict(pair=list(k),address=j,before=x,after=y))
        # Same max candidate at the actual endpoint, not a birth or future equivalence theorem.
        z=builders1[(13,14)]; winner=max((when,ptr,src,stride) for ptr,(when,src,stride) in z.items())
        out.append(dict(arm=arm,steps=st['steps'],node_difference_ticks=st['different_node_ticks'],first_difference=st['first_difference'],births=sum(r[0]=='BIRTH' for r in e['events']),advances=len(a1),tokens=len(token(e)),carry=len(carry(e)),feedback=sum(r['kind']=='consume' for r in e['feedback_events']),value_differences=vd,material_differences=md,branch_predicate_differences=bd,builder_differences=delta,endpoint_builder_max=winner,nonlist_pool_differences=sorted(k for k in bs if not isinstance(bs[k],list) and bs[k]!=s[k]),execution_structure_equal=True,token_identity_equal=True,carry_without_source_equal=True,resource_flow_equal=True,branch_next_pc_equal=True))
        matrices.append(dict(arm=arm,nodes=[dict(uid=i,memory=n['mem']) for i,n in ns.items()]));rows.extend(dict(arm=arm,**r) for r in vd)
    assert count==2*spec['budget'];assert [len(x['material_differences']) for x in out]==[0,0,1,1];assert len({tuple(x['endpoint_builder_max']) for x in out})==1
    report=dict(protocol=spec,attempt_done_rows=count,arms=out,keep_exact_checkpoint_and_all_ledgers='PASS',scope='Same fixed physics, one-time product-record withdrawal, finite observed output equality not complete future equivalence. Relation builder is executable state; endpoint max is a static conditional candidate, not an actual new grant. No independent D or new machine candidate.')
    write(T/'evidence186.json',report);write(T/'matrix186.json',matrices)
    with (T/'contribution186.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=['arm','tick','address','before','after']);w.writeheader();w.writerows(rows)
    with (O/'SHA256SUMS').open('w') as f:
        for q in sorted(O.rglob('*')):
            if q.is_file() and q.name!='SHA256SUMS':
                name=str(q.relative_to(O));v=q.read_bytes()
                if q.name.endswith('.json.gz') and q.name!='events.json.gz' or q.name=='attempts.jsonl.gz':name=name.removesuffix('.gz');v=gzip.decompress(v)
                f.write(f'{H(v)}  {name}\n')
    print(enc(report),flush=True)
if __name__=='__main__':main()
