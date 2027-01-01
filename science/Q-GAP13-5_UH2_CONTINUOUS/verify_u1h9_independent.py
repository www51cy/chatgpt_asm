"""D: read committed snapshots only. No runner, transition or candidate import."""
import json, gzip, hashlib, sys
from pathlib import Path
from collections import defaultdict
root=Path(__file__).resolve().parents[2]
a=next((root/'artifacts').glob('U1H9_*'))
sys.path.insert(0,str(root/'bases/U1-R/src'))
from u1r import relations as R, state as S, resources as B
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(S.enc(x)).hexdigest()
def canon(x):return json.loads(json.dumps(x))
def images(rs):return canon([vars(r) for r in sorted(rs,key=lambda r:(r.actor,r.address))])
def rows(x):return tuple(map(tuple,x))
def read(p):
    with gzip.open(p) as f:return [json.loads(l) for l in f]
p=json.loads((a/'u1h9_pins.json').read_text())
gfile=root/'artifacts/U1_R_G1/world.jsonl.gz'
for f,h in p['sources'].items():assert sha(root/f)==h
for f,key in [(gfile,'g1'),(a/'candidate/candidate_mlc1.py','candidate'),(a/'U1H9_PREREGISTRATION.md','contract'),(a/'u1h9_runner.py','runner')]:assert sha(f)==p[key+'_sha256']
ledger=a/'u1h9_events.jsonl.gz'
result=a/'u1h9_result.json'
assert sha(ledger)==json.loads(result.read_text())['matrix']['ledger_sha256']=='b7f04f5ce9aaa4443699bbb0c515d3221040322f6c3f8d8b4a06b619bd68a867'
assert sha(result)=='16de0f99b9c8b3fa1712a449e1c56e915a797e2f1519453cafed0f7bee7ec6f8'
g=read(gfile); records=read(ledger)
ev={(r['arm'],r['step']):r['event'] for r in records}
assert len(ev)==len(records)==9
base,act,ctrl='baseline_current','candidate_mlc_actual','candidate_mlc_oldword_control'
out=[]
for arm in (base,act,ctrl):
    prev=g[76]['image']
    for s in range(3):
        e=ev[arm,s]; b=prev['base']; post=e['image']; t=e['tick']
        assert digest(prev)==e['before'] and digest(post)==e['after']
        assert t==41062+s==b['tick'] and b['cursor']==5+s and e['token']==b['tape'][b['cursor']]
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
                assert e[field]==g[77+s][field],field
        else:
            assert images(acc)==e['first_pass_accepted']
            changed=[k for k in windows if X[1][9+k:13+k]!=Y[1][9+k:13+k]]
            assert changed==[z['window'] for z in e['mlc_raw_word_changes']]
            extra=len(windows)
            for k in changed:
                assert X[1][1]==2 and Y[1][1]==3
                basis={(1,1):2}
                if arm==ctrl:basis.update({(1,f):X[1][f] for f in range(9+k,13+k)})
                audit={}; Q=S.patch(Y,basis)
                r=R.derive(Q,1,k,t,occ,active,audit=audit)
                extra+=1+(len(r.reads) if r else 0)
                att=e['mlc_attempts'][len(attempts)]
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
                if not clash:
                    final=S.patch(X,{f:next(iter(v)) for f,v in values.items()})
                    assert S.legal(final,t);kept=retain+[r];extra+=2;applied=True
            assert len(attempts)==len(e['mlc_attempts']) and extra==e['mlc_extra_cost']
            assert bool(e['mlc_new_accepted'])==applied
            if arm==ctrl:assert e['accepted']==ev[base,s]['accepted'] and post['base']['rows']==ev[base,s]['image']['base']['rows']
        assert images(kept)==e['accepted'] and canon(final)==post['base']['rows']
        cost=B.work_cost(active,occ,e['token'],windows)+612+sum(1+len(r.reads) for r in old)+extra
        assert cost==e['cost'] and post['base']==dict(b,tick=t+1,cursor=b['cursor']+1,credit=S.GRANT-cost,rows=canon(final))
        out.append(dict(arm=arm,tick=t,cost=cost,S=[X[1][1],Y[1][1],final[1][1]],word28=[b['rows'][1][37:41],X[1][37:41],final[1][37:41]],input_word28=[v for v in e['input_changes'] if 28<=v[1]<32],attempts=attempts,applied=applied,first_conflict=conf,joint_conflict=clash,accepted=[(z.address,z.kind) for z in kept],child_cell0=[X[0][9],final[0][9]],gate=e['gate'],logged_qualifications=e.get('mlc_qualifications',[])))
        prev=post
assert out[3]['applied'] and out[4]['joint_conflict']=={'(0, 9)':[0,1]} and not out[5]['accepted']
assert out[3]['word28'][2]==(1,0,2,2) and out[4]['word28'][1]==(1,2,2,0)
assert [z for z in out[4]['accepted'] if z[0]==28]==[(28,'HALT')]
diff=[]
for s in range(3):
    u,v=(ev[arm,s]['image']['base']['rows'] for arm in (base,act))
    diff.append([[j,k,x,y] for j in range(3) for k,(x,y) in enumerate(zip(u[j],v[j])) if x!=y])
assert diff[0]==[[1,1,3,2]]
print(json.dumps(dict(reviewed='f5a8354d7493a18f10831fc888f2a3e26dd5d186',new_transitions=0,rows_diff_baseline_actual=diff,events=out),ensure_ascii=False,indent=2,sort_keys=True))
