"""Verify private u1r.packed_trial candidate on sealed G1 + formation events."""
import collections
import hashlib
import json
import pathlib
import sys

P = pathlib.Path(__file__).resolve().parent
ROOT = P.parents[2]
sys.path.insert(0, str(P))
sys.path.insert(0, str(P.parent / 'src'))
from u1r import packed_trial as pt
from u1r import transition as tr
from u1r.observe import observe_history
from verify_unified import archive, st, u1r
from verify_word_competition import formation_archive, root

assert __debug__

def replay_ref(w, trial, reverse=False):
    if not trial:
        n, e = u1r.step(w, reverse)
        return n, e
    n, *trace = tr.evolve_history(w, reverse, formation_trial=True)
    return n, observe_history(w, n, trace)

def replay_cand(w, trial, reverse=False, stats=None):
    n, *trace = pt.evolve_history(w, reverse, formation_trial=trial, stats=stats)
    return n, observe_history(w, n, trace)

def main(out):
    checks = collections.Counter()
    maxima = collections.Counter()
    records = []
    g, z, r = archive('G1')
    f, fz, fr = formation_archive()
    for label, groups, trial in [('default', g, False), ('formation', f, True)]:
        for key, rs in groups.items():
            w = root(rs)
            items = []
            for ref in rs:
                fstats, rstats = {}, {}
                base, event = replay_ref(w, trial)
                assert st.enc(event) == st.enc({k: ref[k] for k in event})
                n, e = replay_cand(w, trial, stats=fstats)
                rn, re = replay_cand(w, trial, True, stats=rstats)
                assert (n, e) == (base, event) == (rn, re)
                assert fstats == rstats
                assert u1r.World.restore(n.checkpoint()) == n
                checks[label + '_exact'] += 1
                checks['reverse_restore'] += 1
                for k, v in fstats.items():
                    maxima[k] = max(maxima[k], v)
                items.append({'tick': e['tick'], 'event_sha256': hashlib.sha256(st.enc(e)).hexdigest(),
                              'stats_forward': fstats, 'stats_reverse': rstats})
                w = n
            records.append({'label': label, 'key': key, 'records': items})
    # Worst-case legal boundary with fixed GRANT remains credit-reject.
    from verify_formation_cost import boundary
    w = boundary('unified', 0)
    n, e = replay_cand(w, True)
    assert e['status'] == 'CREDIT_REJECT' and len(e['offered']) == 69
    assert e['cost'] == 46532 and n.base.credit == 6716 and n.base.rows == e['pre_rel']
    checks['fixed_grant_69_credit_reject'] += 1
    # No-op old public entry remains byte-identical / not imported into it.
    # Writer-side static check: default __init__ still imports transition.evolve_history.
    init_text = (P.parent / 'src/u1r/__init__.py').read_text()
    assert 'from .transition import evolve_history' in init_text
    checks['default_public_unchanged'] += 1
    result = {
        'schema': 'u1r-packed-trial-v1',
        'status': 'EQUIVALENCE_ONLY_NO_NEW_CAPABILITY' if all(
            k in checks for k in ('default_exact', 'formation_exact')) else 'FAIL',
        'checks': dict(checks),
        'maxima': dict(maxima),
        'source_sha256': {
            'packed_trial.py': hashlib.sha256((P.parent / 'src/u1r/packed_trial.py').read_bytes()).hexdigest(),
            'transition.py': hashlib.sha256((P.parent / 'src/u1r/transition.py').read_bytes()).hexdigest(),
            'relations.py': hashlib.sha256((P.parent / 'src/u1r/relations.py').read_bytes()).hexdigest(),
        },
        'archive': {'G1_gzip': z, 'G1_raw': r, 'formation_gzip': fz, 'formation_raw': fr},
        'boundary': ('Private u1r.packed_trial candidate preserves 320 default + 600 formation '
                     'sealed events and fixed-GRANT 69-offer rejection. Equivalent-only; no new '
                     'machine capability, Q/lineage closure, full cost/scratch proof, or natural run.'),
    }
    out.write_text(json.dumps(result, sort_keys=True, indent=2) + '\n')
    print(json.dumps(result, sort_keys=True, indent=2))

if __name__ == '__main__':
    assert len(sys.argv) == 2
    main(pathlib.Path(sys.argv[1]))
