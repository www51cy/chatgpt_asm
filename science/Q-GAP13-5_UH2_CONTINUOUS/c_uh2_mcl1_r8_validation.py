#!/usr/bin/env python3
"""UH2-MCL1 R8 zero-native paired successor, cost and interface validation.

B/C candidate validation only; no native transition/advance/prepare call and
no natural run. Uses fixed archived states, frozen pure physical helpers
(physics.input_one/age_one/gate_one), frozen derive/composition/history, and
an explicit full-state interface that derives offered/eligible internally.

Covers:
  * paired frozen/candidate successor fixed fixtures (15 predeclared selection
    rule = all conflict events whose archived frozen t+1 has accepted > 0);
  * provenance/legality validation and frozen credit-rejection semantics tests
    (raw over-budget, arbitration/composition over-budget, exact boundary,
    lifecycle reset on reject), explicitly NOT whole-tick rollback;
  * full cost/workload refinement: exact naive counts (match D 5330/55288),
    optimized bitmask arbitration with identical choices, exact formula and
    worst-case bounds; abstract credit cost is kept separate from work counts.
"""
import argparse, collections, gzip, hashlib, importlib.util, itertools, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCHIVE_DEFAULT = Path('/root/uh2_origin200_run_20261228_03/archive')
C_SCRIPT_SHA = '6b12e9a6f7717c6fafcd6343051b3cc3dd7e86d47fd2efca60ba4b4a99e0b41a'
RECOMP_SHA = 'd138adb5d834c475d61a766d19e6b6d560fc4ea589fb250a0c40508087dde025'
D_MCL_GZ_SHA = 'c8c930cb796df7de0124ca156e2bc5b17e4b089f470b341ca7df2bc9b08e062c'
D_MCL_RAW_SHA = '3e329c3ed4fd4d972bc16fcb64ed1266d4ea8f9a0f466005a7f8eeea6bbc9b09'
D_R8_RESULT_SHA = '9507e472e05a3724f3bd4ad851cb872028837ece4fbe4ffd18ad1b24b0e0b7f6'
FIXTURE_STEPS = [692, 905, 1089, 1294, 2548, 5448, 6392, 6599,
                 11499, 15225, 24402, 28309, 36089, 36592, 37016]
SUCCESSOR_STEPS = 3


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def diff(a, b):
    return [[j, k, v, w] for j, (r, s) in enumerate(zip(a, b))
            for k, (v, w) in enumerate(zip(r, s)) if v != w]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--archive', type=Path, default=ARCHIVE_DEFAULT)
    ap.add_argument('--recomp-result', type=Path, default=HERE / 'a_uh2_origin200_conflict_recomposition_result.json')
    ap.add_argument('--d-mcl', type=Path, default=HERE / 'd_uh2_mcl1_independent_result.json.gz')
    ap.add_argument('--d-r8', type=Path, default=HERE / 'd_uh2_mcl1_r8_entry_result.json')
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    if sha(args.recomp_result.read_bytes()) != RECOMP_SHA:
        raise RuntimeError('recomposition SHA mismatch')
    if sha(args.d_mcl.read_bytes()) != D_MCL_GZ_SHA:
        raise RuntimeError('D MCL sidecar gz SHA mismatch')
    d_mcl_raw = gzip.decompress(args.d_mcl.read_bytes())
    if sha(d_mcl_raw) != D_MCL_RAW_SHA:
        raise RuntimeError('D MCL sidecar raw SHA mismatch')
    if sha(args.d_r8.read_bytes()) != D_R8_RESULT_SHA:
        raise RuntimeError('D R8 result SHA mismatch')
    DS = json.loads(d_mcl_raw)
    DR8 = json.loads(args.d_r8.read_bytes())
    R = json.loads(args.recomp_result.read_bytes())
    d_choices = {int(x['step']): x for x in DS['choices']}
    if len(d_choices) != 191:
        raise RuntimeError('D choices count mismatch')

    sys.path.insert(0, str(ROOT / 'bases/U1-R/src'))
    from u1r import state as st, relations as rel, physics, resources, unified_history_v2 as uh
    from u1r.unified_basis_v1 import _prepare_composition, _compose_ub1
    from u1r.combination_v1 import _latent_history, LATENT_RETENTION_COST
    from u1r.transition import FIXED_HISTORY_COST

    c_path = HERE / 'c_uh2_minimal_composition_law_v1.py'
    if sha(c_path.read_bytes()) != C_SCRIPT_SHA:
        raise RuntimeError('C candidate script SHA mismatch')
    spec = importlib.util.spec_from_file_location('mcl_candidate', c_path)
    mcl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mcl)
    for k, v in dict(st=st, rel=rel, uh=uh, _prepare_composition=_prepare_composition,
                     _compose_ub1=_compose_ub1, _latent_history=_latent_history).items():
        setattr(mcl, k, v)
    eff = uh._effective_reads

    native = []
    def guard(frame, event, arg):
        if event == 'call' and '/u1r/' in frame.f_code.co_filename.replace('\\', '/'):
            n = frame.f_code.co_name
            if n.startswith(('step', 'advance', 'evolve', '_evolve', 'prepare')) or n in ('_successor', 'physical', '_physical', 'step_uh2', 'advance_uh2'):
                native.append(n)
                raise RuntimeError('native forbidden: ' + n)

    close_cache = {}
    event_cache = {}
    def load_event(t, archive=None):
        archive = archive or args.archive
        key = (str(archive), t)
        if key in event_cache:
            return event_cache[key]
        n = (t - 1) // 128 + 1
        nm = f'event_{t:05d}.json.gz'
        d = archive / f'segment_{n:05d}'
        ck = (str(archive), n)
        if ck not in close_cache:
            cb = (d / 'CLOSE.json').read_bytes()
            c = json.loads(cb)
            if cb != canon(c) or c.get('schema') != 'UH2_RAW_SEGMENTS_V1' or c.get('segment') != n:
                raise RuntimeError('bad CLOSE ' + str(n))
            close_cache[ck] = c
        ent = close_cache[ck]['files'][nm]
        gz = (d / nm).read_bytes()
        raw = gzip.decompress(gz)
        if len(gz) != ent['bytes'] or sha(gz) != ent['sha256'] or sha(raw) != ent['raw_sha256']:
            raise RuntimeError('event hash mismatch ' + str(t))
        e = json.loads(raw)
        if e.get('tick') != t - 1:
            raise RuntimeError('tick mismatch ' + str(t))
        event_cache[key] = e
        return e

    def derive_view(X, tick, token):
        active = tuple(j for j, row in enumerate(X) if row[st.S] in (2, 3))
        occ = tuple(j for j, row in enumerate(X) if row[st.S])
        # model_step has already applied physical phases; derive_view used after them
        return active, occ

    def state_valid(s):
        if type(s) is not dict:
            raise ValueError('state must be dict')
        if s.get('profile') != 'unified':
            raise ValueError('profile must be unified')
        rows = s.get('rows')
        history = s.get('history')
        if type(rows) is not tuple or len(rows) != st.C or any(type(r) is not tuple or len(r) != st.BORN + 1 for r in rows):
            raise ValueError('rows shape')
        if type(history) is not tuple or len(history) != st.C or any(type(r) is not tuple or len(r) != st.BORN + 1 for r in history):
            raise ValueError('history shape')
        if any(type(v) is not int for r in rows for v in r) or any(type(v) is not int for r in history for v in r):
            raise ValueError('row element type')
        if type(s.get('tick')) is not int or not (0 <= s['tick'] < 2**64 - 1):
            raise ValueError('tick')
        if type(s.get('cursor')) is not int or not (0 <= s['cursor'] < len(s.get('tape', ()))):
            raise ValueError('cursor')
        if type(s.get('tape')) is not tuple or len(s['tape']) == 0:
            raise ValueError('tape')
        if any(type(x) is not int for x in s['tape']):
            raise ValueError('tape element')
        if type(s.get('credit')) is not int or not (0 <= s['credit'] <= st.GRANT):
            raise ValueError('credit')
        if not st.legal(rows, s['tick']):
            raise ValueError('illegal state rows')
        return True

    def state_from_event_post(e):
        b = e['image']['world']['base']
        s = dict(rows=tuple(map(tuple, b['rows'])),
                 history=tuple(map(tuple, e['history_after'])),
                 tick=int(b['tick']), tape=tuple(int(x) for x in b['tape']),
                 cursor=int(b['cursor']), credit=int(b['credit']), profile=b['profile'])
        state_valid(s)
        return s

    def candidate_post_state(e):
        X = tuple(map(tuple, e['pre_rel']))
        H = tuple(map(tuple, e['history_before']))
        tick = int(e['tick'])
        active = tuple(j for j, row in enumerate(X) if row[st.S] in (2, 3))
        occ = tuple(j for j, row in enumerate(X) if row[st.S])
        rels = tuple(sorted(
            (r for j in active for k in range(0, 92, 4)
             if (r := rel.derive(X, j, k, tick, occ, active)) is not None),
            key=lambda r: (r.actor, r.address)))
        dm = {(j, k): (h, x) for j, k, h, x in diff(H, X)}
        el = tuple(r for r in rels if r.writes and (eff(r) & dm.keys()))
        o = mcl.compose_candidate(X, H, el, tick, mcl.RULE_PRIMARY)
        if o['status'] != 'COMMIT':
            raise RuntimeError('candidate start noncommit')
        raw = (int(e['base_cost']) + int(e['history_fixed_cost']) + int(e['compare_cost']) + int(e['latent_retention_cost']))
        if raw != int(e['requested_cost']):
            raise RuntimeError('candidate raw cost mismatch')
        charged = raw + int(o['composition_cost'])
        if charged > st.GRANT:
            raise RuntimeError('candidate start over budget')
        b = e['image']['world']['base']
        s = dict(rows=tuple(map(tuple, o['rows'])),
                 history=tuple(map(tuple, o['history_after'])),
                 tick=int(b['tick']), tape=tuple(int(x) for x in b['tape']),
                 cursor=int(b['cursor']), credit=st.GRANT - charged, profile=b['profile'])
        state_valid(s)
        return s, charged, int(o['composition_cost'])

    def metrics_of(pre_X, rows_out, accepted_obj, gets):
        changed = diff(pre_X, rows_out)
        material_changes = [[j, k, v, w] for j, k, v, w in changed if st.M <= k < st.BORN]
        child_changes = [[j, k, v, w] for j, k, v, w in changed if j == 1 and st.M <= k < st.BORN]
        filled = [1 for j, k, v, w in changed if st.M <= k < st.BORN and v == 3 and w in (0, 1, 2)]
        acc_mat_writes = sum(1 for r in accepted_obj for k, v in r.writes if st.M <= k[1] < st.BORN)
        acc_control_writes = sum(1 for r in accepted_obj for k, v in r.writes if k[1] in (st.P0, st.R0))
        acc_child_rel = sum(1 for r in accepted_obj if any(k[0] == 1 and st.M <= k[1] < st.BORN for k, v in r.writes))
        actual_get = set().union(*(gets[r] for r in accepted_obj if r in gets)) if accepted_obj else set()
        return {
            'accepted': len(accepted_obj),
            'accepted_child_rel': acc_child_rel,
            'accepted_material_write_pairs': acc_mat_writes,
            'accepted_control_write_pairs': acc_control_writes,
            'material_cells_changed': len(material_changes),
            'child_material_cells_changed': len(child_changes),
            'filled_cells': len(filled),
            'actual_get_distinct_keys': len(actual_get),
            'actual_get_material_keys': sum(1 for j, k in actual_get if st.M <= k < st.BORN),
            'total_changed_fields': len(changed),
        }

    def model_step(state, rule, grant=None):
        """Full-state interface: derives offered/eligible internally from legal pre_rel."""
        if grant is None:
            grant = st.GRANT
        if type(grant) is not int or grant < 0:
            raise ValueError('grant')
        state_valid(state)
        if rule not in ('frozen', 'mcl1', 'mcl1_optimized'):
            raise ValueError('rule')
        rows = [list(r) for r in state['rows']]
        H = tuple(tuple(r) for r in state['history'])
        t = state['tick']
        tape = tuple(state['tape'])
        cursor = state['cursor']
        if cursor >= len(tape):
            raise EOFError('external EOF')
        token = tape[cursor]
        active = tuple(j for j in range(st.C) if rows[j][st.S] in (2, 3))
        occ = tuple(j for j in range(st.C) if rows[j][st.S])
        for j in active:
            rows = physics.input_one(rows, j, token, active)
        releases = []
        for j in occ:
            rows, kill = physics.age_one(rows, j, t, occ)
            releases.extend(kill)
        gates = []
        for j in active:
            rows, e = physics.gate_one(rows, j, active)
            if e is not None:
                gates.append(tuple(e))
        X = tuple(tuple(r) for r in rows)
        windows = range(48 if state['profile'] == 'compat' else 0, 92, 4)
        rels = []
        gets = {}
        for j in active:
            for k in windows:
                aud = {}
                rr = rel.derive(X, j, k, t, occ, active, audit=aud)
                if rr is not None:
                    rels.append(rr)
                    gets[rr] = {tuple(key) for key, _ in aud['consumed']}
        rels = tuple(sorted(rels, key=lambda r: (r.actor, r.address)))
        base_cost = resources.work_cost(active, occ, token, windows)
        resources.arithmetic_usage(active, token, releases)
        compare_cost = sum(1 + len(eff(r)) for r in rels)
        delta = {(j, k): (h, x) for j, k, h, x in diff(H, X)}
        raw = base_cost + FIXED_HISTORY_COST + compare_cost + LATENT_RETENTION_COST
        if base_cost + FIXED_HISTORY_COST + LATENT_RETENTION_COST > grant:
            raise ValueError('envelope rejects base+fixed+latent')
        eligible = tuple(r for r in rels if r.writes and (eff(r) & delta.keys()))
        accepted_obj = []
        cleared = frozenset()
        rows_out = X
        status = None
        requested = raw
        charged = base_cost + FIXED_HISTORY_COST + LATENT_RETENTION_COST
        compare_charged = False
        comp_charged = 0
        rule_info = {}
        if raw > grant:
            status = 'CREDIT_REJECT'
        elif rule == 'frozen':
            (_, nonmat, nontern, invalid, rejected, part, pv, mat_conf,
             lookups, matcost) = _prepare_composition(X, eligible)
            requested = raw + matcost
            if requested > grant:
                status = 'CREDIT_REJECT'
            else:
                rows2, attempted, commit, _, _, _, _, _, status = _compose_ub1(
                    X, part, pv, mat_conf, tuple(lookups), t)
                charged = requested
                compare_charged = True
                comp_charged = matcost
                if status == 'COMMIT':
                    rows_out = rows2
                    accepted_obj = list(commit)
                    cleared = frozenset(key for r in commit for key in eff(r) if key in delta)
                else:
                    rows_out = X
            rule_info = {'conflict': [list(k) for k in sorted(set(nonmat) | set(nontern) | set(invalid))]}
        else:
            if rule == 'mcl1':
                o = mcl.compose_candidate(X, H, eligible, t, mcl.RULE_PRIMARY)
                compcost = o['composition_cost']
                requested = raw + compcost
                if requested > grant:
                    status = 'CREDIT_REJECT'
                else:
                    status = o['status']
                    charged = requested
                    compare_charged = True
                    comp_charged = compcost
                    if status == 'COMMIT':
                        rows_out = o['rows']
                        accepted_obj = list(o['accepted'])
                        cleared = o['history_cleared']
                    rule_info = {'chosen': o['chosen_values'], 'control_cost': o['control_arbitration_cost'],
                                 'material_cost': o['material_composition_cost']}
            else:
                o = optimized_compose(X, H, eligible, t)
                compcost = o['composition_cost']
                requested = raw + compcost
                if requested > grant:
                    status = 'CREDIT_REJECT'
                else:
                    status = o['status']
                    charged = requested
                    compare_charged = True
                    comp_charged = compcost
                    if status == 'COMMIT':
                        rows_out = o['rows']
                        accepted_obj = list(o['accepted'])
                        cleared = o['history_cleared']
                    rule_info = {'chosen': o['chosen_values'], 'control_cost': o['control_arbitration_cost'],
                                 'material_cost': o['material_composition_cost'], 'work': o['work']}
        H_new, retained = _latent_history(H, X, delta, cleared)
        next_state = dict(rows=tuple(tuple(r) for r in rows_out),
                          history=tuple(tuple(r) for r in H_new),
                          tick=t + 1, tape=tape, cursor=cursor + 1,
                          credit=grant - charged, profile=state['profile'])
        metrics = metrics_of(X, rows_out, accepted_obj, gets)
        info = {
            'status': status, 'requested_cost': requested, 'charged_cost': charged,
            'base_cost': base_cost, 'compare_cost': compare_cost,
            'compare_charged': compare_charged, 'composition_cost_charged': comp_charged,
            'raw_total': raw, 'cleared': sorted(cleared), 'retained': retained,
            'X': X, 'rows_out': tuple(tuple(r) for r in rows_out),
            'history_out': tuple(tuple(r) for r in H_new), 'delta': len(delta),
            'eligible_count': len(eligible), 'offered_count': len(rels),
            'metrics': metrics, 'rule_info': rule_info, 'token': token,
            'active': active, 'releases': releases, 'gates': gates,
        }
        return next_state, info

    def optimized_compose(X, H, eligible, tick):
        """Same MCL1 law; precompute delta bitmasks and enumerate value tuples."""
        (_, nonmat, nontern, invalid, rejected, base_part, pvalues0,
         material_conflicts, material_lookups, material_cost) = _prepare_composition(X, eligible)
        delta = {(j, k): (h, x) for j, k, h, x in diff(H, X)}
        key_index = {key: i for i, key in enumerate(sorted(delta))}
        rel_mask = {}
        for r in eligible:
            m = 0
            for key in eff(r) & delta.keys():
                m |= 1 << key_index[key]
            rel_mask[r] = m
        resolvable = []
        fallback = []
        fields = []
        for k in nonmat:
            writers = [r for r in eligible if any(kk == k for kk, _ in r.writes)]
            if k in ((0, st.P0), (0, st.R0)) and writers and all(len(r.writes) == 1 for r in writers):
                resolvable.append((k, sorted(writers, key=lambda r: (r.actor, r.address))))
                fields.append(k)
            else:
                fallback.append(k)
        base_mask = 0
        for r in base_part:
            base_mask |= rel_mask[r]
        if resolvable:
            groups = {}
            masks = {}
            for k, writers in resolvable:
                groups[k] = collections.Counter()
                masks[k] = collections.defaultdict(int)
                for r in writers:
                    v = next(vv for kk, vv in r.writes if kk == k)
                    groups[k][v] += 1
                    masks[k][v] |= rel_mask[r]
            best = None
            choices_enum = 0
            for combo in itertools.product(*(sorted(groups[k]) for k in fields)):
                choices_enum += 1
                support = 0
                mask = base_mask
                for k, v in zip(fields, combo):
                    support += groups[k][v]
                    mask |= masks[k][v]
                hist = mask.bit_count()
                neg = tuple(-v for v in combo)
                score = (support, hist, neg)
                if best is None or score > best[0]:
                    best = (score, combo, mask)
            _, combo, clear_mask = best
            chosen = dict(zip(fields, combo))
            winners = []
            for k, v in zip(fields, combo):
                winners.extend(r for r in eligible if len(r.writes) == 1 and r.writes[0][0] == k and r.writes[0][1] == v)
            accepted = tuple(sorted(tuple(base_part) + tuple(winners), key=lambda r: (r.actor, r.address)))
            cleared = frozenset(key for key, i in key_index.items() if (clear_mask >> i) & 1)
            pvalues = collections.defaultdict(set)
            for r in accepted:
                for k, v in r.writes:
                    pvalues[k].add(v)
            pvalues = dict(pvalues)
            mat2 = sorted(k for k, vs in pvalues.items() if len(vs) > 1 and st.field_key(k) and st.M <= k[1] < st.BORN and all(v in (0, 1, 2) for v in vs))
            if mat2 != list(material_conflicts):
                raise RuntimeError('optimized material conflict mismatch')
            rows, _, commit, _, _, table_lookups, _, _, status = _compose_ub1(
                X, accepted, pvalues, material_conflicts, tuple(material_lookups), tick)
            if status == 'COMMIT' and frozenset(key for r in commit for key in eff(r) if key in delta) != cleared:
                raise RuntimeError('optimized clear mismatch')
            accepted_out = tuple(commit)
            control_cost = sum(4 + 2 * len(groups[k]) + sum(groups[k].values()) for k in fields) + choices_enum
            work = {
                'preprocess_relation_visits': len(eligible),
                'preprocess_effective_key_visits': sum(len(eff(r)) for r in eligible),
                'combo_mask_ops': choices_enum * len(fields),
                'combo_popcounts': choices_enum,
                'combo_tuple_evals': choices_enum,
                'combo_lex_compares': choices_enum * max(1, len(fields)),
                'combinations': choices_enum,
            }
            return {
                'rows': rows, 'accepted': accepted_out, 'status': status,
                'history_cleared': frozenset(key for r in commit for key in eff(r) if key in delta) if status == 'COMMIT' else frozenset(),
                'chosen_values': {f'{k[0]}:{k[1]}': v for k, v in chosen.items()},
                'control_arbitration_cost': control_cost,
                'material_composition_cost': material_cost,
                'composition_cost': material_cost + control_cost,
                'work': work,
            }
        else:
            rows, _, commit, _, _, _, _, _, status = _compose_ub1(
                X, tuple(base_part), pvalues0, material_conflicts, tuple(material_lookups), tick)
            return {
                'rows': rows, 'accepted': tuple(commit), 'status': status,
                'history_cleared': frozenset(key for r in commit for key in eff(r) if key in delta) if status == 'COMMIT' else frozenset(),
                'chosen_values': {}, 'control_arbitration_cost': 0,
                'material_composition_cost': material_cost,
                'composition_cost': material_cost,
                'work': {'preprocess_relation_visits': len(eligible),
                         'preprocess_effective_key_visits': sum(len(eff(r)) for r in eligible),
                         'combo_mask_ops': 0, 'combo_popcounts': 0,
                         'combo_tuple_evals': 0, 'combo_lex_compares': 0, 'combinations': 0},
            }

    sys.setprofile(guard)
    try:
        # 1. Workload/cost refinement over 191 conflict snapshots.
        workload = collections.Counter()
        workload_max = collections.Counter()
        work_choice_match = 0
        naive_formula_match = 0
        for t in R['validation']['event_steps']:
            e = load_event(t)
            if not e.get('conflict'):
                continue
            X = tuple(map(tuple, e['pre_rel']))
            H = tuple(map(tuple, e['history_before']))
            tick = int(e['tick'])
            active = tuple(j for j, row in enumerate(X) if row[st.S] in (2, 3))
            occ = tuple(j for j, row in enumerate(X) if row[st.S])
            rels = tuple(sorted(
                (r for j in active for k in range(0, 92, 4)
                 if (r := rel.derive(X, j, k, tick, occ, active)) is not None),
                key=lambda r: (r.actor, r.address)))
            delta = {(j, k): (h, x) for j, k, h, x in diff(H, X)}
            eligible = tuple(r for r in rels if r.writes and (eff(r) & delta.keys()))
            (_, nonmat, nontern, invalid, rejected, base_part, pvalues0,
             mat_conf, mat_lookups, mat_cost) = _prepare_composition(X, eligible)
            fields = []
            groups = {}
            writers = {}
            for k in nonmat:
                ws = [r for r in eligible if any(kk == k for kk, _ in r.writes)]
                if not (k in ((0, st.P0), (0, st.R0)) and ws and all(len(r.writes) == 1 for r in ws)):
                    raise RuntimeError('unexpected non-single-key conflict')
                fields.append(k)
                groups[k] = collections.Counter()
                writers[k] = collections.defaultdict(list)
                for r in ws:
                    v = next(vv for kk, vv in r.writes if kk == k)
                    groups[k][v] += 1
                    writers[k][v].append(r)
            if not fields:
                raise RuntimeError('conflict event with no fields')
            Ccombos = 1
            for k in fields:
                Ccombos *= len(groups[k])
            active_keys = tuple(sorted(delta))
            key_idx = {key: i for i, key in enumerate(active_keys)}
            rel_mask = {}
            for r in eligible:
                m = 0
                for key in eff(r) & delta.keys():
                    m |= 1 << key_idx[key]
                rel_mask[r] = m
            base_mask = 0
            for r in base_part:
                base_mask |= rel_mask[r]
            masks = {k: {v: 0 for v in groups[k]} for k in fields}
            for k in fields:
                for v, rs in writers[k].items():
                    m = 0
                    for r in rs:
                        m |= rel_mask[r]
                    masks[k][v] = m
            # naive exact counts/formula and independent scoring
            exact_rel = Ccombos * len(base_part) + sum((Ccombos // len(groups[k])) * sum(groups[k].values()) for k in fields)
            exact_key = Ccombos * sum(len(eff(r)) for r in base_part) + sum(
                (Ccombos // len(groups[k])) * sum(len(eff(r)) for v in groups[k] for r in writers[k][v]) for k in fields)
            enum_rel = enum_key = 0
            best_naive = None
            best_opt = None
            for combo in itertools.product(*(sorted(groups[k]) for k in fields)):
                accepted_now = list(base_part) + [r for k, v in zip(fields, combo) for r in writers[k][v]]
                enum_rel += len(accepted_now)
                enum_key += sum(len(eff(r)) for r in accepted_now)
                support = sum(groups[k][v] for k, v in zip(fields, combo))
                clear_union = set()
                for r in accepted_now:
                    clear_union |= (eff(r) & delta.keys())
                hist = len(clear_union)
                score = (support, hist, tuple(-v for v in combo))
                if best_naive is None or score > best_naive[0]:
                    best_naive = (score, {f'{k[0]}:{k[1]}': v for k, v in zip(fields, combo)})
                mask = base_mask
                for k, v in zip(fields, combo):
                    mask |= masks[k][v]
                score2 = (support, mask.bit_count(), tuple(-v for v in combo))
                if best_opt is None or score2 > best_opt[0]:
                    best_opt = (score2, {f'{k[0]}:{k[1]}': v for k, v in zip(fields, combo)})
            if (enum_rel, enum_key) != (exact_rel, exact_key):
                raise RuntimeError('naive formula mismatch ' + str(t))
            naive_formula_match += 1
            if best_naive[1] != best_opt[1] or best_naive[1] != d_choices[t]['choice']:
                raise RuntimeError('work choice mismatch ' + str(t))
            work_choice_match += 1
            pre_rel = len(eligible)
            pre_key = sum(len(eff(r)) for r in eligible)
            combo_mask_ops = Ccombos * len(fields)
            workload.update(events=1, combinations=Ccombos,
                            naive_relation_visits=exact_rel,
                            naive_effective_key_visits=exact_key,
                            preprocess_relation_visits=pre_rel,
                            preprocess_effective_key_visits=pre_key,
                            combo_mask_ops=combo_mask_ops,
                            combo_popcounts=Ccombos,
                            combo_tuple_evals=Ccombos,
                            combo_lex_compares=Ccombos * len(fields))
            workload_max['combinations'] = max(workload_max['combinations'], Ccombos)
            workload_max['fields'] = max(workload_max['fields'], len(fields))
            workload_max['naive_relation_visits'] = max(workload_max['naive_relation_visits'], exact_rel)
            workload_max['naive_effective_key_visits'] = max(workload_max['naive_effective_key_visits'], exact_key)
            workload_max['preprocess_effective_key_visits'] = max(workload_max['preprocess_effective_key_visits'], pre_key)
            workload_max['eligible_relations'] = max(workload_max['eligible_relations'], len(eligible))
        if workload['naive_relation_visits'] != 5330 or workload['naive_effective_key_visits'] != 55288:
            raise RuntimeError('naive workload totals mismatch D')
        if work_choice_match != 191 or naive_formula_match != 191:
            raise RuntimeError('workload matching failed')

        # 2. Provenance validation negative tests and fixture state validation.
        probe_state = state_from_event_post(load_event(1))
        negative = []
        for label, mutate in [
            ('bad_profile', lambda s: dict(s, profile='compat2')),
            ('bad_rows_shape', lambda s: dict(s, rows=s['rows'][:2])),
            ('bad_history_shape', lambda s: dict(s, history=s['history'][:2])),
            ('cursor_out_of_tape', lambda s: dict(s, cursor=len(s['tape']))),
            ('negative_credit', lambda s: dict(s, credit=-1)),
            ('over_grant_credit', lambda s: dict(s, credit=st.GRANT + 1)),
            ('nonlegal_rows', lambda s: dict(s, rows=tuple((0,) * (st.BORN + 1) for _ in range(st.C)))),
        ]:
            bad = mutate(probe_state)
            raised = False
            try:
                model_step(bad, 'mcl1')
            except (ValueError, EOFError, TypeError):
                raised = True
            if not raised:
                raise RuntimeError('provenance negative test not rejected: ' + label)
            negative.append({'case': label, 'rejected': True})

        # 3. Budget rejection branches and lifecycle reset on reject.
        start692 = state_from_event_post(load_event(692))
        normal_next, normal_info = model_step(start692, 'mcl1')
        raw = normal_info['raw_total']
        comp = normal_info['composition_cost_charged']
        if comp <= 0:
            raise RuntimeError('expected nonzero control/composition cost at step 693')
        base_fixed_latent = normal_info['base_cost'] + FIXED_HISTORY_COST + LATENT_RETENTION_COST

        def branch_case(label, grant):
            nxt, info = model_step(start692, 'mcl1', grant=grant)
            ok = True
            details = {}
            if label in ('raw_over_budget', 'composition_over_budget', 'raw_exact_boundary'):
                ok = (info['status'] == 'CREDIT_REJECT' and
                      info['compare_charged'] is False and
                      info['composition_cost_charged'] == 0 and
                      info['charged_cost'] == base_fixed_latent and
                      info['rows_out'] == info['X'] and
                      info['cleared'] == [] and
                      nxt['cursor'] == start692['cursor'] + 1 and
                      nxt['tick'] == start692['tick'] + 1 and
                      nxt['tape'] == start692['tape'] and
                      nxt['credit'] == grant - base_fixed_latent)
                details = {'status': info['status'], 'charged_cost': info['charged_cost'],
                           'compare_charged': info['compare_charged'], 'cleared': len(info['cleared']),
                           'rows_equal_pre_rel': info['rows_out'] == info['X'],
                           'credit_out': nxt['credit'], 'tick_out': nxt['tick'],
                           'cursor_out': nxt['cursor'], 'tape_preserved': nxt['tape'] == start692['tape']}
            else:
                ok = (info['status'] == 'COMMIT' and
                      info['compare_charged'] is True and
                      info['charged_cost'] == grant and
                      info['requested_cost'] == grant and
                      nxt['credit'] == 0 and
                      info['rows_out'] == normal_info['rows_out'] and
                      info['history_out'] == normal_info['history_out'] and
                      info['cleared'] == normal_info['cleared'])
                details = {'status': info['status'], 'charged_cost': info['charged_cost'],
                           'requested_cost': info['requested_cost'], 'credit_out': nxt['credit'],
                           'rows_match_normal': info['rows_out'] == normal_info['rows_out'],
                           'history_match_normal': info['history_out'] == normal_info['history_out']}
            if not ok:
                raise RuntimeError('budget case failed ' + label + ' ' + json.dumps(details))
            return {'label': label, 'grant': grant, 'ok': ok, 'details': details}

        budget_cases = [
            branch_case('raw_over_budget', raw - 1),
            branch_case('composition_over_budget', raw + comp - 1),
            branch_case('raw_exact_boundary', raw),
            branch_case('exact_request_boundary', raw + comp),
        ]
        # lifecycle reset on reject branch from archived status-boundary fixture (step99)
        e99 = load_event(99)
        X99 = tuple(map(tuple, e99['pre_rel']))
        H99 = tuple(map(tuple, e99['history_before']))
        dm99 = {(j, k): (h, x) for j, k, h, x in diff(H99, X99)}
        reset_slots = [j for j in range(st.C) if H99[j][st.S] == 3 and X99[j][st.S] == 2]
        if not reset_slots:
            raise RuntimeError('no status reset slot at step99')
        Hrej, _ = _latent_history(H99, X99, dm99, frozenset())
        reset_ok = all(Hrej[j] == X99[j] for j in reset_slots)
        if not reset_ok:
            raise RuntimeError('reject lifecycle reset test failed')
        budget_reset_test = {
            'fixture_step': 99, 'reset_slots': reset_slots,
            'reset_row_equals_X': reset_ok,
            'title': 'frozen _latent_history(H, X, delta, empty) resets status-changed rows even on credit reject',
        }

        # 4. Paired successor fixtures selected by frozen archive criterion only.
        archived_fixtures = []
        for t in R['validation']['event_steps']:
            e = load_event(t)
            if e.get('conflict') and t + 1 <= 40001:
                try:
                    if len(load_event(t + 1)['accepted']) > 0:
                        archived_fixtures.append(t)
                except Exception:
                    pass
        if archived_fixtures != FIXTURE_STEPS:
            raise RuntimeError('fixture selection mismatch ' + str(archived_fixtures))
        paired = []
        aggregate = {r: collections.Counter() for r in ('frozen', 'mcl1')}
        delta_metrics = collections.Counter()
        per_fixture_deltas = []
        model_match_count = 0
        metric_keys = ['accepted', 'accepted_child_rel', 'accepted_material_write_pairs',
                       'accepted_control_write_pairs', 'material_cells_changed',
                       'child_material_cells_changed', 'filled_cells',
                       'actual_get_distinct_keys', 'actual_get_material_keys', 'total_changed_fields']
        production_metric_keys = [x for x in metric_keys if x != 'accepted_control_write_pairs']
        for t in archived_fixtures:
            e = load_event(t)
            fs = state_from_event_post(e)
            cs, cand_charged, cand_comp = candidate_post_state(e)
            f = fs
            c = cs
            steps = []
            for k in range(1, SUCCESSOR_STEPS + 1):
                f, fi = model_step(f, 'frozen')
                c, ci = model_step(c, 'mcl1')
                # verify frozen model matches archived archive post-state at t+k
                arch = state_from_event_post(load_event(t + k))
                if not (f['rows'] == arch['rows'] and f['history'] == arch['history'] and
                        f['credit'] == arch['credit'] and f['tick'] == arch['tick'] and f['cursor'] == arch['cursor']):
                    raise RuntimeError('frozen model archive mismatch ' + str(t) + '+' + str(k))
                model_match_count += 1
                for rule, info in (('frozen', fi), ('mcl1', ci)):
                    for mk in metric_keys:
                        aggregate[rule][mk] += info['metrics'][mk]
                    aggregate[rule]['step_count'] += 1
                steps.append({
                    'step': t + k, 'frozen': {'status': fi['status'], 'charged': fi['charged_cost'], **fi['metrics']},
                    'mcl1': {'status': ci['status'], 'charged': ci['charged_cost'],
                             'chosen': ci['rule_info'].get('chosen', {}), **ci['metrics']},
                    'rows_diff_count': len(diff(f['rows'], c['rows'])),
                    'history_diff_count': len(diff(f['history'], c['history'])),
                })
            ff = {mk: sum(s['frozen'][mk] for s in steps) for mk in metric_keys}
            cc = {mk: sum(s['mcl1'][mk] for s in steps) for mk in metric_keys}
            diff_summary = {mk: cc[mk] - ff[mk] for mk in metric_keys}
            for mk, v in diff_summary.items():
                delta_metrics[mk] += v
            per_fixture_deltas.append({'fixture_step': t, 'frozen': ff, 'mcl1': cc, 'delta': diff_summary})
            paired.append({'fixture_step': t, 'start_candidate_charged': cand_charged,
                           'start_candidate_composition_cost': cand_comp,
                           'start_row_diff_count': len(diff(fs['rows'], cs['rows'])),
                           'steps': steps})
        if model_match_count != len(archived_fixtures) * SUCCESSOR_STEPS:
            raise RuntimeError('frozen model match incomplete')
        negative_control = [
            {'fixture_step': x['fixture_step'], 'delta': x['delta']['accepted_control_write_pairs']}
            for x in per_fixture_deltas if x['delta']['accepted_control_write_pairs'] < 0]
        criteria = {
            'frozen_model_archive_matches': model_match_count,
            'total_fixture_steps': len(archived_fixtures) * SUCCESSOR_STEPS,
            'production_metric_keys': production_metric_keys,
            'no_negative_per_fixture_production_delta': all(
                all(x['delta'][mk] >= 0 for mk in production_metric_keys) for x in per_fixture_deltas),
            'per_fixture_control_write_decreases_informational': negative_control,
            'candidate_aggregate_strictly_greater': all(
                aggregate['mcl1'][mk] > aggregate['frozen'][mk]
                for mk in ('accepted', 'material_cells_changed', 'child_material_cells_changed',
                           'filled_cells', 'actual_get_material_keys')),
            'all_steps_commit': all(s[r]['status'] == 'COMMIT' for p in paired for s in p['steps'] for r in ('frozen', 'mcl1')),
            'zero_native': len(native) == 0,
        }
        if not all([criteria['no_negative_per_fixture_production_delta'], criteria['candidate_aggregate_strictly_greater'],
                    criteria['all_steps_commit'], criteria['zero_native']]):
            raise RuntimeError('successor criteria failed ' + json.dumps(criteria))

        # 5. optimized_compose equivalence check on 191 conflict events.
        opt_match = 0
        for t in R['validation']['event_steps']:
            e = load_event(t)
            if not e.get('conflict'):
                continue
            X = tuple(map(tuple, e['pre_rel']))
            H = tuple(map(tuple, e['history_before']))
            tick = int(e['tick'])
            active = tuple(j for j, r in enumerate(X) if r[st.S] in (2, 3))
            occ = tuple(j for j, r in enumerate(X) if r[st.S])
            rels = tuple(sorted((r for j in active for k in range(0, 92, 4)
                                 if (r := rel.derive(X, j, k, tick, occ, active)) is not None),
                                key=lambda r: (r.actor, r.address)))
            dm = {(j, k): (h, x) for j, k, h, x in diff(H, X)}
            el = tuple(r for r in rels if r.writes and (eff(r) & dm.keys()))
            a = mcl.compose_candidate(X, H, el, tick, mcl.RULE_PRIMARY)
            b = optimized_compose(X, H, el, tick)
            if not (a['chosen_values'] == b['chosen_values'] and a['rows'] == b['rows'] and
                    a['accepted_ids'] == tuple(sorted((r.actor, r.address) for r in b['accepted'])) and
                    a['history_cleared'] == b['history_cleared'] and a['status'] == b['status'] == 'COMMIT' and
                    a['composition_cost'] == b['composition_cost']):
                raise RuntimeError('optimized equivalence mismatch ' + str(t))
            opt_match += 1
    finally:
        sys.setprofile(None)

    out = {
        'schema': 'C_UH2_MCL1_R8_VALIDATION_V1',
        'role': 'B/C zero-native R8 candidate validation; pending independent D audit and A adjudication',
        'inputs': {
            'archive': str(args.archive),
            'recomposition_result_sha256': RECOMP_SHA,
            'c_candidate_script_sha256': C_SCRIPT_SHA,
            'd_mcl_sidecar_gz_sha256': D_MCL_GZ_SHA,
            'd_mcl_sidecar_uncompressed_sha256': D_MCL_RAW_SHA,
            'd_r8_result_sha256': D_R8_RESULT_SHA,
        },
        'workload_refinement': {
            'conflict_events': workload['events'],
            'combinations_total': workload['combinations'],
            'naive_reference': {
                'conflict_events': 191,
                'accepted_relation_visits_total': workload['naive_relation_visits'],
                'effective_read_key_visits_total': workload['naive_effective_key_visits'],
                'matches_d_5330_55288': True,
                'formula_per_event': 'C*|base| + sum_k (C/|V_k|)*sum_v |W_k(v)| relation visits; C*sum_{base}|eff| + sum_k (C/|V_k|)*sum_v sum_{r in W_k(v)}|eff(r)| key visits',
                'simple_upper_bound_per_event': 'C*|eligible| relation visits; C*sum_{eligible}|eff(r)| key visits',
            },
            'optimized_bitmask_arbitration': {
                'accepted_relation_visits_total': workload['preprocess_relation_visits'],
                'effective_read_key_visits_total': workload['preprocess_effective_key_visits'],
                'combo_mask_ops_total': workload['combo_mask_ops'],
                'combo_popcounts_total': workload['combo_popcounts'],
                'combo_tuple_evals_total': workload['combo_tuple_evals'],
                'combo_lex_compares_total': workload['combo_lex_compares'],
                'matches_naive_choices': work_choice_match,
                'matches_candidate_implementation': opt_match,
                'formula_per_event': 'preprocess once over eligible: |eligible| relation visits and sum_eligible|eff| key visits; per combo: K bitwise-OR mask ops, 1 popcount, 1 tuple eval, K lex compares',
                'worst_case_bound_per_event': 'preprocess <= |eligible| relation visits + sum_eligible|eff| key visits; combo work <= C*K mask ops + C popcounts + C tuple evals + C*K lex compares; C=product_k |V_k|, K=#conflict fields',
                'observed_maxima': dict(workload_max),
                'cost_note': 'optimized arbitration preserves abstract control_cost and candidate law; operation counts are explicit work-model evidence, not a D04 credit conversion or wall-clock proof',
            },
        },
        'provenance_and_interface': {
            'interface': 'model_step(full_state, rule, grant) validates full legal state and derives offered/eligible internally; no caller eligible argument; frozen/mcl1/mcl1_optimized share transport/cost/history semantics',
            'negative_provenance_tests': negative,
            'fixtures_state_valid': len(archived_fixtures) * 2 + 1,
            'budget_rejection_note': 'relation-commit atomic rejection, NOT whole-tick rollback: retains pre_rel INPUT/AGE/GATE changes, rows_out=X, no clears, charged=base+fixed+latent, compare/composition uncharged, lifecycle reset via _latent_history(H,X,delta,empty), tape preserved, tick/cursor +1',
        },
        'budget_rejection_tests': {
            'start_fixture_step': 692, 'next_step': 693,
            'normal_raw_total': raw, 'normal_candidate_composition_cost': comp,
            'normal_requested_cost': raw + comp,
            'base_plus_fixed_plus_latent': base_fixed_latent,
            'branch_cases': budget_cases,
            'lifecycle_reset_on_reject_fixture': budget_reset_test,
        },
        'successor_paired_fixtures': {
            'selection_rule': 'all conflict events among the 270 frozen snapshots whose archived frozen t+1 has accepted>0 (criterion uses frozen archive only, not candidate outcomes)',
            'fixture_steps': archived_fixtures,
            'successor_steps_per_fixture': SUCCESSOR_STEPS,
            'primary_chronological_witness': archived_fixtures[0],
            'frozen_model_matches_archived_steps': model_match_count,
            'aggregate_frozen': dict(aggregate['frozen']),
            'aggregate_mcl1': dict(aggregate['mcl1']),
            'aggregate_delta_mcl1_minus_frozen': dict(delta_metrics),
            'criteria': criteria,
            'per_fixture_summary': per_fixture_deltas,
            'paired_fixture_details': paired,
            'boundary': 'fixed counterfactual paired fixtures only; candidate branch is not the archived natural trajectory, not stitched into original next preimages, and not evidence of future natural viability or machine-endogenous organization',
        },
        'native_calls': native,
    }
    args.out.write_text(json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps({
        'status': 'R8_ZERO_NATIVE_VALIDATION_COMPLETE_PENDING_D_AUDIT',
        'workload_naive': [workload['naive_relation_visits'], workload['naive_effective_key_visits']],
        'workload_optimized': [workload['preprocess_relation_visits'], workload['preprocess_effective_key_visits'],
                               workload['combo_mask_ops'], workload['combo_popcounts']],
        'budget_cases_ok': [x['label'] for x in budget_cases],
        'successor_fixtures': len(archived_fixtures),
        'aggregate_frozen': dict(aggregate['frozen']),
        'aggregate_mcl1': dict(aggregate['mcl1']),
        'criteria': criteria,
        'native_calls': native,
    }, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
