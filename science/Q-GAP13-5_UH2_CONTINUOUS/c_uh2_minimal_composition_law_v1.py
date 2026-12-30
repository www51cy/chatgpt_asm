#!/usr/bin/env python3
"""UH2-MCL1: zero-native minimal composition law candidate + fixed-fixture checks.

B/C candidate construction for the next independent D audit. It never runs a
native U1-R/UH2 machine transition. It evaluates a preregistered composition
law on:
  * the D-certified 270 frozen archived pre_rel snapshots;
  * a fixed legal ternary material-composition fixture;
  * synthetic control/material fixtures and ablations.

Law summary (see mathematics/UH2_MINIMAL_COMPOSITION_LAW_V1.md):
  * material conflicts: frozen legal ternary table composition, unchanged;
  * non-material P0/R0 conflicts (single-key writers): choose one surviving
    value per conflict field, accepting all same-value writers and rejecting
    all other-value writers;
  * priority among value tuples: maximize supporting writers (minimum removed
    relations), then maximize distinct live delta keys covered by effective
    reads of all accepted relations (history consumption), then lexicographically
    smallest value tuple;
  * history update: frozen _latent_history with accepted relation effective
    reads; costs: frozen base/fixed/compare/retention plus explicit control
    arbitration work; compare is always paid before arbitration.
"""
import argparse, collections, gzip, hashlib, itertools, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCHIVE_DEFAULT = Path('/root/uh2_origin200_run_20261228_03/archive')
V2_SHA = 'ceea29cecdeb0d6882d3762ffcdd9cc938dddf7d090460978ad13fe43915ff67'
RECOMP_SHA = 'd138adb5d834c475d61a766d19e6b6d560fc4ea589fb250a0c40508087dde025'
DSIDECAR_GZ_SHA = '1c7f01ac90535d9cf89020dd239066e24657509fdc5b5564703ee1dbc20be86a'
DSIDECAR_JSON_SHA = 'ae42e81b4bb804cacecb0f0558f5191285fb25dad36860a2c059369ac9b4d146'

RULE_PRIMARY = 'min_removal_history_tie'
RULE_SUPPORT_ONLY = 'support_only_low_value'
RULE_HISTORY_FIRST = 'history_first_support_tie'
RULES = (RULE_PRIMARY, RULE_SUPPORT_ONLY, RULE_HISTORY_FIRST)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def diff(a, b):
    return [[j, k, v, w] for j, (r, s) in enumerate(zip(a, b))
            for k, (v, w) in enumerate(zip(r, s)) if v != w]


def law_spec():
    return {
        'candidate_id': 'UH2-MCL1',
        'law_name': 'minimal-removal-history-aware-control-composition-v1',
        'role': 'B/C candidate; not admitted, not a natural run, pending independent D audit and A adjudication',
        'material_composition': 'unchanged frozen legal ternary 4-cell table composition; table lookups and fraction cost retained',
        'control_composition_scope': 'only eligible non-material P0/R0 conflicts whose writers write exactly that single key; all other non-material/non-ternary/invalid-table conflicts keep frozen whole-writer rejection',
        'control_composition_rule': (
            'for conflict keys K, choose a value tuple c in product(V_k), accept all writers in W_k(c_k), '
            'reject W_k(v!=c_k); maximize support(c)=sum_k |W_k(c_k)|, then maximize '
            'history(c)=|Delta intersect union_{r in accepted(c)} effective_reads(r)|, then choose '
            'lexicographically smallest c in sorted key order; no future holes/targets/outcomes are read'
        ),
        'minimal_removal_property': 'for disjoint single-key conflict writers, deleted count = sum_k(|W_k|-|W_k(c_k)|); primary criterion attains the per-event minimum sum_k(|W_k|-max_v|W_k(v)|)',
        'history_rule': 'inherited frozen _effective_reads and _latent_history; accepted candidate relations determine cleared Delta and retained latent history',
        'cost_rule': (
            'requested = base_cost + history_fixed_cost + compare_cost(all offered) + latent_retention_cost '
            '+ material_composition_cost + control_arbitration_cost; '
            'control_arbitration_cost = sum_{k in K}(4+2*|V_k|+sum_v|W_k(v)|) + |product_k V_k|; '
            'compare is paid before arbitration; no 5950 saving is claimed'
        ),
        'cost_boundary': 'control arbitration cost is an explicit abstract candidate work envelope, not a D04 performance proof or empirical timing',
        'new_fields': [],
        'new_opcodes': [],
        'new_addresses': [],
        'native_run_authorized': False,
    }


def effective_reads(r):
    return uh._effective_reads(r)


def delta_from_history(H, X):
    return {(j, k): (h, x) for j, k, h, x in diff(H, X)}


def values_from_relations(relations):
    vals = collections.defaultdict(set)
    for r in relations:
        for k, v in r.writes:
            vals[k].add(v)
    return vals


def compose_candidate(X, H, eligible, tick, rule=RULE_PRIMARY):
    """Candidate composition core on one frozen pre_rel snapshot."""
    if rule not in RULES:
        raise ValueError('unknown rule')
    delta = delta_from_history(H, X)
    (_, nonmat, nontern, invalid_table, rejected_frozen, base_part,
     pvalues0, material_conflicts, material_lookups, material_cost) = _prepare_composition(X, eligible)
    resolvable = []
    fallback_nonmat = []
    for k in nonmat:
        writers = [r for r in eligible if any(kk == k for kk, _ in r.writes)]
        if k in ((0, st.P0), (0, st.R0)) and writers and all(len(r.writes) == 1 for r in writers):
            resolvable.append((k, tuple(sorted(writers, key=lambda r: (r.actor, r.address)))))
        else:
            fallback_nonmat.append(k)
    fields = [k for k, _ in resolvable]
    chosen = {}
    choices_enumerated = 0
    support_selected = 0
    history_selected = 0
    removed_count = 0
    control_cost = 0
    control_detail = []
    if resolvable:
        groups = {}
        writers_by_value = {}
        for k, writers in resolvable:
            groups[k] = collections.Counter()
            writers_by_value[k] = collections.defaultdict(list)
            for r in writers:
                v = next(vv for kk, vv in r.writes if kk == k)
                groups[k][v] += 1
                writers_by_value[k][v].append(r)
        combos = list(itertools.product(*(sorted(groups[k]) for k in fields)))
        choices_enumerated = len(combos)
        best_score = None
        best = None
        for combo in combos:
            choose = dict(zip(fields, combo))
            winners = tuple(sorted(
                (r for k in fields for r in writers_by_value[k][choose[k]]),
                key=lambda r: (r.actor, r.address)))
            accepted_candidate = tuple(base_part) + winners
            clear_keys = set().union(*(effective_reads(r) & delta.keys() for r in accepted_candidate)) if accepted_candidate else set()
            support = sum(len(writers_by_value[k][choose[k]]) for k in fields)
            hist = len(clear_keys)
            neg_tuple = tuple(-v for v in combo)
            if rule == RULE_PRIMARY:
                score = (support, hist, neg_tuple)
            elif rule == RULE_SUPPORT_ONLY:
                score = (support, neg_tuple)
            else:
                score = (hist, support, neg_tuple)
            if best_score is None or score > best_score:
                best_score = score
                best = (choose, accepted_candidate, support, hist, sorted(clear_keys))
        chosen, accepted, support_selected, history_selected, clear_keys = best
        removed_count = sum(sum(groups[k].values()) - len(writers_by_value[k][chosen[k]]) for k in fields)
        control_cost = sum(4 + 2 * len(groups[k]) + sum(groups[k].values()) for k in fields) + choices_enumerated
        for k in fields:
            control_detail.append({
                'field': [k[0], k[1]],
                'value_groups': {str(v): int(n) for v, n in sorted(groups[k].items())},
                'chosen_value': chosen[k],
                'chosen_writers': len(writers_by_value[k][chosen[k]]),
                'removed_writers': int(sum(groups[k].values()) - len(writers_by_value[k][chosen[k]])),
            })
        pvalues = values_from_relations(accepted)
        material_conflicts2 = sorted(
            k for k, vs in pvalues.items()
            if len(vs) > 1 and st.field_key(k) and st.M <= k[1] < st.BORN
            and all(type(v) is int and v in (0, 1, 2) for v in vs))
        if material_conflicts2 != list(material_conflicts):
            raise RuntimeError('control arbitration unexpectedly changed material conflicts')
        (# frozen material table lookups remain valid because material fields are disjoint
         rows, attempted, commit, composed_attempted, composed_committed,
         table_lookups, committed_writes, realization, status) = _compose_ub1(
            X, accepted, pvalues, material_conflicts, tuple(material_lookups), tick)
    else:
        accepted = tuple(base_part)
        rows, attempted, commit, composed_attempted, composed_committed, table_lookups, committed_writes, realization, status = _compose_ub1(
            X, accepted, pvalues0, material_conflicts, tuple(material_lookups), tick)
    cleared = frozenset(key for r in commit for key in effective_reads(r) if key in delta)
    history_new, retained = _latent_history(H, X, delta, cleared)
    composition_cost = material_cost + control_cost
    return {
        'rows': rows,
        'accepted': tuple(commit),
        'conflict_fields': tuple(nonmat) + tuple(nontern) + tuple(invalid_table),
        'nonmaterial_conflicts': tuple(nonmat),
        'nonternary_material_conflicts': tuple(nontern),
        'invalid_table_conflicts': tuple(invalid_table),
        'resolved_fields': tuple(fields),
        'fallback_nonmaterial': tuple(fallback_nonmat),
        'chosen_values': {f'{k[0]}:{k[1]}': v for k, v in chosen.items()},
        'control_detail': control_detail,
        'support_selected': support_selected,
        'history_consumed_selected': history_selected,
        'choices_enumerated': choices_enumerated,
        'removed_conflict_writers': removed_count,
        'history_cleared': cleared,
        'history_after': history_new,
        'latent_retained': retained,
        'material_lookups': tuple(material_lookups),
        'material_composition_cost': material_cost,
        'control_arbitration_cost': control_cost,
        'composition_cost': composition_cost,
        'status': status,
        'accepted_ids': tuple(sorted((r.actor, r.address) for r in commit)),
        'compute_native_calls': [],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--v2-result', type=Path, default=HERE / 'a_uh2_origin200_v20_40001_cell_causality_v2_result.json')
    ap.add_argument('--recomp-result', type=Path, default=HERE / 'a_uh2_origin200_conflict_recomposition_result.json')
    ap.add_argument('--d-sidecar', type=Path, default=HERE / 'd_uh2_conflict_recomposition_result.json.gz')
    ap.add_argument('--archive', type=Path, default=ARCHIVE_DEFAULT)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    if sha(args.v2_result.read_bytes()) != V2_SHA:
        raise RuntimeError('v2 SHA mismatch')
    if sha(args.recomp_result.read_bytes()) != RECOMP_SHA:
        raise RuntimeError('recomposition SHA mismatch')
    if sha(args.d_sidecar.read_bytes()) != DSIDECAR_GZ_SHA:
        raise RuntimeError('D sidecar gz SHA mismatch')
    d_raw = gzip.decompress(args.d_sidecar.read_bytes())
    if sha(d_raw) != DSIDECAR_JSON_SHA:
        raise RuntimeError('D sidecar raw SHA mismatch')
    V = json.loads(args.v2_result.read_bytes())
    R = json.loads(args.recomp_result.read_bytes())
    DS = json.loads(d_raw)

    sys.path.insert(0, str(ROOT / 'bases/U1-R/src'))
    global st, rel, uh, _prepare_composition, _compose_ub1, _latent_history
    from u1r import state as st, relations as rel, unified_history_v2 as uh
    from u1r.unified_basis_v1 import _prepare_composition, _compose_ub1
    from u1r.combination_v1 import _latent_history

    # Native-entry guard: no native transition may be called.
    native = []
    def guard(frame, event, arg):
        if event == 'call' and '/u1r/' in frame.f_code.co_filename.replace('\\', '/'):
            n = frame.f_code.co_name
            if n.startswith(('step', 'advance', 'evolve', '_evolve', 'prepare')) or n in ('_successor', 'physical', '_physical', 'step_uh2', 'advance_uh2'):
                native.append(n)
                raise RuntimeError('native forbidden: ' + n)

    steps = set()
    for k in ('change_writer_census', 'supply_step_groups', 'hole_pre_p0_events', 'inactive_child_write_offers'):
        steps.update(x['step'] for x in V['child'][k])
    steps.update(x['step'] for x in V['firstfill_relations'])
    for k in ('pointer_rejected_events', 'supply_rejected_events'):
        steps.update(x['step'] for x in V['p0']['upstream_control_competition'][k])
    steps = sorted(steps)
    if steps != R['validation']['event_steps'] or len(steps) != 270:
        raise RuntimeError('270 step set mismatch')
    sidecar = {(int(x['step']), canon(x['choice'])): x for x in DS['minimal_choices_with_history']}
    if len(sidecar) != len(DS['minimal_choices_with_history']) == 296:
        raise RuntimeError('sidecar minimal choices mismatch')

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

    def rel_ids(rel_list):
        return sorted((r.actor, r.address) for r in rel_list)

    def compare_cost(rels):
        return sum(1 + len(effective_reads(r)) for r in rels)

    summary = {rule: collections.Counter() for rule in RULES}
    primary_details = {
        'choice_matches_sidecar': 0,
        'outcome_details_match_sidecar': 0,
        'examples_history_changed': [],
        'examples_row_same_history_changed': [],
        'removed_one_per_event': 0,
        'minimal_outcome_choices': 0,
        'tied_events': 0,
        'primary_choice_differs_from_support_only': 0,
        'history_first_removed_one_per_event': 0,
        'history_first_used_nonminimal_removal_events': 0,
    }
    raw_totals = collections.Counter()
    nonconf_count = 0
    nonconf_equal = 0
    primary_record = {}
    original_frozen_exact = 0
    original_frozen_counts = collections.Counter()
    sys.setprofile(guard)
    try:
        for t in steps:
            e = load_event(t)
            X = tuple(map(tuple, e['pre_rel']))
            H = tuple(map(tuple, e['history_before']))
            tick = t - 1
            active = tuple(j for j, row in enumerate(X) if row[st.S] in (2, 3))
            occ = tuple(j for j, row in enumerate(X) if row[st.S])
            rels = tuple(sorted(
                (r for j in active for k in range(0, 92, 4)
                 if (r := rel.derive(X, j, k, tick, occ, active)) is not None),
                key=lambda r: (r.actor, r.address)))
            if canon([dict(actor=r.actor, address=r.address, kind=r.kind, word=r.word,
                           reads=r.reads, writes=r.writes) for r in rels]) != canon(e['offered']):
                raise RuntimeError('offered mismatch ' + str(t))
            delta = delta_from_history(H, X)
            eligible = tuple(r for r in rels if r.writes and (effective_reads(r) & delta.keys()))
            if canon([dict(actor=r.actor, address=r.address, kind=r.kind, word=r.word,
                           reads=r.reads, writes=r.writes) for r in eligible]) != canon(e['activated']):
                raise RuntimeError('eligible mismatch ' + str(t))
            # Frozen original semantics exact reproduction.
            (_, nonmat, nontern, inval, rejected, part, pv, mat_conf,
             lookups, mcost) = _prepare_composition(X, eligible)
            frows, fatt, fcommit, fca, fcc, ftab, fcw, freal, fstatus = _compose_ub1(
                X, part, pv, mat_conf, tuple(lookups), tick)
            if fstatus != 'COMMIT' or fstatus != e['status']:
                raise RuntimeError('frozen status mismatch ' + str(t))
            if canon([dict(actor=r.actor, address=r.address, kind=r.kind, word=r.word, reads=r.reads, writes=r.writes) for r in fcommit]) != canon(e['accepted']):
                raise RuntimeError('frozen accepted mismatch ' + str(t))
            if canon(frows) != canon(e['image']['world']['base']['rows']):
                raise RuntimeError('frozen rows mismatch ' + str(t))
            fclear = frozenset(key for r in fcommit for key in effective_reads(r) if key in delta)
            fH, fret = _latent_history(H, X, delta, fclear)
            if canon(fH) != canon(e['history_after']) or canon(sorted(fclear)) != canon(e['latent_cleared']) or canon(fret) != canon(e['latent_retained']):
                raise RuntimeError('frozen history mismatch ' + str(t))
            if compare_cost(rels) != e['compare_cost'] or mcost != e['composition_cost_charged'] or mcost != 0:
                raise RuntimeError('frozen cost mismatch ' + str(t))
            if mcost:
                raise RuntimeError('unexpected material composition cost in archived snapshot')
            original_frozen_exact += 1
            original_frozen_counts['offered'] += len(rels)
            original_frozen_counts['eligible'] += len(eligible)
            original_frozen_counts['accepted'] += len(fcommit)
            original_frozen_counts['conflict_events'] += int(bool(e.get('conflict')))
            raw_total = e['base_cost'] + e['history_fixed_cost'] + e['compare_cost'] + e['latent_retention_cost']
            if raw_total != e['requested_cost']:
                raise RuntimeError('raw total mismatch ' + str(t))
            if e.get('conflict'):
                for rule in RULES:
                    o = compose_candidate(X, H, eligible, tick, rule)
                    if o['status'] != 'COMMIT':
                        raise RuntimeError('candidate noncommit ' + str(t) + ' ' + rule)
                    requested = raw_total + o['composition_cost']
                    if requested > st.GRANT:
                        raise RuntimeError('candidate credit exceed ' + str(t) + ' ' + rule)
                    s = summary[rule]
                    s['events'] += 1
                    s['requested_cost_sum'] += requested
                    s['control_arbitration_cost_sum'] += o['control_arbitration_cost']
                    s['composition_cost_sum'] += o['composition_cost']
                    s['max_requested_cost'] = max(s['max_requested_cost'], requested)
                    s['max_remaining_credit'] = max(st.GRANT - requested, s.get('max_remaining_credit', 0))
                    s['row_changed'] += o['rows'] != frows
                    s['history_changed'] += o['history_after'] != fH
                    s['clear_changed'] += o['history_cleared'] != fclear
                    s['additional_cleared'] += len(o['history_cleared'] - fclear)
                    s['lost_cleared'] += len(fclear - o['history_cleared'])
                    s['accepted_added'] += len(set(o['accepted_ids']) - set(rel_ids(fcommit)))
                    s['accepted_removed'] += len(set(rel_ids(fcommit)) - set(o['accepted_ids']))
                    s['child_material_changed'] += any(j == 1 and st.M <= k < st.BORN for j, k, *_ in diff(frows, o['rows']))
                    s['p0_changed'] += o['rows'][0][st.P0] != frows[0][st.P0]
                    s['r0_changed'] += o['rows'][0][st.R0] != frows[0][st.R0]
                    s['row_same_history_changed'] += (o['rows'] == frows and o['history_after'] != fH)
                    s['row_and_history_same'] += (o['rows'] == frows and o['history_after'] == fH)
                    s['removed_one_per_event'] += o['removed_conflict_writers']
                    s['rows_changed_from_pre'] += o['rows'] != X
                    if rule == RULE_PRIMARY:
                        primary_record[t] = o
                        if o['resolved_fields'] and not o['fallback_nonmaterial']:
                            primary_details['minimal_outcome_choices'] += 1
                        # verify against D sidecar
                        key = (t, canon(o['chosen_values']))
                        if key in sidecar:
                            primary_details['choice_matches_sidecar'] += 1
                            sd = sidecar[key]
                            det = (sd.get('removed') == o['removed_conflict_writers'] and
                                   sd.get('row_changed') == (o['rows'] != frows) and
                                   canon(sd.get('history_diff')) == canon(diff(fH, o['history_after'])) and
                                   len(fclear - o['history_cleared']) == sd.get('lost_cleared') and
                                   len(o['history_cleared'] - fclear) == sd.get('additional_cleared'))
                            if det:
                                primary_details['outcome_details_match_sidecar'] += 1
                            else:
                                raise RuntimeError('sidecar outcome detail mismatch ' + str(t))
                        # examples
                        hd = diff(fH, o['history_after'])
                        if hd and len(primary_details['examples_history_changed']) < 6:
                            primary_details['examples_history_changed'].append({
                                'step': t, 'chosen': o['chosen_values'],
                                'row_changed': o['rows'] != frows, 'history_diff': hd,
                            })
                        if o['rows'] == frows and hd and len(primary_details['examples_row_same_history_changed']) < 6:
                            primary_details['examples_row_same_history_changed'].append({
                                'step': t, 'chosen': o['chosen_values'], 'history_diff': hd,
                            })
                        if any(int(n) > 1 for n in []):
                            pass
                # tied minimal-choice event check for primary
                cs = primary_record[t]
                fields = [tuple(x['field']) for x in cs['control_detail']]
                if fields:
                    groups2 = {k: collections.Counter() for k in fields}
                    for r in eligible:
                        for k, v in r.writes:
                            if k in groups2:
                                groups2[k][v] += 1
                    if any(sum(1 for v, n in g.items() if n == max(g.values())) > 1 for g in groups2.values()):
                        primary_details['tied_events'] += 1
            else:
                nonconf_count += 1
                o = compose_candidate(X, H, eligible, tick, RULE_PRIMARY)
                ok = (o['rows'] == frows and o['history_after'] == fH and o['history_cleared'] == fclear and
                      set(o['accepted_ids']) == set(rel_ids(fcommit)) and o['composition_cost'] == 0 and
                      o['status'] == 'COMMIT' and o['control_arbitration_cost'] == 0)
                if not ok:
                    raise RuntimeError('nonconflict candidate mismatch ' + str(t))
                nonconf_equal += 1
            raw_totals['frozen_raw_total_sum'] += raw_total
            raw_totals['compare_cost_sum'] += e['compare_cost']
            raw_totals['latent_retention_cost_sum'] += e['latent_retention_cost']
    finally:
        sys.setprofile(None)
    if native:
        raise RuntimeError('native calls observed during candidate validation')

    # Ablation comparisons on conflict events.
    for t, primary_o in primary_record.items():
        e = load_event(t)
        X = tuple(map(tuple, e['pre_rel']))
        H = tuple(map(tuple, e['history_before']))
        tick = t - 1
        active = tuple(j for j, row in enumerate(X) if row[st.S] in (2, 3))
        occ = tuple(j for j, row in enumerate(X) if row[st.S])
        rels = tuple(sorted((r for j in active for k in range(0, 92, 4)
                             if (r := rel.derive(X, j, k, tick, occ, active)) is not None),
                            key=lambda r: (r.actor, r.address)))
        delta = delta_from_history(H, X)
        eligible = tuple(r for r in rels if r.writes and (effective_reads(r) & delta.keys()))
        sup = compose_candidate(X, H, eligible, tick, RULE_SUPPORT_ONLY)
        hist = compose_candidate(X, H, eligible, tick, RULE_HISTORY_FIRST)
        if sup['chosen_values'] != primary_o['chosen_values']:
            primary_details['primary_choice_differs_from_support_only'] += 1
        # min removal count for event
        groups = collections.defaultdict(collections.Counter)
        fields = [tuple(x['field']) for x in primary_o['control_detail']]
        for r in eligible:
            for k, v in r.writes:
                if k in fields:
                    groups[k][v] += 1
        min_removed = sum(sum(g.values()) - max(g.values()) for g in groups.values()) if groups else 0
        if hist['removed_conflict_writers'] > min_removed:
            primary_details['history_first_used_nonminimal_removal_events'] += 1

    # Material preservation fixture: legal archived pre_rel + two synthetic
    # ternary material writers whose legal table result changes the target cell.
    fx_t = 1
    fxe = load_event(fx_t)
    Xfx = tuple(map(tuple, fxe['pre_rel']))
    Hfx = tuple(map(tuple, fxe['history_before']))
    fx_rels = (
        rel.Rel(0, 8, (0, 0, 0, 0), 'WRITE', (), (((0, 9), 0),)),
        rel.Rel(1, 8, (0, 0, 0, 0), 'WRITE', (), (((0, 9), 2),)),
    )
    fX_pre = Xfx[0][9]
    # frozen material path
    (_, fx_nonmat, fx_nont, fx_inv, fx_rej, fx_part, fx_pv, fx_mat,
     fx_look, fx_mcost) = _prepare_composition(Xfx, fx_rels)
    (fx_frows, _, fx_fcommit, _, _, fx_ftab, _, _, fx_fstatus) = _compose_ub1(
        Xfx, fx_part, fx_pv, fx_mat, tuple(fx_look), fx_t - 1)
    fx_o = compose_candidate(Xfx, Hfx, fx_rels, fx_t - 1, RULE_PRIMARY)
    if not (fx_fstatus == fx_o['status'] == 'COMMIT' and fx_frows == fx_o['rows']
            and fx_ftab == fx_o['material_lookups']
            and fx_mcost == fx_o['material_composition_cost'] == 8
            and fx_o['control_arbitration_cost'] == 0
            and fx_o['resolved_fields'] == ()
            and fx_o['rows'][0][9] == 2 and Xfx[0][9] == 0):
        raise RuntimeError('material preservation fixture failed')
    fx_effective = sum(1 + len(effective_reads(r)) for r in fx_rels)
    fx_raw_total = fxe['base_cost'] + fxe['history_fixed_cost'] + fx_effective + fxe['latent_retention_cost']
    fx_charged = fx_raw_total + fx_o['composition_cost']
    if fx_charged > st.GRANT:
        raise RuntimeError('material fixture budget exceed')

    # Optional combined material + control fixture using event 1's eligible
    # relations plus the synthetic material writers: check both mechanisms coexist.
    active1 = tuple(j for j, row in enumerate(Xfx) if row[st.S] in (2, 3))
    occ1 = tuple(j for j, row in enumerate(Xfx) if row[st.S])
    rels1 = tuple(sorted((r for j in active1 for k in range(0, 92, 4)
                          if (r := rel.derive(Xfx, j, k, fx_t - 1, occ1, active1)) is not None),
                         key=lambda r: (r.actor, r.address)))
    delta1 = delta_from_history(Hfx, Xfx)
    elig1 = tuple(r for r in rels1 if r.writes and (effective_reads(r) & delta1.keys()))
    combined_eligible = tuple(list(elig1) + list(fx_rels))
    combined = compose_candidate(Xfx, Hfx, combined_eligible, fx_t - 1, RULE_PRIMARY)
    combined_ok = (combined['status'] == 'COMMIT' and bool(combined['material_lookups'])
                   and bool(combined['control_detail']))
    if not combined_ok:
        raise RuntimeError('combined material+control fixture failed')

    # Summaries / counts.
    main = summary[RULE_PRIMARY]
    if primary_details['choice_matches_sidecar'] != 191 or primary_details['outcome_details_match_sidecar'] != 191:
        raise RuntimeError('not all primary choices matched sidecar')
    if main['removed_one_per_event'] != 383:
        raise RuntimeError('primary is not minimal removal total')
    if main['child_material_changed'] != 0 or original_frozen_exact != 270 or nonconf_equal != nonconf_count:
        raise RuntimeError('unexpected candidate invariant')
    out = {
        'schema': 'UH2_MCL1_CANDIDATE_VALIDATION_V1',
        'role': 'B/C candidate evidence; pending independent D audit and A adjudication',
        'candidate_law': law_spec(),
        'inputs': {
            'v2_result': {'path': str(args.v2_result), 'sha256': V2_SHA},
            'conflict_recomposition_result': {'path': str(args.recomp_result), 'sha256': RECOMP_SHA},
            'd_sidecar_gz': {'path': str(args.d_sidecar), 'sha256': DSIDECAR_GZ_SHA},
            'd_sidecar_uncompressed_sha256': DSIDECAR_JSON_SHA,
            'event_steps': len(steps),
            'archive': str(args.archive),
        },
        'frozen_baseline_reproduction': {
            'events_exact': original_frozen_exact,
            'offered_relations': original_frozen_counts['offered'],
            'eligible_relations': original_frozen_counts['eligible'],
            'accepted_relations_frozen': original_frozen_counts['accepted'],
            'conflict_events': original_frozen_counts['conflict_events'],
            'events_with_material_table_lookups': 0,
            'native_calls': [],
        },
        'candidate_primary': {
            'rule': RULE_PRIMARY,
            'nonconflict_events_identity_checked': {'events': nonconf_count, 'equal_frozen': nonconf_equal},
            'conflict_events': dict(main),
            'sidecar_checks': {
                'choice_matches': primary_details['choice_matches_sidecar'],
                'outcome_details_match': primary_details['outcome_details_match_sidecar'],
                'minimal_outcome_choices': primary_details['minimal_outcome_choices'],
                'tied_events': primary_details['tied_events'],
            },
            'primary_choice_differs_from_support_only_events': primary_details['primary_choice_differs_from_support_only'],
            'examples_history_changed': primary_details['examples_history_changed'],
            'examples_row_same_history_changed': primary_details['examples_row_same_history_changed'],
        },
        'ablations': {
            RULE_SUPPORT_ONLY: dict(summary[RULE_SUPPORT_ONLY]),
            RULE_HISTORY_FIRST: dict(summary[RULE_HISTORY_FIRST]),
            'history_first_nonminimal_removal_events': primary_details['history_first_used_nonminimal_removal_events'],
        },
        'material_preservation_fixture': {
            'source_step': fx_t,
            'target_field': [0, 9],
            'writer_values': [0, 2],
            'table_word': [0, 2, 0, 1],
            'table_index': fx_o['material_lookups'][0]['table_index'],
            'table_result': fx_o['material_lookups'][0]['result'],
            'pre_cell_value': fX_pre,
            'post_cell_value': fx_o['rows'][0][9],
            'frozen_candidate_rows_equal': fx_frows == fx_o['rows'],
            'frozen_candidate_lookups_equal': fx_ftab == fx_o['material_lookups'],
            'material_cost': fx_mcost,
            'control_cost': fx_o['control_arbitration_cost'],
            'status': fx_o['status'],
            'fixture_charged_cost': fx_charged,
            'fixture_credit_remaining': st.GRANT - fx_charged,
        },
        'combined_material_control_fixture': {
            'status': combined['status'],
            'material_lookup_count': len(combined['material_lookups']),
            'control_resolved_fields': [[x[0], x[1]] for x in combined['resolved_fields']],
            'chosen_control_values': combined['chosen_values'],
            'composition_cost': combined['composition_cost'],
            'note': 'fixture uses event-1 fixed pre_rel plus synthetic legal material writers; not native reachability claim',
        },
        'resource_closure': {
            'grant': st.GRANT,
            'frozen_raw_total_sum': raw_totals['frozen_raw_total_sum'],
            'frozen_compare_cost_sum': raw_totals['compare_cost_sum'],
            'frozen_latent_retention_cost_sum': raw_totals['latent_retention_cost_sum'],
            'primary_conflict_control_cost_sum': main['control_arbitration_cost_sum'],
            'primary_conflict_requested_cost_sum': main['requested_cost_sum'],
            'primary_max_requested_cost': main['max_requested_cost'],
            'primary_min_remaining_credit': st.GRANT - main['max_requested_cost'],
            'compare_cost_savings_claimed': 0,
            'hypothetical_5950_not_claimed': True,
        },
        'scope_and_boundaries': [
            'fixed frozen pre_rel/history_before snapshots only; no new native trajectory or natural run',
            'candidate changes accepted relation set/control outputs and latent history on fixed events; future production and irreplaceability are not proven',
            'rule is local and preregistered: reads only pre_rel offered/eligible relations and current delta; no future holes, target cells or outcome-known winner selection',
            'all 191 archived conflicts are non-material P0/R0 with single-field writers; fallback and material preservation are tested on fixtures, not claimed native reachable',
            'control arbitration adds explicit abstract cost; frozen compare cost remains paid before arbitration; no performance improvement or 5950 saving claimed',
            'same-event child material changes remain 0/191; this is not evidence of future production preservation',
            'Stage 9/10 not passed; no new natural run authorized; old 68,488 budget remains consumed',
        ],
        'pending_audit': [
            'independent D audit of candidate law, fixtures, history consumption and cost closure',
            'A adjudication after D audit',
            'downstream multi-step functional/irreplaceability fixture only after explicit next-stage authorization',
        ],
    }
    args.out.write_text(json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
