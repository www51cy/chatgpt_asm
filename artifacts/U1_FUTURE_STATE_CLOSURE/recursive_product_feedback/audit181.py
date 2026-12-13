"""A's zero-step audit of both recovered arms. No independent D claim."""
from run181 import *
from checkpoint import _decode,_canonical_bytes
from collections import Counter
REC=T/'recovered181'
S=load(REC/'protocol.json')
assert S['budget']==1382 and S['start']==67797 and S['end']==68488
arms=('keep','recursive'); es=[]; ends=[]; frames=[]; stats=[]
for arm,cls in zip(arms,(ProductFeedbackConsumerPool,RecursiveProductFeedbackPool)):
    r=REC/arm;st=load(r/'status.json');assert st['state']=='COMPLETE' and st['attempted']==st['done']==691 and st['peak_slots']==3
    with gzip.open(r/'attempts.jsonl.gz','rt') as f:
        for t in range(S['start'],S['end']):assert json.loads(next(f))==['attempt',t] and json.loads(next(f))==['done',t]
        assert not f.read()
    with gzip.open(r/'states.jsonl.gz','rt') as f:
        fr=[json.loads(line) for line in f];assert len(fr)==691 and all(x[0]==i for i,x in enumerate(fr,S['start']))
    frames.append(fr);e=load(r/'events.json.gz');es.append(e);cp=load(r/'end.json.gz');s=_decode(verify_checkpoint(cp)['pool_state']);p=exact(cp,s,cls);assert p._next_tick==68488 and row(p)==fr[-1][1]
    for key,v in vars(p).items():
        if isinstance(v,list):assert enc(v)==enc(e[key]),key
    ends.append(p);stats.append(st)
assert _canonical_bytes(load(REC/'keep/end.json.gz'))==_canonical_bytes(load(RAW/'end.json.gz')) and enc(es[0])==enc(load(RAW/'events.json.gz'))
old,new=es; allrows=[]; summaries=[]
for arm,e in zip(arms,es):
    cs=[r for r in e['feedback_events'] if r['kind']=='capture'];us=[r for r in e['feedback_events'] if r['kind']=='consume'];xs=[r for r in e['feedback_events'] if r['kind']=='expire'];trace=e['trace'];adv=[r for r in e['delivery_events'] if r['kind']=='advance'];ws=[d for d in adv if 'feedback_product' in d['source']]
    seen=set();depths={};rows=[]
    def key(x):return (x['tick'],tuple(x['pair']),x['address'])
    def depth(x):
        prev=x['source'].get('feedback_product');return 1+depth(prev['product']) if prev else 0
    for c in cs:
        assert key(c) not in seen;seen.add(key(c));depths[key(c)]=depth(c)
        assert any(d['tick']==c['tick'] and d['pair']==c['pair'] and d['address']==c['address'] and d['source']==c['source'] for d in adv)
        assert c['trace_offset']<=len(trace) and any(t['tick']==c['tick'] and t['uid']==c['pair'][0] and t['child']==c['pair'][1] and t['op']==2 and t['arg']==0 and t['ptr']==c['address'] and t['reg']==c['value'] for t in trace[:c['trace_offset']])
        assert any(v['tick']==c['carry_tick'] and v['pair']==c['pair'] and v['token']==c['carry_token'] for v in e['carry_events'])
        if c.get('recapture'):
            h=c['source']['feedback_product'];assert h in us and h['result']==c['value'] and h['tick']<=c['tick'] and h['product']['tick']<c['tick']
    for u in us:
        c=u['product'];assert any({k:v for k,v in x.items() if k!='kind'}==c for x in cs)
        assert u['result']==combine(u['native'],c['value']) and u['extra_reads']==1 and c['tick']<u['tick']
        idx=[i for i,t in enumerate(trace) if t['tick']==u['tick'] and t['uid']==u['pair'][0] and t['op']==1 and t['pc']==u['pc'] and t['ptr']==u['ptr']]
        assert len(idx)==1 and c['trace_offset']<=idx[0]
        assert not any(t['op']==2 and t['arg']==0 and t['child']==c['pair'][1] and t['ptr']==c['address'] for t in trace[c['trace_offset']:idx[0]])
        hits=[d for d in ws if d['source']['feedback_product']==u];assert len(hits)==1
        d=hits[0];assert d['source']['value']==u['result'] and d['source']['tick']==u['tick']
        assert any(t['tick']==d['tick'] and t['uid']==d['pair'][0] and t['child']==d['pair'][1] and t['op']==2 and t['arg']==0 and t['ptr']==d['address'] and t['reg']==u['result'] for t in trace)
        for z in e['copy_checks']:
            if z['writer']==d['pair'][0] and z['recipient']==d['pair'][1] and z['tick']==d['tick'] and z['ptr']==d['address'] and z.get('source')==d['source']:assert not z['actual_read']
        rows.append(dict(arm=arm,pair=str(u['pair']),capture_tick=c['tick'],capture_address=c['address'],operand=c['value'],read_tick=u['tick'],native=u['native'],result=u['result'],write_tick=d['tick'],write_address=d['address'],recapture=bool(c.get('recapture')),ancestry_depth=depth(c),nonzero=u['native']!=u['result']))
    assert len({key(u['product']) for u in us})==len(us)
    allrows.extend(rows);summaries.append(dict(arm=arm,captures=len(cs),recaptures=sum(bool(x.get('recapture')) for x in cs),consumes=len(us),recapture_consumes=sum(bool(u['product'].get('recapture')) for u in us),composite_origin_consumes=sum('feedback_product' in u['product']['source'] for u in us),max_consumed_ancestry_depth=max(depth(u['product']) for u in us),nonzero_consumes=sum(u['result']!=u['native'] for u in us),extra_reads=sum(u['extra_reads'] for u in us),expires=len(xs),composite_deliveries=len(ws),all_deliveries=len(adv)))
# Compare actual production and terminal matrix, including coverage and role values.
B=lambda e:[x for x in e['events'] if x[0]=='BIRTH'];assert B(old)==B(new) and len(B(new))==13
post=lambda e:[v for v in e['trace'] if v['uid']==12 and v.get('child')==13 and v['op']==2 and v['arg']==0 and v['tick']>65254]
assert post(old)==post(new) and len(post(new))==39
adv=[ [r for r in e['delivery_events'] if r['kind']=='advance'] for e in es];assert len(adv[0])==len(adv[1])==1414
assert [(r['tick'],r['pair'],r['address']) for r in adv[0]]==[(r['tick'],r['pair'],r['address']) for r in adv[1]]
pairs=[r['pair'] for r in adv[1] if r['tick']>=S['start']];pair=tuple(pairs[-1]);pa,pb=[[r for r in a if tuple(r['pair'])==pair] for a in adv];assert len(pa)==len(pb)==90 and len({r['address'] for r in pb})==90
contracts=[next(r for r in e['production_role_events'] if r['kind']=='contract' and tuple(r['pair'])==pair) for e in es];assert contracts[0]==contracts[1]
M=[];oldnodes={n.uid:n for n in ends[0].nodes.values()};newnodes={n.uid:n for n in ends[1].nodes.values()};assert oldnodes.keys()==newnodes.keys()
for uid in sorted(oldnodes):
    a,b=oldnodes[uid].mem,newnodes[uid].mem
    M.append(dict(uid=uid,old=a,new=b,old_coverage=sum(x is not None for x in a),new_coverage=sum(x is not None for x in b),old_missing=[i for i,v in enumerate(a) if v is None],new_missing=[i for i,v in enumerate(b) if v is None],changed_cells=sum(v!=w for v,w in zip(a,b))))
m=next(x for x in M if x['uid']==pair[1]);role=[sum(z[i]==v for i,v in contracts[0]['cells']) for z in (m['old'],m['new'])]
forms=[[(r['tick'],r['token']) for r in e['delivery_address_events']] for e in es];assert forms[0]==forms[1]
# Ignore source provenance values when comparing executed opcode/address structure.
tracekey=lambda r:(r['tick'],r['uid'],r['pc'],r['op'],r['arg'],r['ptr'],r['child'])
trace_equal=[tracekey(r) for r in old['trace']]==[tracekey(r) for r in new['trace']]
assert new['flow_events']==old['flow_events']; assert new['resource_events']==old['resource_events']
slots=[sum(r['uid']==pair[1] for r in e['trace'])+sum(r['uid']==pair[1] for r in e['flow_events']) for e in es]
summary=dict(arms=summaries,matched_control_checkpoint='PASS',checkpoint_restore='PASS',matrix_noninterference='PASS',first_recursion=stats[1]['first_recursive_consume'],first_node_difference=stats[1]['first_state_difference'],matched_steps=691,new_recovery_steps=1382,original_interrupted_minimum_completed=S['failed_attempt_complete_pairs'],births=[13,13],birth_records_equal=True,postbirth_parent_writes=[39,39],deliveries=[1414,1414],final_pair=list(pair),final_pair_deliveries=[90,90],same_delivery_addresses_and_ticks=True,final_pair_value_changes=sum(a['source']['value']!=b['source']['value'] for a,b in zip(pa,pb)),role_contract_matches=role,role_contract_size=len(contracts[0]['cells']),content_coverage=[sum(x is not None for x in m[z][:48]) for z in ('old','new')],program_coverage=[sum(x is not None for x in m[z][48:]) for z in ('old','new')],final_child_slots=slots,token_identity_equal=True,token_count=len(forms[0]),trace_structure_equal=trace_equal,flow_events_equal=True,resource_events_equal=True,terminal=[{k:v for k,v in z.items() if k not in ('old','new')} for z in M],boundary='Fixed externally designed feedback recurrence. Checkpoint-matched candidate engineering trial, not independent full original-opening run, not same-candidate operand withdrawal, not independent D. No new production or organization identity demonstrated.')
write(T/'evidence181.json',summary);(T/'matrix181.json').write_text(json.dumps(M,ensure_ascii=False,indent=2)+'\n')
with (T/'feedback181.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(allrows[0]));w.writeheader();w.writerows(allrows)
print(json.dumps(summary,ensure_ascii=False,indent=2))
