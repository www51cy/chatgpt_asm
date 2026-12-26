#!/usr/bin/env python3
"""Zero-native-transition design analysis from actual JCC1b native endpoint with corrected post-physical attribution, rejection ledger, and strict product-consumer tests."""
import gzip, hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'bases/U1-R/src'))
from u1r import state as st, relations as rel, physics, resources
from u1r import unified_basis_v1 as ub, unified_history_v2 as uh
from u1r.combination_v1 import _latent_history, HistoryWorld

ENDPOINT = ROOT / 'artifacts/U1_R_UNIFIED/unified_history_v2/jcc1b_native10_run/boundary_10.json.gz'
EVENT_DIR = ROOT / 'artifacts/U1_R_UNIFIED/unified_history_v2/jcc1b_native10_run'
OUT = HERE / 'jcc1b_next_widechar_design_result.json'
EXPECTED_ENDPOINT_DIGEST = 'c1d9a071179df9763dda5b753c4a6fcb495c5826981c6426acbcd231de9aee3f'
EXPECTED_ENDPOINT_SHA = 'c83874dd161d4fcb70e74d0b717b83fcd5aa5d4355d4a593ad15c98994472675'
TOKENS = [('ABSENT', st.ABSENT), ('Ming_26126', 26126), ('ASCII_65', 65)]

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def key(r):
    return (int(r.actor), int(r.address), r.kind, tuple(int(x) for x in r.word),
            tuple((tuple(int(x) for x in k), int(v)) for k, v in r.writes))
def map_key_from_dict(r):
    return (int(r['actor']), int(r['address']), r['kind'], tuple(int(x) for x in r['word']),
            tuple((tuple(int(x) for x in k), int(v)) for k, v in r['writes']))
def event_map_key(r):
    return (int(r['actor']), int(r['address']), r['kind'], tuple(int(x) for x in r['word']),
            tuple((tuple(int(x) for x in k), int(v)) for k, v in r['writes']))

forbidden = []
def guard(frame, event, arg):
    if event == 'call':
        name = frame.f_code.co_name; fname = frame.f_code.co_filename
        if '/u1r/' in fname and (name in {'step', 'step_uh2', 'prepare', 'physical', 'advance_state', 'advance_uh2',
                                          'evolve', '_evolve_uh2', '_successor'} or name.startswith(('step_', 'advance_', 'evolve', '_evolve'))):
            forbidden.append(name)
            raise RuntimeError('forbidden native transition entry: ' + name)

def stage_pure(X, H, t, tok, remove_pred=None):
    active = tuple(i for i, r in enumerate(X) if r[st.S] in (2, 3))
    occ = tuple(i for i, r in enumerate(X) if r[st.S])
    rows = X
    input_changes = []
    if tok != st.ABSENT:
        for j in active:
            rows = physics.input_one(rows, j, tok, active)
        input_changes = [[j, k, int(X[j][st.M + k]), int(rows[j][st.M + k])]
                         for j in range(st.C) for k in range(48)
                         if int(X[j][st.M + k]) != int(rows[j][st.M + k])]
    after_input = rows
    age_releases = []
    for j in occ:
        rows, kk = physics.age_one(rows, j, t, occ); age_releases.extend(kk)
    after_age = rows
    gates = []
    for j in active:
        rows, gg = physics.gate_one(rows, j, active)
        if gg is not None: gates.append(gg)
    after_gate = rows
    G = rows
    offers = [r for j in active for a in range(0, 92, 4)
              if (r := rel.derive(rows, j, a, t, occ, active)) is not None]
    delta = ub._delta_dict(H, rows)
    eligible_all = [r for r in offers if r.writes and uh._effective_reads(r) & delta.keys()]
    eligible = [r for r in eligible_all if not (remove_pred is not None and remove_pred(r))]
    status = 'COMMIT'; Y = rows; commit = (); comp = 0; blocked = []; rejected = ()
    if eligible:
        _, nonmat, nontern, invalid, rejected, part, pvalues, conflicts, lookups, comp = ub._prepare_composition(rows, eligible)
        blocked = sorted(set(nonmat) | set(nontern) | set(invalid))
        Y, _, commit, _, _, _, _, _, status = ub._compose_ub1(rows, part, pvalues, conflicts, lookups, t)
    compare_cost = sum(1 + len(uh._effective_reads(r)) for r in offers)
    base_cost = resources.work_cost(active, occ, tok, range(0, 92, 4))
    requested = base_cost + uh.FIXED_HISTORY_COST + uh.LATENT_RETENTION_COST + compare_cost + comp
    raw_total = requested - comp
    if raw_total > st.GRANT or requested > st.GRANT:
        status = 'CREDIT_REJECT'; Y = rows; commit = ()
    clear = frozenset(k for r in commit for k in uh._effective_reads(r) if k in delta)
    Hn, retained = _latent_history(H, rows, delta, clear)
    # correct attribution baseline: post INPUT/AGE/GATE G vs committed post-state Y
    mat_changes = [[j, k, int(G[j][k]), int(Y[j][k])] for j in range(st.C)
                   for k in range(st.M, st.BORN) if int(G[j][k]) != int(Y[j][k])]
    ctrl_changes = [[j, k, int(G[j][k]), int(Y[j][k])] for j in range(st.C)
                    for k in range(0, st.M) if int(G[j][k]) != int(Y[j][k])]
    mat_changes_vs_pre_physical_X = [[j, k, int(X[j][k]), int(Y[j][k])] for j in range(st.C)
                                     for k in range(st.M, st.BORN) if int(X[j][k]) != int(Y[j][k])]
    # actual-get values and realized writes relative to G
    reads_coords = {}; read_values = {}; writes_props = {}; realized = {}
    occ_after = tuple(i for i, r in enumerate(G) if r[st.S])
    for rr in commit:
        tr = {}
        rel.derive(G, rr.actor, rr.address, t, occ_after, active, audit=tr)
        rk = key(rr)
        reads_coords[rk] = [tuple(int(x) for x in k) for k, _ in tr.get('consumed', ())]
        read_values[rk] = [[list(map(int, k)), int(v)] for k, v in tr.get('consumed', ())]
        writes_props[rk] = [[list(map(int, k)), int(v)] for k, v in rr.writes]
        real = []
        for k, v in rr.writes:
            c = (int(k[0]), int(k[1]))
            if st.M <= c[1] < st.BORN and int(Y[c[0]][c[1]]) == int(v) and int(G[c[0]][c[1]]) != int(v):
                real.append({'coord': list(c), 'pre_G': int(G[c[0]][c[1]]), 'post_Y': int(v)})
        realized[rk] = real
    return Y, Hn, {
        'tick': t, 'token': int(tok), 'status': status,
        'requested_cost': int(requested), 'raw_total_before_comp': int(raw_total),
        'within_GRANT': bool(status == 'COMMIT' and requested <= st.GRANT),
        'blocked_keys': [list(x) for x in blocked], 'blocked_key_count': len(blocked),
        'blocked_key_markers': blocked,
        'rejected_relation_count': len(rejected),
        'input_changes_count': len(input_changes), 'input_changes_sample': input_changes[:8],
        'age_releases': age_releases, 'gate_event_count': len(gates),
        'offered_count': len(offers), 'eligible_count': len(eligible),
        'eligible_all_count': len(eligible_all),
        'committed_maps': [{'actor': int(r.actor), 'address': int(r.address), 'kind': r.kind,
                            'word': list(r.word), 'writes': [[list(k), int(v)] for k, v in r.writes],
                            'reads': [[list(k), int(v)] for k, v in r.reads]} for r in commit],
        'material_changes': mat_changes, 'control_changes': ctrl_changes,
        'material_changes_vs_pre_physical_X_NOT_ATTRIBUTION': mat_changes_vs_pre_physical_X,
        'delta_keys': [list(x) for x in sorted(delta.keys())],
        'reads_coords': reads_coords, 'read_values': read_values, 'writes_props': writes_props,
        'realized_by_map': realized,
        '_phase_rows': {'after_input': after_input, 'after_age': after_age, 'after_gate': after_gate, 'G': G, 'Y': Y, 'H_after': Hn},
    }

def main():
    raw_gz = ENDPOINT.read_bytes()
    raw_cp = gzip.decompress(raw_gz)
    e = json.loads(raw_cp); img = e['image']['world']
    X0 = tuple(tuple(int(x) for x in r) for r in img['base']['rows'])
    H0 = tuple(tuple(int(x) for x in r) for r in img['history'])
    tick0 = int(img['base']['tick'])
    ep_w = uh.restore_uh2(raw_cp)
    assert ep_w.digest() == EXPECTED_ENDPOINT_DIGEST
    assert hashlib.sha256(ep_w.checkpoint()).hexdigest() == EXPECTED_ENDPOINT_SHA
    end_maps = set()
    for i in range(1, 11):
        ev = json.loads(gzip.decompress((EVENT_DIR / ('event_%02d.json.gz' % i)).read_bytes()))
        for r in ev.get('committed_participating', []):
            end_maps.add(event_map_key(r))
    def old_pred(r):
        if int(r.actor) not in (1, 2) or int(r.address) != 48: return False
        if tuple(int(x) for x in r.word) != (0, 2, 0, 2): return False
        ws = tuple((tuple(int(x) for x in k), int(v)) for k, v in r.writes)
        return (int(r.actor) == 1 and ws == (((0, 9), 0),)) or (int(r.actor) == 2 and ws == (((0, 12), 1),))
    old_keys_identity = {
        (1, 48, 'WRITE', (0, 2, 0, 2), (((0, 9), 0),)),
        (2, 48, 'WRITE', (0, 2, 0, 2), (((0, 12), 1),)),
    }
    ext_tokens = [st.ABSENT, 26126, 26126, 65, st.ABSENT, 26126, 26126, 65]
    ext_names = ['ABSENT', 'Ming_26126', 'Ming_26126', 'ASCII_65'] * 2

    def run_arm(cut_old=False):
        X, H = X0, H0; stages = []; states = []; pre_states = []
        for i, tok in enumerate(ext_tokens):
            pre_states.append((X, H))
            Y, Hn, rec = stage_pure(X, H, tick0 + i, tok, old_pred if cut_old else None)
            stages.append(rec); states.append((Y, Hn)); X, H = Y, Hn
        return stages, states, pre_states

    stages, states, pre_states = run_arm(False)
    cut_stages, cut_states, _ = run_arm(True)
    # production attribution by exact identity relative to post-physical G
    old_realized = []; new_realized = []
    for i, rec in enumerate(stages):
        for rk, real in rec['realized_by_map'].items():
            if not real: continue
            is_old = any(rk == ok for ok in old_keys_identity)
            if is_old:
                old_realized.append({'stage': i, 'map_key': rk, 'realized_material': real})
            elif rk not in end_maps:
                new_realized.append({'stage': i, 'map_key': rk, 'realized_material': real})
    # local same-preimage old-identity cut at each stage
    local_cuts = []
    for i, tok in enumerate(ext_tokens):
        Xpre, Hpre = pre_states[i]
        Ycut, Hcut, rec_cut = stage_pure(Xpre, Hpre, tick0 + i, tok, old_pred)
        base = stages[i]; Ybase, Hbase = states[i]
        local_cuts.append({
            'stage': i, 'token': int(tok),
            'rows_equal_baseline': Ycut == Ybase,
            'history_equal_baseline': Hcut == Hbase,
            'base_material_changes_vs_G': base['material_changes'],
            'cut_material_changes_vs_G': rec_cut['material_changes'],
            'baseline_realized_material_total': sum(len(v) for v in base['realized_by_map'].values()),
            'cut_realized_material_total': sum(len(v) for v in rec_cut['realized_by_map'].values()),
            'material_result_differs': base['material_changes'] != rec_cut['material_changes'],
            'state_or_history_differs': (Ycut != Ybase) or (Hcut != Hbase),
            'cut_status': rec_cut['status'], 'base_status': base['status'],
        })
    # strict adjacent and all-pair product value identity / reader necessity tests
    def phase_values_pre_read(stage_idx, coord):
        pr = stages[stage_idx]['_phase_rows']
        return {'after_input': int(pr['after_input'][coord[0]][coord[1]]),
                'after_age': int(pr['after_age'][coord[0]][coord[1]]),
                'after_gate': int(pr['after_gate'][coord[0]][coord[1]]),
                'G_pre_relation': int(pr['G'][coord[0]][coord[1]])}
    def phase_values_all(stage_idx, coord):
        out = phase_values_pre_read(stage_idx, coord)
        out['Y_post_relation'] = int(stages[stage_idx]['_phase_rows']['Y'][coord[0]][coord[1]])
        return out
    def actual_get_at_stage(stage_idx, rk, coord):
        for c, v in stages[stage_idx]['read_values'].get(rk, []):
            if tuple(c) == tuple(coord): return int(v)
        return None
    def reader_cut_necessary(stage_idx, reader_key):
        Xpre, Hpre = pre_states[stage_idx]; tok = ext_tokens[stage_idx]
        Yb, Hb = states[stage_idx]; base = stages[stage_idx]
        Yc, Hc, rec_c = stage_pure(Xpre, Hpre, tick0 + stage_idx, tok,
                                   lambda r: key(r) == reader_key)
        base_real = [x for x in base['realized_by_map'].get(reader_key, [])]
        cut_real = [x for x in rec_c['realized_by_map'].get(reader_key, [])]
        L = []
        for item in base_real:
            c = tuple(item['coord']); v = int(item['post_Y'])
            ycut = int(Yc[c[0]][c[1]])
            if ycut != v:
                L.append({'coord': list(c), 'baseline_reader_product_value': v, 'cut_value': ycut})
        return {
            'status': rec_c['status'],
            'baseline_reader_realized_count': len(base_real),
            'cut_reader_realized_count': len(cut_real),
            'baseline_material_changes': base['material_changes'],
            'cut_material_changes': rec_c['material_changes'],
            'material_result_changed': base['material_changes'] != rec_c['material_changes'],
            'reader_target_product_value_necessity_set_L': L,
            'reader_target_product_value_necessary': bool(L),
            'reader_specific_realization_lost': bool(base_real and not cut_real),
            'reader_specific_identity_change_is_not_necessity': True,
            'complete_state_changed': Yc != Yb or Hc != Hb,
        }
    adjacent_edges = []; all_candidates = []
    # product events list: (stage, coord, value, producer key)
    products = []
    for i, rec in enumerate(stages):
        for rk, real in rec['realized_by_map'].items():
            for item in real:
                products.append({'stage': i, 'producer': rk, 'coord': tuple(item['coord']),
                                 'value': int(item['post_Y'])})
    # adjacent pairs
    for p in products:
        i = p['stage']; c = p['coord']; v = p['value']
        if i + 1 >= len(stages): continue
        for rr in stages[i + 1]['committed_maps']:
            rk = map_key_from_dict(rr)
            got = actual_get_at_stage(i + 1, rk, c)
            if got is None: continue
            own_real = stages[i + 1]['realized_by_map'].get(rk, [])
            # retention boundary is up to actual read (G); reader's post-write Y excluded
            retained = all(x == v for x in phase_values_pre_read(i + 1, c).values())
            edge = {
                'product_stage': i, 'reader_stage': i + 1,
                'product_coord': list(c), 'product_value': v,
                'reader_actual_get_value': got,
                'value_identity_immediate': got == v,
                'value_retained_through_phases_to_reader': retained,
                'reader_own_realized_material_count': len(own_real),
                'reader_own_material_realized': bool(own_real),
                'adjacent_strict_chain_candidate': bool(got == v and retained and own_real),
            }
            if edge['adjacent_strict_chain_candidate']:
                edge['reader_single_cut_test'] = reader_cut_necessary(i + 1, rk)
                edge['reader_single_cut_necessary'] = bool(edge['reader_single_cut_test']['reader_target_product_value_necessary'])
            adjacent_edges.append(edge)
    # all product-before-read pairs including non-adjacent
    for p in products:
        i = p['stage']; c = p['coord']; v = p['value']
        for j in range(i + 1, len(stages)):
            for rr in stages[j]['committed_maps']:
                rk = map_key_from_dict(rr)
                got = actual_get_at_stage(j, rk, c)
                if got is None: continue
                own_real = stages[j]['realized_by_map'].get(rk, [])
                # candidate requires actual get of same coordinate and reader own material realization
                if not own_real: continue
                # retention through intermediate stages includes their phases+Y boundaries;
                # at the reader stage retention boundary stops at G (actual read), excluding reader's post-write Y.
                intermediate_ok = True
                for k in range(i + 1, j):
                    if not all(x == v for x in phase_values_all(k, c).values()):
                        intermediate_ok = False; break
                    if int(states[k][0][c[0]][c[1]]) != v:
                        intermediate_ok = False; break
                reader_pre_read_ok = all(x == v for x in phase_values_pre_read(j, c).values())
                strict = bool(got == v and intermediate_ok and reader_pre_read_ok and own_real)
                item = {
                    'product_stage': i, 'reader_stage': j,
                    'producer': p['producer'], 'reader': rk,
                    'product_coord': list(c), 'product_value': v,
                    'reader_actual_get_value': got,
                    'value_identity': got == v,
                    'intermediate_stages_all_phases_and_boundaries_equal': intermediate_ok,
                    'reader_stage_pre_read_phases_equal_excluding_post_reader_Y': reader_pre_read_ok,
                    'reader_own_realized_material_count': len(own_real),
                    'candidate_product_before_read_with_own_reader_change': True,
                    'strict_sustained_value_identity_chain_candidate': strict,
                    'reader_single_cut_test': reader_cut_necessary(j, rk),
                }
                # necessity is specified reader target product value loss L(r), not identity disappearance or global unrelated diff alone
                item['reader_single_cut_necessary_product_value'] = bool(
                    item['reader_single_cut_test']['reader_target_product_value_necessary'])
                item['reader_single_cut_necessary'] = item['reader_single_cut_necessary_product_value']
                item['complete_strict_chain'] = bool(strict and item['reader_single_cut_necessary'])
                all_candidates.append(item)
    # joint/minimal reader cut groups for all candidate readers per stage:
    # single deletion leaving same material result is not necessary; simultaneous deletion can be helpful.
    joint_cut_groups = []
    by_stage_readers = {}
    for item in all_candidates:
        by_stage_readers.setdefault(item['reader_stage'], set()).add(item['reader'])
    for stg in sorted(by_stage_readers):
        rkeys = sorted(by_stage_readers[stg], key=repr)
        Xpre, Hpre = pre_states[stg]; tok = ext_tokens[stg]
        base = stages[stg]; base_mat = base['material_changes']
        target_products = {}
        for rk in rkeys:
            for item in base['realized_by_map'].get(rk, []):
                c = tuple(item['coord']); target_products[c] = int(item['post_Y'])
        subsets = []
        minimal = []
        for r in range(1, len(rkeys) + 1):
            for inds in __import__('itertools').combinations(range(len(rkeys)), r):
                subset = [rkeys[i] for i in inds]
                pred = lambda rel_r, subset=set(subset): key(rel_r) in subset
                Yc, Hc, rec_c = stage_pure(Xpre, Hpre, tick0 + stg, tok, pred)
                L = [{'coord': list(c), 'baseline_group_product_value': v, 'cut_value': int(Yc[c[0]][c[1]])}
                     for c, v in sorted(target_products.items()) if int(Yc[c[0]][c[1]]) != v]
                changed = bool(L)
                subsets.append({'reader_indices': list(inds), 'keys': [[kk[0], kk[1], kk[2], list(kk[3]), [[list(c),v] for c,v in kk[4]]] for kk in subset],
                                'group_product_necessity_set_L': L,
                                'material_result_changed': changed,
                                'cut_material_changes': rec_c['material_changes'],
                                'status': rec_c['status']})
                if changed:
                    existing_min_sets = [set(m['reader_keys_idx']) for m in minimal]
                    if not any(set(inds) > prev for prev in existing_min_sets):
                        minimal.append({'reader_keys_idx': list(inds), 'keys': subsets[-1]['keys'],
                                        'group_product_necessity_set_L': L,
                                        'cut_material_changes': rec_c['material_changes']})
        joint_cut_groups.append({
            'stage': stg, 'reader_count': len(rkeys),
            'reader_keys': [[kk[0], kk[1], kk[2], list(kk[3]), [[list(c),v] for c,v in kk[4]]] for kk in rkeys],
            'baseline_material_changes': base_mat,
            'subset_tests': subsets,
            'minimal_material_helping_sets': minimal,
            'single_necessary_keys': [subsets[i]['keys'] for i,s in enumerate(subsets) if len(s['reader_indices']) == 1 and s['material_result_changed']],
            'has_joint_only_helpful_pair_or_group': any(len(m['reader_keys_idx']) > 1 for m in minimal),
        })
    # predicted boundary checkpoints (pure static boundary construction; no native step)
    orig_tape = tuple(ep_w.base.tape); new_tape = orig_tape + tuple(ext_tokens)
    base0 = st.World('unified', X0, tick0, new_tape, int(ep_w.base.cursor), int(ep_w.base.credit))
    uw0 = uh.UH2World(HistoryWorld(base0, H0)); cp0 = uw0.checkpoint()
    pred_bounds = []; tape = new_tape
    for i, (Y, Hn) in enumerate(states):
        credit = int(st.GRANT) - int(stages[i]['requested_cost'])
        bw = st.World('unified', Y, tick0 + i + 1, tape, int(ep_w.base.cursor) + i + 1, credit)
        uw = uh.UH2World(HistoryWorld(bw, Hn)); cp = uw.checkpoint()
        pred_bounds.append({'step': i + 1, 'tick': tick0 + i + 1, 'cursor': int(ep_w.base.cursor) + i + 1,
                            'credit': credit, 'world_digest': uw.digest(),
                            'checkpoint_sha256': hashlib.sha256(cp).hexdigest(),
                            'restore_matches': uh.restore_uh2(cp).digest() == uw.digest(),
                            'requested_cost': stages[i]['requested_cost'], 'token': int(ext_tokens[i])})
    # sanitize stages for JSON
    def sanitize_stage(x):
        y = {k: v for k, v in x.items() if k != '_phase_rows'}
        return {
            'tick': y['tick'], 'token': y['token'], 'status': y['status'],
            'requested_cost': y['requested_cost'], 'raw_total_before_comp': y['raw_total_before_comp'],
            'within_GRANT': y['within_GRANT'], 'blocked_keys': y['blocked_keys'],
            'blocked_key_count': y['blocked_key_count'], 'rejected_relation_count': y['rejected_relation_count'],
            'input_changes_count': y['input_changes_count'], 'input_changes_sample': y['input_changes_sample'],
            'age_releases': y['age_releases'], 'gate_event_count': y['gate_event_count'],
            'offered_count': y['offered_count'], 'eligible_count': y['eligible_count'],
            'eligible_all_count': y['eligible_all_count'], 'committed_maps': y['committed_maps'],
            'material_changes_vs_post_physical_G': y['material_changes'],
            'control_changes_vs_post_physical_G': y['control_changes'],
            'material_changes_vs_pre_physical_X_NOT_ATTRIBUTION': y['material_changes_vs_pre_physical_X_NOT_ATTRIBUTION'],
            'delta_keys': y['delta_keys'],
            'reads_coords': {repr(k): [list(c) for c in vv] for k, vv in y['reads_coords'].items()},
            'read_values': {repr(k): vv for k, vv in y['read_values'].items()},
            'writes_props': {repr(k): vv for k, vv in y['writes_props'].items()},
            'realized_by_map': {repr(k): vv for k, vv in y['realized_by_map'].items()},
        }
    result = {
        'schema': 'u1r-uh2-jcc1b-next-widechar-design-v3-corrected-necessity-and-retention',
        'status': 'ZERO_TRANSITION_PURE_DESIGN_NOT_AUTHORIZED_NOT_RUN',
        'audit_correction_ref': 'D AUD-997-1002 + AUD-1003-1006',
        'source_endpoint': {'path': str(ENDPOINT.relative_to(ROOT)), 'gzip_sha256': sha(ENDPOINT),
                            'envelope_sha256': EXPECTED_ENDPOINT_SHA, 'world_digest': ep_w.digest(),
                            'tick': tick0, 'cursor': int(ep_w.base.cursor), 'credit': int(ep_w.base.credit),
                            'tape': [int(x) for x in ep_w.base.tape],
                            'endpoint_committed_map_types': len(end_maps)},
        'extension_experiment': {
            'tokens': ext_tokens, 'token_names': ext_names, 'window_steps': len(ext_tokens),
            'new_tokens_are_external_input_not_natural_history': True,
            'new_identity_checkpoint': {
                'schema': uw0.image()['schema'], 'candidate_id': uh.CANDIDATE_ID,
                'world_digest': uw0.digest(), 'checkpoint_sha256': hashlib.sha256(cp0).hexdigest(),
                'restore_matches': uh.restore_uh2(cp0).digest() == uw0.digest(),
                'tick': tick0, 'cursor': int(ep_w.base.cursor), 'credit': int(ep_w.base.credit),
                'extended_tape_len': len(new_tape), 'checkpoint_image': uw0.image(),
            },
            'predicted_boundaries': pred_bounds,
            'predicted_endpoint': pred_bounds[-1],
            'all_predicted_restore_matches': all(b['restore_matches'] for b in pred_bounds),
        },
        'phase_results': {
            'baseline_stages': [sanitize_stage(x) for x in stages],
            'old_cut_stages': [sanitize_stage(x) for x in cut_stages],
            'all_stages_commit_q_legal_within_GRANT': all(s['status'] == 'COMMIT' and s['within_GRANT'] for s in stages + cut_stages),
            'stage_statuses': [s['status'] for s in stages],
            'blocked_keys_counts_baseline': [s['blocked_key_count'] for s in stages],
            'blocked_keys_total_baseline': sum(s['blocked_key_count'] for s in stages),
            'rejected_relation_counts_baseline': [s['rejected_relation_count'] for s in stages],
            'rejected_relation_total_baseline': sum(s['rejected_relation_count'] for s in stages),
            'material_changing_stage_indices_vs_G': [i for i, s in enumerate(stages) if s['material_changes']],
            'baseline_complete_states_distinct': len(set((repr(a), repr(b)) for a, b in states)),
            'nonperiodic_complete_states_in_window': len(set((repr(a), repr(b)) for a, b in states)) == len(states),
        },
        'corrected_production_attribution': {
            'basis': 'post INPUT/AGE/GATE G before relation commit -> post relation Y; proposal must equal final Y and differ from G',
            'old_exact_realized_records': sanitize_stage({'tick':0,'token':0,'status':'','requested_cost':0,'raw_total_before_comp':0,'within_GRANT':True,'blocked_keys':[],'blocked_key_count':0,'rejected_relation_count':0,'input_changes_count':0,'input_changes_sample':[],'age_releases':[],'gate_event_count':0,'offered_count':0,'eligible_count':0,'eligible_all_count':0,'committed_maps':[],'material_changes':[],'control_changes':[],'material_changes_vs_pre_physical_X_NOT_ATTRIBUTION':[],'delta_keys':[],'reads_coords':{},'read_values':{},'writes_props':{},'realized_by_map':{}}) if False else
                [{'stage': x['stage'], 'map_key': [x['map_key'][0], x['map_key'][1], x['map_key'][2], list(x['map_key'][3]), [[list(k),v] for k,v in x['map_key'][4]]], 'realized_material': x['realized_material']} for x in old_realized],
            'old_exact_realized_count': len(old_realized),
            'new_relation_realized_records': [{'stage': x['stage'], 'map_key': [x['map_key'][0], x['map_key'][1], x['map_key'][2], list(x['map_key'][3]), [[list(k),v] for k,v in x['map_key'][4]]], 'realized_material': x['realized_material']} for x in new_realized],
            'new_relation_realized_count': len(new_realized),
            'retracted_old_counts': {'old_claimed_2_actual_4': True, 'new_claimed_6_actual_4': True},
        },
        'consumer_and_causal_tests': {
            'local_same_preimage_old_identity_cut': local_cuts,
            'local_cut_material_diff_stages': [x['stage'] for x in local_cuts if x['material_result_differs']],
            'local_cut_history_only_diff_stages': [x['stage'] for x in local_cuts if x['rows_equal_baseline'] and (not x['history_equal_baseline']) and not x['material_result_differs']],
            'local_cut_no_state_diff_stages': [x['stage'] for x in local_cuts if x['rows_equal_baseline'] and x['history_equal_baseline']],
            'sustained_from_start_old_cut_state_diff_stages': [i for i in range(len(stages)) if states[i] != cut_states[i]],
            'adjacent_edges': adjacent_edges,
            'adjacent_edge_count': len(adjacent_edges),
            'adjacent_strict_chain_candidate_count': sum(1 for x in adjacent_edges if x['adjacent_strict_chain_candidate']),
            'adjacent_strict_necessary_chain_count': sum(1 for x in adjacent_edges if x.get('reader_single_cut_necessary')),
            'all_product_before_read_candidates': all_candidates,
            'all_candidate_count': len(all_candidates),
            'all_candidates_strict_sustained_value_identity_count': sum(1 for x in all_candidates if x['strict_sustained_value_identity_chain_candidate']),
            'all_candidates_product_value_single_cut_necessary_count': sum(1 for x in all_candidates if x['reader_single_cut_necessary_product_value']),
            'all_candidates_necessary_complete_chain_count': sum(1 for x in all_candidates if x['complete_strict_chain']),
            'joint_reader_minimal_cut_groups': joint_cut_groups,
            'retention_boundary_definition': 'up to pre-relation G at actual read; reader post-write Y excluded; intermediate stages include phases+Y boundaries',
            'necessity_definition': 'L(r)={actual reader G->Y product (c,v): cut Y[c]!=v}; single necessary iff L nonempty; global diff or identity loss alone not necessity; joint minimal cuts record group product loss sets',
        },
        'native_step_calls': len(forbidden),
        'authorization_status': 'NO_NATIVE_RUN_AUTHORIZED_THIS_ROUND; not a confirmation native prereg; future native requires separate purpose, D admission, and user one-shot authorization',
        'scope': 'pure frozen-relationship corrected attribution/consumption design; external tape extension not natural continuation; no recursive accumulation/new native capability; current strict product-consumer chain negative in this window',
    }
    OUT.write_text(json.dumps(result, sort_keys=True, indent=1) + '\n')
    print(json.dumps({
        'forbidden_calls': len(forbidden),
        'old_exact_count': len(old_realized), 'new_relation_count': len(new_realized),
        'blocked_keys_counts': [s['blocked_key_count'] for s in stages],
        'rejected_counts': [s['rejected_relation_count'] for s in stages],
        'local_material_diff_stages': [x['stage'] for x in local_cuts if x['material_result_differs']],
        'local_history_only_stages': [x['stage'] for x in local_cuts if x['rows_equal_baseline'] and not x['history_equal_baseline'] and not x['material_result_differs']],
        'local_no_state_diff_stages': [x['stage'] for x in local_cuts if x['rows_equal_baseline'] and x['history_equal_baseline']],
        'adjacent_edges': len(adjacent_edges), 'adjacent_strict': sum(1 for x in adjacent_edges if x['adjacent_strict_chain_candidate']),
        'all_candidates': len(all_candidates), 'strict_value_identity': sum(1 for x in all_candidates if x['strict_sustained_value_identity_chain_candidate']),
        'product_value_single_cut_necessary': sum(1 for x in all_candidates if x['reader_single_cut_necessary_product_value']),
        'joint_minimal_cut_groups': [(g['stage'], [m['reader_keys_idx'] for m in g['minimal_material_helping_sets']]) for g in joint_cut_groups if g['has_joint_only_helpful_pair_or_group']],
        'complete_chain': sum(1 for x in all_candidates if x['complete_strict_chain']),
        'states_distinct': len(set((repr(a), repr(b)) for a, b in states)),
        'pred_endpoint_digest': pred_bounds[-1]['world_digest'],
    }, sort_keys=True))

if __name__ == '__main__':
    sys.setprofile(guard)
    try: main()
    finally: sys.setprofile(None)
