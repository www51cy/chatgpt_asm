"""D: read committed snapshots only. No runner, transition or candidate import."""
import json, gzip, hashlib, sys
from pathlib import Path
from collections import defaultdict
root=Path(__file__).resolve().parents[2]
a=next((root/'artifacts').glob('U1H10_*'))
sys.path.insert(0,str(root/'bases/U1-R/src'))
from u1r import relations as R, state as S, resources as B
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(S.enc(x)).hexdigest()
def canon(x):return json.loads(json.dumps(x))
def images(rs):return canon([vars(r) for r in sorted(rs,key=lambda r:(r.actor,r.address))])
def rows(x):return tuple(map(tuple,x))
def read(p):
    with gzip.open(p) as f:return [json.loads(l) for l in f]
p=json.loads((a/'u1h10_pins_v2.json').read_text())
gfile=root/'artifacts/U1_R_G1/world.jsonl.gz'
for f,h in p['sources'].items():assert sha(root/f)==h
for f,key in [(gfile,'g1'),(a/'candidate/candidate_pci1.py','candidate'),(a/'U1H10_PREREGISTRATION_V2.md','contract'),(a/'u1h10_runner_v2.py','runner')]:assert sha(f)==p[key+'_sha256']
ledger=a/'u1h10_v2_events.jsonl.gz'
result=a/'u1h10_v2_result.json'
assert sha(ledger)==json.loads(result.read_text())['matrix']['ledger_sha256']=='b0539ed69e036e18cded76f7b0e9a9d53750404925eda9eab04505c9a8993749'
assert sha(result)=='c802391003df2fcd30d8ee4bb2289e0cb0f902d03aabdefdd180ad1ec2ad2e90'
g=read(gfile); records=read(ledger)
ev={(r['arm'],r['step']):r['event'] for r in records}
assert len(ev)==len(records)==12
base,act,ctrl='baseline_current','candidate_pci_actual','candidate_pci_oldword_control'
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
            assert changed==[z['window'] for z in e['pci_proposed']['raw_word_changes']]
            extra=len(windows)
            for k in changed:
                assert X[1][1]==2 and Y[1][1]==3
                basis={(1,1):2}
                if arm==ctrl:basis.update({(1,f):X[1][f] for f in range(9+k,13+k)})
                audit={}; Q=S.patch(Y,basis)
                r=R.derive(Q,1,k,t,occ,active,audit=audit)
                extra+=1+(len(r.reads) if r else 0)
                att=e['pci_proposed']['attempts'][len(attempts)]
                assert att['derived_kind']==(r.kind if r else None)
                assert att['derived_writes']==canon(r.writes if r else [])
                attempts.append(dict(window=k,kind=att['derived_kind'],consumed=audit['consumed'],old_only=audit['old_only']))
                if arm==ctrl:
                    assert not r or r.word!=Y[1][9+k:13+k]
                    continue
                assert r and r.word==Y[1][9+k:13+k] and r.writes
                retain=[z for z in acc if z.address!=k and (1,1) not in dict(z.writes)]
                for (f,v),rd in zip(r.reads,att['read_sources'],strict=True):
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
                assert closure==e['pci_closure_cost']==41
                assert len(e['pci_proposed']['staged_versions'])==5
                extra+=closure+5
            assert not e['pci_committed']['applied'] and not e['pci_committed']['new_accepted']
            assert extra==e['pci_extra_cost']
        assert images(acc)==e['accepted']==ev[base,s]['accepted']
        assert canon(Y)==post['base']['rows']==ev[base,s]['image']['base']['rows']
        cost=B.work_cost(active,occ,e['token'],windows)+612+sum(1+len(r.reads) for r in old)+extra
        assert cost==e['cost'] and post['base']==dict(b,tick=t+1,cursor=b['cursor']+1,credit=S.GRANT-cost,rows=canon(Y))
        if arm==act:
            silent=ev[act+'_record_false',s]
            assert silent['after']==e['after'] and silent['rows']==canon(Y)
        out.append(dict(arm=arm,tick=t,word28=[b['rows'][1][37:41],X[1][37:41],Y[1][37:41]],gate=e['gate'],input28=[z for z in e['input_changes'] if 28<=z[1]<32],S=[X[1][1],Y[1][1]],P0=[X[1][2],Y[1][2]],accepted=[z.kind for z in acc],attempts=attempts,conflict=clash,cost=cost))
        prev=post
assert out[4]['conflict'] and out[5]['word28'][1]==(1,1,0,1)
assert g[44]['segment']=='store/writer/segments/000000696321-000000696592.jsonl.gz'
assert sha(a/'u1h10_error_result.json')=='5913eccb9a5de7161260dbbe94a7c4359dd0d9a9e2b81a55985b088767f8066e'
import ast
def extract(path,name,ns):
    fn=next(n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name==name)
    exec(compile(ast.Module(body=[fn],type_ignores=[]),str(path),'exec'),ns)
    return ns[name]
from types import SimpleNamespace
validator=extract(a/'candidate/candidate_pci1.py','validate_global_sources',{'defaultdict':defaultdict})
controls=extract(a/'u1h10_runner_v2.py','provenance_negative_controls',{'cand':SimpleNamespace(validate_global_sources=validator)})()
assert len(controls)==3 and all(x['rejected'] for x in controls.values())
print(json.dumps(dict(validator_only=controls,reviewed='d9659414118175419811dc8305a46b6df64402ec',new_transitions=0,record_false_matches=3,events=out),indent=2))
