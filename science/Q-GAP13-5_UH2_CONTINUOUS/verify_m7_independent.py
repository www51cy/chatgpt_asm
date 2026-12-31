#!/usr/bin/env python3
"""D M7 targeted fixed legal fixtures; python3 -I script REPO. No natural run."""
import sys,json,gzip
from pathlib import Path
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'artifacts/M7_COMMON_STATE_IDENTITY_RESOURCE_LAW'))
import m7_candidate as m
import u1r
from u1r import state as st
calls=0
orig=u1r.step
def count(*a,**kw):
    global calls
    calls+=1
    return orig(*a,**kw)
u1r.step=count
def events(e,k):return [z for z in e if z['kind']==k]
def result(x,e,o):return {'state':x.complete_image(),'events':e,'commit':o['commit'],'old_accepted':o['legacy_observation']['accepted']}
def paired(x):
    l,lo=u1r.step(x.state)
    a,e,o=x.step(True);b,f,p=x.step(False)
    assert a.complete_digest()==b.complete_digest() and f==[] and p is None
    assert m.canon(lo)==m.canon(o['legacy_observation'])
    return l,lo,a,e,o
def from_image(im):
    return m.M7World(st.HistoryWorld.restore(st._checkpoint(im)))
def attach(x,target=90,value=1,n=1,activate=True,tick=None):
    b=x.state.base
    rows=[list(r) for r in b.rows]
    rows[0][st.M:st.BORN]=[2,1,0,0]*23
    for i in range(n):rows[0][st.M+48+4*i:st.M+52+4*i]=[0,2,0,0]
    rows[0][st.P0]=target;rows[0][st.R0]=value
    if tick is not None:
        rows[0][st.BORN]=tick;rows[1][st.BORN]=tick
    rows=tuple(map(tuple,rows))
    h=[list(r) for r in rows]
    if activate:h[0][st.R0]=(value+1)%3
    return m.M7World(st.HistoryWorld(st.World('compat',rows,b.tick if tick is None else tick,(st.ABSENT,)*64,0,st.GRANT),tuple(map(tuple,h))))
# Exact historical D M6 inputs, not substituted dense nontrigger cases.
d=json.loads(gzip.decompress((root/'science/Q-GAP13-5_UH2_CONTINUOUS/d_m6_independent_result.json.gz').read_bytes()))
old_controls=[]
for rec in d['writer_capacity']+[d['nontrigger_writer_capacity']]:
    x=from_image(rec['start']['inner']);l,lo,a,e,o=paired(x)
    n=rec.get('n',9)
    ar=[r for r in lo['accepted'] if any(j==1 and st.M<=k<st.BORN for (j,k),v in r['writes'])]
    assert len(ar)==n and o['commit']['old_accepted_footprint_all_preserved']
    old_controls.append({'n':n,'start':x.complete_image(),'old_credit':l.base.credit,'after':result(a,e,o)})
# All-HOLE entry positive and causal alternatives; trigger-domain multiple writers.
blank=m.make_blank_origin_fixture()
entry=[]
for n in (1,8,9,10,11):
    x=attach(blank,n=n);l,lo,a,e,o=paired(x)
    assert len(lo['accepted'])==n and len(events(e,'M7_FORM_OLD_MATERIAL_ORIGIN'))==1
    assert a.material[90]==1 and o['commit']['old_accepted_footprint_all_preserved']
    entry.append({'n':n,'start':x.complete_image(),'old_credit':l.base.credit,'after':result(a,e,o)})
for target,val,active in [(90,1,False),(90,2,True),(5,1,True)]:
    x=attach(blank,target,val,activate=active);l,lo,a,e,o=paired(x)
    assert bool(events(e,'M7_FORM_OLD_MATERIAL_ORIGIN'))==(target==90 and active)
    entry.append({'target':target,'value':val,'active':active,'start':x.complete_image(),'after':result(a,e,o)})
a1,e1,o1=blank.step()
# Matched product revalue between actual production and formation.
a2,e2,o2=a1.step()
p0=events(e2,'M7_PRODUCE')[0]['output_map']; f0=events(e2,'M7_FORM')[0]['new_p']
revalue=[]
for j in range(3):
    v=p0.copy();v[j]=(v[j]+1)%3
    a,e,o=m.counterfactual_step(a1,product_override={0:v})
    f=events(e,'M7_FORM')[0]
    assert f['new_p']==f0 and f['reads_effective_products'][0]['output_map']==p0
    assert tuple(a.material[8:11])==tuple(v)
    assert events(e,'M7_FEEDBACK_SOURCE_INVALID') and not events(e,'M7_FEEDBACK')
    revalue.append({'modified_field':8+j,'before':p0,'after_product':v,'after':result(a,e,o)})
# Current-structure admission without genuine formation history, synthetic tick0.
pre=blank
for i,v in enumerate(a1.material):
    if v!=m.HOLE:pre=pre.with_material_cell(i,v)
pre=attach(pre,activate=False)
pre=m.M7World.restore(pre.checkpoint())
l,lo,a,e,o=paired(pre)
assert pre.tick==0 and not lo['accepted'] and events(e,'M7_PRODUCE') and events(e,'M7_FORM')
origin={'start':pre.complete_image(),'after':result(a,e,o)}
# Seven formed units from same fixed fixture, no extension past submitted 9-step horizon.
cur=blank
for k in range(9):cur,e,o=cur.step()
assert len(m.recognize_units(cur.material))==7
# Fill all holes except one gap 91 by explicitly labelled synthetic boundary edits.
dense=cur
for j,v in enumerate(dense.material):
    if v==m.HOLE and j!=91:dense=dense.with_material_cell(j,0)
assert list(dense.material).count(3)==1 and len(m.recognize_units(dense.material))==7
gap=[]
for active in (False,True):
    x=attach(dense,91,1,activate=active);l,lo,a,e,o=paired(x)
    n=len(events(e,'M7_PRODUCE'))
    assert n==(0 if active else 7)
    assert a.state.base.rows[1][st.S]==1
    if active:assert len(lo['accepted'])==1 and a.material[91]==1 and not m.recognize_units(a.material)
    gap.append({'active':active,'start':x.complete_image(),'old_credit':l.base.credit,'after':result(a,e,o),'units_final':len(m.recognize_units(a.material))})
# Non-blank entry: actual content firstfill followed by separately matched program writer.
x=m.make_blank_origin_fixture(target=5);first,e,o=x.step()
assert first.material[5]==1 and not e
x=attach(first,90,1)
l,lo,a,e,o=paired(x)
assert len(lo['accepted'])==1 and a.material[90]==1 and not e
ordering={'start':x.complete_image(),'after':result(a,e,o)}
# High-tick actual triggered commitment rather than submitted trigger=false test.
x=attach(blank,90,1,tick=1000000);l,lo,a,e,o=paired(x)
assert a.tick==1000001 and events(e,'M7_FORM_OLD_MATERIAL_ORIGIN')
high={'start':x.complete_image(),'after':result(a,e,o)}
print(json.dumps({'reviewed':'08ff905933c3ef488f3d90774bbeb2efe3bbea54','old_M6_controls':old_controls,'entry':entry,'ordinary_step2':result(a2,e2,o2),'product_revalue':revalue,'synthetic_origin':origin,'last_hole':gap,'content_before_program':ordering,'high_tick_trigger':high,'fixed_step_calls':calls},sort_keys=True,separators=(',',':')))
