"""Offline lineage, dispatch, matrix and refusal evidence; no machine steps."""
import collections,csv,gzip,json
from run112 import P,ROOT,D,START,J,S,cut,end,out,H,enc,prepare,read_checkpoint,restore_checkpoint,capture_checkpoint,AllocationRefusalPool,capture_node_tables,memory_rows_to_matrix
for l in (out/'SHA256SUMS').read_text().splitlines():
    h,f=l.split(maxsplit=1);assert H(out/f)==h,f
p,start=prepare();assert start==read_checkpoint(out/'start.json')
r=json.loads((out/'summary.json').read_text());n=r['done'];assert r['issued']==n==end-cut and r['status']=='BUDGET_COMPLETE'
with (out/'attempts.jsonl').open() as f:
    for i,t in enumerate(range(cut+1,end+1),1):assert json.loads(next(f))==['attempt',t,i] and json.loads(next(f))==['done',t,i]
    assert json.loads(next(f))==['end',n,n,'BUDGET_COMPLETE'] and not f.read()
X=dict(map(json.loads,gzip.open(out/'states.jsonl.gz','rt')));Y=dict((t,n) for t,n in map(json.loads,gzip.open(D/'states.jsonl.gz','rt')) if cut<=t<=end)
assert list(X)==list(range(cut+1,end+1)) and all(len(v)<=3 for v in X.values()) and len(Y)==n+1
A=json.load(gzip.open(out/'events.json.gz'));B=json.load(gzip.open(D/'events.json.gz'))
def node(rows,t,u):return next((x for x in rows[t] if x[0]==u),None)
def trace(e,u,lo,hi):return [x for x in e['trace'] if x['uid']==u and lo<=x['tick']<=hi]
def opcode(n,pc):return 3*n[3][48+4*pc]+n[3][49+4*pc]
assert node(Y,cut,2)[3][72:76]==[1,1,1,1]
# Factual episode: all 536 opportunities stalled on ALLOC, no PC6 dispatch before the opcode loss.
assert all(opcode(node(Y,t,2),6)==4 for t in range(cut,3695)) and opcode(node(Y,3695,2),6)==5
bt=trace(B,2,3159,3694);assert len(bt)==536 and all(x['op']==0 and x['pc']==1 for x in bt)
br={(x['tick'],x['uid']):x for x in B['resource_events']};assert all(br[x['tick'],2]['occupancy']==3 and not br[x['tick'],2]['events'] and len(Y[x['tick']])==3 and node(Y,x['tick'],2)[6]==1 for x in bt)
assert not any(x['pc']==6 for x in trace(B,2,cut+1,3694))
assert any(x['tick']==3695 and x['uid']==2 and x['address']==73 and x['old']==1 and x['new']==2 for x in B['generic_writes'])
assert any(x['tick']==2812 and x['writer']==1 and x['recipient']==2 and x['ptr']==72 and x['new']==1 for x in B['provenance'])
assert all(opcode(node(X,t,2),6)==4 for t in range(cut+1,3378)) and opcode(node(X,3378,2),6)==7
assert any(x['tick']==3378 and x['uid']==2 and x['address']==72 and x['old']==1 and x['new']==2 for x in A['generic_writes'])
inherited=[x for x in trace(A,2,cut+1,3377) if x['pc']==6 and x['op']==4];assert len(inherited)==20 and inherited[0]['tick']==3164 and inherited[-1]['tick']==3373 and all(x['child']==-1 for x in inherited)
for e,lo,hi in ((B,3158,3694),(A,3158,3377)):
    assert not any(x['uid']==2 and x['address'] in (72,73) and x['changed'] and lo<=x['tick']<=hi for x in e['generic_writes'])
    assert not any(x['recipient']==2 and x['ptr'] in (72,73) and x['changed'] and lo<=x['tick']<=hi for x in e['provenance'])
# Actual denial receipts, no extra node or ISA slot; no observer ledger used as input.
tr={(x['tick'],x['uid']):x for x in A['trace']};res={(x['tick'],x['uid']):x for x in A['resource_events']}
for x in A['refusal_events']:
    t,u=x['tick'],x['uid'];z=tr[t,u];assert z['op']==0 and z['pc']==x['pc'] and x['next_pc']==(x['pc']+1)%11 and x['occupancy']==3 and node(X,t,u)[6]==x['next_pc']
    assert res[t,u]['occupancy']==3 and not res[t,u]['events']
assert len(A['refusal_events'])==948 and len({(x['tick'],x['uid']) for x in A['refusal_events']})==948
# Exact final checkpoint and read-only matrix.
cp=read_checkpoint(out/'end.json');spec=S['inputs']['original'];tape=(ROOT/spec['path']).read_text();q=restore_checkpoint(AllocationRefusalPool(S['shared']['seed'],capacity=3,ttl=40000,budget=len(tape),input_law='widened',reference=False,input_tape=tape),cp);assert capture_checkpoint(q,run_id='112-end')==cp
assert dict(cp['payload']['pool_state']['items'])['denials']-dict(start['payload']['pool_state']['items'])['denials']==948
m,_=capture_node_tables(q,run_id='112-end',tick=end);ids,mat=memory_rows_to_matrix(m);assert capture_checkpoint(q,run_id='112-end')==cp and [list(v) for v in mat]==[x[3] for x in X[end]]
metrics=[];matrix=[]
for name,rows,e,bt,c,pc in [('control',Y,B,26245,4,0),('candidate',X,A,5198,3,5)]:
    born=next(x for x in e['events'] if x[0]=='BIRTH' and x[1]==bt);assert born[2:4]==[2,c] and node(rows,bt,c)[5] and node(rows,bt,c)[3][48:]==born[5] and all(v is not None for v in node(rows,bt,c)[3])
    se=next(x for x in trace(e,2,bt,bt) if x['op']==4);assert se['pc']==pc and se['child']==c
    checks=[x for x in e['copy_checks'] if x['writer']==2 and x['recipient']==c and x['actual_read'] and cut<x['tick']<=bt]
    carry=[x for x in e['rule_carries'] if tuple(x[1])==(2,c) and cut<x[0]<=bt]
    births=[x[:5] for x in e['events'] if x[0]=='BIRTH' and cut<x[1]<=end]
    metrics.append(dict(arm=name,birth=bt,child=c,birth_pc=pc,program_trits=[born[5].count(v) for v in range(3)],validated=len(checks),postbirth_validated=sum(x['writer']==2 and x['recipient']==c and x['actual_read'] and bt<x['tick']<=end for x in e['copy_checks']),addresses=len({x['ptr'] for x in checks}),rule_carries=len(carry),births=births,coverage=sum(x['kind']=='advance' and cut<x['tick']<=end for x in e['coverage_events']),address_consumes=sum(x['kind']=='consume' and cut<x['tick']<=end for x in e['address_events'])))
    for label,t in [('birth',bt),('end',end)]:
        for x in rows[t]:matrix.append([name,label,t,x[0],x[5],sum(v is not None for v in x[3][:48]),sum(v is not None for v in x[3][48:]),x[3][72],x[3][73]])
assert metrics[0]['validated']==0 and metrics[1]['validated']==70 and metrics[1]['postbirth_validated']==217 and metrics[1]['addresses']==44 and metrics[1]['rule_carries']==3
# Later birth used a distinct, newly gate-formed word, not the inherited PC6 episode.
assert opcode(node(X,5192,2),5)==1 and opcode(node(X,5193,2),5)==4
assert any(x['tick']==5193 and x['uid']==2 and x['address']==68 and x['old']==0 and x['new']==1 for x in A['generic_writes'])
assert any(x['tick']==22595 and x['uid']==2 and x['address']==48 and x['old']==0 and x['new']==1 for x in B['generic_writes'])
with (P/'matrix112.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['arm','boundary','tick','uid','live','content_filled','program_filled','cell72','cell73']);w.writerows(matrix)
f=json.loads((P/'fixture112.json').read_text());assert f['isa_slots']==5 and f['control']['pc']==0 and f['candidate']['pc']==1
print(enc(dict(steps=n,attempt_rows=2*n+1,offline_steps=0,control_stall=536,control_inherited_seals=0,control_loss=3695,candidate_inherited_seals=len(inherited),candidate_first_seal=3164,candidate_loss=3378,candidate_inherited_seals_with_child=0,refusals=948,first_refusal=A['refusal_events'][0],arms=metrics,matrix_rows=len(matrix))))
