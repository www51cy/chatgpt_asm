"""D: read committed snapshots only. No runner, transition or candidate import."""
import json, gzip, hashlib, sys
from pathlib import Path
from collections import defaultdict
root=Path(__file__).resolve().parents[2]

sys.path.insert(0,str(root/'bases/U1-R/src'))
from u1r import relations as R, state as S, resources as B
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(S.enc(x)).hexdigest()
def canon(x):return json.loads(json.dumps(x))
def images(rs):return canon([vars(r) for r in sorted(rs,key=lambda r:(r.actor,r.address))])
def rows(x):return tuple(map(tuple,x))
def read(p):
    with gzip.open(p) as f:return [json.loads(l) for l in f]
import ast
def extract(path,name,ns):
    fn=next(n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name==name)
    exec(compile(ast.Module(body=[fn],type_ignores=[]),str(path),'exec'),ns)
    return ns[name]
from types import SimpleNamespace
base,act,ctrl,q='baseline_current','candidate_ord_actual','candidate_ord_oldword_control','candidate_ord_qual_only'
gfile=root/'artifacts/U1_R_G1/world.jsonl.gz'
g=read(gfile)
report={'reviewed':'83b3263c07ef5d4b63bde175539fdccbab285b68','new_transitions':0}
for num,idx,n,start,cursor in [(14,233,6,42019,2),(15,44,3,40966,5)]:
    a=next((root/'artifacts').glob(f'U1H{num}_*'))
    cand=a/f'candidate/candidate_ord{num-10}.py'
    stem=f'u1h{num}'
    v='_v2' if num==15 else ''
    runner=a/(stem+'_runner'+v+'.py')
    p=json.loads((a/(stem+'_pins'+v+'.json')).read_text())
    for f,h in p['sources'].items():assert sha(root/f)==h
    for f,key in [(gfile,'g1'),(cand,'candidate'),(a/f'U1H{num}_PREREGISTRATION.md','contract'),(runner,'runner')]:assert sha(f)==p[key+'_sha256']
    ledger=a/(stem+v+'_events.jsonl.gz')
    result=a/(stem+v+'_result.json')
    assert sha(ledger)==json.loads(result.read_text())['matrix']['ledger_sha256']
    records=read(ledger)
    ev={(r['arm'],r['step']):r['event'] for r in records}
    arms=[base,act,ctrl]+([q] if num==15 else [])
    assert len(ev)==len(records)==n*(len(arms)+1)
    out=[]
    for arm in arms:
        prev=g[idx]['image']
        for s in range(n):
            e=ev[arm,s]; b=prev['base']; post=e['image']; t=e['tick']
            assert digest(prev)==e['before'] and digest(post)==e['after']
            assert t==start+s==b['tick'] and b['cursor']==cursor+s and e['token']==b['tape'][b['cursor']]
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
                    assert e[field]==g[idx+1+s][field],field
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
                    if arm==ctrl or r is None:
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
                    if arm==q:
                        acc=retain
                        assert not e['ord_committed']['new_accepted']
                    else:acc=retain+[r]
                    if num==15:
                        assert dict(audit['consumed'])[1,2]==30 and r.kind=='NEXT0'
                        if arm==act:
                            assert clash=={'(1, 2)':[30,31]}
                            values[1,2]={31}
                        else:values[1,2]={30}
                    else:
                        assert not clash and r.kind=='LOAD' and dict(audit['old_only'])=={(1,4):1}
                    assert all(len(vs)==1 for vs in values.values())
                    Y=S.patch(X,{f:next(iter(vs)) for f,vs in values.items()})
                    assert S.legal(Y,t)
                    closure=sum(1+len(z.reads)+len(z.writes) for z in acc)
                    assert e['ord_closure_cost']==closure
                    extra+=closure+len(e['ord_proposed']['staged_versions'])+2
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
    ns={'defaultdict':defaultdict,'C':3,'st':S}
    for name in ['_preimage_map','validate_global_sources','resolve_ordered_field_writes','commit_probe']:
        extract(cand,name,ns)
    controls=extract(runner,'provenance_negative_controls',{'cand':SimpleNamespace(commit_probe=ns['commit_probe'])})(g[idx]['image']['base']['rows'])
    assert len(controls)==5 and all(x['rejected'] for x in controls.values())
    def post(arm,s):return ev[arm,s]['image']['base']['rows']
    assert all(post(ctrl,s)==post(base,s) and ev[ctrl,s]['accepted']==ev[base,s]['accepted'] for s in range(n))
    oldnum=13 if num==14 else 12
    prior=next((root/'artifacts').glob(f'U1H{oldnum}_*/u1h{oldnum}_events.jsonl.gz'))
    assert sha(prior)==('d3564f1dc70b8d2fe24d53226ff5544190dde5912b00d9db1f4cf067eae1b84c' if num==14 else 'd30856211142840f533b83199afa11eaedc244c5240a7e0a41f5d79f79f91cf5')
    oldev={(d['arm'],d['event']['tick']):d['event'] for d in read(prior)}
    matches=[e['after']==oldev[arm,e['tick']]['after'] for (arm,s),e in ev.items() if (arm,e['tick']) in oldev]
    print(num,len(matches),sum(matches),file=sys.stderr)
    rec=report[str(num)]=dict(events=out,controls=controls,ledger=sha(ledger),result=sha(result),overlap=len(matches),same_digest=sum(matches))
    if num==14:
        assert all(not ev[act,s]['ord_ordered_chains'] for s in range(n))
        assert post(act,1)[0][9]==1 and post(base,1)[0][9]==3
        continue
    def delta(x,y):return [[j,k,u,v] for j in range(3) for k,(u,v) in enumerate(zip(x[j],y[j])) if u!=v]
    rec['rows_actual_qual']=[delta(post(act,s),post(q,s)) for s in range(n)]
    assert rec['rows_actual_qual'][1]==[[1,2,31,30]]
    assert delta(ev[act,2]['pre_rel'],ev[q,2]['pre_rel'])==[[1,2,31,30]]
    assert ev[act,2]['history']==ev[q,2]['history']
    for arm,pointer in [(act,31),(q,30)]:
        e=ev[arm,2]; readers=[]
        for z in e['accepted']:
            au={}
            r=R.derive(rows(e['pre_rel']),1,z['address'],e['tick'],e['occupied'],e['active'],audit=au)
            if dict(au['consumed']).get((1,2))==pointer:readers.append((r.address,r.kind,r.writes))
        assert [z[0] for z in readers]==[4,32,52,56,76]
        assert e['firstfill']==[[0,pointer,0]] and post(arm,2)[0][9:101].count(3)==90
        rec[arm]=readers
print(json.dumps(report,indent=2))
