#!/usr/bin/env python3
"""R20 zero-native Self-interpreting Material Composition (SMC) prototype.

Researcher-fixed generic candidate metarule on frozen U1-R/UH2 states:
  * Every complete non-hole contiguous 4-cell material word w at offset
    b=0..88 in an allocated S=1 unit is a rule version (u,b,w), with no
    separate researcher A/B role classes or paired generation.
  * code=w0+3*w1+9*w2+27*w3; target t=(b+3*code+5) mod 92.
    If target is HOLE, skip (no fill). Otherwise raw write value
    new=(old + 1 + (code % 2)) mod 3 (delta 1 or 2, never unchanged).
    The relation reads the exact word and target old value and writes only
    the target material cell. No side table/control/lifecycle/cross-unit write.
  * Rule versions are formed internally when accepted rule writes change the
    material word of another position; new versions can execute on later
    steps; downstream versions can consume upstream material output.
Tests use fixed legal archived starts and explicitly labeled isolated legal
controls: two independent seed rule versions combine writes to form a new
successor rule version (inactive before), whose accepted output participates
in forming a further successor rule version which writes a downstream target;
causal removals/replacements, output value interventions, X/H equivalents,
8-step version re-formation/replacement and negative fusion/label checks.
No natural run; strict World/HistoryWorld; frozen ternary table; explicit
cost; explicit archive to workers; no READY/Stage9/10/admission claim.
"""
import argparse, collections, concurrent.futures, hashlib, itertools, json, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import c_uh2_r18_dual_role_conflict_composition as P

C = P.C
R = P.R
st = C.st
R18_SHA = '9c6b5b1206935dcb99d5d2c8093a2ce314ecafcbcef344229dca6544e676c054'
R12_SHA = P.R12_SHA
CORE_SHA = P.CORE_SHA
D_R9_SHA = P.D_R9_SHA
FIXTURES = P.FIXTURES
_WORKER_ARCHIVE = None
_WORKER_BASE = None


def sha(b):
    return hashlib.sha256(b).hexdigest()


def sha_file(p):
    return sha(Path(p).read_bytes())


def digs(c):
    return tuple((c // (3 ** i)) % 3 for i in range(4))


def wcode(w):
    return w[0] + 3 * w[1] + 9 * w[2] + 27 * w[3]


def delta(c):
    return 1 + (c % 2)


def target(b, c):
    return (b + 3 * c + 5) % 92


def build_smc(X, H, mode='SMC', exclude=None, kind='SMC'):
    exclude = exclude or set()
    if mode == 'frozen':
        return (), []
    if mode == 'LABEL':
        kind = 'SMC_LABEL'
    tokens, details = [], []
    for u in range(st.C):
        row = X[u]
        if row[st.S] != 1:
            continue
        mat = [int(row[st.M + b]) for b in range(92)]
        for b in range(0, 89):
            w = tuple(mat[b:b + 4])
            if 3 in w:
                continue
            c = wcode(w)
            t = target(b, c)
            if mat[t] == 3:
                details.append({'kind': 'SMC_SKIP_HOLE', 'u': u, 'b': b, 'word': w,
                                'code': c, 't': t, 'delta': delta(c)})
                continue
            old = mat[t]
            new = (old + delta(c)) % 3
            ident = (u, b, w, kind)
            if (u, b, w, 'SMC') in exclude:
                details.append({'kind': 'SMC_EXCLUDED', 'u': u, 'b': b, 'word': w,
                                'code': c, 't': t, 'old': old, 'new': new})
                continue
            reads = {(u, st.M + b + i): mat[b + i] for i in range(4)}
            reads[(u, st.M + t)] = old
            rel = R.make_rel(u, st.M + b, w, kind, reads, {(u, st.M + t): new})
            tokens.append(rel)
            details.append({'kind': kind, 'u': u, 'b': b, 'word': w, 'code': c,
                            't': t, 'old': old, 'new': new, 'delta': delta(c)})
    tokens = tuple(sorted(tokens, key=lambda r: (r.actor, r.address, r.kind, r.word)))
    return tokens, details


def model_step(state, mode='SMC', exclude=None):
    base, H, t, X, active, occ, base_rels, base_gets, base_cost, releases, gates = R._prelude(state)
    tokens, details = build_smc(X, H, mode, exclude)
    res = P.compose(X, H, t, base_rels, base_gets, base_cost, tokens, details)
    nw = st.World(base.profile, res['rows_out'], t + 1, base.tape,
                  base.cursor + 1, st.GRANT - res['charged_cost'])
    nhw = st.HistoryWorld(nw, res['history_out'])
    return C.state_dict(nw, nhw), res


def candidate_start(fx, sb, archive):
    e = C.load_event(fx, archive)
    if sb == 'F':
        return C.state_from_event_post(e)
    return C.candidate_post_state_from_event(e)[0]


def accepted_smc(res):
    out = []
    for r in res['accepted_token_obj']:
        if r.kind != 'SMC':
            continue
        outs = []
        for kk, v in r.writes:
            kk = tuple(kk)
            outs.append({'offset': kk[1] - st.M, 'value': int(v),
                         'old': int(res['X'][kk[0]][kk[1]]),
                         'new': int(res['rows_out'][kk[0]][kk[1]])})
        out.append({'actor': r.actor, 'offset': r.address - st.M,
                    'word': list(r.word), 'writes': outs})
    return out


def init_worker(archive):
    global _WORKER_ARCHIVE, _WORKER_BASE
    C.install_guard()
    _WORKER_ARCHIVE = archive
    e = C.load_event(5448, archive)
    _WORKER_BASE = C.candidate_post_state_from_event(e)[0]


# ---------- deterministic structural chain configuration search ----------
def find_first_chain_config(positions):
    b3, b4, bP1, bP2 = positions
    inv3 = 31
    bad_z = {2, 53}
    for j1, j2 in itertools.permutations(range(4), 2):
        x1, x2 = b3 + j1, b3 + j2
        c1 = ((x1 - bP1 - 5) * inv3) % 92
        c2 = ((x2 - bP2 - 5) * inv3) % 92
        if c1 > 80 or c2 > 80:
            continue
        w1, w2 = digs(c1), digs(c2)
        for c3old in range(81):
            w3 = digs(c3old)
            o1, o2 = w3[j1], w3[j2]
            n1 = (o1 + delta(c1)) % 3
            n2 = (o2 + delta(c2)) % 3
            w3n = list(w3)
            w3n[j1], w3n[j2] = n1, n2
            w3n = tuple(w3n)
            c3 = wcode(w3n)
            y = target(b3, c3)
            if not (b4 <= y <= b4 + 3):
                continue
            j3 = y - b4
            for c4old in range(81):
                w4 = digs(c4old)
                ny = (w4[j3] + delta(c3)) % 3
                w4n = list(w4)
                w4n[j3] = ny
                w4n = tuple(w4n)
                c4 = wcode(w4n)
                z = target(b4, c4)
                if z in bad_z:
                    continue
                spans = [(b3, b3 + 3), (b4, b4 + 3), (bP1, bP1 + 3), (bP2, bP2 + 3)]
                if any(s <= z <= e for s, e in spans):
                    continue
                # require full 1-cell isolation around placed spans/target z
                blocks = sorted(spans + [(z, z)])
                if any(blocks[i + 1][0] - blocks[i][1] < 2
                       for i in range(len(blocks) - 1)):
                    # require at least one hole between all spans and target cell
                    continue
                return {
                    'positions': [b3, b4, bP1, bP2],
                    'b3': b3, 'b4': b4, 'bP1': bP1, 'bP2': bP2,
                    'j1': j1, 'j2': j2, 'x1': x1, 'x2': x2,
                    'c1': c1, 'c2': c2, 'w1': w1, 'w2': w2,
                    'w3old': w3, 'w3new': w3n, 'c3old': c3old, 'c3new': c3,
                    'y': y, 'j3': j3, 'w4old': w4, 'w4new': w4n,
                    'c4old': c4old, 'c4new': c4, 'z': z,
                    'new1': n1, 'new2': n2, 'newy': ny,
                }
    raise RuntimeError('no structural chain config')


def chain_configs():
    outs = []
    for pos in ([24, 36, 16, 8], [32, 44, 20, 8], [20, 28, 12, 4]):
        outs.append(find_first_chain_config(pos))
    return outs


def chain_cfg_json(cfg):
    return {k: (list(v) if isinstance(v, tuple) else v) for k, v in cfg.items()}


def build_chain_state(cfg):
    rows = [list(r) for r in _WORKER_BASE['rows']]
    hist = [list(r) for r in _WORKER_BASE['history']]
    for i in range(92):
        rows[1][st.M + i] = 3
        hist[1][st.M + i] = 3
    placed = [(cfg['bP1'], cfg['w1']), (cfg['bP2'], cfg['w2']),
              (cfg['b3'], cfg['w3old']), (cfg['b4'], cfg['w4old'])]
    for off, w in placed:
        for i, v in enumerate(w):
            rows[1][st.M + off + i] = v
            hist[1][st.M + off + i] = v
    rows[1][st.M + cfg['z']] = 0
    hist[1][st.M + cfg['z']] = 0
    hist[1][st.M + cfg['bP1']] = (cfg['w1'][0] + 1) % 3
    hist[1][st.M + cfg['bP2']] = (cfg['w2'][0] + 1) % 3
    s = dict(_WORKER_BASE, rows=tuple(tuple(r) for r in rows),
             history=tuple(tuple(r) for r in hist))
    if not C.is_legal_state(s):
        raise RuntimeError('chain state illegal')
    return s


def _has_version(acc, offset, word):
    return any(r['offset'] == offset and r['word'] == list(word) for r in acc)


def task_branch(args):
    fx, sb, archive = args
    cur = candidate_start(fx, sb, archive)
    cur_label = cur
    summary = collections.Counter()
    label_equal = collections.Counter()
    exchanges = []
    prev_writes = []
    start_words = set()
    for u in range(st.C):
        if cur['rows'][u][st.S] != 1:
            continue
        mat = [int(cur['rows'][u][st.M + b]) for b in range(92)]
        for b in range(0, 89):
            w = tuple(mat[b:b + 4])
            if 3 not in w:
                start_words.add((u, b, w))
    for k in range(1, 5):
        ns, res = model_step(cur)
        ns_l, res_l = model_step(cur_label, 'LABEL')
        label_equal['steps'] += 1
        label_equal['rows'] += int(res['rows_out'] == res_l['rows_out'])
        label_equal['history'] += int(res['history_out'] == res_l['history_out'])
        label_equal['cleared'] += int(res['cleared'] == res_l['cleared'])
        label_equal['status'] += int(res['status'] == res_l['status'])
        label_equal['cost'] += int(res['charged_cost'] == res_l['charged_cost'])
        acc = accepted_smc(res)
        ad = [d for d in res['token_details'] if d['kind'] == 'SMC']
        summary['steps'] += 1
        summary['commit'] += int(res['status'] == 'COMMIT')
        summary['legal_next'] += int(C.is_legal_state(ns))
        summary['tokens_generated'] += len(ad)
        summary['tokens_accepted'] += len(acc)
        summary['hole_skips'] += sum(1 for d in res['token_details'] if d['kind'] == 'SMC_SKIP_HOLE')
        summary['material_changed_keys'] += len(res['material_changed'])
        summary['max_requested_cost'] = max(summary.get('max_requested_cost', 0), res['requested_cost'])
        summary['max_charged_cost'] = max(summary.get('max_charged_cost', 0), res['charged_cost'])
        summary['min_charged_cost'] = min(summary.get('min_charged_cost', 10**9), res['charged_cost']) if summary.get('min_charged_cost') else res['charged_cost']
        for r in acc:
            ident = (r['actor'], r['offset'], tuple(r['word']))
            if ident not in start_words:
                summary['accepted_relation_versions_not_in_start'] += 1
            for w in r['writes']:
                key_abs = (r['actor'], st.M + w['offset'])
                # next-step consumption within a complete word at next state is checked later
                for pw in prev_writes:
                    pass
        # cross-step write read by accepted relation next step
        for pw in prev_writes:
            for r in acc:
                keys = {kk for kk, vv in r.get('reads_abs', [])}
                # acc lacks reads; use token relation objects instead
        cur = ns
        cur_label = ns_l
    return {'fixture': fx, 'branch': sb, 'summary': dict(summary),
            'label_erasure': dict(label_equal), 'native_calls': tuple(C.NATIVE_GUARD)}


def task_chain(cfg):
    C.install_guard()
    s = build_chain_state(cfg)
    out = {'cfg': chain_cfg_json(cfg), 'legal_input': C.is_legal_state(s)}
    # baseline 8-step trajectory
    traj = []
    cur = s
    for k in range(1, 9):
        ns, res = model_step(cur)
        acc = accepted_smc(res)
        traj.append({
            'step': k, 'status': res['status'], 'legal_next': C.is_legal_state(ns),
            'accepted': acc,
            'values': {str(o): int(res['rows_out'][1][st.M + o])
                       for o in [cfg['x1'], cfg['x2'], cfg['y'], cfg['z']]},
            'charged_cost': res['charged_cost'], 'requested_cost': res['requested_cost'],
        })
        cur = ns
    out['baseline_trajectory'] = traj
    # rebuild post states
    post1, res1 = model_step(s)
    post2, res2 = model_step(post1)
    post3, res3 = model_step(post2)
    w1id = (1, cfg['bP1'], tuple(cfg['w1']), 'SMC')
    w2id = (1, cfg['bP2'], tuple(cfg['w2']), 'SMC')
    s1id = (1, cfg['b3'], tuple(cfg['w3new']), 'SMC')
    s2id = (1, cfg['b4'], tuple(cfg['w4new']), 'SMC')
    x1k, x2k = cfg['x1'], cfg['x2']
    yk, zk = cfg['y'], cfg['z']
    # baseline step records
    def info(res):
        acc = accepted_smc(res)
        return {
            'accepted_S1_new': _has_version(acc, cfg['b3'], cfg['w3new']),
            'accepted_S2_new': _has_version(acc, cfg['b4'], cfg['w4new']),
            'S1_versions_at_b3': [r['word'] for r in acc if r['offset'] == cfg['b3']],
            'S2_versions_at_b4': [r['word'] for r in acc if r['offset'] == cfg['b4']],
            'x1': int(res['rows_out'][1][st.M + x1k]),
            'x2': int(res['rows_out'][1][st.M + x2k]),
            'y': int(res['rows_out'][1][st.M + yk]),
            'z': int(res['rows_out'][1][st.M + zk]),
        }
    out['step1_baseline'] = info(res1)
    out['step2_baseline'] = info(res2)
    out['step3_baseline'] = info(res3)
    # exact seed removals at step1 (P1/P2/both), then 3 subsequent full steps
    seed_tests = {}
    for lab, ex in [('remove_P1', {w1id}), ('remove_P2', {w2id}), ('remove_both', {w1id, w2id})]:
        p1d, r1d = model_step(s, 'SMC', ex)
        curd = p1d
        steps = []
        for kk in range(2, 6):
            curd, resd = model_step(curd)
            d = info(resd)
            d['step'] = kk
            steps.append(d)
        seed_tests[lab] = {
            'legal': C.is_legal_state(p1d),
            'after_step1': {'x1': int(p1d['rows'][1][st.M + x1k]),
                            'x2': int(p1d['rows'][1][st.M + x2k])},
            'steps2_to5': steps,
        }
    # joint restore x1/x2 after both removed
    p1d, _ = model_step(s, 'SMC', {w1id, w2id})
    restores = {}
    for lab, vals in [('restore_x1_only', {x1k: cfg['new1']}),
                      ('restore_x2_only', {x2k: cfg['new2']}),
                      ('restore_both', {x1k: cfg['new1'], x2k: cfg['new2']})]:
        rows = [list(r) for r in p1d['rows']]
        for o, v in vals.items():
            rows[1][st.M + o] = v
        sd = dict(p1d, rows=tuple(tuple(r) for r in rows))
        legal = C.is_legal_state(sd)
        if not legal:
            restores[lab] = {'legal': False}
            continue
        p2s, r2s = model_step(sd)
        p3s, r3s = model_step(p2s)
        restores[lab] = {
            'legal': True, 'step2': info(r2s), 'step3': info(r3s),
            'step2_legal_output': C.is_legal_state(p2s),
            'step3_legal_output': C.is_legal_state(p3s),
        }
    out['seed_removal'] = seed_tests
    out['seed_restore_after_double_remove'] = restores
    # exact removal of S1_new at step2 and X/H matched rescue
    p2d, r2d = model_step(post1, 'SMC', {s1id})
    p3d, r3d = model_step(p2d)
    out['remove_S1_step2'] = {
        'legal_step2': C.is_legal_state(p2d),
        'step2': info(r2d),
        'step3': info(r3d),
        'step3_legal': C.is_legal_state(p3d),
    }
    sx = dict(p2d, rows=post2['rows'])
    sh = dict(p2d, history=post2['history'])
    if C.is_legal_state(sx):
        px, rx = model_step(sx)
        out['remove_S1_X_only_step3'] = {'legal': True, 'info': info(rx), 'legal_out': C.is_legal_state(px)}
    else:
        out['remove_S1_X_only_step3'] = {'legal': False}
    if C.is_legal_state(sh):
        ph, rh = model_step(sh)
        out['remove_S1_H_only_step3'] = {'legal': True, 'info': info(rh), 'legal_out': C.is_legal_state(ph)}
    else:
        out['remove_S1_H_only_step3'] = {'legal': False}
    # output y value replacement/blocking at post2 before step3
    vals = []
    base_y = int(post2['rows'][1][st.M + yk])
    for nv in (0, 1, 2, 3):
        if nv == base_y:
            continue
        rows = [list(r) for r in post2['rows']]
        rows[1][st.M + yk] = nv
        sv = dict(post2, rows=tuple(tuple(r) for r in rows))
        legal = C.is_legal_state(sv)
        if not legal:
            vals.append({'new_y': nv, 'legal': False})
            continue
        ns, res = model_step(sv)
        acc = accepted_smc(res)
        s2_at = [r for r in acc if r['offset'] == cfg['b4']]
        vals.append({
            'new_y': nv, 'legal': True, 'legal_output': C.is_legal_state(ns),
            'S2_versions_at_b4': [r['word'] for r in s2_at],
            'S2_writes': [w for r in s2_at for w in r['writes']],
            'z': int(res['rows_out'][1][st.M + zk]),
            'z_changed_vs_baseline': int(res['rows_out'][1][st.M + zk]) != int(post3['rows'][1][st.M + zk]),
            'same_S2_version_present': _has_version(acc, cfg['b4'], cfg['w4new']),
        })
    out['y_value_interventions_step3'] = vals
    # exact remove S2 at step3
    p3r, r3r = model_step(post2, 'SMC', {s2id})
    out['remove_S2_step3'] = {
        'legal': C.is_legal_state(p3r), 'z': int(p3r['rows'][1][st.M + zk]),
        'z_changed_vs_baseline': int(p3r['rows'][1][st.M + zk]) != int(post3['rows'][1][st.M + zk]),
        'info': info(r3r),
    }
    # re-formation after S1 deletion at step2: continue full law steps3..10
    cur_re = p2d
    reform = []
    for kk in range(3, 11):
        cur_re, res_re = model_step(cur_re)
        d = info(res_re)
        d['step'] = kk
        reform.append(d)
    out['reformation_after_S1_removal'] = reform
    out['native_calls'] = tuple(C.NATIVE_GUARD)
    return out


def task_fusion(cfg):
    C.install_guard()
    s = build_chain_state(cfg)
    # baseline three steps
    bstates = [s]
    bres = []
    cur = s
    for _ in range(3):
        cur, res = model_step(cur)
        bres.append(res)
        bstates.append(cur)
    # build fused step1 relation replacing P1+P2
    base, H, t, X, active, occ, base_rels, base_gets, base_cost, releases, gates = R._prelude(s)
    tokens, details = build_smc(X, H, 'SMC')
    w1id = (1, cfg['bP1'], tuple(cfg['w1']), 'SMC')
    w2id = (1, cfg['bP2'], tuple(cfg['w2']), 'SMC')
    rem = tuple(r for r in tokens if
                not (r.actor == 1 and r.address == st.M + cfg['bP1'] and tuple(r.word) == tuple(cfg['w1'])) and
                not (r.actor == 1 and r.address == st.M + cfg['bP2'] and tuple(r.word) == tuple(cfg['w2'])))
    reads = {}
    for off, w in [(cfg['bP1'], cfg['w1']), (cfg['bP2'], cfg['w2'])]:
        for i, v in enumerate(w):
            reads[(1, st.M + off + i)] = v
    reads[(1, st.M + cfg['x1'])] = cfg['w3old'][cfg['j1']]
    reads[(1, st.M + cfg['x2'])] = cfg['w3old'][cfg['j2']]
    writes = {(1, st.M + cfg['x1']): cfg['new1'], (1, st.M + cfg['x2']): cfg['new2']}
    fused = R.make_rel(1, st.M + cfg['bP1'], tuple(cfg['w1']), 'SMC_FUSED', reads, writes)
    tok2 = tuple(rem) + (fused,)
    res1f = P.compose(X, H, t, base_rels, base_gets, base_cost, tok2, [])
    curf = st.World(base.profile, res1f['rows_out'], t + 1, base.tape,
                    base.cursor + 1, st.GRANT - res1f['charged_cost'])
    hwf = st.HistoryWorld(curf, res1f['history_out'])
    statef = C.state_dict(curf, hwf)
    rf_stats = []
    curf = statef
    for stepidx in range(2, 4):
        curf, resf = model_step(curf)
        rf_stats.append({
            'step': stepidx,
            'rows_equal': resf['rows_out'] == bres[stepidx - 1]['rows_out'],
            'history_equal': resf['history_out'] == bres[stepidx - 1]['history_out'],
            'cleared_equal': resf['cleared'] == bres[stepidx - 1]['cleared'],
            'status_equal': resf['status'] == bres[stepidx - 1]['status'],
            'z_equal': curf['rows'][1][st.M + cfg['z']] == bstates[stepidx]['rows'][1][st.M + cfg['z']],
        })
    return {
        'legal_fused_state': C.is_legal_state(statef),
        'step1': {
            'status': res1f['status'],
            'fused_accepted': fused in res1f['accepted_obj'],
            'rows_equal': res1f['rows_out'] == bres[0]['rows_out'],
            'history_equal': res1f['history_out'] == bres[0]['history_out'],
            'cleared_equal': res1f['cleared'] == bres[0]['cleared'],
            'status_equal': res1f['status'] == bres[0]['status'],
            'charged_baseline': bres[0]['charged_cost'],
            'charged_fused': res1f['charged_cost'],
        },
        'steps2_3': rf_stats,
        'native_calls': tuple(C.NATIVE_GUARD),
    }


def firstfill_regression(d_r9, archive):
    ff = d_r9['historical_firstfill_local']
    summary = collections.Counter()
    records = []
    for step, field, expected, _ in ff:
        e = C.load_event(step, archive)
        X = tuple(map(tuple, e['pre_rel']))
        H = tuple(map(tuple, e['history_before']))
        t = int(e['tick'])
        active = tuple(j for j, r in enumerate(X) if r[st.S] in (2, 3))
        occ = tuple(j for j, r in enumerate(X) if r[st.S])
        br = []
        bg = {}
        for j in active:
            for k in range(0, 92, 4):
                au = {}
                rr = C.rel.derive(X, j, k, t, occ, active, audit=au)
                if rr is not None:
                    br.append(rr)
                    bg[rr] = {tuple(kk) for kk, v in au['consumed']}
        br = tuple(sorted(br, key=lambda r: (r.actor, r.address)))
        bc = C.resources.work_cost(active, occ, int(e['token']), range(0, 92, 4))
        fres = P.compose(X, H, t, br, bg, bc, (), [])
        toks, det = build_smc(X, H, 'SMC')
        cres = P.compose(X, H, t, br, bg, bc, toks, det)
        fv = int(fres['rows_out'][1][int(field)])
        cv = int(cres['rows_out'][1][int(field)])
        fbase = set(fres['accepted_obj'])
        cbase = set(cres['accepted_obj']) - set(cres['token_relations'])
        def wr(z, rels):
            return {(r.actor, r.address, r.kind, r.word, tuple(kk), int(v),
                     int(z['rows_out'][kk[0]][kk[1]])) for r in rels for kk, v in r.writes}
        mat_diff = [x for x in C.diff(fres['rows_out'], cres['rows_out'])
                    if st.M <= x[1] < st.BORN]
        hist_diff = C.diff(fres['history_out'], cres['history_out'])
        nontarget = [x for x in mat_diff if x[1] != int(field)]
        summary['steps'] += 1
        summary['frozen_target_ok'] += int(fv == int(expected))
        summary['smc_target_ok'] += int(cv == int(expected))
        summary['smc_commit'] += int(cres['status'] == 'COMMIT')
        summary['base_accepted_equal'] += int(fbase == cbase)
        summary['base_committed_outputs_equal'] += int(wr(fres, fbase) == wr(cres, cbase))
        summary['material_diff_cases'] += int(bool(mat_diff))
        summary['material_diff_key_occurrences'] += len(mat_diff)
        summary['nontarget_material_diff_cases'] += int(bool(nontarget))
        summary['nontarget_material_diff_occurrences'] += len(nontarget)
        summary['history_diff_cases'] += int(bool(hist_diff))
        if mat_diff or hist_diff or fbase != cbase:
            records.append({'step': step, 'field': field, 'material_diff_keys': len(mat_diff),
                            'nontarget_diff_keys': len(nontarget), 'history_diff_keys': len(hist_diff),
                            'base_accepted_equal': fbase == cbase})
    return dict(summary), records


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--archive', type=Path, default=C.ARCHIVE_DEFAULT)
    ap.add_argument('--d-r9', type=Path, default=HERE / 'd_r9_increment_result.json')
    ap.add_argument('--workers', type=int, default=8)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    if sha_file(HERE / 'c_uh2_r18_dual_role_conflict_composition.py') != R18_SHA:
        raise RuntimeError('R18 SHA mismatch')
    if sha_file(HERE / 'c_uh2_r12_musc1_prototype.py') != R12_SHA:
        raise RuntimeError('R12 SHA mismatch')
    if sha_file(HERE / 'c_uh2_mcl1_r9_core.py') != CORE_SHA:
        raise RuntimeError('core SHA mismatch')
    if sha_file(args.d_r9) != D_R9_SHA:
        raise RuntimeError('D R9 SHA mismatch')
    D9 = json.loads(args.d_r9.read_bytes())
    C.install_guard()
    archive = str(args.archive)
    cfgs = chain_configs()
    all_native = []
    # fixed trajectories
    branch_args = [(fx, sb, archive) for fx in FIXTURES for sb in ('F', 'C')]
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers,
                                                initializer=init_worker,
                                                initargs=(archive,)) as ex:
        branches = list(ex.map(task_branch, branch_args, chunksize=1))
    traj = collections.Counter()
    label = collections.Counter()
    max_req = 0
    max_charged = 0
    min_charged = 10**18
    for r in branches:
        ss = r['summary']
        traj.update({k: v for k, v in ss.items()
                     if k not in ('max_requested_cost', 'max_charged_cost', 'min_charged_cost')})
        max_req = max(max_req, ss.get('max_requested_cost', 0))
        max_charged = max(max_charged, ss.get('max_charged_cost', 0))
        min_charged = min(min_charged, ss.get('min_charged_cost', 10**18))
        label.update(r['label_erasure'])
        all_native.extend(r.get('native_calls', ()))
    traj['max_requested_cost'] = max_req
    traj['max_charged_cost'] = max_charged
    traj['min_charged_cost'] = min_charged
    # chain dynamic experiments for 3 isolated legal controls
    with concurrent.futures.ProcessPoolExecutor(max_workers=len(cfgs),
                                                initializer=init_worker,
                                                initargs=(archive,)) as ex:
        chains = list(ex.map(task_chain, cfgs, chunksize=1))
    with concurrent.futures.ProcessPoolExecutor(max_workers=len(cfgs),
                                                initializer=init_worker,
                                                initargs=(archive,)) as ex:
        fusions = list(ex.map(task_fusion, cfgs, chunksize=1))
    for r in chains + fusions:
        all_native.extend(r.get('native_calls', ()))
    reg_summary, reg_records = firstfill_regression(D9, archive)
    # summarize chains
    primary = chains[0] if chains else None
    chain_summaries = []
    for r in chains:
        traj0 = r['baseline_trajectory']
        accepted_steps = collections.Counter()
        new_versions = []
        cfg = r['cfg']
        start_words = {tuple(cfg['w1']), tuple(cfg['w2']), tuple(cfg['w3old']), tuple(cfg['w4old'])}
        for stp in traj0:
            for a in stp['accepted']:
                accepted_steps[(a['offset'], tuple(a['word']))] += 1
                if tuple(a['word']) not in start_words:
                    new_versions.append({'step': stp['step'], 'offset': a['offset'], 'word': a['word']})
        chain_summaries.append({
            'cfg': cfg,
            'legal_input': r['legal_input'],
            'baseline_all_commit': all(x['status'] == 'COMMIT' for x in traj0),
            'baseline_all_legal': all(x['legal_next'] for x in traj0),
            'accepted_version_counts': [[off, list(w), cnt] for (off, w), cnt in sorted(accepted_steps.items())],
            'accepted_new_version_events': new_versions,
            'step1_baseline': r['step1_baseline'],
            'step2_baseline': r['step2_baseline'],
            'step3_baseline': r['step3_baseline'],
            'seed_restore_both_step2_S1': r['seed_restore_after_double_remove'].get('restore_both', {}).get('step2', {}),
            'seed_restore_both_step3_S2': r['seed_restore_after_double_remove'].get('restore_both', {}).get('step3', {}),
            'seed_restore_x1_only_step2_S1': r['seed_restore_after_double_remove'].get('restore_x1_only', {}).get('step2', {}),
            'seed_restore_x2_only_step2_S1': r['seed_restore_after_double_remove'].get('restore_x2_only', {}).get('step2', {}),
            'remove_S1_step2': r['remove_S1_step2'],
            'remove_S1_X_only': r.get('remove_S1_X_only_step3'),
            'remove_S1_H_only': r.get('remove_S1_H_only_step3'),
            'remove_S2_step3': r['remove_S2_step3'],
            'first_reformation_step_S1': next((x['step'] for x in r['reformation_after_S1_removal']
                                               if x['accepted_S1_new']), None),
            'first_reformation_step_S2': next((x['step'] for x in r['reformation_after_S1_removal']
                                               if x['accepted_S2_new']), None),
            'reformation_trajectory': r['reformation_after_S1_removal'],
            'y_value_interventions': r['y_value_interventions_step3'],
            'seed_removal_P1_steps2_to5': r['seed_removal']['remove_P1']['steps2_to5'],
            'seed_removal_P2_steps2_to5': r['seed_removal']['remove_P2']['steps2_to5'],
            'seed_removal_both_steps2_to5': r['seed_removal']['remove_both']['steps2_to5'],
        })
    out = {
        'schema': 'C_UH2_R20_SMC_CONSUMED_REFORMATION_V1',
        'role': 'B/C R20 zero-native endogenous version formation, successor consumption and reformation prototype; pending independent D audit and A adjudication',
        'status': 'R20_ZERO_NATIVE_SUBMITTED_FOR_INDEPENDENT_D_AUDIT',
        'inputs': {
            'r18_script_sha256': R18_SHA, 'r12_script_sha256': R12_SHA,
            'core_script_sha256': CORE_SHA, 'd_r9_sha256': D_R9_SHA,
            'input_commit': '9e81781d119fa88bbd40a2b6ff0234fed2413ae8',
        },
        'candidate_contract': {
            'name': 'SMC (Self-interpreting Material Composition)',
            'unit': 'every complete non-hole contiguous 4-cell material word in allocated S=1 unit, offset b=0..88 (frozen Rel.word length4)',
            'law': {
                'code': 'w0+3*w1+9*w2+27*w3',
                'target_offset': 't=(b+3*code+5) mod 92; skip if target HOLE(3)',
                'write': '{(u,M+t): (old + 1 + (code % 2)) mod 3}',
                'reads': 'exact word cells plus target old material value',
            },
            'no_role_classes': 'single generic rule law for every complete word; no researcher A/B role partition or paired generation; mechanism versions are arbitrary material word identities formed/changed by accepted writes',
            'strict': 'World/HistoryWorld validation, frozen ternary table composition, no side tables/control/lifecycle/cross-unit writes, explicit token/composition cost',
        },
        'summary': {
            'fixed_trajectory': dict(traj),
            'label_erasure_72_steps': dict(label),
            'chain_contexts': len(chain_summaries),
            'chain_summaries': chain_summaries,
            'failure_test_fusion': fusions,
            'regression_60_firstfill': reg_summary,
            'all_trajectory_commits': traj.get('commit') == traj.get('steps'),
            'all_trajectory_legal_next': traj.get('legal_next') == traj.get('steps'),
            'grant': int(st.GRANT),
        },
        'chains_full_records': chains,
        'fusion_records': fusions,
        'regression_records': reg_records,
        'boundary': [
            'Zero-native fixed archived trajectories and explicitly isolated legal control states; all three chain controls are engineered initial material seeds under a fixed generic researcher metarule, not natural evolution or spontaneous origin.',
            'Seed rule versions P1/P2 are initial material patterns in isolated controls; newly formed successor versions S1/S2 and their causal contribution/consumption/re-formation are the endogenous-version evidence; no claim of empty-state spontaneous mechanism genesis.',
            'No reader-version change/same-value write/local persistence is counted as downstream output change; separate counts and exact early/late interference noted in records.',
            'Replacement/output interventions and X/H are external state-field interventions, not autonomous repairs; chain controls are isolated synthetic legal states, not natural history or all legal states.',
            'Fusion/label-erasure controls are negative bounds: a relabelled generic kind is identical; a single multi-write fused relation at step1 may reproduce local chain rows/H/cleared and is reported as negative irreducibility, not hidden.',
            '60 firstfill target/base accepted/base output regression is local with full material/H differences reported; abstract cost under grant is not D04; source authentication unresolved; Stage9/10 not passed; no natural run/READY/old budget reuse.',
        ],
        'native_calls': sorted(set(all_native)),
    }
    args.out.write_text(json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps({
        'summary_keys': list(out['summary'].keys()),
        'fixed_trajectory': dict(traj),
        'label_erasure': dict(label),
        'chains_compact': [{k: v for k, v in c.items() if k not in ('reformation_trajectory', 'seed_removal_P1_steps2_to5', 'seed_removal_P2_steps2_to5', 'seed_removal_both_steps2_to5', 'y_value_interventions')} for c in chain_summaries],
        'regression_60_firstfill': reg_summary,
        'native_calls': out['native_calls'],
    }, ensure_ascii=False, sort_keys=True, indent=2, default=str))


if __name__ == '__main__':
    main()
