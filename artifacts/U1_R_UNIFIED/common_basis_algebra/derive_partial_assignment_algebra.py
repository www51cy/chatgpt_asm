#!/usr/bin/env python3
"""Zero-machine-transition mathematical enumeration for partial-material revision algebra."""
if not __debug__:
    raise RuntimeError("assertions required")
import csv, itertools, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT = pathlib.Path(__file__).resolve().parent

# 1. Re-read the existing 81 ternary set-law table (existing historical math asset).
laws = list(csv.DictReader((ROOT / 'artifacts/U1_R_UNIFIED/base_composition_v1/composition_laws.csv').open()))
# 2. Enumerate all commutative idempotent binary operations on {0,1,2} that are
#    singleton preserving (3 diagonal fixed, 3 free off-diagonal entries -> 27).
pairs = [(0,1),(0,2),(1,2)]
ops = []
for vals in itertools.product((0,1,2), repeat=3):
    tab = {}
    for a in range(3): tab[(a,a)] = a
    for (a,b),v in zip(pairs, vals):
        tab[(a,b)] = v; tab[(b,a)] = v
    assoc = all(tab[(tab[(a,b)],c)] == tab[(a,tab[(b,c)])]
                for a,b,c in itertools.product(range(3), repeat=3))
    novel = sum(1 for a,b in pairs if tab[(a,b)] not in (a,b))
    ops.append({'off_diag': list(vals), 'associative': assoc, 'novel_pairs': novel,
                'idempotent_commutative_singleton_preserving': True})
assoc_ops = [o for o in ops if o['associative']]
assoc_novel_ops = [o for o in assoc_ops if o['novel_pairs'] > 0]
novel_ops = [o for o in ops if o['novel_pairs'] > 0]

# 3. Partial-map revision model on n=4 material positions, alphabet {0,1,2}.
#    State = total map P->A (3^4=81); contribution = partial map (undefined or A).
#    Disjoint contributions revise independently (coordinate union) and preserve
#    each contribution; overlapping distinct values require a context resolver.
N = 4
states = list(itertools.product((0,1,2), repeat=N))
partials = list(itertools.product((None,0,1,2), repeat=N))
assert len(states) == 81 and len(partials) == 256
# US-1 rule word formation: old window [2,2,0,0], two disjoint contributions
# at positions 0 and 3 produce [0,2,0,1], not equal to initial state, with no
# conflict and same result for every choice of overlap resolver.
old = (2,2,0,0)
c1 = (0,None,None,None)
c2 = (None,None,None,1)
def revise(s, contribs, resolver=None):
    out = list(s)
    for p in range(N):
        vals = {c[p] for c in contribs if c[p] is not None}
        if not vals:
            continue
        if len(vals) == 1:
            out[p] = next(iter(vals))
        else:
            if resolver is None:
                raise ValueError('conflict without resolver')
            out[p] = resolver(s, p, tuple(sorted(vals)))
    return tuple(out)
formed = revise(old, [c1, c2])
assert formed == (0,2,0,1) and formed != old
# Disjoint coordinate revision commutes/associates over contributions.
for s in states[:20]:
    assert revise(s, [c1, c2]) == revise(s, [c2, c1])
# Conflict resolver using an ordinary material table cell in state context:
# UB-1-like aligned window: result is state[base + index(sorted V)]; table cell
# may itself be changed by a disjoint contribution, changing future resolution.
def table_resolver(s, p, vals):
    base = (p // 4) * 4
    idx_map = {(0,1):0,(0,2):1,(1,2):2,(0,1,2):3}
    return s[base + idx_map[vals]]
# Example context table in a 4-cell window, conflict on field 1 with set {0,1}:
s0 = (1,0,0,0)
s1 = (2,1,0,0)
assert table_resolver(s0, 1, (0,1)) == 1
assert table_resolver(s1, 1, (0,1)) == 2
# The same pair {0,1} can resolve differently solely by context material cell0.

result = {
    'schema': 'u1r-common-basis-partial-assignment-algebra-v1',
    'zero_machine_transitions': True,
    'existing_laws_csv_rows': len(laws),
    'fixed_scalar_commutative_idempotent_singleton_preserving_ops': len(ops),
    'associative_count': len(assoc_ops),
    'associative_with_novel_pair_count': len(assoc_novel_ops),
    'nonassociative_count': len(ops) - len(assoc_ops),
    'novel_pair_ops_count': len(novel_ops),
    'all_associative_ops_with_novel': [o for o in assoc_ops if o['novel_pairs'] > 0],
    'partial_state_space_4_positions': len(states),
    'partial_contribution_space_4_positions': len(partials),
    'disjoint_assembly_example': {'old': list(old), 'c1': list(c1), 'c2': list(c2),
                                  'result': list(formed), 'independent_of_overlap_resolver': True},
    'context-dependent_resolution_example': {
        'states': [list(s0), list(s1)], 'pair': [0,1],
        'results': [table_resolver(s0,1,(0,1)), table_resolver(s1,1,(0,1))],
        'note': 'same pair changes result when ordinary context table cell changes'},
    'derived_model': {
        'objects': 'finite partial or total maps P->Sigma over bounded P,Sigma plus bounded material context',
        'combination': 'coordinate-wise revision: disjoint contributions union/override; single contribution preserved; overlapping distinct contributions resolved by a context material table/relation, not a fixed host formula',
        'rule_formation': 'a rule word is a partial->total assembled material map; US-1 disjoint writes assemble [0,2,0,1] without preloaded complete rule',
        'history': 'effective state is behavior quotient under total future mapping including illegal/EOF/resource; unconsumed differences persist as material candidates',
        'resource': 'cost includes total material measure (positions+context+counts) and match/override/context lookup/construction, closure required'},
    'boundaries': [
        'Finite math enumeration only; no machine transition executed.',
        'Partial-assignment algebra is a candidate derived structure, not proven unique; pattern matching/rewrite still a candidate hypothesis.',
        'Fixed 27-table scalar enumeration covers only singleton-preserving commutative idempotent fixed operations; context-dependent mutable tables are outside a fixed scalar op.',
        'Old U1-R/oldF encoding and natural formation/recursion remain unproven.',
    ],
}
(OUT / 'partial_assignment_algebra_result.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
print(json.dumps({k: result[k] for k in ('fixed_scalar_commutative_idempotent_singleton_preserving_ops','associative_count','associative_with_novel_pair_count','nonassociative_count','novel_pair_ops_count','disjoint_assembly_example','context-dependent_resolution_example')}, sort_keys=True))
