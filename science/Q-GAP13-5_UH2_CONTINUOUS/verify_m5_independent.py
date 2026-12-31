#!/usr/bin/env python3
"""D finite M5 tests; python -I script REPO. No new natural trajectory."""
import sys,json,itertools,hashlib,gzip
from pathlib import Path
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'artifacts/M5_ACCEPTED_WRITE_VERSIONED_ORGANIZATION'))
import m5_candidate as m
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
def obs(x,e,o):return {'complete_digest':x.complete_digest(),'state':snap(x),'events':e,'commit':o['commit'],'legacy_accepted':o['legacy_observation']['accepted'],'legacy_firstfill':o['legacy_observation']['firstfill']}
def paired(x):
    a,lo=u1r.step(x.state);b,e,o=x.step();c,ec,oc=x.step(False)
    assert b.complete_digest()==c.complete_digest() and not ec and oc is None
    assert m.canon(lo)==m.canon(o['legacy_observation'])
    return a,lo,b,e,o
def parent(x,target,value,op=(0,2,0,0),dual=False):
    rows=[list(r) for r in x.state.base.rows]
    rows[0][st.M:st.BORN]=[2,1,0,0]*23
    rows[0][st.M+48:st.M+52]=op
    if dual:rows[0][st.M+52:st.M+56]=op
    rows[0][st.P0]=target;rows[0][st.R0]=value
    rows=tuple(map(tuple,rows));h=[list(r) for r in rows];h[0][st.R0]=(value+1)%3
    if op==(1,1,0,0):h[0][st.M+48]=2
    return m.M5World(st.HistoryWorld(st.World('compat',rows,x.tick,(st.ABSENT,)*64,0,st.GRANT),tuple(map(tuple,h))),x.prov)
def writer(t,v,initial=3,prod=None,dual=False):
    x=m.make_fixture(source_base=52,tape=(st.ABSENT,)*64,product_init=prod)
    if x.material[t]!=initial:x=x.with_material_cell(t,initial)
    return parent(x,t,v,dual=dual)
old=[]
for t in (80,81,82,60,61,62):
    for v in range(3):
        x=writer(t,v,3 if t>=80 else v);a,lo,b,e,o=paired(x)
        assert any(((1,st.M+t),v) in r['writes'] for r in lo['accepted'])
        assert b.material[t]==v and b.prov[t][2]==m.KIND_OLD_WRITE and o['commit']['old_accepted_footprint_all_preserved']
        assert bool(E(e,'M5_PRODUCE'))==(t>=80)
        old.append({'target':t,'v':v,'start':snap(x),'after':obs(b,e,o)})
x=writer(60,2,0,(0,1,2));a,lo,b,e,o=paired(x)
assert not E(e,'M5_FORM') and not E(e,'M5_PRODUCE') and E(e,'M5_RAW_INVENTORY_NOT_EFFECTIVE_PRODUCT')
mixed={'start':snap(x),'after':obs(b,e,o)}
# Same legal content, differing origin labels; INIT-only induction: only OLD tags may be added without trigger.
x=m.make_fixture();z=m.M5World.from_history(x.state)
a,ea,oa=x.step();b,eb,ob=z.step()
assert E(ea,'M5_FORM') and not eb and not ob['commit']['trigger'] and not m.recognize_units(b.material,b.prov)[0]
genesis={'same_inner_digest':x.inner_digest()==z.inner_digest(),'pre_genesis':snap(x),'pre_init':snap(z),'genesis_after':obs(a,ea,oa),'init_after':obs(b,eb,ob)}
# Accepted old writer alters core coefficient or same-value core provenance; M5 uses pre-old unit
stale=[]
for value in (0,1,2):
    x=parent(m.make_fixture(source_base=52,tape=(st.ABSENT,)*64),53,value)
    a,lo,b,e,o=paired(x)
    assert any(((1,st.M+53),value) in r['writes'] for r in lo['accepted'])
    assert E(e,'M5_PRODUCE') and E(e,'M5_FORM')
    assert not m.recognize_units(a.base.rows[1][st.M:st.BORN],tuple(m._old_footprint(x.state,a,lo,x.prov,a.base.tick)[3]))[0]
    stale.append({'value':value,'start':snap(x),'legacy_material':a.base.rows[1][st.M:st.BORN],'after':obs(b,e,o)})
# Same-value two real writers, footprint retains both, state provenance retains last only.
x=writer(60,1,1,dual=True);a,lo,b,e,o=paired(x)
writers=[r for r in lo['accepted'] if ((1,st.M+60),1) in r['writes']]
assert len(writers)==2
joint={'start':snap(x),'writers':writers,'after':obs(b,e,o)}
# Legal old SEAL transforms allocated S1 into live S2, candidate still writes its products using old S1 unit.
x=m.make_fixture(source_base=52,tape=(st.ABSENT,)*64)
for i,v in enumerate(x.material):
    if v==3:x=x.with_material_cell(i,0)
x=parent(x,60,0,op=(1,1,0,0));a,lo,b,e,o=paired(x)
assert a.base.rows[1][st.S]==2 and E(e,'M5_PRODUCE') and b.state.base.rows[1][st.S]==2
seal={'start':snap(x),'old_s':a.base.rows[1][st.S],'old_material':a.base.rows[1][st.M:st.BORN],'after':obs(b,e,o)}
# Checkpoint validation negative controls: valid outer hash is not semantic validity.
x=m.make_fixture()
bad=[]
for key,val in [(0,-1),(0,99),(1,-1),(2,'UNKNOWN'),(3,''),(4,99),(4,2)]:
    d=json.loads(x.checkpoint());d['candidate']['provenance'][1][key]=val
    d['sha256']=m.sha(m.canon(d['candidate']))
    try:y=m.M5World.restore(m.canon(d));bad.append({'field':key,'value':val,'accepted':True,'entry':y.prov[1]})
    except Exception as exc:bad.append({'field':key,'value':val,'accepted':False,'error':str(exc)})
assert all(c['accepted'] for c in bad)
# Future-dated forged product in a complete (invalid-origin) input is accepted as feedback without actual production.
x=m.make_fixture().with_material_cell(0,0)
p=tuple(x.material[:4]);y=m.eval_rule(p,(0,0,1))
for j,v in enumerate(y):x=x.with_material_cell(8+j,v)
u=m.recognize_units(x.material,x.prov)[0][0];pp=list(x.prov)
for j,v in enumerate(y):pp[8+j]=(1,10+j,m.KIND_PRODUCE,u['source_tag'],v)
legacy,lo=u1r.step(x.state)
R,_=m.runtime_operand(x.state,legacy,pp)
pp[8]=(1,10+(-R[1])%3,m.KIND_PRODUCE,u['source_tag'],y[0])
x=m.M5World(x.state,tuple(pp))
assert m.runtime_operand(x.state,legacy,pp)[0]==(0,0,1)
x=m.M5World.restore(x.checkpoint());b,e,o=x.step()
assert not E(e,'M5_PRODUCE') and E(e,'M5_FEEDBACK') and b.material[0]==1
forged={'start':snap(x),'after':obs(b,e,o)}
# Pure arithmetic: coefficient vector is a true varying linear map; zero rank and degeneracy counts.
def rank(A):
    A=[list(r) for r in A];r=0
    for k in range(3):
        p=next((i for i in range(r,3) if A[i][k]%3),None)
        if p is None:continue
        A[r],A[p]=A[p],A[r];inv=pow(A[r][k]%3,-1,3);A[r]=[(v*inv)%3 for v in A[r]]
        for i in range(3):
            if i!=r:
                a=A[i][k];A[i]=[(v-a*w)%3 for v,w in zip(A[i],A[r])]
        r+=1
    return r
ranks=[]
for a,b,c in itertools.product(range(3),repeat=3):
    A=((a+1,b,c),(b,c+1,a),(c,a,b+1));ranks.append({'coeff':[a,b,c],'rank':rank(A),'distinct_outputs':len({m.eval_rule((1,a,b,c),R) for R in itertools.product(range(3),repeat=3)})})
print(json.dumps({'old_controls':old,'mixed':mixed,'genesis':genesis,'stale_core':stale,'joint':joint,'seal':seal,'invalid_checkpoint':bad,'forged_feedback':forged,'ranks':ranks,'fixed_step_calls':calls},sort_keys=True,separators=(',',':')))
