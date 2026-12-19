"""Read-only lineage/provenance and sealed-suffix acceptance; zero machine steps."""
import csv, gzip, json
from collections import Counter
from pathlib import Path
from checkpoint import verify_checkpoint
from engineering.candidates.u1_effective_source_inheritance import effective_source_address
P=Path(__file__).resolve().parent; A=P/'run161/opening'; B=P.parent/'witnessed_writer_handoff/run159/candidate'
load=lambda p: json.loads(gzip.decompress(p.read_bytes()))
def states(p):
    with gzip.open(p,'rt') as f: return dict(map(json.loads,f))
def main():
    e,f=load(A/'events.json.gz'),load(B/'events.json.gz'); s,t=states(A/'states.jsonl.gz'),states(B/'states.jsonl.gz')
    assert len(t)==3679 and all(s[k]==v for k,v in t.items())
    old=dict(verify_checkpoint(load(B/'start.json.gz'))['pool_state']['items']); offsets={}
    assert set(e)==set(f)
    for k,v in f.items():
        q=old[k]; n=len(q['items']) if isinstance(q,dict) else len(q)
        assert e[k][n:n+len(v)]==v,k
        offsets[k]=dict(start_offset=n,matched_records=len(v),remaining=len(e[k])-n-len(v))
    births=[x for x in e['events'] if x[0]=='BIRTH']; by_uid={}
    for i,x in enumerate(e['trace']): by_uid.setdefault(x['uid'],[]).append((i,x))
    materials=[]
    with (P/'lineage161.csv').open('w',newline='') as out:
        w=csv.writer(out); w.writerow(['birth_tick','producer','child','address','write_tick','source_tick','source_pc','source_op','source_address','source_value','birth_value','same_address'])
        for _,tick,u,v,gen,program in births:
            node=next(n for n in s[tick] if n[0]==v); assert node[3][48:]==program
            final={x['ptr']:x for x in e['copy_checks'] if x['writer']==u and x['recipient']==v and x['tick']<=tick and x['ptr']>=48}
            nvalid=nsame=nload=0
            for a in range(48,92):
                x=final[a]; src=x['source']; adr=effective_source_address(x,e['trace']); assert adr is not None
                hits=[(i,y) for i,y in by_uid[u] if y['tick']==x['tick'] and y['op']==2 and y['arg']==0 and y['ptr']==a and y['child']==v]; (wi,hit),=hits
                read=[(i,y) for i,y in by_uid[u] if i<wi and y['op'] in (1,6)]; ri,r=read[-1]
                assert (r['tick'],r['pc'],r['op'],r['ptr'])==(src['tick'],src['pc'],src['op'],src['ptr'])
                z=[y for y in e['provenance'] if y['writer']==u and y['recipient']==v and y['tick']==x['tick'] and y['ptr']==a]; proof,=z
                assert proof['selfwrite']==0 and src['value']==hit['reg']==proof['new']==node[3][a]
                assert x['tick']<=tick
                nvalid+=1; nsame+=adr==a; nload+=src['op']==6
                w.writerow([tick,u,v,a,x['tick'],src['tick'],src['pc'],src['op'],adr,src['value'],node[3][a],adr==a])
            materials.append(dict(tick=tick,parent=u,child=v,source_backed=nvalid,same_address=nsame,load_backed=nload,filled=sum(x is not None for x in node[3])))
    org=[]
    for x in e['organization_events']:
        if x['kind']!='grant': continue
        uid=x['uid']; releases=[z for z in e['organization_events'] if z['uid']==uid and z['kind']=='release' and z['tick']>=x['tick']]; rel=releases[0]['tick'] if releases else None
        routes=[z for z in e['organization_events'] if z['uid']==uid and z['kind']=='route' and z['tick']>=x['tick'] and (rel is None or z['tick']<=rel)]
        allocations=[z[:5] for z in e['events'] if z[0]=='ALLOC' and z[2]==uid and z[1]>=x['tick'] and (rel is None or z[1]<=rel)]
        org.append(dict(uid=uid,grant=x['tick'],roles=x['roles'],routes=[r['tick'] for r in routes],allocations=allocations,release=rel))
    grants=[x for x in e['delivery_events'] if x['kind']=='grant']; advances=[x for x in e['delivery_events'] if x['kind']=='advance']; w=[x for x in e['writer_handoff_events'] if x['kind']=='witness']
    assert len(grants)==2 and len(advances)==92 and len(w)==1 and len({x['address'] for x in advances})==92
    last=grants[-1]; uid=last['uid']; writes=[x for x in e['trace'] if x['uid']==uid and x['op']==2 and x['pc']==w[0]['writer_pc']]; refusals=[x for x in e['refusal_events'] if x['uid']==uid]
    assert len(writes)==5 and all(x['child']==-1 for x in writes) and len(refusals)==12 and all(x['occupancy']==3 for x in refusals)
    assert not any(x['pair'][0]==uid for x in advances)
    res=dict(common_states=len(t),matched_ledger_families=len(offsets),matched_ledger_records=sum(z['matched_records'] for z in offsets.values()),suffix_offsets=offsets,materials=materials,source_backed_total=sum(z['source_backed'] for z in materials),same_address_total=sum(z['same_address'] for z in materials),organizations=org,delivery_grants=grants,delivery_advance_count=len(advances),delivery_addresses=len({x['address'] for x in advances}),writer_witness=w[0],descendant_writes=len(writes),descendant_full_refusals=len(refusals),descendant_delivery_consumption=0,extra_machine_steps=0)
    (P/'lineage161.json').write_text(json.dumps(res,ensure_ascii=False,sort_keys=True,indent=2)+'\n'); print(json.dumps({k:v for k,v in res.items() if k!='suffix_offsets'},ensure_ascii=False,sort_keys=True))
if __name__=='__main__': main()
