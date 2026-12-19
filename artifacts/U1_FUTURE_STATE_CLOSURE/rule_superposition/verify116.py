"""Offline identity, real composition receipts and productive endpoints; no steps."""
from run116 import *
import csv,collections
from asm_core.state import unpack,flat,candidate_step
from engineering.candidates.u1_rule_superposition import response
p,start,fresh=prepare();assert start==read_checkpoint(O/'start.json')
R=[];E=[];T=[]
for d in (O,D):
    for l in (d/'SHA256SUMS').read_text().splitlines():
        h,f=l.split(maxsplit=1);assert H(d/f)==h,f
    r=json.loads((d/'summary.json').read_text());R.append(r);assert r['issued']==r['done']==end-cut and r['status']=='BUDGET_COMPLETE'
    with (d/'attempts.jsonl').open() as f:
        for i,t in enumerate(range(cut+1,end+1),1):assert json.loads(next(f))==['attempt',t,i] and json.loads(next(f))==['done',t,i]
        assert json.loads(next(f))==['end',end-cut,end-cut,'BUDGET_COMPLETE'] and not f.read()
    e=json.load(gzip.open(d/'events.json.gz'));E.append(e);s=dict(map(json.loads,gzip.open(d/'states.jsonl.gz','rt')));T.append(s);assert list(s)==list(range(cut+1,end+1)) and all(len(v)<=3 for v in s.values())
    cls=JointRuleResponsePool if d==O else AllocationRefusalPool;cp=read_checkpoint(d/'end.json');q=restore_checkpoint(fresh(cls),cp);rid=cp['payload']['run_id'];assert capture_checkpoint(q,run_id=rid)==cp and ns(q)==s[end]
    m,_=capture_node_tables(q,run_id=rid,tick=end);ids,mat=memory_rows_to_matrix(m);assert capture_checkpoint(q,run_id=rid)==cp and [list(v) for v in mat]==[x[3] for x in s[end]]
    if d==O:assert not q.joint_token
A,B=E;X,Y=T;node=lambda s,t,u:next(x for x in s[t] if x[0]==u)
checks={(x['tick'],x['writer'],x['recipient'],x['ptr']):x for x in A['copy_checks'] if x['actual_read']};tokens={};w=[];spec=S['inputs']['original'];tape=(ROOT/spec['path']).read_text()
for e in A['joint_events']:
    t=e['tick'];u,c=e['pair'];key=(u,c);when,i,v=e['token'];kind=e['kind']
    if kind=='capture':
        assert key not in tokens and when==t and i==(e['ptr']-48)%3 and node(X,t,u)[3][45+i]==v
        assert checks[t,u,c,e['ptr']]['source']['tick']==e['read_tick'] and node(X,t,c)[5] and node(X,t,u)[9]==c and node(X,t,c)[1]==u
        tokens[key]=e['token'];continue
    assert tokens.pop(key)==e['token'] and t==when+1
    assert node(X,when,c)[5] and node(X,when,u)[9]==c and node(X,when,c)[1]==u
    z=unpack(node(X,when,c)[3][:48]);out,o,n,terms=response(z,tape[t],i,v);joint=o is not None and n is not None and o!=n and terms[o]!=0 and terms[n]!=0
    assert joint==(kind=='compose')
    if not joint:assert e['reason']=='not_two_nonzero_routes';continue
    base=flat(candidate_step(z,tape[t]));a=14*i+6;b=42+i
    assert e['old_route']==o and e['new_route']==n and e['terms']==list(terms) and e['before']==[base[a],base[b]] and e['after']==[out[a],out[b]]
    assert tuple(node(X,t,c)[3][:48])==out and out[45:]==base[45:]
    only_old=response(z,tape[t],i,v,True,False)[0];only_new=response(z,tape[t],i,v,False,True)[0]
    assert only_old==base and only_old[a]!=out[a] and only_new[a]!=out[a]
    possible=[]
    for r in range(3):
        x=list(flat(z));x[45+i]=r;possible.append(flat(candidate_step(unpack(x),tape[t]))[a])
    w.append(dict(tick=t,pair=key,address=a,selector_address=b,old_rule=z.rule[i],extra=v,old_term=terms[o],new_term=terms[n],joint=out[a],old_only=only_old[a],new_only=only_new[a],single_rule_outputs=possible,unrepresentable=out[a] not in possible))
assert not tokens and [e['tick'] for e in w]==[3248,3352] and [e['unrepresentable'] for e in w]==[False,True]
first=next(t for t in X if X[t]!=Y[t]);assert first==3248 and sum(X[t]==Y[t] for t in X)==90
expected=json.loads(enc(Y[first]));n=next(x for x in expected if x[0]==2);n[3][20]=n[3][43]=0;assert X[first]==expected
metrics=[];matrix=[]
for name,s,e,bt in [('candidate',X,A,6093),('control',Y,B,5198)]:
    birth=next(x for x in e['events'] if x[0]=='BIRTH');assert birth[:5]==['BIRTH',bt,2,3,3] and node(s,bt,3)[5] and node(s,bt,3)[3][48:]==birth[5]
    full=next(t for t,ns0 in s.items() if any(n[0]==3 and all(v is not None for v in n[3]) for n in ns0));z=[x for x in e['copy_checks'] if x['actual_read'] and x['writer']==2 and x['recipient']==3 and x['tick']<=bt]
    se=next(x for x in e['trace'] if x['tick']==bt and x['uid']==2 and x['op']==4)
    metrics.append(dict(arm=name,births=[x[:5] for x in e['events'] if x[0]=='BIRTH'],allocations=[x for x in e['events'] if x[0]=='ALLOC'],full=full,birth_pc=se['pc'],prebirth_validated=len(z),prebirth_addresses=len({x['ptr'] for x in z}),checks=sum(x['actual_read'] and x['writer']!=x['recipient'] for x in e['copy_checks']),pending_carries=len(e['rule_carries']),coverage=sum(x['kind']=='advance' for x in e['coverage_events']),address_consumes=sum(x['kind']=='consume' for x in e['address_events']),terminal=[[x[0],x[1],x[5],sum(v is not None for v in x[3][:48]),sum(v is not None for v in x[3][48:])] for x in s[end]]))
    for t in (3248,3352,bt,end):
        for x in s[t]:matrix.append([name,t,x[0],x[1],x[5],x[6],*x[3][45:48],sum(v is not None for v in x[3][:48]),sum(v is not None for v in x[3][48:])])
assert metrics[0]['prebirth_validated']==26 and metrics[0]['prebirth_addresses']==17 and metrics[1]['prebirth_validated']==70 and metrics[1]['prebirth_addresses']==44
assert all(e['pair']==[1,2] for e in A['joint_events']) and metrics[0]['full']==6090 and metrics[1]['full']==4904
# Track inherited completion opcode continuously, not merely the birth PC.
assert p.nodes[2].mem[72:76]==[1,1,1,1]
assert any(x['tick']==2478 and x['uid']==1 and x['address']==72 and (x['old'],x['new'])==(0,1) for x in p.generic_writes)
assert any(x['tick']==2812 and (x['writer'],x['recipient'],x['ptr'])==(1,2,72) and x['actual_read'] and x['source']['tick']==2810 and x['source']['value']==1 for x in p.copy_checks)
assert any(x[0]=='BIRTH' and x[1:5]==(3157,1,2,2) and x[5][24:26]==(1,1) for x in p.events)
assert all(node(X,t,2)[3][72:74]==[1,1] for t in range(cut+1,6094))
assert not any(x['uid']==2 and x['address'] in (72,73) and x['changed'] and x['tick']<=6093 for x in A['generic_writes'])
assert not any(x['recipient']==2 and x['ptr'] in (72,73) and x['changed'] and x['tick']<=6093 for x in A['provenance'])
seals=[x for x in A['trace'] if x['uid']==2 and x['pc']==6 and x['op']==4 and x['tick']<=6093];assert len(seals)==238 and sum(x['child']==3 for x in seals)==169 and seals[-1]['tick']==6093
assert node(X,4554,2)[3][72:76]==[1,1,1,1] and node(X,4555,2)[3][72:76]==[1,1,1,2]
assert node(X,6093,3)[3][72:76]==[0,0,2,0] and not any(x['writer']==3 and x['recipient']!=3 and x['actual_read'] for x in A['copy_checks'])
inherit=dict(parent_gate=2478,verified_transfer=2812,birth=3157,first_seal=seals[0]['tick'],productive_seal=6093,dispatches=len(seals),dispatches_with_child=169,opcode_continuous=True,argument_change=4555,successor_word=node(X,6093,3)[3][72:76],successor_actual_crossnode_checks=0)
f=json.loads((P/'fixture116.json').read_text());assert f['isa_slots']==6 and f['artificial_dynamics_updates']==3 and f['control']['content']==f['removal']['content']
with (P/'matrix116.csv').open('w',newline='') as f:
    writer=csv.writer(f,lineterminator='\n');writer.writerow(['arm','tick','uid','parent','live','pc','r45','r46','r47','content_filled','program_filled']);writer.writerows(matrix)
print(enc(dict(steps=end-cut,offline_steps=0,attempt_rows=4*(end-cut)+2,fixture_slots=6,artificial_dynamics_updates=3,events=dict(collections.Counter(x['kind'] for x in A['joint_events'])),witnesses=w,inheritance=inherit,first_diff=first,equal_node_rows=90,arms=metrics,matrix_rows=len(matrix))))
