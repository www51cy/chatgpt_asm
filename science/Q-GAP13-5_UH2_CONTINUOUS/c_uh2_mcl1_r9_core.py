#!/usr/bin/env python3
"""UH2-MCL1 R9 zero-native core: strict legal-state interface and revised
full-path optimized arbitration model.

No native transition is called. State validation delegates to frozen
u1r.state.World/HistoryWorld; model_step derives offered/eligible internally
from the full state and implements frozen/fail-closed budget semantics.
"""
import collections, gzip, hashlib, json, math, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCHIVE_DEFAULT = Path('/root/uh2_origin200_run_20261228_03/archive')
sys.path.insert(0, str(ROOT / 'bases/U1-R/src'))
from u1r import state as st, relations as rel, physics, resources, unified_history_v2 as uh
from u1r.unified_basis_v1 import _prepare_composition, _compose_ub1
from u1r.combination_v1 import _latent_history, LATENT_RETENTION_COST
from u1r.transition import FIXED_HISTORY_COST

CORE_REQUIRED_KEYS = {'rows', 'history', 'tick', 'tape', 'cursor', 'credit', 'profile'}

NATIVE_GUARD = []
def _native_guard(frame, event, arg):
    if event == 'call' and '/u1r/' in frame.f_code.co_filename.replace('\\', '/'):
        n = frame.f_code.co_name
        if n.startswith(('step', 'advance', 'evolve', '_evolve', 'prepare')) or n in (
                '_successor', 'physical', '_physical', 'step_uh2', 'advance_uh2'):
            NATIVE_GUARD.append(n)
            raise RuntimeError('native forbidden: ' + n)

def install_guard():
    NATIVE_GUARD.clear()
    sys.setprofile(_native_guard)
    return NATIVE_GUARD


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def diff(a, b):
    return [[j, k, v, w] for j, (r, s) in enumerate(zip(a, b))
            for k, (v, w) in enumerate(zip(r, s)) if v != w]


def bump(work, **kw):
    if work is not None:
        for k, v in kw.items():
            work[k] = work.get(k, 0) + v


def load_event(t, archive=None):
    archive = Path(archive or ARCHIVE_DEFAULT)
    n = (t - 1) // 128 + 1
    nm = f'event_{t:05d}.json.gz'
    d = archive / f'segment_{n:05d}'
    cb = (d / 'CLOSE.json').read_bytes()
    c = json.loads(cb)
    if cb != canon(c) or c.get('schema') != 'UH2_RAW_SEGMENTS_V1' or c.get('segment') != n:
        raise RuntimeError('bad CLOSE ' + str(n))
    ent = c['files'][nm]
    gz = (d / nm).read_bytes()
    raw = gzip.decompress(gz)
    if len(gz) != ent['bytes'] or sha(gz) != ent['sha256'] or sha(raw) != ent['raw_sha256']:
        raise RuntimeError('event hash mismatch ' + str(t))
    e = json.loads(raw)
    if e.get('tick') != t - 1:
        raise RuntimeError('tick mismatch ' + str(t))
    return e


def strict_validate_state(state):
    """Delegate full legal X/H/epoch/tape/credit validation to frozen classes."""
    if type(state) is not dict or set(state) != CORE_REQUIRED_KEYS:
        raise ValueError('state must be exact dict of full state keys')
    rows = state['rows']
    history = state['history']
    tape = state['tape']
    if type(rows) is not tuple or any(type(r) is not tuple for r in rows):
        raise ValueError('rows must tuple of tuples')
    if type(history) is not tuple or any(type(r) is not tuple for r in history):
        raise ValueError('history must tuple of tuples')
    if type(tape) is not tuple:
        raise ValueError('tape must tuple')
    base = st.World(state['profile'], rows, state['tick'], tape, state['cursor'], state['credit'])
    hw = st.HistoryWorld(base, history)
    return base, hw


def state_dict(base, hw):
    return {
        'rows': tuple(tuple(int(x) for x in r) for r in base.rows),
        'history': tuple(tuple(int(x) for x in r) for r in hw.history),
        'tick': int(base.tick),
        'tape': tuple(int(x) for x in base.tape),
        'cursor': int(base.cursor),
        'credit': int(base.credit),
        'profile': base.profile,
    }


def is_legal_state(state):
    try:
        strict_validate_state(state)
        return True
    except (ValueError, TypeError):
        return False


def is_executable_state(state):
    try:
        w, _ = strict_validate_state(state)
        return w.cursor < len(w.tape)
    except (ValueError, TypeError):
        return False


def state_from_event_post(e):
    b = e['image']['world']['base']
    s = {
        'rows': tuple(tuple(int(x) for x in r) for r in b['rows']),
        'history': tuple(tuple(int(x) for x in r) for r in e['history_after']),
        'tick': int(b['tick']),
        'tape': tuple(int(x) for x in b['tape']),
        'cursor': int(b['cursor']),
        'credit': int(b['credit']),
        'profile': b['profile'],
    }
    strict_validate_state(s)
    return s


def candidate_post_state_from_event(e):
    """MCL1 first-step post state from a certified archived event pre-state."""
    X = tuple(map(tuple, e['pre_rel']))
    H = tuple(map(tuple, e['history_before']))
    tick = int(e['tick'])
    active = tuple(j for j, row in enumerate(X) if row[st.S] in (2, 3))
    occ = tuple(j for j, row in enumerate(X) if row[st.S])
    rels = tuple(sorted([r for j in active for k in range(0, 92, 4)
                         if (r := rel.derive(X, j, k, tick, occ, active)) is not None],
                        key=lambda r: (r.actor, r.address)))
    delta = {(j, k): (h, x) for j, k, h, x in diff(H, X)}
    eff_cache = {r: uh._effective_reads(r) for r in rels}
    eligible = tuple(r for r in rels if r.writes and (eff_cache[r] & delta.keys()))
    # use the audited reference MCL1 composition solely to construct the fixed
    # candidate start state; full work is measured in model_step separately.
    import importlib.util
    spec = importlib.util.spec_from_file_location('mcl_ref', HERE / 'c_uh2_minimal_composition_law_v1.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for k, v in dict(st=st, rel=rel, uh=uh, _prepare_composition=_prepare_composition,
                     _compose_ub1=_compose_ub1, _latent_history=_latent_history).items():
        setattr(mod, k, v)
    o = mod.compose_candidate(X, H, eligible, tick, mod.RULE_PRIMARY)
    if o['status'] != 'COMMIT':
        raise RuntimeError('candidate start noncommit')
    raw = (int(e['base_cost']) + int(e['history_fixed_cost']) +
           int(e['compare_cost']) + int(e['latent_retention_cost']))
    charged = raw + int(o['composition_cost'])
    if charged > st.GRANT:
        raise RuntimeError('candidate start over budget')
    b = e['image']['world']['base']
    s = {
        'rows': tuple(tuple(int(x) for x in r) for r in o['rows']),
        'history': tuple(tuple(int(x) for x in r) for r in o['history_after']),
        'tick': int(b['tick']),
        'tape': tuple(int(x) for x in b['tape']),
        'cursor': int(b['cursor']),
        'credit': st.GRANT - charged,
        'profile': b['profile'],
    }
    strict_validate_state(s)
    return s, charged, int(o['composition_cost'])


def _out_bucket(work, name, n=1):
    if work is not None:
        work[name] = work.get(name, 0) + n


def compose_optimized_full(X, H, eligible, tick, rel_masks, work=None):
    """Single-full-path MCL1 optimized composition with explicit counters.

    rel_masks maps every eligible relation to its delta-key bitmask (built once
    by the caller/step from one effective_reads call per offered relation).
    """
    delta_keys = sorted({(j, k) for j in range(st.C) for k in range(st.BORN + 1)
                         if H[j][k] != X[j][k]})
    # Frozen material/control classification is called exactly once.
    bump(work, frozen_prepare_calls=1,
         prepare_input_relations=len(eligible),
         prepare_input_read_entries=sum(len(r.reads) for r in eligible),
         prepare_input_write_entries=sum(len(r.writes) for r in eligible),
         dict_allocations=2)  # _collect_values values dict + caller structures
    (_, nonmat, nontern, invalid_table, rejected, base_part, pvalues0,
     material_conflicts, material_lookups, material_cost) = _prepare_composition(X, eligible)
    bump(work,
         prepare_output_nonmaterial=len(nonmat),
         prepare_output_nonternary=len(nontern),
         prepare_output_invalid_table=len(invalid_table),
         prepare_output_participating=len(base_part),
         prepare_output_material_conflicts=len(material_conflicts),
         prepare_output_table_lookups=len(material_lookups),
         prepare_output_rejected=len(rejected))
    # One pass over eligible builds conflict groups and verifies single-key writers.
    groups = {}
    writers = {}
    bad = set()
    bump(work, scan_relation_visits=len(eligible),
         scan_write_entries=sum(len(r.writes) for r in eligible),
         dict_allocations=2 + len(nonmat),
         list_allocations=len(nonmat))
    for k in nonmat:
        groups[k] = collections.Counter()
        writers[k] = collections.defaultdict(list)
    for r in eligible:
        for k, v in r.writes:
            if k in groups:
                if len(r.writes) != 1:
                    bad.add(k)
                groups[k][v] += 1
                writers[k][v].append(r)
    resolvable = []
    fallback = []
    for k in nonmat:
        if k in ((0, st.P0), (0, st.R0)) and k not in bad and writers[k]:
            resolvable.append(k)
        else:
            fallback.append(k)
    # base mask once over base_part
    base_mask = 0
    for r in base_part:
        base_mask |= rel_masks[r]
    bump(work, base_mask_or_ops=len(base_part))
    accepted = tuple(base_part)
    chosen = {}
    control_cost = 0
    clear_mask = None
    choices_enum = 0
    if resolvable:
        fields = list(resolvable)
        masks = {k: {} for k in fields}
        total_writer_or = 0
        for k in fields:
            for v, rs in writers[k].items():
                m = 0
                for r in rs:
                    m |= rel_masks[r]
                    total_writer_or += 1
                masks[k][v] = m
        bump(work, value_mask_or_ops=total_writer_or,
             dict_allocations=1 + len(fields))
        sorted_values = [sorted(groups[k]) for k in fields]
        bump(work, sorted_calls=len(fields),
             sorted_elements=sum(len(vs) for vs in sorted_values),
             sort_comparison_bound=sum(max(0, len(vs) * int(math.ceil(math.log2(len(vs))))) if len(vs) > 1 else 0 for vs in sorted_values))
        best_score = None
        best_combo = None
        best_mask = None
        for combo in __import__('itertools').product(*sorted_values):
            choices_enum += 1
            bump(work, combo_tuple_evals=1, combo_tuple_elements=len(fields))
            support = 0
            mask = base_mask
            for k, v in zip(fields, combo):
                support += groups[k][v]
                mask |= masks[k][v]
                bump(work, combo_support_adds=1, combo_mask_or_ops=1)
            hist = mask.bit_count()
            bump(work, combo_popcounts=1, combo_score_allocs=1)
            if best_score is None:
                best_score = (support, hist)
                best_combo = combo
                best_mask = mask
            else:
                bump(work, combo_score_compares=1)
                # sorted product order means earlier equal tuple is lex smaller
                if (support, hist) > best_score:
                    best_score = (support, hist)
                    best_combo = combo
                    best_mask = mask
        chosen = dict(zip(fields, best_combo))
        winners = []
        for k, v in zip(fields, best_combo):
            winners.extend(writers[k][v])
        bump(work, winner_gather_relation_visits=len(winners))
        accepted = tuple(sorted(tuple(base_part) + tuple(winners), key=lambda r: (r.actor, r.address)))
        bump(work, accepted_sort_calls=1, accepted_sort_elements=len(accepted),
             accepted_sort_comparison_bound=len(accepted) * int(math.ceil(math.log2(max(2, len(accepted))))) if accepted else 0)
        control_cost = sum(4 + 2 * len(groups[k]) + sum(groups[k].values()) for k in fields) + choices_enum
        clear_mask = best_mask
        bump(work, control_cost_sum=control_cost)
    else:
        clear_mask = base_mask
    # Build pvalues and call frozen compose helper once.
    pvalues = {}
    pv_set_alloc = 0
    for r in accepted:
        bump(work, pvalues_relation_visits=1, pvalues_write_entries=len(r.writes))
        for k, v in r.writes:
            if k not in pvalues:
                pvalues[k] = set()
                pv_set_alloc += 1
            pvalues[k].add(v)
            bump(work, pvalues_set_adds=1)
    bump(work, pvalues_dict_alloc=1, pvalues_set_allocations=pv_set_alloc,
         frozen_compose_calls=1,
         compose_input_relations=len(accepted),
         compose_input_pvalue_entries=len(pvalues),
         compose_input_write_entries=sum(len(r.writes) for r in accepted),
         compose_material_lookups=len(material_lookups))
    rows, attempted, commit, _, _, table_lookups, _, realization, status = _compose_ub1(
        X, accepted, pvalues, material_conflicts, tuple(material_lookups), tick)
    if status == 'COMMIT':
        clear_keys = []
        mm = clear_mask
        while mm:
            lsb = mm & -mm
            idx = lsb.bit_length() - 1
            clear_keys.append(delta_keys[idx])
            mm -= lsb
            bump(work, clear_decode_key_visits=1)
        cleared = frozenset(clear_keys)
        bump(work, frozenset_allocations=1,
             cleared_cards=len(cleared))
    else:
        cleared = frozenset()
        bump(work, frozenset_allocations=1)
    return {
        'rows': rows,
        'accepted': tuple(commit),
        'status': status,
        'chosen_values': {f'{k[0]}:{k[1]}': v for k, v in chosen.items()},
        'control_cost': control_cost,
        'material_cost': material_cost,
        'composition_cost': material_cost + control_cost,
        'cleared': cleared,
        'resolvable_fields': tuple(resolvable),
        'fallback_fields': tuple(fallback),
        'choices_enumerated': choices_enum,
        'work_snapshot': dict(work) if work is not None else None,
    }


def model_step(state, rule='mcl1_optimized', grant_override=None, test_mode=False, work=None):
    """Strict full-state step model; no native transition."""
    if grant_override is not None:
        if not test_mode:
            raise ValueError('grant_override requires isolated test_mode')
        if type(grant_override) is not int or not (0 <= grant_override <= st.GRANT):
            raise ValueError('grant_override must be 0..frozen GRANT')
    grant = st.GRANT if grant_override is None else grant_override
    if rule not in ('frozen', 'mcl1_optimized', 'mcl1_reference'):
        raise ValueError('rule')
    base, hw = strict_validate_state(state)
    if base.cursor >= len(base.tape):
        raise EOFError('legal saved EOF state has no executable next input')
    rows = [list(r) for r in base.rows]
    H = tuple(tuple(int(x) for x in r) for r in hw.history)
    t = int(base.tick)
    token = int(base.tape[base.cursor])
    active = tuple(j for j in range(st.C) if rows[j][st.S] in (2, 3))
    occ = tuple(j for j in range(st.C) if rows[j][st.S])
    bump(work, input_calls=len(active), age_steps=len(occ), active_slots=len(active),
         occupied_slots=len(occ))
    for j in active:
        rows = physics.input_one(rows, j, token, active)
        bump(work, input_one_calls=1)
    releases = []
    for j in occ:
        rows, kill = physics.age_one(rows, j, t, occ)
        releases.extend(kill)
        bump(work, age_one_calls=1)
    gates = []
    for j in active:
        rows, e = physics.gate_one(rows, j, active)
        if e is not None:
            gates.append(tuple(e))
        bump(work, gate_one_calls=1)
        if e is not None:
            bump(work, gate_revivals=1)
    X = tuple(tuple(r) for r in rows)
    windows = range(48 if base.profile == 'compat' else 0, 92, 4)
    rels = []
    gets = {}
    for j in active:
        for k in windows:
            aud = {}
            rr = rel.derive(X, j, k, t, occ, active, audit=aud)
            bump(work, derive_window_calls=1)
            if rr is not None:
                rels.append(rr)
                gets[rr] = {tuple(key) for key, _ in aud['consumed']}
    rels = tuple(sorted(rels, key=lambda r: (r.actor, r.address)))
    bump(work, offered_relations=len(rels), gets_derived_relations=len(gets))
    bump(work, work_cost_calls=1, arithmetic_usage_calls=1)
    base_cost = resources.work_cost(active, occ, token, windows)
    resources.arithmetic_usage(active, token, releases)
    delta = {(j, k): (H[j][k], X[j][k]) for j in range(st.C) for k in range(st.BORN + 1)
             if H[j][k] != X[j][k]}
    delta_keys = sorted(delta)
    delta_index = {key: i for i, key in enumerate(delta_keys)}
    bump(work, delta_keys=len(delta_keys))
    # Single effective_reads call per offered relation; one mask build.
    eff_cache = {}
    rel_masks = {}
    compare_cost = 0
    for r in rels:
        es = uh._effective_reads(r)
        eff_cache[r] = es
        bump(work, effective_reads_calls=1, effective_read_returned_cardinality=len(es))
        compare_cost += 1 + len(es)
        m = 0
        for key in es:
            bump(work, delta_key_checks=1)
            if key in delta:
                m |= 1 << delta_index[key]
                bump(work, mask_bit_set_ops=1)
        rel_masks[r] = m
    eligible = tuple(r for r in rels if r.writes and rel_masks[r])
    bump(work, offered_eff_calls=len(rels), eligible_relations=len(eligible),
         mask_storage_peak_bits=len(eligible) * len(delta_keys))
    raw = base_cost + FIXED_HISTORY_COST + compare_cost + LATENT_RETENTION_COST
    if base_cost + FIXED_HISTORY_COST + LATENT_RETENTION_COST > grant:
        raise ValueError('envelope rejects base+fixed+latent')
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
        bump(work, credit_reject_raw=1)
    elif rule == 'frozen':
        bump(work, frozen_prepare_calls=1, frozen_compose_calls=1,
             prepare_input_relations=len(eligible),
             prepare_input_read_entries=sum(len(r.reads) for r in eligible),
             prepare_input_write_entries=sum(len(r.writes) for r in eligible))
        (_, nonmat, nontern, invalid, rejected, part, pv, mat_conf,
         lookups, matcost) = _prepare_composition(X, eligible)
        requested = raw + matcost
        if requested > grant:
            status = 'CREDIT_REJECT'
            bump(work, credit_reject_composition=1)
        else:
            bump(work, compose_input_relations=len(part),
                 compose_input_pvalue_entries=len(pv),
                 compose_input_write_entries=sum(len(r.writes) for r in part),
                 compose_material_lookups=len(lookups))
            rows2, attempted, commit, _, _, _, _, _, status = _compose_ub1(
                X, part, pv, mat_conf, tuple(lookups), t)
            charged = requested
            compare_charged = True
            comp_charged = matcost
            if status == 'COMMIT':
                rows_out = rows2
                accepted_obj = list(commit)
                keys = []
                mm = 0
                for r in commit:
                    mm |= rel_masks[r]
                while mm:
                    lsb = mm & -mm
                    keys.append(delta_keys[lsb.bit_length() - 1])
                    bump(work, clear_decode_key_visits=1)
                    mm -= lsb
                cleared = frozenset(keys)
                bump(work, frozenset_allocations=1, cleared_cards=len(cleared))
            else:
                rows_out = X
                cleared = frozenset()
                accepted_obj = []
        rule_info = {'conflict': [list(k) for k in sorted(set(nonmat) | set(nontern) | set(invalid))]}
    elif rule == 'mcl1_optimized':
        o = compose_optimized_full(X, H, eligible, t, rel_masks, work)
        compcost = o['composition_cost']
        requested = raw + compcost
        if requested > grant:
            status = 'CREDIT_REJECT'
            bump(work, credit_reject_composition=1)
        else:
            status = o['status']
            charged = requested
            compare_charged = True
            comp_charged = compcost
            if status == 'COMMIT':
                rows_out = o['rows']
                accepted_obj = list(o['accepted'])
                cleared = o['cleared']
            else:
                rows_out = X
                accepted_obj = []
                cleared = frozenset()
            rule_info = {'chosen': o['chosen_values'], 'control_cost': o['control_cost'],
                         'material_cost': o['material_cost']}
    else:  # mcl1_reference
        import importlib.util
        spec = importlib.util.spec_from_file_location('mcl_ref', HERE / 'c_uh2_minimal_composition_law_v1.py')
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        for k, v in dict(st=st, rel=rel, uh=uh, _prepare_composition=_prepare_composition,
                         _compose_ub1=_compose_ub1, _latent_history=_latent_history).items():
            setattr(mod, k, v)
        o = mod.compose_candidate(X, H, eligible, t, mod.RULE_PRIMARY)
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
            else:
                rows_out = X
                accepted_obj = []
                cleared = frozenset()
            rule_info = {'chosen': o['chosen_values'], 'control_cost': o['control_arbitration_cost'],
                         'material_cost': o['material_composition_cost']}
    H_new, retained = _latent_history(H, X, delta, cleared)
    bump(work, latent_history_calls=1, latent_history_delta_keys=len(delta),
         latent_history_cleared_keys=len(cleared),
         latent_history_retained_keys=len(retained))
    next_tick = t + 1
    next_cursor = base.cursor + 1
    next_credit = grant - charged
    next_w = st.World(base.profile, tuple(tuple(r) for r in rows_out), next_tick,
                      base.tape, next_cursor, next_credit)
    next_hw = st.HistoryWorld(next_w, tuple(tuple(r) for r in H_new))
    next_state = state_dict(next_w, next_hw)
    metrics = {
        'accepted': len(accepted_obj),
        'accepted_child_rel': sum(1 for r in accepted_obj if any(k[0] == 1 and st.M <= k[1] < st.BORN for k, v in r.writes)),
        'accepted_material_write_pairs': sum(1 for r in accepted_obj for k, v in r.writes if st.M <= k[1] < st.BORN),
        'accepted_control_write_pairs': sum(1 for r in accepted_obj for k, v in r.writes if k[1] in (st.P0, st.R0)),
        'material_cells_changed': sum(1 for j, k, v, w in diff(X, rows_out) if st.M <= k < st.BORN),
        'child_material_cells_changed': sum(1 for j, k, v, w in diff(X, rows_out) if j == 1 and st.M <= k < st.BORN),
        'filled_cells': sum(1 for j, k, v, w in diff(X, rows_out) if st.M <= k < st.BORN and v == 3 and w in (0, 1, 2)),
        'total_changed_fields': len(diff(X, rows_out)),
        'actual_get_distinct_keys': len(set().union(*(gets[r] for r in accepted_obj)) if accepted_obj else set()),
        'actual_get_material_keys': len({k for r in accepted_obj for k in gets[r] if st.M <= k[1] < st.BORN}),
    }
    info = {
        'status': status, 'requested_cost': requested, 'charged_cost': charged,
        'base_cost': base_cost, 'compare_cost': compare_cost,
        'compare_charged': compare_charged, 'composition_cost_charged': comp_charged,
        'raw_total': raw, 'cleared': sorted(cleared), 'retained': tuple(tuple(k) for k in retained),
        'X': X, 'rows_out': tuple(tuple(r) for r in rows_out),
        'history_out': tuple(tuple(r) for r in H_new), 'delta': len(delta),
        'eligible_count': len(eligible), 'offered_count': len(rels),
        'offered_obj': rels, 'eligible_obj': eligible, 'accepted_obj': tuple(accepted_obj),
        'gets': gets, 'metrics': metrics, 'rule_info': rule_info,
        'active': active, 'releases': releases, 'gates': gates,
        'token': token, 'work_snapshot': dict(work) if work is not None else None,
    }
    return next_state, info
