#!/usr/bin/env python3
"""A-side independent check of MCL1 new-clear reset attribution (D R8).

Recomputes, for the 191 fixed MCL1 choices, each new cleared material key's
frozen _latent_history outcome and verifies:
  * 71 occurrences in 18 events are material_retention_changed;
  * 1062 occurrences in 167 events are HALT(S=3) -> LIVE(S=2) status resets;
  * no other reset cause; per-event counts match D's published R8 sidecar.
No native transition is executed.
"""
import argparse, collections, gzip, hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCHIVE_DEFAULT = Path('/root/uh2_origin200_run_20261228_03/archive')
DS_GZ_SHA = 'c8c930cb796df7de0124ca156e2bc5b17e4b089f470b341ca7df2bc9b08e062c'
DS_RAW_SHA = '3e329c3ed4fd4d972bc16fcb64ed1266d4ea8f9a0f466005a7f8eeea6bbc9b09'
R8_RESULT_SHA = '9507e472e05a3724f3bd4ad851cb872028837ece4fbe4ffd18ad1b24b0e0b7f6'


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
    ap.add_argument('--r8-result', type=Path, default=HERE / 'd_uh2_mcl1_r8_entry_result.json')
    ap.add_argument('--archive', type=Path, default=ARCHIVE_DEFAULT)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    if sha(args.ds.read_bytes()) != DS_GZ_SHA:
        raise RuntimeError('D MCL sidecar gz SHA mismatch')
    ds_raw = gzip.decompress(args.ds.read_bytes())
    if sha(ds_raw) != DS_RAW_SHA:
        raise RuntimeError('D MCL sidecar raw SHA mismatch')
    if sha(args.r8_result.read_bytes()) != R8_RESULT_SHA:
        raise RuntimeError('D R8 result SHA mismatch')
    D = json.loads(ds_raw)
    R8 = json.loads(args.r8_result.read_bytes())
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
        raw = gzip.decompress(gz)
        if len(gz) != ent['bytes'] or sha(gz) != ent['sha256'] or sha(raw) != ent['raw_sha256']:
            raise RuntimeError('event hash mismatch ' + str(t))
        e = json.loads(raw)
        if e.get('tick') != t - 1:
            raise RuntimeError('tick mismatch ' + str(t))
        event_cache[t] = e
        return e

    eff = uh._effective_reads
    causes = collections.Counter()
    case_events = collections.Counter()
    status_pairs = collections.Counter()
    per_event = []
    bad = []
    sys.setprofile(guard)
    try:
        for t in sorted(choices):
            e = load_event(t)
            X = tuple(map(tuple, e['pre_rel']))
            H = tuple(map(tuple, e['history_before']))
            dm = {(j, k): (h, x) for j, k, h, x in diff(H, X)}
            active = tuple(j for j, row in enumerate(X) if row[st.S] in (2, 3))
            occ = tuple(j for j, row in enumerate(X) if row[st.S])
            rels = [rel.derive(X, j, k, t - 1, occ, active)
                    for j in active for k in range(0, 92, 4)]
            rels = tuple(sorted((r for r in rels if r is not None), key=lambda r: (r.actor, r.address)))
            el = tuple(r for r in rels if r.writes and (eff(r) & dm.keys()))
            _, _, _, _, _, part, pv, mat, look, matc = _prepare_composition(X, el)
            if matc != 0:
                raise RuntimeError('unexpected material cost')
            _, _, ac, _, _, _, _, _, status = _compose_ub1(X, part, pv, mat, tuple(look), t - 1)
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
            ev_causes = collections.Counter()
            for j, k in new_clears:
                if H2[j][k] != HH[j][k]:
                    cause = 'material_retention_changed'
                elif H[j][st.S] == 3 and X[j][st.S] == 2:
                    cause = 'status_change'
                    status_pairs['H3_X2'] += 1
                else:
                    cause = 'other'
                    bad.append([t, j, k, H[j][st.S], X[j][st.S], H2[j][k], HH[j][k]])
                causes[cause] += 1
                ev_causes[cause] += 1
            for cause, n in ev_causes.items():
                if cause in ('material_retention_changed', 'status_change'):
                    case_events[cause] += 1
            per_event.append({'step': t, 'choice': chosen, 'causes': {k: v for k, v in sorted(ev_causes.items()) if v}})
    finally:
        sys.setprofile(None)
    if native or bad:
        raise RuntimeError('check failed ' + json.dumps({'native': native, 'bad': bad[:3]}))
    if dict(causes) != R8['clear_causes'] or dict(status_pairs) != R8['reset_status_pairs']:
        raise RuntimeError('D R8 cause mismatch')
    if per_event != R8['per_event']:
        raise RuntimeError('D R8 per_event mismatch')
    if not (causes['material_retention_changed'] == 71 and causes['status_change'] == 1062 and
            case_events['material_retention_changed'] == 18 and case_events['status_change'] == 167 and
            'other' not in causes):
        raise RuntimeError('unexpected totals')
    out = {
        'schema': 'A_UH2_MCL1_RESET_CHECK_V1',
        'd_mcl_sidecar_gz_sha256': DS_GZ_SHA,
        'd_mcl_sidecar_uncompressed_sha256': DS_RAW_SHA,
        'd_r8_result_sha256': R8_RESULT_SHA,
        'events_checked': len(choices),
        'clear_causes': dict(causes),
        'affected_events_by_cause': dict(case_events),
        'reset_status_pairs': dict(status_pairs),
        'per_event_matches_d_r8': per_event == R8['per_event'],
        'other_causes': bad,
        'native_calls': native,
    }
    args.out.write_text(json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
