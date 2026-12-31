#!/usr/bin/env python3
"""D fixed M6 tests; python -I script REPO. No new natural run."""
import sys,json
from pathlib import Path
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'artifacts/M6_ENDOGENOUS_ENTRY_UNIFIED_SEMANTICS'))
import m6_candidate as m
import u1r
from u1r import state as st
calls=0
orig=u1r.step
def counted(*a,**k):
    global calls
    calls+=1
    return orig(*a,**k)
u1r.step=counted
def E(e,k):return [x for x in e if x['kind']==k]
def snap(x):return x.complete_image()
def result(x,e,o):return {'state':snap(x),'digest':x.complete_digest(),'events':e,'commit':o['commit'],'legacy_accepted':o['legacy_observation']['accepted']}
def paired(x):
    a,lo=u1r.step(x.state);b,e,o=x.step();c,ec,oc=x.step(False)
    assert b.complete_digest()==c.complete_digest() and not ec and oc is None
    assert m.canon(lo)==m.canon(o['legacy_observation'])
    return a,lo,b,e,o
def edit_parent(x,n=1,target=58,value=1,active_delta=True):
    rows=[list(r) for r in x.state.base.rows]
    rows[0][st.M:st.BORN]=[2,1,0,0]*23
    for i in range(n):rows[0][st.M+48+4*i:st.M+52+4*i]=[0,2,0,0]
    rows[0][st.P0]=target;rows[0][st.R0]=value
    rows=tuple(map(tuple,rows));h=[list(r) for r in rows]
    if active_delta:h[0][st.R0]=(value+1)%3
    return m.M6World(st.HistoryWorld(st.World('compat',rows,x.tick,(st.ABSENT,)*64,0,st.GRANT),tuple(map(tuple,h))),x.prov)
def reject_both(x):
    outcomes=[]
    for r in (True,False):
        try:a,e,o=x.step(r);outcomes.append({'accepted':True,'digest':a.complete_digest()})
        except Exception as exc:outcomes.append({'accepted':False,'error':type(exc).__name__+': '+str(exc)})
    return outcomes
# True entry and exact negative: remove activating H difference only; wrong supplied value also fails.
x=m.make_endogenous_fixture();a,lo,b,e,o=paired(x)
assert E(e,'M6_PRODUCE') and E(e,'M6_FORM') and E(e,'M6_FEEDBACK')
entry={'start':snap(x),'after':result(b,e,o)}
controls=[]
for xx in (edit_parent(x,active_delta=False),edit_parent(x,value=2)):
    la,loo,bb,ee,oo=paired(xx)
    assert not E(ee,'M6_PRODUCE') and not E(ee,'M6_FORM')
    controls.append({'start':snap(xx),'after':result(bb,ee,oo)})
# 8/9/10/11 actual agreeing simultaneous writers (old firstfill). Frozen authorizes all; check fixed overhead independently.
writer_cases=[]
for n in (8,9,10,11):
    xx=edit_parent(x,n=n);la,loo=u1r.step(xx.state)
    accepted=[r for r in loo['accepted'] if ((1,st.M+58),1) in r['writes']]
    rr=reject_both(xx)
    assert len(accepted)==n
    assert all(r['accepted']==(n<=8) for r in rr)
    writer_cases.append({'n':n,'start':snap(xx),'legacy_after_digest':la.digest(),'legacy_accepted':accepted,'legacy_credit':la.base.credit,'m6':rr})
# Nine agreeing old firstfill writers in nontriggering material: no M6 qualification even if old transition succeeds.
xx=edit_parent(x,n=9,target=80,value=1);la,loo=u1r.step(xx.state)
ar=[r for r in loo['accepted'] if ((1,st.M+80),1) in r['writes']]
assert len(ar)==9 and la.base.rows[1][st.M+58]==3
rr=reject_both(xx);assert all(not r['accepted'] for r in rr)
nontrigger={'start':snap(xx),'legacy_after_digest':la.digest(),'legacy_accepted':ar,'legacy_credit':la.base.credit,'m6':rr}
# Resource boundary synthetic valid complete state: change sequence number only, no material/old physical change.
p=list(b.prov);i=max(range(92),key=lambda i:p[i][1]);p[i]=(p[i][0],m.MAX_SEQ,p[i][2],p[i][3],p[i][4]);cap=m.M6World(b.state,tuple(p))
cap=m.M6World.restore(cap.checkpoint());la,loo=u1r.step(cap.state);rr=reject_both(cap)
assert all(not r['accepted'] for r in rr)
seq={'start':snap(cap),'legacy_after_digest':la.digest(),'legacy_accepted':loo['accepted'],'legacy_credit':la.base.credit,'m6':rr,'modified_cell':i}
# Bounded syntactic historical provenance can falsely authorize an INIT signed word.
q=m.make_endogenous_fixture();q=q.with_material_cell(58,1);q=m.M6World.from_history(q.state)
a0,e0,o0=q.step();assert not e0 and not o0['commit']['trigger']
# no previous accepted fill for signed core; only change one prov entry at current tick
p=list(a0.prov);p[58]=(a0.tick,1,m.KIND_OLD_FILL,m.pack_writers([1]),a0.material[58])
f=m.M6World(a0.state,tuple(p));f=m.M6World.restore(f.checkpoint())
g,ge,go=f.step();h,he,ho=a0.step()
assert E(ge,'M6_PRODUCE') and E(ge,'M6_FORM') and not he and not ho['commit']['trigger']
forged={'baseline_start':snap(a0),'forged_start':snap(f),'baseline_after':result(h,he,ho),'forged_after':result(g,ge,go),'prior_old_accepted':o0['legacy_observation']['accepted']}
# A tick-1 OLD_FILL with value HOLE, arbitrary writer type, and copied duplicate per-cell version
# accepted despite non-INIT event semantics. No cryptographic claim.
bad=[]
for kind,val,idx in [(m.KIND_OLD_FILL,3,90),(m.KIND_PRODUCE,3,90),(m.KIND_FORM,3,90),(m.KIND_OLD_FILL,1,58)]:
    d=json.loads(a0.checkpoint());d['candidate']['provenance'][idx]=[1,1,kind,list(m.pack_writers([1])),val];d['sha256']=m.sha(m.canon(d['candidate']))
    try:t=m.M6World.restore(m.canon(d));bad.append({'cell':idx,'kind':kind,'value':val,'accepted':True})
    except Exception as ex:bad.append({'cell':idx,'kind':kind,'value':val,'accepted':False,'error':str(ex)})
assert all(t['accepted'] for t in bad)
# Recursion actual step2/3, no new horizon; check D only formed at step3
c,ec,oc=b.step();d,ed,od=c.step()
assert E(ec,'M6_FORM') and E(ed,'M6_FORM')
steps=[entry['after'],result(c,ec,oc),result(d,ed,od)]
print(json.dumps({'entry':entry,'entry_controls':controls,'writer_capacity':writer_cases,'sequence_capacity':seq,'nontrigger_writer_capacity':nontrigger,'forged_qualification':forged,'semantic_domain_controls':bad,'recursive_steps':steps,'fixed_step_calls':calls},sort_keys=True,separators=(',',':')))
