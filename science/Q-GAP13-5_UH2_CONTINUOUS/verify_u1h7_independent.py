#!/usr/bin/env python3
"""Independent read-only audit; no transition/candidate/runner import."""
import gzip,hashlib,importlib,json,sys,types
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2]
H6=ROOT/'artifacts/U1H6_PRODUCT_VALUE_DETERMINED_PROCESSING_MAPPING_AND_JOINT_FUNCTION_COMPATIBILITY'
H7=ROOT/'artifacts/U1H7_MATERIAL_EXECUTABLE_MAPPING_CAUSAL_CLOSURE_AND_CROSS_TICK_OLD_FUNCTION_RETENTION'
pkg=types.ModuleType('u1r');pkg.__path__=[str(ROOT/'bases/U1-R/src/u1r')];sys.modules['u1r']=pkg
st=importlib.import_module('u1r.state');rel=importlib.import_module('u1r.relations')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def canon(x):return json.loads(json.dumps(x))
def key(r):return r['actor'],r['address']
def sig(r):return tuple(json.dumps(r[k],sort_keys=True) for k in ['actor','address','kind','word','writes'])
def rows(e):return e['image']['base']['rows']
def digest(x):return hashlib.sha256(st.enc(x)).hexdigest()
def patch(X,rs):
    R=[r[:] for r in X]
    for r in rs:
        for (j,k),v in r['writes']:R[j][k]=v
    return R
def closure(X,A):
    W={(j,k,v) for r in A for (j,k),v in r['writes']}
    return [(r['actor'],r['address'],j,k,v,X[j][k]) for r in A for (j,k),v in r['reads'] if X[j][k]!=v and (j,k,v) not in W]
def compose(X,A,t):
    W={}
    for r in A:
        for k,v in r['writes']:W.setdefault(tuple(k),set()).add(v)
    conflict={k for k,vs in W.items() if len(vs)>1}
    accept=[r for r in A if not any(tuple(k) in conflict for k,v in r['writes'])]
    R=patch(X,accept)
    assert st.legal(tuple(map(tuple,R)),t)
    return accept,conflict,R
R=json.loads((H7/'u1h7_analysis_result.json').read_text()); report=(ROOT/'science/Q-GAP13-5_UH2_CONTINUOUS/U1H7_MATERIAL_EXECUTABLE_MAPPING_CAUSAL_CLOSURE_AND_CROSS_TICK_OLD_FUNCTION_RETENTION_REPORT.md').read_text()
fingerprints={p:sha(H7/p) for p in ['analyze_u1h7.py','test_u1h7.py','u1h7_analysis_result.json']};assert all(h in report for h in fingerprints.values())
for k,p in [('u1h6_ledger_sha256','u1h6_events.jsonl.gz'),('u1h6_result_sha256','u1h6_result.json'),('u1h6_candidate_sha256','candidate/candidate_mav1.py'),('u1h6_contract_sha256','U1H6_PREREGISTRATION.md'),('u1h6_runner_sha256','u1h6_runner.py')]:assert sha(H6/p)==R['inputs'][k]
assert sha(ROOT/'artifacts/U1_R_G1/world.jsonl.gz')==R['inputs']['g1_sha256']
assert all(sha(ROOT/p)==h for p,h in R['inputs']['frozen_sources'].items())
with gzip.open(H6/'u1h6_events.jsonl.gz','rt') as f:L=list(map(json.loads,f))
D={(x['arm'],x['step']):x['event'] for x in L}
b='baseline_current';a='candidate_mav_actual';v='candidate_mav_variant0'
assert len(L)==len(D)==12 and set(D)=={(arm,s) for arm in (b,a,v) for s in range(4)}
facts=[];bad=[];reads=0;lost=[];program=[]
for arm in (b,a,v):
    for s in range(4):
        e=D[arm,s]; X=e['pre_rel'];A=e['accepted'];t=e['tick'];assert digest(e['image'])==e['after']
        if s:assert e['before']==D[arm,s-1]['after']
        assert st.legal(tuple(map(tuple,rows(e))),t+1)
        c=closure(X,A);reads+=sum(len(r['reads']) for r in A)
        declared=next(z for z in R['closure_checks_committed_events'] if (z['arm'],z['step'])==(arm,s))
        assert sorted(c)==sorted((*z['consumer'],*z['read_field'],z['read_value'],z['pre_rel_value']) for z in declared['violations'])
        if c:bad.append(dict(arm=arm,step=s,read_occurrences=len(c),consumer_instances=len({x[:2] for x in c}),fields=sorted({x[2:4] for x in c})))
        for r in e.get('mav_second_pass_accepted',[]):
            d=next(z for z in e['mav_mapping_details'] if key(z)==key(r))
            j,k=d['source_field'];sel=d['selected_value'];R1=patch(X,e['first_pass_accepted'])
            assert R1[j][k]==d['actual_value'] and R1[j][k]!=X[j][k]
            view=[z[:] for z in R1];view[j][k]=sel;view[j][2]=sel
            audit={};rr=rel.derive(tuple(map(tuple,view)),r['actor'],r['address'],t,e['occupied'],e['active'],audit=audit)
            cons=dict(audit['consumed']);assert (j,k) not in cons and (j,9+sel) in cons
            assert list(rr.word)==r['word'] and canon(rr.writes)==r['writes']
            facts.append(dict(arm=arm,step=s,actor=r['actor'],address=r['address'],source_field=[j,k],source_X=X[j][k],source_final=rows(e)[j][k],source_selected=sel,final_P0=rows(e)[j][2],source_native_consumed=False,target_native_consumed=True,source_value_aliases_X=sel==X[j][k],source_matches_final=sel==rows(e)[j][k]))
        if arm==a:
            base=D[b,s]; bv=D[v,s]
            lost.append(len(set(map(sig,base['accepted']))-set(map(sig,A))))
            program.append(dict(step=s,actual_baseline_program_diffs=sum(rows(e)[j][k]!=rows(base)[j][k] for j in range(3) for k in range(57,101)),actual_variant_program_diffs=sum(rows(e)[j][k]!=rows(bv)[j][k] for j in range(3) for k in range(57,101)),actual_program_relation_changes=sum(57<=z[0][1]<101 for z in e['relation_changes']),variant_program_relation_changes=sum(57<=z[0][1]<101 for z in bv['relation_changes'])))
assert len(facts)==12 and reads==664 and sum(d['read_occurrences'] for d in bad)==15 and sum(d['consumer_instances'] for d in bad)==12 and lost==[0,1,1,0]
assert all(not any(z[k] for k in z if k!='step') for z in program)
# Repeat the published abstract relation-schema negative control, not a machine transition.
X=D[a,0]['pre_rel'];t=D[a,0]['tick']
P=dict(actor=1,address=56,reads=[],writes=[[[1,27],2],[[0,4],0]])
Q=dict(actor=0,address=76,reads=[],writes=[[[0,4],1]])
C=dict(actor=1,address=64,reads=[[[1,27],2]],writes=[[[1,4],0]])
A,conf,Y=compose(X,[P,Q,C],t)
assert A==[C] and conf=={(0,4)} and closure(X,A)==[(1,64,1,27,2,0)]
# Mathematical countermodel to sufficiency of the *value-support predicate*:
# two mutually dependent claims have no root in X, yet each finds the other in A.
# NOT native-derived relations or simulated history.
P2=dict(actor=1,address=56,reads=[[[1,4],1]],writes=[[[1,27],2]])
C2=dict(actor=1,address=64,reads=[[[1,27],2]],writes=[[[1,4],1]])
A2,conf2,Y2=compose(X,[P2,C2],t)
assert A2==[P2,C2] and not conf2 and not closure(X,A2)
assert X[1][4]!=1 and X[1][27]!=2
# Constructive root reachability (layers from already-founded producers).
rooted=set(); available={(j,k,val) for j,row in enumerate(X) for k,val in enumerate(row)}
while True:
    nxt={i for i,r in enumerate(A2) if all((j,k,val) in available for (j,k),val in r['reads'])}-rooted
    if not nxt:break
    rooted|=nxt
    for i in nxt:
        available.update((j,k,val) for (j,k),val in A2[i]['writes'])
assert not rooted
print(json.dumps(dict(fingerprints=fingerprints,read_count=reads,closure_bad_events=bad,mapping_facts=facts,lost_old_signature_count=lost,program_comparison=program,constructed_dangling_negative={'accepted':[key(r) for r in A],'conflicts':canon(sorted(conf)),'closure':closure(X,A)},value_support_cycle_countermodel={'accepted':[key(r) for r in A2],'value_support_violations':0,'rooted_producers':len(rooted),'not_native_history':True},new_machine_transitions=0),indent=2,sort_keys=True))
