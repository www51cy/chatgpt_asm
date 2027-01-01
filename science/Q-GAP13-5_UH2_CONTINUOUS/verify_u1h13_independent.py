"""D: read committed snapshots only. No runner, transition or candidate import."""
import json, gzip, hashlib, sys
from pathlib import Path
from collections import defaultdict
root=Path(__file__).resolve().parents[2]
a=next((root/'artifacts').glob('U1H13_*'))
sys.path.insert(0,str(root/'bases/U1-R/src'))
from u1r import relations as R, state as S, resources as B
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(S.enc(x)).hexdigest()
def canon(x):return json.loads(json.dumps(x))
def images(rs):return canon([vars(r) for r in sorted(rs,key=lambda r:(r.actor,r.address))])
def rows(x):return tuple(map(tuple,x))
def read(p):
    with gzip.open(p) as f:return [json.loads(l) for l in f]
p=json.loads((a/'u1h13_pins.json').read_text())
gfile=root/'artifacts/U1_R_G1/world.jsonl.gz'
for f,h in p['sources'].items():assert sha(root/f)==h
for f,key in [(gfile,'g1'),(a/'candidate/candidate_ord3.py','candidate'),(a/'U1H13_PREREGISTRATION.md','contract'),(a/'u1h13_runner.py','runner')]:assert sha(f)==p[key+'_sha256']
ledger=a/'u1h13_events.jsonl.gz'
result=a/'u1h13_result.json'
assert sha(ledger)==json.loads(result.read_text())['matrix']['ledger_sha256']=='d3564f1dc70b8d2fe24d53226ff5544190dde5912b00d9db1f4cf067eae1b84c'
assert sha(result)=='7135cd2a9834ad6e2c474714b2edf0b8b8cbf399141c0030a7ee3e40f988b7a5'
g=read(gfile); records=read(ledger)
ev={(r['arm'],r['step']):r['event'] for r in records}
assert len(ev)==len(records)==24
base,act,ctrl='baseline_current','candidate_ord_actual','candidate_ord_oldword_control'
out=[]
for arm in (base,act,ctrl):
    prev=g[232]['image']
    for s in range(6):
        e=ev[arm,s]; b=prev['base']; post=e['image']; t=e['tick']
        assert digest(prev)==e['before'] and digest(post)==e['after']
        assert t==42018+s==b['tick'] and b['cursor']==1+s and e['token']==b['tape'][b['cursor']]
        assert e['history']==prev['history'] and post['history']==e['pre_rel']
        X=rows(e['pre_rel']); H=rows(e['history']); occ=e['occupied'];active=e['active']
        assert active==[1] and occ==[0,1] and not e['age_releases']
        assert S.legal(X,t) and S.legal(H,t)
        # Check archived input and gate edits against pre_rel, without re-evaluating the input physics.
        edits={}
        for j,k,u,v in e['input_changes']:
            assert b['rows'][j][9+k]==u
            edits[j,9+k]=v
        for j,k,u,v in e['gate']:
            assert k>=48 and b['rows'][j][9+k]==u
            edits[j,9+k]=v
            if u!=v and b['rows'][j][1]==3:edits.update({(j,1):2,(j,8):0})
        assert S.patch(rows(b['rows']),edits)==X
        windows=range(0,92,4)
        old=[r for k in windows if (r:=R.derive(X,1,k,t,occ,active)) is not None]
        assert images(old)==e['offered']
        eligible=[r for r in old if r.writes and any(H[j][k]!=X[j][k] for j,k in set(dict(r.reads))|{(1,0)})]
        assert images(eligible)==e['activated']
        Y,acc,conf,status=R._compose_derived(X,eligible,t)
        assert status==e['status']=='COMMIT' and canon(conf)==e['conflict']
        final=Y; kept=list(acc); extra=0; attempts=[]; clash={}; applied=False
        if arm==base:
            for field in ('tick','before','after','status','accepted','offered','relation_changes','pre_rel','activation','conflict','cost','image'):
                assert e[field]==g[233+s][field],field
        else:
            assert images(acc)==e['first_pass_accepted']
            changed=[k for k in windows if X[1][9+k:13+k]!=Y[1][9+k:13+k]]
            assert changed==[z['window'] for z in e['ord_proposed']['raw_word_changes']]
            extra=len(windows)
            for k in changed:
                assert X[1][1]==2 and Y[1][1]==3
                basis={(1,1):2}
                if arm==ctrl:basis.update({(1,f):X[1][f] for f in range(9+k,13+k)})
                audit={}; Q=S.patch(Y,basis)
                r=R.derive(Q,1,k,t,occ,active,audit=audit)
                extra+=1+(len(r.reads) if r else 0)
                att=e['ord_proposed']['attempts'][len(attempts)]
                assert att['derived_kind']==(r.kind if r else None)
                assert att['derived_writes']==canon(r.writes if r else [])
                attempts.append(dict(window=k,kind=att['derived_kind'],consumed=audit['consumed'],old_only=audit['old_only']))
                if arm==ctrl or s==2:
                    assert not r or r.word!=Y[1][9+k:13+k]
                    continue
                assert r and r.word==Y[1][9+k:13+k] and r.writes
                retain=[z for z in acc if z.address!=k and (1,1) not in dict(z.writes)]
                for (f,v),rd in zip(r.reads,att['read_sources'],strict=True):
                    assert rd['consumed']==(f in dict(audit['consumed']))
                    assert list(f)==rd['field'] and rd['value']==v
                    writers=[z for z in acc if f in dict(z.writes)] if f!=(1,1) else []
                    assert rd['producers']==['S1:1:'+str(z.address) for z in writers]
                    assert all(z in retain and dict(z.writes)[f]==v for z in writers)
                    if not writers:assert X[f[0]][f[1]]==v
                values=defaultdict(set)
                for z in retain+[r]:
                    for f,v in z.writes:values[f].add(v)
                values[1,1].add(2);values[1,8].add(0)
                clash={str(f):sorted(v) for f,v in values.items() if len(v)>1}
                assert not clash and not e['ord_ordered_chains']
                assert r.kind=='LOAD' and dict(audit['consumed'])[1,38]==0 and dict(audit['consumed'])[1,11]==1
                assert dict(audit['old_only'])=={(1,4):1}
                assert dict(r.writes)=={(1,4):1} and any(z.address==60 and z.writes==r.writes for z in retain)
                closure=sum(1+len(z.reads)+len(z.writes) for z in retain+[r])
                assert closure==e['ord_closure_cost']
                assert len(e['ord_proposed']['staged_versions'])==6
                extra+=closure+6+2
                Y=S.patch(X,{f:next(iter(v)) for f,v in values.items()})
                assert S.legal(Y,t)
                acc=retain+[r]
            assert e['ord_committed']['applied']==(arm==act and s==1)
            assert extra==e['ord_extra_cost']
        assert images(acc)==e['accepted']
        assert canon(Y)==post['base']['rows']
        cost=B.work_cost(active,occ,e['token'],windows)+612+sum(1+len(r.reads) for r in old)+extra
        assert cost==e['cost'] and post['base']==dict(b,tick=t+1,cursor=b['cursor']+1,credit=S.GRANT-cost,rows=canon(Y))
        if arm==act:
            silent=ev[act+'_record_false',s]
            assert silent['after']==e['after'] and silent['rows']==canon(Y)
        out.append(dict(arm=arm,tick=t,attempts=attempts,cost=cost,accepted=len(acc),firstfill=e["firstfill"],word28=[X[1][37:41],Y[1][37:41]],S=Y[1][1]))
        prev=post
assert g[232]['segment']=='store/writer/segments/000000714273-000000714544.jsonl.gz'
import ast
def extract(path,name,ns):
    fn=next(n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name==name)
    exec(compile(ast.Module(body=[fn],type_ignores=[]),str(path),'exec'),ns)
    return ns[name]
from types import SimpleNamespace
for s in range(6):
    assert all(ev[ctrl,s][k]==ev[base,s][k] for k in ('accepted','pre_rel'))
    assert ev[ctrl,s]['image']['base']['rows']==ev[base,s]['image']['base']['rows']
ns={'defaultdict':defaultdict,'C':3,'st':S}
for name in ['_preimage_map','validate_global_sources','resolve_ordered_field_writes','commit_probe']:
    extract(a/'candidate/candidate_ord3.py',name,ns)
probe=ns['commit_probe']
controls=extract(a/'u1h13_runner.py','provenance_negative_controls',{'cand':SimpleNamespace(commit_probe=probe)})(g[232]['image']['base']['rows'])
assert len(controls)==5 and all(x['rejected'] for x in controls.values())
# Logical probe only. Combine an archived ZERO0 reader with a hypothetical
# intermediate P0 version. No transition or reachability claim.
h9=next((root/'artifacts').glob('U1H9_*/u1h9_events.jsonl.gz'))
assert sha(h9)=='b7f04f5ce9aaa4443699bbb0c515d3221040322f6c3f8d8b4a06b619bd68a867'
old=read(h9)[0]['event']; X9=rows(old['pre_rel']); au={}
z=R.derive(S.patch(X9,{(1,2):30}),1,12,old['tick'],old['occupied'],old['active'],audit=au)
assert z.kind=='ZERO0' and (1,2) not in dict(au['consumed']) and dict(au['old_only'])[1,2]==30
entries=[dict(id='P',stage=1,reads=[dict(field=[1,2],value=X9[1][2],source='pre',producers=[])],writes=[[[1,2],30]]),
         dict(id='Z',stage=2,reads=[dict(field=f,value=v,source='stage1' if f==(1,2) else 'pre',producers=['P'] if f==(1,2) else []) for f,v in z.reads],writes=z.writes)]
before=probe(X9,entries,{},old['tick'])
for rd in entries[1]['reads']:rd['consumed']=rd['field'] in dict(au['consumed'])
after=probe(X9,entries,{},old['tick'])
assert not before['committed'] and not after['committed']
assert all(not ev[act,s]['ord_ordered_chains'] for s in range(6))
assert all(not ev[act,s]['allocation'] and not ev[act,s]['seal'] for s in range(6))
def getrows(arm,s):return ev[arm,s]['image']['base']['rows']
diff=[[[j,k,x,y] for j in range(3) for k,(x,y) in enumerate(zip(getrows(base,s)[j],getrows(act,s)[j])) if x!=y] for s in range(6)]
assert diff[1]==[[1,1,3,2]]
trace=[]
for s,k in [(1,60),(2,56)]:
    e=ev[act,s]; audit={}
    r=R.derive(rows(e['pre_rel']),1,k,e['tick'],e['occupied'],e['active'],audit=audit)
    assert images([r])[0] in e['accepted']
    trace.append(dict(tick=e['tick'],window=k,consumed=audit['consumed'],writes=r.writes))
assert dict(trace[0]['consumed'])[1,38]==1
assert dict(trace[1]['consumed'])[1,4]==1 and dict(trace[1]['writes'])[0,9]==1
assert getrows(base,2)[0][9]==3 and getrows(act,2)[0][9]==1
assert all(not ev[act,s]['accepted'] for s in (3,4,5))
holes=[getrows(act,s)[0][9:101].count(3) for s in range(6)]
assert holes==[92,91,90,90,90,90]
assert ev[act,5]['image']['base']['cursor']==7
print(json.dumps(dict(reviewed='c453c5067416fe65c91eaff138e78847f3eca6e6',new_transitions=0,events=out,record_false_matches=6,controls=controls,missing_flag_rejected=not before['committed'],explicit_false_rejected=not after['committed'],ordered_chains=0,trace=trace,child_holes=holes,baseline_actual_diff=diff),indent=2))
