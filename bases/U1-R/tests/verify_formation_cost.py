"""D04 cost refinement blocker test for private formation_trial accounting.

Zero-natural synthetic boundary only.  Checks fixed GRANT=53248 against a legal
3-live unified boundary whose 23 four-trit windows all offer relations, and
isolates the candidate 128-per-offer reservation boundary.  This is a cost
accounting counterexample, not a full D04 microprogram/scratch proof.
"""
import collections
import json
import pathlib
import sys
from unittest.mock import patch

P = pathlib.Path(__file__).resolve().parent
ROOT = P.parents[2]
sys.path.insert(0, str(P.parent / 'src'))
from u1r import state as st, transition as tr
from u1r.observe import observe_history

if not __debug__:
    raise RuntimeError('assertions required')


def live_row(epoch):
    # legal LIVE row: epoch, status=2, five control fields, four pointer/reg
    # fields? state.py indices: E,S,P0,P1,R0,R1,PARENT,CHILD,FAULT then 92 cells
    # then BORN.  All material cells are 0 (not HOLE).
    return (epoch, 2, 0, 0, 0, 0, 0, 0, 0) + tuple(0 for _ in range(92)) + (0,)


def boundary(profile, token):
    rows = (live_row(1), live_row(2), live_row(3))
    assert st.legal(rows, 0)
    return st.HistoryWorld.from_base(st.World(profile, rows, 0, (token,), 0, 0))


def run_scenario(profile, token):
    w = boundary(profile, token)
    after, trace, base_cost, compare_cost, delta, support, eligible = tr.evolve_history(
        w, formation_trial=True)
    offered = len(trace.offered)
    reads_sum = sum(len(r.reads) for r in trace.offered)
    writes_sum = sum(len(r.writes) for r in trace.offered)
    compare_no_reserve = sum(1 + len(r.reads) for r in trace.offered)
    reserve = tr.FORMATION_PER_OFFER * offered
    fixed = tr.FIXED_HISTORY_COST
    required = base_cost + fixed + compare_cost
    grant = st.GRANT
    assert compare_cost == compare_no_reserve + reserve
    assert after.base.credit == grant - trace.cost
    if trace.status == 'CREDIT_REJECT':
        assert not trace.accepted and after.base.rows == trace.pre_rel
    else:
        assert st.World.restore(after.base.checkpoint()) == after.base
        assert after.base.credit == grant - required
    # Observation is side-effect free: same state after observing/rechecking.
    event = observe_history(w, after, (trace, base_cost, compare_cost, delta,
                                      support, eligible))
    assert event['cost'] == trace.cost and event['status'] == trace.status
    assert event['offered'].__len__() == offered and event['delta'].__len__() == len(delta)
    return {
        'profile': profile,
        'token': token,
        'legal': True,
        'active': len(trace.active),
        'occupied': len(trace.occupied),
        'windows': len(range(48 if profile == 'compat' else 0, 92, 4)),
        'offered': offered,
        'reads_sum': reads_sum,
        'writes_sum': writes_sum,
        'base_cost': base_cost,
        'fixed_history_cost': fixed,
        'compare_without_128_reserve': compare_no_reserve,
        'formation_reserve_128_per_offer': reserve,
        'compare_cost': compare_cost,
        'required_total': required,
        'grant': grant,
        'headroom_after_base_and_fixed': grant - base_cost - fixed,
        'over_grant': max(0, required - grant),
        'status': trace.status,
        'recorded_cost': trace.cost,
        'credit_after': after.base.credit,
        'offered_relations': [{'actor': r.actor, 'address': r.address,
                               'kind': r.kind, 'reads': len(r.reads),
                               'writes': len(r.writes)} for r in trace.offered],
    }


def main():
    grant = st.GRANT
    assert grant == tr.GRANT == 53248
    scenarios = {
        'unified_nul': run_scenario('unified', 0),
        'unified_absent': run_scenario('unified', st.ABSENT),
        'compat_nul': run_scenario('compat', 0),
        'compat_absent': run_scenario('compat', st.ABSENT),
    }
    worst = scenarios['unified_nul']
    # Structural upper bounds from fixed C=3 and the two window sets.
    max_offers = {'unified': 3 * 23, 'compat': 3 * 12}
    assert worst['offered'] == max_offers['unified'] == 69
    assert worst['base_cost'] == 45920
    assert worst['fixed_history_cost'] == 612
    assert worst['reads_sum'] == 414
    assert worst['compare_without_128_reserve'] == 483
    assert worst['formation_reserve_128_per_offer'] == 8832
    assert worst['compare_cost'] == 9315
    assert worst['required_total'] == 55847
    assert worst['status'] == 'CREDIT_REJECT'
    assert worst['over_grant'] == 2599
    assert worst['recorded_cost'] == 46532
    assert scenarios['unified_absent']['status'] == 'COMMIT'
    assert scenarios['unified_absent']['required_total'] == 49703
    assert scenarios['compat_nul']['status'] == 'COMMIT'
    assert scenarios['compat_nul']['required_total'] == 41771

    # The fixed-grant failure is not the old test-only base+fixed below-grant
    # case: base+fixed < GRANT here, and the 128 reservation alone exceeds the
    # remaining headroom.
    base_fixed = worst['base_cost'] + worst['fixed_history_cost']
    assert base_fixed == 46532 < grant
    assert worst['headroom_after_base_and_fixed'] == 6716
    assert worst['formation_reserve_128_per_offer'] == 8832 > 6716
    # Without the 128 reservation this boundary fits; with it, it does not.
    required_without_reserve = (worst['base_cost'] + worst['fixed_history_cost']
                                + worst['compare_without_128_reserve'])
    assert required_without_reserve == 47015 <= grant
    assert worst['required_total'] > grant

    # Test-only exact threshold negative control adjacent to the 128 boundary.
    w = boundary('unified', 0)
    threshold = worst['required_total']
    with patch.object(tr, 'GRANT', threshold - 1):
        _, t_low, *_ = tr.evolve_history(w, formation_trial=True)
        assert t_low.status == 'CREDIT_REJECT'
    with patch.object(tr, 'GRANT', threshold):
        after_ok, t_ok, *_ = tr.evolve_history(w, formation_trial=True)
        assert t_ok.status == 'COMMIT'
        assert after_ok.base.credit == 0

    result = {
        'task': 'U1_R_UNIFIED/D04_FORMATION_COST',
        'status': 'NEGATIVE_WORST_CASE_GRANT_EXCEEDED',
        'decision': 'STOP_AT_COUNTEREXAMPLE',
        'source_identity': {
            'transition_sha256': __import__('hashlib').sha256((P.parent / 'src/u1r/transition.py').read_bytes()).hexdigest(),
            'relations_sha256': __import__('hashlib').sha256((P.parent / 'src/u1r/relations.py').read_bytes()).hexdigest(),
            'resources_sha256': __import__('hashlib').sha256((P.parent / 'src/u1r/resources.py').read_bytes()).hexdigest(),
        },
        'fixed': {
            'GRANT': grant,
            'C': st.C,
            'FIXED_HISTORY_COST': tr.FIXED_HISTORY_COST,
            'FORMATION_PER_OFFER': tr.FORMATION_PER_OFFER,
            'windows_unified': 23,
            'windows_compat': 12,
        },
        'structural_bounds': {
            'max_active': st.C,
            'max_offered_unified': 3 * 23,
            'max_offered_compat': 3 * 12,
            'max_base_cost_input_present_unified': 45920,
            'max_reads_each_none_negative_report': 'reads are counted, not bounded here; lower bound uses at least 1 compare lookup per offered relation',
            'lower_bound_required_all_offered': 45920 + 612 + 69 * (1 + 128),
        },
        'boundary_comparison': {
            'base_plus_fixed': base_fixed,
            'headroom_after_base_and_fixed': worst['headroom_after_base_and_fixed'],
            'required_without_128_reserve': required_without_reserve,
            'required_with_128_reserve': worst['required_total'],
            'exact_threshold_minus_1': 'CREDIT_REJECT',
            'exact_threshold': 'COMMIT',
            'old_below_base_fixed_control_not_sufficient': True,
        },
        'scenarios': scenarios,
        'checks': {
            'legal_3_live_rows': 1,
            'scenarios_run': 4,
            'worst_69_offered_observed': 1,
            'fixed_grant_rejected': 1,
            'threshold_boundary_exact': 1,
            'observation_noninvasive_asserted': 4,
        },
        'boundary': ('Zero-natural synthetic legal boundary and archived-engine cost accounting only. '
                     'Shows current 128/offer reservation cannot fit fixed GRANT at legal 69-offer '
                     'unified boundary; full D04 microprogram/scratch/control cost remains unproved '
                     'and this result blocks claiming D04 cost closure. No physics/source/GRANT changed.'),
    }
    if len(sys.argv) == 2:
        pathlib.Path(sys.argv[1]).write_text(json.dumps(result, sort_keys=True, indent=2) + '\n')
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
