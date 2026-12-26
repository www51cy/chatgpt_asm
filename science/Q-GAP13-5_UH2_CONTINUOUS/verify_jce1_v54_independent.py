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
SHA='86cc7d600c5af80ab5ff87d54989b4176443302e'
EXPECTED='1abce0ddef249a4a8b04e523e94b9cc7442dfb7e2656c0e4932050ca51631156'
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
def compare(a,b):
    return coords(a['Y'],b['Y']),coords(a['HH'],b['HH'])
import itertools
def statistics(A,B,targets,start):
    rows=[]
    actual_reads=[]; old_only=[]
    for i,(a,b) in enumerate(zip(A,B)):
        rd,hd=compare(a,b); D=set(map(tuple,rd+hd))
        cs=[r for r in B[i+1]['commit'] if uh._effective_reads(r)&D] if i<len(B)-1 else []
        cs_info=[]; declared=set(); extra=set()
        for r in cs:
            dec={k for k,v in r.reads}
            dop=sorted(dec&D)
            ex=sorted((uh._effective_reads(r)-dec)&D)
            declared.update(dop);extra.update(ex)
            cs_info.append({'actor':r.actor,'address':r.address,'declared_overlap':[list(k) for k in dop],
                            'window_or_epoch_overlap':[list(k) for k in ex]})
            # derive audit distinguishes the actual get() path from auto-added target old values
            nxt=B[i+1]; tr={}
            X=nxt['X'];act=tuple(j for j,z in enumerate(X) if z[st.S] in (2,3));occ=tuple(j for j,z in enumerate(X) if z[st.S])
            assert rel.derive(X,r.actor,r.address,T+i+1,occ,act,audit=tr)==r
            got={k for k,v in tr['consumed']}
            old={k for k,v in tr['old_only']}
            if got&D:actual_reads.append([i,r.actor,r.address,[list(k) for k in sorted(got&D)]])
            if old&D:old_only.append([i,r.actor,r.address,[list(k) for k in sorted(old&D)]])
        rows.append({'stage':i,'status':a['status'],'requested_cost':a['cost'],'suppressed_here':a['hit'],
          'changed_material':a['changed'],'rows_diff_count':len(rd),'history_diff_count':len(hd),
          'rows_diff_coords':rd[:12],'history_diff_coords':hd[:12],'complete_rows_equal':not rd,'complete_history_equal':not hd,
          'history_0_10':a['HH'][0][10],'baseline_history_0_10':b['HH'][0][10],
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
    out=[]; counts={'baseline_stages':0,'initial_map_cases':0,'subsequent_map_cases':0,'set_cases':0,
                   'initial_stage_matches':0,'subsequent_stage_matches':0,'set_stage_recomputed':0}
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
                appearance=[i for i,b in enumerate(B) if any(key(r)==k for r in b['offers'])]
                participation=[i for i,b in enumerate(B) if any(key(r)==k for r in b['commit'])]
                example=next(r for b in B for r in b['offers'] if key(r)==k)
                # Check baseline physical derive actual reads vs automatic write-target old values.
                detail[k]={'group':group,'map':desc(example),'derived_at':appearance,'baseline_participation':participation,
                           'effect_if_sustained':actual[k],'one_shot_suppressed_at':hit[0] if hit else None,
                           'one_shot_then_release_diffs':diffs,'complete_recovery_stage':recovery,
                           'one_shot_release_participation':[i for i,a in enumerate(P) if any(key(r)==k for r in a['commit'])],
                           'declared_overlap_actual_get':got,'declared_overlap_auto_old_target':oldonly}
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
        old_initial_positive=sorted(k for k in old if actual[k])
        out.append({'state':rec['state'],'weak_joint_old':weakkeys,
                    'old_map_baseline_trace':trace(B,old),
                    'all_old_only_stage0_release_trace':trace(allold_once,old),
                    'old_single_only_stage0_release_traces':{k:trace(seq(sd,k,{0}),{k}) for k in sorted(old)},'recurrent_old':recurrent,
                    'old_initial_actual':old_initial_positive,'new_actual':na,'minima':minima,'maps':detail,
                    'all_old_only_stage0_diffs':[dd(a,b) for a,b in zip(allold_once,B)],
                    'all_old_only_stage0_release_participation':[[key(r) for r in a['commit'] if key(r) in old] for a in allold_once]})
finally:sys.setprofile(None)
print(json.dumps({'audited_commit':SHA,'evidence_sha256':EXPECTED,'dependencies_matched':len(deps),'counts':counts,
                 'forbidden_machine_entry_calls':len(forbidden),'results':out,
                 'scope':'Pure frozen relation-stage interventions; no native transition. Releasing a suppressed map is not new physical rule or natural history.'},indent=1,sort_keys=True))
