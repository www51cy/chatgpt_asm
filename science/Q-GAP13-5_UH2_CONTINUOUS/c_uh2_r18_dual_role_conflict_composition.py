#!/usr/bin/env python3
"""R18 zero-native Dual-Role Material-Conflict Composition (DRC) prototype.

Researcher-defined candidate meta-law on frozen legal U1-R/UH2 states:
  * A minimal rule word is a complete non-hole contiguous 4-cell material word
    at offsets b=0..88 in an allocated S=1 unit (frozen Rel.word requires four
    ternary cells; this is a new two-role composition structure, not RWEL's
    single old+1 mod3 self-increment).
  * For word w=(w0,w1,w2,w3), code=w0+3w1+9w2+27w3 (0..80):
      target material offset t=(b+2*code+13) mod 92.
      Role A: raw value vA=(w0+2*w1+1) mod 3.
      Role B: raw value vB=(2*w2+w3+2) mod 3; if vB==vA, vB=(vB+1) mod 3
              (explicit non-degenerate distinct-role condition).
    Both roles are separate immutable relations with identities
    (kind,u,b,w), read the exact word and target material, write only the
    shared target material value (A/B respectively), and skip when t is HOLE.
  * Joint execution through frozen _prepare_composition/_compose_ub1 invokes
    the frozen material-table composition on the conflicting raw values.
    Joint output is therefore table_word[index({vA,vB})], not host sum and not
    a fixture/known-target lookup. Single-role ablation yields vA or vB;
    no-role yields old target (in clean contexts); joint must differ from all.
No external side table, no control/lifecycle writes, strict World/HistoryWorld
legal states, explicit token/composition cost, native guard active. Fixed
archive fixtures and explicitly labeled isolated legal control states only;
no natural run or READY_TO_RUN.
"""
import argparse, collections, concurrent.futures, hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import c_uh2_mcl1_r9_core as C
import c_uh2_r12_musc1_prototype as R

R12_SHA = '33db28dca3ebf69453982ad2a522352380019ad92d093f6512fde6423cccdf8e'
CORE_SHA = '5a3d5124d8aec030f51e4e53f751b0809e22e0b51ee820a51228245073ab9e29'
D_R9_SHA = 'c321a72e9e20dc0430c60774efa93df7337a875ee3ecfc18c1def7c0f903664d'
FIXTURES = [692, 1294, 5448, 6392, 6599, 24402, 28309, 36592, 37016]
HORIZON = 4
st = C.st
_WORKER_BASE = None


def sha(b):
    return hashlib.sha256(b).hexdigest()


def _row_delta(a, b):
    return [[j, k, v, w] for j, (r, s) in enumerate(zip(a, b))
            for k, (v, w) in enumerate(zip(r, s)) if v != w]


def role_values(w):
    vA = (w[0] + 2 * w[1] + 1) % 3
    vB = (2 * w[2] + w[3] + 2) % 3
    if vB == vA:
        vB = (vB + 1) % 3
    return vA, vB


def build_tokens(X, H, mode='DRC', exclude=None):
    """Deterministic candidate relations from current pre_rel X (X/H only)."""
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
            code = w[0] + 3 * w[1] + 9 * w[2] + 27 * w[3]
            t = (b + 2 * code + 13) % 92
            vA, vB = role_values(w)
            roles = []
            if mode in ('DRC', 'DRC_A'):
                roles.append(('DRC_A', vA))
            if mode in ('DRC', 'DRC_B'):
                roles.append(('DRC_B', vB))
            if mat[t] == 3:
                for kind, val in roles:
                    details.append({'kind': 'DRC_SKIP_HOLE', 'role': kind, 'u': u,
                                    'b': b, 'word': w, 'code': code, 't': t,
                                    'val': val, 'old': 3})
                continue
            for kind, val in roles:
                ident = (u, b, w, kind)
                if ident in exclude:
                    details.append({'kind': 'DRC_EXCLUDED', 'role': kind, 'u': u,
                                    'b': b, 'word': w, 'code': code, 't': t,
                                    'val': val, 'old': mat[t]})
                    continue
                reads = {(u, st.M + b + i): mat[b + i] for i in range(4)}
                reads[(u, st.M + t)] = mat[t]
                writes = {(u, st.M + t): val}
                rel = R.make_rel(u, st.M + b, w, kind, reads, writes)
                tokens.append(rel)
                details.append({'kind': kind, 'role': kind, 'u': u, 'b': b,
                                'word': w, 'code': code, 't': t, 'val': val,
                                'old': mat[t]})
    tokens = tuple(sorted(tokens, key=lambda r: (r.actor, r.address, r.kind, r.word)))
    return tokens, details


def compose(X, H, t, base_rels, base_gets, base_cost, tokens, details):
    """Frozen material table composition with candidate relations offered."""
    offered = tuple(sorted(tuple(base_rels) + tuple(tokens),
                           key=lambda r: (r.actor, r.address, r.kind, r.word, r.reads, r.writes)))
    gets = dict(base_gets)
    for r in tokens:
        gets[r] = set(k for k, _ in r.reads)
    delta = {(j, k): (H[j][k], X[j][k])
             for j in range(st.C) for k in range(st.BORN + 1)
             if H[j][k] != X[j][k]}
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
    composition_cost = 0
    nonmat = nontern = ()
    if raw > st.GRANT:
        status = 'CREDIT_REJECT'
    else:
        (_, nonmat, nontern, invalid, rejected, part, pv, mat_conf,
         lookups, matcost) = C._prepare_composition(X, eligible)
        requested = raw + matcost + tcost
        if requested > st.GRANT:
            status = 'CREDIT_REJECT'
        else:
            rows2, att, commit, composed_a, composed_c, _, cwrites, _, status = C._compose_ub1(
                X, part, pv, mat_conf, tuple(lookups), t)
            charged = requested
            compare_charged = True
            comp_charged = matcost
            composition_cost = matcost
            if status == 'COMMIT':
                rows_out = rows2
                accepted = list(commit)
                cleared = frozenset(key for r in commit for key in eff[r] if key in delta)
            else:
                rows_out = X
    H_new, retained = C._latent_history(H, X, delta, cleared)
    tokset = set(tokens)
    acc_tok = [r for r in accepted if r in tokset]
    return {
        'rows_out': tuple(tuple(r) for r in rows_out),
        'history_out': tuple(tuple(r) for r in H_new),
        'accepted_obj': tuple(accepted),
        'token_relations': tokens,
        'accepted_token_obj': tuple(acc_tok),
        'token_details': details,
        'gets': gets,
        'status': status,
        'requested_cost': requested,
        'charged_cost': charged,
        'compare_charged': compare_charged,
        'composition_cost_charged': comp_charged,
        'composition_cost_requested': composition_cost,
        'token_cost': tcost,
        'raw_total': raw,
        'X': X,
        'cleared': cleared,
        'retained': retained,
        'base_relations': base_rels,
        'material_changed': [[j, k, v, w] for j, k, v, w in C.diff(X, rows_out)
                             if st.M <= k < st.BORN],
        'nonmat_conflict': tuple(nonmat),
        'nonternary_conflict': tuple(nontern),
        'eligible_count': len(eligible),
    }


def model_step(state, mode='DRC', exclude=None):
    base, H, t, X, active, occ, base_rels, base_gets, base_cost, releases, gates = R._prelude(state)
    tokens, details = build_tokens(X, H, mode, exclude)
    res = compose(X, H, t, base_rels, base_gets, base_cost, tokens, details)
    nw = st.World(base.profile, res['rows_out'], t + 1, base.tape,
                  base.cursor + 1, st.GRANT - res['charged_cost'])
    nhw = st.HistoryWorld(nw, res['history_out'])
    return C.state_dict(nw, nhw), res, (base, H, t, X, active, occ,
                                        base_rels, base_gets, base_cost)


def candidate_start(fx, sb, archive):
    e = C.load_event(fx, archive)
    if sb == 'F':
        return C.state_from_event_post(e)
    return C.candidate_post_state_from_event(e)[0]


def start_for_event(event, archive):
    cur = candidate_start(event['fixture'], event['branch'], archive)
    for _ in range(1, event['k']):
        cur, _, _ = model_step(cur)
    return cur


def clean_events_in_res(res):
    """Clean two-role same-word material-table conflict witnesses."""
    det = [d for d in res['token_details'] if d['kind'] in ('DRC_A', 'DRC_B')]
    byword = collections.defaultdict(dict)
    for d in det:
        byword[(d['u'], d['b'], d['word'], d['t'])][d['kind']] = d
    accids = {(r.actor, r.address, r.word, r.kind) for r in res['accepted_token_obj']}
    out = []
    for key, d in sorted(byword.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2], kv[0][3])):
        if len(d) != 2:
            continue
        u, b, w, t = key
        a_acc = (u, st.M + b, w, 'DRC_A') in accids
        b_acc = (u, st.M + b, w, 'DRC_B') in accids
        if not (a_acc and b_acc):
            continue
        tgt = (u, st.M + t)
        wr = [(r.kind, int(v)) for r in res['accepted_obj']
              for kk, v in r.writes if tuple(kk) == tgt]
        raw_a, raw_b = d['DRC_A']['val'], d['DRC_B']['val']
        old = int(res['X'][u][st.M + t])
        joint = int(res['rows_out'][u][st.M + t])
        clean = (len(wr) == 2 and {k for k, _ in wr} == {'DRC_A', 'DRC_B'}
                 and raw_a != raw_b and joint != raw_a and joint != raw_b and joint != old)
        if clean:
            out.append({
                'u': u, 'b': b, 'word': list(w), 't': t,
                'vA': raw_a, 'vB': raw_b, 'old': old, 'joint': joint,
                'target_key': [u, st.M + t],
            })
    return out


def clean_adjacent_status(res):
    """Count non-clean two-role accepted same-word groups and reasons."""
    det = [d for d in res['token_details'] if d['kind'] in ('DRC_A', 'DRC_B')]
    byword = collections.defaultdict(dict)
    for d in det:
        byword[(d['u'], d['b'], d['word'], d['t'])][d['kind']] = d
    accids = {(r.actor, r.address, r.word, r.kind) for r in res['accepted_token_obj']}
    c = collections.Counter()
    for key, d in byword.items():
        if len(d) != 2:
            continue
        u, b, w, t = key
        if not ((u, st.M + b, w, 'DRC_A') in accids and
                (u, st.M + b, w, 'DRC_B') in accids):
            continue
        c['both_roles_accepted'] += 1
        tgt = (u, st.M + t)
        wr = [r for r in res['accepted_obj']
              for kk, v in r.writes if tuple(kk) == tgt]
        if len(wr) != 2 or {r.kind for r in wr} != {'DRC_A', 'DRC_B'}:
            c['other_writers_or_rejected'] += 1
            continue
        raw_a, raw_b = d['DRC_A']['val'], d['DRC_B']['val']
        old = int(res['X'][u][st.M + t])
        joint = int(res['rows_out'][u][st.M + t])
        if raw_a == raw_b:
            c['raw_equal'] += 1
        if joint == raw_a:
            c['joint_equals_A'] += 1
        if joint == raw_b:
            c['joint_equals_B'] += 1
        if joint == old:
            c['joint_equals_old'] += 1
        if not (joint != raw_a and joint != raw_b and joint != old):
            c['not_clean'] += 1
        else:
            c['clean'] += 1
    return c


# ---------------- multiprocessing workers ----------------
def init_worker():
    global _WORKER_BASE
    C.install_guard()
    e = C.load_event(5448)
    _WORKER_BASE, _, _ = C.candidate_post_state_from_event(e)


def worker_archive():
    e = C.load_event(5448)
    return C.ARCHIVE_DEFAULT if False else str(C.ARCHIVE_DEFAULT)


def isolated_state(word, off, pat, delta_pos=0):
    """Patch unit 1 material of the fixed archived 5448 C template state."""
    w = tuple(int(x) for x in word)
    rows = [list(r) for r in _WORKER_BASE['rows']]
    hist = [list(r) for r in _WORKER_BASE['history']]
    for i in range(92):
        rows[1][st.M + i] = 3
        hist[1][st.M + i] = 3
    code = w[0] + 3 * w[1] + 9 * w[2] + 27 * w[3]
    t = (off + 2 * code + 13) % 92
    base4 = (t // 4) * 4
    for i, v in enumerate(w):
        rows[1][st.M + off + i] = v
        hist[1][st.M + off + i] = v
    for i, v in enumerate(pat):
        rows[1][st.M + base4 + i] = v
        hist[1][st.M + base4 + i] = v
    hist[1][st.M + off + delta_pos] = (w[delta_pos] + 1) % 3
    s = dict(_WORKER_BASE, rows=tuple(tuple(r) for r in rows),
             history=tuple(tuple(r) for r in hist))
    if not C.is_legal_state(s):
        raise RuntimeError('isolated control illegal')
    return s, t, base4


def task_branch(args):
    fx, sb, archive = args
    cur = candidate_start(fx, sb, archive)
    total = collections.Counter()
    events = []
    step_records = []
    for k in range(1, HORIZON + 1):
        ns, res, _ = model_step(cur)
        detail = res['token_details']
        roles = [d for d in detail if d['kind'] in ('DRC_A', 'DRC_B')]
        skipped = [d for d in detail if d['kind'] == 'DRC_SKIP_HOLE']
        adjs = clean_adjacent_status(res)
        cle = clean_events_in_res(res)
        total['steps'] += 1
        total['commit'] += int(res['status'] == 'COMMIT')
        total['qreject'] += int(res['status'] == 'Q_REJECT')
        total['credit_reject'] += int(res['status'] == 'CREDIT_REJECT')
        total['tokens_generated'] += len(roles)
        total['tokens_accepted'] += len(res['accepted_token_obj'])
        total['role_A_generated'] += sum(1 for d in roles if d['kind'] == 'DRC_A')
        total['role_B_generated'] += sum(1 for d in roles if d['kind'] == 'DRC_B')
        total['hole_skipped'] += len(skipped)
        total['material_changed_keys'] += len(res['material_changed'])
        total['nonmat_conflicts'] += len(res['nonmat_conflict'])
        total['nonternary_conflicts'] += len(res['nonternary_conflict'])
        total['clean_composite_events'] += len(cle)
        for kk, vv in adjs.items():
            total['adj_' + kk] += vv
        total['accepted_base_material_writer_relations'] += sum(1 for r in res['accepted_obj']
                                                      if r.kind not in ('DRC_A', 'DRC_B')
                                                      and any(st.M <= kk[1] < st.BORN
                                                              for kk, _ in r.writes))
        step_records.append({
            'fixture': fx, 'branch': sb, 'step': fx + k,
            'status': res['status'],
            'requested_cost': res['requested_cost'],
            'charged_cost': res['charged_cost'],
            'eligible_relations': res['eligible_count'],
            'tokens_generated': len(roles),
            'tokens_accepted': len(res['accepted_token_obj']),
            'material_changed': len(res['material_changed']),
            'clean_composites': len(cle),
            'legal_next_state': C.is_legal_state(ns),
        })
        for ev in cle:
            ev2 = dict(ev)
            ev2.update({'fixture': fx, 'branch': sb, 'k': k, 'step': fx + k})
            ev2['_prestate'] = cur
            events.append(ev2)
        cur = ns
    return {'fixture': fx, 'branch': sb, 'summary': dict(total),
            'events': events, 'step_records': step_records,
            'native_calls': tuple(C.NATIVE_GUARD)}


def task_fixture_ablation(event_desc):
    """Use event prestate payload for exact full-vs-single-role comparison."""
    pre = event_desc['_prestate']
    u, b, w, t = event_desc['u'], event_desc['b'], tuple(event_desc['word']), event_desc['t']
    exA = (u, b, w, 'DRC_A')
    exB = (u, b, w, 'DRC_B')
    outs = {}
    for lab, mode, ex in [('joint', 'DRC', None),
                          ('A_only', 'DRC', {exB}),
                          ('B_only', 'DRC', {exA}),
                          ('none', 'frozen', None)]:
        ns, res, _ = model_step(pre, mode, ex)
        outs[lab] = {
            'target_value': int(res['rows_out'][u][st.M + t]),
            'status': res['status'], 'legal_state': C.is_legal_state(ns),
            'accepted_tokens': len(res['accepted_token_obj']),
        }
    old = outs['none']['target_value']
    return {'fixture': event_desc['fixture'], 'branch': event_desc['branch'],
            'k': event_desc['k'], 'u': u, 'b': b, 'word': list(w), 't': t,
            'vA': event_desc['vA'], 'vB': event_desc['vB'], 'old': event_desc['old'],
            'joint_expected': event_desc['joint'], 'outs': outs,
            'joint_differs_all': outs['joint']['target_value'] not in (
                outs['A_only']['target_value'], outs['B_only']['target_value'], old),
            'A_equals_vA': outs['A_only']['target_value'] == event_desc['vA'],
            'B_equals_vB': outs['B_only']['target_value'] == event_desc['vB'],
            'joint_equals_baseline': outs['joint']['target_value'] == event_desc['joint'],
            'all_states_legal': all(v['legal_state'] for v in outs.values()),
            'native_calls': tuple(C.NATIVE_GUARD)}


def task_iso_word(args):
    code, pat = args
    w = []
    c = code
    for _ in range(4):
        w.append(c % 3)
        c //= 3
    w = tuple(w)
    off = 16
    t = (off + 2 * code + 13) % 92
    base4 = (t // 4) * 4
    if base4 == off:
        return {'code': code, 'pat': list(pat), 'skip': 'overlap'}
    try:
        s, tcalc, base4calc = isolated_state(w, off, pat)
    except RuntimeError as exc:
        return {'code': code, 'pat': list(pat), 'skip': str(exc)}
    ns, res, _ = model_step(s)
    det = [d for d in res['token_details']
           if d['kind'] in ('DRC_A', 'DRC_B') and d['u'] == 1 and d['b'] == off]
    if len(det) != 2:
        return {'code': code, 'pat': list(pat), 'skip': 'tokens', 'details': det}
    ds = {d['kind']: d for d in det}
    acc = {(r.actor, r.address, r.word, r.kind) for r in res['accepted_token_obj']}
    both = ((1, st.M + off, w, 'DRC_A') in acc and
            (1, st.M + off, w, 'DRC_B') in acc)
    tgt = (1, st.M + t)
    wr = [r for r in res['accepted_obj'] for kk, v in r.writes if tuple(kk) == tgt]
    old = int(res['X'][1][st.M + t])
    joint = int(res['rows_out'][1][st.M + t])
    vA, vB = ds['DRC_A']['val'], ds['DRC_B']['val']
    clean = (both and len(wr) == 2 and {r.kind for r in wr} == {'DRC_A', 'DRC_B'}
             and vA != vB and joint != vA and joint != vB and joint != old)
    return {'code': code, 'word': list(w), 'pat': list(pat), 'off': off,
            't': t, 'vA': vA, 'vB': vB, 'old': old, 'joint': joint,
            'both_accepted': both, 'writers': len(wr), 'status': res['status'],
            'legal_state': C.is_legal_state(ns), 'clean': clean,
            'native_calls': tuple(C.NATIVE_GUARD)}


def task_iso_ablation(args):
    code, pat = args
    w = []
    c = code
    for _ in range(4):
        w.append(c % 3)
        c //= 3
    w = tuple(w)
    off = 16
    s, t, _ = isolated_state(w, off, pat)
    exA = (1, off, w, 'DRC_A')
    exB = (1, off, w, 'DRC_B')
    outs = {}
    for lab, mode, ex in [('joint', 'DRC', None),
                          ('A_only', 'DRC', {exB}),
                          ('B_only', 'DRC', {exA}),
                          ('none', 'frozen', None)]:
        ns, res, _ = model_step(s, mode, ex)
        outs[lab] = {'target_value': int(res['rows_out'][1][st.M + t]),
                     'status': res['status'], 'legal_state': C.is_legal_state(ns)}
    return {'code': code, 'word': list(w), 'pat': list(pat), 't': t,
            'outs': outs,
            'joint_differs_all': outs['joint']['target_value'] not in (
                outs['A_only']['target_value'], outs['B_only']['target_value'],
                outs['none']['target_value']),
            'all_states_legal': all(v['legal_state'] for v in outs.values()),
            'native_calls': tuple(C.NATIVE_GUARD)}


def task_fixture_target_perturb(event_desc):
    pre = event_desc['_prestate']
    u, b, w, t = event_desc['u'], event_desc['b'], tuple(event_desc['word']), event_desc['t']
    J = event_desc['joint']
    old = int(pre['rows'][u][st.M + t])
    inside = b <= t <= b + 3
    recs = []
    for nv in range(3):
        if nv == old:
            continue
        if inside:
            recs.append({'new_old': nv, 'skipped': 'target_inside_word'})
            continue
        rows = [list(r) for r in pre['rows']]
        rows[u][st.M + t] = nv
        s2 = dict(pre, rows=tuple(tuple(r) for r in rows))
        legal_in = C.is_legal_state(s2)
        if not legal_in:
            recs.append({'new_old': nv, 'legal_input': False})
            continue
        ns, res, _ = model_step(s2)
        js = clean_events_in_res(res)
        same = next((x for x in js if x['u'] == u and x['b'] == b and
                     tuple(x['word']) == w and x['t'] == t), None)
        recs.append({
            'new_old': nv, 'legal_input': True, 'legal_output': C.is_legal_state(ns),
            'target_value': int(res['rows_out'][u][st.M + t]),
            'retained_J': int(res['rows_out'][u][st.M + t]) == J,
            'same_word_clean_composite': same is not None,
            'joint_if_clean': same['joint'] if same else None,
            'status': res['status'],
        })
    return {'fixture': event_desc['fixture'], 'branch': event_desc['branch'],
            'k': event_desc['k'], 'u': u, 'b': b, 'word': list(w), 't': t,
            'old': old, 'J': J, 'target_inside_word': inside, 'tests': recs,
            'native_calls': tuple(C.NATIVE_GUARD)}


def task_fixture_history_controls(event_desc):
    pre = event_desc['_prestate']
    u, b, w, t = event_desc['u'], event_desc['b'], tuple(event_desc['word']), event_desc['t']
    J = event_desc['joint']
    # H erased (H := X), same X; matched history-only perturbation.
    s_erased = dict(pre, history=pre['rows'])
    legal_erased = C.is_legal_state(s_erased)
    erec = {'legal_input': legal_erased}
    if legal_erased:
        ns, res, _ = model_step(s_erased)
        erec.update({
            'legal_output': C.is_legal_state(ns),
            'target_value': int(res['rows_out'][u][st.M + t]),
            'retains_J': int(res['rows_out'][u][st.M + t]) == J,
            'tokens_generated': len(res['token_relations']),
            'tokens_accepted': len(res['accepted_token_obj']),
            'status': res['status'],
        })
    # H moved at one word cell to another value != X and != original H, delta kept.
    old_h = int(pre['history'][u][st.M + b])
    xval = int(pre['rows'][u][st.M + b])
    choices = [v for v in range(3) if v != xval and v != old_h]
    hrec = {'choices': choices}
    if choices:
        hist = [list(r) for r in pre['history']]
        hist[u][st.M + b] = choices[0]
        s2 = dict(pre, history=tuple(tuple(r) for r in hist))
        lh = C.is_legal_state(s2)
        hrec['legal_input'] = lh
        if lh:
            ns, res, _ = model_step(s2)
            hrec.update({
                'changed_history_value': choices[0],
                'legal_output': C.is_legal_state(ns),
                'target_value': int(res['rows_out'][u][st.M + t]),
                'retains_J': int(res['rows_out'][u][st.M + t]) == J,
                'status': res['status'],
            })
    return {'fixture': event_desc['fixture'], 'branch': event_desc['branch'],
            'k': event_desc['k'], 'u': u, 'b': b, 't': t, 'J': J,
            'history_erased': erec, 'history_moved_delta_kept': hrec,
            'native_calls': tuple(C.NATIVE_GUARD)}


def task_fixture_word_perturb(event_desc):
    pre = event_desc['_prestate']
    u, b, w, t = event_desc['u'], event_desc['b'], tuple(event_desc['word']), event_desc['t']
    J = event_desc['joint']
    # Baseline clean composite set before any perturbation.
    def _clean_key(x):
        return (x['u'], x['b'], tuple(x['word']), x['t'], x['joint'], x['old'],
                x['vA'], x['vB'])
    _, base_res, _ = model_step(pre)
    baseline_clean_keys = {_clean_key(x) for x in clean_events_in_res(base_res)}
    recs = []
    for pos in range(4):
        for nv in range(3):
            if nv == w[pos]:
                continue
            nw = list(w)
            nw[pos] = nv
            nw = tuple(nw)
            rows = [list(r) for r in pre['rows']]
            rows[u][st.M + b + pos] = nw[pos]
            s2 = dict(pre, rows=tuple(tuple(r) for r in rows))
            if not C.is_legal_state(s2):
                recs.append({'pos': pos, 'new_word': list(nw), 'legal_input': False})
                continue
            ns, res, _ = model_step(s2)
            cleans = clean_events_in_res(res)
            same = next((x for x in cleans if x['u'] == u and x['b'] == b and
                         tuple(x['word']) == nw), None)
            novel = [x for x in cleans if _clean_key(x) not in baseline_clean_keys]
            rec = {
                'pos': pos, 'new_value': nv, 'new_word': list(nw),
                'version_changed': nw != w,
                'legal_input': True, 'legal_output': C.is_legal_state(ns),
                'status': res['status'],
                'clean_composites': cleans,
                'novel_clean_composites': novel,
                'new_clean_composites_total': len(cleans),
                'novel_clean_composites_total': len(novel),
                'same_offset_word_clean': same is not None,
                'new_target': same['t'] if same else None,
                'new_joint': same['joint'] if same else None,
                'new_vA': same['vA'] if same else None,
                'new_vB': same['vB'] if same else None,
                'changed_output_from_baseline': bool(same and (same['joint'] != J or same['t'] != t)),
            }
            recs.append(rec)
    return {'fixture': event_desc['fixture'], 'branch': event_desc['branch'],
            'k': event_desc['k'], 'u': u, 'b': b, 'word': list(w), 't': t,
            'J': J, 'tests': recs, 'native_calls': tuple(C.NATIVE_GUARD)}


def task_fixture_xh_rescue(event_desc):
    pre = event_desc['_prestate']
    u, b, w, t = event_desc['u'], event_desc['b'], tuple(event_desc['word']), event_desc['t']
    J = event_desc['joint']
    # Baseline poststate B.
    postB, resB, _ = model_step(pre)
    # Matched material perturbation: word first cell -> hole 3; candidate word gone.
    rows = [list(r) for r in pre['rows']]
    old_cell = int(rows[u][st.M + b])
    rows[u][st.M + b] = 3
    sD = dict(pre, rows=tuple(tuple(r) for r in rows))
    legal_D = C.is_legal_state(sD)
    if not legal_D:
        return {'fixture': event_desc['fixture'], 'branch': event_desc['branch'],
                'k': event_desc['k'], 'legal_perturbed_input': False}
    postD, resD, _ = model_step(sD)
    # Surface differences and next-step matched rescue.
    variants = {
        'B': postB,
        'D': postD,
        'X_only': dict(postD, rows=postB['rows']),
        'H_only': dict(postD, history=postB['history']),
        'XH': postB,
    }
    outcomes = {}
    for lab, stt in variants.items():
        legal = C.is_legal_state(stt)
        if not legal:
            outcomes[lab] = {'legal_input': False}
            continue
        ns, res, _ = model_step(stt)
        cleans = clean_events_in_res(res)
        same = next((x for x in cleans if x['u'] == u and x['b'] == b and
                     x['t'] == t), None)
        outcomes[lab] = {
            'legal_input': True, 'legal_output': C.is_legal_state(ns),
            'target_value_at_t': int(res['rows_out'][u][st.M + t]),
            'equals_J': int(res['rows_out'][u][st.M + t]) == J,
            'clean_composites_total': len(cleans),
            'same_rule_context_clean': [x for x in cleans if x['u'] == u and x['b'] == b],
            'status': res['status'],
        }
    return {
        'fixture': event_desc['fixture'], 'branch': event_desc['branch'],
        'k': event_desc['k'], 'u': u, 'b': b, 'word': list(w), 't': t, 'J': J,
        'perturbation': {'cell': [u, b], 'old': old_cell, 'new': 3},
        'post_removed': {
            'D_target_t': int(resD['rows_out'][u][st.M + t]),
            'B_target_t': int(resB['rows_out'][u][st.M + t]),
            'rowdiff_fields': len(_row_delta(postB['rows'], postD['rows'])),
            'histdiff_fields': len(_row_delta(postB['history'], postD['history'])),
            'legal_D_output': C.is_legal_state(postD),
        },
        'next_step_rescue': outcomes,
        'native_calls': tuple(C.NATIVE_GUARD),
    }


def task_alias_control(args):
    label, off, w, pat, mode_desc = args
    w = tuple(w)
    s, t, base4 = isolated_state(w, off, pat)
    # Basic formula expectation.
    vA, vB = role_values(w)
    res_by_mode = {}
    exA = (1, off, w, 'DRC_A')
    exB = (1, off, w, 'DRC_B')
    for lab, mode, ex in [('joint', 'DRC', None),
                          ('A_only', 'DRC', {exB}),
                          ('B_only', 'DRC', {exA}),
                          ('none', 'frozen', None)]:
        ns, res, _ = model_step(s, mode, ex)
        res_by_mode[lab] = {
            'target_value': int(res['rows_out'][1][st.M + t]),
            'legal_state': C.is_legal_state(ns),
            'status': res['status'],
            'accepted_token_count': len(res['accepted_token_obj']),
        }
    return {
        'label': label, 'description': mode_desc,
        'word': list(w), 'offset': off, 'target': t, 'aligned_base': base4,
        'vA': vA, 'vB': vB, 'pat': list(pat),
        'identity': ['DRC', 1, off, list(w)],
        'outs': res_by_mode,
        'joint_differs_all': res_by_mode['joint']['target_value'] not in (
            res_by_mode['A_only']['target_value'],
            res_by_mode['B_only']['target_value'],
            res_by_mode['none']['target_value']),
        'native_calls': tuple(C.NATIVE_GUARD),
    }


def task_hole_control(pat):
    w = (0, 0, 0, 0)
    s, t, base4 = isolated_state(w, 0, pat)
    rows = [list(r) for r in s['rows']]
    rows[1][st.M + t] = 3
    s_hole = dict(s, rows=tuple(tuple(r) for r in rows))
    legal = C.is_legal_state(s_hole)
    if not legal:
        return {'legal_input': False, 'target': t}
    ns, res, _ = model_step(s_hole)
    return {'legal_input': True, 'legal_output': C.is_legal_state(ns),
            'target': t, 'tokens_generated': len(res['token_relations']),
            'token_details': [d for d in res['token_details']
                              if d['kind'].startswith('DRC')],
            'target_value': int(res['rows_out'][1][st.M + t]),
            'status': res['status'],
            'native_calls': tuple(C.NATIVE_GUARD)}


def firstfill_regression(d_r9, archive):
    out = {}
    ff = d_r9['historical_firstfill_local']
    for arm in ('frozen', 'DRC'):
        passed = 0
        failed = []
        tok_acc = 0
        for step, field, expected, _ in ff:
            e = C.load_event(step, archive)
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
            toks, det = build_tokens(X, H, arm)
            res = compose(X, H, t, base_rels, gets, base_cost, toks, det)
            val = int(res['rows_out'][1][int(field)])
            tok_acc += len(res['accepted_token_obj'])
            if val == int(expected):
                passed += 1
            else:
                failed.append([step, field, expected, val])
        out[arm] = {'passed': passed, 'total': len(ff), 'failed': failed[:5],
                    'accepted_token_relations': tok_acc}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--archive', type=Path, default=C.ARCHIVE_DEFAULT)
    ap.add_argument('--d-r9', type=Path, default=HERE / 'd_r9_increment_result.json')
    ap.add_argument('--workers', type=int, default=8)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    if sha((HERE / 'c_uh2_r12_musc1_prototype.py').read_bytes()) != R12_SHA:
        raise RuntimeError('R12 SHA mismatch')
    if sha((HERE / 'c_uh2_mcl1_r9_core.py').read_bytes()) != CORE_SHA:
        raise RuntimeError('core SHA mismatch')
    if sha(args.d_r9.read_bytes()) != D_R9_SHA:
        raise RuntimeError('D R9 SHA mismatch')
    D9 = json.loads(args.d_r9.read_bytes())
    C.install_guard()

    # 1) Baseline candidate trajectories for 18 fixed legal starts.
    branch_tasks = [(fx, sb, str(args.archive)) for fx in FIXTURES for sb in ('F', 'C')]
    all_native = []
    events = []
    branch_results = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers,
                                                initializer=init_worker) as ex:
        for r in ex.map(task_branch, branch_tasks, chunksize=1):
            branch_results.append(r)
            all_native.extend(r.get('native_calls', ()))
            events.extend(r['events'])
    # Keep prestates for worker tasks; omit them from eventual JSON state.
    fixture_events = []
    for e in sorted(events, key=lambda z: (z['fixture'], z['branch'], z['k'], z['b'])):
        ev = dict(e)
        fixture_events.append(ev)
    traj_summary = collections.Counter()
    step_records = []
    for r in branch_results:
        traj_summary.update(r['summary'])
        step_records.extend(r['step_records'])

    # 2) Fixture joint-vs-single ablations, target/history perturb, word perturb, XH rescue.
    event_payloads = []
    for e in fixture_events:
        # _prestate is already carried from baseline worker; it is a tuple state.
        event_payloads.append(e)
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers,
                                                initializer=init_worker) as ex:
        fix_ablate = list(ex.map(task_fixture_ablation, event_payloads, chunksize=1))
        fix_retain = list(ex.map(task_fixture_target_perturb, event_payloads, chunksize=1))
        fix_hist = list(ex.map(task_fixture_history_controls, event_payloads, chunksize=1))
        fix_word = list(ex.map(task_fixture_word_perturb, event_payloads, chunksize=1))
        fix_rescue = list(ex.map(task_fixture_xh_rescue, event_payloads, chunksize=1))
    for group in (fix_ablate, fix_retain, fix_hist, fix_word, fix_rescue):
        for r in group:
            all_native.extend(r.get('native_calls', ()))

    # 3) Isolated universal legal-state grid: all 81 ternary source words x
    #    three canonical complete aligned target-window patterns, fixed offset16.
    pats = [(0, 1, 2, 0), (2, 0, 1, 2), (1, 2, 0, 1)]
    iso_tasks = [(c, p) for p in pats for c in range(81)]
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers,
                                                initializer=init_worker) as ex:
        iso_results = list(ex.map(task_iso_word, iso_tasks, chunksize=4))
    iso_clean = [r for r in iso_results if r.get('clean')]
    iso_ablate_tasks = [(r['code'], tuple(r['pat'])) for r in iso_clean]
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers,
                                                initializer=init_worker) as ex:
        iso_ablate = list(ex.map(task_iso_ablation, iso_ablate_tasks, chunksize=2)) if iso_ablate_tasks else []
    for r in iso_results + iso_ablate:
        all_native.extend(r.get('native_calls', ()))
    iso_counts = collections.Counter()
    for r in iso_results:
        if 'skip' in r:
            iso_counts['skip:' + r['skip']] += 1
        else:
            iso_counts['tested'] += 1
            iso_counts['both_roles_accepted'] += int(r['both_accepted'])
            iso_counts['clean'] += int(r['clean'])
    iso_by_pat = {}
    for pat in pats:
        rs = [r for r in iso_results if tuple(r.get('pat', ())) == pat]
        iso_by_pat[str(list(pat))] = {
            'tested': sum(1 for r in rs if 'skip' not in r),
            'clean': sum(1 for r in rs if r.get('clean')),
            'clean_codes': [r['code'] for r in rs if r.get('clean')],
        }

    # 4) Explicit dynamic alias/substitution and failure controls.
    PAT = (1, 2, 0, 1)
    alias_specs = [
        ('alias_A_off0', 0, (0, 0, 0, 0), PAT,
         'exact functional alias identity: word code0 offset0 -> target13 (vA,vB)=(1,2)'),
        ('alias_B_off4', 4, (2, 2, 1, 1), PAT,
         'distinct word/offset alias -> same target13 (1,2)'),
        ('alias_C_off24', 24, (2, 2, 2, 2), PAT,
         'distinct word/offset alias -> same target13 (1,2)'),
        ('nonalias_value_change', 6, (1, 2, 1, 1), PAT,
         'same target13 replacement with (vA,vB)=(0,2): changes singles; joint may collide with single (failure condition)'),
        ('window_context_change', 0, (0, 0, 0, 0), (2, 0, 1, 2),
         'same word/raw pair but changed aligned table window at target base: context-dependent composite'),
    ]
    alias_tasks = [(lab, off, w, pat, desc) for lab, off, w, pat, desc in alias_specs]
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers,
                                                initializer=init_worker) as ex:
        alias_controls = list(ex.map(task_alias_control, alias_tasks, chunksize=1))
    for r in alias_controls:
        all_native.extend(r.get('native_calls', ()))
    with concurrent.futures.ProcessPoolExecutor(max_workers=1,
                                                initializer=init_worker) as ex:
        hole_ctrl = list(ex.map(task_hole_control, [PAT], chunksize=1))[0]

    # 5) 60-cell historical first-fill local regression (frozen vs DRC).
    reg = firstfill_regression(D9, args.archive)

    # 6) Aggregate summaries.
    fix_ablate_ok = sum(1 for r in fix_ablate if r['joint_differs_all']
                        and r['A_equals_vA'] and r['B_equals_vB']
                        and r['joint_equals_baseline'] and r['all_states_legal'])
    retain_tests = [t for r in fix_retain for t in r['tests']]
    retain_valid = [t for t in retain_tests if t.get('legal_input', False)]
    retain_ok = sum(1 for t in retain_valid if t.get('retained_J'))
    hist_erased = [r['history_erased'] for r in fix_hist if r['history_erased'].get('legal_input')]
    hist_moved = [r['history_moved_delta_kept'] for r in fix_hist
                  if r['history_moved_delta_kept'].get('legal_input')]
    word_tests = [t for r in fix_word for t in r['tests']]
    word_valid = [t for t in word_tests if t.get('legal_input')]
    rescue_recs = [r for r in fix_rescue if r.get('next_step_rescue')]
    summary = {
        'trajectory': dict(traj_summary),
        'fixture_clean_event_count': len(fix_ablate),
        'fixture_clean_events': [{k: v for k, v in e.items() if k != '_prestate'}
                                 for e in fixture_events],
        'fixture_ablation_ok': fix_ablate_ok,
        'fixture_ablation_total': len(fix_ablate),
        'target_material_retain_tests': len(retain_valid),
        'target_material_retained': retain_ok,
        'history_erased_legal': len(hist_erased),
        'history_erased_retains_J': sum(1 for x in hist_erased if x.get('retains_J')),
        'history_erased_tokens_accepted_sum': sum(x.get('tokens_accepted', 0)
                                                   for x in hist_erased),
        'history_moved_legal': len(hist_moved),
        'history_moved_retains_J': sum(1 for x in hist_moved if x.get('retains_J')),
        'word_perturb_tests': len(word_valid),
        'word_perturb_contexts_with_any_clean': sum(1 for t in word_valid
                                                    if t.get('new_clean_composites_total', 0) > 0),
        'word_perturb_clean_composite_total': sum(t.get('new_clean_composites_total', 0)
                                                  for t in word_valid),
        'word_perturb_novel_clean_composite_total': sum(t.get('novel_clean_composites_total', 0)
                                                        for t in word_valid),
        'word_perturb_contexts_with_novel': sum(1 for t in word_valid
                                                if t.get('novel_clean_composites_total', 0) > 0),
        'word_perturb_same_offset_clean': sum(1 for t in word_valid
                                              if t.get('same_offset_word_clean')),
        'word_perturb_changed_output': sum(1 for t in word_valid
                                           if t.get('changed_output_from_baseline')),
        'rescue_contexts': len(rescue_recs),
        'rescue_X_only_equals_B': sum(1 for r in rescue_recs
                                      if r['next_step_rescue'].get('X_only', {}).get('target_value_at_t')
                                      == r['next_step_rescue'].get('B', {}).get('target_value_at_t')),
        'rescue_H_only_equals_B': sum(1 for r in rescue_recs
                                      if r['next_step_rescue'].get('H_only', {}).get('target_value_at_t')
                                      == r['next_step_rescue'].get('B', {}).get('target_value_at_t')),
        'rescue_next_B_equals_J': sum(1 for r in rescue_recs
                                      if r['next_step_rescue'].get('B', {}).get('target_value_at_t') == r['J']),
        'rescue_next_X_only_equals_J': sum(1 for r in rescue_recs
                                           if r['next_step_rescue'].get('X_only', {}).get('target_value_at_t') == r['J']),
        'rescue_next_H_only_equals_J': sum(1 for r in rescue_recs
                                           if r['next_step_rescue'].get('H_only', {}).get('target_value_at_t') == r['J']),
        'rescue_X_only_clean_contexts': sum(1 for r in rescue_recs
                                            if r['next_step_rescue'].get('X_only', {}).get('same_rule_context_clean')),
        'rescue_H_only_clean_contexts': sum(1 for r in rescue_recs
                                            if r['next_step_rescue'].get('H_only', {}).get('same_rule_context_clean')),
        'iso_grid': dict(iso_counts),
        'iso_grid_by_pattern': iso_by_pat,
        'iso_ablation_total': len(iso_ablate),
        'iso_ablation_ok': sum(1 for r in iso_ablate if r['joint_differs_all']
                               and r['all_states_legal']),
        'alias_controls_clean': sum(1 for r in alias_controls if r['joint_differs_all']),
        'regression': reg,
        'all_step_commits': traj_summary.get('commit', 0) == traj_summary.get('steps', 0),
        'max_requested_cost': max((r['requested_cost'] for r in step_records), default=None),
        'max_charged_cost': max((r['charged_cost'] for r in step_records), default=None),
        'min_charged_cost': min((r['charged_cost'] for r in step_records), default=None),
        'grant': int(st.GRANT),
    }
    out = {
        'schema': 'C_UH2_R18_DUAL_ROLE_CONFLICT_COMPOSITION_V1',
        'role': 'B/C R18 zero-native candidate structure prototype; pending independent D audit and A adjudication',
        'status': 'R18_ZERO_NATIVE_SUBMITTED_FOR_INDEPENDENT_D_AUDIT',
        'inputs': {
            'r12_script_sha256': R12_SHA,
            'core_script_sha256': CORE_SHA,
            'd_r9_result_sha256': D_R9_SHA,
            'core_script': 'science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_mcl1_r9_core.py',
            'r12_script': 'science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r12_musc1_prototype.py',
            'd_r9_result': 'science/Q-GAP13-5_UH2_CONTINUOUS/d_r9_increment_result.json',
            'input_commit': '9db2f89fd2ee1112e712e8d1d1a8ea71154ae95e',
        },
        'candidate_contract': {
            'name': 'DRC (Dual-Role Material-Conflict Composition)',
            'unit': 'complete non-hole contiguous 4-cell material word in allocated S=1 unit, offset b=0..88 (required by frozen Rel.word length4); dual-role composition structure differs from RWEL single-role old+1 mod3 address/self-rewrite',
            'formulas': {
                'code': 'w0+3*w1+9*w2+27*w3 (0..80)',
                'target_offset': 't=(b+2*code+13) mod 92',
                'role_A_DRC_A': 'vA=(w0+2*w1+1) mod 3',
                'role_B_DRC_B': 'vB=(2*w2+w3+2) mod 3; if vB==vA then vB=(vB+1) mod 3 (non-degenerate distinct-role condition)',
                'write': 'each role writes only {(u,M+t): raw value}; skips both roles when mat[t]==HOLE(3)',
                'joint': 'frozen material-table conflict composition on {vA,vB}; joint=table_word[TABLE_INDEX[sorted({vA,vB})]]; no host arithmetic over writing',
            },
            'reads': 'exact word cells + current target material old value',
            'no_side_table': True,
            'no_control_lifecycle_writes': True,
            'token_cost': 'R.token_cost(tokens), explicit per accepted/offered composition cost; no reduction',
        },
        'summary': summary,
        'fixture_joint_ablation_records': fix_ablate,
        'fixture_target_material_perturb_records': fix_retain,
        'fixture_history_perturb_records': fix_hist,
        'fixture_word_perturb_records': fix_word,
        'fixture_xh_rescue_records': fix_rescue,
        'isolated_grid_summary': {
            'fixed_template': 'archived fixture 5448 C candidate post-state with unit1 material patched; all other state fields held fixed; not natural history',
            'source_offset': 16,
            'patterns': [list(p) for p in pats],
            'counts': dict(iso_counts),
            'by_pattern': iso_by_pat,
            'overlap_skips': [r for r in iso_results if r.get('skip')],
            'clean_records': iso_clean,
            'clean_ablation_ok': summary['iso_ablation_ok'],
            'clean_ablation_total': len(iso_ablate),
        },
        'alias_and_failure_controls': {
            'controls': alias_controls,
            'target_hole_skip_control': hole_ctrl,
        },
        'regression_60_historical_firstfill': reg,
        'step_records': step_records,
        'boundary': [
            'Zero-native fixed legal prototype only; researcher-fixed meta-law formula DRC, not natural evolution or historical rule discovery; no READY_TO_RUN and no natural run authorization.',
            'Archived fixture clean events are limited to fixed 4-step horizon, 18 starts and two fixtures (36592/37016); isolated grid is labeled synthetic legal control derived by material patching archived 5448 C template, all 81 ternary source words x 3 canonical aligned target windows.',
            'Composite output uses frozen material table lookup; joint differs from single roles only in reported clean contexts; other accepted conflicts record negative/equal/old cases in trajectory counters. Role B tie-break is explicit candidate definition, not inferred history.',
            'Target perturb retention / word perturb recombination / XH rescue are fixed legal counterfactual interventions, not natural trajectories; restored material fields can co-vary with history and eligibility.',
            'Stage 9/10 not passed; D04/source authentication and full work-envelope closure remain post-selection obligations; original 68,488-step budget not reused.',
            'All prior MCL1/SWC/MUSC/RWEL assets and negative evidence retained; no default tuning/window expansion/control-token/natural route is authorized.',
        ],
        'native_calls': sorted(set(all_native)),
    }
    args.out.write_text(json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps({'summary': {k: v for k, v in summary.items()
                                  if k not in ('fixture_clean_events',)},
                      'regression': reg,
                      'native_calls': out['native_calls']},
                     ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
