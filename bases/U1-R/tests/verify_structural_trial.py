"""Evaluate private SR-01 direct-rule-inheritance candidate on fixed sealed windows."""
import collections
import gzip
import hashlib
import json
import pathlib
import sys

P = pathlib.Path(__file__).resolve().parent
ROOT = P.parents[2]
sys.path.insert(0, str(P))
sys.path.insert(0, str(P.parent / 'src'))
from u1r import structural_trial as stc
from u1r import transition as tr
from u1r.observe import observe_history
from verify_unified import archive, st, u1r, fillid
assert __debug__


def sig(e):
    return {(e['tick'], *x) for x in fillid(e)}


def root(rs):
    a = rs[0]
    w = u1r.World.from_base(st.World(a['profile'], tuple(map(tuple, a['history'])),
                                     a['tick'], tuple(r['token'] for r in rs)))
    assert w.digest() == a['before']
    return w


def formation_groups():
    p = ROOT / 'artifacts/U1_R_UNIFIED/formation_integration_world.jsonl.gz'
    raw = gzip.decompress(p.read_bytes())
    d = collections.defaultdict(list)
    for line in raw.splitlines():
        r = json.loads(line)
        d[(r['label'], *r['key'])].append(r['event'])
    return d, hashlib.sha256(p.read_bytes()).hexdigest(), hashlib.sha256(raw).hexdigest()


def ref_step(w, trial, reverse=False):
    if not trial:
        return u1r.step(w, reverse)
    n, *trace = tr.evolve_history(w, reverse, formation_trial=True)
    return n, observe_history(w, n, trace)


def cand_step(w, trial, reverse=False):
    n, *trace = stc.evolve_history(w, reverse, formation_trial=trial)
    return n, observe_history(w, n, trace)


def main(out):
    # Check pure baseline law equals public frozen widened law on fixed samples.
    import random
    rng = random.Random(20261223)
    law_checks = 0
    law_candidate_differences = 0
    for _ in range(256):
        cells = tuple(rng.randrange(3) for _ in range(48))
        tok = rng.randrange(0x110000)
        if 0xd800 <= tok <= 0xdfff:
            tok = 0x41
        base = stc.baseline_widened(cells, tok)
        assert base == __import__('u1r.physics', fromlist=['widened']).widened(cells, tok)
        if base != stc.candidate_widened(cells, tok):
            law_candidate_differences += 1
        law_checks += 1
    g, gz, gr = archive('G1')
    f, fz, fr = formation_groups()
    checks = collections.Counter()
    totals = collections.defaultdict(collections.Counter)
    dedup = collections.defaultdict(lambda: {'baseline': set(), 'candidate': set()})
    ordinary_formation = collections.Counter()
    ordinary_formation_windows = []
    divergence = []
    windows = []
    for label, groups, trial in [('default', g, False), ('formation', f, True)]:
        for key, rs in groups.items():
            bw = cw = root(rs)
            ow = root(rs) if label == 'formation' else None
            bs = set(); cs = set(); osig = set(); neq = 0; rfail = 0
            first = None
            for ref in rs:
                if ow is not None:
                    ow, o_event = u1r.step(ow)
                    osig |= sig(o_event)
                b_after, b_event = ref_step(bw, trial)
                c_after, c_event = cand_step(cw, trial)
                cr_after, cr_event = cand_step(cw, trial, True)
                assert set(b_event) <= set(ref)
                assert st.enc(b_event) == st.enc({k: ref[k] for k in b_event})
                assert c_after == cr_after
                assert st.enc(c_event) == st.enc(cr_event)
                assert u1r.World.restore(c_after.checkpoint()) == c_after
                assert u1r.World.restore(cr_after.checkpoint()) == cr_after
                bs |= sig(b_event); cs |= sig(c_event)
                checks['baseline_archive_exact'] += 1
                checks['candidate_ticks'] += 1
                checks['candidate_reverse_state_equal'] += 1
                checks['candidate_reverse_equal'] += 1
                checks['candidate_restore'] += 1
                checks['candidate_reverse_restore'] += 1
                if st.enc(c_event) != st.enc(b_event):
                    neq += 1
                    if first is None:
                        first = {'label': label, 'key': list(key), 'tick': b_event['tick']}
                checks['baseline_ticks'] += 1
                bw, cw = b_after, c_after
            t = totals[label]
            t['windows'] += 1
            t['baseline_signatures'] += len(bs)
            t['candidate_signatures'] += len(cs)
            t['kept'] += len(bs & cs)
            t['lost'] += len(bs - cs)
            t['gained'] += len(cs - bs)
            t['different_event_ticks'] += neq
            t['baseline_live'] += sum(r[st.S] == 2 for r in bw.base.rows)
            t['candidate_live'] += sum(r[st.S] == 2 for r in cw.base.rows)
            dedup[label]['baseline'] |= bs
            dedup[label]['candidate'] |= cs
            ordinary_kept = ordinary_lost = ordinary_gained = None
            if ow is not None:
                ordinary_formation['windows'] += 1
                ordinary_formation['baseline_signatures'] += len(osig)
                ordinary_formation['candidate_signatures'] += len(cs)
                ordinary_kept = len(osig & cs)
                ordinary_lost = len(osig - cs)
                ordinary_gained = len(cs - osig)
                ordinary_formation['kept'] += ordinary_kept
                ordinary_formation['lost'] += ordinary_lost
                ordinary_formation['gained'] += ordinary_gained
                ordinary_formation['baseline_live'] += sum(r[st.S] == 2 for r in ow.base.rows)
                ordinary_formation_windows.append({'label': label, 'key': list(key),
                    'ordinary_baseline_signatures': len(osig),
                    'candidate_signatures': len(cs), 'kept': ordinary_kept,
                    'lost': ordinary_lost, 'gained': ordinary_gained})
            if neq:
                divergence.append(first)
            windows.append({'label': label, 'key': list(key), 'baseline_signatures': len(bs),
                            'candidate_signatures': len(cs), 'kept': len(bs & cs),
                            'lost': sorted(list(x) for x in bs - cs),
                            'gained': sorted(list(x) for x in cs - bs),
                            'different_event_ticks': neq,
                            'baseline_live': sum(r[st.S] == 2 for r in bw.base.rows),
                            'candidate_live': sum(r[st.S] == 2 for r in cw.base.rows),
                            **({} if ow is None else {
                                'ordinary_baseline_signatures': len(osig),
                                'vs_ordinary_kept': ordinary_kept,
                                'vs_ordinary_lost': ordinary_lost,
                                'vs_ordinary_gained': ordinary_gained})})
    # aggregate old capabilities: per-window summed unique signatures, plus 920-tick dedup
    base_lost = sum(v['lost'] for v in totals.values())
    base_kept = sum(v['kept'] for v in totals.values())
    base_sig = sum(v['baseline_signatures'] for v in totals.values())
    dedup_summary = {}
    all_base = set(); all_cand = set()
    for label in ('default', 'formation'):
        b = dedup[label]['baseline']; c = dedup[label]['candidate']
        all_base |= b; all_cand |= c
        dedup_summary[label] = {
            'baseline': len(b), 'candidate': len(c),
            'kept': len(b & c), 'lost': len(b - c), 'gained': len(c - b)}
    dedup_summary['all_920'] = {
        'baseline': len(all_base), 'candidate': len(all_cand),
        'kept': len(all_base & all_cand), 'lost': len(all_base - all_cand),
        'gained': len(all_cand - all_base)}
    status = 'REJECTED_OLD_CAPABILITY_LOSS' if base_lost else (
        'EQUIVALENCE_ONLY' if not any(v['different_event_ticks'] for v in totals.values()) else 'STRUCTURAL_DIFF')
    result = {
        'schema': 'u1r-structural-trial-v3',
        'candidate': stc.VERSION,
        'status': status,
        'checks': dict(checks),
        'law_baseline_checks': law_checks,
        'law_candidate_differences': law_candidate_differences,
        'signature_counting': ('summary and old_signature_total/kept/lost are per-window '
                               'sums of window-unique signatures; profiles/windows may repeat '
                               'the same physical signature. deduplicated is the 920-tick union.'),
        'summary': {k: dict(v) for k, v in totals.items()},
        'old_signature_total': base_sig,
        'kept': base_kept,
        'lost': base_lost,
        'deduplicated': dedup_summary,
        'formation_protocol': {
            'archived_reference_stream': 'formation_trial=True (formation reference stream)',
            'archived_reference_baseline_signatures': totals['formation']['baseline_signatures'],
            'ordinary_baseline': dict(ordinary_formation),
            'ordinary_windows': ordinary_formation_windows,
        },
        'divergence_samples': divergence[:20],
        'windows': windows,
        'source_sha256': {
            'structural_trial.py': hashlib.sha256((P.parent / 'src/u1r/structural_trial.py').read_bytes()).hexdigest(),
            'physics.py': hashlib.sha256((P.parent / 'src/u1r/physics.py').read_bytes()).hexdigest(),
            'transition.py': hashlib.sha256((P.parent / 'src/u1r/transition.py').read_bytes()).hexdigest(),
            'relations.py': hashlib.sha256((P.parent / 'src/u1r/relations.py').read_bytes()).hexdigest(),
        },
        'archive': {'G1_gzip': gz, 'G1_raw': gr, 'formation_gzip': fz, 'formation_raw': fr},
        'boundary': ('SR-01 only changes rule donor inheritance in private input law; '
                     'frozen U1/main/public step unchanged. Fixed sealed windows only, no natural run.'),
    }
    out.write_text(json.dumps(result, sort_keys=True, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'windows'}, sort_keys=True, indent=2))


if __name__ == '__main__':
    assert len(sys.argv) == 2
    main(pathlib.Path(sys.argv[1]))
