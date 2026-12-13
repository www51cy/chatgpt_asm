"""Zero-machine-step manager audit of actual §180 ledgers, not independent D."""
import csv,gzip,json,sys
from pathlib import Path
T=Path(__file__).resolve().parent;P=T.parent/'productive_contribution_carry'; O=P/'run178'; N=T/'run180'
sys.path.insert(0,str(P));from run178 import exact,row,enc,load,H,write
from checkpoint import _canonical_bytes,_decode,verify_checkpoint,capture_checkpoint
from engineering.candidates.u1_productive_contribution_carry import ProductiveContributionCarryPool
from engineering.candidates.u1_product_feedback_consumer import ProductFeedbackConsumerPool,combine

def manifest(root):
    n=0
    for line in (root/'SHA256SUMS').read_text().splitlines():
        sha,name=line.split(None,1);p=root/name
        assert H(p.read_bytes() if p.exists() else gzip.decompress((root/(name+'.gz')).read_bytes()))==sha,name;n+=1
    return n
assert manifest(O)==manifest(N)==7
x,y=[load(p/'events.json.gz') for p in (O,N)]; S=load(N/'status.json');assert S['state']=='COMPLETE' and S['done']==S['attempted']==68488 and S['peak_slots']<=3
for p in (O,N):
    with gzip.open(p/'attempts.jsonl.gz','rt') as f:
        for t in range(68488):assert json.loads(next(f))==['attempt',t] and json.loads(next(f))==['done',t]
        assert not f.read()

captures=[r for r in y['feedback_events'] if r['kind']=='capture'];consumes=[r for r in y['feedback_events'] if r['kind']=='consume'];expires=[r for r in y['feedback_events'] if r['kind']=='expire']
assert len(captures)==S['feedback_captures'] and len(consumes)==S['feedback_consumes']
# Full states: first divergence must follow a genuine consume; collect final matrices.
first=None;firstmem=None;prior=0;slots={};oldnode=newnode=None
with gzip.open(O/'states.jsonl.gz','rt') as f,gzip.open(N/'states.jsonl.gz','rt') as g:
    for t in range(68488):
        a,b=json.loads(next(f)),json.loads(next(g));assert a[0]==b[0]==t
        assert len(b[1])<=3
        if a==b:prior+=1
        elif first is None:first=t
        if [(n[0],n[3]) for n in a[1]]!=[(n[0],n[3]) for n in b[1]] and firstmem is None:firstmem=t
        oldnode,newnode=a[1],b[1]
    assert not f.read() and not g.read()
assert first==S['first_state_difference']
assert first is None or consumes and first>=consumes[0]['tick']
# Source and WRITE audit: full physical provenance, not inferred from cursor.
trace=y['trace']; advances=[r for r in y['delivery_events'] if r['kind']=='advance'];oldadv=[r for r in x['delivery_events'] if r['kind']=='advance']
for r in captures:
    assert any(d['tick']==r['tick'] and d['pair']==r['pair'] and d['address']==r['address'] and d['source']==r['source'] for d in advances)
    assert any(c['tick']==r['carry_tick'] and c['pair']==r['pair'] and c['token']==r['carry_token'] for c in y['carry_events'])
    assert any(t['uid']==r['pair'][0] and t['tick']==r['tick'] and t['op']==2 and t['arg']==0 and t['child']==r['pair'][1] and t['ptr']==r['address'] and t['reg']==r['value'] for t in trace)
for r in consumes:
    p=r['product']; assert any({k:v for k,v in c.items() if k!='kind'}==p for c in captures)
    assert r['result']==combine(r['native'],p['value']) and r['extra_reads']==1
    assert any(t['uid']==r['pair'][0] and t['tick']==r['tick'] and t['op']==1 and t['pc']==r['pc'] and t['ptr']==r['ptr'] for t in trace)
    assert p['tick']<=r['tick']
rows=[];compwrites=[d for d in advances if 'feedback_product' in d['source']]
for d in compwrites:
    s=d['source'];r=s['feedback_product'];assert r in consumes and s['value']==r['result'] and s['tick']==r['tick']
    assert any(t['uid']==d['pair'][0] and t['tick']==d['tick'] and t['op']==2 and t['arg']==0 and t['child']==d['pair'][1] and t['ptr']==d['address'] and t['reg']==s['value'] for t in trace)
    # Any composite-source program copy is not falsely certified as a native same-address READ.
    for c in y['copy_checks']:
        if c['writer']==d['pair'][0] and c['recipient']==d['pair'][1] and c['tick']==d['tick'] and c['ptr']==d['address'] and c.get('source')==s:assert not c['actual_read']
    olds=[o for o in oldadv if o['tick']==d['tick'] and o['pair']==d['pair']]
    rows.append(dict(product_tick=r['product']['tick'],product_address=r['product']['address'],product_value=r['product']['value'],read_tick=r['tick'],read_pc=r['pc'],read_ptr=r['ptr'],native_value=r['native'],joint_value=r['result'],write_tick=d['tick'],write_address=d['address'],write_value=s['value'],old_value=olds[0]['source']['value'] if len(olds)==1 else None,old_address=olds[0]['address'] if len(olds)==1 else None,pair=str(d['pair'])))
# Check terminal states against checkpoint envelope; complete class restoration and matrix observation noninterference.
for root,last,cls in ((O,oldnode,ProductiveContributionCarryPool),(N,newnode,ProductFeedbackConsumerPool)):
    cp=load(root/'end.json.gz');s=_decode(verify_checkpoint(cp)['pool_state']);p=exact(cp,s,cls);assert row(p)==last;assert p._next_tick==68488
# Full actual BIRTH records and original postbirth parent WRITE receipts.
birth=lambda e:[v for v in e['events'] if v[0]=='BIRTH']
oldb,newb=birth(x),birth(y);preserved=sum(a==b for a,b in zip(oldb,newb));post=lambda e:[v for v in e['trace'] if v['uid']==12 and v.get('child')==13 and v['op']==2 and v['arg']==0 and v['tick']>65254]
oldpost,newpost=post(x),post(y)
matrix=[];oldnodes={n[0]:n for n in oldnode};newnodes={n[0]:n for n in newnode}
for uid in sorted(oldnodes.keys()|newnodes.keys()):
    a=oldnodes.get(uid);b=newnodes.get(uid);o=a[3] if a else None;n=b[3] if b else None
    matrix.append(dict(uid=uid,old=o,new=n,old_coverage=sum(x is not None for x in o) if o else None,new_coverage=sum(x is not None for x in n) if n else None,old_missing=[i for i,x in enumerate(o) if x is None] if o else None,new_missing=[i for i,x in enumerate(n) if x is None] if n else None,changed_cells=sum(v!=w for v,w in zip(o,n)) if o and n else None))
summary=dict(raw_manifests=[7,7],attempt_rows=136976,done=S['done'],peak_slots=S['peak_slots'],terminal_restore='PASS',first_consume=S['first_consume'],first_node_difference=first,first_material_difference=firstmem,same_node_rows=prior,feedback_captures=len(captures),feedback_consumes=len(consumes),feedback_expires=len(expires),nonzero_product_consumes=sum(r['native']!=r['result'] for r in consumes),extra_reads=sum(r['extra_reads'] for r in consumes),composite_deliveries=len(compwrites),matched_composite_deliveries=sum(r['old_value'] is not None for r in rows),changed_matched_delivery_values=sum(r['old_value'] is not None and r['old_value']!=r['write_value'] for r in rows),births=[len(oldb),len(newb)],births_exact_prefix=preserved,old_births=[r[:5] for r in oldb],new_births=[r[:5] for r in newb],postbirth_parent_writes=[len(oldpost),len(newpost)],postbirth_parent_writes_equal=oldpost==newpost,old_deliveries=len(oldadv),new_deliveries=len(advances),native_child_slots={str(u):sum(r['uid']==u for r in y['trace'])+sum(r['uid']==u for r in y['flow_events']) for u in set(newnodes)-{11,13}},terminal=[{k:v for k,v in m.items() if k not in ('old','new')} for m in matrix],first_product=consumes[0] if consumes else None,first_composite_write=rows[0] if rows else None)
# Integrate explicit productive-pair acceptance and recursive boundary.
pa=[d for d in oldadv if d['pair']==[13,14]];pb=[d for d in advances if d['pair']==[13,14]]
assert len(pa)==len(pb)==len({d['address'] for d in pa})==len({d['address'] for d in pb})==90
assert [(d['tick'],d['address']) for d in pa]==[(d['tick'],d['address']) for d in pb]
assert sum(d['source']['value']!=e['source']['value'] for d,e in zip(pa,pb))==7
contract=next(r for r in y['production_role_events'] if r['kind']=='contract' and r['pair']==[13,14]);assert contract==next(r for r in x['production_role_events'] if r['kind']=='contract' and r['pair']==[13,14])
for m in matrix:
    if m['uid']==14:assert all(m['old'][i]==v==m['new'][i] for i,v in contract['cells'])
assert all(a==b for a,b in zip(oldb,newb)) and len(oldb)==len(newb)==13 and oldpost==newpost
assert [r for r in x['trace'] if r['tick']<S['first_consume']]==[r for r in y['trace'] if r['tick']<S['first_consume']]
assert [r for r in x['copy_checks'] if r['tick']<S['first_consume']]==[r for r in y['copy_checks'] if r['tick']<S['first_consume']]
# The actual READ/WRITE value join, not a reconstruction from terminal state.
assert all(r['native_value']==r['old_value'] and r['write_address']==r['old_address'] for r in rows)
new_forms=y['delivery_address_events'];old_forms=x['delivery_address_events'];assert [(r['tick'],r['token']) for r in old_forms]==[(r['tick'],r['token']) for r in new_forms]
feedback_forms=[dict(tick=r['tick'],token=r['token'],source_tick=r['source']['tick'],result=r['source']['value']) for r in new_forms if 'feedback_product' in r['source']]
summary.update(final_pair_deliveries=[len(pa),len(pb)],final_pair_distinct=[len({d['address'] for d in pa}),len({d['address'] for d in pb})],final_pair_program_deliveries=[sum(d['address']>=48 for d in z) for z in (pa,pb)],role_contract_matches=[len(contract['cells']),len(contract['cells'])],feedback_formed_address_tokens=feedback_forms,token_identity_equal=True,preconsume_trace_copy_equal=True,direct_reconsume_of_composite_product=sum('feedback_product' in r['source'] for r in captures),boundary='Engineering candidate: material feedback changes actual READ/WRITE values; same address tokens, no additional production, no direct recapture of composite output; no matched within-candidate operand withdrawal, no independent D audit.')
write(T/'evidence180.json',summary);(T/'matrix180.json').write_text(json.dumps(matrix,indent=2)+'\n')
with (T/'feedback180.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]) if rows else ['product_tick']);w.writeheader();w.writerows(rows)
print(json.dumps(summary,ensure_ascii=False,indent=2))
