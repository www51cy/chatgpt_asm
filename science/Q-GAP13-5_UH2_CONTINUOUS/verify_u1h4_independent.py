#!/usr/bin/env python3
"""Read-only ledger audit, no machine transition or candidate import."""
import ast, gzip, hashlib, importlib, json, sys, types
from collections import defaultdict, Counter
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'artifacts/U1H4_PRODUCT_DRIVEN_SUCCESSOR_PROCESSING_RELATION_FORMATION_AND_INHERITANCE_COMPOSITION'
# Load only frozen state/relations, deliberately bypass package __init__.
pkg=types.ModuleType('u1r');pkg.__path__=[str(ROOT/'bases/U1-R/src/u1r')];sys.modules['u1r']=pkg
st=importlib.import_module('u1r.state'); rel=importlib.import_module('u1r.relations')
def canon(x):return json.loads(json.dumps(x))
def digest(x):return hashlib.sha256(st.enc(x)).hexdigest()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def lines(p):
    with gzip.open(p,'rt') as f:return [json.loads(l) for l in f]
def imagelegal(im):
    b=im['base'];t=b['tick']; rows=tuple(map(tuple,b['rows'])); h=tuple(map(tuple,im['history']))
    return st.legal(rows,t) and st.legal(h,t) and all(0<=r[0]-s[0]<=1 for r,s in zip(rows,h)) and 0<=b['credit']<=53248 and 0<=b['cursor']<=len(b['tape']) and all(st.valid_token(x) for x in b['tape'])
R=json.loads((ART/'u1h4_result.json').read_text()); G=lines(ROOT/'artifacts/U1_R_G1/world.jsonl.gz'); L=lines(ART/'u1h4_events.jsonl.gz')
ids=[8,240,256,264,272,288,296,304]; arms=['baseline_current','candidate_actual','candidate_control0']
D={(l['opening_idx'],l['arm'],l['step']):l['event'] for l in L}
assert len(G)==320 and len(L)==len(D)==72 and set(D)=={(i,a,s) for i in ids for a in arms for s in range(3)}
assert sha(ART/'u1h4_events.jsonl.gz')==R['matrix']['ledger_sha256']
assert sha(ROOT/R['pins']['g1_path'])==R['pins']['g1_sha256_expected']
assert all(sha(ROOT/p)==h for p,h in R['pins']['source_sha256_expected'].items())
report=(ROOT/'science/Q-GAP13-5_UH2_CONTINUOUS/U1H4_PRODUCT_DRIVEN_SUCCESSOR_PROCESSING_RELATION_FORMATION_AND_INHERITANCE_COMPOSITION_REPORT.md').read_text()
fingerprints={p:sha(ART/p) for p in ['U1H4_CONTRACT.md','candidate/candidate_wpc1.py','u1h4_runner.py','u1h4_result.json','u1h4_events.jsonl.gz','test_u1h4.py']}
assert all(h in report for h in fingerprints.values())
counts=Counter(); controls=[]; positive=[]; offers=0
for i in ids:
    init=G[i]['image']; assert imagelegal(init) and digest(init)==G[i]['after']
    for arm in arms:
        prev=init
        for s in range(3):
            e=D[i,arm,s];im=e['image']; b=im['base']; t=e['tick'];X=tuple(map(tuple,e['pre_rel']));h=prev['history']
            assert e['before']==digest(prev) and e['after']==digest(im) and imagelegal(im) and st.legal(X,t)
            assert t==prev['base']['tick'] and b['tick']==t+1 and b['cursor']==prev['base']['cursor']+1 and b['tape']==prev['base']['tape'] and e['token']==b['tape'][b['cursor']-1]
            assert e['history']==h and im['history']==e['pre_rel']
            # Pure frozen relation derivation ONLY on already archived snapshot.
            rr=[]
            for j in e['active']:
                for k in range(48 if e['profile']=='compat' else 0,92,4):
                    r=rel.derive(X,j,k,t,e['occupied'],e['active'])
                    if r is None:continue
                    w=dict(r.writes)
                    if r.kind=='WRITE' and arm!='baseline_current':w[j,st.P0]=(X[j][st.P0]+(X[j][st.R0] if arm=='candidate_actual' else 0))%92
                    rr.append(canon(dict(actor=j,address=k,kind=r.kind,word=r.word,reads=r.reads,writes=sorted(w.items()))))
            rr.sort(key=lambda r:(r['actor'],r['address']))
            assert rr==e['offered'],(i,arm,s,'offered')
            offers+=len(rr)
            delta={(j,k):(h[j][k],X[j][k]) for j in range(3) for k in range(102) if h[j][k]!=X[j][k]}
            assert canon([(k,*v) for k,v in sorted(delta.items())])==e['delta']
            support=[];eligible=[]
            for r in rr:
                keys=({tuple(k) for k,v in r['reads']}|{(r['actor'],0)}) & delta.keys()
                yes=bool(r['writes'] and keys)
                support.append([r['actor'],r['address'],canon([(k,*delta[k]) for k in sorted(keys)]),yes])
                if yes:eligible.append(r)
            cost=2048+96+len(e['active'])*6144+len(e['occupied'])*512+(2048*len(e['active']) if e['token']!=st.ABSENT else 0)+3*(11 if e['profile']=='compat' else 23)*256
            compare=sum(1+len(r['reads']) for r in rr)
            assert (cost,compare,612)==(e['base_cost'],e['compare_cost'],e['history_fixed_cost'])
            assert cost+compare+612<=53248 and e['cost']==cost+compare+612 and b['credit']==53248-e['cost']
            assert support==e['activation'] and eligible==e['activated']
            values=defaultdict(set)
            for r in eligible:
                for k,v in r['writes']:values[tuple(k)].add(v)
            conflicts={k for k,v in values.items() if len(v)>1}
            acc=[r for r in eligible if all(tuple(k) not in conflicts for k,v in r['writes'])]
            out=[list(row) for row in X]
            for r in acc:
                for (j,k),v in r['writes']:out[j][k]=v
            status='COMMIT'
            if not st.legal(tuple(map(tuple,out)),t):out=canon(X);acc=[];status='Q_REJECT'
            assert canon(sorted(conflicts))==e['conflict'] and acc==e['accepted'] and status==e['status'] and out==b['rows']
            assert canon([((j,k),X[j][k],out[j][k]) for j in range(3) for k in range(102) if X[j][k]!=out[j][k]])==e['relation_changes']
            assert [[j,k,out[j][9+k]] for j in range(3) if X[j][1]==1 and out[j][0]==X[j][0] and out[j][1]!=0 for k in range(92) if X[j][9+k]==3 and out[j][9+k]!=3]==e['firstfill']
            counts['verified_events']+=1;counts['status_'+status]+=1
            if arm=='baseline_current':
                assert all(e[k]==G[i+s+1][k] for k in ('tick','before','after','status','accepted','offered','relation_changes','pre_rel','image','activation','conflict','firstfill','cost'))
                counts['baseline_archive_matches']+=1
            prev=im
    for s in range(3):
        a,c,b=(D[i,k,s] for k in ('candidate_actual','candidate_control0','baseline_current'))
        if c['after']!=b['after']:controls.append([i,s,'after',c['after'],b['after']])
        if c['conflict']!=b['conflict']:controls.append([i,s,'conflict',c['conflict'],b['conflict']])
        for r in a['accepted']:
            j=r['actor'];x=a['pre_rel'];p=x[j][2];v=x[j][4]
            if r['kind']=='WRITE' and v and a['image']['base']['rows'][j][2]!=c['image']['base']['rows'][j][2]:
                assert any(k[1]==9+p and value==v for k,value in r['writes'])
                positive.append([i,s,j,r['address'],v,p,a['image']['base']['rows'][j][2]])
a=D[240,'candidate_actual',2]; c=D[240,'candidate_control0',2]
assert a['firstfill']==[[1,2,1]] and c['firstfill']==[] and a['image']['base']['rows'][1][9]==2 and c['image']['base']['rows'][1][9]==1
assert a['conflict']==[[0,4]] and [r['kind'] for r in a['accepted']]==['WRITE']
# Product cell is not the causal address input: inspect actual frozen consumed fields.
r=a['accepted'][0];audit={};rel.derive(tuple(map(tuple,a['pre_rel'])),0,56,a['tick'],a['occupied'],a['active'],audit=audit)
assert (1,9) not in dict(audit['consumed']) and dict(audit['consumed'])[(0,2)]==2 and dict(audit['consumed'])[(0,4)]==1
result=dict(counts=counts,offered_relations=offers,control_baseline_differences=controls,nonzero_write_with_p0_divergence=positive,positive_opening240={'actual_tick356_conflicts':a['conflict'],'actual_accepted':a['accepted'],'control_accepted':c['accepted'],'consumed':canon(audit['consumed']),'actual_firstfill':a['firstfill'],'control_firstfill':c['firstfill']},fingerprints=fingerprints,new_machine_transitions=0,scope='archived pre_rel only; INPUT/AGE/GATE not independently replayed')
print(json.dumps(result,indent=2,sort_keys=True))
