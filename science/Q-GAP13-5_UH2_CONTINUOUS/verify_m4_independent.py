#!/usr/bin/env python3
"""D finite independent M4 tests; usage python -I script REPO; not natural run."""
import sys,json,gzip,hashlib,itertools
from pathlib import Path
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'artifacts/M4_JOINT_PRODUCTION_COMPOSITION'))
import m4_candidate as m
import u1r
from u1r import state as st
calls={'step':0,'advance_state':0}
os,oa=u1r.step,u1r.advance_state
def ss(*a,**k):calls['step']+=1;return os(*a,**k)
def aa(*a,**k):calls['advance_state']+=1;return oa(*a,**k)
u1r.step,u1r.advance_state=ss,aa
def evs(e,k):return [x for x in e if x['kind']==k]
def pmap(w,b):return tuple(w.material[c] for c in m.PRODUCT_BY_BASE[b])
def mmap(w,b):return tuple((w.material[b+i]+v)%3 for i,v in ((1,1),(2,2),(3,1)))
def summ(w,e,o):
    return {'digest':w.state.digest(),'products':{str(b):pmap(w,b) for b in (0,8,16)},'units':{str(b):w.material[b:b+8] for b in (0,8,16)},'events':e,'commit':o['commit'],'legacy_accepted':o['legacy_observation']['accepted'],'legacy_firstfill':o['legacy_observation']['firstfill']}
def source(y,tape=None):return m.make_fixture(producer_word=(1,(y[0]-1)%3,(y[1]-2)%3,(y[2]-1)%3),tape=tape)
ys=list(itertools.product(range(3),repeat=3))
raw=(root/'artifacts/U1_R_G1/world.jsonl.gz').read_bytes();plain=gzip.decompress(raw)
assert hashlib.sha256(raw).hexdigest()=='4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c'
assert hashlib.sha256(plain).hexdigest()=='519b0ad2ba027f3aaaaa5a7f233427808ce6cf781aeae931a89763293747fa80'
records=[json.loads(l) for l in plain.splitlines()]
archive=[]
for i in range(0,320,8):
    g=records[i:i+8];r=g[0]
    w=u1r.World.from_base(u1r.BaseWorld(r['profile'],tuple(map(tuple,r['history'])),r['tick'],tuple(z['token'] for z in g)))
    for r in g:
        assert w.digest()==r['before']
        a,o=u1r.step(w);assert a.digest()==r['after']
        b,e,ob=m.M4World(w).step();c,ec,oc=m.M4World(w).step(False)
        assert not m.is_candidate_state(w) and a.digest()==b.state.digest()==c.state.digest() and m.canon(o)==m.canon(ob['legacy_observation']) and not e and not ec and oc is None
        archive.append({'tick':r['tick'],'before':r['before'],'after':r['after'],'trigger':False});w=a
archive_calls=dict(calls)
# Re-use D's real writer shape; change only existing material at the targeted key.
def writer(target,value,initial=3,channel_init=None):
    x=m.make_fixture(tape=(st.ABSENT,)*64)
    if channel_init is not None:
        for i,v in enumerate(channel_init):x=x.with_material_cell(60+i,v)
    x=x.with_material_cell(target,initial)
    rows=[list(r) for r in x.state.base.rows]
    rows[0][st.M:st.BORN]=[2,1,0,0]*23
    rows[0][st.M+48:st.M+52]=[0,2,0,0]
    rows[0][st.P0]=target;rows[0][st.R0]=value
    rows=tuple(map(tuple,rows));h=[list(r) for r in rows];h[0][st.R0]=(value+1)%3
    return m.M4World(st.HistoryWorld(st.World('compat',rows,0,(st.ABSENT,)*64,0,st.GRANT),tuple(map(tuple,h))))
def pair(x,target,value):
    old,lo=u1r.step(x.state);a,e,o=x.step();b,eb,ob=x.step(False)
    assert a.state.digest()==b.state.digest() and eb==[] and ob is None
    rr=[r for r in lo['accepted'] if ((1,st.M+target),value) in r['writes']]
    assert rr and old.base.rows[1][st.M+target]==value and m.canon(lo)==m.canon(o['legacy_observation'])
    return {'target':target,'value':value,'old_accepted':rr,'initial':x.material[target],'legacy':old.base.rows[1][st.M+target],'final':a.material[target],'start':x.state.image(),'after':summ(a,e,o),'record_parity':True}
old9=[pair(writer(t,v),t,v) for t in (80,81,82) for v in range(3)]
assert all(c['final']==c['legacy'] and c['after']['commit']['old_firstfill_end_to_end_preserved'] and evs(c['after']['events'],'M4_PRODUCE') for c in old9)
same9=[pair(writer(t,v,v),t,v) for t in (60,61,62) for v in range(3)]
assert sum(c['final']!=c['legacy'] for c in same9)==6
assert all(c['after']['commit']['old_accepted_write_fields_end_to_end_preserved']==(c['final']==c['legacy']) for c in same9)
# Mixed-source channel: old write changes one cell; remaining two are pre-existing inventory.
# Candidate A blocked, but channel remains full and B forms despite no current A product.
mix=pair(writer(60,2,0,channel_init=(0,1,2)),60,2)
assert not evs(mix['after']['events'],'M4_PRODUCE') and evs(mix['after']['events'],'M4_FORM_PROPAGATE')
# 27 true ordinary cases with actual B/C formation; matched exact blocking tests
cases=[]
for y in ys:
    x=source(y);a,e,o=x.step();b,eb,ob=a.step();c,ec,oc=b.step()
    assert [r['base'] for r in evs(eb,'M4_PRODUCE')]==[0,8]
    assert [r['base'] for r in evs(ec,'M4_PRODUCE')]==[0,8,16]
    assert [r['base'] for r in evs(ec,'M4_FEEDBACK')]==[0,8,16]
    assert len(evs(eb,'M4_COMBINE_FORM'))==1
    assert not [r for r in eb+ec if r['kind']=='M4_OWNERSHIP_BLOCK']
    blocks=[]
    for target in (0,8):
        d,ed,od=m.counterfactual_step(a,block_production=(target,))
        assert not evs(ed,'M4_COMBINE_FORM') and d.material[16:24]==(3,)*8
        blocks.append({'blocked':target,'after':summ(d,ed,od)})
    d,ed,od=m.counterfactual_step(b,block_production=(0,8))
    assert pmap(d,16)==pmap(c,16) and [r['base'] for r in evs(ed,'M4_PRODUCE')]==[16]
    cases.append({'source':y,'B':mmap(a,8),'C':mmap(b,16),'step1':summ(a,e,o),'step2':summ(b,eb,ob),'step3':summ(c,ec,oc),'before_formation_blocks':blocks,'after_formation_both_block':summ(d,ed,od)})
assert len({c['C'] for c in cases})==3
# Independent algebraic composition across all context pairs (not extra native transitions).
formula=[]
for c1,c2 in itertools.product(range(3),repeat=2):
    vals=[]
    for y in ys:
        pa=m.proc_map(y,c1);mb=m.propagate_map(pa,c1);a=m.proc_map(y,c2);b=m.proc_map(mb,c2);z=m.combine_map(a,b,c2)
        vals.append((y,z))
    assert len({z for y,z in vals})==3
    formula.append({'c1':c1,'c2':c2,'distinct_C':len({z for y,z in vals}),'mapping':vals})
d={'archive':archive,'archive_calls':archive_calls,'old_firstfill_9':old9,'same_value_9':same9,'mixed_channel_false_provenance':mix,'ordinary27':cases,'context_pair_algebra':formula,'total_fixed_calls':calls}
print(json.dumps(d,sort_keys=True,separators=(',',':')))
