#!/usr/bin/env python3
"""Independent PRC/CPX zero-machine-transition audit of 486347a0.
Uses only frozen pure derive/effective-read/composition/Q/latent-history helpers;
does not call any full-machine transition, INPUT, AGE or GATE.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'bases/U1-R/src'))
from u1r import state as st, relations as rel, resources
from u1r import unified_basis_v1 as ub
from u1r import unified_history_v2 as uh
from u1r.combination_v1 import _latent_history

SHA = '486347a0fe50deeb4743b77d5c6a1985f217885a'
EXPECTED = '845c28a2b4782cfd9eb1722fd50d8951a8539cb046524038ac819023c662fd37'
path = HERE / 'existing_product_enabling_analysis.json'
assert hashlib.sha256(path.read_bytes()).hexdigest() == EXPECTED
document = json.loads(path.read_bytes())
for group in ('sources', 'implementation_module_sources'):
    for p in document[group].values():
        assert hashlib.sha256((ROOT / p['path']).read_bytes()).hexdigest() == p['sha256']
model = document['unified_organization_dependency_model']
cpx = model['coupled_constructed_organization']
prc = model['persistent_reusable_organization_constraint']
fixed = json.loads((ROOT / document['sources']['fixed8']['path']).read_bytes())
a = fixed['events']['S_uh2_rule_chain']['candidate'][0]
X0 = [list(r) for r in a['pre_rel']]
X0[0][9:13] = [0, 2, 0, 2]
X0[0][7], X0[0][2], X0[0][4] = 517, 1, 0
X0 = tuple(map(tuple, X0))
H0 = tuple(map(tuple, a['history_before']))
tick, token = a['tick'], a['token']
G = st.GRANT

forbidden = []
def guard(frame, event, arg):
    n = frame.f_code.co_name
    if event == 'call' and '/u1r/' in frame.f_code.co_filename and (
        n in {'step','prepare','physical','advance_state','input_one','age_one','gate_one'}
        or n.startswith(('step_', 'advance_', 'evolve', '_evolve'))):
        forbidden.append(n)
        raise RuntimeError('forbidden machine entry: ' + n)

def run_stage(X, H, t, remove=None):
    assert st.legal(X, t) and st.legal(H, t)
    active = tuple(j for j in range(st.C) if X[j][st.S] in (2,3))
    occ = tuple(j for j in range(st.C) if X[j][st.S])
    offers = [r for j in active for k in range(0,92,4)
              if (r := rel.derive(X, j, k, t, occ, active)) is not None]
    delta = ub._delta_dict(H,X)
    support = { (r.actor,r.address): sorted(uh._effective_reads(r)&delta.keys()) for r in offers }
    elig = [r for r in offers if r.writes and support[r.actor,r.address]]
    if remove is not None:
        assert tuple(remove) in [(r.actor,r.address) for r in elig]
        elig = [r for r in elig if (r.actor,r.address)!=tuple(remove)]
    detail = ub._prepare_composition(X, elig)
    _, nonmat, nontern, invalid, rejected, participants, pvalues, conflicts, lookups, comp = detail
    base = resources.work_cost(active,occ,token,range(0,92,4))
    compare = sum(1+len(uh._effective_reads(r)) for r in offers)
    cost = base + uh.FIXED_HISTORY_COST + uh.LATENT_RETENTION_COST + compare + comp
    assert cost <= G
    Y, _, committed, _, _, _, _, _, status = ub._compose_ub1(X,participants,pvalues,conflicts,lookups,t)
    assert status == 'COMMIT' and st.legal(Y,t)
    cleared = frozenset(k for r in committed for k in uh._effective_reads(r) if k in delta)
    Hnext, _ = _latent_history(H,X,delta,cleared)
    changed = [{'field':[j,k],'pre':v,'value':Y[j][k]}
               for j,row in enumerate(X) for k,v in enumerate(row) if v!=Y[j][k]]
    rd = [{'actor':r.actor,'address':r.address,'kind':r.kind,'word':list(r.word),
           'writes':[[list(k),v] for k,v in r.writes],
           'support_keys':[list(k) for k in support[r.actor,r.address]],
           'eligible':r in elig,'actual_participant':r in committed} for r in offers]
    obs = dict(status=status,requested_cost=cost,q_legal=st.legal(Y,t),
               blocked_keys=[list(k) for k in sorted(set(nonmat)|set(nontern)|set(invalid))],
               delta_keys=[list(k) for k in sorted(delta)],
               cleared_keys=[list(k) for k in sorted(cleared)],changed_writes=changed,
               participants=[[r.actor,r.address] for r in committed],
               post_actor0_word9_12=list(Y[0][9:13]),
               post_actor0_controls0_8=list(Y[0][:9]),
               post_actor2_controls0_8=list(Y[2][:9]),derived_relations=rd)
    return Y,Hnext,obs

def material(w):
    return [x for x in w if st.M<=x['field'][1]<st.BORN]
def key(r):
    return (r['actor'],r['address'],r['kind'],tuple(r['word']),tuple((tuple(k),v) for k,v in r['writes']))
def equal(s, recorded):
    for name,val in s.items():
        if name=='derived_relations':
            want=[{k:v for k,v in r.items() if k!='functional_map_key'} for r in recorded[name]]
            assert val==want,(name,val,want)
        else:
            assert val==recorded[name],(name,val,recorded[name])

sys.setprofile(guard)
try:
    X,H = X0,H0
    baselines=[]
    snapshots=[]
    for i,s in enumerate(cpx['stages']):
        snapshots.append((X,H))
        X,H,obs = run_stage(X,H,tick+i)
        equal(obs,s)
        baselines.append(obs)
    removals=[]
    for r in cpx['controlled_removals']:
        i=r['stage_index_zero_based']; remove=r['removed_offer']
        X,H=snapshots[i]
        Y,H1,o=run_stage(X,H,tick+i,remove)
        Z,H2,n=run_stage(Y,H1,tick+i+1)
        check={
            'subset_status':o['status'],'subset_requested_cost':o['requested_cost'],
            'subset_changed_material':material(o['changed_writes']),
            'next_status':n['status'],'next_changed_material':material(n['changed_writes']),
            'next_actual_participants':n['participants'],
            'next_actor0_word9_12':n['post_actor0_word9_12'],
            'next_actor2_R0_field4':n['post_actor2_controls0_8'][4],
        }
        assert all(check[k]==r[k] for k in check),(i,remove,check,r)
        removals.append({'stage':i,'removed_offer':remove,'checks':len(check),'match':True})
        if i==1 and remove==[2,0]:
            # Observe the subsequent pure stages too: R0 catch-up does not by itself
            # certify downstream material recovery or endpoint equivalence.
            recovery=[{'stage':i,'R0':Y[2][4],'field12':Y[0][12],'changed':material(o['changed_writes'])},
                      {'stage':i+1,'R0':Z[2][4],'field12':Z[0][12],'changed':material(n['changed_writes'])}]
            for k in range(i+2,len(baselines)):
                Z,H2,v=run_stage(Z,H2,tick+k)
                recovery.append({'stage':k,'R0':Z[2][4],'field12':Z[0][12],
                                 'changed':material(v['changed_writes']),'participants':v['participants'],
                                 'delta':v['delta_keys']})
    actor1=next(key(r) for r in baselines[0]['derived_relations'] if (r['actor'],r['address'])==(1,48))
    actor2_value2=[]
    actor2_realized_change=[]
    for i,s in enumerate(baselines):
        if any(r['actor']==2 and r['address']==48 and r['actual_participant']
               and r['writes']==[[[0,12],2]] for r in s['derived_relations']):
            actor2_value2.append(i)
            if any(w['field']==[0,12] and w['pre']!=2 and w['value']==2 for w in s['changed_writes']):
                actor2_realized_change.append(i)
    actor1_part=[i for i,s in enumerate(baselines) if any(
        key(r)==actor1 and r['actual_participant'] for r in s['derived_relations'])]
    actor1_available=[i for i,s in enumerate(baselines) if any(key(r)==actor1 for r in s['derived_relations'])]
    assert actor2_value2==[2,3] and actor2_realized_change==[2]
    assert actor1_part==[0,1,2,3] and actor1_available==list(range(5))

    # Legal post-physical negative control for the report's eligible vs committed
    # clearing mismatch. Use the fixed8 seed with two conflicting LOADs.
    nx=[list(r) for r in a['pre_rel']]
    nx[0][9:17]=[2,0,0,0,2,0,0,1]
    nh=[list(r) for r in nx]; nh[0][9]=nh[0][13]=1
    nx,nh=tuple(map(tuple,nx)),tuple(map(tuple,nh))
    assert st.legal(nx,tick) and st.legal(nh,tick)
    active=tuple(j for j in range(st.C) if nx[j][st.S] in (2,3))
    occ=tuple(j for j in range(st.C) if nx[j][st.S])
    os=[r for j in active for k in range(0,92,4)
        if (r:=rel.derive(nx,j,k,tick,occ,active)) is not None]
    d=ub._delta_dict(nh,nx)
    es=[r for r in os if r.writes and uh._effective_reads(r)&d.keys()]
    _,nonmat,nt,inv,rejected,part,pv,mc,look,comp=ub._prepare_composition(nx,es)
    ny,_,comm,*rest=ub._compose_ub1(nx,part,pv,mc,look,tick)
    assert rest[-1]=='COMMIT' and nonmat==((0,4),) and st.legal(ny,tick)
    ncost=resources.work_cost(active,occ,token,range(0,92,4))+uh.FIXED_HISTORY_COST+uh.LATENT_RETENTION_COST+sum(1+len(uh._effective_reads(r)) for r in os)+comp
    assert ncost<=G
    eligible_clear={k for r in es for k in uh._effective_reads(r) if k in d}
    committed_clear={k for r in comm for k in uh._effective_reads(r) if k in d}
    wrong_h,wrong_retained=_latent_history(nh,nx,d,eligible_clear)
    right_h,right_retained=_latent_history(nh,nx,d,committed_clear)
    assert eligible_clear=={(0,9),(0,13)} and committed_clear=={(0,9)}
    assert wrong_h[0][13]==2 and right_h[0][13]==1
    neg={
        'legal_input_history_output':True,'status':rest[-1],'requested_cost':ncost,
        'blocked_nonmaterial':[list(k) for k in nonmat],
        'eligible':[[r.actor,r.address,r.kind] for r in es],
        'committed':[[r.actor,r.address,r.kind] for r in comm],
        'report_model_eligible_clear':[list(k) for k in sorted(eligible_clear)],
        'frozen_committed_clear':[list(k) for k in sorted(committed_clear)],
        'report_retained':[list(k) for k in wrong_retained],
        'frozen_retained':[list(k) for k in right_retained],
        'report_vs_frozen_H_0_13':[wrong_h[0][13],right_h[0][13]],
    }
finally:
    sys.setprofile(None)

coverage={}
for ev in model['whole_network_lifecycle_obstruction']['events']:
    if ev['event'] not in {'S_uh2_rule_chain','S_endogenous_cond_chain','S_wide_unicode_ming','S_wide_ascii_A'}:
        continue
    keys={r['functional_map_key'] for r in ev['steps'][0]['participants']}
    coverage[ev['event']]={
        'old_count':len(keys),
        'available_counts':[len(keys & {r['functional_map_key'] for r in stage['derived_relations']})
                            for stage in ev['steps']],
        'participating_counts':[len(keys & {r['functional_map_key'] for r in stage['participants']})
                                for stage in ev['steps']]}
out={
    'audited_commit':SHA,'evidence_sha256':EXPECTED,
    'independent_stage_matches':len(baselines),'independent_removal_matches':len(removals),
    'costs':[s['requested_cost'] for s in baselines],
    'delta_counts':[len(s['delta_keys']) for s in baselines],
    'participant_counts':[len(s['participants']) for s in baselines],
    'changed_counts':[len(s['changed_writes']) for s in baselines],
    'removal_checks':removals,
    'actor1_available_stages':actor1_available,'actor1_participating_stages':actor1_part,
    'actor2_value2_participating_stages':actor2_value2,
    'actor2_value2_actual_change_stages':actor2_realized_change,
    'PRC_reported_value2_steps':prc['checked_metrics']['CPX_actor2_changed_value2_steps'],
    'PRC_top_check_recomputed':len(actor2_value2)==1,
    'LOAD_removal_recovery_trace':recovery,
    'lifecycle_old_set_coverage':coverage,
    'eligible_vs_committed_negative_control':neg,
    'forbidden_machine_entry_calls':len(forbidden),
    'scope':'Frozen post-physical relation-stage helpers only; no full machine transition or new natural run.'
}
print(json.dumps(out,indent=2,ensure_ascii=False))
