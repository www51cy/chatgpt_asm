#!/usr/bin/env python3
"""Independent JCE-1 audit using frozen derive/composition/latent-history helpers only."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'bases/U1-R/src'))
from u1r import state as st, relations as rel, resources
from u1r import unified_basis_v1 as ub, unified_history_v2 as uh
from u1r.combination_v1 import _latent_history
SHA='19d3d5148c43270a6d14ecdfba6c251956fbd1ba'
EXPECTED='4f58a41039fa929856dbf065a30fefb591f5f25b3a90d6dde40dce93bc3d4db6'
p=HERE/'existing_product_enabling_analysis.json'
assert hashlib.sha256(p.read_bytes()).hexdigest()==EXPECTED
d=json.loads(p.read_bytes())
deps=[x for g in ('sources','implementation_module_sources') for x in d[g].values()]
for x in deps:
    assert hashlib.sha256((ROOT/x['path']).read_bytes()).hexdigest()==x['sha256']
jce=d['unified_organization_dependency_model']['causal_endpoint_discrimination']
fixed=json.loads((ROOT/d['sources']['fixed8']['path']).read_bytes())
cont=json.loads((ROOT/d['sources']['continuous8']['path']).read_bytes())
f0,f1=fixed['events']['S_uh2_rule_chain']['candidate'][:2]
c0=cont['events']['S_endogenous_cond_chain']['candidate'][0]
def grid(x): return tuple(map(tuple,x))
def setup(e,patch={}):
    return st.patch(grid(e['pre_rel']),patch),grid(e['history_before']),e['tick'],e['token']
b2={(0,9+i):v for i,v in enumerate((0,2,0,2))}|{(0,7):517}
c1={(0,2):1,(0,4):0}
defs=[setup(f0),setup(c0),setup(f0,b2),setup(f1,c1),setup(f0,b2|c1)]
def key(r):
    return hashlib.sha256(json.dumps({'actor':r.actor,'address':r.address,'kind':r.kind,'word':r.word,
                                     'writes':r.writes},sort_keys=True,separators=(',',':')).encode()).hexdigest()
def desc(r): return [r.actor,r.address,r.kind,list(r.word),[[list(k),v] for k,v in r.writes]]
def coords(A,B):return [[j,k] for j,(x,y) in enumerate(zip(A,B)) for k,(a,b) in enumerate(zip(x,y)) if a!=b]
def fields(X,Y,material=False):
    return [{'field':[j,k],'pre':X[j][k],'value':Y[j][k]} for j,k in coords(X,Y) if not material or st.M<=k<st.BORN]
forbidden=[]
def guard(f,e,a):
    n=f.f_code.co_name
    if e=='call' and '/u1r/' in f.f_code.co_filename and (n in {'step','prepare','physical','advance_state','input_one','age_one','gate_one'} or n.startswith(('step_','advance_','evolve','_evolve'))):
        forbidden.append(n);raise RuntimeError(n)
def stage(X,H,t,tok,remove=None):
    assert st.legal(X,t) and st.legal(H,t)
    act=tuple(i for i,r in enumerate(X) if r[st.S] in (2,3))
    occ=tuple(i for i,r in enumerate(X) if r[st.S])
    offers=[r for i in act for a in range(0,92,4) if (r:=rel.derive(X,i,a,t,occ,act)) is not None]
    delta=ub._delta_dict(H,X)
    E=[r for r in offers if r.writes and uh._effective_reads(r)&delta.keys()]
    targets=remove if isinstance(remove,set) else {remove}
    hit=any(key(r) in targets for r in E)
    elig=[r for r in E if key(r) not in targets]
    _,nonmat,nontern,invalid,rejected,part,pvalues,conflicts,lookups,comp=ub._prepare_composition(X,elig)
    cost=resources.work_cost(act,occ,tok,range(0,92,4))+uh.FIXED_HISTORY_COST+uh.LATENT_RETENTION_COST+sum(1+len(uh._effective_reads(r)) for r in offers)+comp
    assert cost<=st.GRANT
    Y,_,commit,_,_,_,_,_,status=ub._compose_ub1(X,part,pvalues,conflicts,lookups,t)
    assert status=='COMMIT' and st.legal(Y,t)
    clear=frozenset(k for r in commit for k in uh._effective_reads(r) if k in delta)
    HH,_=_latent_history(H,X,delta,clear)
    return dict(X=X,H=H,Y=Y,HH=HH,cost=cost,status=status,hit=hit,offers=offers,eligible=E,commit=commit,changed=fields(X,Y,True),clear=clear,blocked=sorted(set(nonmat)|set(nontern)|set(invalid)),values=pvalues,lookups=lookups)
def seq(s,remove=None,indices=range(4),n=4):
    X,H,t,tok=s;rs=[]
    for i in range(n):
        a=stage(X,H,t+i,tok,remove if i in indices else None)
        rs.append(a);X,H=a['Y'],a['HH']
    return rs
# Independently reconstruct the four published candidate arms from original bytes.
import itertools
J=d['unified_organization_dependency_model']['joint_composition_candidate']
words=J['construction']['words']
for w in words['provenance'].values():
    assert hashlib.sha256((ROOT/w['source']).read_bytes()).hexdigest()==w['sha256']
uc1=json.loads((ROOT/words['provenance']['W4']['source']).read_bytes())
wide=json.loads((ROOT/words['provenance']['W8']['source']).read_bytes())
ming=wide['events']['S_wide_unicode_ming']['candidate'][0]
ascii_=wide['events']['S_wide_ascii_A']['candidate'][0]
blocks=[tuple(map(int,uc1['length4_validation']['rows'][10]['word'])),tuple(ming['pre_rel'][0][45:49]),tuple(ascii_['pre_rel'][0][49:53])]
assert blocks==[(1,0,1,0),(0,2,2,1),(2,2,2,2)]
assert blocks==[tuple(words[k]) for k in ('W4_actor0_addr4_fields13_16','W8_actor0_addr8_fields17_20','W12_actor0_addr12_fields21_24')]
X0,H0,T,tok=defs[0]
def constructed(indices):
    return st.patch(X0,{(0,13+4*i+j):v for i in indices for j,v in enumerate(blocks[i])}),H0,T,tok
def rd(r):
    return {'actor':r.actor,'address':r.address,'kind':r.kind,'word':list(r.word),'reads':[[list(k),v] for k,v in r.reads],'writes':[[list(k),v] for k,v in r.writes]}
def raw_product(a):
    return {tuple(w['field']):(w['pre'],w['value']) for w in a['changed']}
def readers(a,prev,t):
    X=a['X']; act=tuple(i for i,r in enumerate(X) if r[st.S] in (2,3));occ=tuple(i for i,r in enumerate(X) if r[st.S])
    edges=[]; exact=[]
    W=raw_product(a)
    for r in a['commit']:
        traces={};assert rel.derive(X,r.actor,r.address,t,occ,act,audit=traces)==r
        got=dict(traces['consumed']);overlap=sorted(set(prev)&set(got))
        if not overlap:continue
        assert all(got[c]==prev[c][1]==X[c[0]][c[1]] for c in overlap)
        edges.append({'reader':[r.actor,r.address,r.kind,list(r.word)],'previous_product_coords':[list(c) for c in overlap],
           'previous_product_values_after':[prev[c][1] for c in overlap],'current_material_output_nonempty':bool(W)})
        # Strict reader-local attribution: raw proposal matches committed value on a genuinely changed material field.
        realized=[[list(c),v] for c,v in r.writes if c in W and W[c][1]==v]
        cut=stage(X,a['H'],t,tok,({key(r)}|old) if a['hit'] else {key(r)})
        local_effect=fields(a['Y'],cut['Y'],True)
        exact.append({'reader':desc(r),'old_exact':key(r) in old,'previous_consumed_material':[[list(c),got[c]] for c in overlap],
            'realized_current_changed_material_writes':realized,'matched_single_map_cut_material_differences':local_effect,
            'matched_single_map_cut_history_differences':fields(a['HH'],cut['HH']),
            'reader_cut_cost':cut['cost']})
    return edges,exact
def check_arm(A,record,require_check=True):
    prev={};stage_records=[]; strict=[]; necessary=[]
    for i,(a,r) in enumerate(zip(A,record['records'])):
        e,ex=readers(a,prev,T+i)
        predicted={'stage':i,'status':a['status'],'q_legal':True,'requested_cost':a['cost'],'within_GRANT':True,
            'blocked_keys':[list(k) for k in a['blocked']],'suppressed_old_at_stage':a['hit'],'eligible_count':len(a['eligible']),
            'all_eligible_committed':len(a['commit'])==sum(not(a['hit'] and key(m) in old) for m in a['eligible']),
            'participants':[rd(m) for m in a['commit']],'derived_offer_count':len(a['offers']),
            'changed_material':a['changed'],'changed_controls':[w for w in fields(a['X'],a['Y']) if w['field'][1]<st.M],
            'material_output_nonempty':bool(a['changed']),'reader_edges_from_previous_material_product':e,
            'rows_after':[list(row) for row in a['Y']],'history_after':[list(row) for row in a['HH']]}
        assert predicted==r,(record['mode'],i,[(k,predicted[k],r[k]) for k in predicted if predicted[k]!=r[k]])
        if any(x['realized_current_changed_material_writes'] for x in ex):strict.append(i)
        if any(x['realized_current_changed_material_writes'] and x['matched_single_map_cut_material_differences'] for x in ex):necessary.append(i)
        stage_records.append({'stage':i,'reader_edges_with_attribution':ex,'old_participants':[desc(m) for m in a['commit'] if key(m) in old]})
        prev=raw_product(a)
    assert record['material_output_stages']==[i for i,a in enumerate(A) if a['changed']]
    assert record['productive_reader_output_stages']==[i for i,r in enumerate(record['records']) if r['changed_material'] and r['reader_edges_from_previous_material_product']]
    return {'mode':record['mode'],'matched_stage_records':len(A),'strict_reader_local_changed_material_stages':strict,
        'single_reader_cut_necessary_for_current_material_output_stages':necessary,'attribution':stage_records}
sys.setprofile(guard)
try:
    old=set(key(r) for r in stage(X0,H0,T,tok)['commit'])
    assert old==set(J['construction']['old_exact_offer_keys'])
    S=constructed(range(3));Xc=S[0]
    Xsh=st.patch(Xc,{(0,9):0,(0,12):1})
    xsh=(Xsh,H0,T,tok)
    base=seq(S,n=10);cut=seq(S,old,{0},n=10);cut_s=seq(S,old,range(10),n=10);sham=seq(xsh,old,{0},n=10)
    ref=J['paired_controls']
    checks=[check_arm(base,J['baseline_candidate']),check_arm(cut,ref['old_cut_stage0']),check_arm(cut_s,ref['old_cut_sustained']),check_arm(sham,ref['equal_value_sham_preinstall_old_products_and_suppress_old_stage0'])]
    # Stage-local counterfactuals from exact baseline states, and late interval cut
    # of only the already-mapped old producers. No external force-enabling.
    late=[]
    for i,a in enumerate(base):
        if i<3:continue
        cases=[]
        for mask in [set(old)]+[{k} for k in sorted(old)]+[{key(r)} for r in a['commit'] if r.actor==0 and r.address==0]:
            z=stage(a['X'],a['H'],T+i,tok,mask)
            cases.append({'removed_keys':sorted(mask),'hit':z['hit'],'material_differences_from_baseline':fields(a['Y'],z['Y'],True),
                'history_differences_from_baseline':fields(a['HH'],z['HH']),'changed_material_if_cut':z['changed'],'valid_within_grant':True})
        late.append({'stage':i,'baseline_material':a['changed'],'baseline_table_lookups':a['lookups'],'cases':cases})
    # Check v59's limited inherited-frontier field changes against D v58
    # and independently reconstruct all new ineligible-map singleton records.
    p58=HERE/'jce1_v58_independent_result.json'
    assert hashlib.sha256(p58.read_bytes()).hexdigest()=='038ac5538257374a494961374d9173db1d7634d5a23bcba52dd3488cc3a4cf9d'
    prior=json.loads(p58.read_bytes())
    frontier=jce['support_balance_ledger']['output_frontier_constraint']
    fr={(x['origin'],x['trajectory'],x['stage']):x for x in frontier['stage_results']}
    paths={}
    for sd,record in zip(defs,jce['results']):
        orig=record['state'];B=seq(sd,n=8)
        olds={key(r) for r in B[0]['commit']}
        if not record['archived_old']:olds&=old
        for name,targets,indices in [('baseline',None,set()),('all_old_stage0_once_release',olds,{0}),('all_old_from_stage1_sustained',olds,set(range(1,8)))]+[('single_first_dropout_'+k,{k},{0}) for k in sorted(olds)]:
            A=seq(sd,targets,indices,n=8)
            for i,a in enumerate(A):
                if a['H']!=a['X'] and a['Y']==a['X']:paths[orig,name,i]=(a,sd[2]+i,sd[3])
    assert set(paths)==set(fr)
    n_hyp=0
    for oldrecord in prior['frontier_stage_records']:
        ident=tuple(oldrecord['identity']);a,t,token=paths[ident];r=fr[ident];expected=oldrecord['remote_recomputed'].copy()
        expected['max_changed_coordinates_in_subset']=expected.pop('max_changed_rows_in_subset')
        expected['is_unsuppressed_baseline_trajectory']=ident[1]=='baseline'
        potential=[]
        for m in a['offers']:
            if not m.writes or m in a['eligible']:continue
            X=a['X'];act=tuple(i for i,v in enumerate(X) if v[st.S] in (2,3));occ=tuple(i for i,v in enumerate(X) if v[st.S])
            for c,v in m.writes:
                if X[c[0]][c[1]]==v:continue
                prep=ub._prepare_composition(X,[m]);Y,_,_,_,_,_,_,_,status=ub._compose_ub1(X,prep[5],prep[6],prep[7],prep[8],t)
                cost=resources.work_cost(act,occ,token,range(0,92,4))+uh.FIXED_HISTORY_COST+uh.LATENT_RETENTION_COST+sum(1+len(uh._effective_reads(q)) for q in a['offers'])+prep[9]
                assert cost<=st.GRANT and status=='COMMIT'
                mm=rd(m);mm.pop('reads')
                potential.append({'map':mm,'coord':list(c),'proposed_value':v,'current_value':X[c[0]][c[1]],'map_currently_eligible':False,
                    'hypothetical_single_map_if_selected_not_authorized':{'status':status,'requested_cost':cost,'q_legal':True,'changed_material':fields(X,Y,True)}})
                n_hyp+=1
        expected['potential_changing_maps']=potential
        assert r==expected,(ident,r,expected)
    prevagg=prior['v58_new_fields_verified']['aggregate'];split=prior['v58_new_fields_verified']['baseline_vs_intervention_split']
    agg=prevagg|{'baseline_vs_intervention_counts':{'unsuppressed_baseline':sum(split['baseline'].values()),'intervention':sum(split['intervention'].values()),'classification_counts_baseline':split['baseline'],'classification_counts_intervention':split['intervention']}}
    assert agg==frontier['aggregate']
    # The existing model state projection (rows,H) may repeat; t advances,
    # and the full physical future state including input/resource is not closed here.
    period2=[i for i in range(8) if base[i]['Y']==base[i+2]['Y'] and base[i]['HH']==base[i+2]['HH']]
    late_s=seq(S,old,range(4,10),n=10)
    # Minimality test: restore subsets of only the three original archived blocks.
    # No new word search, no native execution. May reveal a block not required.
    subsets=[]
    for n in range(4):
        for indices in itertools.combinations(range(3),n):
            sd=constructed(indices)
            A=seq(sd,n=10);C=seq(sd,old,{0},n=10)
            # same material horizon and old-dependence as published, with no artificial reader
            out=[i for i,a in enumerate(A) if a['changed']]
            cout=[i for i,a in enumerate(C) if a['changed']]
            subsets.append({'installed_blocks':[['W4','W8','W12'][i] for i in indices],
                'baseline_material_output_stages':out,'old_cut_material_output_stages':cout,
                'no_blocked_all_eligible_commit':all(not a['blocked'] and len(a['eligible'])==len(a['commit']) for a in A),
                'full_horizon_old_gated_output':len(out)==10 and not set(range(3,10))&set(cout),
                'last_material':A[-1]['changed'],
                'nonconstant_period2_out_state_start_indices':[i for i in range(8) if A[i]['Y']==A[i+2]['Y'] and A[i]['HH']==A[i+2]['HH'] and A[i]['Y']!=A[i+1]['Y']],
                'actual_changed_initial_coordinates':len(coords(X0,sd[0]))})
    # Additional value-rescue contrast: copy the preinstalled old-produced values into
    # H as well, eliminating those two artificial differences. This is a mathematical
    # clamp with changed H, explicitly not an unmodified native history or physical run.
    Hmatch=st.patch(H0,{(0,9):0,(0,12):1})
    matched_rescue=seq((Xsh,Hmatch,T,tok),old,{0},n=10)
    synced_patch_H=st.patch(H0,{tuple(w['field']):w['value'] for w in fields(X0,Xc)})
    synced=seq((Xc,synced_patch_H,T,tok),n=10)
    synced_cut=seq((Xc,synced_patch_H,T,tok),old,{0},n=10)
    # Compare old stage0 output vs two value preinstallation rescue arms.
    # Ensure interval recurring case is also present without patch-induced start delta.
    # The only single-block candidate that retained nonconstant recurrence, checked
    # with its constructed patch synchronized into H to remove the artificial initial
    # support at the edited material coordinates.
    single=constructed([0]);Xs=single[0]
    Hs=st.patch(H0,{tuple(w['field']):w['value'] for w in fields(X0,Xs)})
    one_sync=seq((Xs,Hs,T,tok),n=10)
    one_sync_cut=seq((Xs,Hs,T,tok),old,{0},n=10)
    stronger_minimal_witness={'actual_patch':fields(X0,Xs),'start_delta':[[*k,*v] for k,v in sorted(ub._delta_dict(Hs,Xs).items())],
        'material_stages':[i for i,a in enumerate(one_sync) if a['changed']],
        'old_cut_material_stages':[i for i,a in enumerate(one_sync_cut) if a['changed']],
        'nonconstant_period2_indices':[i for i in range(8) if one_sync[i]['Y']==one_sync[i+2]['Y'] and one_sync[i]['HH']==one_sync[i+2]['HH'] and one_sync[i]['Y']!=one_sync[i+1]['Y']],
        'material_outputs':[[i,a['changed']] for i,a in enumerate(one_sync)],
        'all_status_commit_no_blocked':all(not a['blocked'] for a in one_sync+one_sync_cut)}
    synced_detail={'start_delta':[[*k,*v] for k,v in sorted(ub._delta_dict(synced_patch_H,Xc).items())],
        'material_stages':[i for i,a in enumerate(synced) if a['changed']],
        'old_cut_material_stages':[i for i,a in enumerate(synced_cut) if a['changed']],
        'period2_indices':[i for i in range(8) if synced[i]['Y']==synced[i+2]['Y'] and synced[i]['HH']==synced[i+2]['HH']],
        'same_stages_out_state':[i for i,a in enumerate(synced) if a['Y']==base[i]['Y'] and a['HH']==base[i]['HH']],
        'stage0_participants':[desc(r) for r in synced[0]['commit']]}
finally:sys.setprofile(None)
def output_stages(A):return [i for i,a in enumerate(A) if a['changed']]
def equal_phases(A,B):return [{'stage':i,'X_out_equal':a['Y']==b['Y'],'H_out_equal':a['HH']==b['HH']} for i,(a,b) in enumerate(zip(A,B))]
result={'audited_commit':SHA,'result_sha256':EXPECTED,'dependencies_matched':len(deps),
    'new_uc1_dependency_sha256':words['provenance']['W4']['sha256'],'word_provenance_verified':True,'inherited_frontier_rows_verified':len(fr),'new_ineligible_singleton_fields_verified':n_hyp,
    'actual_candidate_initial_patch':fields(X0,Xc),'candidate_initial_history_delta':[[*k,*v] for k,v in sorted(ub._delta_dict(H0,Xc).items())],
    'strict_native_or_physics_entry_calls':len(forbidden),'arms':checks,'same_X_H_period2_out_state_start_indices':period2,
    'late_matched_cut':late,'late_sustained_cut_from_stage4_material_stages':output_stages(late_s),
    'rescue_matches_baseline':equal_phases(base,sham),'matched_history_rescue_material_stages':output_stages(matched_rescue),
    'matched_history_rescue_matches_baseline':equal_phases(base,matched_rescue),'all_block_subsets':subsets,
    'patch_history_synchronized_control':synced_detail,'one_block_history_synchronized_control':stronger_minimal_witness,'widechar_source_input_change_overlap':{'W8':[r for r in ming['input_changes'] if r[0]==0 and 45<=r[1]<49],'W12':[r for r in ascii_['input_changes'] if r[0]==0 and 49<=r[1]<53]},
    'scope':'All independent checks are pure relation-stage mathematical model from archived or explicitly constructed states, no native transition; subsets and history edits are labeled counterfactuals.'}
print(json.dumps(result,indent=1,sort_keys=True))
