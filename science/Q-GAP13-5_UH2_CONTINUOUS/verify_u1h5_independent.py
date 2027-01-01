#!/usr/bin/env python3
"""Read-only ledger reconstruction, no candidate/transition imports or machine execution."""
import gzip, hashlib, importlib, json, sys, types
from collections import Counter, defaultdict
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'artifacts/U1H5_PRODUCT_READABLE_ADDRESSING_JOINT_PRODUCTION_AND_FUNCTION_COMPATIBILITY'
pkg=types.ModuleType('u1r');pkg.__path__=[str(ROOT/'bases/U1-R/src/u1r')];sys.modules['u1r']=pkg
st=importlib.import_module('u1r.state');rel=importlib.import_module('u1r.relations')
def canon(x):return json.loads(json.dumps(x))
def digest(x):return hashlib.sha256(st.enc(x)).hexdigest()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def lines(p):
    with gzip.open(p,'rt') as f:return [json.loads(l) for l in f]
def legal(rows,t):return st.legal(tuple(map(tuple,rows)),t)
def imagelegal(im):
    b=im['base'];t=b['tick'];r=b['rows'];h=im['history']
    return legal(r,t) and legal(h,t) and all(0<=a[0]-c[0]<=1 for a,c in zip(r,h)) and 0<=b['credit']<=53248 and 0<=b['cursor']<=len(b['tape']) and all(st.valid_token(x) for x in b['tape'])
def derive(X,e):
    X=tuple(map(tuple,X)); out=[]; audited={}
    for j in e['active']:
        for k in range(48 if e['profile']=='compat' else 0,92,4):
            audit={};r=rel.derive(X,j,k,e['tick'],e['occupied'],e['active'],audit=audit)
            if r is not None:
                out.append(canon(dict(actor=j,address=k,kind=r.kind,word=r.word,reads=r.reads,writes=r.writes)))
                audited[j,k]=audit
    return sorted(out,key=lambda r:(r['actor'],r['address'])),audited
def clashes(rr):
    v=defaultdict(set)
    for r in rr:
        for k,x in r['writes']:v[tuple(k)].add(x)
    return {k for k,vs in v.items() if len(vs)>1}
def patch(X,rr):
    out=[list(row) for row in X]
    for r in rr:
        for (j,k),v in r['writes']:out[j][k]=v
    return out
def key(r):return r['actor'],r['address']
R=json.loads((ART/'u1h5_result.json').read_text());G=lines(ROOT/'artifacts/U1_R_G1/world.jsonl.gz');L=lines(ART/'u1h5_events.jsonl.gz')
ids=[257,288]; arms=['baseline_current','candidate_readthrough_actual','candidate_readthrough_material_withheld']
D={(l['opening_idx'],l['arm'],l['step']):l['event'] for l in L}
assert len(G)==320 and len(L)==len(D)==18 and set(D)=={(i,a,s) for i in ids for a in arms for s in range(3)}
assert sha(ROOT/'artifacts/U1_R_G1/world.jsonl.gz')==R['pins']['g1_expected']
assert all(sha(ROOT/p)==h for p,h in R['pins']['sources_expected'].items())
report=(ROOT/'science/Q-GAP13-5_UH2_CONTINUOUS/U1H5_PRODUCT_READABLE_ADDRESSING_JOINT_PRODUCTION_AND_FUNCTION_COMPATIBILITY_REPORT.md').read_text()
fingerprints={p:sha(ART/p) for p in ['U1H5_PREREGISTRATION.md','candidate/candidate_rt1.py','u1h5_runner.py','u1h5_result.json','u1h5_events.jsonl.gz','test_u1h5.py']}
assert all(h in report for h in fingerprints.values())
assert fingerprints['u1h5_events.jsonl.gz']==R['matrix']['ledger_sha256']
count=Counter(); decisions=[]
for i in ids:
    init=G[i]['image'];assert imagelegal(init) and digest(init)==G[i]['after']
    for arm in arms:
        prev=init
        for s in range(3):
            e=D[i,arm,s];im=e['image'];b=im['base'];X=e['pre_rel'];h=prev['history'];t=e['tick']
            assert digest(prev)==e['before'] and digest(im)==e['after'] and imagelegal(im) and legal(X,t)
            assert t==prev['base']['tick'] and b['tick']==t+1 and b['cursor']==prev['base']['cursor']+1 and b['tape']==prev['base']['tape'] and e['token']==b['tape'][b['cursor']-1]
            assert e['history']==h and im['history']==X
            rr,au=derive(X,e);assert rr==e['offered'];count['first_offered']+=len(rr)
            delta={(j,k):(h[j][k],X[j][k]) for j in range(3) for k in range(102) if h[j][k]!=X[j][k]}
            assert canon([(k,*v) for k,v in sorted(delta.items())])==e['delta']
            support=[];eligible=[]
            for r in rr:
                keys=({tuple(k) for k,v in r['reads']}|{(r['actor'],0)}) & delta.keys();yes=bool(r['writes'] and keys)
                support.append([*key(r),canon([(k,*delta[k]) for k in sorted(keys)]),yes])
                if yes:eligible.append(r)
            assert support==e['activation'] and eligible==e['activated']
            cost=2048+96+len(e['active'])*6144+len(e['occupied'])*512+(2048*len(e['active']) if e['token']!=st.ABSENT else 0)+3*(11 if e['profile']=='compat' else 23)*256
            compare=sum(1+len(r['reads']) for r in rr);assert (cost,compare,612)==(e['base_cost'],e['compare_cost'],e['history_fixed_cost'])
            cost+=compare+612
            conflicts=clashes(eligible); A1=[r for r in eligible if all(tuple(k) not in conflicts for k,v in r['writes'])]
            rows1=patch(X,A1);assert legal(rows1,t) and canon(sorted(conflicts))==e['conflict'] and e['status']=='COMMIT'
            A2=[];extra=0;out=rows1
            if arm!='baseline_current':
                assert A1==e['first_pass_accepted']
                ch={(j,k):(X[j][k],rows1[j][k]) for j in range(3) for k in range(9,101) if X[j][k]!=rows1[j][k]}
                assert [[*k,*v] for k,v in sorted(ch.items())]==e['rt_material_changed_fields']
                if ch:
                    view=[r[:] for r in rows1]
                    if arm.endswith('withheld'):
                        for j,k in ch:view[j][k]=X[j][k]
                    rr2,au2=derive(view,e);count['second_offered']+=len(rr2)
                    assert rr2==e['rt_second_pass_offered']
                    extra=sum(1+len(r['reads']) for r in rr2)
                    oldkeys={key(r) for r in A1};oldwrites={tuple(k):v for r in A1 for k,v in r['writes']}
                    details=[];prelim=[];reject=[]
                    for r in rr2:
                        if key(r) in oldkeys:continue
                        diff=[[k,X[k[0]][k[1]],view[k[0]][k[1]]] for k,v in r['reads'] if 9<=k[1]<101 and X[k[0]][k[1]]!=view[k[0]][k[1]]]
                        yes=bool(r['writes'] and diff)
                        details.append({**r,'diff_material_reads':diff,'decision':yes})
                        if not yes:continue
                        if any(tuple(k) in oldwrites and oldwrites[tuple(k)]!=v for k,v in r['writes']):reject.append(dict(actor=r['actor'],address=r['address'],reason='conflict_with_first_pass'))
                        else:prelim.append(r)
                    con2=clashes(prelim)
                    for r in prelim:
                        if any(tuple(k) in con2 for k,v in r['writes']):reject.append(dict(actor=r['actor'],address=r['address'],reason='second_pass_conflict'))
                        else:A2.append(r)
                    out=patch(X,A1+A2)
                    if not legal(out,t):
                        reject.extend(dict(actor=r['actor'],address=r['address'],reason='q_reject_second_pass') for r in A2);A2=[];out=rows1
                    assert details==e['rt_second_pass_details'] and reject==e['rt_second_pass_rejected']
                    assert sum(view[j][k]!=X[j][k] for j in range(3) for k in range(9,101))==e['rt_read_view_material_diff_count']
                    # For each added relation, distinguish semantic read value from only-write-preimage subscription.
                    for r in A2:
                        d=next(z for z in details if key(z)==key(r));cons=dict(au2[key(r)]['consumed']);pre=next((z for z in rr if key(z)==key(r)),None)
                        decisions.append(dict(opening=i,step=s,tick=t,actor=r['actor'],address=r['address'],kind=r['kind'],changed_reads=d['diff_material_reads'],consumed_changed=[z for z in d['diff_material_reads'] if tuple(z[0]) in cons],same_pre_rel_word_kind_writes=bool(pre and all(pre[k]==r[k] for k in ['word','kind','writes'])),first_pass_eligible=key(r) in {key(z) for z in eligible},new_state_changes=[[j,k,rows1[j][k],out[j][k]] for (j,k),v in r['writes'] if rows1[j][k]!=out[j][k]],writes=r['writes']))
                else:
                    assert e['rt_second_pass_offered']==e['rt_second_pass_details']==e['rt_second_pass_rejected']==[]
                assert A2==e['rt_second_pass_accepted'] and extra==e['rt_extra_cost'];count['second_accepted']+=len(A2)
            assert cost+extra==e['cost'] and cost+extra<=53248 and b['credit']==53248-e['cost']
            assert sorted(A1+A2,key=key)==e['accepted'] and out==b['rows']
            assert canon([((j,k),X[j][k],out[j][k]) for j in range(3) for k in range(102) if X[j][k]!=out[j][k]])==e['relation_changes']
            assert [[j,k,out[j][9+k]] for j in range(3) if X[j][1]==1 and out[j][0]==X[j][0] and out[j][1]!=0 for k in range(92) if X[j][9+k]==3 and out[j][9+k]!=3]==e['firstfill']
            assert [j for j in range(3) if X[j][1]==1 and out[j][1]==2 and out[j][0]==X[j][0]]==e['seal']
            if arm=='baseline_current':
                assert all(e[k]==G[i+s+1][k] for k in ('tick','before','after','status','accepted','offered','relation_changes','pre_rel','activation','conflict','firstfill','cost','image'))
                count['baseline_matches']+=1
            prev=im;count['events']+=1
actual='candidate_readthrough_actual';withheld='candidate_readthrough_material_withheld'
for s in range(3):
    for i in ids:
        b=D[i,'baseline_current',s];w=D[i,withheld,s];a=D[i,actual,s]
        assert w['image']['base']['rows']==b['image']['base']['rows'] and w['accepted']==b['accepted'] and w['rt_second_pass_accepted']==[]
        if i==288:assert a['after']==w['after']
# 257 SEAL guard already satisfied, same derived writes in both recorded views; only second-layer activation differs.
a=D[257,actual,1];w=D[257,withheld,1]
ar=next(r for r in a['rt_second_pass_details'] if key(r)==(0,88));wr=next(r for r in w['rt_second_pass_details'] if key(r)==(0,88))
assert ar['decision'] and not wr['decision'] and ar['writes']==wr['writes'] and ar['word']==wr['word']
a2=D[257,actual,2];b2=D[257,'baseline_current',2]
old=[r for r in b2['accepted'] if r['actor']==0 and r['kind']!='SEAL'];assert [[r[k] for k in ('actor','address','kind','word','writes')] for r in old]==[[r[k] for k in ('actor','address','kind','word','writes')] for r in a2['accepted'] if r['actor']==0]
assert len(old)==7 and len([r for r in a2['accepted'] if r['actor']==1])==6
# Compare the already committed continuation, not a new run.
gseal,gchild=G[260],G[261]
assert gseal['tick']==2245 and gseal['seal']==[1] and gchild['tick']==2246
prog=a2['image']['base']['rows'][1][57:101]
assert len(prog)==44 and all(prog==e['image']['base']['rows'][1][57:101] for e in [a,w,gseal,gchild])
assert [(r['address'],r['kind'],r['word']) for r in a2['accepted'] if r['actor']==1]==[(r['address'],r['kind'],r['word']) for r in gchild['accepted'] if r['actor']==1]
credit_differences=[[i,s,D[i,withheld,s]['cost']-D[i,'baseline_current',s]['cost']] for i in ids for s in range(3) if D[i,withheld,s]['after']!=D[i,'baseline_current',s]['after']]
print(json.dumps(dict(prior_G1_chain={'seal_tick':2245,'child_execution_tick':2246,'same_child_program_44':True,'same_six_child_instruction_words_and_kinds':True,'candidate_advance_ticks':1},withheld_baseline_digest_differences=credit_differences,counts=count,fingerprints=fingerprints,second_accepted=decisions,seal257={'actual_decision':ar['decision'],'withheld_decision':wr['decision'],'identical_word_and_writes':True,'first_pass_already_offered':True,'first_pass_eligible':False,'actual_next_old_actor0_word_kind_writes_match':7,'new_live_child_accepted':6,'child_new_relation_changes':[v for v in a2['relation_changes'] if v[0][0]==1]},withheld_baseline_rows_accepted_matches=6,actual_withheld288_after_matches=3,new_machine_transitions=0,scope='archived snapshots; no INPUT AGE GATE replay'),indent=2,sort_keys=True))
