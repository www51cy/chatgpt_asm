"""Offline identity, actual live rule carries, first causal state difference and production."""
from run115 import *
import csv,collections
from asm_core.state import candidate_step,flat,unpack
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
    cls=LiveRuleCarryPool if d==O else AllocationRefusalPool;cp=read_checkpoint(d/'end.json');q=restore_checkpoint(fresh(cls),cp);rid=cp['payload']['run_id'];assert capture_checkpoint(q,run_id=rid)==cp and ns(q)==s[end]
    m,_=capture_node_tables(q,run_id=rid,tick=end);ids,mat=memory_rows_to_matrix(m);assert capture_checkpoint(q,run_id=rid)==cp and [list(v) for v in mat]==[x[3] for x in s[end]]
A,B=E;X,Y=T
node=lambda s,t,u:next(x for x in s[t] if x[0]==u)
checks={(x['tick'],x['writer'],x['recipient'],x['ptr']):x for x in A['copy_checks'] if x['actual_read']}
carry=A['live_rule_carries'];assert len(carry)==34 and {(x['writer'],x['recipient']) for x in carry}=={(1,2)}
for e in carry:
    t,u,c,a,r=e['tick'],e['writer'],e['recipient'],e['ptr'],e['rule'];assert r==45+(a-48)%3 and e['old']!=e['new']
    z=checks[t,u,c,a];assert z['source']['tick']==e['read_tick'] and node(X,t,c)[5] and node(X,t,u)[9]==c and node(X,t,c)[1]==u
    assert node(X,t,c)[3][r]==node(X,t,u)[3][r]==e['new']
    assert any(x['tick']==t and x['uid']==u and x['op']==2 and x['ptr']==a and x['child']==c for x in A['trace'])
assert X[3158]==Y[3158] and sum(X[t]==Y[t] for t in X)==1
first=carry[0];assert first['tick']==3159
expected=json.loads(enc(Y[3159]));next(x for x in expected if x[0]==2)[3][47]=1;assert X[3159]==expected
spec=S['inputs']['original'];tape=(ROOT/spec['path']).read_text();a,b=[list(flat(candidate_step(unpack(node(s,3159,2)[3][:48]),tape[3160]))) for s in (X,Y)]
assert a==node(X,3160,2)[3][:48] and b==node(Y,3160,2)[3][:48]
assert [i for i,(v,w) in enumerate(zip(a,b)) if v!=w]==[34,44,47]
assert not any(e['tick']==3160 and e['uid']==2 for e in A['generic_writes']);gate=[e for e in B['generic_writes'] if e['tick']==3160 and e['uid']==2];assert len(gate)==1 and (gate[0]['address'],gate[0]['old'],gate[0]['new'])==(79,0,2)
# Tick-end eligibility screen of sealed old continuation is not slot-preimage certification.
screen=[]
for z in B['copy_checks']:
    t,u,c,a=z['tick'],z['writer'],z['recipient'],z['ptr'];ns0={x[0]:x for x in Y[t]}
    if z['actual_read'] and u!=c and u in ns0 and c in ns0 and ns0[c][5] and ns0[u][9]==c and ns0[c][1]==u:
        r=45+(a-48)%3;screen.append(ns0[u][3][r]!=ns0[c][3][r])
assert len(screen)==268 and sum(screen)==170
metrics=[];matrix=[]
for name,s,e in [('candidate',X,A),('control',Y,B)]:
    z=[x for x in e['copy_checks'] if x['actual_read'] and x['writer']!=x['recipient']]
    b=[x[:5] for x in e['events'] if x[0]=='BIRTH'];al=[x for x in e['events'] if x[0]=='ALLOC']
    metrics.append(dict(arm=name,births=b,allocations=al,checks=len(z),pending_carries=len(e['rule_carries']),address_consumes=sum(x['kind']=='consume' for x in e['address_events']),refusals=len(e['refusal_events']),terminal=[[x[0],x[1],x[5],sum(v is not None for v in x[3][:48]),sum(v is not None for v in x[3][48:])] for x in s[end]]))
    for t in (3159,3160,end):
        for x in s[t]:matrix.append([name,t,x[0],x[1],x[5],x[6],*x[3][45:48],sum(v is not None for v in x[3][:48]),sum(v is not None for v in x[3][48:])])
assert metrics[0]['births']==[] and metrics[1]['births']==[['BIRTH',5198,2,3,3]] and metrics[0]['allocations']==[['ALLOC',3901,0,3]]
f=json.loads((P/'fixture115.json').read_text());assert f['isa_slots']==6 and [f[x]['rule'] for x in ('control','candidate','nonreciprocal')]==[2,1,2]
with (P/'matrix115.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['arm','tick','uid','parent','live','pc','r45','r46','r47','content_filled','program_filled']);w.writerows(matrix)
print(enc(dict(steps=end-cut,offline_steps=0,attempt_rows=4*(end-cut)+2,fixture_slots=6,screen_live_checks=len(screen),screen_rule_differences=sum(screen),live_carries=len(carry),first_carry=first,last_carry=carry[-1],first_diff=3159,first_pure_diff=[34,44,47],old_gate_at3160=79,equal_node_rows=1,arms=metrics,matrix_rows=len(matrix))))
