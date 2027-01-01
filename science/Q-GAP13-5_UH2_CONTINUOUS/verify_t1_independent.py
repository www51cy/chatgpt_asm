#!/usr/bin/env python3
"""D: exact T1 abstract operator audit; no machine import or transition."""
import ast, hashlib, itertools, json, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
A=ROOT/'artifacts/T1_MINIMAL_UNIT_BASE_COMPOSITION_LAW'
CODE=A/'t1_structure_checker.py'
assert hashlib.sha256(CODE.read_bytes()).hexdigest()=='35fb833e0431e8555e66248060afd4ae9daca66f68fd5b452df3252e78b3c812'
tree=ast.parse(CODE.read_text())
fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='abstract_law_checks')
ns={}
for n in fn.body:
    if isinstance(n,ast.FunctionDef) and n.name in ('form','consumer','combine'):
        exec(compile(ast.Module(body=[n],type_ignores=[]),str(CODE),'exec'),ns)
f,c,op=(ns[k] for k in ('form','consumer','combine'))
V=range(3); S=list(itertools.product(V,repeat=2))
pairs=list(itertools.product(S,repeat=2)); triples=list(itertools.product(S,repeat=3))
assert all(c(f(x))==x for x in S)
assert all(op(a,b)==(a[0],b[1]) for a,b in pairs)
assert all(op(op(a,b),d)==op(a,op(b,d))==(a[0],d[1]) for a,b,d in triples)
assert all(op(x,x)==x for x in S)
# The previously acquired N is part of the old effective state at the next re-entry.
lost=sum(c(op(a,b))!=a for a,b in pairs)
first_new_lost=sum(op(op(a,b),d)[1]!=b[1] for a,b,d in triples)
histories=list(itertools.product(V,repeat=3))
def chain(h):
    state=(0,h[0])
    for n in h[1:]: state=op(state,(0,n))
    return state
fibers={}
for h in histories: fibers.setdefault(str(chain(h)),[]).append(h)
# The actual text's kernel condition is weaker than a well-defined quotient map.
E={'a':0,'b':0,'c':1}; F={'a':0,'b':1,'c':2}
ker_subset_E=all(F[x]!=F[y] or E[x]==E[y] for x,y in itertools.product(E,repeat=2))
E_subset_ker=all(E[x]!=E[y] or F[x]==F[y] for x,y in itertools.product(E,repeat=2))
# Equal injectivity does not ensure equality of required old functional outputs.
id_map={i:i for i in V}; changed={i:(i+1)%3 for i in V}
# Snapshot identity is not equality of all future legal observations.
obs={'s':0,'t':0,'u':1}; step={'s':'s','t':'u','u':'u'}
raw=subprocess.check_output([sys.executable,'-I',str(CODE)])
published=(A/'t1_result.json').read_bytes()
assert raw==published
p=json.loads(raw)
assert p['evidence_pins']['ok'] and all(x['sha_ok'] for x in p['evidence_pins']['files'].values())
result={
 'reviewed_commit':'6dfad8155739ef1d0827495ed6b2b99871724b91',
 'scope':'Exact existing abstract operator only; no machine imports or machine steps; no old experiment rerun',
 'published_recompute_byte_equal':raw==published,'pins_pass':len(p['evidence_pins']['files']),
 'abstract_pair_cases':len(pairs),'abstract_triple_cases':len(triples),
 'identity_form_and_consumer_cases':len(S),'associative':True,'idempotent':True,
 'first_pair_full_function_changed':lost,'first_pair_full_function_unchanged':len(pairs)-lost,
 'previous_new_contribution_replaced_on_next_combine':first_new_lost,
 'fixed_old_three_contribution_histories':len(histories),'distinct_endpoints':len(fibers),
 'history_fiber_sizes':sorted(map(len,fibers.values())),
 'explicit_chain':{'initial':[0,0],'first':list(op((0,0),(1,1))),'second':list(op(op((0,0),(1,1)),(2,2)))},
 'quotient_counterexample':{'classes':E,'observations':F,'ker_F_subset_E':ker_subset_E,'E_subset_ker_F':E_subset_ker,'induced_map_well_defined':E_subset_ker},
 'injectivity_not_old_function_equivalence':{'both_injective':len(set(id_map.values()))==len(set(changed.values()))==3,'old_outputs_equal':sum(id_map[i]==changed[i] for i in V)},
 'instant_observation_not_future_equivalence':{'initial_equal':obs['s']==obs['t'],'after_common_action_equal':obs[step['s']]==obs[step['t']]},
 'native_calls':0,'machine_capability_increment_proven':False
}
assert lost==54 and first_new_lost==486 and len(fibers)==3 and ker_subset_E and not E_subset_ker
print(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True))
