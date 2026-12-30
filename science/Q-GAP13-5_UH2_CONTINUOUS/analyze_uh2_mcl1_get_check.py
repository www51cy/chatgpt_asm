#!/usr/bin/env python3
"""A-side independent check of D MCL1 fixed-fixture GET/history sidecar.

Uses only fixed archive events, frozen U1-R modules and D's published 191
choices; recomputes actual derived consumed GET and history_after, verifying
1133 new-cleared key occurrences are real GET and only 71 change H.
"""
import argparse, collections, gzip, hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCHIVE_DEFAULT = Path('/root/uh2_origin200_run_20261228_03/archive')
DS_GZ_SHA = 'c8c930cb796df7de0124ca156e2bc5b17e4b089f470b341ca7df2bc9b08e062c'
DS_RAW_SHA = '3e329c3ed4fd4d972bc16fcb64ed1266d4ea8f9a0f466005a7f8eeea6bbc9b09'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def diff(a, b):
    return [[j, k, v, w] for j, (r, s) in enumerate(zip(a, b))
            for k, (v, w) in enumerate(zip(r, s)) if v != w]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ds', type=Path, default=HERE / 'd_uh2_mcl1_independent_result.json.gz')
    ap.add_argument('--archive', type=Path, default=ARCHIVE_DEFAULT)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    if sha(args.ds.read_bytes()) != DS_GZ_SHA:
        raise RuntimeError('D sidecar gz SHA mismatch')
    raw = gzip.decompress(args.ds.read_bytes())
    if sha(raw) != DS_RAW_SHA:
        raise RuntimeError('D sidecar raw SHA mismatch')
    D = json.loads(raw)
    if D.get('status') != 'LIMITED_ACCEPTANCE_MCL1_FIXED_FIXTURE_ONLY' or len(D.get('choices', [])) != 191:
        raise RuntimeError('unexpected D sidecar')
    choices = {int(x['step']): x for x in D['choices']}

    sys.path.insert(0, str(ROOT / 'bases/U1-R/src'))
    from u1r import state as st, relations as rel, unified_history_v2 as uh
    from u1r.unified_basis_v1 import _prepare_composition, _compose_ub1
    from u1r.combination_v1 import _latent_history
    native = []
    def guard(frame, event, arg):
        if event == 'call' and '/u1r/' in frame.f_code.co_filename.replace('\\', '/'):
            n = frame.f_code.co_name
            if n.startswith(('step', 'advance', 'evolve', '_evolve', 'prepare')) or n in ('_successor', 'physical', '_physical', 'step_uh2', 'advance_uh2'):
                native.append(n)
                raise RuntimeError('native forbidden: ' + n)

    close_cache = {}
    event_cache = {}
    def load_event(t):
        if t in event_cache:
            return event_cache[t]
        n = (t - 1) // 128 + 1
        nm = f'event_{t:05d}.json.gz'
        d = args.archive / f'segment_{n:05d}'
        if n not in close_cache:
            cb = (d / 'CLOSE.json').read_bytes()
            c = json.loads(cb)
            if cb != canon(c) or c.get('schema') != 'UH2_RAW_SEGMENTS_V1' or c.get('segment') != n:
                raise RuntimeError('bad CLOSE ' + str(n))
            close_cache[n] = c
        ent = close_cache[n]['files'][nm]
        gz = (d / nm).read_bytes()
        raw_e = gzip.decompress(gz)
        if len(gz) != ent['bytes'] or sha(gz) != ent['sha256'] or sha(raw_e) != ent['raw_sha256']:
            raise RuntimeError('event hash mismatch ' + str(t))
        e = json.loads(raw_e)
        if e.get('tick') != t - 1:
            raise RuntimeError('tick mismatch ' + str(t))
        event_cache[t] = e
        return e

    counts = collections.Counter()
    examples = []
    mismatches = []
    sys.setprofile(guard)
    try:
        for t in sorted(choices):
            e = load_event(t)
            X = tuple(map(tuple, e['pre_rel']))
            H = tuple(map(tuple, e['history_before']))
            dm = {(j, k): (h, x) for j, k, h, x in diff(H, X)}
            active = tuple(j for j, row in enumerate(X) if row[st.S] in (2, 3))
            occ = tuple(j for j, row in enumerate(X) if row[st.S])
            rels = []
            gets = {}
            for j in active:
                for k in range(0, 92, 4):
                    aud = {}
                    r = rel.derive(X, j, k, t - 1, occ, active, audit=aud)
                    if r is not None:
                        rels.append(r)
                        gets[r] = {tuple(key) for key, _ in aud['consumed']}
            rels = tuple(sorted(rels, key=lambda r: (r.actor, r.address)))
            eff = uh._effective_reads
            el = tuple(r for r in rels if r.writes and (eff(r) & dm.keys()))
            _, nonmat, _, _, _, part, pv, mat, look, matc = _prepare_composition(X, el)
            if matc != 0:
                raise RuntimeError('unexpected material cost')
            Y, _, ac, _, _, _, _, _, status = _compose_ub1(X, part, pv, mat, tuple(look), t - 1)
            if status != 'COMMIT':
                raise RuntimeError('noncommit')
            clear = frozenset(key for r in ac for key in eff(r) if key in dm)
            HH, _ = _latent_history(H, X, dm, clear)
            chosen = choices[t]['choice']
            winners = [r for r in el for k, v in r.writes
                       if f'{k[0]}:{k[1]}' in chosen and chosen[f'{k[0]}:{k[1]}'] == v]
            ac2 = set(ac) | set(winners)
            clear2 = frozenset(key for r in ac2 for key in eff(r) if key in dm)
            H2, _ = _latent_history(H, X, dm, clear2)
            new_clears = set(clear2 - clear)
            new_rels = ac2 - set(ac)
            real_get = set().union(*(gets[r] for r in new_rels)) if new_rels else set()
            hist_keys = {(j, k) for j, k, *_ in diff(HH, H2)}
            if sorted([list(x) for x in new_clears & real_get]) != choices[t]['actual_GET_clears']:
                mismatches.append([t, 'actual_get_list'])
            if sorted([list(x) for x in new_clears - real_get]) != choices[t]['effective_only_clears']:
                mismatches.append([t, 'effective_only_list'])
            if diff(HH, H2) != choices[t]['history_diff']:
                mismatches.append([t, 'history_diff'])
            if len(winners) == 0:
                raise RuntimeError('winner reconstruction failed')
            counts['events'] += 1
            counts['new_accepted_relations'] += len(new_rels)
            counts['new_clears'] += len(new_clears)
            counts['new_clears_actual_get'] += len(new_clears & real_get)
            counts['new_clears_effective_only'] += len(new_clears - real_get)
            counts['new_clears_change_H'] += len(new_clears & hist_keys)
            counts['new_clears_change_H_actual_get'] += len(new_clears & hist_keys & real_get)
            counts['new_clears_change_H_effective_only'] += len((new_clears & hist_keys) - real_get)
            counts['new_clears_material'] += sum(1 for j, k in new_clears if st.M <= k < st.BORN)
            counts['new_clears_nonmaterial'] += sum(1 for j, k in new_clears if not (st.M <= k < st.BORN))
            if new_clears and len(examples) < 5:
                examples.append({
                    'step': t, 'choice': chosen, 'new_clears': len(new_clears),
                    'actual_GET': len(new_clears & real_get),
                    'clears_changing_H': len(new_clears & hist_keys),
                    'history_diff_count': len(diff(HH, H2)),
                })
    finally:
        sys.setprofile(None)
    if mismatches or native:
        raise RuntimeError('check mismatch ' + json.dumps(mismatches[:5]))
    if counts['new_clears'] != 1133 or counts['new_clears_actual_get'] != 1133 or counts['new_clears_change_H'] != 71:
        raise RuntimeError('unexpected totals ' + json.dumps(dict(counts)))
    out = {
        'schema': 'A_UH2_MCL1_GET_CHECK_V1',
        'd_sidecar_gz_sha256': DS_GZ_SHA,
        'd_sidecar_uncompressed_sha256': DS_RAW_SHA,
        'events_checked': counts['events'],
        'mismatches': mismatches,
        'counts': dict(counts),
        'examples': examples,
        'native_calls': native,
    }
    args.out.write_text(json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
