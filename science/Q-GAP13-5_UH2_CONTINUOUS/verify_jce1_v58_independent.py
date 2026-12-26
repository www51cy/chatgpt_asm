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
SHA='f0724e2f9b3d77e2a2876f0511847fa83284ee39'
EXPECTED='674c7cc6046435db30a6fab208c709cf4ec5551c1222c818ebefd86c8c7faefa'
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
    return dict(X=X,H=H,Y=Y,HH=HH,cost=cost,status=status,hit=hit,offers=offers,eligible=E,commit=commit,changed=fields(X,Y,True),clear=clear,blocked=sorted(set(nonmat)|set(nontern)|set(invalid)))
def seq(s,remove=None,indices=range(4),n=4):
    X,H,t,tok=s;rs=[]
    for i in range(n):
        a=stage(X,H,t+i,tok,remove if i in indices else None)
        rs.append(a);X,H=a['Y'],a['HH']
    return rs
def support_ledger(A):
    L=[]
    for i,a in enumerate(A):
        X,H,Y,HH=a['X'],a['H'],a['Y'],a['HH']
        d=ub._delta_dict(H,X);D=set(d)
        C=set(a['clear'])
        Hnone,_=_latent_history(H,X,d,frozenset())
        N=set(ub._delta_dict(Hnone,X));R=set(ub._delta_dict(HH,X))
        W=set(ub._delta_dict(X,Y));P=set(ub._delta_dict(HH,Y))
        assert C<=D and R<=N<=D
        assert R==N-C
        auto=D-N
        truly_clear=N-R
        # Closure: compare retained differences and actual writes at the correct boundary.
        cancel={k for k in R&W if Y[k[0]][k[1]]==HH[k[0]][k[1]]}
        modified=(R&W)-cancel
        carried=R-W
        written=W-R
        assert P==carried|written|modified
        assert not (carried&written or carried&modified or written&modified)
        def ls(S):return [list(c) for c in sorted(S)]
        def vals(S):
            return [[*c,H[c[0]][c[1]],X[c[0]][c[1]],HH[c[0]][c[1]],Y[c[0]][c[1]]] for c in sorted(S)]
        L.append({'stage':i,'start_delta':ls(D),'commit_clear_marked':ls(C),
                  'automatic_normalization':ls(auto),'auto_without_commit_clear':ls(auto-C),
                  'clear_marker_without_marginal_history_effect':ls(C-truly_clear),
                  'effective_material_clear':ls(truly_clear),'retained_before_writes':ls(R),
                  'changed_current_writes':ls(W),'next_delta':ls(P),'unchanged_retention':ls(carried),
                  'new_or_refreshed_written_support':ls(written),'modified_retained_support':ls(modified),
                  'canceled_by_write_to_retained_history':ls(cancel),
                  'genuinely_new_delta_coords':ls(P-D),'renewed_same_coord_after_refresh':ls(written&D),
                  'field_value_audit_H_X_Hnext_Y':vals(D|W|P),
                  'participants':[key(r) for r in a['commit']],
                  'maps_with_support':sorted(key(r) for r in a['eligible']),
                  'requested_cost':a['cost']})
    return L
def compare(a,b):
    return coords(a['Y'],b['Y']),coords(a['HH'],b['HH'])
import itertools
def statistics(A,B,targets,start,once=False,history_edit=None):
    rows=[]
    actual_reads=[]; old_only=[]
    for i,(a,b) in enumerate(zip(A,B)):
        rd,hd=compare(a,b); D=set(map(tuple,rd+hd))
        cs=[r for r in B[i+1]['commit'] if uh._effective_reads(r)&D] if i<len(B)-1 else []
        cs_info=[]; declared=set(); extra=set(); actual_coord=set(); old_coord=set(); gcur=set(); ghist=set(); ocur=set(); ohist=set()
        for r in cs:
            dec={k for k,v in r.reads}
            dop=sorted(dec&D)
            ex=sorted((uh._effective_reads(r)-dec)&D)
            declared.update(dop);extra.update(ex)
            # derive audit distinguishes the actual get() path from auto-added target old values
            nxt=B[i+1]; tr={}
            X=nxt['X'];act=tuple(j for j,z in enumerate(X) if z[st.S] in (2,3));occ=tuple(j for j,z in enumerate(X) if z[st.S])
            assert rel.derive(X,r.actor,r.address,T+i+1,occ,act,audit=tr)==r
            got={k for k,v in tr['consumed']}
            old={k for k,v in tr['old_only']}
            actual_coord.update(got&D);old_coord.update(old&D)
            R=set(map(tuple,rd));H=set(map(tuple,hd))
            gcur.update(got&R);ghist.update((got&H)-R);ocur.update(old&R);ohist.update((old&H)-R)
            cs_info.append({'actor':r.actor,'address':r.address,'declared_overlap':[list(k) for k in dop],
                            'window_or_epoch_overlap':[list(k) for k in ex],
                            'actual_get_consumed_overlap':[list(k) for k in sorted(got&D)],
                            'actual_get_current_value_diff':[list(k) for k in sorted(got&R)],
                            'actual_get_history_only_same_current':[list(k) for k in sorted((got&H)-R)],
                            'old_only_overlap':[list(k) for k in sorted(old&D)],
                            'old_only_current_value_diff':[list(k) for k in sorted(old&R)],
                            'old_only_history_only_same_current':[list(k) for k in sorted((old&H)-R)]})
            if got&D:actual_reads.append([i,r.actor,r.address,[list(k) for k in sorted(got&D)]])
            if old&D:old_only.append([i,r.actor,r.address,[list(k) for k in sorted(old&D)]])
        rows.append({'stage':i,'status':a['status'],'requested_cost':a['cost'],'suppressed_here':a['hit'],
          'changed_material':a['changed'],'rows_diff_count':len(rd),'history_diff_count':len(hd),
          'rows_diff_coords':rd[:12],'history_diff_coords':hd[:12],
          'rows_diff_values':[[j,k,a['Y'][j][k],b['Y'][j][k]] for j,k in rd[:12]],
          'history_diff_values':[[j,k,a['HH'][j][k],b['HH'][j][k]] for j,k in hd[:12]],'complete_rows_equal':not rd,'complete_history_equal':not hd,
          'history_0_10':a['HH'][0][10],'baseline_history_0_10':b['HH'][0][10],
          'target_exact_derived_keys':sorted({key(r) for r in a['offers'] if key(r) in targets}),
          'target_participating_keys':sorted({key(r) for r in a['commit'] if key(r) in targets}),
          'target_eligible_keys':sorted({key(r) for r in a['eligible'] if key(r) in targets}),
          'delta_keys_count':len(ub._delta_dict(a['H'],a['X'])),
          'derived_map_keys_digest':hashlib.sha256(json.dumps(sorted(key(r) for r in a['offers']),sort_keys=True,separators=(',',':')).encode()).hexdigest(),
          'consumer_actual_get_current_value_diff_coords':[list(k) for k in sorted(gcur)[:12]],
          'consumer_actual_get_history_only_overlap_coords':[list(k) for k in sorted(ghist)[:12]],
          'consumer_old_only_current_value_diff_coords':[list(k) for k in sorted(ocur)[:12]],
          'consumer_old_only_history_only_overlap_coords':[list(k) for k in sorted(ohist)[:12]],
          'consumer_actual_get_consumed_overlap_coords':[list(k) for k in sorted(actual_coord)[:12]],
          'consumer_old_only_overlap_coords':[list(k) for k in sorted(old_coord)[:12]],
          'consumer_eff_overlap':bool(cs),'consumer_declared_read_overlap_coords':[list(k) for k in sorted(declared)[:12]],
          'consumer_window_epoch_overlap_coords':[list(k) for k in sorted(extra)[:12]],'consumer_relation_sample':cs_info[:4]})
    first=next((i for i,r in enumerate(rows) if r['rows_diff_count'] or r['history_diff_count']),None)
    hit=[i for i,a in enumerate(A) if a['hit']]
    rd=any(r['rows_diff_count'] for r in rows);hd=any(r['history_diff_count'] for r in rows)
    eff=any(r['consumer_eff_overlap'] for r in rows);decl=any(r['consumer_declared_read_overlap_coords'] for r in rows)
    result={'target_keys':sorted(targets),'start_stage':start,'suppressed_stages':hit,'stage_records':rows,
        'complete_future_effective_state_diff_any_stage':first is not None,'rows_diff_any_stage':rd,
        'history_diff_any_stage':hd,'history_only_diff_no_rows_diff':hd and not rd,'first_diff_stage':first,
        'delayed_effect_first_diff_after_suppression':bool(first is not None and hit and first>min(hit)),
        'final_complete_rows_history_equal_baseline':not any(compare(A[-1],B[-1])),
        'consumer_eff_overlap_observed':eff,'consumer_declared_read_overlap_observed':decl,
        'consumer_actual_get_consumed_overlap_observed':any(r['consumer_actual_get_consumed_overlap_coords'] for r in rows),
        'consumer_old_only_overlap_observed':any(r['consumer_old_only_overlap_coords'] for r in rows),
        'consumer_actual_get_current_value_diff_observed':any(r['consumer_actual_get_current_value_diff_coords'] for r in rows),
        'consumer_actual_get_history_only_overlap_observed':any(r['consumer_actual_get_history_only_overlap_coords'] for r in rows),
        'consumer_actual_get_history_only_overlap_only_observed':bool(any(r['consumer_actual_get_history_only_overlap_coords'] for r in rows) and not any(r['consumer_actual_get_current_value_diff_coords'] for r in rows)),
        'history_edit_info':history_edit,'_stage_states':None,
        'recovery_stage_after_release':next((i for i in range(min(hit)+1 if hit else 0,4)
             if all(r['complete_rows_equal'] and r['complete_history_equal'] for r in rows[i:])),None) if once else None,
        'consumer_window_epoch_overlap_only':eff and not decl,'all_stages_commit_q_legal_within_GRANT':True}
    return result,actual_reads,old_only
def group_view(r,sub,start):
    out={k:r[k] for k in ('suppressed_stages','complete_future_effective_state_diff_any_stage','rows_diff_any_stage',
         'history_diff_any_stage','history_only_diff_no_rows_diff','first_diff_stage','final_complete_rows_history_equal_baseline',
         'consumer_eff_overlap_observed','consumer_declared_read_overlap_observed','consumer_window_epoch_overlap_only',
         'all_stages_commit_q_legal_within_GRANT')}
    return out|{'interval_start_stage':start,'keys':sorted(sub),'key_count':len(sub),
        'history_0_10_by_stage':[[s['stage'],s['baseline_history_0_10'],s['history_0_10']] for s in r['stage_records']]}
def trace(A,targets):
    out=[]
    for i,a in enumerate(A):
        delta=ub._delta_dict(a['H'],a['X'])
        maps=[]
        for k in sorted(targets):
            r=next((r for r in a['offers'] if key(r)==k),None)
            maps.append({'key':k,'derived':r is not None,'eligible':r in a['eligible'],'participating':r in a['commit'],
                         'delta_support':[[list(c),list(delta[c])] for c in sorted(uh._effective_reads(r)&delta.keys())] if r else []})
        out.append({'stage':i,'maps':maps,'changed_material':a['changed'],
                    'history_delta_count':len(delta)})
    return out
def dd(a,b):
    rd,hd=compare(a,b)
    return {'rows':[[j,k,b['Y'][j][k],a['Y'][j][k]] for j,k in rd],
            'history':[[j,k,b['HH'][j][k],a['HH'][j][k]] for j,k in hd]}
sys.setprofile(guard)
try:
    label_audit=[];out=[]; counts={'baseline_stages':0,'initial_map_cases':0,'subsequent_map_cases':0,'set_cases':0,
                   'initial_stage_matches':0,'subsequent_stage_matches':0,'set_stage_recomputed':0,'single_release_cases':0,'group_release_cases':0,'release_stages':0,'new_cases_verified':0,'new_case_stages':0}
    fixedkeys={key(r) for r in seq(defs[0],n=1)[0]['commit']}
    for sd,rec in zip(defs,jce['results']):
        T=sd[2];B=seq(sd);counts['baseline_stages']+=len(B)
        init={key(r) for r in B[0]['commit']}; old=init if rec['archived_old'] else init&fixedkeys
        new={key(r) for b in B for r in b['commit']}-old
        assert old==set(rec['old_key_results']) and new==set(rec['new_key_results'])
        actual={}; actual_later={}; old_overlap={}; detail={}
        for group,ks in [('old',old),('new',new)]:
            for k in sorted(ks):
                S=seq(sd,k);stat,got,oldonly=statistics(S,B,{k},0)
                assert stat==rec[group+'_key_results'][k],(rec['state'],k)
                counts['initial_map_cases']+=1;counts['initial_stage_matches']+=4
                actual[k]=stat['complete_future_effective_state_diff_any_stage']
                if group=='old':
                    R=seq(sd,k,range(1,4));later,_,_=statistics(R,B,{k},1)
                    assert later==rec['old_subsequent_interval_results'][k]
                    counts['subsequent_map_cases']+=1;counts['subsequent_stage_matches']+=4
                    actual_later[k]=later['complete_future_effective_state_diff_any_stage']
                    old_overlap[k]=stat['consumer_eff_overlap_observed']
                    avail=[i for i,b in enumerate(B) if any(key(r)==k for r in b['offers'])]
                    part=[i for i,b in enumerate(B) if any(key(r)==k for r in b['commit'])]
                    assert rec['baseline_old_available_later_by_key'][k]==any(i>0 for i in avail)
                    assert rec['baseline_old_participant_later_by_key'][k]==any(i>0 for i in part)
                    assert rec['baseline_old_final_stage_exact_available_by_key'][k]==(3 in avail)
                # NEW audit: suppress only at first actually eligible stage, then release.
                hit=stat['suppressed_stages']
                P=seq(sd,k,{hit[0]}) if hit else B
                diffs=[dd(a,b) for a,b in zip(P,B)]
                recovery=next((i for i in range((hit[0]+1) if hit else 0,4)
                            if all(not any(compare(P[j],B[j])) for j in range(i,4))),None)
                if group=='old':
                    sup=hit[0] if hit else None
                    single_view={'one_shot_suppressed_stage':sup,'subset_changed_material_at_suppressed_stage':P[sup]['changed'] if sup is not None else [],
                       'subsequent_exact_derived_stages':[i for i,a in enumerate(P) if sup is not None and i>sup and any(key(r)==k for r in a['offers'])],
                       'subsequent_participating_stages':[i for i,a in enumerate(P) if sup is not None and i>sup and any(key(r)==k for r in a['commit'])],
                       'complete_recovery_stage':recovery,'final_rows_diff_count':len(diffs[-1]['rows']),'final_history_diff_count':len(diffs[-1]['history']),
                       'final_rows_diff_coords':[q[:2] for q in diffs[-1]['rows']][:12],'final_history_diff_coords':[q[:2] for q in diffs[-1]['history']][:12],
                       'final_complete_equal_baseline':not any(compare(P[-1],B[-1])),'all_stages_commit_q_legal_within_GRANT':True}
                    assert single_view==rec['first_dropout_then_release_old_map'][k],(rec['state'],k,single_view,rec['first_dropout_then_release_old_map'][k])
                    counts['single_release_cases']+=1;counts['release_stages']+=4
                appearance=[i for i,b in enumerate(B) if any(key(r)==k for r in b['offers'])]
                participation=[i for i,b in enumerate(B) if any(key(r)==k for r in b['commit'])]
                example=next(r for b in B for r in b['offers'] if key(r)==k)
                # A baseline actual get is a read of X, not H. Separate coordinate overlap with
                # current material/control difference from H-only overlap (same current value).
                get_current=[];get_history_only=[]
                for i,actor,address,cs in got:
                    rd,hd=compare(S[i],B[i]);rs=set(map(tuple,rd));hs=set(map(tuple,hd))
                    for c in cs:
                        q=tuple(c)
                        item=[i,actor,address,c,B[i]['Y'][q[0]][q[1]],S[i]['Y'][q[0]][q[1]]]
                        if q in rs:get_current.append(item)
                        elif q in hs:get_history_only.append(item)
                # Check baseline physical derive actual reads vs automatic write-target old values.
                detail[k]={'group':group,'map':desc(example),'derived_at':appearance,'baseline_participation':participation,
                           'effect_if_sustained':actual[k],'one_shot_suppressed_at':hit[0] if hit else None,
                           'one_shot_then_release_diffs':diffs,'complete_recovery_stage':recovery,
                           'one_shot_release_participation':[i for i,a in enumerate(P) if any(key(r)==k for r in a['commit'])],
                           'declared_overlap_actual_get':got,'declared_overlap_auto_old_target':oldonly,
                           'actual_get_overlap_current_difference':get_current,'actual_get_overlap_history_only_same_X':get_history_only}
        def endpoint(a,k):
            z=a['stage_records'];last=z[-1]
            return {'suppressed_stages':a['suppressed_stages'],
                'target_derived_stages':[r['stage'] for r in z if k in r['target_exact_derived_keys']],
                'target_eligible_stages':[r['stage'] for r in z if k in r['target_eligible_keys']],
                'target_participating_stages':[r['stage'] for r in z if k in r['target_participating_keys']],
                'final_rows_diff_count':last['rows_diff_count'],'final_history_diff_count':last['history_diff_count'],
                'final_rows_diff_values':last['rows_diff_values'],'final_history_diff_values':last['history_diff_values'],
                'final_complete_equal_baseline':a['final_complete_rows_history_equal_baseline']}
        for k in sorted(old):
            R=seq(sd,k,{0}); rs,_,_=statistics(R,B,{k},0,once=True)
            D=seq(sd,k,{0,1}); ds,_,_=statistics(D,B,{k},0);N=seq(sd,k,{1});ns,_,_=statistics(N,B,{k},0)
            assert endpoint(ds,k)|{'delta_keys_count_by_stage':[[x['stage'],x['delta_keys_count']] for x in ds['stage_records']]}==rec['delayed_release_suppress_stage0_and1'][k]
            assert endpoint(ns,k)|{'all_stages_complete_equal_baseline':all(r['complete_rows_equal'] and r['complete_history_equal'] for r in ns['stage_records'])}==rec['negative_control_suppress_stage1_only'][k]
            bound=R[1];X,H=bound['X'],bound['H'];delta=ub._delta_dict(H,X)
            eq=next((j,c) for j in range(st.C) for c in range(st.BORN) if H[j][c]==X[j][c])
            results={};trajectories={}
            for label,patch,sc in [('ablation',{c:X[c[0]][c[1]] for c in delta},None),('sham',{eq:X[eq[0]][eq[1]]},list(eq))]:
                Hedit=st.patch(H,patch);assert st.legal(Hedit,T+1)
                E=[R[0]]+seq((X,Hedit,T+1,sd[3]),n=3)
                inf={'edit_stage':1,'mode':'ablate_all_history_diffs' if label=='ablation' else 'sham_equal_overwrite',
                     'pre_edit_H_to_X_diff_coords':[[*c,*v] for c,v in sorted(delta.items())],
                     'post_edit_H_to_X_diff_coords':[[*c,*v] for c,v in sorted(ub._delta_dict(Hedit,X).items())],
                     'H_edit_q_legal':True,'X_unchanged':True,'sham_overwrite_coord':sc}
                trajectories[label]=E
                results[label],_,_=statistics(E,B,{k},0,once=True,history_edit=inf)
            ab,sh=results['ablation'],results['sham'];ab1=ab['stage_records'][1]
            A1=trajectories['ablation'][1];R1=R[1];rd,hd=compare(A1,R1)
            want={'ablation_edit':ab['history_edit_info'],'sham_edit':sh['history_edit_info'],
                  'release_control_stage3_complete_equal_baseline':rs['final_complete_rows_history_equal_baseline'],
                  'sham_control_stage3_complete_equal_baseline':sh['final_complete_rows_history_equal_baseline'],
                  'ablation_stage3_complete_equal_baseline':ab['final_complete_rows_history_equal_baseline'],
                  'ablation_stage1_target_derived':k in ab1['target_exact_derived_keys'],
                  'ablation_stage1_target_eligible':k in ab1['target_eligible_keys'],
                  'ablation_stage1_target_participating':k in ab1['target_participating_keys'],
                  'ablation_stage1_delta_keys_count':ab1['delta_keys_count'],
                  'ablation_stage1_derived_digest_matches_release_control':ab1['derived_map_keys_digest']==rs['stage_records'][1]['derived_map_keys_digest'],
                  'sham_stage1_derived_digest_matches_release_control':sh['stage_records'][1]['derived_map_keys_digest']==rs['stage_records'][1]['derived_map_keys_digest'],
                  'ablation_stage1_vs_baseline_rows_history_diff_counts':[ab1['rows_diff_count'],ab1['history_diff_count']],
                  'ablation_stage1_vs_release_control_rows_history_diff_counts':[len(rd),len(hd)],
                  'ablation_stage1_vs_release_control_rows_diff_values':[[j,c,A1['Y'][j][c],R1['Y'][j][c]] for j,c in rd[:12]],
                  'ablation_stage1_vs_release_control_history_diff_values':[[j,c,A1['HH'][j][c],R1['HH'][j][c]] for j,c in hd[:12]],
                  'pre_edit_diff_count':len(delta),'single_unique_history_diff_at_edit':len(delta)==1,
                  'ablation_mode_name_scope':'ablate_all_history_diffs clears all current H-X differences; unique only when pre_edit_diff_count==1',
                  'ablation_endpoint':endpoint(ab,k),'sham_endpoint':endpoint(sh,k),'release_endpoint':endpoint(rs,k)}
            assert want==rec['history_window_ablation'][k],(rec['state'],k,want,rec['history_window_ablation'][k])
            direct=compare(trajectories['ablation'][1],R[1])
            actual_direct=[len(direct[0]),len(direct[1])]
            labeled=want['ablation_stage1_vs_release_control_rows_history_diff_counts']
            label_audit.append({'state':rec['state'],'key':k,'recorded_as_ablation_vs_release':labeled,
                                'actual_ablation_vs_release':actual_direct,
                                'ablation_vs_baseline': [ab1['rows_diff_count'],ab1['history_diff_count']],
                                'pre_edit_diff_count':len(delta),'mislabel_changes_value':actual_direct!=labeled})
            counts['new_cases_verified']+=4;counts['new_case_stages']+=16
        weakkeys=sorted(k for k in old if actual[k] and old_overlap[k] and rec['baseline_old_final_stage_exact_available_by_key'][k])
        recurrent=sorted(k for k in old if actual_later[k] and old_overlap[k] and rec['baseline_old_final_stage_exact_available_by_key'][k])
        assert weakkeys==rec['weak_joint_availability_initial_contribution_new_actual_keys']
        assert recurrent==rec['recurrent_productive_old_keys_subsequent_actual']
        na=sorted(k for k in new if actual[k]);assert na==rec['new_actual_contribution_keys']
        assert sorted(k for k in old if actual[k])==rec['old_initial_actual_contribution_keys']
        assert sorted(k for k in old if actual_later[k])==rec['old_subsequent_interval_actual_contribution_keys']
        assert bool(weakkeys and na)==rec['weak_joint_initial_and_new_actual']
        assert bool(recurrent and na)==rec['recurrent_productive_renewal_established']
        allgroups=[]; minima={}
        for start in (0,1):
            groups=[]
            for n in range(1,len(old)+1):
                for sub in itertools.combinations(sorted(old),n):
                    S=seq(sd,set(sub),range(start,4))
                    stat,_,_=statistics(S,B,set(sub),start)
                    item=group_view(stat,sub,start);groups.append(item)
                    counts['set_cases']+=1;counts['set_stage_recomputed']+=4
            hits=[g for g in groups if g['complete_future_effective_state_diff_any_stage']]
            minima[str(start)]=sorted(g['keys'] for g in hits if g['key_count']==min(h['key_count'] for h in hits)) if hits else []
            allgroups+=groups
        assert sorted(allgroups,key=lambda x:(x['interval_start_stage'],x['keys']))==rec['set_level_simultaneous_suppression']
        assert minima==rec['minimal_suppression_sets_by_start_stage']
        # New test: after an isolated old-map suppression at stage0, all subsequent original offers restored.
        # This distinguishes a repeated contribution in baseline from compensatory recovery after missing it.
        allold_once=seq(sd,old,{0})
        gstat,_,_=statistics(allold_once,B,old,0,once=True)
        gview={'target_keys':sorted(old),'suppressed_stages':gstat['suppressed_stages'],
            'subsequent_derived_mask_by_stage':[[r['stage'],r['target_exact_derived_keys']] for r in gstat['stage_records']],
            'subsequent_participating_mask_by_stage':[[r['stage'],r['target_participating_keys']] for r in gstat['stage_records']],
            'final_rows_diff_count':gstat['stage_records'][-1]['rows_diff_count'],
            'final_history_diff_count':gstat['stage_records'][-1]['history_diff_count'],
            'final_rows_diff_coords':gstat['stage_records'][-1]['rows_diff_coords'],
            'final_history_diff_coords':gstat['stage_records'][-1]['history_diff_coords'],
            'complete_recovery_stage':gstat['recovery_stage_after_release'],'final_complete_equal_baseline':gstat['final_complete_rows_history_equal_baseline'],
            'all_stages_commit_q_legal_within_GRANT':True}
        assert gview==rec['all_old_maps_stage0_dropout_then_release'],(rec['state'],gview)
        counts['group_release_cases']+=1;counts['release_stages']+=4
        assert {k:detail[k]['derived_at'][0] for k in new}==rec['new_key_first_baseline_derived_stage']
        assert sorted(k for k in na if detail[k]['derived_at'][0]==0)==rec['new_actual_keys_derived_at_stage0']
        old_initial_positive=sorted(k for k in old if actual[k])
        out.append({'state':rec['state'],'weak_joint_old':weakkeys,
                    'old_map_baseline_trace':trace(B,old),
                    'all_old_only_stage0_release_trace':trace(allold_once,old),
                    'old_single_only_stage0_release_traces':{k:trace(seq(sd,k,{0}),{k}) for k in sorted(old)},'recurrent_old':recurrent,
                    'old_initial_actual':old_initial_positive,'new_actual':na,'minima':minima,'maps':detail,
                    'all_old_only_stage0_diffs':[dd(a,b) for a,b in zip(allold_once,B)],
                    'all_old_only_stage0_release_participation':[[key(r) for r in a['commit'] if key(r) in old] for a in allold_once]})
    # Independent edge intervention: at stage1 of fixed8 single-dropout release, remove only
    # the actual sibling's material history difference, holding X unchanged. No synthetic material.
    sd=defs[0];T=sd[2];B=seq(sd)
    edge_tests=[]
    for k in sorted(fixedkeys):
        ref=seq(sd,k,{0})
        a=ref[1];X,H=a['X'],a['H']
        target=next(r for r in a['offers'] if key(r)==k)
        support=uh._effective_reads(target)&ub._delta_dict(H,X).keys()
        assert len(support)==1 and target in a['commit']
        coord=next(iter(support))
        # Exact derive input is unchanged: determine which dependency class supplies support.
        act=tuple(i for i,r in enumerate(X) if r[st.S] in (2,3))
        occ=tuple(i for i,r in enumerate(X) if r[st.S])
        tr={};assert rel.derive(X,target.actor,target.address,T+1,occ,act,audit=tr)==target
        actual_get={c for c,v in tr['consumed']};old_only={c for c,v in tr['old_only']}
        # Neutralize only the observed historical difference by copying current value into H.
        Hcut=st.patch(H,{coord:X[coord[0]][coord[1]]})
        assert st.legal(Hcut,T+1)
        # Sham: copy current value at already-equal missed target, preserving original history.
        missed=target.writes[0][0]
        Hsham=st.patch(H,{missed:X[missed[0]][missed[1]]})
        assert Hsham==H
        cut=seq((X,Hcut,T+1,sd[3]),n=3)
        sham=seq((X,Hsham,T+1,sd[3]),n=3)
        assert cut[0]['X']==a['X'] and all(key(r)==key(q) for r,q in zip(cut[0]['offers'],a['offers']))
        assert target not in cut[0]['eligible']
        assert all(not any(compare(x,y)) for x,y in zip(sham,ref[1:]))
        # Separate path-specific intervention, no change to X or H: suppress the same target
        # for stages0 and1 only, then release. Tests whether the existing recovery window can recur.
        missed_twice=seq(sd,k,{0,1})
        miss_late=seq(sd,k,{1})
        edge_tests.append({'delayed_release_stage2_trace':trace(missed_twice,{k}),
          'delayed_release_stage2_final_equal_baseline':not any(compare(missed_twice[-1],B[-1])),
          'delayed_release_stage2_vs_baseline':[dd(x,y) for x,y in zip(missed_twice,B)],
          'stage1_only_dropout_vs_baseline':[dd(x,y) for x,y in zip(miss_late,B)],
          'target':desc(target),'key':k,'sole_cross_support':list(coord),
          'cross_history_and_current':[H[coord[0]][coord[1]],X[coord[0]][coord[1]]],
          'cross_support_is_actual_get':coord in actual_get,'cross_support_is_old_only':coord in old_only,
          'cross_support_is_eff_only':coord not in {c for c,v in target.reads},
          'identical_X_and_derived_offers':cut[0]['X']==a['X'] and cut[0]['offers']==a['offers'],
          'target_stage1_eligible_before':target in a['eligible'],'target_stage1_eligible_after_history_clamp':target in cut[0]['eligible'],
          'target_cut_trace':trace(cut,{k}),'target_unclamped_trace':trace(ref[1:],{k}),
          'cut_vs_unclamped_by_stage':[dd(x,y) for x,y in zip(cut,ref[1:])],
          'cut_vs_baseline_by_stage':[dd(x,y) for x,y in zip(cut,B[1:])],
          'unclamped_final_equal_baseline':not any(compare(ref[-1],B[-1])),
          'cut_final_equal_baseline':not any(compare(cut[-1],B[-1])),
          'sham_equal_unclamped_all_stages':True})
    reference=jce['support_balance_ledger']
    refrows={(x['origin'],x['trajectory'],x['stage']):x for x in reference['stage_ledger']}
    assert len(refrows)==192
    compared=set(); discrepancies=[]; production_frontier=[]
    def check_ledger(origin,label,targets,A,L):
        name={'baseline':'baseline','all_old_stage0':'all_old_stage0_once_release','all_old_stage1_onward':'all_old_from_stage1_sustained'}.get(label)
        if name is None:name='single_first_dropout_'+next(iter(targets))
        for a,x in zip(A,L):
            ident=(origin,name,x['stage']);r=refrows[ident];compared.add(ident)
            names={'D':'start_delta','C':'commit_clear_marked','C_eff':'effective_material_clear',
                'C_mark_no_effect':'clear_marker_without_marginal_history_effect','A_auto':'automatic_normalization',
                'A_auto_nonclear':'auto_without_commit_clear','R':'retained_before_writes','W':'changed_current_writes',
                'R_no_W':'unchanged_retention','W_no_R':'new_or_refreshed_written_support',
                'modified_retention':'modified_retained_support','write_cancel':'canceled_by_write_to_retained_history','Dnext':'next_delta'}
            cnt={q:len(x[v]) for q,v in names.items()}
            cnt['N']=cnt['D']-cnt['A_auto'];cnt['changed_material']=len(a['changed'])
            cnt['C_eff_material']=sum(st.M<=c[1]<st.BORN for c in x['effective_material_clear'])
            wm=[c for c in x['changed_current_writes'] if st.M<=c[1]<st.BORN]
            assert r['W_material_count']==len(wm) and r['W_material_coords_sample']==wm[:12]
            assert cnt==r['counts'],(ident,cnt,r['counts'])
            for q in ('D','C_eff','A_auto_nonclear','C_mark_no_effect','W_no_R','R_no_W','Dnext'):
                assert x[names[q]][:12]==r[q+'_coords_sample'],(ident,q)
            assert (r['requested_cost'],r['status'],r['eligible_count'],r['participant_count'],r['suppressed_keys_count'])==(a['cost'],a['status'],len(a['eligible']),len(a['commit']),len(targets or []) if a['hit'] else 0),ident
            assert r['committed_within_GRANT'] and r['balance_equation_verified']
            for q,k in {'materials_cleared_C_eff_nonempty':'C_eff','write_creates_or_refreshes_diff_W_no_R_nonempty':'W_no_R','unchanged_retained_diff_R_no_W_nonempty':'R_no_W','modified_retention_nonempty':'modified_retention','write_cancel_nonempty':'write_cancel','auto_nonclear_nonempty':'A_auto_nonclear','C_mark_no_effect_nonempty':'C_mark_no_effect'}.items():
                assert r[q]==bool(cnt[k]),(ident,q)
            assert r['delta_empty']==(cnt['D']==0) and r['delta_empty_has_no_eligible_or_participant']==(cnt['D']!=0 or not(a['eligible'] or a['commit']))
            if cnt['C_eff']>0 and not any(st.M<=c[1]<st.BORN for c in x['effective_material_clear']):
                discrepancies.append({'identity':ident,'issue':'C_eff contains no material coordinate','coords':x['effective_material_clear']})
            if cnt['D'] and not cnt['W']:
                # Static existing-output capacity: no new history, no changed X, no native transition.
                # For each eligible subset, test actual frozen conflict composition, not a forced reader.
                X=a['X'];E=a['eligible'];sd=next(sd for sd,rec in zip(defs,jce['results']) if rec['state']==origin);t=sd[2]+x['stage']
                act=tuple(i for i,r in enumerate(X) if r[st.S] in (2,3));occ=tuple(i for i,r in enumerate(X) if r[st.S])
                basecost=resources.work_cost(act,occ,sd[3],range(0,92,4))+uh.FIXED_HISTORY_COST+uh.LATENT_RETENTION_COST+sum(1+len(uh._effective_reads(r)) for r in a['offers'])
                assert len(E)<=12
                nchanged=0; tested=0;qreject=0;maxchanged=0;change_witnesses=[]
                for n in range(len(E)+1):
                    for sub in itertools.combinations(E,n):
                        _,_,_,_,_,part,pvalues,conflicts,lookups,comp=ub._prepare_composition(X,sub)
                        Y,_,_,_,_,_,_,_,status=ub._compose_ub1(X,part,pvalues,conflicts,lookups,t)
                        tested+=1
                        assert basecost+comp<=st.GRANT
                        if status!='COMMIT':qreject+=1
                        else:
                            diff=coords(X,Y)
                            nchanged+=bool(diff)
                            maxchanged=max(maxchanged,len(diff))
                            if diff:change_witnesses.append({'subset':[desc(r) for r in sub],'changed_values':[[j,c,X[j][c],Y[j][c]] for j,c in diff],'credit':basecost+comp})
                nonempty=[r for r in a['offers'] if r.writes]
                different=[r for r in nonempty if any(X[c[0]][c[1]]!=v for c,v in r.writes)]
                cls='existing_output_space_exhausted' if not different else 'support_reachability_insufficient' if not nchanged else 'combination_selection_or_intervention_limit'
                rr={'origin':origin,'trajectory':name,'stage':x['stage'],'D_count':cnt['D'],'W_count':cnt['W'],
                    'P_derived_nonempty_write_count':len(nonempty),'raw_proposal_count':sum(len(r.writes) for r in nonempty),
                    'raw_proposals_all_equal_current':not different,'eligible_offer_count':len(E),'eligible_subset_count_evaluated':tested,
                    'subset_enumeration_includes_empty':True,'any_eligible_subset_output_change':bool(nchanged),
                    'max_changed_rows_in_subset':maxchanged,'any_q_reject':bool(qreject),'any_credit_reject':False,'classification':cls}
                assert rr==r['output_frontier_if_D_nonempty_W_empty'],(ident,rr,r['output_frontier_if_D_nonempty_W_empty'])
                # The two reachability-labeled cases: prove changing proposal is genuinely
                # support-ineligible and would be legal as a singleton algebraic composition.
                # No H change, no forced native eligibility, no new transition.
                reachability_detail=[]
                if cls=='support_reachability_insufficient':
                    for potential in different:
                        assert potential not in E
                        assert not (uh._effective_reads(potential)&ub._delta_dict(a['H'],X).keys())
                        _,_,_,_,_,part,pvalues,conflicts,lookups,comp=ub._prepare_composition(X,[potential])
                        Y,_,_,_,_,_,_,_,status=ub._compose_ub1(X,part,pvalues,conflicts,lookups,t)
                        assert status=='COMMIT' and basecost+comp<=st.GRANT and coords(X,Y)
                        reachability_detail.append({'map':desc(potential),'effective_read_coordinates':sorted(uh._effective_reads(potential)),
                            'D_coordinates':sorted(ub._delta_dict(a['H'],X)),'support_intersection_count':0,
                            'singleton_changes_if_selected_algebraically':[[j,c,X[j][c],Y[j][c]] for j,c in coords(X,Y)],
                            'credit':basecost+comp})
                production_frontier.append({'remote_recomputed':rr,'changed_subset_witnesses':change_witnesses,'reachability_detail':reachability_detail,'identity':ident,'start_support':x['start_delta'],'eligible_count':len(E),
                    'actual_participants':len(a['commit']),'eligible_subsets_tested':tested,'subsets_with_changed_output':nchanged,
                    'Q_reject_subsets':qreject,'all_derived_nonempty_write_maps':len(nonempty),'derived_maps_with_raw_output_change':len(different),
                    'raw_changed_maps':[desc(r) for r in different],
                    'all_raw_writes_equal_current_implies_any_subset_no_value_change':not different})
            else:
                assert r['output_frontier_if_D_nonempty_W_empty'] is None
    support_cases=[]
    for sd,record in zip(defs,jce['results']):
        B=seq(sd,n=8)
        old={key(r) for r in B[0]['commit']}
        if not record['archived_old']:old&=fixedkeys
        for label,targets,indices in [('baseline',None,set()),('all_old_stage0',set(old),{0}),
                                      ('all_old_stage1_onward',set(old),set(range(1,8)))]:
            A=seq(sd,targets,indices,n=8)
            L=support_ledger(A)
            check_ledger(record['state'],label,targets,A,L)
            support_cases.append({'state':record['state'],'case':label,'targets':sorted(targets or []),'ledger':L,
                'first_delta_empty_input':next((i for i,x in enumerate(L) if not x['start_delta']),None),
                'remaining_output_delta':L[-1]['next_delta'],
                'final_rows_history_equal_baseline':not any(compare(A[-1],B[-1]))})
        for k in sorted(old):
            A=seq(sd,k,{0},n=8)
            L=support_ledger(A)
            check_ledger(record['state'],'single_old_stage0',{k},A,L)
            support_cases.append({'state':record['state'],'case':'single_old_stage0','targets':[k],'ledger':L,
                'first_delta_empty_input':next((i for i,x in enumerate(L) if not x['start_delta']),None),
                'remaining_output_delta':L[-1]['next_delta'],
                'final_rows_history_equal_baseline':not any(compare(A[-1],B[-1]))})
    allrows=[a for x in support_cases for a in x['ledger']]
    ledger_summary={'cases':len(support_cases),'stage_count':len(allrows),
       'automatic_normalization_without_clear_stages':sum(bool(x['auto_without_commit_clear']) for x in allrows),
       'clear_marker_without_marginal_effect_stages':sum(bool(x['clear_marker_without_marginal_history_effect']) for x in allrows),
       'effective_material_clear_stages':sum(bool(x['effective_material_clear']) for x in allrows),
       'unchanged_retention_stages':sum(bool(x['unchanged_retention']) for x in allrows),
       'new_or_refreshed_written_support_stages':sum(bool(x['new_or_refreshed_written_support']) for x in allrows),
       'modified_retained_support_stages':sum(bool(x['modified_retained_support']) for x in allrows),
       'canceled_by_write_stages':sum(bool(x['canceled_by_write_to_retained_history']) for x in allrows),
       'empty_delta_stages':sum(not x['start_delta'] for x in allrows)}
    assert compared==set(refrows)
    material_clear=sum(any(st.M<=c[1]<st.BORN for c in x['effective_material_clear']) for x in allrows)
    agg=reference['aggregate']
    for q,k in {'auto_nonclear_stage_count':'automatic_normalization_without_clear_stages','C_mark_no_effect_stage_count':'clear_marker_without_marginal_effect_stages','C_eff_clear_stage_count':'effective_material_clear_stages','W_no_R_stage_count':'new_or_refreshed_written_support_stages','R_no_W_stage_count':'unchanged_retention_stages','modified_retention_stage_count':'modified_retained_support_stages','write_cancel_stage_count':'canceled_by_write_stages','delta_empty_stage_count':'empty_delta_stages'}.items():assert agg[q]==ledger_summary[k],q
    assert agg['delta_empty_next_delta_empty_count']==sum(not x['start_delta'] for x in allrows if x['stage']<7)
    assert agg['delta_empty_terminal_stage_count']==sum(not x['start_delta'] for x in allrows if x['stage']==7)
    frontier_summary={'nonempty_support_zero_output_stages':len(production_frontier),
        'subset_checks':sum(x['eligible_subsets_tested'] for x in production_frontier),
        'stages_some_eligible_subset_changes_output':sum(x['subsets_with_changed_output']>0 for x in production_frontier),
        'stages_no_derived_raw_output_change':sum(x['derived_maps_with_raw_output_change']==0 for x in production_frontier),
        'stages_derived_raw_output_change_but_no_eligible_subset_output':sum(x['derived_maps_with_raw_output_change']>0 and x['subsets_with_changed_output']==0 for x in production_frontier)}
    ledger_summary.update({'stage_rows_fieldwise_matched':len(compared),'actual_material_clear_stage_count':material_clear,
        'remote_reported_material_clear_stage_count':agg['C_eff_material_clear_stage_count'],'C_eff_material_classifier_discrepancies':discrepancies,
        'max_consecutive_positive_material_W':max(max((len(list(g)) for k,g in itertools.groupby([any(st.M<=c[1]<st.BORN for c in z['changed_current_writes']) for z in sc['ledger']]) if k),default=0) for sc in support_cases),
        'max_consecutive_nonempty_actual_W':max(max((len(list(g)) for k,g in itertools.groupby([bool(z['changed_current_writes']) for z in sc['ledger']]) if k),default=0) for sc in support_cases)})
    assert material_clear==agg['C_eff_material_clear_stage_count']
    nonempty_material=sum(any(st.M<=c[1]<st.BORN for c in x['changed_current_writes']) for x in allrows)
    assert nonempty_material==agg['nonempty_material_W_stage_count']
    assert ledger_summary['max_consecutive_positive_material_W']==reference['longest_consecutive_nonempty_material_W_stages']
    abdist={'single':sum(x['pre_edit_diff_count']==1 for x in label_audit),'empty':sum(x['pre_edit_diff_count']==0 for x in label_audit),
            'double':sum(x['pre_edit_diff_count']==2 for x in label_audit),'total':len(label_audit)}
    assert abdist==jce['summary']['ablation_pre_edit_diff_count_distribution']
    fr=reference['output_frontier_constraint']; rem=fr['aggregate']
    frrows=[x['remote_recomputed'] for x in production_frontier]
    assert sorted(frrows,key=lambda x:(x['origin'],x['trajectory'],x['stage']))==sorted(fr['stage_results'],key=lambda x:(x['origin'],x['trajectory'],x['stage']))
    classes=tuple(rem['classification_counts'])
    expected={'stages_D_nonempty_W_empty':len(frrows),
        'classification_counts':{c:sum(x['classification']==c for x in frrows) for c in classes},
        'classification_counts_by_origin':{org:{c:sum(x['classification']==c and x['origin']==org for x in frrows) for c in classes} for org in sorted({x['origin'] for x in frrows})},
        'total_eligible_subset_evaluations':sum(x['eligible_subset_count_evaluated'] for x in frrows),
        'any_q_reject':any(x['any_q_reject'] for x in frrows),'any_credit_reject':any(x['any_credit_reject'] for x in frrows)}
    assert expected==rem
    split={kind:{c:sum(x['classification']==c and (x['trajectory']=='baseline')==(kind=='baseline') for x in frrows) for c in classes} for kind in ('baseline','intervention')}
    output={'verified_stage_records':len(frrows),'verified_eligible_subset_evaluations':expected['total_eligible_subset_evaluations'],
        'aggregate':expected,'baseline_vs_intervention_split':split,'nonempty_material_W':nonempty_material,
        'ablation_pre_diff_distribution':abdist,'all_16_bound_dependencies_match':len(deps)==16,
        'static_changed_proposal_reachability_checks':sum(len(x['reachability_detail']) for x in production_frontier)}
    assert all(not x['next_delta'] and not x['participants'] for x in allrows if not x['start_delta'])
finally:sys.setprofile(None)
if '--ledger' in sys.argv:
    print(json.dumps({'audited_commit':SHA,'evidence_sha256':EXPECTED,'support_ledger_summary':ledger_summary,
        'support_ledger_cases':support_cases,'production_frontier':production_frontier,'frontier_summary':frontier_summary,'v58_new_fields_verified':output,'scope':'Pure relation-stage support accounting; four-tick source trajectories extended to 8 stages without physical phases.'},
        sort_keys=True,separators=(',',':')))
else:
    print(json.dumps({'audited_commit':SHA,'evidence_sha256':EXPECTED,'dependencies_matched':len(deps),'counts':counts,
        'forbidden_machine_entry_calls':len(forbidden),'v58_new_fields_verified':output,'frontier_stage_records':production_frontier,
        'support_ledger_summary':ledger_summary,'frontier_summary':frontier_summary,'ablation_comparator_label_audit':label_audit,
        'scope':'Pure frozen relation-stage interventions; no native transition. Releasing a suppressed map is not new physical rule or natural history.'},indent=1,sort_keys=True))
