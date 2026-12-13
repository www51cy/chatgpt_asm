"""Zero-step exact recurrence and control-structure comparison from actual arms."""
from run181 import *
p=T/'recovered181';o,n=[load(p/a/'events.json.gz') for a in ('keep','recursive')]
U=[x for x in n['feedback_events'] if x['kind']=='consume'];D=[x for x in n['delivery_events'] if x['kind']=='advance' and 'feedback_product' in x['source']];O={(x['tick'],tuple(x['pair']),x['address']):x for x in o['delivery_events'] if x['kind']=='advance'}
assert len(U)==len(D)==65
r=U[0]['product']['value'];init=r;native_equal=0;src_equal=0
for i,(u,d) in enumerate(zip(U,D)):
    assert u==d['source']['feedback_product'] and u['product']['value']==r
    r=(r+u['native'])%3;assert r==u['result']==d['source']['value']
    if i:assert u['product']['tick']==D[i-1]['tick'] and u['product']['address']==D[i-1]['address']
    a=O[(d['tick'],tuple(d['pair']),d['address'])]['source'];native=(a.get('feedback_product') or {}).get('native',a['value']);native_equal+=native==u['native'];src_equal+=all(a[k]==d['source'][k] for k in ('tick','op','pc','ptr'))
assert all({k:v for k,v in x.items() if k!='source'}=={k:v for k,v in y.items() if k!='source'} for x,y in zip(o['carry_events'],n['carry_events']))
res={'recurrence_steps':len(U),'direct_product_chain_links':len(U)-1,'initial_operand':init,'sum_native':sum(x['native'] for x in U),'terminal_residue':r,'matched_native_values':native_equal,'matched_source_identity':src_equal,'formula':'r_n = (b_0 + sum_{i=1}^n a_i) mod 3','scope':'Fixed realized input and source sequence; value recurrence only, not a theorem about full future state.'}
x,y=o['relation_branch_events'],n['relation_branch_events'];res.update(relation_branch_count=len(x),native_hit_changes=sum(a['native_hit']!=b['native_hit'] for a,b in zip(x,y)),relation_hit_changes=sum(a['relation_hit']!=b['relation_hit'] for a,b in zip(x,y)),next_pc_changes=sum(a['next_pc']!=b['next_pc'] for a,b in zip(x,y)),certified_copy_checks=[sum(q['actual_read'] for q in z['copy_checks']) for z in (o,n)])
(T/'recurrence181.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n');print(enc(res))
