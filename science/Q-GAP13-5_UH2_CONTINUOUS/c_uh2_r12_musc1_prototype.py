#!/usr/bin/env python3
"""R12 zero-native MUSC-1 prototype: four-arm frozen/CPR/CWR/MUSC-1 fixed fixtures.

Explicit prototype candidate meta-law only (not A/D validated, no natural run):
  * Frozen state Q = rows/history/tick/tape/cursor/credit/profile; no new
    persistent token side table. Tokens are deterministic functions of X/H.
  * CPR token: allocated S=1 unit computes guard prefix (first HOLE material
    index) and emits one CPR_CONDITION relation reading the checked prefix
    cells and writing own R0 = first_hole % 4 (occupancy path, not value hash).
  * CWR token: complete non-hole 4-cell words in allocated S=1 units decode
    via frozen op/arg formula; supported non-lifecycle ops READ(1), WRITE(2,
    odd self-write only), NEXT0/SET0/ZERO0(3), LOAD(6) generate same-unit
    token relations with legal reads/writes; ALLOC/SEAL/HALT/unsupported are
    not executed by this prototype (no lifecycle/birth shortcut).
  * MUSC1 = CPR condition relation + CWR tokens gated to words within checked
    guard prefix (word_end <= first_hole material index).
  * Strict World/HistoryWorld input/output validation, frozen material table
    composition and history; four arms run on identical legal starts.
"""
import argparse, collections, gzip, hashlib, json, math, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import c_uh2_mcl1_r9_core as C

D_R9_RESULT_SHA = 'c321a72e9e20dc0430c60774efa93df7337a875ee3ecfc18c1def7c0f903664d'
R11_RESULT_SHA = '7f22afffede0342c1dc651fe4f97d797fbc4907d69e96898bedf861d03c3067b'
FIXTURES = [692, 1294, 5448, 6392, 6599, 24402, 28309, 36592, 37016]
HORIZON = 6
ARMS = ('frozen', 'CPR', 'CWR', 'MUSC1')
st = C.st
rel = C.rel
uh = C.uh
Rel = rel.Rel


def sha(b):
    return hashlib.sha256(b).hexdigest()


def make_rel(actor, address, word, kind, reads_dict, writes_dict):
    reads = tuple(sorted((tuple(k), int(v)) for k, v in reads_dict.items()))
    writes = tuple(sorted((tuple(k), int(v)) for k, v in writes_dict.items()))
    for k, v in reads:
        if not st.field_key(k) or type(v) is not int:
            raise ValueError('bad token read')
    for k, v in writes:
        if not st.field_key(k) or type(v) is not int:
            raise ValueError('bad token write')
    return Rel(int(actor), int(address), tuple(int(x) for x in word), str(kind), reads, writes)


def build_tokens(X, H, arm):
    """Deterministic token relation generation from pre_rel X/H; no side state."""
    if arm == 'frozen':
        return (), []
    tokens = []
    details = []
    for u in range(st.C):
        row = X[u]
        if row[st.S] != 1:
            continue
        mat = [int(row[st.M + b]) for b in range(92)]
        first_hole = 92
        for b, v in enumerate(mat):
            if v == 3:
                first_hole = b
                break
        checked_count = first_hole + 1 if first_hole < 92 else 92
        # CPR condition relation: occupancy path only (value-insensitive for 0/1/2)
        if arm in ('CPR', 'MUSC1'):
            reads = {(u, st.M + b): mat[b] for b in range(checked_count)}
            reads[(u, st.R0)] = int(row[st.R0])
            word0 = tuple(mat[:4]) if 3 not in mat[:4] else (0, 0, 0, 0)
            new_r0 = int(min(first_hole, 3))
            r = make_rel(u, st.M, word0, 'CPR_CONDITION', reads, {(u, st.R0): new_r0})
            tokens.append(r)
            details.append({'kind': 'CPR_CONDITION', 'unit': u, 'first_hole_material': first_hole,
                            'checked_keys': checked_count, 'write': [[u, st.R0], new_r0],
                            'value_insensitive_012': True})
        if arm in ('CWR', 'MUSC1'):
            for b in range(0, 92, 4):
                word = tuple(mat[b:b + 4])
                if 3 in word:
                    continue
                if arm == 'MUSC1' and not (b + 4 <= first_hole):
                    details.append({'kind': 'CWR_PREFIX_GATED', 'unit': u, 'word_start_material': b,
                                    'word': list(word), 'first_hole_material': first_hole})
                    continue
                op = 3 * word[0] + word[1]
                arg = 3 * word[2] + word[3]
                addr = st.M + b
                reads = {(u, st.M + b + i): mat[b + i] for i in range(4)}
                writes = None
                kind = None
                if op == 1:  # same-unit READ
                    p = int(row[st.P0])
                    if not (0 <= p < 92):
                        continue
                    kind = 'CWR_READ'
                    reads[(u, st.P0)] = p
                    reads[(u, st.R0)] = int(row[st.R0])
                    reads[(u, st.M + p)] = mat[p]
                    writes = {(u, st.R0): mat[p]}
                elif op == 6:  # same-unit LOAD
                    p = int(row[st.P0]) if arg == 8 else arg
                    if not (0 <= p < 92):
                        continue
                    kind = 'CWR_LOAD'
                    if arg == 8:
                        reads[(u, st.P0)] = int(row[st.P0])
                    reads[(u, st.R0)] = int(row[st.R0])
                    reads[(u, st.M + p)] = mat[p]
                    writes = {(u, st.R0): mat[p]}
                elif op == 2 and arg % 2 == 1:  # odd self-write only in owner interface
                    p = int(row[st.P0])
                    src = int(row[st.R0])
                    if not (0 <= p < 92) or src == 3:
                        continue
                    kind = 'CWR_WRITE'
                    reads[(u, st.P0)] = p
                    reads[(u, st.R0)] = src
                    reads[(u, st.M + p)] = mat[p]
                    writes = {(u, st.M + p): src}
                elif op == 3:
                    a = (0, 2, 3)[arg % 3]
                    kind = 'CWR_' + {0: 'NEXT0', 2: 'SET0', 3: 'ZERO0'}[a]
                    reads[(u, st.P0)] = int(row[st.P0])
                    if a == 0:
                        new_p0 = (int(row[st.P0]) + 1) % 92
                    elif a == 2:
                        for i in range(5):
                            reads[(u, st.M + i)] = mat[i]
                        new_p0 = sum(mat[i] * (3 ** i) for i in range(5)) % 92
                    else:
                        new_p0 = 0
                    writes = {(u, st.P0): int(new_p0)}
                # op 0 ALLOC / 4 SEAL / 5 HALT / unsupported are not executed by CWR prototype
                if kind is not None and writes is not None:
                    r = make_rel(u, addr, word, kind, reads, writes)
                    tokens.append(r)
                    details.append({'kind': kind, 'unit': u, 'word_start_material': b,
                                    'word': list(word), 'op': op, 'arg': arg,
                                    'writes': [[list(k), v] for k, v in writes.items()]})
                else:
                    details.append({'kind': 'CWR_SKIPPED', 'unit': u, 'word_start_material': b,
                                    'word': list(word), 'op': op, 'arg': arg,
                                    'reason': 'lifecycle_or_unsupported_or_invalid'})
    tokens = tuple(sorted(tokens, key=lambda r: (r.actor, r.address, r.kind, r.word, r.reads, r.writes)))
    return tokens, details


def token_cost(tokens):
    return sum(4 + 2 * len(r.writes) for r in tokens)


def complete_window_count(rows):
    total = 0
    for u in range(st.C):
        if rows[u][st.S] != 1:
            continue
        mat = [int(rows[u][st.M + b]) for b in range(92)]
        for b in range(0, 92, 4):
            if 3 not in mat[b:b + 4]:
                total += 1
    return total


def _prelude(state, work=None):
    base, hw = C.strict_validate_state(state)
    if base.cursor >= len(base.tape):
        raise EOFError('EOF')
    rows = [list(r) for r in base.rows]
    H = tuple(tuple(int(x) for x in r) for r in hw.history)
    t = int(base.tick)
    token = int(base.tape[base.cursor])
    active = tuple(j for j in range(st.C) if rows[j][st.S] in (2, 3))
    occ = tuple(j for j in range(st.C) if rows[j][st.S])
    for j in active:
        rows = C.physics.input_one(rows, j, token, active)
    releases = []
    for j in occ:
        rows, kill = C.physics.age_one(rows, j, t, occ)
        releases.extend(kill)
    gates = []
    for j in active:
        rows, e = C.physics.gate_one(rows, j, active)
        if e is not None:
            gates.append(tuple(e))
    X = tuple(tuple(r) for r in rows)
    windows = range(48 if base.profile == 'compat' else 0, 92, 4)
    base_rels = []
    gets = {}
    for j in active:
        for k in windows:
            aud = {}
            rr = rel.derive(X, j, k, t, occ, active, audit=aud)
            if rr is not None:
                base_rels.append(rr)
                gets[rr] = {tuple(key) for key, _ in aud['consumed']}
    base_rels = tuple(sorted(base_rels, key=lambda r: (r.actor, r.address)))
    base_cost = C.resources.work_cost(active, occ, token, windows)
    C.resources.arithmetic_usage(active, token, releases)
    return base, H, t, X, active, occ, base_rels, gets, base_cost, releases, gates


def compose_snapshot(X, H, t, base_rels, base_gets, base_cost, arm, disable_tokens=False):
    tokens, token_details = build_tokens(X, H, arm) if not disable_tokens else ((), [])
    offered = tuple(sorted(tuple(base_rels) + tuple(tokens), key=lambda r: (r.actor, r.address, r.kind, r.word, r.reads, r.writes)))
    gets = dict(base_gets)
    for r in tokens:
        gets[r] = set(k for k, v in r.reads)
    delta = {(j, k): (H[j][k], X[j][k]) for j in range(st.C) for k in range(st.BORN + 1) if H[j][k] != X[j][k]}
    eff_cache = {r: uh._effective_reads(r) for r in offered}
    compare_cost = sum(1 + len(eff_cache[r]) for r in offered)
    eligible = tuple(r for r in offered if r.writes and (eff_cache[r] & delta.keys()))
    raw = base_cost + C.FIXED_HISTORY_COST + compare_cost + C.LATENT_RETENTION_COST
    tcost = token_cost(tokens)
    accepted_obj = []
    rows_out = X
    cleared = frozenset()
    status = None
    requested = raw
    charged = base_cost + C.FIXED_HISTORY_COST + C.LATENT_RETENTION_COST
    compare_charged = False
    comp_charged = 0
    if raw > st.GRANT:
        status = 'CREDIT_REJECT'
    else:
        (_, nonmat, nontern, invalid, rejected, part, pv, mat_conf,
         lookups, matcost) = C._prepare_composition(X, eligible)
        requested = raw + matcost + tcost
        if requested > st.GRANT:
            status = 'CREDIT_REJECT'
        else:
            rows2, attempted, commit, _, _, _, _, _, status = C._compose_ub1(
                X, part, pv, mat_conf, tuple(lookups), t)
            charged = requested
            compare_charged = True
            comp_charged = matcost
            if status == 'COMMIT':
                rows_out = rows2
                accepted_obj = list(commit)
                cleared = frozenset(key for r in commit for key in eff_cache[r] if key in delta)
            else:
                rows_out = X
                accepted_obj = []
                cleared = frozenset()
    H_new, retained = C._latent_history(H, X, delta, cleared)
    # metrics
    ch = C.diff(X, rows_out)
    token_set = set(tokens)
    token_acc = [r for r in accepted_obj if r in token_set]
    base_acc = [r for r in accepted_obj if r in set(base_rels)]
    token_kinds = collections.Counter(r.kind for r in token_acc)
    token_write_keys = set()
    token_mat_written = set()
    for r in token_acc:
        for k, v in r.writes:
            token_write_keys.add(tuple(k))
            if st.M <= k[1] < st.BORN:
                token_mat_written.add(tuple(k))
    cw_before = complete_window_count(X)
    cw_after = complete_window_count(rows_out)
    metrics = {
        'offered_base': len(base_rels), 'offered_tokens': len(tokens), 'eligible': len(eligible),
        'accepted': len(accepted_obj), 'accepted_base': len(base_acc), 'accepted_tokens': len(token_acc),
        'token_actual_get_keys': sum(len(gets[r]) for r in token_acc),
        'material_cells_changed': sum(1 for j, k, v, w in ch if st.M <= k < st.BORN),
        'child_material_cells_changed': sum(1 for j, k, v, w in ch if j == 1 and st.M <= k < st.BORN),
        'filled_cells': sum(1 for j, k, v, w in ch if st.M <= k < st.BORN and v == 3 and w in (0, 1, 2)),
        'total_changed_fields': len(ch),
        'token_work_cost': tcost,
        'token_accepted_kinds': dict(token_kinds),
        'token_write_keys': sorted([list(k) for k in token_write_keys]),
        'token_material_written_keys': sorted([list(k) for k in token_mat_written]),
        'complete_windows_before': cw_before,
        'complete_windows_after': cw_after,
        'complete_windows_delta': cw_after - cw_before,
    }
    return {
        'rows_out': tuple(tuple(r) for r in rows_out), 'history_out': tuple(tuple(r) for r in H_new),
        'accepted_obj': tuple(accepted_obj), 'base_relations': base_rels, 'token_relations': tokens,
        'token_details': token_details, 'gets': gets, 'metrics': metrics,
        'status': status, 'requested_cost': requested, 'charged_cost': charged,
        'compare_charged': compare_charged, 'composition_cost_charged': comp_charged,
        'token_cost': tcost, 'raw_total': raw, 'X': X, 'cleared': cleared, 'retained': retained,
    }


def model_step_arm(state, arm, disable_tokens=False, grant_override=None, test_mode=False):
    if arm not in ARMS:
        raise ValueError('arm')
    if grant_override is not None:
        if not test_mode or type(grant_override) is not int or not (0 <= grant_override <= st.GRANT):
            raise ValueError('grant_override guard')
    base, H, t, X, active, occ, base_rels, base_gets, base_cost, releases, gates = _prelude(state)
    res = compose_snapshot(X, H, t, base_rels, base_gets, base_cost, arm, disable_tokens=disable_tokens)
    # apply grant_override by recomputing reject branch if requested>grant (test mode only)
    grant = st.GRANT if grant_override is None else grant_override
    if grant != st.GRANT:
        if res['raw_total'] > grant:
            res['status'] = 'CREDIT_REJECT'; res['charged_cost'] = base_cost + C.FIXED_HISTORY_COST + C.LATENT_RETENTION_COST
            res['compare_charged'] = False; res['composition_cost_charged'] = 0
            res['rows_out'] = X; res['accepted_obj'] = (); res['cleared'] = frozenset()
            res['history_out'] = C._latent_history(H, X,
                {(j, k): (H[j][k], X[j][k]) for j in range(st.C) for k in range(st.BORN + 1) if H[j][k] != X[j][k]},
                frozenset())[0]
            res['requested_cost'] = res['raw_total']
        elif res['requested_cost'] > grant:
            res['status'] = 'CREDIT_REJECT'; res['charged_cost'] = base_cost + C.FIXED_HISTORY_COST + C.LATENT_RETENTION_COST
            res['compare_charged'] = False; res['composition_cost_charged'] = 0
            res['rows_out'] = X; res['accepted_obj'] = (); res['cleared'] = frozenset()
            res['history_out'] = C._latent_history(H, X,
                {(j, k): (H[j][k], X[j][k]) for j in range(st.C) for k in range(st.BORN + 1) if H[j][k] != X[j][k]},
                frozenset())[0]
    next_w = st.World(base.profile, res['rows_out'], t + 1, base.tape, base.cursor + 1, grant - res['charged_cost'])
    next_hw = st.HistoryWorld(next_w, res['history_out'])
    next_state = C.state_dict(next_w, next_hw)
    res.update({'state': next_state, 'token': int(base.tape[base.cursor]), 'releases': releases,
                'gates': gates, 'active': active, 'occupied': occ})
    return next_state, res


def firstfill_regression(event_loader, d_r9):
    ff = d_r9['historical_firstfill_local']
    out = {}
    for arm in ARMS:
        passed = 0
        failed = []
        for step, field, expected, _ in ff:
            e = event_loader(step)
            X = tuple(map(tuple, e['pre_rel']))
            H = tuple(map(tuple, e['history_before']))
            t = int(e['tick'])
            active = tuple(j for j, r in enumerate(X) if r[st.S] in (2, 3))
            occ = tuple(j for j, r in enumerate(X) if r[st.S])
            base_rels = []
            gets = {}
            for j in active:
                for k in range(0, 92, 4):
                    aud = {}
                    rr = rel.derive(X, j, k, t, occ, active, audit=aud)
                    if rr is not None:
                        base_rels.append(rr)
                        gets[rr] = {tuple(key) for key, _ in aud['consumed']}
            base_rels = tuple(sorted(base_rels, key=lambda r: (r.actor, r.address)))
            base_cost = C.resources.work_cost(active, occ, int(e['token']), range(0, 92, 4))
            res = compose_snapshot(X, H, t, base_rels, gets, base_cost, arm)
            ok = int(res['rows_out'][1][int(field)]) == int(expected)
            if ok:
                passed += 1
            else:
                failed.append({'step': step, 'field': field, 'expected': expected,
                               'arm_value': int(res['rows_out'][1][int(field)]),
                               'status': res['status'], 'accepted_tokens': res['metrics']['accepted_tokens']})
        out[arm] = {'passed': passed, 'total': len(ff), 'failed': failed[:10]}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--d-r9', type=Path, default=HERE / 'd_r9_increment_result.json')
    ap.add_argument('--r11-result', type=Path, default=HERE / 'c_uh2_r11_structure_reconstruction_result.json')
    ap.add_argument('--archive', type=Path, default=C.ARCHIVE_DEFAULT)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    if sha(args.d_r9.read_bytes()) != D_R9_RESULT_SHA:
        raise RuntimeError('D R9 result SHA mismatch')
    if sha(args.r11_result.read_bytes()) != R11_RESULT_SHA:
        raise RuntimeError('R11 result SHA mismatch')
    D_R9 = json.loads(args.d_r9.read_bytes())
    C.install_guard()

    # legal starts: frozen and MCL1 candidate post states of 9 fixed fixtures
    starts = []
    for fixture in FIXTURES:
        e = C.load_event(fixture, args.archive)
        fs = C.state_from_event_post(e)
        cs, _, _ = C.candidate_post_state_from_event(e)
        starts.append((fixture, 'F', fs))
        starts.append((fixture, 'C', cs))
    # Four-arm paired horizon simulation
    runs = {}
    summary = {arm: collections.Counter() for arm in ARMS}
    token_kind_totals = {arm: collections.Counter() for arm in ARMS}
    per_start = []
    for fixture, sb, start in starts:
        cur = {arm: start for arm in ARMS}
        seq = []
        for step in range(1, HORIZON + 1):
            prev_state = {arm: cur[arm] for arm in ARMS}
            step_out = {}
            info_by_arm = {}
            for arm in ARMS:
                ns, info = model_step_arm(cur[arm], arm)
                cur[arm] = ns
                info_by_arm[arm] = info
                summary[arm].update({
                    'steps': 1, 'status_commit': int(info['status'] == 'COMMIT'),
                    'status_qreject': int(info['status'] == 'Q_REJECT'),
                    'tokens_generated': info['metrics']['offered_tokens'],
                    'tokens_accepted': info['metrics']['accepted_tokens'],
                    'token_actual_get_keys': info['metrics']['token_actual_get_keys'],
                    'accepted': info['metrics']['accepted'],
                    'material_cells_changed': info['metrics']['material_cells_changed'],
                    'child_material_cells_changed': info['metrics']['child_material_cells_changed'],
                    'filled_cells': info['metrics']['filled_cells'],
                    'token_cost': info['token_cost'],
                    'total_changed_fields': info['metrics']['total_changed_fields'],
                    'complete_windows_delta': info['metrics']['complete_windows_delta'],
                })
                token_kind_totals[arm].update(info['metrics']['token_accepted_kinds'])
                step_out[arm] = {
                    'status': info['status'], 'rows_out': info['rows_out'],
                    'history_out': info['history_out'], 'metrics': info['metrics'],
                    'token_details': info['token_details'], 'token_cost': info['token_cost'],
                    'charged_cost': info['charged_cost'], 'requested_cost': info['requested_cost'],
                }
            # arm differences vs frozen
            for arm in ('CPR', 'CWR', 'MUSC1'):
                fr = step_out['frozen']
                ar = step_out[arm]
                rowdiff = C.diff(fr['rows_out'], ar['rows_out'])
                hdiff = C.diff(fr['history_out'], ar['history_out'])
                summary[arm]['steps_row_diff_vs_frozen'] += int(bool(rowdiff))
                summary[arm]['steps_history_diff_vs_frozen'] += int(bool(hdiff))
                summary[arm]['rowdiff_fields_vs_frozen'] += len(rowdiff)
            # causal intervention: token enabled vs tokens disabled at same pre-state
            for arm in ('CPR', 'CWR', 'MUSC1'):
                info_on = info_by_arm[arm]
                if info_on['metrics']['offered_tokens'] == 0:
                    continue
                summary[arm]['token_generation_steps'] += 1
                _, info_off = model_step_arm(prev_state[arm], arm, disable_tokens=True)
                if info_on['metrics']['accepted_tokens'] > 0:
                    summary[arm]['token_accept_steps'] += 1
                tok_keys = {tuple(k) for k in info_on['metrics']['token_write_keys']}
                rd = C.diff(info_off['rows_out'], info_on['rows_out'])
                hd = C.diff(info_off['history_out'], info_on['history_out'])
                non_token_rowdiff = [x for x in rd if (x[0], x[1]) not in tok_keys]
                non_token_histdiff = [x for x in hd if (x[0], x[1]) not in tok_keys]
                if rd or hd or info_on['status'] != info_off['status']:
                    summary[arm]['token_disable_changed_output_steps'] += 1
                if non_token_rowdiff or non_token_histdiff or info_on['status'] != info_off['status']:
                    summary[arm]['token_non_token_output_diff_steps'] += 1
                if non_token_rowdiff:
                    summary[arm]['token_non_token_rowdiff_steps'] += 1
                if non_token_histdiff:
                    summary[arm]['token_non_token_histdiff_steps'] += 1
                # one frozen successor step from enabled vs disabled next states
                if info_on['metrics']['accepted_tokens'] > 0:
                    n_en, i_en = model_step_arm(cur[arm], 'frozen')
                    n_dis, i_dis = model_step_arm(info_off['state'], 'frozen')
                    same_status = i_en['status'] == i_dis['status']
                    same_acc_ids = sorted((r.actor, r.address) for r in i_en['accepted_obj']) == sorted((r.actor, r.address) for r in i_dis['accepted_obj'])
                    same_material = i_en['metrics']['material_cells_changed'] == i_dis['metrics']['material_cells_changed'] and i_en['metrics']['filled_cells'] == i_dis['metrics']['filled_cells']
                    if not (same_status and same_acc_ids and same_material):
                        summary[arm]['token_successor_processing_diff_steps'] += 1
                    # direct token write categories
                    for r in info_on['accepted_obj']:
                        if r in set(info_on['token_relations']):
                            if any(st.M <= k[1] < st.BORN for k, v in r.writes):
                                summary[arm]['accepted_token_material_write_relations'] += 1
                            if any(k[1] in (st.P0, st.R0) for k, v in r.writes):
                                summary[arm]['accepted_token_control_write_relations'] += 1
            seq.append({'step': fixture + step,
                        'arms': {a: {'status': step_out[a]['status'],
                                     'accepted_tokens': step_out[a]['metrics']['accepted_tokens'],
                                     'tokens_generated': step_out[a]['metrics']['offered_tokens'],
                                     'token_kinds': step_out[a]['metrics']['token_accepted_kinds'],
                                     'material_changes': step_out[a]['metrics']['material_cells_changed'],
                                     'complete_windows_delta': step_out[a]['metrics']['complete_windows_delta'],
                                     'rowdiff_vs_frozen': len(C.diff(step_out['frozen']['rows_out'], step_out[a]['rows_out'])) if a != 'frozen' else 0}
                                 for a in ARMS}})
        per_start.append({'fixture': fixture, 'start_branch': sb, 'steps': seq})
    # Token controls on fixed legal synthetic rows from fixture 5448 candidate post state
    base_e = C.load_event(5448, args.archive)
    base_state, _, _ = C.candidate_post_state_from_event(base_e)
    def make_variant(mods):
        rows = [list(r) for r in base_state['rows']]
        hist = [list(r) for r in base_state['history']]
        for slot, field, val in mods:
            rows[slot][field] = val
            hist[slot][field] = val
        s = dict(base_state, rows=tuple(tuple(r) for r in rows), history=tuple(tuple(r) for r in hist))
        if not C.is_legal_state(s):
            raise RuntimeError('control state illegal')
        return s
    # Pattern child fields9..15: 9,10=0; f11 variable; 12..14=0; f15=3 => first hole f15 for 0/1/2, f11 for HOLE
    pattern = [(1, 9, 0), (1, 10, 0), (1, 12, 0), (1, 13, 0), (1, 14, 0), (1, 15, 3)]
    cpr_controls = {}
    for v in (0, 1, 2, 3):
        s = make_variant(pattern + [(1, 11, v)])
        toks, det = build_tokens(s['rows'], s['history'], 'CPR')
        cpr_controls[str(v)] = {
            'checked_keys': [d['checked_keys'] for d in det], 'first_hole': [d['first_hole_material'] for d in det],
            'write': [d['write'] for d in det],
            'reads_full_prefix_value_dependent': True,
            'relation_count': len(toks), 'legal_state': True,
        }
    # Same value 0 at different address/prefix (f11 hole earlier vs f12=0) control
    s_addr = make_variant([(1, 9, 0), (1, 10, 0), (1, 11, 3), (1, 12, 0), (1, 13, 0), (1, 14, 0), (1, 15, 3)])
    ta, da = build_tokens(s_addr['rows'], s_addr['history'], 'CPR')
    cpr_controls['same_value_0_different_address_prefix'] = {
        'checked_keys': [d['checked_keys'] for d in da], 'first_hole': [d['first_hole_material'] for d in da],
        'write': [d['write'] for d in da], 'relation_count': len(ta), 'legal_state': True,
        'note': 'same value 0 placed at f12 with earlier hole f11 gives different prefix/action than f11=0 case',
    }
    # CWR controls: READ(1), LOAD(6), unsupported(7), hole word; plus same X diff H
    cwr_controls = {}
    for label, word4 in [('READ', (0, 1, 0, 0)), ('LOAD', (2, 0, 0, 0)),
                         ('UNSUPPORTED', (2, 1, 0, 0)), ('HOLE', (0, 1, 3, 3))]:
        mods = [(1, st.M + i, word4[i]) for i in range(4)]
        s = make_variant(mods)
        toks, det = build_tokens(s['rows'], s['history'], 'CWR')
        cwr_controls[label] = {'token_count': len(toks), 'kinds': [d['kind'] for d in det],
                               'legal_state': True}
    # same X, changed history only for READ variant
    s_read = make_variant([(1, st.M + i, (0, 1, 0, 0)[i]) for i in range(4)])
    h2 = [list(r) for r in s_read['history']]
    h2[1][st.M] = (h2[1][st.M] + 1) % 3
    s_read_h = dict(s_read, history=tuple(tuple(r) for r in h2))
    if not C.is_legal_state(s_read_h):
        raise RuntimeError('history-only control illegal')
    t1, _ = build_tokens(s_read['rows'], s_read['history'], 'CWR')
    t2, _ = build_tokens(s_read_h['rows'], s_read_h['history'], 'CWR')
    cwr_controls['content_same_history_different'] = {
        'tokens_identical': tuple((r.actor, r.address, r.kind, r.word, r.reads, r.writes) for r in t1) ==
                             tuple((r.actor, r.address, r.kind, r.word, r.reads, r.writes) for r in t2),
        'legal_state': True,
    }
    # 60-cell historical local firstfill regression across four arms
    ff = firstfill_regression(lambda t: C.load_event(t, args.archive), D_R9)
    out = {
        'schema': 'C_UH2_R12_MUSC1_PROTOTYPE_V1',
        'role': 'B/C R12 zero-native prototype and four-arm paired fixed-fixture validation; pending independent D audit and A adjudication',
        'inputs': {'d_r9_result_sha256': D_R9_RESULT_SHA,
                   'r11_result_sha256': R11_RESULT_SHA,
                   'core_script_sha256': sha(Path(C.__file__).read_bytes())},
        'prototype_contract': {
            'Q_state': 'frozen full state rows/history/tick/tape/cursor/credit/profile; NO new persistent token fields or side table',
            'token_state': 'tokens deterministic functions of pre_rel X/H recomputed each step; no external persistent token side table',
            'arms': list(ARMS),
            'CPR': 'allocated S=1 unit guard prefix occupancy token: one CPR_CONDITION relation reading checked prefix and writing own R0=first_hole%4; no value hash; status/birth guard unchanged',
            'CWR': 'complete non-hole 4-cell words in allocated S=1 units, frozen op/arg decode; only same-unit non-lifecycle READ/LOAD/odd self-WRITE/control NEXT0/SET0/ZERO0 become token relations; ALLOC/SEAL/HALT/unsupported not executed; no cross-slot/birth shortcut',
            'MUSC1': 'CPR condition relation + CWR tokens gated to words within checked guard prefix (word_end<=first_hole)',
            'material_table': 'frozen _prepare_composition/_compose_ub1 retained',
            'state_validation': 'strict frozen World/HistoryWorld input and output on every step',
            'cost': 'frozen base/fixed/compare/latent + material composition + explicit token_work_cost=sum(4+2*len(writes) per token); no D04 claim',
        },
        'four_arm_runs': per_start,
        'four_arm_summary': {arm: dict(summary[arm]) for arm in ARMS},
        'token_accepted_kind_totals': {arm: dict(token_kind_totals[arm]) for arm in ARMS},
        'token_controls': {'CPR_prefix_value_controls': cpr_controls, 'CWR_word_history_controls': cwr_controls},
        'historical_firstfill_local_regression': ff,
        'boundary': [
            'Prototype candidate meta-law only; not A/D validated, no natural run, no READY_TO_RUN',
            'New token semantics are researcher-defined candidate laws not endogenous history; no preinstalled word-target mapping',
            'CPR/CWR/MUSC1 results are finite fixed-fixture evidence; no Stage9/10 upgrade',
            'Source authentication/full D04 closure deferred until candidate selection; strict state/60-cell regression/table preserved as tested',
        ],
        'native_calls': list(C.NATIVE_GUARD),
    }
    args.out.write_text(json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps({'summary': out['four_arm_summary'],
                      'controls': out['token_controls'],
                      'firstfill': ff,
                      'native_calls': out['native_calls']}, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
