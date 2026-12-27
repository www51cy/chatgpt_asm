#!/usr/bin/env python3
"""A: fixed Ming input, compatibility of old field9 organ and verified control feedback.
Single-trit local input-image preimage constraint, no input search or native transition.
"""
from pathlib import Path
import hashlib
SOURCE=Path(__file__).with_name('jcc1b_synced_widechar_startup_analysis.py')
PREVIOUS=SOURCE.with_name('jcc1b_synced_widechar_startup_analysis_result.json')
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()=='d9383b396ec4e61606b49e3e39136912cebe0434eae1e67453246b775eadab8b'
assert hashlib.sha256(PREVIOUS.read_bytes()).hexdigest()=='e7f923bb277e54762c4de28d9e042e32e568521a0b038d954a1258e54a567477'
# Immutable prior analysis definitions; no execution of its driver.
prefix=SOURCE.read_text().split('sys.setprofile(guard)')
assert len(prefix)==2
exec(compile(prefix[0],str(SOURCE),'exec'))
import itertools

def sig(r):return (r.actor,r.address,r.kind,tuple(r.word),r.writes)
def local_record(q,z):
    return dict(G_word0=q['pre'][0][9:13],G_word4=q['pre'][0][13:17],G_word36=q['pre'][0][45:49],G_word44=q['pre'][0][53:57],G_ctrl=q['pre'][0][:9],eligible=[mapkey(r) for r in q['eligible']],committing=[mapkey(r) for r in z['commit']],blocked=z['blocked'],status=z['status'],mat=z['mat'],ctrl=z['ctrl'])

def exact_old_function(steps):
    # Stronger than prior end-value check: actual 0->2 / 2->0 and same-time
    # group cut of all realizing writers, regardless of expression identity.
    out=[]
    for t in range(5,10):
        expect=(0,2) if t%2 else (2,0);z=steps[t];G=z['q']['pre'];Y=z['Y'];key=(0,9)
        writers=[r for r in z['commit'] if (key,expect[1]) in r.writes]
        cut=project(z['q'],frozenset(mapkey(r) for r in writers)) if writers else z
        out.append(dict(t=t,expected=expect,actual=(G[0][9],Y[0][9]),writers=[mapkey(r) for r in writers],group_cut_value=cut['Y'][0][9],functional_match_necessary=bool((G[0][9],Y[0][9])==expect and writers and cut['Y'][0][9]!=expect[1])))
    return out

def chain_possible(steps,tape):
    specs=[(0,(0,4,'NEXT0'),(0,2),7),(1,(0,36,'WRITE'),(0,16),2),(2,(0,4,'ZERO0'),(0,2),0),(3,(0,36,'WRITE'),(0,9),2)]
    rows=[]
    for i,sp,key,val in specs:
        z=steps[i];matches=[r for r in z['commit'] if (r.actor,r.address,r.kind)==sp and (key,val) in r.writes]
        rows.append(dict(stage=i,source=sp,product=(key,val),realized=bool(matches and z['Y'][key[0]][key[1]]==val and z['q']['pre'][key[0]][key[1]]!=val),maps=[mapkey(r) for r in matches]))
    # target chain is explicitly the prior sequence; verify its actual cut conditions if present
    chain=control_material_chain(steps,tape) if all(x['realized'] for x in rows) else None
    strict=bool(chain and all(e['source_cut_source_value']!=e['product'][1] and e['source_cut_reader_value']!=e['reader_product'][1] and e['reader_cut_value']!=e['reader_product'][1] for e in chain['local_edges']) and chain['source_stage1_cut_follow_stage3_field9']!=chain['normal_stage3_field9'])
    return dict(maps=rows,controls=chain,strict_all_three_edges=strict)

def conflict_frontier(z):
    q=z['q'];eligible=q['eligible'];assert len(eligible)<=12
    rows=[];counts=collections.Counter();both=0;both2=0
    positive=(0,36,'WRITE');old_negative=(1,48,'WRITE')
    pkeys={mapkey(r) for r in eligible if (r.actor,r.address,r.kind)==positive and ((0,9),2) in r.writes}
    nkeys={mapkey(r) for r in eligible if (r.actor,r.address,r.kind)==old_negative and ((0,9),0) in r.writes}
    assert len(pkeys)==len(nkeys)==1
    for mask in range(1<<len(eligible)):
        keep=frozenset(mapkey(r) for i,r in enumerate(eligible) if (mask>>i)&1)
        cut=project(q,frozenset(mapkey(r) for r in eligible if mapkey(r) not in keep))
        got=cut['Y'][0][9];comm=frozenset(mapkey(r) for r in cut['commit']);joint=bool(pkeys&comm and nkeys&comm)
        counts[str(got)]+=1;both+=joint;both2+=int(joint and got==2)
        rows.append(dict(mask=mask,target_value=got,status=cut['status'],both_sources_committed=joint,positive_committed=bool(pkeys&comm),negative_committed=bool(nkeys&comm)))
    return dict(tick=q['t'],eligible_maps=[mapkey(r) for r in eligible],word0=q['pre'][0][9:13],result_counts=dict(counts),both_sources_committed=both,both_sources_and_target2=both2,subset_rows=rows)

raw=gzip.decompress((RAW/'boundary_00.json.gz').read_bytes());w=uh.restore_uh2(raw);X=w.base.rows;Xp=patch(X,[(0,16,1)])
oldraw1=uh.restore_uh2(gzip.decompress((RAW/'boundary_01.json.gz').read_bytes()))
assert oldraw1.base.rows[0][9]==0
tape=(26126,)+(st.ABSENT,)*9
prior=read(PREVIOUS);prev=next(a for a in prior['arms'] if a['arm']=='SET0_patch_syncH' and a['token']==26126)
# Preimage radius is fixed: one additional trit in row0 48 content cells only,
# preserve field10 post-input=2, the table index for raw writes {0,2}.
# Two alternatives for each of 48 cells exhaust the radius. No input token search.
input0=Xp[0][9:57];out0=physics.widened(input0,26126)
probes=[];options=[]
for i,v in enumerate(input0):
    for new in range(3):
        if new==v:continue
        c=list(input0);c[i]=new;after=physics.widened(c,26126)
        diff=[[k+9,a,b] for k,(a,b) in enumerate(zip(out0,after)) if a!=b]
        r=dict(coord=[0,i+9],old=v,new=new,output_diff=diff,output_word0=after[:4],output_word4=after[4:8],output_word36=after[36:40],output_word44=after[44:48],restores_table_field10=after[1]==2,restores_word_tail_10_11=after[1:3]==(2,0))
        probes.append(r)
        if r['restores_table_field10']:options.append(r)
assert len(probes)==96 and len(options)==4
assert [(r['coord'][1],r['new']) for r in options]==[(9,0),(10,0),(11,2),(17,0)]
assert [r['coord'][1] for r in options if r['restores_word_tail_10_11']]==[9]
# One *conditional* second-trit repair only, driven by the unique exact word
# restore's measured collateral conflicting ZERO0 at addr44. Keep all other
# input-image cells exactly fixed; enumerate 46 x 2 trit changes, not a wider
# machine search. Keep candidates changing one output cell of addr44 only.
exact=patch(Xp,[(0,9,0)]);base2=exact[0][9:57];out2=physics.widened(base2,26126)
assert out2[:4]==(2,2,0,0) and out2[4:8]==(1,0,1,0) and out2[44:48]==(1,0,2,2)
comp_probes=[];comp_options=[];word_matches=0
for i,v in enumerate(base2):
    if i in (0,7):continue
    for new in range(3):
        if new==v:continue
        c=list(base2);c[i]=new;after=physics.widened(c,26126)
        dif=[[k+9,a,b] for k,(a,b) in enumerate(zip(out2,after)) if a!=b]
        word_guard=after[:8]==out2[:8] and after[36:40]==out2[36:40] and after[44:46]!=(1,0)
        isolated=bool(word_guard and len(dif)==1 and 53<=dif[0][0]<=56)
        rec=dict(coord=[0,i+9],old=v,new=new,output_diff=dif,word_guard=word_guard,isolated_collateral_repair=isolated,word44=after[44:48])
        comp_probes.append(rec);word_matches+=word_guard
        if isolated:comp_options.append(rec)
assert len(comp_probes)==92 and word_matches==9 and [(r['coord'][1],r['new']) for r in comp_options]==[(53,0),(53,1),(54,0),(54,2)]

def group_feedback_and_phase_diagnosis(steps,label):
    # The restored old addr0 and new addr36 co-write at t1/t3.
    def group(z,key,val):return frozenset(mapkey(r) for r in z['commit'] if (key,val) in r.writes)
    g1=group(steps[1],(0,16),2);g3=group(steps[3],(0,9),2)
    assert {m[:2] for m in g1}=={(0,0),(0,36)} and {m[:2] for m in g3}=={(0,0),(0,36)}
    z1=project(steps[1]['q'],g1);z2=project(prep(z1['Y'],z1['Hn'],2,tape[2]));z3=project(prep(z2['Y'],z2['Hn'],3,tape[3]))
    cutg3=project(steps[3]['q'],g3)
    # Causal diagnostic with external, state-dependent removal, not a legal
    # new machine law. No other relation is removed from the trajectory.
    z=steps[3];after=[]
    for i in range(4,10):
        q=prep(z['Y'],z['Hn'],i,tape[i]);rm=frozenset(mapkey(r) for r in q['eligible'] if q['pre'][0][9]==2 and (r.actor,r.address,r.kind)==(0,36,'WRITE'))
        z=project(q,rm)
        # Cut all realizing writers of desired output from the same filtered
        # relation set; compare with phase's matched exact old source cut.
        desired=0 if i%2==0 else 2;key=(0,9)
        group_out=frozenset(mapkey(r) for r in z['commit'] if (key,desired) in r.writes)
        exact_src=frozenset(mapkey(r) for r in z['commit'] if (r.actor,r.address)==((1,48) if i%2==0 else (0,0)))
        group_cut=project(q,rm|group_out);exact_cut=project(q,rm|exact_src)
        ww,cp=checkpoint(z['Y'],z['Hn'],i+1,tape,i+1,st.GRANT-z['cost'])
        after.append(dict(tick=i,removed=sorted(rm),G_word0=q['pre'][0][9:13],value_before=q['pre'][0][9],value_after=z['Y'][0][9],commits=[mapkey(r) for r in z['commit']],group_writers=sorted(group_out),group_cut_value=group_cut['Y'][0][9],exact_old_source_cut_value=exact_cut['Y'][0][9],checkpoint_sha256=sha(cp),checkpoint_image=ww.image()))
    actual4=local_record(steps[4]['q'],steps[4])
    assert [r['value_after'] for r in after]==[0,2,0,2,0,2] and [r['tick'] for r in after if r['removed']]==[4,6,8]
    assert z1['Y'][0][16]==0 and z2['Y'][0][2]==9 and z3['Y'][0][9]==0 and cutg3['Y'][0][9]==0
    return dict(arm=label,stage1_group_writers=sorted(g1),stage1_group_cut_field16=z1['Y'][0][16],stage1_group_cut_follow_stage2_P0=z2['Y'][0][2],stage1_group_cut_follow_stage3_field9=z3['Y'][0][9],stage3_group_writers=sorted(g3),stage3_group_cut_field9=cutg3['Y'][0][9],uncut_stage4=actual4,phase_selective_external_cut=after,scope='external diagnostic removal of addr36 at field9=2 only; not endogenous gate, model candidate, or native trajectory')

sys.setprofile(guard)
try:
    # Independently rebuild original raw run, including full old checkpoint identity.
    raw_matches=0;orig=[]
    ox,oh=w.base.rows,w.history
    for t in range(10):
        z=project(prep(ox,oh,t,st.ABSENT));ox,oh=z['Y'],z['Hn']
        ww,cp=checkpoint(ox,oh,t+1,w.base.tape,t+1,st.GRANT-z['cost'])
        assert cp==gzip.decompress((RAW/f'boundary_{t+1:02}.json.gz').read_bytes());raw_matches+=1;orig.append(z)
    o5=orig[5];o7=orig[7]
    original_table=local_record(o7['q'],o7)
    assert original_table['G_word0']==(0,2,0,1) and o7['Y'][0][9]==2
    arms=[];reference_steps,reference_records,reference_start=run(Xp,tape)
    assert all(r['checkpoint_sha256']==p['checkpoint_sha256'] for r,p in zip(reference_records,prev['stage_records']))
    ref5=reference_steps[5]
    assert ref5['q']['pre'][0][9:13]==(0,1,2,1) and ref5['Y'][0][9]==1
    frontier=conflict_frontier(ref5)
    # Are the needed old combination-table trits even destinations of any
    # offered relation on the observed positive feedback trajectory?
    needed=[(0,10),(0,11)]
    destinations=[dict(tick=i,coord=key,offers=[mapkey(r) for r in z['q']['offers'] if any(k==key for k,v in r.writes)],actual=[c for c in z['mat'] if tuple(c[:2])==key]) for i,z in enumerate(reference_steps) for key in needed]
    for name,r,rows in [('prior_reference',None,Xp)]+[(f'additional_field{r["coord"][1]}_{r["new"]}',r,patch(Xp,[(0,r['coord'][1],r['new'])])) for r in options]+[('field9_only_no_field16_patch',None,patch(X,[(0,9,0)]))]+[(f'isolated_compensation_field{r["coord"][1]}_{r["new"]}',r,patch(exact,[(0,r['coord'][1],r['new'])])) for r in comp_options]:
        if name=='prior_reference':steps,records,start=reference_steps,reference_records,reference_start
        else:steps,records,start=run(rows,tape)
        old=old_contributions(steps);functional=exact_old_function(steps);chain=chain_possible(steps,tape)
        arms.append(dict(arm=name,additional_patch=r,start=start,stage_records=records,phase0=local_record(steps[0]['q'],steps[0]),phase1=local_record(steps[1]['q'],steps[1]),original_exact_phase=old,old_exact_count=sum(x['preserved_necessary'] for x in old),functional_phase=functional,old_functional_count=sum(x['functional_match_necessary'] for x in functional),chain=chain,mat_count=sum(len(z['mat']) for z in steps),matched_old_traces=sum(x['actual']==tuple(x['expected']) for x in functional),group_phase_diagnosis=group_feedback_and_phase_diagnosis(steps,name) if name in ('isolated_compensation_field53_1','isolated_compensation_field54_2') else None))
        print(name,'old exact',arms[-1]['old_exact_count'],'functional',arms[-1]['old_functional_count'],'chain',chain['strict_all_three_edges'],'field9',[z['field9'] for z in records],flush=True)
finally:sys.setprofile(None)
assert not forbidden
result=dict(scope='local radius one of row0 content at fixed prior patch and one fixed Ming input; complete 96 one-trit probes, four table-restoring candidates plus reference and ablation; one targeted second-trit isolated repair of collateral ZERO0, 92 probes and four isolated-repair projections; external constructed H=X, no native transitions',prior_commit='9d1cf9213786799968665ba1bc0566a033cfedea',source_checkpoint_sha256=sha(raw),old_checkpoint_matches=raw_matches,isolated_input_ROM_evaluations=190,one_trit_input_image_probes=probes,table_restoring_preimages=options,conditional_compensation_probes=comp_probes,conditional_word_matches=word_matches,isolated_compensation_candidates=comp_options,original_stage7=original_table,reference_stage5=local_record(ref5['q'],ref5),stage5_eligible_subset_frontier=frontier,needed_trit_destinations=destinations,arms=arms,helper_counts=dict(helper_counts),crosschecks=crosschecks,Q_REJECT=q_rejects,native_calls=len(forbidden))
(HERE/'jcc1b_joint_composition_constraint_analysis_result.json').write_bytes(canon(result)+b'\n')
print('subsets',frontier['result_counts'],frontier['both_sources_committed'],frontier['both_sources_and_target2'])
