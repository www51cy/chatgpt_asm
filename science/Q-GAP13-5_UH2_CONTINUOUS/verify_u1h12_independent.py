"""D: read committed snapshots only. No runner, transition or candidate import."""
import json, gzip, hashlib, sys
from pathlib import Path
from collections import defaultdict
root=Path(__file__).resolve().parents[2]
a=next((root/'artifacts').glob('U1H12_*'))
sys.path.insert(0,str(root/'bases/U1-R/src'))
from u1r import relations as R, state as S, resources as B
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(S.enc(x)).hexdigest()
def canon(x):return json.loads(json.dumps(x))
def images(rs):return canon([vars(r) for r in sorted(rs,key=lambda r:(r.actor,r.address))])
def rows(x):return tuple(map(tuple,x))
def read(p):
    with gzip.open(p) as f:return [json.loads(l) for l in f]
p=json.loads((a/'u1h12_pins.json').read_text())
gfile=root/'artifacts/U1_R_G1/world.jsonl.gz'
for f,h in p['sources'].items():assert sha(root/f)==h
for f,key in [(gfile,'g1'),(a/'candidate/candidate_ord2.py','candidate'),(a/'U1H12_PREREGISTRATION.md','contract'),(a/'u1h12_runner.py','runner')]:assert sha(f)==p[key+'_sha256']
ledger=a/'u1h12_events.jsonl.gz'
result=a/'u1h12_result.json'
assert sha(ledger)==json.loads(result.read_text())['matrix']['ledger_sha256']=='d30856211142840f533b83199afa11eaedc244c5240a7e0a41f5d79f79f91cf5'
assert sha(result)=='4cd5f105d4d2dd5cd7253dbd23cf096072cffb9570f1783e2b27bbfd7854ce31'
g=read(gfile); records=read(ledger)
ev={(r['arm'],r['step']):r['event'] for r in records}
assert len(ev)==len(records)==12
base,act,ctrl='baseline_current','candidate_ord_actual','candidate_ord_oldword_control'
out=[]
for arm in (base,act,ctrl):
    prev=g[44]['image']
    for s in range(3):
        e=ev[arm,s]; b=prev['base']; post=e['image']; t=e['tick']
        assert digest(prev)==e['before'] and digest(post)==e['after']
        assert t==40966+s==b['tick'] and b['cursor']==5+s and e['token']==b['tape'][b['cursor']]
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
                assert e[field]==g[45+s][field],field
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
                assert clash=={'(1, 2)':[30,31]} and dict(audit['consumed'])[1,2]==30
                assert dict(audit['consumed'])[1,38]==0 and r.kind=='NEXT0'
                closure=sum(1+len(z.reads)+len(z.writes) for z in retain+[r])
                assert closure==e['ord_closure_cost']==41
                assert len(e['ord_proposed']['staged_versions'])==5
                extra+=closure+5+2
                values[1,2]={31}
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
        out.append(dict(arm=arm,tick=t,word28=[b['rows'][1][37:41],X[1][37:41],Y[1][37:41]],gate=e['gate'],input28=[z for z in e['input_changes'] if 28<=z[1]<32],S=[X[1][1],Y[1][1]],P0=[X[1][2],Y[1][2]],accepted=[(z.kind,z.address) for z in acc],attempts=attempts,conflict=clash,cost=cost))
        prev=post
assert out[4]['conflict'] and out[5]['word28'][1]==(1,1,0,1)
assert g[44]['segment']=='store/writer/segments/000000696321-000000696592.jsonl.gz'
import ast
def extract(path,name,ns):
    fn=next(n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name==name)
    exec(compile(ast.Module(body=[fn],type_ignores=[]),str(path),'exec'),ns)
    return ns[name]
from types import SimpleNamespace
for s in range(3):
    assert all(ev[ctrl,s][k]==ev[base,s][k] for k in ('accepted','pre_rel'))
    assert ev[ctrl,s]['image']['base']['rows']==ev[base,s]['image']['base']['rows']
e=ev[act,2]; X=rows(e['pre_rel']);used=[]
assert X[1][2]==31 and X[0][40]==3 and X[1][40]==1
for z in e['accepted']:
    audit={}
    r=R.derive(X,1,z['address'],e['tick'],e['occupied'],e['active'],audit=audit)
    if dict(audit['consumed']).get((1,2))==31:
        used.append([r.address,r.kind,r.writes])
assert [r[0] for r in used]==[4,32,52,56,76]
assert e['image']['base']['rows'][0][40]==0 and ev[base,2]['image']['base']['rows'][0][40]==3
raw=[[len(ev[arm,s]['ord_proposed']['raw_word_changes']) for s in range(3)] for arm in (act,ctrl)]
assert raw==[[0,1,1],[0,1,0]]
ns={'defaultdict':defaultdict,'C':3,'st':S}
for name in ['_preimage_map','validate_global_sources','resolve_ordered_field_writes','commit_probe']:
    extract(a/'candidate/candidate_ord2.py',name,ns)
probe=ns['commit_probe']
controls=extract(a/'u1h12_runner.py','provenance_negative_controls',{'cand':SimpleNamespace(commit_probe=probe)})(g[44]['image']['base']['rows'])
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
assert before['committed'] and not after['committed']
prior=next((root/'artifacts').glob('U1H11_*/u1h11_v2_events.jsonl.gz'))
assert sha(prior)=='c97d2415e895ac226f35aae1c97fa34a0d4239ec14fd35f8061b55577771868f'
prior_ev={(d['arm'],d['step']):d['event'] for d in read(prior)}
assert ev.keys()==prior_ev.keys()
same={f:sum(e[f]==prior_ev[k][f] for k,e in ev.items() if f in e) for f in ('after','image','accepted','cost','firstfill')}
assert same==dict(after=12,image=9,accepted=9,cost=9,firstfill=9)
holes=[ev[act,s]['image']['base']['rows'][0][9:101].count(3) for s in range(3)]
assert holes==[92,91,90]
assert all(not ev[act,s]['allocation'] and not ev[act,s]['seal'] for s in range(3))
assert not e['ord_proposed']['attempts'][0]['derived']
assert e['image']['base']['cursor']==len(e['image']['base']['tape'])
assert e['image']['base']['rows'][0][9]==3
assert e['image']['base']['rows'][1][1]==3
last_audit={}
last=R.derive(S.patch(rows(e['image']['base']['rows']),{(1,1):2}),1,28,e['tick'],e['occupied'],e['active'],audit=last_audit)
assert last is None and last_audit['reason']=='seal-guard'
reads=dict(last_audit['consumed'])
assert reads[1,40]==0 and reads[0,9]==3 and (0,40) not in reads
print(json.dumps(dict(last_attempt=last_audit,reviewed='563517fbacf0deaa59c9780b3c58e22f262b6caf',new_transitions=0,record_false_matches=3,events=out,readers31=used,raw_actual_control=raw,controls=controls,prior_matching=same,child_holes=holes,missing_flag_probe=before['committed'],explicit_consumed_probe=after['reason']),indent=2))
