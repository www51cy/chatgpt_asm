#!/usr/bin/env python3
"""R19 zero-native Independent Content-defined Roles and Material Exchange (ICR).

Researcher-defined candidate meta-law on frozen legal U1-R/UH2 states:
  * A complete non-hole 4-cell word w=(w0,w1,w2,w3) at offset b=0..88 in
    an allocated S=1 unit, code=w0+3w1+9w2+27w3, yields AT MOST ONE relation
    selected by content predicates (never a co-generated pair):
      PA(w): (w0+w1) mod 3 == 0
          -> ICR_A, target tA=(b+4*code+9) mod 92,
             raw write vA=(w0+2*w1+1) mod 3;
      PB(w): (w2+w3) mod 3 == 0 and not PA(w)
          -> ICR_B, target tB=(b+7*code+23) mod 92,
             raw write vB=(2*w2+w3+2) mod 3;
      otherwise no relation.
  * Target HOLE -> skip (no fill). Each relation reads its exact word and
    target old value, writes only the single target material cell, no
    side table/control/lifecycle/cross-unit writes.
  * Roles are independent content classes (disjoint, one relation per word,
    distinct content predicates, targets, values and read supports) rather
    than a paired two-role transform. Cross-word/temporal material exchange
    occurs when an accepted role write changes a material cell inside another
    independently formed word, causally changing its glyph/role/target/value.
No natural run; zero-native fixed fixtures and labeled isolated legal states;
strict World/HistoryWorld; frozen ternary table; explicit cost; portable
worker archive passed explicitly; no candidate admission or Stage9/10 claim.
"""
import argparse, collections, concurrent.futures, hashlib, json, sys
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
HORIZON = 4
_WORKER_ARCHIVE = None
_WORKER_BASE = None


def sha(b):
    return hashlib.sha256(b).hexdigest()


def digits(code):
    return tuple((code // (3 ** i)) % 3 for i in range(4))


def word_code(w):
    return w[0] + 3 * w[1] + 9 * w[2] + 27 * w[3]


def pred_A(w):
    return (w[0] + w[1]) % 3 == 0


def pred_B(w):
    return (w[2] + w[3]) % 3 == 0 and not pred_A(w)


def target_A(w, b):
    return (b + 4 * word_code(w) + 9) % 92


def target_B(w, b):
    return (b + 7 * word_code(w) + 23) % 92


def val_A(w):
    return (w[0] + 2 * w[1] + 1) % 3


def val_B(w):
    return (2 * w[2] + w[3] + 2) % 3


def build_icr(X, H, mode='ICR', exclude=None):
    exclude = exclude or set()
    if mode == 'frozen':
        return (), []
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
            code = word_code(w)
            role = None
            if pred_A(w):
                role = ('ICR_A', val_A(w), target_A(w, b))
            elif pred_B(w):
                role = ('ICR_B', val_B(w), target_B(w, b))
            if role is None:
                continue
            kind, val, t = role
            if mode == 'ICR_A' and kind != 'ICR_A':
                continue
            if mode == 'ICR_B' and kind != 'ICR_B':
                continue
            if mode == 'ICR_F':
                kind_out = 'ICR_F'
            else:
                kind_out = kind
            if mat[t] == 3:
                details.append({'kind': 'ICR_SKIP_HOLE', 'role': kind, 'u': u,
                                'b': b, 'word': w, 'code': code, 't': t,
                                'val': val, 'old': 3})
                continue
            ident = (u, b, w, kind)
            if ident in exclude:
                details.append({'kind': 'ICR_EXCLUDED', 'role': kind, 'u': u,
                                'b': b, 'word': w, 'code': code, 't': t,
                                'val': val, 'old': mat[t]})
                continue
            reads = {(u, st.M + b + i): mat[b + i] for i in range(4)}
            reads[(u, st.M + t)] = mat[t]
            rel = R.make_rel(u, st.M + b, w, kind_out, reads, {(u, st.M + t): val})
            tokens.append(rel)
            details.append({'kind': kind_out, 'role': kind, 'u': u, 'b': b,
                            'word': w, 'code': code, 't': t, 'val': val,
                            'old': mat[t]})
    tokens = tuple(sorted(tokens, key=lambda r: (r.actor, r.address, r.kind, r.word)))
    return tokens, details


def model_step(state, mode='ICR', exclude=None):
    base, H, t, X, active, occ, base_rels, base_gets, base_cost, releases, gates = R._prelude(state)
    tokens, details = build_icr(X, H, mode, exclude)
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


def accepted_role_info(res):
    out = []
    for r in res['accepted_token_obj']:
        if r.kind not in ('ICR_A', 'ICR_B', 'ICR_F'):
            continue
        outs = []
        for kk, v in r.writes:
            kk = tuple(kk)
            outs.append({'key': [kk[0], kk[1] - st.M], 'key_abs': [kk[0], kk[1]],
                         'value': int(v), 'old': int(res['X'][kk[0]][kk[1]]),
                         'new': int(res['rows_out'][kk[0]][kk[1]])})
        out.append({'kind': r.kind, 'actor': r.actor,
                    'offset': r.address - st.M, 'address': r.address,
                    'word': list(r.word), 'reads': [[list(k), v] for k, v in r.reads],
                    'writes': outs})
    return out


def writers_on(res, key_abs):
    out = []
    for r in res['accepted_obj']:
        for kk, v in r.writes:
            if tuple(kk) == tuple(key_abs):
                out.append({'kind': r.kind, 'actor': r.actor,
                            'offset': r.address - st.M, 'word': list(r.word),
                            'value': int(v)})
    return out


def init_worker(archive):
    global _WORKER_ARCHIVE, _WORKER_BASE
    C.install_guard()
    _WORKER_ARCHIVE = archive
    e = C.load_event(5448, archive)
    _WORKER_BASE = C.candidate_post_state_from_event(e)[0]


def _patch_base(words, targets_nonhole, delta_offsets):
    """Patch unit1 material holes and place exact isolated words/target cells."""
    rows = [list(r) for r in _WORKER_BASE['rows']]
    hist = [list(r) for r in _WORKER_BASE['history']]
    for i in range(92):
        rows[1][st.M + i] = 3
        hist[1][st.M + i] = 3
    for off, w in words:
        for i, v in enumerate(w):
            rows[1][st.M + off + i] = v
            hist[1][st.M + off + i] = v
    for off in targets_nonhole:
        rows[1][st.M + off] = 0
        hist[1][st.M + off] = 0
    for off, nv in delta_offsets:
        hist[1][st.M + off] = nv
    return dict(_WORKER_BASE, rows=tuple(tuple(r) for r in rows),
                history=tuple(tuple(r) for r in hist))


def task_branch(args):
    fx, sb, archive = args
    cur = candidate_start(fx, sb, archive)
    summary = collections.Counter()
    exchanges = []
    steps_info = []
    prev_roles = []
    for k in range(1, HORIZON + 1):
        ns, res = model_step(cur)
        roles_acc = accepted_role_info(res)
        ad = [d for d in res['token_details'] if d['kind'] in ('ICR_A', 'ICR_B')]
        # exact exclusivity check on generated roles by word
        byword = collections.defaultdict(set)
        for d in ad:
            byword[(d['u'], d['b'], tuple(d['word']))].add(d['kind'])
        both_word = sum(1 for s in byword.values() if len(s) > 1)
        ak = collections.Counter(r['kind'] for r in roles_acc)
        if ak['ICR_A'] and ak['ICR_B']:
            act = 'both_accepted'
        elif ak['ICR_A']:
            act = 'A_only_accepted'
        elif ak['ICR_B']:
            act = 'B_only_accepted'
        else:
            act = 'neither_accepted'
        summary['steps'] += 1
        summary['commit'] += int(res['status'] == 'COMMIT')
        summary['legal_next'] += int(C.is_legal_state(ns))
        summary['tokens_generated_A'] += sum(1 for d in ad if d['kind'] == 'ICR_A')
        summary['tokens_generated_B'] += sum(1 for d in ad if d['kind'] == 'ICR_B')
        summary['tokens_accepted_A'] += ak['ICR_A']
        summary['tokens_accepted_B'] += ak['ICR_B']
        summary['tokens_generated_total'] += len(res['token_relations'])
        summary['tokens_accepted_total'] += len(res['accepted_token_obj'])
        summary['hole_skips'] += sum(1 for d in res['token_details']
                                    if d['kind'] == 'ICR_SKIP_HOLE')
        summary['material_changed_keys'] += len(res['material_changed'])
        summary['words_with_both_roles'] += both_word
        summary[act] += 1
        steps_info.append({'fixture': fx, 'branch': sb, 'step': fx + k,
                           'status': res['status'],
                           'requested_cost': res['requested_cost'],
                           'charged_cost': res['charged_cost'],
                           'legal_next': C.is_legal_state(ns),
                           'accepted_tokens': len(res['accepted_token_obj']),
                           'generated_tokens': len(res['token_relations'])})
        # exchanges from prev step accepted role writes to this step accepted roles
        for pw in prev_roles:
            for w in pw['writes']:
                if w['old'] == w['value']:
                    continue
                key_abs = tuple(w['key_abs'])
                for rr in roles_acc:
                    read_keys = {tuple(x[0]) for x in rr['reads']}
                    if key_abs not in read_keys:
                        continue
                    inword = rr['address'] <= key_abs[1] < rr['address'] + 4
                    if not inword:
                        continue
                    # downstream accepted write changed raw/old relation
                    dw = rr['writes'][0]
                    rec = {
                        'fixture': fx, 'branch': sb,
                        'writer_step_index': k - 1, 'writer_step': fx + k - 1,
                        'reader_step_index': k, 'reader_step': fx + k,
                        'writer': {'kind': pw['kind'], 'actor': pw['actor'],
                                   'offset': pw['offset'], 'word': pw['word']},
                        'reader': {'kind': rr['kind'], 'actor': rr['actor'],
                                   'offset': rr['offset'], 'word': rr['word'],
                                   'write_key': dw['key'], 'write_value': dw['value'],
                                   'write_old': dw['old'], 'write_new': dw['new']},
                        'material_key': list(w['key']),
                        'write_old': w['old'], 'write_value': w['value'],
                        'write_actually_changed': w['old'] != w['value'],
                        'cross_role': pw['kind'] != rr['kind'],
                        'downstream_value_changed': dw['old'] != dw['value'],
                    }
                    exchanges.append(rec)
        # count complete words with no role generated (from res['X'] after prelude)
        zero_count = 0
        for u in range(st.C):
            if res['X'][u][st.S] != 1:
                continue
            mat = [int(res['X'][u][st.M + b]) for b in range(92)]
            for b in range(0, 89):
                w = tuple(mat[b:b + 4])
                if 3 not in w and not pred_A(w) and not pred_B(w):
                    zero_count += 1
        summary['zero_role_complete_words'] += zero_count
        prev_roles = roles_acc
        cur = ns
    return {'fixture': fx, 'branch': sb, 'summary': dict(summary),
            'steps_info': steps_info,
            'exchanges': exchanges, 'native_calls': tuple(C.NATIVE_GUARD)}


def task_natural_exchange(ev):
    fx, sb = ev['fixture'], ev['branch']
    writer_step_index = ev['writer_step_index']
    archive = _WORKER_ARCHIVE
    s = candidate_start(fx, sb, archive)
    for _ in range(1, writer_step_index):
        s, _ = model_step(s)
    postA, resA = model_step(s)
    postB, resB = model_step(postA)
    wk = ev['writer']
    rk = ev['reader']
    key = tuple(ev['material_key'])
    key_abs = (1, st.M + key[1])
    # writer ident in step A
    wident = (1, wk['offset'], tuple(wk['word']), wk['kind'])
    postD, resD = model_step(s, 'ICR', {wident})
    postD2, resD2 = model_step(postD)
    rident = (1, rk['offset'], tuple(rk['word']), rk['kind'])
    postBr, resBr = model_step(postA, 'ICR', {rident})
    # X only / H only next step rescue from D
    sx = dict(postD, rows=postA['rows'])
    nx, resx = model_step(sx) if C.is_legal_state(sx) else (None, None)
    sh = dict(postD, history=postA['history'])
    nh, resh = model_step(sh) if C.is_legal_state(sh) else (None, None)
    # output value replacement/blocking on postA at key
    val_tests = []
    base_val = int(postA['rows'][key[0]][st.M + key[1]])
    for nv in (0, 1, 2, 3):
        if nv == base_val:
            continue
        rows = [list(r) for r in postA['rows']]
        rows[key[0]][st.M + key[1]] = nv
        sv = dict(postA, rows=tuple(tuple(r) for r in rows))
        if not C.is_legal_state(sv):
            val_tests.append({'new_value': nv, 'legal': False})
            continue
        nsv, resv = model_step(sv)
        same_reader = [r for r in accepted_role_info(resv)
                       if r['actor'] == rk['actor'] and r['offset'] == rk['offset']
                       and r['kind'] == rk['kind']]
        val_tests.append({
            'new_value': nv, 'legal': True, 'legal_output': C.is_legal_state(nsv),
            'same_reader_present': bool(same_reader),
            'reader_versions': [{'kind': r['kind'], 'word': r['word'],
                                 'write_key': r['writes'][0]['key'],
                                 'write_value': r['writes'][0]['value']}
                                for r in accepted_role_info(resv)
                                if r['actor'] == rk['actor'] and r['offset'] == rk['offset']],
            'target_value': int(nsv['rows'][rk['write_key'][0]][st.M + rk['write_key'][1]]),
            'same_reader_target': ([r['writes'][0]['value'] for r in same_reader]
                                   if same_reader else None),
        })
    reader_base = [r for r in accepted_role_info(resB)
                   if r['actor'] == rk['actor'] and r['offset'] == rk['offset']
                   and r['kind'] == rk['kind']]
    reader_D = [r for r in accepted_role_info(resD2)
                if r['actor'] == rk['actor'] and r['offset'] == rk['offset']]
    reader_x = ([r for r in accepted_role_info(resx)
                 if r['actor'] == rk['actor'] and r['offset'] == rk['offset']]
                if resx is not None else [])
    reader_h = ([r for r in accepted_role_info(resh)
                 if r['actor'] == rk['actor'] and r['offset'] == rk['offset']]
                if resh is not None else [])
    tkey = tuple(rk['write_key'])
    return {
        'fixture': fx, 'branch': sb, 'writer_step': ev['writer_step'],
        'reader_step': ev['reader_step'], 'writer': wk, 'reader': rk,
        'material_key': list(key),
        'writer_modifies_key': int(postA['rows'][key[0]][st.M + key[1]]) != int(resA['X'][key[0]][st.M + key[1]]),
        'baseline': {
            'post_write_key_value': int(postA['rows'][key[0]][st.M + key[1]]),
            'old_key_value': int(resA['X'][key[0]][st.M + key[1]]),
            'writer_writers_on_key': writers_on(resA, key_abs),
            'reader_present': bool(reader_base),
            'reader_info': reader_base,
            'downstream_target_pre': int(postA['rows'][tkey[0]][st.M + tkey[1]]),
            'downstream_target_post': int(postB['rows'][tkey[0]][st.M + tkey[1]]),
            'rowdiff_fields': len(P._row_delta(postA['rows'], postD['rows'])),
            'histdiff_fields': len(P._row_delta(postA['history'], postD['history'])),
        },
        'exact_writer_removal': {
            'key_after_removal': int(postD['rows'][key[0]][st.M + key[1]]),
            'key_changed_vs_baseline': int(postD['rows'][key[0]][st.M + key[1]]) != int(postA['rows'][key[0]][st.M + key[1]]),
            'reader_in_next_step': reader_D,
            'same_reader_absent': not any(r['kind'] == rk['kind'] and r['word'] == rk['word'] for r in reader_D),
            'downstream_target_value': int(postD2['rows'][tkey[0]][st.M + tkey[1]]),
            'downstream_changed_vs_baseline': int(postD2['rows'][tkey[0]][st.M + tkey[1]]) != int(postB['rows'][tkey[0]][st.M + tkey[1]]),
            'legal_D': C.is_legal_state(postD), 'legal_next_D': C.is_legal_state(postD2),
        },
        'matched_X_H_next': {
            'X_only_legal': C.is_legal_state(sx),
            'X_only_reader': reader_x,
            'X_only_target': int(nx['rows'][tkey[0]][st.M + tkey[1]]) if nx is not None else None,
            'H_only_legal': C.is_legal_state(sh),
            'H_only_reader': reader_h,
            'H_only_target': int(nh['rows'][tkey[0]][st.M + tkey[1]]) if nh is not None else None,
        },
        'output_value_replacement_blocking': val_tests,
        'exact_reader_removal': {
            'pre_target': int(postA['rows'][tkey[0]][st.M + tkey[1]]),
            'baseline_target': int(postB['rows'][tkey[0]][st.M + tkey[1]]),
            'removed_target': int(postBr['rows'][tkey[0]][st.M + tkey[1]]),
            'changes_target': int(postBr['rows'][tkey[0]][st.M + tkey[1]]) != int(postB['rows'][tkey[0]][st.M + tkey[1]]),
            'legal': C.is_legal_state(postBr),
        },
        'native_calls': tuple(C.NATIVE_GUARD),
    }


def task_independence_controls(_):
    C.install_guard()
    WA = (0, 0, 1, 0)   # PA only
    WB = (1, 0, 1, 2)   # PB only
    WN = (1, 1, 1, 1)   # neither
    WRA = (0, 0, 0, 0)  # replacement PA word
    bA, bB, bN = 16, 48, 72
    tA, tB = target_A(WA, bA), target_B(WB, bB)
    tRA = target_A(WRA, bA)
    def roles(res):
        return accepted_role_info(res)
    out = {}
    # A-only
    s = _patch_base([(bA, WA)], [tA], [(bA, 1)])
    ns, res = model_step(s)
    out['A_only'] = {
        'word': list(WA), 'offset': bA, 'predicate': 'PA', 'target': tA,
        'legal_input': C.is_legal_state(s), 'legal_output': C.is_legal_state(ns),
        'accepted_roles': roles(res),
        'generated_roles': [d for d in res['token_details'] if d['kind'].startswith('ICR_A') or d['kind'].startswith('ICR_B')],
        'exact_remove_A': (lambda p: {'roles': roles(p[1]), 'legal': C.is_legal_state(p[0])})(
            model_step(s, 'ICR', {(1, bA, WA, 'ICR_A')})),
    }
    # B-only
    s = _patch_base([(bB, WB)], [tB], [(bB, 2)])
    ns, res = model_step(s)
    out['B_only'] = {
        'word': list(WB), 'offset': bB, 'predicate': 'PB', 'target': tB,
        'legal_input': C.is_legal_state(s), 'legal_output': C.is_legal_state(ns),
        'accepted_roles': roles(res),
        'exact_remove_B': (lambda p: {'roles': roles(p[1]), 'legal': C.is_legal_state(p[0])})(
            model_step(s, 'ICR', {(1, bB, WB, 'ICR_B')})),
    }
    # neither
    s = _patch_base([(bN, WN)], [], [(bN, 2)])
    ns, res = model_step(s)
    out['neither'] = {
        'word': list(WN), 'offset': bN,
        'legal_input': C.is_legal_state(s), 'legal_output': C.is_legal_state(ns),
        'generated_roles': [d for d in res['token_details'] if d['kind'] in ('ICR_A', 'ICR_B')],
        'accepted_roles': roles(res),
    }
    # both independently formed in one state
    s2 = _patch_base([(bA, WA), (bB, WB)], [tA, tB], [(bA, 1), (bB, 2)])
    ns2, res2 = model_step(s2)
    base_roles = roles(res2)
    rmA = model_step(s2, 'ICR', {(1, bA, WA, 'ICR_A')})
    rmB = model_step(s2, 'ICR', {(1, bB, WB, 'ICR_B')})
    # content replacement of A role word while B held fixed
    sr = _patch_base([(bA, WRA), (bB, WB)], [tRA, tB], [(bA, 1), (bB, 2)])
    nsr, resr = model_step(sr)
    out['both_independent'] = {
        'legal_input': C.is_legal_state(s2), 'legal_output': C.is_legal_state(ns2),
        'accepted_roles': base_roles,
        'read_support_A': [r['reads'] for r in base_roles if r['kind'] == 'ICR_A'],
        'read_support_B': [r['reads'] for r in base_roles if r['kind'] == 'ICR_B'],
        'targets_A': [r['writes'][0]['key'] for r in base_roles if r['kind'] == 'ICR_A'],
        'targets_B': [r['writes'][0]['key'] for r in base_roles if r['kind'] == 'ICR_B'],
        'exact_remove_A_roles': roles(rmA[1]),
        'exact_remove_B_roles': roles(rmB[1]),
        'remove_A_preserves_B': [r for r in roles(rmA[1]) if r['kind'] == 'ICR_B'] == [r for r in base_roles if r['kind'] == 'ICR_B'],
        'remove_B_preserves_A': [r for r in roles(rmB[1]) if r['kind'] == 'ICR_A'] == [r for r in base_roles if r['kind'] == 'ICR_A'],
        'content_replacement_A': {
            'new_word': list(WRA), 'new_target': tRA,
            'accepted_roles': roles(resr),
            'legal': C.is_legal_state(sr) and C.is_legal_state(nsr),
            'B_unchanged': [r for r in roles(resr) if r['kind'] == 'ICR_B'] == [r for r in base_roles if r['kind'] == 'ICR_B'],
        },
    }
    # predicate exhaustive 81-word check
    pc = collections.Counter()
    for code in range(81):
        w = digits(code)
        if pred_A(w) and pred_B(w):
            pc['both'] += 1
        elif pred_A(w):
            pc['PA_only'] += 1
        elif pred_B(w):
            pc['PB_only'] += 1
        else:
            pc['neither'] += 1
    out['predicate_counts_81_words'] = dict(pc)
    out['native_calls'] = tuple(C.NATIVE_GUARD)
    return out


def _grid_configs():
    words = [digits(c) for c in range(81)]
    PAW = [w for w in words if pred_A(w)]
    PBW = [w for w in words if pred_B(w)]
    bA = 16
    cfgs = []
    for wnew in PAW:
        for j in range(4):
            olds = []
            for o in range(3):
                if o == wnew[j]:
                    continue
                wold = tuple(o if i == j else wnew[i] for i in range(4))
                if not pred_A(wold) and not pred_B(wold):
                    olds.append(o)
            if not olds:
                continue
            old = olds[0]
            wold = tuple(old if i == j else wnew[i] for i in range(4))
            for wB in PBW:
                if val_B(wB) != wnew[j]:
                    continue
                key_off = bA + j
                bB = (key_off - 7 * word_code(wB) - 23) % 92
                if not (0 <= bB <= 85):
                    continue
                if not (bB + 3 < bA or bA + 3 < bB):
                    continue
                cfgs.append({'wold': wold, 'wnew': wnew, 'j': j, 'old': old,
                             'bA': bA, 'wB': wB, 'bB': bB,
                             'key_off': key_off, 'tA': target_A(wnew, bA),
                             'tB': target_B(wB, bB)})
    return cfgs


def _build_grid_state(cfg):
    bA, bB = cfg['bA'], cfg['bB']
    # Set reader target cell nonhole unless it lies inside placed words.
    rowsw = [(bA, cfg['wold']), (bB, cfg['wB'])]
    occupied = set()
    for off, w in rowsw:
        occupied.update(range(off, off + 4))
    targets = []
    if cfg['tA'] not in occupied:
        targets.append(cfg['tA'])
    s = _patch_base(rowsw, targets, [(bB, (cfg['wB'][0] + 1) % 3)])
    return s


def task_grid_baseline(cfg):
    C.install_guard()
    s = _build_grid_state(cfg)
    rec = {'cfg': {'bA': cfg['bA'], 'wold': list(cfg['wold']),
                   'wnew': list(cfg['wnew']), 'j': cfg['j'], 'old': cfg['old'],
                   'bB': cfg['bB'], 'wB': list(cfg['wB']),
                   'key_off': cfg['key_off'], 'tA': cfg['tA'], 'tB': cfg['tB']}}
    if not C.is_legal_state(s):
        rec.update({'valid': False, 'reason': 'illegal_input'})
        return rec
    postA, resA = model_step(s)
    key_abs = (1, st.M + cfg['key_off'])
    wr1 = writers_on(resA, key_abs)
    acc1 = accepted_role_info(resA)
    w_ok = any(r['actor'] == 1 and r['offset'] == cfg['bB'] and
               r['kind'] == 'ICR_B' and r['word'] == list(cfg['wB']) for r in acc1)
    key_post = int(postA['rows'][1][st.M + cfg['key_off']])
    key_pre = int(resA['X'][1][st.M + cfg['key_off']])
    rec.update({
        'legal_input': True, 'legal_postA': C.is_legal_state(postA),
        'status1': resA['status'], 'writer_accepted': w_ok,
        'writers_on_key': wr1, 'key_pre': key_pre, 'key_post': key_post,
        'key_changed': key_pre != key_post,
        'role_count_step1': len(acc1),
        'accepted_kinds_step1': dict(collections.Counter(r['kind'] for r in acc1)),
    })
    if not (w_ok and len(wr1) == 1 and key_pre != key_post):
        rec.update({'valid': False, 'reason': 'writer_not_unique_or_unchanged'})
        return rec
    postB, resB = model_step(postA)
    acc2 = accepted_role_info(resB)
    readers = [r for r in acc2 if r['actor'] == 1 and r['offset'] == cfg['bA'] and
               r['kind'] == 'ICR_A' and r['word'] == list(cfg['wnew'])]
    tA = cfg['tA']
    tgt_pre = int(postA['rows'][1][st.M + tA])
    tgt_post = int(postB['rows'][1][st.M + tA])
    rd = readers[0] if readers else None
    rec.update({
        'legal_postB': C.is_legal_state(postB), 'status2': resB['status'],
        'reader_accepted': bool(readers),
        'reader_write_value': rd['writes'][0]['value'] if rd else None,
        'downstream_target_pre': tgt_pre,
        'downstream_target_post': tgt_post,
        'downstream_target_changed': tgt_pre != tgt_post,
        'role_count_step2': len(acc2),
        'accepted_kinds_step2': dict(collections.Counter(r['kind'] for r in acc2)),
        'valid': bool(readers),
        'strong_changed_downstream': bool(readers and tgt_pre != tgt_post),
    })
    return rec


def task_grid_causal(cfg):
    C.install_guard()
    s = _build_grid_state(cfg)
    postA, resA = model_step(s)
    postB, resB = model_step(postA)
    key = (1, st.M + cfg['key_off'])
    tkey_idx = cfg['tA']
    tkey = (1, st.M + tkey_idx)
    wident = (1, cfg['bB'], tuple(cfg['wB']), 'ICR_B')
    rident = (1, cfg['bA'], tuple(cfg['wnew']), 'ICR_A')
    postD, resD = model_step(s, 'ICR', {wident})
    postD2, resD2 = model_step(postD)
    postBr, resBr = model_step(postA, 'ICR', {rident})
    sx = dict(postD, rows=postA['rows'])
    nx, resx = model_step(sx) if C.is_legal_state(sx) else (None, None)
    sh = dict(postD, history=postA['history'])
    nh, resh = model_step(sh) if C.is_legal_state(sh) else (None, None)
    base_reader = [r for r in accepted_role_info(resB)
                   if r['actor'] == 1 and r['offset'] == cfg['bA'] and
                   r['kind'] == 'ICR_A' and r['word'] == list(cfg['wnew'])]
    base_tgt_post = int(postB['rows'][tkey[0]][tkey[1]])
    base_tgt_pre = int(postA['rows'][tkey[0]][tkey[1]])
    rem_reader = [r for r in accepted_role_info(resD2)
                  if r['actor'] == 1 and r['offset'] == cfg['bA'] and
                  r['kind'] == 'ICR_A' and r['word'] == list(cfg['wnew'])]
    rem_target = int(postD2['rows'][tkey[0]][tkey[1]])
    x_reader = ([r for r in accepted_role_info(resx)
                 if r['actor'] == 1 and r['offset'] == cfg['bA']] if resx else [])
    h_reader = ([r for r in accepted_role_info(resh)
                 if r['actor'] == 1 and r['offset'] == cfg['bA']] if resh else [])
    # output value replacement / blocking at postA key cell
    vtests = []
    base_val = int(postA['rows'][key[0]][key[1]])
    for nv in (0, 1, 2, 3):
        if nv == base_val:
            continue
        rows = [list(r) for r in postA['rows']]
        rows[key[0]][key[1]] = nv
        sv = dict(postA, rows=tuple(tuple(r) for r in rows))
        if not C.is_legal_state(sv):
            vtests.append({'new_value': nv, 'legal': False})
            continue
        nsv, resv = model_step(sv)
        at_reader = [r for r in accepted_role_info(resv)
                     if r['actor'] == 1 and r['offset'] == cfg['bA']]
        same = any(r['kind'] == 'ICR_A' and r['word'] == list(cfg['wnew']) for r in at_reader)
        vtests.append({
            'new_value': nv, 'legal': True, 'legal_output': C.is_legal_state(nsv),
            'same_reader_present': same,
            'reader_at_offset': [{'kind': r['kind'], 'word': r['word'],
                                  'write_key': r['writes'][0]['key'],
                                  'write_value': r['writes'][0]['value']}
                                 for r in at_reader],
            'target_value': int(nsv['rows'][tkey[0]][tkey[1]]),
            'target_changed_vs_baseline': int(nsv['rows'][tkey[0]][tkey[1]]) != base_tgt_post,
        })
    return {
        'cfg': {'bA': cfg['bA'], 'wold': list(cfg['wold']),
                'wnew': list(cfg['wnew']), 'j': cfg['j'], 'old': cfg['old'],
                'bB': cfg['bB'], 'wB': list(cfg['wB']), 'key_off': cfg['key_off'],
                'tA': cfg['tA']},
        'baseline_reader': base_reader,
        'baseline_target_pre': base_tgt_pre, 'baseline_target_post': base_tgt_post,
        'writer_removal': {
            'key_changed': int(postD['rows'][key[0]][key[1]]) != int(postA['rows'][key[0]][key[1]]),
            'key_value': int(postD['rows'][key[0]][key[1]]),
            'reader_present': bool(rem_reader),
            'same_reader_present': bool(rem_reader),
            'target_value': rem_target,
            'target_changed_vs_baseline': rem_target != base_tgt_post,
            'legal': C.is_legal_state(postD) and C.is_legal_state(postD2),
        },
        'X_only': {
            'legal': C.is_legal_state(sx), 'reader': x_reader,
            'target': int(nx['rows'][tkey[0]][tkey[1]]) if nx else None,
            'at_reader': [{'kind': r['kind'], 'word': r['word']} for r in x_reader],
        },
        'H_only': {
            'legal': C.is_legal_state(sh), 'reader': h_reader,
            'target': int(nh['rows'][tkey[0]][tkey[1]]) if nh else None,
            'at_reader': [{'kind': r['kind'], 'word': r['word']} for r in h_reader],
        },
        'value_tests': vtests,
        'reader_removal': {
            'pre_target': base_tgt_pre, 'baseline_target': base_tgt_post,
            'removed_target': int(postBr['rows'][tkey[0]][tkey[1]]),
            'target_changed_vs_baseline': int(postBr['rows'][tkey[0]][tkey[1]]) != base_tgt_post,
            'legal': C.is_legal_state(postBr),
        },
        'native_calls': tuple(C.NATIVE_GUARD),
    }


def fusion_check(archive):
    """One generic relation per qualifying word reproduces ICR steps exactly."""
    out = {'steps': 0, 'rows_equal': 0, 'history_equal': 0, 'cleared_equal': 0,
           'status_equal': 0, 'charged_equal': 0, 'cost_differences': 0}
    for fx in FIXTURES:
        for sb in ('F', 'C'):
            s = candidate_start(fx, sb, archive)
            for _ in range(4):
                ns1, r1 = model_step(s)
                ns2, r2 = model_step(s, 'ICR_F')
                out['steps'] += 1
                out['rows_equal'] += int(r1['rows_out'] == r2['rows_out'])
                out['history_equal'] += int(r1['history_out'] == r2['history_out'])
                out['cleared_equal'] += int(r1['cleared'] == r2['cleared'])
                out['status_equal'] += int(r1['status'] == r2['status'])
                out['charged_equal'] += int(r1['charged_cost'] == r2['charged_cost'])
                out['cost_differences'] += int(r1['charged_cost'] != r2['charged_cost'])
                s = ns1
    return out


def firstfill_regression(d_r9, archive):
    ff = d_r9['historical_firstfill_local']
    summary = collections.Counter()
    reg_records = []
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
        toks, det = build_icr(X, H)
        cres = P.compose(X, H, t, br, bg, bc, toks, det)
        fv = int(fres['rows_out'][1][int(field)])
        cv = int(cres['rows_out'][1][int(field)])
        fbase = set(fres['accepted_obj'])
        cbase = set(cres['accepted_obj']) - set(cres['token_relations'])
        def wr(z, rels):
            return {(r.actor, r.address, r.kind, r.word, tuple(kk), int(v),
                     int(z['rows_out'][kk[0]][kk[1]]))
                    for r in rels for kk, v in r.writes}
        mat_diff = [x for x in C.diff(fres['rows_out'], cres['rows_out'])
                    if st.M <= x[1] < st.BORN]
        hist_diff = C.diff(fres['history_out'], cres['history_out'])
        nontarget = [x for x in mat_diff if x[1] != st.M + int(field)]
        summary['steps'] += 1
        summary['frozen_target_ok'] += int(fv == int(expected))
        summary['icr_target_ok'] += int(cv == int(expected))
        summary['icr_commit'] += int(cres['status'] == 'COMMIT')
        summary['base_accepted_equal'] += int(fbase == cbase)
        summary['base_committed_outputs_equal'] += int(wr(fres, fbase) == wr(cres, cbase))
        summary['material_diff_cases'] += int(bool(mat_diff))
        summary['material_diff_key_occurrences'] += len(mat_diff)
        summary['nontarget_material_diff_cases'] += int(bool(nontarget))
        summary['nontarget_material_diff_occurrences'] += len(nontarget)
        summary['history_diff_cases'] += int(bool(hist_diff))
        if mat_diff or hist_diff or fbase != cbase:
            reg_records.append({'step': step, 'field': field,
                                'material_diff_keys': len(mat_diff),
                                'nontarget_diff_keys': len(nontarget),
                                'history_diff_keys': len(hist_diff),
                                'base_accepted_equal': fbase == cbase})
    return dict(summary), reg_records


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--archive', type=Path, default=C.ARCHIVE_DEFAULT)
    ap.add_argument('--d-r9', type=Path, default=HERE / 'd_r9_increment_result.json')
    ap.add_argument('--workers', type=int, default=8)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    if sha((HERE / 'c_uh2_r18_dual_role_conflict_composition.py').read_bytes()) != R18_SHA:
        raise RuntimeError('R18 script SHA mismatch')
    if sha((HERE / 'c_uh2_r12_musc1_prototype.py').read_bytes()) != R12_SHA:
        raise RuntimeError('R12 SHA mismatch')
    if sha((HERE / 'c_uh2_mcl1_r9_core.py').read_bytes()) != CORE_SHA:
        raise RuntimeError('core SHA mismatch')
    if sha(args.d_r9.read_bytes()) != D_R9_SHA:
        raise RuntimeError('D R9 SHA mismatch')
    D9 = json.loads(args.d_r9.read_bytes())
    C.install_guard()
    archive = str(args.archive)

    # 1) fixed trajectories and natural exchange occurrences
    branch_args = [(fx, sb, archive) for fx in FIXTURES for sb in ('F', 'C')]
    all_native = []
    branch_results = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers,
                                                initializer=init_worker,
                                                initargs=(archive,)) as ex:
        for r in ex.map(task_branch, branch_args, chunksize=1):
            branch_results.append(r)
            all_native.extend(r.get('native_calls', ()))
    traj = collections.Counter()
    nat_exchanges = []
    step_records = []
    for r in branch_results:
        traj.update(r['summary'])
        nat_exchanges.extend(r['exchanges'])
        step_records.extend(r.get('steps_info', []))
    # dedupe natural exchange occurrences exactly by identity fields
    uniq = []
    seen = set()
    for x in nat_exchanges:
        key = (x['fixture'], x['branch'], x['writer_step_index'],
               x['writer']['kind'], x['writer']['offset'], tuple(x['writer']['word']),
               x['reader']['kind'], x['reader']['offset'], tuple(x['reader']['word']),
               tuple(x['material_key']))
        if key in seen:
            continue
        seen.add(key)
        uniq.append(x)
    nat_exchanges = sorted(uniq, key=lambda z: (z['fixture'], z['branch'], z['writer_step_index'],
                                               z['writer']['offset'], z['reader']['offset'],
                                               z['material_key']))

    # 2) isolated independence controls
    with concurrent.futures.ProcessPoolExecutor(max_workers=1,
                                                initializer=init_worker,
                                                initargs=(archive,)) as ex:
        indep = list(ex.map(task_independence_controls, [0], chunksize=1))[0]
    all_native.extend(indep.get('native_calls', ()))

    # 3) natural exchange causal tests
    causal_nat = []
    if nat_exchanges:
        with concurrent.futures.ProcessPoolExecutor(max_workers=min(args.workers, len(nat_exchanges)),
                                                    initializer=init_worker,
                                                    initargs=(archive,)) as ex:
            causal_nat = list(ex.map(task_natural_exchange, nat_exchanges, chunksize=1))
        for r in causal_nat:
            all_native.extend(r.get('native_calls', ()))

    # 4) isolated structural exchange grid baseline + causal tests
    cfgs = _grid_configs()
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers,
                                                initializer=init_worker,
                                                initargs=(archive,)) as ex:
        grid_base = list(ex.map(task_grid_baseline, cfgs, chunksize=4))
    for r in grid_base:
        all_native.extend(r.get('native_calls', ()))
    grid_valid_cfgs = []
    for cfg, rec in zip(cfgs, grid_base):
        if rec.get('valid'):
            grid_valid_cfgs.append(cfg)
    causal_cfgs = []
    # causal tests on every valid baseline exchange context (full systematic set)
    causal_cfgs = list(grid_valid_cfgs)
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers,
                                                initializer=init_worker,
                                                initargs=(archive,)) as ex:
        grid_causal = list(ex.map(task_grid_causal, causal_cfgs, chunksize=4)) if causal_cfgs else []
    for r in grid_causal:
        all_native.extend(r.get('native_calls', ()))

    # 5) fusion check and 60-cell historical regression
    fusion = fusion_check(archive)
    reg_summary, reg_records = firstfill_regression(D9, archive)

    # summaries
    grid_counts = collections.Counter()
    for r in grid_base:
        grid_counts['total'] += 1
        grid_counts['valid_exchange'] += int(bool(r.get('valid')))
        grid_counts['strong_changed_downstream'] += int(bool(r.get('strong_changed_downstream')))
        if r.get('valid'):
            grid_counts['legal_out'] += int(bool(r.get('legal_postA')) and bool(r.get('legal_postB')))
        else:
            grid_counts['invalid'] += 1
    causal_counts = collections.Counter()
    for r in grid_causal:
        causal_counts['contexts'] += 1
        causal_counts['writer_removal_key_changed'] += int(r['writer_removal']['key_changed'])
        causal_counts['writer_removal_reader_absent'] += int(not r['writer_removal']['same_reader_present'])
        causal_counts['writer_removal_target_changed'] += int(r['writer_removal']['target_changed_vs_baseline'])
        causal_counts['writer_removal_legal'] += int(r['writer_removal']['legal'])
        causal_counts['X_only_legal'] += int(r['X_only']['legal'])
        causal_counts['X_only_reader_restored'] += int(any(x['kind'] == 'ICR_A' and x['word'] == r['cfg']['wnew'] for x in r['X_only']['at_reader']))
        causal_counts['H_only_reader_restored'] += int(any(x['kind'] == 'ICR_A' and x['word'] == r['cfg']['wnew'] for x in r['H_only']['at_reader']))
        causal_counts['reader_removal_target_changed'] += int(r['reader_removal']['target_changed_vs_baseline'])
        causal_counts['reader_removal_legal'] += int(r['reader_removal']['legal'])
        causal_counts['value_tests'] += len(r['value_tests'])
        for vt in r['value_tests']:
            if not vt.get('legal'):
                causal_counts['value_illegal'] += 1
                continue
            causal_counts['value_legal'] += 1
            causal_counts['value_changes_reader_state'] += int(
                (not vt['same_reader_present']) or any(x['word'] != r['cfg']['wnew'] or x['write_key'] != r['cfg']['tA'] or x['write_value'] != r['baseline_reader'][0]['writes'][0]['value'] for x in vt['reader_at_offset']))
            causal_counts['value_changes_downstream_target'] += int(vt['target_changed_vs_baseline'])
            causal_counts['value_block_hole_reader_absent'] += int(vt['new_value'] == 3 and not vt['same_reader_present'])

    def summarize_nat(r):
        br = r['exact_writer_removal']
        base = r['baseline']
        base_rec = base['reader_info'][0]
        def exact_reader(lst):
            return any(x['kind'] == base_rec['kind'] and x['word'] == base_rec['word']
                       for x in lst)
        return {
            'fixture': r['fixture'], 'branch': r['branch'],
            'writer_step': r['writer_step'], 'reader_step': r['reader_step'],
            'writer_kind': r['writer']['kind'], 'reader_kind': r['reader']['kind'],
            'material_key': r['material_key'],
            'write_old': r['baseline']['old_key_value'],
            'write_value': r['baseline']['post_write_key_value'],
            'writer_unique_on_key': len(base['writer_writers_on_key']) == 1,
            'baseline_reader_present': base['reader_present'],
            'baseline_downstream_target_pre': base['downstream_target_pre'],
            'baseline_downstream_target_post': base['downstream_target_post'],
            'exact_removal_key_changed': br['key_changed_vs_baseline'],
            'exact_removal_reader_absent': br['same_reader_absent'],
            'exact_removal_downstream_target': br['downstream_target_value'],
            'exact_removal_downstream_changed': br['downstream_changed_vs_baseline'],
            'X_only_reader_restored': exact_reader(r['matched_X_H_next']['X_only_reader']),
            'H_only_reader_restored': exact_reader(r['matched_X_H_next']['H_only_reader']),
            'output_value_tests': r['output_value_replacement_blocking'],
            'reader_removal_changes_target': r['exact_reader_removal']['changes_target'],
        }
    nat_summary = [summarize_nat(r) for r in causal_nat]
    nat_counts = collections.Counter()
    for r in nat_summary:
        nat_counts['contexts'] += 1
        nat_counts['writer_unique_on_key'] += int(r['writer_unique_on_key'])
        nat_counts['baseline_reader_present'] += int(r['baseline_reader_present'])
        nat_counts['exact_removal_key_changed'] += int(r['exact_removal_key_changed'])
        nat_counts['exact_removal_reader_absent'] += int(r['exact_removal_reader_absent'])
        nat_counts['exact_removal_downstream_changed'] += int(r['exact_removal_downstream_changed'])
        nat_counts['X_only_reader_restored'] += int(r['X_only_reader_restored'])
        nat_counts['H_only_reader_restored'] += int(r['H_only_reader_restored'])
        nat_counts['reader_removal_changes_target'] += int(r['reader_removal_changes_target'])

    # Natural output value replacement/blocking: compare reader identity/write.
    nat_value_changed = 0
    nat_value_total = 0
    for r, rec in zip(nat_summary, causal_nat):
        base_info = rec['baseline']['reader_info'][0]
        base_w = base_info['writes'][0]
        for vt in r['output_value_tests']:
            if not vt.get('legal'):
                continue
            nat_value_total += 1
            if not vt['same_reader_present']:
                nat_value_changed += 1
                continue
            same = [x for x in vt['reader_versions']
                    if x['kind'] == base_info['kind'] and x['word'] == base_info['word']]
            if (not same or same[0]['write_key'] != base_w['key']
                    or same[0]['write_value'] != base_w['value']):
                nat_value_changed += 1
    nat_counts['value_tests'] = nat_value_total
    nat_counts['value_changes_reader'] = nat_value_changed
    illegal_v = 0
    hole_absent = 0
    for r in nat_summary:
        for vt in r['output_value_tests']:
            if not vt.get('legal'):
                illegal_v += 1
            elif vt['new_value'] == 3 and not vt['same_reader_present']:
                hole_absent += 1
    nat_counts['value_illegal'] = illegal_v
    nat_counts['value_block_hole_reader_absent'] = hole_absent

    # isolated independence summary
    indep_summary = {
        'predicate_counts_81_words': indep['predicate_counts_81_words'],
        'A_only_accepted_kinds': dict(collections.Counter(r['kind'] for r in indep['A_only']['accepted_roles'])),
        'B_only_accepted_kinds': dict(collections.Counter(r['kind'] for r in indep['B_only']['accepted_roles'])),
        'neither_generated_count': len(indep['neither']['generated_roles']),
        'both_accepted_kinds': dict(collections.Counter(r['kind'] for r in indep['both_independent']['accepted_roles'])),
        'remove_A_preserves_B': indep['both_independent']['remove_A_preserves_B'],
        'remove_B_preserves_A': indep['both_independent']['remove_B_preserves_A'],
        'replace_A_changes_A_preserves_B': (
            [r for r in indep['both_independent']['content_replacement_A']['accepted_roles'] if r['kind'] == 'ICR_A'][0]['word']
            != indep['both_independent']['accepted_roles'][0]['word']
            and indep['both_independent']['content_replacement_A']['B_unchanged']),
        'A_exact_remove_empty': not indep['A_only']['exact_remove_A']['roles'],
        'B_exact_remove_empty': not indep['B_only']['exact_remove_B']['roles'],
        'identity_distinct_reads': indep['both_independent']['read_support_A'] != indep['both_independent']['read_support_B'],
        'identity_distinct_targets': indep['both_independent']['targets_A'] != indep['both_independent']['targets_B'],
    }

    out = {
        'schema': 'C_UH2_R19_INDEPENDENT_ROLES_MATERIAL_EXCHANGE_V1',
        'role': 'B/C R19 zero-native independent content-defined roles and material exchange prototype; pending independent D audit and A adjudication',
        'status': 'R19_ZERO_NATIVE_SUBMITTED_FOR_INDEPENDENT_D_AUDIT',
        'inputs': {
            'r18_script': 'science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r18_dual_role_conflict_composition.py',
            'r18_script_sha256': R18_SHA,
            'r12_script_sha256': R12_SHA,
            'core_script_sha256': CORE_SHA,
            'd_r9_result_sha256': D_R9_SHA,
            'input_commit': 'f73b7028bf764aca76d05a82fac62546c2a21362',
        },
        'candidate_contract': {
            'name': 'ICR (Independent Content-defined Roles with cross-word material exchange)',
            'unit': 'complete non-hole contiguous 4-cell material word in allocated S=1 unit, offset b=0..88 (frozen Rel.word length required)',
            'predicates': {
                'PA': '(w0+w1) mod 3 == 0 -> ICR_A',
                'PB': '(w2+w3) mod 3 == 0 and not PA -> ICR_B',
                'else': 'no relation (no paired generation; at most one relation per word)',
            },
            'formulas': {
                'code': 'w0+3*w1+9*w2+27*w3',
                'ICR_A': 'tA=(b+4*code+9) mod 92; vA=(w0+2*w1+1) mod 3',
                'ICR_B': 'tB=(b+7*code+23) mod 92; vB=(2*w2+w3+2) mod 3',
                'write': 'single material write {(u,M+t): v}; skip target HOLE(3); no fill/control/lifecycle/cross-unit',
            },
            'no_side_table': True,
            'strict_state': 'World/HistoryWorld validated; explicit token/composition cost; frozen ternary table composition',
            'independence_structure': 'disjoint content classes, one relation per word, distinct predicates/read supports/targets/values; cross-word role exchange via accepted material write inside another independently formed word',
        },
        'summary': {
            'trajectory': dict(traj),
            'natural_exchange_occurrences': len(nat_exchanges),
            'natural_exchange_causal_summary': dict(nat_counts),
            'isolated_independence_summary': indep_summary,
            'isolated_grid_baseline': dict(grid_counts),
            'isolated_grid_causal': dict(causal_counts),
            'fusion_check': fusion,
            'regression_60_firstfill': reg_summary,
            'all_trajectory_commits': traj.get('commit', 0) == traj.get('steps', 0),
            'all_trajectory_legal_next': traj.get('legal_next', 0) == traj.get('steps', 0),
            'max_charged_cost_trajectory': max((x['charged_cost'] for x in step_records), default=None),
            'min_charged_cost_trajectory': min((x['charged_cost'] for x in step_records), default=None),
            'max_requested_cost_trajectory': max((x['requested_cost'] for x in step_records), default=None),
            'grant': int(st.GRANT),
        },
        'natural_exchange_occurrence_records': nat_exchanges,
        'natural_exchange_causal_records': causal_nat,
        'natural_exchange_causal_summary_records': nat_summary,
        'isolated_independence_controls': indep,
        'isolated_exchange_grid_baseline_records': grid_base,
        'isolated_exchange_grid_causal_records': grid_causal,
        'isolated_exchange_grid_counts': {'baseline': dict(grid_counts), 'causal': dict(causal_counts)},
        'regression_records': reg_records,
        'fusion_check': fusion,
        'boundary': [
            'Zero-native fixed legal fixtures and labeled isolated legal controls only; researcher-fixed ICR meta-law, not natural evolution or historical rule discovery; no natural run/READY_TO_RUN/Stage9/10.',
            'ICR has at most one relation per word; the R18 two-role co-generation/fusion failure mode is structurally removed, but a single generic per-word relation kind reproduces all 72 fixed steps (rows/H/cleared) under the fusion check; no within-word irreducible two-role claim is made.',
            'Natural exchange occurrences are fixed archived 4-step trajectories; isolated exchange grid is synthetic legal template patch (unit1 material) and not natural history; all interventions are labeled counterfactuals.',
            'Outputs may change role predicates/targets/writes of another independently formed rule; value replacement/blocking/restoration cannot be extrapolated to natural mechanism inheritance or autonomous reproduction.',
            'Old 60-cell firstfill target/base accepted/base output regression is local; full material/H differences reported; source authentication/full D04 not closed; old 68,488-step budget not reused.',
            'All prior MCL1/SWC/MUSC/RWEL/DRC assets, D R18 audit/fusion counterexample and negative evidence retained; no default expansion of windows/stock/preinstalled roles/material counts.',
        ],
        'native_calls': sorted(set(all_native)),
    }
    out['step_records_trajectory'] = step_records
    args.out.write_text(json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps({'summary': out['summary'], 'native_calls': out['native_calls']},
                     ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
