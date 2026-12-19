"""Prove and check the finite pointer reset obstruction from actual ledgers."""
import json,gzip
from pathlib import Path
from checkpoint import _decode
T=Path(__file__).resolve().parent; A=T/'run177'; B=T.parent/'waiting_source_writer/run173'
def load(p):return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes())
def main():
    a,b=load(B/'events.json.gz'),load(A/'events.json.gz'); tokens=load(T/'audit177.json')['token_rows']; rows=[]
    assert len(a['flow_events'])==len(b['flow_events']) and len(a['trace'])==len(b['trace'])
    assert a['delivery_events']==b['delivery_events'] and a['copy_checks']==b['copy_checks'] and a['provenance']==b['provenance']
    for t in tokens:
        uid=t['pair'][0];when=t['consume_tick']; i=next(i for i,f in enumerate(b['flow_events']) if f['uid']==uid and f['tick']==when and f['op']==3 and f['next_ptr']==t['native'])
        native=a['flow_events'][i];assert native==b['flow_events'][i]
        later=[(j,f) for j,f in enumerate(b['flow_events'][i+1:],i+1) if f['uid']==uid and f['op']==3 and f['arg']==2]
        reset=None
        if later:
            j,f=later[0]; old=a['flow_events'][j]
            # Same content-dependent NEXT result, different incoming ptr.
            assert f['tick']==old['tick'] and f['pc']==old['pc'] and f['next_ptr']==old['next_ptr'] and f['ptr']!=old['ptr']
            reset=dict(tick=f['tick'],pc=f['pc'],old_input=old['ptr'],new_input=f['ptr'],common_result=f['next_ptr'])
        supplies=[s for s in b['delivery_events'] if s['kind']=='advance' and s['pair']==t['pair'] and s['source']['tick']>when]
        next_supply=min((s['source']['tick'] for s in supplies),default=None)
        if reset:assert next_supply is not None and reset['tick']<=next_supply
        else:assert next_supply is None
        rows.append(dict(formation=t['formation'],consume=when,reset=reset,next_delivery_source=next_supply))
    x,y=load(B/'end.json.gz'),load(A/'end.json.gz'); u,v=_decode(x['payload']['pool_state']),_decode(y['payload']['pool_state'])
    differences=[]
    for z,w in zip(x['payload']['nodes'],y['payload']['nodes']):
        n,m=_decode(z),_decode(w);assert n['uid']==m['uid'];differences.extend(dict(uid=n['uid'],field=k,old=n[k],new=m[k]) for k in n if n[k]!=m[k])
    result=dict(reset_count=sum(r['reset'] is not None for r in rows),terminal_unconsumed_count=sum(r['reset'] is None for r in rows),identical_delivery_events=True,identical_copy_checks=True,identical_provenance=True,changed_old_event_keys=[k for k in a if a[k]!=b[k]],changed_pool_fields=sorted(k for k in u.keys()|v.keys() if u.get(k)!=v.get(k)),changed_node_fields=differences,rng_equal=x['payload']['rng_state']==y['payload']['rng_state'],rows=rows)
    (T/'washout177.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
