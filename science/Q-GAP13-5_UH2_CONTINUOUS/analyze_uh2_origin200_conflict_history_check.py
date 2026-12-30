#!/usr/bin/env python3
"""A zero-native check of latent history differences in fixed pre_rel snapshots.

Independently recomputes frozen offered/eligible/accepted outcomes, single-relation
removal history effects, and minimal conflict-arbitration history/cost effects on
the D-certified 270 event steps. Uses the frozen U1-R modules and production
archive only; no native transition is executed.
"""
import argparse, collections, gzip, hashlib, itertools, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCHIVE_DEFAULT = Path('/root/uh2_origin200_run_20261228_03/archive')
V2_SHA = 'ceea29cecdeb0d6882d3762ffcdd9cc938dddf7d090460978ad13fe43915ff67'
RECOMP_SHA = 'd138adb5d834c475d61a766d19e6b6d560fc4ea589fb250a0c40508087dde025'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def diff(a, b):
    return [[j, k, v, w] for j, (r, s) in enumerate(zip(a, b)) for k, (v, w) in enumerate(zip(r, s)) if v != w]


def field_diff(a, b):
    return [[0, k, a[0][k], b[0][k]] for k in range(len(a[0])) if a[0][k] != b[0][k]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--v2-result', type=Path, default=HERE / 'a_uh2_origin200_v20_40001_cell_causality_v2_result.json')
    ap.add_argument('--recomp-result', type=Path, default=HERE / 'a_uh2_origin200_conflict_recomposition_result.json')
    ap.add_argument('--archive', type=Path, default=ARCHIVE_DEFAULT)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    if sha(args.v2_result.read_bytes()) != V2_SHA:
        raise RuntimeError('v2 result SHA mismatch')
    if sha(args.recomp_result.read_bytes()) != RECOMP_SHA:
        raise RuntimeError('recomposition result SHA mismatch')
    V = json.loads(args.v2_result.read_bytes())
    R = json.loads(args.recomp_result.read_bytes())

    sys.path.insert(0, str(ROOT / 'bases/U1-R/src'))
    from u1r import state as st, relations as rel, unified_history_v2 as uh
    from u1r.unified_basis_v1 import _prepare_composition, _compose_ub1
    from u1r.combination_v1 import _latent_history

    steps = set()
    for k in ('change_writer_census', 'supply_step_groups', 'hole_pre_p0_events', 'inactive_child_write_offers'):
        steps.update(x['step'] for x in V['child'][k])
    steps.update(x['step'] for x in V['firstfill_relations'])
    for k in ('pointer_rejected_events', 'supply_rejected_events'):
        steps.update(x['step'] for x in V['p0']['upstream_control_competition'][k])
    steps = sorted(steps)
    if steps != R['validation']['event_steps'] or len(steps) != 270:
        raise RuntimeError('270 event step list mismatch')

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

    def snapshot(X, H, dm, el, tick):
        _, nonmat, nontern, invalid, rej, part, pv, mat, look, cc = _prepare_composition(X, el)
        Y, attempt, commit, _, _, _, _, _, status = _compose_ub1(X, part, pv, mat, look, tick)
        clear = set().union(*(uh._effective_reads(r) & dm.keys() for r in commit)) if commit else set()
        HH, ret = _latent_history(H, X, dm, clear)
        return Y, tuple(commit), status, HH, ret, clear, cc

    def ri(r):
        return dict(actor=r.actor, address=r.address, kind=r.kind, word=r.word, reads=r.reads, writes=r.writes)

    # Frozen recomposition must reproduce all 270 original events exactly.
    native = []
    def guard(fr, event, arg):
        if event == 'call' and '/u1r/' in fr.f_code.co_filename.replace('\\', '/'):
            n = fr.f_code.co_name
            if n.startswith(('step', 'advance', 'evolve', '_evolve', 'prepare')) or n in ('_successor', 'physical', '_physical', 'step_uh2', 'advance_uh2'):
                native.append(n)
                raise RuntimeError('native forbidden: ' + n)

    single = collections.Counter()
    hist = collections.Counter()
    mini = collections.Counter()
    witnesses = []
    Aconf = {x['step']: x for x in R['minimal_conflict_resolution']['events']}
    sys.setprofile(guard)
    try:
        for t in steps:
            e = load_event(t)
            X = tuple(map(tuple, e['pre_rel']))
            H = tuple(map(tuple, e['history_before']))
            tick = t - 1
            active = tuple(j for j, r in enumerate(X) if r[st.S] in (2, 3))
            occ = tuple(j for j, r in enumerate(X) if r[st.S])
            rels = tuple(sorted(
                (r for j in active for k in range(0, 92, 4)
                 if (r := rel.derive(X, j, k, tick, occ, active)) is not None),
                key=lambda r: (r.actor, r.address)))
            if canon([ri(r) for r in rels]) != canon(e['offered']):
                raise RuntimeError('offered mismatch ' + str(t))
            dm = {(j, k): (v, w) for j, k, v, w in diff(H, X)}
            eff = {r: uh._effective_reads(r) for r in rels}
            cost = {r: 1 + len(eff[r]) for r in rels}
            el = tuple(r for r in rels if r.writes and eff[r] & dm.keys())
            if canon([ri(r) for r in el]) != canon(e['activated']):
                raise RuntimeError('eligible mismatch ' + str(t))
            Y, ac, status, HH, ret, clear, cc = snapshot(X, H, dm, el, tick)
            aset = set(ac)
            if status != 'COMMIT' or canon([ri(r) for r in ac]) != canon(e['accepted']):
                raise RuntimeError('accepted mismatch ' + str(t))
            if canon(Y) != canon(e['image']['world']['base']['rows']):
                raise RuntimeError('row mismatch ' + str(t))
            if canon(HH) != canon(e['history_after']) or canon(ret) != canon(e['latent_retained']):
                raise RuntimeError('history mismatch ' + str(t))
            if sum(cost.values()) != e['compare_cost'] or cc != e['composition_cost_charged'] or cc != 0:
                raise RuntimeError('cost mismatch ' + str(t))

            for r in rels:
                if r not in el:
                    cat = 'inactive'
                    Y2, ac2, st2, HH2, ret2, clear2, cc2 = Y, ac, status, HH, ret, clear, cc
                else:
                    Y2, ac2, st2, HH2, ret2, clear2, cc2 = snapshot(X, H, dm, tuple(x for x in el if x != r), tick)
                    cat = 'accepted' if r in aset else 'rejected'
                if st2 != 'COMMIT':
                    raise RuntimeError('noncommit removal ' + str(t))
                row = Y2 != Y
                hc = HH2 != HH
                added = len(set(ac2) - aset)
                if cat == 'inactive':
                    single['inactive'] += 1
                elif cat == 'accepted':
                    single['accepted_rows_changed' if row else 'accepted_rows_equal'] += 1
                else:
                    if added:
                        single['rejected_relief'] += 1
                        single['rejected_relief_rows_changed'] += row
                    else:
                        single['rejected_still_blocked'] += 1
                if hc:
                    hist[cat + '_history_changed'] += 1
                if not row and hc:
                    hist[cat + '_rows_equal_history_changed'] += 1
                    if len(witnesses) < 12:
                        witnesses.append(dict(step=t, removed=dict(actor=r.actor, address=r.address, kind=r.kind, word=list(r.word)),
                                              category=cat, row_diff=field_diff(Y, Y2), history_diff=diff(HH, HH2)))
                if not row and not hc:
                    hist[cat + '_rows_and_history_equal'] += 1

            if t not in Aconf:
                continue
            cf = tuple(tuple(k) for k in Aconf[t]['conflict_fields'])
            if tuple(sorted(cf)) != tuple(sorted(tuple(k) for k in e['conflict'])):
                raise RuntimeError('conflict fields mismatch ' + str(t))
            groups = {k: collections.Counter(v for r in el for key, v in r.writes if key == k) for k in cf}
            options = []
            for vv in itertools.product(*(sorted(groups[k]) for k in cf)):
                choose = dict(zip(cf, vv))
                lose = tuple(r for r in el if any(k in choose and choose[k] != v for k, v in r.writes))
                left = tuple(r for r in el if r not in lose)
                Y2, ac2, st2, HH2, ret2, clear2, cc2 = snapshot(X, H, dm, left, tick)
                if st2 != 'COMMIT' or cc2 != 0:
                    raise RuntimeError('illegal minimal arbitration candidate')
                options.append((len(lose), sum(cost[r] for r in lose), Y2, HH2, clear2, choose, ac2))
            n = min(o[0] for o in options)
            mini['choices'] += len(options)
            mins = [o for o in options if o[0] == n]
            if len(mins) > 1:
                mini['tied_events'] += 1
            mini['removed_one_per_event'] += n
            mini['min_hypothetical_compare_one_per_event'] += min(o[1] for o in mins)
            mini['max_hypothetical_compare_one_per_event'] += max(o[1] for o in mins)
            for rem, rcost, Y2, HH2, clear2, choose, ac2 in mins:
                row = Y2 != Y
                hc = HH2 != HH
                child = any(j == 1 and st.M <= k < st.BORN for j, k, *_ in diff(Y, Y2))
                mini['outcomes'] += 1
                mini['removed_across_alternatives'] += rem
                mini['hypothetical_compare_excluded_across_alternatives'] += rcost
                mini['row_changed'] += row
                mini['p0_changed'] += Y2[0][st.P0] != Y[0][st.P0]
                mini['r0_changed'] += Y2[0][st.R0] != Y[0][st.R0]
                mini['child_changed'] += child
                mini['history_changed'] += hc
                mini['rows_equal_history_changed'] += (not row and hc)
                mini['rows_and_history_equal'] += (not row and not hc)
    finally:
        sys.setprofile(None)
    if native:
        raise RuntimeError('native calls observed')
    result = dict(
        schema='UH2_ORIGIN200_CONFLICT_HISTORY_CHECK_V1',
        events_checked=len(steps),
        single_removal=dict(single),
        history=dict(hist),
        minimal=dict(mini),
        witnesses=witnesses,
        native_calls=native,
        sources=dict(v2_result_sha256=V2_SHA, recomposition_result_sha256=RECOMP_SHA),
    )
    args.out.write_text(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
