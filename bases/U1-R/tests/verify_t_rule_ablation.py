"""Zero-natural counterfactual: freeze the 3 T and 3 rule trits in the G1 48-law.

Test-only perturbation of the input-law result in memory on fixed archived G1
windows.  It changes no source, checkpoint, public step, budget or natural run;
no candidate is proposed.  The question is whether dynamic T/rule bits are
load-bearing for the already recorded first-fill production.
"""
import json
import pathlib
import sys
from unittest.mock import patch

P = pathlib.Path(__file__).resolve().parent
ROOT = P.parents[2]
sys.path.insert(0, str(P))
from verify_expression_formation import archive, roots, signature
import u1r
from u1r import state as st, physics as ph

if not __debug__:
    raise RuntimeError('assertions required')


def run_arm(groups, freeze=None):
    original = ph.widened
    wrapper = None
    if freeze is not None:
        def wrapper(cells, token):
            out = original(cells, token)
            # 0..41 = 3x14 local sector trits; 42..47 = T[3] + rule[3].
            return out[:42] + (freeze,) * 6
    records = {}
    for key, rs in groups.items():
        w = roots(rs)
        base = w
        sigs = set()
        t_changes = r_changes = active_slot_ticks = 0
        if freeze is None:
            for ref in rs:
                before = w.base.rows
                n, e = u1r.step(w)
                for j in range(st.C):
                    b = before[j][st.M + 42:st.M + 48]
                    a = n.base.rows[j][st.M + 42:st.M + 48]
                    if b != a:
                        active_slot_ticks += 1
                        if b[:3] != a[:3]:
                            t_changes += 1
                        if b[3:] != a[3:]:
                            r_changes += 1
                sigs |= signature(e)
                w = n
        else:
            with patch.object(ph, 'widened', wrapper):
                for ref in rs:
                    n, e = u1r.step(w)
                    sigs |= signature(e)
                    w = n
        final_live = sum(r[st.S] == 2 for r in w.base.rows)
        records[key] = {
            'signatures': sigs,
            'base_live': final_live,
            'after_live': final_live,
            'base_t_changes': t_changes,
            'base_rule_changes': r_changes,
            'base_active_slot_ticks': active_slot_ticks,
        }
    return records


def compare(base, variant):
    rows = []
    base_sig_total = variant_sig_total = lost = gained = kept = 0
    for key, b in base.items():
        v = variant[key]
        bs, vs = b['signatures'], v['signatures']
        row = {
            'key': list(key),
            'base_signatures': len(bs),
            'variant_signatures': len(vs),
            'kept': len(bs & vs),
            'lost': len(bs - vs),
            'gained': len(vs - bs),
            'base_live': b['base_live'],
            'variant_live': v['after_live'],
            'lost_signatures': [list(x) for x in sorted(bs - vs)],
            'gained_signatures': [list(x) for x in sorted(vs - bs)],
        }
        if bs != vs or b['base_live'] != v['after_live']:
            rows.append(row)
        base_sig_total += len(bs)
        variant_sig_total += len(vs)
        kept += len(bs & vs)
        lost += len(bs - vs)
        gained += len(vs - bs)
    return rows, {
        'base_signature_sum': base_sig_total,
        'variant_signature_sum': variant_sig_total,
        'kept': kept,
        'lost': lost,
        'gained': gained,
        'base_live_sum': sum(x['base_live'] for x in base.values()),
        'variant_live_sum': sum(x['after_live'] for x in variant.values()),
    }


def main():
    groups, raw_gzip, raw_plain = archive('G1')
    baseline = run_arm(groups, None)
    variants = {'noop_original_return': {'freeze': None, 'same_exact': True}}
    arms = {'freeze_T0_R0': 0, 'freeze_T1_R1': 1, 'freeze_T2_R2': 2}
    tables = {}
    for name, val in arms.items():
        variant = run_arm(groups, val)
        rows, totals = compare(baseline, variant)
        tables[name] = {
            'freeze_value': val,
            'totals': totals,
            'changed_windows': len(rows),
            'windows': rows,
        }
        assert totals['base_signature_sum'] == 19
        assert totals['base_live_sum'] == 10
    # Patch identity control: running through the patch wrapper with original
    # logic would be tautological, so assert the untouched baseline itself is
    # stable across a second run.
    baseline2 = run_arm(groups, None)
    assert all(baseline[k]['signatures'] == baseline2[k]['signatures']
               for k in baseline)
    assert sum(len(baseline[k]['signatures']) for k in baseline) == 19
    assert sum(baseline[k]['base_live'] for k in baseline) == 10
    assert sum(baseline[k]['base_t_changes'] for k in baseline) > 0
    assert sum(baseline[k]['base_rule_changes'] for k in baseline) > 0
    t_changes = sum(x['base_t_changes'] for x in baseline.values())
    r_changes = sum(x['base_rule_changes'] for x in baseline.values())
    active_ticks = sum(x['base_active_slot_ticks'] for x in baseline.values())
    result = {
        'task': 'U1_R_UNIFIED/T_RULE_LOAD_BEARING_ABLATION',
        'status': 'COUNTERFACTUAL_DIAGNOSTIC_ONLY',
        'decision': 'DO_NOT_ADJUST_T_RULE_WITHOUT_TARGETED_COUNTEREXAMPLE',
        'input_commit': '38577b24f293277aa5e8b9b217251dde58411b5c',
        'archive_sha256': {'gzip': raw_gzip, 'raw': raw_plain},
        'source_identity': {
            'physics_sha256': __import__('hashlib').sha256((P.parent / 'src/u1r/physics.py').read_bytes()).hexdigest(),
            'state_sha256': __import__('hashlib').sha256((P.parent / 'src/u1r/state.py').read_bytes()).hexdigest(),
            'transition_sha256': __import__('hashlib').sha256((P.parent / 'src/u1r/transition.py').read_bytes()).hexdigest(),
        },
        'fixed_inputs': {
            'windows': 40,
            'ticks_per_window': 8,
            'fixed_response_to_T_rule_freezing': 'input-law output positions 42..47 overwritten with constant v',
            'note': 'Test-only wrapper around frozen physics.widened; no source/GRANT/checkpoint/natural authorization.',
        },
        'baseline': {
            'window_signature_sum': 19,
            'live_sum': 10,
            'active_slot_ticks': active_ticks,
            'ticks_with_T_change': t_changes,
            'ticks_with_rule_change': r_changes,
        },
        'variants': tables,
        'checks': {
            'baseline_repeat_exact': 1,
            'baseline_signature_sum_19': 1,
            'baseline_live_sum_10': 1,
            'T_and_rule_change_observed': 1,
            'freeze0_lost_all_19': tables['freeze_T0_R0']['totals']['kept'] == 0,
        },
        'boundary': ('Fixed archived 40x8 G1 windows; test-only freezing of T/rule bits '
                     'in memory. Shows current production depends on dynamic T/rule bits; '
                     'does not prove optimality of the current 6 bits or close open-ended evolution. '
                     'No candidate/source/physics/GRANT/natural change.'),
    }
    assert tables['freeze_T0_R0']['totals']['kept'] == 0
    assert tables['freeze_T0_R0']['totals']['lost'] == 19
    assert tables['freeze_T0_R0']['totals']['base_live_sum'] == 10
    if len(sys.argv) == 2:
        pathlib.Path(sys.argv[1]).write_text(json.dumps(result, sort_keys=True, indent=2) + '\n')
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
