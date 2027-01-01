#!/usr/bin/env python3
"""Read-only ledger reconstruction, no candidate/transition imports or machine execution."""
import gzip, hashlib, importlib, json, sys, types
from collections import Counter, defaultdict
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'artifacts/U1H6_PRODUCT_VALUE_DETERMINED_PROCESSING_MAPPING_AND_JOINT_FUNCTION_COMPATIBILITY'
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
R=json.loads((ART/'u1h6_result.json').read_text());G=lines(ROOT/'artifacts/U1_R_G1/world.jsonl.gz');L=lines(ART/'u1h6_events.jsonl.gz')
ids=[288]; arms=['baseline_current','candidate_mav_actual','candidate_mav_variant0']
D={(l['opening_idx'],l['arm'],l['step']):l['event'] for l in L}
assert len(G)==320 and len(L)==len(D)==12 and set(D)=={(i,a,s) for i in ids for a in arms for s in range(4)}
pins=json.loads((ART/'u1h6_pins.json').read_text())
assert sha(ROOT/'artifacts/U1_R_G1/world.jsonl.gz')==pins['g1_sha256']
assert all(sha(ROOT/p)==h for p,h in pins['sources'].items())
assert all(sha(ART/p)==pins[k] for p,k in [('U1H6_PREREGISTRATION.md','contract_sha256'),('candidate/candidate_mav1.py','candidate_sha256'),('u1h6_runner.py','runner_sha256')])
report=(ROOT/'science/Q-GAP13-5_UH2_CONTINUOUS/U1H6_PRODUCT_VALUE_DETERMINED_PROCESSING_MAPPING_AND_JOINT_FUNCTION_COMPATIBILITY_REPORT.md').read_text()
fingerprints={p:sha(ART/p) for p in ['U1H6_PREREGISTRATION.md','candidate/candidate_mav1.py','u1h6_runner.py','u1h6_result.json','u1h6_events.jsonl.gz','u1h6_pins.json']}
assert all(h in report for h in fingerprints.values())
assert fingerprints['u1h6_events.jsonl.gz']==R['matrix']['ledger_sha256']
count=Counter(); decisions=[]
for i in ids:
    init=G[i]['image'];assert imagelegal(init) and digest(init)==G[i]['after']
    for arm in arms:
        prev=init
        for s in range(4):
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
            rows1=patch(X,A1);assert legal(rows1,t) and e['status']=='COMMIT'
            A2=[];extra=0;out=rows1
            if arm!='baseline_current':
                assert A1==e['first_pass_accepted']
                ch={(j,k):(X[j][k],rows1[j][k]) for j in range(3) for k in range(9,101) if X[j][k]!=rows1[j][k]}
                assert [[*k,*v] for k,v in sorted(ch.items())]==e['mav_material_changed_fields']
                oldkeys={key(r) for r in A1};mapped=[];details=[]
                if ch:
                    for r in rr:
                        if key(r) in oldkeys or r['kind'] not in ('READ','WRITE'):continue
                        sources=sorted(tuple(k) for k,v in r['reads'] if tuple(k) in ch)
                        if not sources:continue
                        j,k=sources[0];v=rows1[j][k];sel=v if arm.endswith('actual') else (v+1)%3
                        view=[z[:] for z in rows1];view[j][k]=sel;view[j][2]=sel
                        audit={};dr=rel.derive(tuple(map(tuple,view)),r['actor'],r['address'],t,e['occupied'],e['active'],audit=audit)
                        d=dict(actor=r['actor'],address=r['address'],kind=r['kind'],source_field=[j,k],actual_value=v,selected_value=sel)
                        if dr is None:
                            details.append(dict(d,decision=False,reason='derive_none'));continue
                        if not dr.writes:
                            details.append(dict(d,kind=dr.kind,decision=False,reason='no_writes',mapped_word=list(dr.word),mapped_writes=canon(dr.writes)));continue
                        reads=dict(dr.reads);reads[j,k]=sel
                        mr=canon(dict(actor=dr.actor,address=dr.address,kind=dr.kind,word=dr.word,reads=sorted(reads.items()),writes=dr.writes))
                        mapped.append(mr)
                        details.append(dict(d,kind=dr.kind,decision=True,mapped_word=list(dr.word),reads=mr['reads'],writes=mr['writes'],source_consumed=[[j,k],sel],target_reads=[z for z in mr['reads'] if z[0]==[j,9+sel]],derived_from_view_material_address=2))
                        decisions.append(dict(step=s,arm=arm,actor=r['actor'],address=r['address'],source=[j,k],actual_value=v,selected=sel,source_in_frozen_consumed=(j,k) in dict(audit['consumed']),actual_frozen_consumed=canon(audit['consumed']),persistent_p0=rows1[j][2],view_p0=sel,target=[j,9+sel],writes=mr['writes']))
                assert mapped==e['mav_second_pass_candidates'] and details==e['mav_mapping_details']
                extra=sum(1+len(r['reads']) for r in mapped)
                cc=clashes(A1+mapped) if mapped else set()
                rej=[];surv=[]
                for r in A1+mapped:
                    hit=sorted(tuple(k) for k,v in r['writes'] if tuple(k) in cc)
                    if hit:rej.append(dict(actor=r['actor'],address=r['address'],reason='symmetric_writer_conflict',conflict_fields=canon(hit)))
                    else:surv.append(r)
                out=patch(X,surv);assert legal(out,t)
                A2=[r for r in surv if key(r) not in oldkeys]
                assert A2==e['mav_second_pass_accepted'] and rej==e['mav_rejected'] and extra==e['mav_extra_cost']
                assert canon(sorted(cc if cc else conflicts))==e['conflict']
                assert sorted(surv,key=key)==e['accepted']
                count['mapped_offered']+=len(mapped);count['mapped_accepted']+=len(A2)
            else:
                assert canon(sorted(conflicts))==e['conflict']
            assert cost+extra==e['cost'] and cost+extra<=53248 and b['credit']==53248-e['cost']
            assert out==b['rows']
            assert canon([((j,k),X[j][k],out[j][k]) for j in range(3) for k in range(102) if X[j][k]!=out[j][k]])==e['relation_changes']
            assert [[j,k,out[j][9+k]] for j in range(3) if X[j][1]==1 and out[j][0]==X[j][0] and out[j][1]!=0 for k in range(92) if X[j][9+k]==3 and out[j][9+k]!=3]==e['firstfill']
            assert [j for j in range(3) if X[j][1]==1 and out[j][1]==2 and out[j][0]==X[j][0]]==e['seal']
            if arm=='baseline_current':
                assert all(e[k]==G[i+s+1][k] for k in ('tick','before','after','status','accepted','offered','relation_changes','pre_rel','activation','conflict','firstfill','cost','image'))
                count['baseline_matches']+=1
            prev=im;count['events']+=1
a='candidate_mav_actual';v='candidate_mav_variant0';b='baseline_current'
compare=[]
for s in range(4):
    ea,ev,eb=[D[288,k,s] for k in (a,v,b)]
    ra,rv,rb=[e['image']['base']['rows'] for e in (ea,ev,eb)]
    def dif(x,y):return [[j,k,x[j][k],y[j][k]] for j in range(3) for k in range(102) if x[j][k]!=y[j][k]]
    old={(r['actor'],r['address'],r['kind'],json.dumps(r['writes'])) for r in eb['accepted']}
    curr={(r['actor'],r['address'],r['kind'],json.dumps(r['writes'])) for r in ea['first_pass_accepted']}
    compare.append(dict(step=s,tick=ea['tick'],actual_vs_variant=dif(ra,rv),actual_vs_baseline=dif(ra,rb),baseline_missing_first_pass=sorted(old-curr),actual_new_first_pass=sorted(curr-old),
        actual_source_p0=ra[1][2],variant_source_p0=rv[1][2],
        actual_first_pass_all_survive=all(r in ea['accepted'] for r in ea['first_pass_accepted'])))
ea,ev=D[288,a,0],D[288,v,0]
assert all(ea[k]==ev[k] for k in ['before','pre_rel','history','delta','first_pass_accepted','active'])
assert ea['image']['base']['rows'][1][27]==ev['image']['base']['rows'][1][27]==2
assert ea['image']['base']['rows'][1][2]==ev['image']['base']['rows'][1][2]==18
assert all(not d['source_in_frozen_consumed'] for d in decisions)
assert D[288,a,1]['conflict']==[[0,4],[1,4]] and D[288,b,1]['conflict']==[[0,4]]
assert D[288,a,2]['image']['base']['rows'][1][56]==0 and D[288,v,2]['image']['base']['rows'][1][56]==1
print(json.dumps(dict(counts=count, fingerprints=fingerprints,mapping_consumption=decisions,comparisons=compare,source_final_equal_at_first_mapping=True,actual_persistent_p0_at_first_mapping=18,new_machine_transitions=0,scope='archived snapshots; no INPUT AGE GATE replay'),indent=2,sort_keys=True))
