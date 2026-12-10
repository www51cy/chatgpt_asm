"""Offline check of §83 natural arms, raw hashes and fixture; zero steps."""
import collections,gzip,hashlib,itertools,json
from pathlib import Path
p=Path(__file__).resolve().parent;root=p.parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
P=json.loads((p/'protocol83.json').read_text())
for f,h in P['source_sha256'].items():assert H((root/f).read_bytes())==h
out={}
for arm,base in [('original',p.parent/'resource_composition/run78'),('reversed',p.parent/'organization_expression/candidate')]:
    a=p/arm; result=[];events=[]
    assert H((root/P['inputs'][arm]['path']).read_bytes())==P['inputs'][arm]['sha256']
    for d in (a,base):
        for line in (d/'SHA256SUMS').read_text().splitlines():
            h,f=line.split();assert H((d/f).read_bytes())==h,(d,f)
        r=json.loads((d/'result.json').read_text());result.append(r)
        assert r['done']==r['issued']==68488 and r['status']=='BUDGET_COMPLETE'
        for file,key in [('states.jsonl.gz','states_hash'),('events.json.gz','events_hash')]:assert H(gzip.open(d/file).read())==r[key]
        events.append(json.load(gzip.open(d/'events.json.gz')))
        with (d/'attempts.jsonl').open() as f:
            for t in range(68488):
                assert json.loads(next(f))==dict(event='attempt',tick=t,n=t+1)
                assert json.loads(next(f))==dict(event='done',tick=t,n=t+1)
            assert json.loads(next(f))==dict(event='arm_end',status='BUDGET_COMPLETE',issued=68488,done=68488);assert not f.read()
    n=0
    with gzip.open(a/'states.jsonl.gz','rt') as f,gzip.open(base/'states.jsonl.gz','rt') as g:
        for l,r in itertools.zip_longest(f,g):
            assert l==r and l is not None
            t,nodes=json.loads(l);assert t==n and len(nodes)<=3;n+=1
    assert n==68488
    A,B=events; act=A.pop('relation_branch_events');assert A==B
    flow={(x['tick'],x['uid']):x for x in A['flow_events'] if x['op']==7}
    branch={(x[0],x[1]):x for x in A['branches']}
    counts=collections.Counter()
    for e in act:
        k=e['tick'],e['uid'];f=flow[k];b=branch[k]
        assert e['relation_hit']==(e['reg']==e['value']) and e['native_hit']==(e['reg']==0)
        assert f['pc']==e['pc'] and f['ptr']==e['ptr'] and f['arg']==e['arg'] and f['next_pc']==e['next_pc']
        assert b[2]==e['relation_hit'] and b[3]==e['arg']
        assert e['next_pc']==(e['pc']+1+(e['arg'] if e['relation_hit'] else 0))%11
        counts[str((e['reg'],e['value']))]+=1
    assert result[0]['births']==result[1]['births']
    out[arm]=dict(ticks=n,old_ledgers_equal=len(B),state_hash=result[0]['states_hash'],event_hash=result[0]['events_hash'],activations=len(act),different_predicates=sum(x['native_hit']!=x['relation_hit'] for x in act),operand_pairs=dict(counts),uids=dict(collections.Counter(x['uid'] for x in act)),births=[x[:5] for x in result[0]['births']],checks=len(A['copy_checks']),actual_reads=sum(x['actual_read'] for x in A['copy_checks']),blocks=len(A['blocks']),first_activation=act[0] if act else None,last_activation=act[-1] if act else None)
e=json.load(gzip.open(p/'reversed/events.json.gz')); r=json.loads((p/'reversed/result.json').read_text())
t=out['reversed']['first_activation']['tick']; prior=next(x for x in e['copy_checks'] if x['writer']==3 and x['recipient']==5 and x['actual_read'])
assert prior['tick']<t and prior['ptr']==50 and prior['source']['value']==0
out['reversed']['prior_validated_transfer']=prior
out['reversed']['blocks_uid3_after_first']=sum(x['tick']>=t and x['uid']==3 for x in e['blocks'])
out['reversed']['births_after_first']=[x[:5] for x in e['events'] if x[0]=='BIRTH' and x[1]>=t]
out['reversed']['terminal_fills']=[[n[0],n[5],sum(v is not None for v in n[3])] for n in r['terminal']]
f=json.loads((p/'fixture83.json').read_text());arms=['control','candidate','relation_removal','material_change'];assert [f[x]['pc'] for x in arms]==[4,6,4,4] and all(f[x]['reg']==1 for x in arms)
assert f['isa_slots']==16 and f['machine_steps']==0
print(json.dumps(dict(arms=out,fixture_slots=16,fixture_pcs=[f[x]['pc'] for x in arms],raw_hashes_verified=True,attempt_rows=4*(2*68488+1),full_machine_steps=0),sort_keys=True,separators=(',',':')))
