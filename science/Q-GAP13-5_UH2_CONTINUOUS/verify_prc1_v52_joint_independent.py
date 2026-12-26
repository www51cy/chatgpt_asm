#!/usr/bin/env python3
"""Independent v52 CPX continuation and old actor1 causal audit.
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

SHA = '4ee61605e250908b6cba6b44e40f4638b6569a7b'
EXPECTED = '8958a7ef88c4ec1823749ea62746e5377931145e342cc5aefeaf11d87cdf9b84'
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

def diff(A,B):
    return [[j,k,a,b] for j,(x,y) in enumerate(zip(A,B)) for k,(a,b) in enumerate(zip(x,y)) if a!=b]

sys.setprofile(guard)
try:
    X,H = X0,H0
    baselines=[]; snapshots=[]; outputs=[]
    for i in range(6):
        snapshots.append((X,H))
        X,H,obs = run_stage(X,H,tick+i)
        if i < len(cpx['stages']):
            equal(obs,cpx['stages'][i])
        baselines.append(obs); outputs.append((X,H))
    actor1=next(key(r) for r in baselines[0]['derived_relations'] if (r['actor'],r['address'])==(1,48))
    checks=[]; old=[]; load=[]
    for r in cpx['controlled_removals']:
        i=r['stage_index_zero_based']; remove=r['removed_offer']
        X,H=snapshots[i]; Y,H1,o=run_stage(X,H,tick+i,remove)
        subset={'subset_status':o['status'],'subset_requested_cost':o['requested_cost'],
                'subset_changed_material':material(o['changed_writes']),'subset_cleared_keys':o['cleared_keys']}
        assert all(r[k]==v for k,v in subset.items())
        endpoint=[{'stage':i,'row_diff':diff(outputs[i][0],Y),'history_diff':diff(outputs[i][1],H1),
                   'clear_baseline':baselines[i]['cleared_keys'],'clear_removal':o['cleared_keys']}]
        for j,c in enumerate(r['continuation_after_removal']):
            k=i+j+1
            Y,H1,n=run_stage(Y,H1,tick+k)
            ncheck={'stage_index':k,'status':n['status'],'q_legal':n['q_legal'],'blocked_keys':n['blocked_keys'],
                 'requested_cost':n['requested_cost'],'delta_keys':n['delta_keys'],'changed_material':material(n['changed_writes']),
                 'participants':n['participants'],'actor1_exact_map_available':any(key(x)==actor1 for x in n['derived_relations']),
                 'actor0_word9_12':n['post_actor0_word9_12'],'actor2_R0':n['post_actor2_controls0_8'][4]}
            assert c==ncheck,(i,remove,k,c,ncheck)
            endpoint.append({'stage':k,'row_diff':diff(outputs[k][0],Y),'history_diff':diff(outputs[k][1],H1),
               'delta_equal':n['delta_keys']==baselines[k]['delta_keys'],
               'R0_equal':n['post_actor2_controls0_8'][4]==baselines[k]['post_actor2_controls0_8'][4],
               'actor1_available':ncheck['actor1_exact_map_available'],'actor1_participates':[1,48] in n['participants']})
        checks.append({'removed_at':i,'offer':remove,'subset_checks':len(subset),'continuation_matches':len(r['continuation_after_removal'])})
        if remove==[1,48]:old.append(endpoint)
        if remove==[2,0] and i==1:load=endpoint
    # Sustained offer suppression, explicitly a pure relation-stage counterfactual.
    X,H=X0,H0; persistent=[]
    for i in range(6):
        # Baseline-equal prefix establishes the same eligible set; derive eligibility independently.
        active=tuple(j for j in range(st.C) if X[j][st.S] in (2,3))
        occ=tuple(j for j in range(st.C) if X[j][st.S])
        a=rel.derive(X,1,48,tick+i,occ,active)
        d=ub._delta_dict(H,X)
        suppress=[1,48] if a is not None and a.writes and uh._effective_reads(a)&d.keys() else None
        X,H,o=run_stage(X,H,tick+i,suppress)
        persistent.append({'stage':i,'removed':suppress is not None,'status':o['status'],'cost':o['requested_cost'],
          'row_diff':diff(outputs[i][0],X),'history_diff':diff(outputs[i][1],H),
          'cleared_equal':o['cleared_keys']==baselines[i]['cleared_keys'],
          'changed_writes_equal':o['changed_writes']==baselines[i]['changed_writes'],
          'delta_equal':o['delta_keys']==baselines[i]['delta_keys']})
finally:sys.setprofile(None)
print(json.dumps({'audited_commit':SHA,'evidence_sha256':EXPECTED,'baseline_stage_matches':5,
 'independent_removal_matches':len(checks),'continuation_matches':sum(c['continuation_matches'] for c in checks),
 'checks':checks,'single_old_offer_endpoints':old,'load_removal_endpoints':load,
 'persistent_old_offer_suppression':persistent,'forbidden_machine_entry_calls':len(forbidden),
 'scope':'Constructed CPX, six pure relation stages from supplied post-physical state; no native transition; not universal causal redundancy.'},indent=2))
