#!/usr/bin/env python3
"""R14 zero-native 2x2 ablation and 37016 feedback-chain closure.

Primary 2x2 arms over same 18 legal starts:
  aligned_odd, aligned_both, sliding_odd, sliding_both
Plus CPR-gating isolates:
  sliding_both_prefix_gate (SWC gated to full-word within guard prefix)
  sliding_both_cpr_gate (CPR condition relation + prefix-gated SWC = MUSC2-equivalent)
Correct sliding-window metrics use all 89 contiguous offsets. Real token material
writes/feedback are traced; single-cell interventions test supply causality.
Prototype candidate meta-law only; no natural run; frozen bases untouched.
"""
import argparse, collections, hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import c_uh2_mcl1_r9_core as C
import c_uh2_r12_musc1_prototype as R

R12_SHA = '33db28dca3ebf69453982ad2a522352380019ad92d093f6512fde6423cccdf8e'
D_R9_SHA = 'c321a72e9e20dc0430c60774efa93df7337a875ee3ecfc18c1def7c0f903664d'
FIXTURES = [692, 1294, 5448, 6392, 6599, 24402, 28309, 36592, 37016]
ARMS = ('aligned_odd', 'aligned_both', 'sliding_odd', 'sliding_both',
        'sliding_both_prefix_gate', 'sliding_both_cpr_gate')
HORIZON = 4
st = C.st


def sha(b):
    return hashlib.sha256(b).hexdigest()


R12_BUILD = R.build_tokens


def _decode_word_relation(u, row, mat, b, word, arm, first_hole):
    op = 3 * word[0] + word[1]
    arg = 3 * word[2] + word[3]
    addr = st.M + b
    reads = {(u, st.M + b + i): mat[b + i] for i in range(4)}
    if op == 1:
        p = int(row[st.P0])
        if not (0 <= p < 92):
            return None, 'CWR_READ', None
        kind = 'CWR_READ'
        reads[(u, st.P0)] = p
        reads[(u, st.R0)] = int(row[st.R0])
        reads[(u, st.M + p)] = mat[p]
        return reads, kind, {(u, st.R0): mat[p]}
    if op == 6:
        p = int(row[st.P0]) if arg == 8 else arg
        if not (0 <= p < 92):
            return None, 'CWR_LOAD', None
        kind = 'CWR_LOAD'
        if arg == 8:
            reads[(u, st.P0)] = int(row[st.P0])
        reads[(u, st.R0)] = int(row[st.R0])
        reads[(u, st.M + p)] = mat[p]
        return reads, kind, {(u, st.R0): mat[p]}
    if op == 2:
        both = arm.endswith('_both') or arm in ('sliding_both_prefix_gate', 'sliding_both_cpr_gate')
        if not both and arg % 2 == 0:
            return None, 'CWR_WRITE', None
        p = int(row[st.P0])
        src = int(row[st.R0])
        if not (0 <= p < 92) or src == 3:
            return None, 'CWR_WRITE', None
        kind = 'CWR_WRITE'
        reads[(u, st.P0)] = p
        reads[(u, st.R0)] = src
        reads[(u, st.M + p)] = mat[p]
        return reads, kind, {(u, st.M + p): src}
    if op == 3:
        a = (0, 2, 3)[arg % 3]
        kind = 'CWR_' + {0: 'NEXT0', 2: 'SET0', 3: 'ZERO0'}[a]
        reads[(u, st.P0)] = int(row[st.P0])
        if a == 0:
            new = (int(row[st.P0]) + 1) % 92
        elif a == 2:
            for i in range(5):
                reads[(u, st.M + i)] = mat[i]
            new = sum(mat[i] * (3 ** i) for i in range(5)) % 92
        else:
            new = 0
        return reads, kind, {(u, st.P0): int(new)}
    return None, 'CWR_SKIPPED', None


def build_tokens_r14(X, H, arm):
    if arm not in ARMS:
        raise ValueError('arm')
    tokens = []
    details = []
    if arm == 'sliding_both_cpr_gate':
        cpr_tokens, cpr_details = R12_BUILD(X, H, 'CPR')
        tokens.extend(cpr_tokens)
        details.extend(cpr_details)
    aligned = arm.startswith('aligned_')
    gated = arm.endswith('_gate')
    for u in range(st.C):
        row = X[u]
        if row[st.S] != 1:
            continue
        mat = [int(row[st.M + b]) for b in range(92)]
        first_hole = next((b for b, v in enumerate(mat) if v == 3), 92)
        offsets = range(0, 92, 4) if aligned else range(0, 89)
        for b in offsets:
            word = tuple(mat[b:b + 4])
            if 3 in word:
                continue
            if gated and not (b + 4 <= first_hole):
                details.append({'kind': 'SWC_PREFIX_GATED', 'unit': u, 'word_start_material': b,
                                'word': list(word), 'first_hole_material': first_hole})
                continue
            reads, kind, writes = _decode_word_relation(u, row, mat, b, word, arm, first_hole)
            if reads is not None and writes is not None:
                rel = R.make_rel(u, st.M + b, word, kind, reads, writes)
                tokens.append(rel)
                details.append({'kind': kind, 'unit': u, 'word_start_material': b,
                                'word': list(word), 'writes': [[list(k), v] for k, v in writes.items()]})
            else:
                details.append({'kind': 'SWC_SKIPPED', 'unit': u, 'word_start_material': b,
                                'word': list(word), 'reason': 'factor_or_op_lifecycle'})
    tokens = tuple(sorted(tokens, key=lambda r: (r.actor, r.address, r.kind, r.word, r.reads, r.writes)))
    return tokens, details


def compose_r14(X, H, t, base_rels, base_gets, base_cost, arm, disable_material_writes=False):
    tokens, details = build_tokens_r14(X, H, arm)
    if disable_material_writes:
        tokens = tuple(r for r in tokens if r.kind != 'CWR_WRITE')
    offered = tuple(sorted(tuple(base_rels) + tuple(tokens),
                           key=lambda r: (r.actor, r.address, r.kind, r.word, r.reads, r.writes)))
    gets = dict(base_gets)
    for r in tokens:
        gets[r] = set(k for k, v in r.reads)
    delta = {(j, k): (H[j][k], X[j][k]) for j in range(st.C) for k in range(st.BORN + 1) if H[j][k] != X[j][k]}
    eff = {r: R.uh._effective_reads(r) for r in offered}
    compare = sum(1 + len(eff[r]) for r in offered)
    eligible = tuple(r for r in offered if r.writes and (eff[r] & delta.keys()))
    raw = base_cost + C.FIXED_HISTORY_COST + compare + C.LATENT_RETENTION_COST
    tcost = R.token_cost(tokens)
    accepted = []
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
            rows2, att, commit, _, _, _, _, _, status = C._compose_ub1(
                X, part, pv, mat_conf, tuple(lookups), t)
            charged = requested
            compare_charged = True
            comp_charged = matcost
            if status == 'COMMIT':
                rows_out = rows2
                accepted = list(commit)
                cleared = frozenset(key for r in commit for key in eff[r] if key in delta)
            else:
                rows_out = X
    H_new, retained = C._latent_history(H, X, delta, cleared)
    tokset = set(tokens)
    acc_tok = [r for r in accepted if r in tokset]
    tok_mat_rel = [r for r in acc_tok if any(st.M <= k[1] < st.BORN for k, v in r.writes)]
    tok_mat_keys = {tuple(k) for r in tok_mat_rel for k, v in r.writes if st.M <= k[1] < st.BORN}
    changed_mat = {(j, k): (v, w) for j, k, v, w in C.diff(X, rows_out) if st.M <= k < st.BORN}
    return {
        'rows_out': tuple(tuple(r) for r in rows_out), 'history_out': tuple(tuple(r) for r in H_new),
        'accepted_obj': tuple(accepted), 'token_relations': tokens, 'token_details': details,
        'gets': gets, 'status': status, 'requested_cost': requested, 'charged_cost': charged,
        'compare_charged': compare_charged, 'composition_cost_charged': comp_charged,
        'token_cost': tcost, 'raw_total': raw, 'X': X, 'cleared': cleared, 'retained': retained,
        'offered_base': base_rels, 'accepted_token_count': len(acc_tok),
        'accepted_kinds': dict(collections.Counter(r.kind for r in acc_tok)),
        'token_material_write_relations': len(tok_mat_rel),
        'token_material_write_keys': sorted([list(k) for k in tok_mat_keys]),
        'changed_material_keys': [[j, k, v, w] for (j, k), (v, w) in sorted(changed_mat.items())],
    }


def model_step_r14(state, arm, disable_material_writes=False):
    base, H, t, X, active, occ, base_rels, base_gets, base_cost, releases, gates = R._prelude(state)
    res = compose_r14(X, H, t, base_rels, base_gets, base_cost, arm, disable_material_writes)
    nw = st.World(base.profile, res['rows_out'], t + 1, base.tape, base.cursor + 1, st.GRANT - res['charged_cost'])
    nhw = st.HistoryWorld(nw, res['history_out'])
    return C.state_dict(nw, nhw), res


def complete_positions(rows):
    out = {}
    for u in range(st.C):
        if rows[u][st.S] != 1:
            continue
        mat = [int(rows[u][st.M + b]) for b in range(92)]
        for b in range(0, 89):
            w = tuple(mat[b:b + 4])
            if 3 not in w:
                out[(u, b)] = w
    return out


def window_diff(before, after):
    new = [k for k in after if k not in before]
    lost = [k for k in before if k not in after]
    changed = [k for k in before if k in after and before[k] != after[k]]
    return new, lost, changed


def firstfill_regression(event_loader, d_r9):
    out = {}
    ff = d_r9['historical_firstfill_local']
    for arm in ARMS:
        passed = 0
        mat_rel = 0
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
                    rr = C.rel.derive(X, j, k, t, occ, active, audit=aud)
                    if rr is not None:
                        base_rels.append(rr)
                        gets[rr] = {tuple(key) for key, _ in aud['consumed']}
            base_rels = tuple(sorted(base_rels, key=lambda r: (r.actor, r.address)))
            base_cost = C.resources.work_cost(active, occ, int(e['token']), range(0, 92, 4))
            res = compose_r14(X, H, t, base_rels, gets, base_cost, arm)
            val = int(res['rows_out'][1][int(field)])
            mat_rel += res['token_material_write_relations']
            if val == int(expected):
                passed += 1
            else:
                failed.append([step, field, expected, val])
        out[arm] = {'passed': passed, 'total': len(ff), 'failed': failed[:5],
                    'accepted_token_material_write_relations': mat_rel}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--d-r9', type=Path, default=HERE / 'd_r9_increment_result.json')
    ap.add_argument('--archive', type=Path, default=C.ARCHIVE_DEFAULT)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    if sha((HERE / 'c_uh2_r12_musc1_prototype.py').read_bytes()) != R12_SHA:
        raise RuntimeError('R12 SHA mismatch')
    if sha(args.d_r9.read_bytes()) != D_R9_SHA:
        raise RuntimeError('D R9 SHA mismatch')
    D_R9 = json.loads(args.d_r9.read_bytes())
    C.install_guard()
    starts = []
    for fx in FIXTURES:
        e = C.load_event(fx, args.archive)
        fs = C.state_from_event_post(e)
        cs, _, _ = C.candidate_post_state_from_event(e)
        starts.append((fx, 'F', fs))
        starts.append((fx, 'C', cs))
    summary = {arm: collections.Counter() for arm in ARMS}
    kind_totals = {arm: collections.Counter() for arm in ARMS}
    feedback_events = []
    material_events = []
    per_start = []
    for fx, sb, start in starts:
        cur = {arm: start for arm in ARMS}
        prev_changed = {arm: {} for arm in ARMS}
        prev_changed_token = {arm: {} for arm in ARMS}
        prev_token_sigs = {arm: set() for arm in ARMS}
        steps = []
        for step in range(1, HORIZON + 1):
            prev = {arm: cur[arm] for arm in ARMS}
            infos = {}
            for arm in ARMS:
                ns, info = model_step_r14(cur[arm], arm)
                X = info['X']
                Y = info['rows_out']
                cw_before = complete_positions(X)
                cw_after = complete_positions(Y)
                newp, lostp, changep = window_diff(cw_before, cw_after)
                summary[arm].update({
                    'steps': 1, 'commit': int(info['status'] == 'COMMIT'),
                    'qreject': int(info['status'] == 'Q_REJECT'),
                    'tokens_generated': len(info['token_relations']),
                    'tokens_accepted': info['accepted_token_count'],
                    'token_control_write_relations': sum(1 for r in info['accepted_obj'] if r in set(info['token_relations']) and any(k[1] in (st.P0, st.R0) for k, v in r.writes)),
                    'token_material_write_relations': info['token_material_write_relations'],
                    'token_material_keys_changed': sum(1 for j, k, v, w in info['changed_material_keys']
                                                       if [j, k] in info['token_material_write_keys']),
                    'material_cells_changed': len(info['changed_material_keys']),
                    'filled_cells': sum(1 for j, k, v, w in info['changed_material_keys'] if v == 3 and w in (0, 1, 2)),
                    'new_complete_positions': len(newp),
                    'lost_complete_positions': len(lostp),
                    'changed_existing_complete_words': len(changep),
                    'total_changed_fields': len(C.diff(X, Y)),
                    'token_cost': info['token_cost'],
                })
                kind_totals[arm].update(info['accepted_kinds'])
                # material-write removal intervention (only if token material writes accepted)
                if info['token_material_write_relations'] > 0:
                    _, off = model_step_r14(prev[arm], arm, disable_material_writes=True)
                    rd = C.diff(off['rows_out'], Y)
                    matdiff = [x for x in rd if st.M <= x[1] < st.BORN]
                    summary[arm]['token_material_write_steps'] += 1
                    if matdiff:
                        summary[arm]['material_write_causal_steps'] += 1
                    material_events.append({
                        'fixture': fx, 'branch': sb, 'step': fx + step, 'arm': arm,
                        'token_material_write_relations': info['token_material_write_relations'],
                        'changed_material_keys': info['changed_material_keys'],
                        'new_complete_positions': len(newp), 'lost': len(lostp),
                        'changed_existing_words': len(changep),
                        'remove_material_write_rowdiff_fields': len(rd),
                        'remove_material_write_matdiff_fields': len(matdiff),
                    })
                # feedback from previous step's TOKEN-WRITTEN changed material keys into this step's accepted READ/LOAD
                pc_token = prev_changed_token[arm]
                if pc_token:
                    reads_hit = []
                    for r in info['accepted_obj']:
                        if r.kind in ('CWR_READ', 'CWR_LOAD', 'READ', 'LOAD'):
                            for key in [tuple(k) for k in pc_token]:
                                if any(tuple(kk) == key for kk, vv in r.reads):
                                    reads_hit.append({'relation': [r.actor, r.address, r.kind],
                                                      'key': list(key), 'reads_value': next(vv for kk, vv in r.reads if tuple(kk) == key),
                                                      'writes': [[list(k), v] for k, v in r.writes]})
                                    break
                    if reads_hit:
                        feedback_events.append({
                            'fixture': fx, 'branch': sb, 'step': fx + step, 'arm': arm,
                            'changed_token_keys_prev': [[j, k, v, w] for (j, k), (v, w) in pc_token.items()],
                            'accepted_nonself_reads': reads_hit,
                            'new_complete_positions': [list(k) for k in newp],
                        })
                        summary[arm]['feedback_steps'] += 1
                        summary[arm]['feedback_read_occurrences'] += len(reads_hit)
                # rule/token signature changes vs previous step
                sig = sorted((r.actor, r.address, r.kind, r.word, r.reads, r.writes) for r in info['token_relations'])
                sigset = set(sig)
                if prev_token_sigs[arm]:
                    summary[arm]['token_signature_changed_steps'] += int(sigset != prev_token_sigs[arm])
                prev_token_sigs[arm] = sigset
                prev_changed[arm] = {(j, k): (v, w) for j, k, v, w in info['changed_material_keys']}
                token_keys = {tuple(k) for k in info['token_material_write_keys']}
                prev_changed_token[arm] = {(j, k): (v, w) for j, k, v, w in info['changed_material_keys'] if (j, k) in token_keys}
                cur[arm] = ns
                infos[arm] = info
            steps.append({'step': fx + step, 'arms': {a: {'status': infos[a]['status'],
                                                          'tokens_acc': infos[a]['accepted_token_count'],
                                                          'mat_rel': infos[a]['token_material_write_relations'],
                                                          'mat_changed': len(infos[a]['changed_material_keys']),
                                                          'new_pos': summary[a]['new_complete_positions'],
                                                          'changed_words': summary[a]['changed_existing_complete_words']}
                                                  for a in ARMS}})
        per_start.append({'fixture': fx, 'branch': sb, 'steps': steps})
    # 37016 C feedback-chain timeline for sliding_both
    fx_map = {(fx, sb): start for fx, sb, start in starts}
    cur = fx_map[(37016, 'C')]
    timeline = []
    for step in range(1, HORIZON + 1):
        ns, info = model_step_r14(cur, 'sliding_both')
        X = info['X']; Y = info['rows_out']
        cw_before = complete_positions(X); cw_after = complete_positions(Y)
        newp, lostp, changep = window_diff(cw_before, cw_after)
        accepted_reads_f9 = []
        for r in info['accepted_obj']:
            if any(tuple(k) == (1, 9) for k, v in r.reads):
                accepted_reads_f9.append({'relation': [r.actor, r.address, r.kind],
                                          'reads': [[list(k), v] for k, v in r.reads if k[0] == 1],
                                          'writes': [[list(k), v] for k, v in r.writes]})
        timeline.append({'step': 37016 + step, 'f9_pre': int(X[1][9]), 'f9_post': int(Y[1][9]),
                         'R0_pre': int(X[1][st.R0]), 'R0_post': int(Y[1][st.R0]),
                         'P0_pre': int(X[1][st.P0]), 'P0_post': int(Y[1][st.P0]),
                         'token_material_writes': info['token_material_write_relations'],
                         'changed_material_keys': info['changed_material_keys'],
                         'new_complete_positions': [list(k) for k in newp],
                         'lost_complete_positions': [list(k) for k in lostp],
                         'changed_existing_complete_words': [[list(k), list(cw_before[k]), list(cw_after[k])] for k in changep],
                         'accepted_reads_containing_f9': accepted_reads_f9,
                         'accepted_kinds': info['accepted_kinds']})
        cur = ns
    # single-cell f9 intervention on fixed states before selected feedback steps (fixed H)
    # Identify states in 37016 C run before steps 37018(step2) and 37020(step4)
    states_37016 = [fx_map[(37016, 'C')]]
    for _ in range(HORIZON):
        ns, _ = model_step_r14(states_37016[-1], 'sliding_both')
        states_37016.append(ns)
    interventions = {}
    for offset in (1, 3):
        st_before = states_37016[offset]
        cases = []
        for val in (0, 1, 2):
            rows = [list(r) for r in st_before['rows']]
            rows[1][9] = val
            s2 = dict(st_before, rows=tuple(tuple(r) for r in rows))
            if not C.is_legal_state(s2):
                cases.append({'X': val, 'legal': False})
                continue
            # physical phases in model_step may overwrite? slot1 not active; safe
            _, info = model_step_r14(s2, 'sliding_both')
            reads = []
            for r in info['accepted_obj']:
                if r.kind in ('CWR_READ', 'CWR_LOAD', 'READ', 'LOAD') and any(tuple(kk) == (1, 9) for kk, vv in r.reads):
                    reads.append({'relation': [r.actor, r.address, r.kind],
                                  'reads_value': int(next(vv for kk, vv in r.reads if tuple(kk) == (1, 9))),
                                  'writes': [[list(k), v] for k, v in r.writes]})
            cases.append({'X': val, 'legal': True, 'R0_post': int(info['rows_out'][1][st.R0]),
                          'f9_post': int(info['rows_out'][1][9]),
                          'accepted_nonself_read_count': len(reads),
                          'accepted_nonself_reads': reads})
        interventions[f'step_37016_plus_{offset+1}'] = cases
    # factor controls on isolated word (all other material holes)
    base_e = C.load_event(5448, args.archive)
    base_state, _, _ = C.candidate_post_state_from_event(base_e)
    def make_iso(offset, word4):
        rows = [list(r) for r in base_state['rows']]
        hist = [list(r) for r in base_state['history']]
        for b in range(92):
            rows[1][st.M + b] = 3
            hist[1][st.M + b] = 3
        for i, v in enumerate(word4):
            rows[1][st.M + offset + i] = v
            hist[1][st.M + offset + i] = v
        s = dict(base_state, rows=tuple(tuple(r) for r in rows), history=tuple(tuple(r) for r in hist))
        if not C.is_legal_state(s):
            raise RuntimeError('control illegal')
        return s
    controls = {}
    for name, offset, word4 in [('aligned_offset0_even_write', 0, (0, 2, 0, 0)),
                                ('aligned_offset0_odd_write', 0, (0, 2, 0, 1)),
                                ('sliding_offset1_even_write', 1, (0, 2, 0, 0)),
                                ('sliding_offset1_odd_write', 1, (0, 2, 0, 1))]:
        s = make_iso(offset, word4)
        controls[name] = {arm: [d['kind'] for d in build_tokens_r14(s['rows'], s['history'], arm)[1]
                                if d.get('kind', '').startswith('CWR_')] for arm in ARMS}
    ff = firstfill_regression(lambda t: C.load_event(t, args.archive), D_R9)
    out = {
        'schema': 'C_UH2_R14_ABLATION_FEEDBACK_V1',
        'role': 'B/C R14 zero-native 2x2 ablation and feedback closure; pending independent D audit and A adjudication',
        'inputs': {'r12_script_sha256': R12_SHA, 'd_r9_result_sha256': D_R9_SHA,
                   'core_script_sha256': sha(Path(C.__file__).read_bytes())},
        'arms': list(ARMS),
        'horizon': HORIZON,
        'per_start': per_start,
        'summary': {arm: dict(summary[arm]) for arm in ARMS},
        'token_accepted_kind_totals': {arm: dict(kind_totals[arm]) for arm in ARMS},
        'feedback_events': feedback_events,
        'material_events': material_events,
        'feedback_chain_37016_sliding_both': timeline,
        'single_cell_interventions_37016_sliding_both': interventions,
        'factor_controls': controls,
        'historical_firstfill_local_regression': ff,
        'boundary': ['Zero-native fixed prototype only; candidate meta-law, no natural run/READY_TO_RUN',
                     'sliding-window metrics use all 89 offsets; existing word content change separated from new window position',
                     'feedback is same-candidate fixed successor step; not natural history; mechanism accumulation requires rule change/recombination/reproduction',
                     'source auth/full D04 after candidate selection; strict state/table/60-cell regression retained'],
        'native_calls': list(C.NATIVE_GUARD),
    }
    args.out.write_text(json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps({'summary': out['summary'], 'kinds': out['token_accepted_kind_totals'],
                      'feedback_events': len(feedback_events), 'material_events': len(material_events),
                      'timeline': timeline, 'interventions': interventions, 'controls': controls,
                      'firstfill': {a: ff[a]['passed'] for a in ff}, 'native_calls': out['native_calls']},
                     ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
