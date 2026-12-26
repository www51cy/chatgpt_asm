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
SHA='40709cbea878363aa07eead631358658735404bb'
EXPECTED='6ebc50004a00f93485e93147e19bfbcde0a05b0aece37004bfba7ac466237e0b'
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
sys.setprofile(guard)
try:
    out=[];checks=0;stages=0;baselines=[]
    fixedkeys={key(r) for r in seq(defs[0],n=1)[0]['commit']}
    for sd,record in zip(defs,jce['results']):
        B=seq(sd);baselines.extend(B)
        init={key(r) for r in B[0]['commit']}
        old=init if record['archived_old'] else init&fixedkeys
        new={key(r) for b in B for r in b['commit']}-old
        assert old==set(record['old_key_results']) and new==set(record['new_key_results'])
        details={}
        for group,ks in [('old',old),('new',new)]:
            for k in sorted(ks):
                result=record[group+'_key_results'][k]
                seq1=seq(sd,k)
                suppressed=[i for i,a in enumerate(seq1) if a['hit']]
                assert suppressed==result['suppressed_stages']
                records=[]
                for i,(a,b) in enumerate(zip(seq1,B)):
                    rd,hd=compare(a,b)
                    diffset=set(map(tuple,rd+hd))
                    consumers=[r for r in B[i+1]['commit'] if uh._effective_reads(r)&diffset] if i<3 else []
                    rec={'stage':i,'status':a['status'],'requested_cost':a['cost'],'suppressed_here':a['hit'],
                         'changed_material':a['changed'],'rows_diff_count':len(rd),'history_diff_count':len(hd),
                         'diff_coordinate_sample':(rd+hd)[:12],'complete_rows_equal':not rd,'complete_history_equal':not hd,
                         'consumer_of_diff_at_next_stage':bool(consumers),'consumer_relations':[desc(r) for r in consumers[:4]]}
                    assert rec==result['stage_records'][i],(record['state'],k,i,rec,result['stage_records'][i])
                    records.append(rec);stages+=1
                first=next((i for i,a in enumerate(records) if not(a['complete_rows_equal'] and a['complete_history_equal'])),None)
                assert result['first_diff_stage']==first
                assert result['complete_future_effective_state_diff_any_stage']==(first is not None)
                assert result['final_complete_rows_history_equal_baseline']==(not any(compare(seq1[-1],B[-1])))
                assert result['consumer_observed']==any(r['consumer_of_diff_at_next_stage'] for r in records)
                assert result['all_stages_commit_q_legal_within_GRANT']
                checks+=1
                avail=[i for i,a in enumerate(B) if any(key(r)==k for r in a['offers'])]
                elig=[i for i,a in enumerate(B) if any(key(r)==k for r in a['eligible'])]
                parts=[i for i,a in enumerate(B) if any(key(r)==k for r in a['commit'])]
                if group=='old':
                    assert record['baseline_old_available_later_by_key'][k]==any(i>0 for i in avail)
                    assert record['baseline_old_participant_later_by_key'][k]==any(i>0 for i in parts)
                    assert record['baseline_old_final_stage_exact_available_by_key'][k]==(3 in avail)
                # A later exact map being derived or committed is not proof of recurrent causal contribution.
                # Hold earlier baseline fixed; remove exactly this map independently at each baseline stage.
                single=[]
                for i in elig:
                    b=B[i]
                    a=stage(b['X'],b['H'],sd[2]+i,sd[3],k)
                    rd,hd=compare(a,b)
                    single.append({'stage':i,'row_diff':rd,'history_diff':hd,'cost_delta':a['cost']-b['cost']})
                example=next(r for b in B for r in b['offers'] if key(r)==k)
                details[k]={'group':group,'map':desc(example),'baseline_available':avail,'baseline_eligible':elig,
                    'baseline_participating':parts,'suppressed':suppressed,'first_diff':first,
                    'sustained_state_diff_counts':[[x['rows_diff_count'],x['history_diff_count']] for x in records],
                    'consumer_eff_overlap':result['consumer_observed'],'single_stage_causal_effects':single,
                    'later_single_causal_effect':any(x['stage']>0 and (x['row_diff'] or x['history_diff']) for x in single)}
        jt=[k for k in old if details[k]['first_diff'] is not None and details[k]['consumer_eff_overlap'] and 3 in details[k]['baseline_available']]
        na=[k for k in new if details[k]['first_diff'] is not None]
        assert set(jt)==set(record['joint_old_causal_keys_with_consumer_renewal'])
        assert bool(jt and na)==record['joint_actual_old_and_new']
        group_later=[]
        for i in range(1,4):
            b=B[i]
            if not any(key(r) in old for r in b['eligible']):continue
            a=stage(b['X'],b['H'],sd[2]+i,sd[3],set(old))
            rd,hd=compare(a,b)
            group_later.append({'stage':i,'row_diff':rd,'history_diff':hd,'cost_delta':a['cost']-b['cost']})
        # Compare all-old group suppression after stage0 to independent baseline.
        later=seq(sd,set(old),range(1,4))
        group_later_sustained=[{'stage':i,'row_diff':compare(a,b)[0],'history_diff':compare(a,b)[1]}
                               for i,(a,b) in enumerate(zip(later,B))]
        allold=seq(sd,set(old))
        def detailed(a,b):
            rd,hd=compare(a,b)
            return {'rows':[[j,k,b['Y'][j][k],a['Y'][j][k]] for j,k in rd],
                    'history':[[j,k,b['HH'][j][k],a['HH'][j][k]] for j,k in hd]}
        out.append({'all_old_sustained_differences':[detailed(a,b) for a,b in zip(allold,B)],
             'all_old_later_sustained_detailed':[detailed(a,b) for a,b in zip(later,B)],
             'all_old_later_single_stage_effects':group_later,
             'all_old_later_sustained_effects':group_later_sustained,'state':record['state'],'joint_reproduced':bool(jt and na),'joint_old_keys':sorted(jt),
             'new_actual_keys':sorted(na),'maps':details,'joint_old_later_actually_causal':[k for k in sorted(jt) if details[k]['later_single_causal_effect']]})
    # CPX six-stage correction: exact old actor1 suppression across every eligible stage.
    cp=defs[-1];B=seq(cp,n=6)
    k=next(key(r) for r in B[0]['commit'] if (r.actor,r.address)==(1,48))
    cpcheck={}
    for label,indices in [('single_stage0',{0}),('single_stage1',{1}),('single_stage2',{2}),('sustained_all_eligible_stages0_to5',set(range(6)))]:
        z=seq(cp,k,indices,n=6);cpcheck[label]={'suppressed':[i for i,a in enumerate(z) if a['hit']],
         'all_rows_history_cost_changed_equal':all(not any(compare(a,b)) and a['cost']==b['cost'] and a['changed']==b['changed'] for a,b in zip(z,B))}
        assert cpcheck[label]['all_rows_history_cost_changed_equal']
finally:sys.setprofile(None)
print(json.dumps({'audited_commit':SHA,'evidence_sha256':EXPECTED,'dependencies_matched':len(deps),'baseline_stages':len(baselines),
 'per_map_interventions':checks,'suppression_stages_matched':stages,'cpx_six_stage_checks':cpcheck,
 'forbidden_machine_entry_calls':len(forbidden),'results':out,
 'scope':'Pure relation-stage replay, archived initial boundary or constructed rows; not native run, no complete World trajectory. Single-stage interventions hold all earlier state fixed.'},indent=2,sort_keys=True))
