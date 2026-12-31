#!/usr/bin/env python3
"""Independent D fixed legal M8 controls; python -I script REPO. No new natural run."""
import sys,json,gzip,itertools
from pathlib import Path
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'artifacts/M8_MINIMAL_UNIT_WHOLE_COMPOSITION'))
import m8_candidate as m
import evaluate_m8_candidate as ev
import u1r
from u1r import state as st
calls=0
original=u1r.step
def counted(*a,**kw):
    global calls
    calls+=1
    return original(*a,**kw)
u1r.step=counted
def select(e,k): return [z for z in e if z['kind']==k]
def snap(x,e,o):
    return {'after':x.complete_image(),'events':e,'commit':o['commit'],'old_accepted':o['legacy_observation']['accepted']}
def pair(x):
    old,lo=u1r.step(x.state)
    a,e,o=x.step(True); b,f,p=x.step(False)
    assert m.canon(lo)==m.canon(o['legacy_observation'])
    assert a.checkpoint()==b.checkpoint() and f==[] and p is None
    assert st.legal(a.state.base.rows,a.tick)
    return old,lo,a,e,o
def attach(x,target=90,value=1,n=1,active=True,tick=None):
    b=x.state.base; rows=[list(r) for r in b.rows]
    rows[0][st.M:st.BORN]=[2,1,0,0]*23
    for i in range(n): rows[0][st.M+48+4*i:st.M+52+4*i]=[0,2,0,0]
    rows[0][st.P0]=target;rows[0][st.R0]=value
    if tick is not None:
        rows[0][st.BORN]=tick;rows[1][st.BORN]=tick
    rows=tuple(map(tuple,rows)); h=[list(r) for r in rows]
    if active: h[0][st.R0]=(value+1)%3
    return m.M8World(st.HistoryWorld(st.World('compat',rows,b.tick if tick is None else tick,(st.ABSENT,)*64,0,st.GRANT),tuple(map(tuple,h))))
def form(e): return [z for z in e if z['kind'] in ('M8_FORM','M8_FORM_REPLACE')]
def summarize(x,old,lo,a,e,o):
    return {'start':x.complete_image(),'old_credit':old.base.credit,'old_accepted':len(lo['accepted']),'actual_old_material_writes':o['commit']['old_material_writes'],'produced':len(select(e,'M8_PRODUCE')),'feedback':len(select(e,'M8_FEEDBACK')),'units':len(m.recognize_units(a.material)),'old_preserved':o['commit'].get('old_accepted_footprint_all_preserved'),'events':e,'after':a.complete_image()}
# Exact old M6 counterexample states: M8 is not M7 and may not recognize old signed shapes.
d=json.loads(gzip.decompress((root/'science/Q-GAP13-5_UH2_CONTINUOUS/d_m6_independent_result.json.gz').read_bytes()))
capacity=[]
for rec in d['writer_capacity']+[d['nontrigger_writer_capacity']]:
    x=m.M8World(st.HistoryWorld.restore(st._checkpoint(rec['start']['inner'])))
    old,lo,a,e,o=pair(x)
    n=rec.get('n',9); ar=[r for r in lo['accepted'] if any(j==1 and st.M<=k<st.BORN for (j,k),v in r['writes'])]
    assert len(ar)==n and o['commit']['old_accepted_footprint_all_preserved']
    capacity.append({'n':n,'trigger':o['commit']['trigger'],**summarize(x,old,lo,a,e,o)})
blank=m.make_blank_origin_fixture()
entry=[]
for n in (1,8,9,10,11):
    x=attach(blank,n=n);old,lo,a,e,o=pair(x)
    assert len(lo['accepted'])==n and len(select(e,'M8_FORM_OLD_MATERIAL_ORIGIN'))==1 and a.material[90]==1
    entry.append({'n':n,**summarize(x,old,lo,a,e,o)})
high=attach(blank,tick=1000000);old,lo,a,e,o=pair(high)
assert a.tick==1000001 and select(e,'M8_FORM_OLD_MATERIAL_ORIGIN')
high_result=summarize(high,old,lo,a,e,o)
# Same submitted 9-boundary chain; retain actual rules and maps at replacement.
states=[blank]; chain=[]
for i in range(9):
    x=states[-1];a,e,o=x.step(True);states.append(a)
    chain.append({'step':i+1,'units_before':[list(u['p']) for u in m.recognize_units(x.material)],'units_after':[list(u['p']) for u in m.recognize_units(a.material)],'events':e})
dense=states[9]
for j,v in enumerate(dense.material):
    if v==m.HOLE and j!=91: dense=dense.with_material_cell(j,0)
assert len(m.recognize_units(dense.material))==7
# Actual old writes on six reserved marker cells, both alternate trits, with same X in paired arms.
marker=[]
for c in m.ORG_MARKER_CELLS:
    for v in (0,1,2):
        if v==dense.material[c]:continue
        case={'cell':c,'old_value':dense.material[c],'supply':v,'arms':[]}
        for active in (False,True):
            x=attach(dense,c,v,active=active);old,lo,a,e,o=pair(x)
            assert len(lo['accepted'])==int(active)
            assert all(old.base.rows[1][st.M+j]==dense.material[j] for j in range(84))
            assert len(select(e,'M8_PRODUCE'))==(0 if active else 7)
            assert len(m.recognize_units(a.material))==(0 if active else 7)
            case['arms'].append({'active':active,**summarize(x,old,lo,a,e,o)})
        marker.append(case)
# Prior ordering counterexample remains: content first, install separately a legal program writer.
x=m.make_blank_origin_fixture(target=5);a,e,o=x.step(True);assert a.material[5]==1 and not e
x=attach(a,90,1);old,lo,a,e,o=pair(x);assert len(lo['accepted'])==1 and a.material[90]==1 and not e
ordering=summarize(x,old,lo,a,e,o)
# Claimed any program-region offset: marker writes conflict with mandatory marker group.
entry_marker=[]
for c in m.ORG_MARKER_CELLS:
    x=attach(blank,c,1);old,lo,a,e,o=pair(x)
    assert len(lo['accepted'])==1 and a.material[c]==1 and not m.recognize_units(a.material) and not select(e,'M8_FORM_OLD_MATERIAL_ORIGIN')
    entry_marker.append({'cell':c,**summarize(x,old,lo,a,e,o)})
# Identical relative parent-child wiring with child in slot2, not slot1.
def swap_child(x):
    def perm(rr):
        rr=[list(r) for r in rr];rr[1],rr[2]=rr[2],rr[1]
        for r in rr:
            for k in (st.PARENT,st.CHILD):
                h=r[k]
                if h:
                    slot=(h>>1)&255
                    r[k]=st.handle({0:0,1:2,2:1}[slot],h>>9)
        return tuple(map(tuple,rr))
    b=x.state.base
    return m.M8World(st.HistoryWorld(st.World(b.profile,perm(b.rows),b.tick,b.tape,b.cursor,b.credit),perm(x.state.history)))
slot=[]
for x in (blank,swap_child(blank)):
    old,lo,a,e,o=pair(x)
    assert len(lo['accepted'])==1
    slot.append({'start':x.complete_image(),'old_writes':lo['accepted'],'after':a.complete_image(),'events':e,'trigger':o['commit']['trigger']})
assert len(select(slot[0]['events'],'M8_FORM_OLD_MATERIAL_ORIGIN'))==1 and not slot[1]['events']
# Formation aggregation weight divisible by 3: all 2 alternatives per product cell.
# Compare ordinary formation at 3 ready units and saturation replacement at 7.
weighted=[]
for count,base in [(3,0),(3,24),(7,0),(7,24),(7,60)]:
    x=states[count];a,e,o=x.step(True);f=form(e)[0]; src=next(z for z in select(e,'M8_PRODUCE') if z['base']==base); p=src['output_map']
    for j in range(3):
        for val in (0,1,2):
            if val==p[j]:continue
            v=list(p);v[j]=val
            aa,ee,oo=m.counterfactual_step(x,product_override={base:v})
            ff=form(ee)[0];rr=next(z for z in ff['reads_effective_products'] if z['base']==base)
            change=ff['new_p']!=f['new_p']
            assert rr['actual_material']==v and change==(base==0)
            weighted.append({'units':count,'source_base':base,'cell':base+8+j,'before':p,'after_product':v,'normal_new_p':f['new_p'],'intervention_new_p':ff['new_p'],'changes_formation':change,'source_feedback_invalid':any(z['base']==base for z in select(ee,'M8_FEEDBACK_SOURCE_INVALID')),'source_feedback':any(z['base']==base for z in select(ee,'M8_FEEDBACK')),'replacement':ff['kind']=='M8_FORM_REPLACE','start':x.complete_image(),'after':aa.complete_image(),'events':ee})
# Pure mathematical checksum structure: six coordinates have period three, at most nine possibilities by A,B mod3.
marks=set()
for coeff in itertools.product(range(3),repeat=3):
    p=(1,*coeff);f=m.fword_for_p(p)
    mark=tuple(m.org_markers([(0,p,f)])); assert mark[:3]==mark[3:]
    marks.add(mark)
# Valid current-function single unit initially at base12, formation into earlier span0.
earlier=[]
for coeff in itertools.product(range(3),repeat=3):
    p=(1,*coeff);f=m.fword_for_p(p);x=blank
    for i,v in enumerate(p+f):x=x.with_material_cell(12+i,v)
    x=x.with_material_cell(23,m.unit_check(p,f,12))
    for c,v in zip(m.ORG_MARKER_CELLS,m.org_markers([(12,p,f)])):x=x.with_material_cell(c,v)
    x=ev.attach_old_writer(x,90,1,active=False)
    assert len(m.recognize_units(x.material))==1
    a,e,o=x.step()
    assert len(m.recognize_units(a.material))==2
    earlier.append({'coeffs':coeff,'start':x.complete_image(),'after':a.complete_image(),'events':e})
# Exact full 27-input rule map comparisons, independent of the observed current R.
replacement_maps=[]
for row in chain[7:9]:
    before=tuple(row['units_before'][0]);after=tuple(row['units_after'][0])
    equal=sum(m.eval_rule(before,R)==m.eval_rule(after,R) for R in itertools.product(range(3),repeat=3))
    assert equal==1 and before not in [tuple(p) for p in row['units_after']]
    replacement_maps.append({'step':row['step'],'removed_p':before,'new_p':after,'same_output_inputs':equal,'total_inputs':27,'removed_coeffs_elsewhere':False})
# Resource-size dependence and architecture observations.
sizes=[]
for tape_len in (1,64,1024):
    x=m.make_blank_origin_fixture(tape=(st.ABSENT,)*tape_len)
    sizes.append({'tape_len':tape_len,'complete_json_bytes':len(m.canon(x.complete_image()))})
result={'reviewed':'d2fff3cfddd997668e2ec714bccc205f12ca1d62','fixed_step_calls':calls,'natural_runs':0,'old_m6_controls':capacity,'trigger_writer_capacity':entry,'high_tick':high_result,'nine_step_chain':chain,'marker_loss':marker,'marker_entry_conflicts':entry_marker,'content_before_program':ordering,'slot_permutation':slot,'weighted_material_interventions':weighted,'single_unit_marker_distinct':len(marks),'earlier_span_controls':earlier,'replacement_full_maps':replacement_maps,'tape_size':sizes}
print(json.dumps(result,sort_keys=True,separators=(',',':')))
