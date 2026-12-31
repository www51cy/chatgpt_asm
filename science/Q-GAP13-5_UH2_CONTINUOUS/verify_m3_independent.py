#!/usr/bin/env python3
"""D fixed finite audit; no natural run. Run from repository: python script REPO."""
import sys,json,gzip,hashlib,itertools
from pathlib import Path
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'artifacts/M3_UNIFIED_ACTIVE_INHERITANCE'))
import m3_candidate as m
import u1r
from u1r import state as st
calls={'step':0,'advance_state':0}
orig_step,orig_advance=u1r.step,u1r.advance_state
def step(*a,**k):
    calls['step']+=1
    return orig_step(*a,**k)
def adv(*a,**k):
    calls['advance_state']+=1
    return orig_advance(*a,**k)
u1r.step,u1r.advance_state=step,adv
def T(y):return ((y[1]+y[2])%3,(y[0]+2*y[2]+1)%3,(2*y[0]+y[1])%3)
def out(w):return list(w.material[80:83])
def events(e,k):return [x for x in e if x['kind']==k]
def summary(w,e,o):
    return {'digest':w.state.digest(),'out':out(w),'units':[list(w.material[b:b+8]) for b in (0,8)],'events':e,'legacy_status':o['status'],'legacy_accepted':o['accepted'],'legacy_firstfill':o['firstfill'],'legacy_after':o['after'],'credit':w.state.base.credit}
ys=list(itertools.product(range(3),repeat=3))
def source(y):return m.make_fixture(producer_word=(1,(y[0]-1)%3,(y[1]-2)%3,(y[2]-1)%3))
# True archive replays independent of C evaluator; never chain M3 after into archive.
raw=(root/'artifacts/U1_R_G1/world.jsonl.gz').read_bytes()
plain=gzip.decompress(raw)
assert hashlib.sha256(raw).hexdigest()=='4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c'
assert hashlib.sha256(plain).hexdigest()=='519b0ad2ba027f3aaaaa5a7f233427808ce6cf781aeae931a89763293747fa80'
records=[json.loads(l) for l in plain.splitlines()]
archive=[]
for i in range(0,320,8):
    group=records[i:i+8]; a=group[0]
    w=u1r.World.from_base(u1r.BaseWorld(a['profile'],tuple(map(tuple,a['history'])),a['tick'],tuple(x['token'] for x in group)))
    for r in group:
        assert w.digest()==r['before']
        old,obs=u1r.step(w);assert old.digest()==r['after']
        new,e,no=m.M3World(w).step(); nf,ef,of=m.M3World(w).step(False)
        assert new.state.digest()==old.digest()==nf.state.digest() and m.canon(obs)==m.canon(no) and not e and not ef and of is None
        archive.append({'tick':r['tick'],'before':r['before'],'after':r['after'],'trigger':m.is_candidate_state(w),'legal':st.legal(new.state.base.rows,new.tick)})
        w=old
assert len(archive)==320 and not any(x['trigger'] for x in archive)
archive_calls=dict(calls)
# Actual output, not the C override: 27 sources, compare literal ordinary transition
# with the already registered single-X source suppression control.
cases=[]
for y in ys:
    x=source(y);a,e,o=x.step()
    formed=events(e,'M3_FORM'); z=list(T(y))
    assert len(formed)==1 and formed[0]['source_function_map']==list(y) and formed[0]['composed_new_function_map']==z
    assert out(a)==list(y) and a.material[0]==a.material[8]==1
    b,eb,ob=a.step(); c,ec,oc=b.step()
    assert len(events(eb,'M3_OUTPUT_CONFLICT_REJECT'))==1 and len(events(ec,'M3_OUTPUT_CONFLICT_REJECT'))==1
    assert out(b)==out(c)==[3,3,3] and b.material[0]==b.material[8]==c.material[0]==c.material[8]==1
    s=a.with_material_cell(0,0); d,ed,od=s.step(); assert out(d)==z and len(events(ed,'M3_PRODUCE'))==1
    cases.append({'y':y,'z':z,'start':x.state.image(),'step1':summary(a,e,o),'step2_no_intervention':summary(b,eb,ob),'step3_no_intervention':summary(c,ec,oc),'step2_suppress_source':summary(d,ed,od)})
# Explicit legal old child writer to shared output, history R0 difference activates.
def writer_fixture(target,value):
    x=m.make_fixture(tape=(st.ABSENT,)*64)
    rows=[list(r) for r in x.state.base.rows]
    rows[0][st.M:st.BORN]=[2,1,0,0]*23 # unsupported filler
    rows[0][st.M+48:st.M+52]=[0,2,0,0] # WRITE even arg, child
    rows[0][st.P0]=target;rows[0][st.R0]=value
    rows=tuple(map(tuple,rows));h=[list(r) for r in rows];h[0][st.R0]=(value+1)%3
    h=tuple(map(tuple,h));base=st.World('compat',rows,0,(st.ABSENT,)*64,0,st.GRANT)
    return m.M3World(st.HistoryWorld(base,h))
write_cases=[]
for target in (80,81,82):
    for value in range(3):
        x=writer_fixture(target,value);old,lo=u1r.step(x.state);a,e,o=x.step()
        accepted=[r for r in lo['accepted'] if ((1,st.M+target),value) in r['writes']]
        if not accepted:continue
        assert m.canon(o)==m.canon(lo)
        write_cases.append({'target':target,'value':value,'old_value':old.base.rows[1][st.M+target],'candidate_value':a.material[target],'old_firstfill':lo['firstfill'],'accepted_writers':accepted,'start':x.state.image(),'after':summary(a,e,o)})
assert any(x['old_value']!=x['candidate_value'] for x in write_cases)
# One recognized dormant unit enables another invalid-signature unit.
x=m.make_fixture(producer_word=(0,0,0,0))
a,_,_=source((0,1,1)).step() # don't use this successor; construct legal independent state
y=(0,1,1); p=(1,(y[0]-1)%3,(y[1]-2)%3,(y[2]-1)%3); f=list(m.fword_for_map(y)); f[2]=(f[2]+1)%3
for i,v in enumerate(p+tuple(f)):x=x.with_material_cell(8+i,v)
assert m.is_candidate_state(x.state) and not m._is_recognized_unit(tuple(x.material[8:12]),tuple(x.material[12:16]))
a,e,o=x.step();assert any(k['identity'][1]==8 for k in events(e,'M3_PRODUCE'))
bad={'start':x.state.image(),'after':summary(a,e,o),'B_recognized':False}
# Fixed map is constant in runtime external input domain, T is fixed finite alphabet permutation.
sig={tuple(m.fword_for_map(y)) for y in ys}
data={'archive':archive,'archive_calls':archive_calls,'actual_source_cases':cases,'old_writer_cases':write_cases,'invalid_signature_execution':bad,'distinct_signature_words':len(sig),'total_fixed_calls':calls}
print(json.dumps(data,sort_keys=True,separators=(',',':')))
