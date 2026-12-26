#!/usr/bin/env python3
"""Independent JCE-1 audit using frozen derive/composition/latent-history helpers only."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'bases/U1-R/src'))
from u1r import state as st, relations as rel, resources, physics
from u1r import unified_basis_v1 as ub, unified_history_v2 as uh
from u1r.combination_v1 import _latent_history
SHA='6fcc4172f521cdcc655cde4f756af26d3bfd0404'
EXPECTED='218cb152f8ac99119d72de75d6b6a140fc747a2e288c6426017ef20b65c9a4af'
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
helper_calls={'input_one':0,'age_one':0,'gate_one':0}
def guard(f,e,a):
    n=f.f_code.co_name
    if e=='call' and '/u1r/' in f.f_code.co_filename:
        if n in {'step','prepare','physical','advance_state','_successor'} or n.startswith(('step_','advance_','evolve','_evolve')):
            forbidden.append(n);raise RuntimeError(n)
        if n in helper_calls:
            assert f.f_back.f_code.co_name in ('prepare_projection','input_probe')
            helper_calls[n]+=1
def stage(X,H,t,tok,remove=None,reverse=False):
    assert st.legal(X,t) and st.legal(H,t)
    act=tuple(i for i,r in enumerate(X) if r[st.S] in (2,3))
    occ=tuple(i for i,r in enumerate(X) if r[st.S])
    offers=[r for i in act for a in range(0,92,4) if (r:=rel.derive(X,i,a,t,occ,act)) is not None]
    if reverse:offers.reverse()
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
           'previous_product_values_after':[prev[c][1] for c in overlap],'reader_local_realized_material_writes':[{'target':list(c),'value':v,'final_value':W[c][1],'pre_value':W[c][0]} for c,v in r.writes if c in W and W[c][1]==v],
           'current_stage_material_output_nonempty':bool(W),'reader_local_material_output':any(c in W and W[c][1]==v for c,v in r.writes)})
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
            'material_output_nonempty':bool(a['changed']),'stage_cooccurrence_reader_edges':e,
            'reader_local_material_production_edges':[r for r in e if r['reader_local_material_output']],
            'stage_cooccurrence_reader_output_nonempty':bool(e and a['changed']),
            'reader_local_material_output_nonempty':any(r['reader_local_material_output'] for r in e),
            'rows_after':[list(row) for row in a['Y']],'history_after':[list(row) for row in a['HH']]}
        assert predicted==r,(record['mode'],i,[(k,predicted[k],r[k]) for k in predicted if predicted[k]!=r[k]])
        if any(x['realized_current_changed_material_writes'] for x in ex):strict.append(i)
        if any(x['realized_current_changed_material_writes'] and x['matched_single_map_cut_material_differences'] for x in ex):necessary.append(i)
        stage_records.append({'stage':i,'reader_edges_with_attribution':ex,'old_participants':[desc(m) for m in a['commit'] if key(m) in old]})
        prev=raw_product(a)
    assert record['material_output_stages']==[i for i,a in enumerate(A) if a['changed']]
    assert record['stage_cooccurrence_reader_output_stages']==[i for i,r in enumerate(record['records']) if r['changed_material'] and r['stage_cooccurrence_reader_edges']]
    assert record['reader_local_material_output_stages']==strict
    assert record['reader_overlap_edge_stages']==[i for i,r in enumerate(record['records']) if r['stage_cooccurrence_reader_edges']]
    assert record['reader_local_material_production_edges']==[{'stage':i,'edges':r['reader_local_material_production_edges']} for i,r in enumerate(record['records']) if r['reader_local_material_production_edges']]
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
    # Verify all changed A fields (rather than just the prior v59 evidence).
    lc=J['late_stage_cuts_and_periodicity']
    old_f=next(key(r) for r in stage(X0,H0,T,tok)['commit'] if r.actor==1)
    old_a=next(key(r) for r in stage(X0,H0,T,tok)['commit'] if r.actor==2)
    for i,r in enumerate(lc['stage_cuts'],3):
        a=base[i]
        assert r['stage']==i and r['baseline_material_changed']==a['changed']
        masks={'old_all':old,'old_f879_actor1_addr48':{old_f},'old_121a_actor2_addr48':{old_a},
               'new_actor0_addr0_word0201':{key(m) for m in a['eligible'] if m.actor==0 and m.address==0 and m.word==(0,2,0,1)}}
        for name,mask in masks.items():
            targetkeys=mask&{key(m) for m in a['eligible']}
            if not targetkeys:desired={'eligible_target_found':False,'material_change_present':bool(a['changed']),'changed_material_after_cut':a['changed']}
            else:
                a_cut=stage(a['X'],a['H'],T+i,tok,targetkeys)
                desired={'eligible_target_found':True,'target_keys':sorted(targetkeys),'status':a_cut['status'],
                    'material_change_present':bool(a_cut['changed']),'changed_material_after_cut':a_cut['changed'],
                    'current_material_change_lost':bool(a['changed']) and not bool(a_cut['changed'])}
            assert desired==r['cuts'][name],(i,name,desired,r['cuts'][name])
    assert lc['old_cut_from_stage4_sustained']==[{'stage':i,'material_changed':late_s[i]['changed']} for i in range(4,10)]
    assert lc['period2_complete_rows_history_pairs']=={'pairs_checked':[[i,i+2] for i in range(3,8)],
        'rows_history_equal_t_t_plus_2':[i in period2 for i in range(3,8)],
        'adjacent_states_unequal':[base[i]['Y']!=base[i+1]['Y'] or base[i]['HH']!=base[i+1]['HH'] for i in range(9)]}
    mn=J['minimality_and_smaller_candidate_tests']
    for test in mn['eight_subsets_of_three_blocks']:
        bnames=test['included_blocks'];v=next(q for q in subsets if q['installed_blocks']==bnames)
        sd=constructed([['W4','W8','W12'].index(b) for b in bnames])
        assert test['changed_cell_count']==v['actual_changed_initial_coordinates'] and test['actual_changed_cells']==[[*w['field'],w['pre'],w['value']] for w in fields(X0,sd[0])]
        assert test['baseline_material_output_stages']==v['baseline_material_output_stages'] and test['old_cut_stage0_material_output_stages']==v['old_cut_material_output_stages'] and test['all_commit_q_legal']
    w=mn['W4_single_block_synced_H_candidate_JCC1b']
    assert w['changed_cell_count']==3 and w['actual_changed_cells']==[[*z['field'],z['pre'],z['value']] for z in fields(X0,Xs)]
    assert w['baseline_material_output_stages']==stronger_minimal_witness['material_stages'] and w['old_cut_stage0_material_output_stages']==stronger_minimal_witness['old_cut_material_stages']
    assert w['rows_after']==[[list(r) for r in a['Y']] for a in one_sync]
    assert w['period2_complete_rows_history_equal_stages5_to9'] and stronger_minimal_witness['nonconstant_period2_indices']==[5,6,7] and w['adjacent_states_unequal_stages5_to9'] and w['all_commit_q_legal']
    zz=mn['all_three_blocks_synced_H_control']
    assert zz['actual_changed_cells_count']==10 and zz['baseline_material_output_stages']==synced_detail['material_stages'] and zz['old_cut_stage0_material_output_stages']==synced_detail['old_cut_material_stages']
finally:sys.setprofile(None)
# Boundary projection proof, no call to native prepare/physical/evolve/step/_successor.
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def jsonable(x):return json.loads(canonical(x))
def image(X,H,t,tape,cursor,credit):
    w=uh.UH2World(st.HistoryWorld(st.World('unified',X,t,tape,cursor,credit),H))
    img=jsonable(w.image());payload=canonical(img)
    envelope=b'{"image":'+payload+b',"sha256":"'+sha(payload).encode()+b'"}'
    assert envelope==uh.checkpoint_uh2(w) and uh.restore_uh2(envelope)==w
    return {'image':img,'world_digest':sha(payload),'checkpoint_sha256':sha(envelope)}
def prepare_projection(X,t,token):
    active=tuple(i for i,r in enumerate(X) if r[st.S] in (2,3));occ=tuple(i for i,r in enumerate(X) if r[st.S])
    Xin=X
    for i in active:Xin=physics.input_one(Xin,i,token,active)
    Xage=Xin;kills=[]
    for i in occ:
        Xage,kill=physics.age_one(Xage,i,t,occ);kills.extend(kill)
    Xgate=Xage;gates=[]
    for i in active:
        Xgate,g=physics.gate_one(Xgate,i,active)
        if g is not None:gates.append(g)
    ar=resources.arithmetic_usage(active,token,kills)
    return Xin,Xage,Xgate,kills,gates,ar
def input_probe(X,token):
    active=tuple(i for i,r in enumerate(X) if r[st.S] in (2,3));Y=X
    for i in active:Y=physics.input_one(Y,i,token,active)
    return fields(X,Y,True)
def check_boundary(label,X,H,A):
    ref=J['native_prestart_checkpoint_mapping'][label]
    assert T==0 and tok==st.ABSENT and ref['tape']==[st.ABSENT]*10 and ref['cursor']==0 and ref['credit']==st.GRANT
    tape=tuple(ref['tape']);before=image(X,H,T,tape,0,st.GRANT)
    assert before['image']==ref['complete_checkpoint_image'] and before['checkpoint_sha256']==ref['checkpoint_envelope_sha256'] and before['world_digest']==ref['world_digest']
    assert ref['legal_complete_world'] and ref['checkpoint_restore_digest_matches']
    frames=[before];stages=[]
    for i,a in enumerate(A):
        X=a['X'];H=a['H'];t=T+i
        assert frames[-1]['image']['world']['base']['rows']==[list(z) for z in X]
        assert frames[-1]['image']['world']['history']==[list(z) for z in H]
        Xin,Xage,Xgate,kills,gates,ar=prepare_projection(X,t,tape[i])
        rec={'stage':i,'legal':st.legal(X,t),'input_identity_ABSENT':Xin==X,'age_identity':Xage==X and not kills,'gate_identity':Xgate==X and not gates}
        assert rec==ref['physical_identity_per_stage'][i] and X==Xin==Xage==Xgate and not kills and not gates
        # Frozen preparation enumerates original active/occupied arrays, which
        # remain invariant because every physical helper is identity at these preimages.
        z=stage(Xgate,H,t,tape[i],reverse=True)
        assert z['Y']==a['Y'] and z['HH']==a['HH'] and z['cost']==a['cost'] and set(z['commit'])==set(a['commit'])
        # Explicit complete-world image formula from frozen source; does not call
        # native _successor or any transition endpoint.
        after=image(a['Y'],a['HH'],t+1,tape,i+1,st.GRANT-a['cost'])
        assert after['image']['world']['base']['cursor']==i+1
        stages.append({'stage':i,'physical_identity':rec,'requested_and_charged_cost':a['cost'],'arithmetic_usage':ar,
            'changed_material':a['changed'],'offered':[rd(r) for r in a['offers']],'eligible':[rd(r) for r in a['eligible']],
            'committed':[rd(r) for r in a['commit']],'latent_cleared':[list(c) for c in sorted(a['clear'])],
            'before_digest':frames[-1]['world_digest'],'predicted_after_digest':after['world_digest'],'forward_reverse_composition_match':True})
        frames.append(after)
    end=frames[-1]['image']['world']['base']
    assert end['cursor']==len(end['tape'])==10 and end['tick']==10
    # Identity checks on the complete boundary, not merely rows and H.
    assert len(set(f['world_digest'] for f in frames))==11
    return {'label':label,'initial_checkpoint_sha256':before['checkpoint_sha256'],'initial_digest':before['world_digest'],
        'end_checkpoint_sha256':frames[-1]['checkpoint_sha256'],'end_digest':frames[-1]['world_digest'],'end_tick_cursor_credit':[end['tick'],end['cursor'],end['credit']],
        'at_external_EOF_after_ten_positions':True,'all_11_boundaries_restore_valid':True,
        'not_full_world_periodic':True,'stages':stages,'boundary_images':frames,
        'status':'conditional independent full-state predictions, NOT native observation'}
sys.setprofile(guard)
try:
    boundaries=[check_boundary('JCC1_full_three_block',Xc,H0,base),check_boundary('JCC1b_W4_synced_H',Xs,Hs,one_sync)]
    probe=[]
    for label,X in [('JCC1_full_three_block',Xc),('JCC1b_W4_synced_H',Xs)]:
        for name,event in [('Ming',ming),('ASCII_A',ascii_)]:
            diffs=input_probe(X,event['token'])
            probe.append({'candidate':label,'archived_token':event['token'],'archived_label':name,
                'input_only_changed_coordinates':len(diffs),'actor0_changed_coordinates':[w for w in diffs if w['field'][0]==0],
                'identity':not diffs,'scope':'INPUT helper only; no AGE/GATE or relation-phase calculation for these tokens, no new trajectory'})
finally:sys.setprofile(None)
# Native event schema uses content-relative offsets: enumerate(zip(rows[M:M+48], ...)).
# Convert to absolute row fields before comparing with source words in pre_rel.
def word_input_provenance(e,lo,hi):
    abs_changes=[[j,st.M+k,a,b] for j,k,a,b in e['input_changes']]
    hits=[x for x in abs_changes if x[0]==0 and lo<=x[1]<hi]
    assert not e['gate'] and not e['age_releases']
    assert all(e['pre_rel'][j][c]==b for j,c,a,b in hits)
    return {'token':e['token'],'source_absolute_fields':list(range(lo,hi)),
        'source_word':e['pre_rel'][0][lo:hi],'relative_input_changes_converted_to_absolute':hits}
wide_prov={'W8':word_input_provenance(ming,45,49),'W12':word_input_provenance(ascii_,49,53)}
assert [len(wide_prov[k]['relative_input_changes_converted_to_absolute']) for k in ('W8','W12')]==[4,3]
def output_stages(A):return [i for i,a in enumerate(A) if a['changed']]
def equal_phases(A,B):return [{'stage':i,'X_out_equal':a['Y']==b['Y'],'H_out_equal':a['HH']==b['HH']} for i,(a,b) in enumerate(zip(A,B))]
result={'audited_commit':SHA,'result_sha256':EXPECTED,'dependencies_matched':len(deps),
    'new_uc1_dependency_sha256':words['provenance']['W4']['sha256'],'word_provenance_verified':True,'inherited_frontier_rows_verified':len(fr),'new_ineligible_singleton_fields_verified':n_hyp,
    'actual_candidate_initial_patch':fields(X0,Xc),'candidate_initial_history_delta':[[*k,*v] for k,v in sorted(ub._delta_dict(H0,Xc).items())],
    'forbidden_native_entry_calls':len(forbidden),'explicit_physical_helper_calls':helper_calls,'native_boundary_mapping_predictions':boundaries,'archived_widechar_input_only_probe':probe,'arms':checks,'same_X_H_period2_out_state_start_indices':period2,
    'late_matched_cut':late,'late_sustained_cut_from_stage4_material_stages':output_stages(late_s),
    'rescue_matches_baseline':equal_phases(base,sham),'matched_history_rescue_material_stages':output_stages(matched_rescue),
    'matched_history_rescue_matches_baseline':equal_phases(base,matched_rescue),'all_block_subsets':subsets,
    'patch_history_synchronized_control':synced_detail,'one_block_history_synchronized_control':stronger_minimal_witness,'widechar_source_input_absolute_coordinate_correction':wide_prov,
    'scope':'Independent pure relation-stage checks, explicit INPUT/AGE/GATE helper identity/probe checks and full-state boundary predictions; no native transition, prepare or _successor; subsets and edits labeled counterfactuals.'}
print(json.dumps(result,separators=(',',':'),sort_keys=True))
