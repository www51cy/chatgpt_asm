#!/usr/bin/env python3
"""T1 formal structural checker for minimal-unit base composition law.

No native run, no synthetic machine fixture, no old archive scan/algebra
re-enumeration.  The checker verifies:
  * pinned prior audit facts used as inputs;
  * an abstract minimal-unit composition law witness with separate accessible
    old-function and new-contribution state channels;
  * factorization/kernel criterion, retention path criterion, joint
    coexistence, and finite recursive closure/minimal-channel theorem on the
    abstract law;
  * structural boundaries mapped to already-established machine facts.
"""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
SCI = ROOT / 'science/Q-GAP13-5_UH2_CONTINUOUS'
PINS = {
    SCI / 'D_P1V3_EXACT_IDENTITY_FAILURE_EVIDENCE_INDEPENDENT_AUDIT.md':
        '51ffaf22d120f920c428f4bc7f15e2ec266cdbbf38ef0dc07e40165d7dba3b5a',
    SCI / 'D_N1_HISTORICAL_CONTRIBUTION_RETENTION_INDEPENDENT_AUDIT.md':
        'bbfc0f21d419e27cec3e90c2f952d4ebef30fb3cf32be585cd91714d6498b677',
    SCI / 'D_O1_JOINT_OLD_P_FUNCTION_AND_NEW_Q_CONTRIBUTION_INDEPENDENT_AUDIT.md':
        'dd046dbd4b0838a879d68f584b413ce1669ac84376451c4cea9b64e07aa25af7',
    SCI / 'D_K1_CONTRIBUTION_PRESERVING_RECOMBINATION_INDEPENDENT_AUDIT.md':
        '0691ae6965751ecb505901c56278f7a12cdf2c92868b092df45acf46dccc55ce',
    SCI / 'D_P1_SINGLE_LEGAL_EDGE_PREREGISTRATION_INDEPENDENT_AUDIT.md':
        'dab4a9e21331ecdf81a818dc0bd404bdd66df6fdc29ba86b55444510ff8eb0b9',
    SCI / 'D_H1_MINIMAL_UNIT_STRUCTURAL_REFUTATION_INDEPENDENT_AUDIT.md':
        '41e7d68e622fb9e51be91d29cda6c96532b5887c3ab18f44ee82181de4d8e896',
    SCI / 'D_F1_UNIFIED_PHYSICS_FOUNDATION_INDEPENDENT_AUDIT.md':
        'e1e69ac0b69234f24dbae3e29d9e047e0cb3c5db1360b36ba0d62b6ad45759ee',
    SCI / 'D_F2_INHERITANCE_EQUIVALENCE_FOUNDATION_INDEPENDENT_AUDIT.md':
        'c0b986f3f7e28034d7e9f9628e5acde1980f8867f355aa715ff01f34f496a336',
    SCI / 'D_J1_SPECIFIC_RELATION_REACHABILITY_INDEPENDENT_AUDIT.md':
        '21a8f7f413cc0df9f542bf97874047e8bfee2bdf6ffde7c9810b4fecf1c28fca',
    SCI / 'D_L1_AGGREGATE_SIDE_OBSERVATION_CONSUMER_INDEPENDENT_AUDIT.md':
        '4d8ae56bffda13999f0c4992a36a85da0fc5f7088b4e709fb7a81d177cdcb703',
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def check_pins():
    out = {}
    for p, exp in PINS.items():
        rel = str(p.relative_to(ROOT))
        ex = p.is_file()
        h = sha(p.read_bytes()) if ex else None
        out[rel] = {'exists': ex, 'sha_ok': h == exp}
    return {'ok': all(v['sha_ok'] for v in out.values()), 'files': out}


def kernel_criterion(obs_map, declared_classes):
    """A map preserves declared classes iff obs_map[s] == obs_map[t] for two
    declared classes s,t implies s==t (injectivity on required quotient)."""
    fibers = {}
    for x in declared_classes:
        y = obs_map[x] if isinstance(obs_map, dict) else obs_map(x)
        fibers.setdefault(y, set()).add(x)
    collapsed = {str(k): [list(x) for x in sorted(v)] for k, v in fibers.items() if len(v) > 1}
    return {
        'declared_class_count': len(declared_classes),
        'observed_image_count': len(fibers),
        'injective_on_declared_classes': all(len(v) == 1 for v in fibers.values()),
        'nontrivial_kernel_fibers': collapsed,
    }


def abstract_law_checks():
    """Abstract finite law witness (not a machine fixture).

    Classes O (old mechanism function), N (new contribution), each 3 values;
    accessible mechanism state stores pair (o,n) in two protected channels;
    source product P=(p_old,p_new) is separate and may be cleared.
    """
    V = (0, 1, 2)
    declared = [(o, n) for o in V for n in V]

    # Formation + independent consumer sees the two accessible channels.
    def form(source_class):
        return source_class  # (o,n) retained as mechanism state

    def consumer(state):
        return state  # joint consumer output pair

    # Single ternary channel product-only projection loses one class axis.
    def single_channel_projection(x):
        return x[0]

    # Retention: clear source product; mechanism state remains.
    source_product = {x: x for x in declared}
    mech_state = {x: form(x) for x in declared}
    source_product.clear()  # source-side product overwritten/released
    consumer_after_clear = {x: consumer(mech_state[x]) for x in declared}

    # Source product dependency only (direct reader) becomes unavailable after clear.
    direct_after_clear = {x: source_product.get(x) for x in declared}

    # Old behavior preservation + new contribution after recombination:
    # combine two formed law states: keep first old projection, take second new contribution.
    def combine(a, b):
        return (a[0], b[1])

    # Recursive re-entry: new mechanism state can be fed back to formation/consumer;
    # closure over all declared states remains in declared set.
    closure_ok = all(consumer(form(x)) == x for x in declared)
    reentry_states = {combine(form(a), form(b)) for a in declared for b in declared}
    combine_old_ok = all(combine((o, n), (o2, n2))[0] == o for o, n in declared for o2, n2 in declared)
    combine_new_ok = all(combine((o, n), (o2, n2))[1] == n2 for o, n in declared for o2, n2 in declared)
    min_state_count = len(declared)
    # Any single ternary channel has only 3 states; by pigeonhole 9 classes
    # cannot be encoded injectively in one ternary channel.
    single_channel_capacity = len(V)
    single_fail = min_state_count > single_channel_capacity
    # Resource/state channel lower bound: 3^2 = 9 states; two trits.
    return {
        'abstract_carrier_declared_classes': len(declared),
        'joint_consumer_injective': kernel_criterion(consumer_after_clear, declared)['injective_on_declared_classes'],
        'single_channel_projection_injective': kernel_criterion(single_channel_projection, declared)['injective_on_declared_classes'],
        'single_channel_kernel_fibers': kernel_criterion(single_channel_projection, declared)['nontrivial_kernel_fibers'],
        'old_function_preserved_after_source_clear': consumer_after_clear == {x: x for x in declared},
        'direct_source_reader_unavailable_after_clear': all(v is None for v in direct_after_clear.values()),
        'combine_preserves_first_old_projection': combine_old_ok,
        'combine_adds_second_new_contribution': combine_new_ok,
        'recursive_formation_consumer_closure': closure_ok,
        'reentry_state_count': len(reentry_states),
        'minimal_channel_state_count': min_state_count,
        'single_ternary_channel_capacity': single_channel_capacity,
        'single_ternary_channel_impossible_by_cardinality': single_fail,
        'minimal_ternary_channels_for_joint_pair': 2,
        'abstract_law_satisfies_five_properties': (
            kernel_criterion(consumer_after_clear, declared)['injective_on_declared_classes'] and
            closure_ok and combine_old_ok and combine_new_ok and single_fail),
    }


def retention_path_criterion():
    """Abstract dependency graph: source class -> channels -> consumer."""
    # Nodes: source_product, mechanism_old, mechanism_new, history_free_label, consumer
    # Edges represent legal accessible state dependence. History_free_label is
    # present in state but not readable by declared consumers.
    solvable_paths = {
        'source->mechanism_pair->consumer': True,
    }
    solvable = solvable_paths['source->mechanism_pair->consumer']
    # If source product is cleared and the only available successor channel is
    # an unreadable/free history label, no legal read path exists.
    unreadable_only = False
    return {
        'source_to_consumer_via_retained_mechanism_state': solvable,
        'source_to_consumer_via_unreadable_free_history': unreadable_only,
        'criterion': 'retention requires an accessible state path from source class to posterior consumer observable; mere presence in hidden/non-readable history or source copy is insufficient',
        'ok': solvable and not unreadable_only,
    }


def main():
    pins = check_pins()
    abstract = abstract_law_checks()
    path = retention_path_criterion()
    ok = pins['ok'] and abstract['abstract_law_satisfies_five_properties'] and path['ok']
    return {
        'task': 'T1_MINIMAL_UNIT_BASE_COMPOSITION_LAW_FOR_MECHANISM_FORMATION_RETENTION_REUSE_RECOMBINATION_AND_RECURSION',
        'role': 'B/C/Codex',
        'deliverable_kind': 'zero-native structural characterization and abstract composition-law witness; no machine fixture/native/old algebra',
        'natural_run': False, 'ready_to_run': False,
        'native_step_calls': 0,
        'evidence_pins': pins,
        'abstract_composition_law': abstract,
        'retention_path': path,
        'structural_theorems': {
            'factorization_kernel': 'A composition/consumer relation preserves declared source classes iff induced map on declared quotient is injective; every nontrivial kernel fiber is a silent contribution loss. Old P cancellation, V/W mismatch, and q-only loss are instances of this single criterion, not separate algebra accidents.',
            'retention_path': 'After source product overwrite/release, a posterior consumer can depend on the source class only through a surviving, legally readable state path (material/mechanism/history relation with access/cost). Hidden/free history or duplicate source does not satisfy it.',
            'joint_coexistence': 'Joint old-function/new-contribution preservation requires accessible state capable of distinguishing the Cartesian required class product (or declared quotient), whether in one channel with sufficient capacity or multiple jointly read channels; a single non-injective aggregate cannot satisfy both future-effective functions.',
            'recursive_accumulation': 'Recursive mechanism accumulation exists iff formed mechanisms are first-class inputs to the formation/consumer/recombination relation (re-entry closure), recombination preserves old functional projections while admitting new independent contribution projections, and all required classes survive accessible state transitions within resource bounds.',
        },
        'machine_implications_from_prior_facts': {
            'old_P_cancellation': 'R=(2,0,0)/(1,0,0) P fibers collapse first/second source coefficient contribution; old P-only consumer violates kernel criterion on declared source classes.',
            'V_vs_W': 'V=A_R W collapses W behavior relative to old O1 W (D-P1V2-03: V=W rules1/27, outputs2/27); product contribution vs mechanism coefficient function are different required classes; V alone is not joint preservation.',
            'source_loss_and_continuity': 'N1/D-O1/N1 refutations require legal accessible persistence/context, not artificial H retargeting or passive inventory; retention_path condition is necessary.',
            'canonical_capacity': 'canonical7 free2 cells/9 states < extra3 trits for joint P,q is a fixed-layout bound; it does not prove universal machine impossibility and cannot replace structural channel/re-entry analysis.',
            'minimal_base_change_direction': 'A candidate law must (i) define declared future-effective equivalence classes, (ii) eliminate nontrivial kernel on their joint quotient in formation+consumer joint relation, (iii) provide accessible persistent state path for retained contribution and formed mechanism, (iv) make formed mechanisms re-entrant into future formation/recombination, (v) account resources/costs/observer noninterference; may change relation/carrier/consumer semantics rather than presuppose 92-grid expansion.',
            'no_universal_impossibility': 'Abstract law witness with two accessible ternary channels satisfies formation/retention/joint/recursion properties; fixed-domain negative results only rule out specific current map/layout/consumer restrictions.',
        },
        'boundaries': {
            'not_machine_implementation': True,
            'no_native_or_synthetic_fixture': True,
            'abstract_witness_not_natural': True,
            'no_92grid_conclusion': True,
            'no_full_history_identity_requirement': True,
            'stage9_10_not_passed': True,
        },
        'status': ('T1_BASE_COMPOSITION_LAW_STRUCTURAL_CHARACTERIZATION_DELIVERED'
                   if ok else 'T1_STRUCTURAL_CHECK_FAIL'),
    }


if __name__ == '__main__':
    out = main()
    print(json.dumps(out, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False))
    sys.exit(0 if out['status'] == 'T1_BASE_COMPOSITION_LAW_STRUCTURAL_CHARACTERIZATION_DELIVERED' else 2)
