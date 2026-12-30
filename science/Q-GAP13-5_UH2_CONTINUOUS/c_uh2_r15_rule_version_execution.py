#!/usr/bin/env python3
"""R15 zero-native newly-formed rule-version execution prototype (RWEL).

Researcher-defined candidate meta-law on frozen legal UH2 states:
  * Every complete non-hole 4-cell material word at contiguous offsets 0..88
    in an allocated S=1 unit is a rule version R=(unit, offset, word).
  * For each rule version, let code=w0+3w1+9w2+27w3 (0..80):
      RWEL_ALL target offset = (b+code) mod 92
      RWEL_OWN target offset = b + (code mod 4)  (inside own word)
    If target cell is a HOLE (3), rule does nothing (no hole filling).
    Otherwise rule reads the word and old target cell and writes target
    material cell = (old+1) mod 3. No status/lifecycle/control/cross-unit
    writes. Kind RWEL_RULE, actor=unit, address=M+b, reads exact X values.
  * New rule version = (unit, offset, word) not present in the start state's
    complete-word set. The RWEL token itself is the relation that executes;
    it is not an existing rule merely reading changed material.
No external persistent token side table: rules are deterministic functions
of current material X/H; full state remains frozen Q; strict World/HistoryWorld
validation; frozen material table/history; explicit token cost.
Zero-native fixed fixtures only; no natural run or admission.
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
ARMS = ('frozen', 'RWEL_ALL', 'RWEL_OWN')
HORIZON = 4
st = C.st


def sha(b):
    return hashlib.sha256(b).hexdigest()


def complete_words(rows):
    out = {}
    for u in range(st.C):
        if rows[u][st.S] != 1:
            continue
        mat = [int(rows[u][st.M + b]) for b in range(92)]
        for b in range(0, 89):
            w = tuple(mat[b:b + 4])
            if 3 not in w:
                out[(u, b, w)] = b + 3
    return out


def build_tokens_r15(X, H, arm):
    if arm == 'frozen':
        return (), []
    if arm not in ('RWEL_ALL', 'RWEL_OWN'):
        raise ValueError('arm')
    tokens = []
    details = []
    for u in range(st.C):
        row = X[u]
        if row[st.S] != 1:
            continue
        mat = [int(row[st.M + b]) for b in range(92)]
        for b in range(0, 89):
            word = tuple(mat[b:b + 4])
            if 3 in word:
                continue
            code = word[0] + 3 * word[1] + 9 * word[2] + 27 * word[3]
            if arm == 'RWEL_ALL':
                ti = (b + code) % 92
            else:
                ti = b + (code % 4)
            if mat[ti] == 3:
                details.append({'kind': 'RWEL_SKIPPED_HOLE', 'unit': u, 'word_start': b,
                                'word': list(word), 'target': ti})
                continue
            old = mat[ti]
            new = (old + 1) % 3
            reads = {(u, st.M + b + i): mat[b + i] for i in range(4)}
            reads[(u, st.M + ti)] = old
            writes = {(u, st.M + ti): new}
            rel = R.make_rel(u, st.M + b, word, 'RWEL_RULE', reads, writes)
            tokens.append(rel)
            details.append({'kind': 'RWEL_RULE', 'unit': u, 'word_start': b,
                            'word': list(word), 'code': code,
                            'target': ti, 'old': old, 'new': new})
    tokens = tuple(sorted(tokens, key=lambda r: (r.actor, r.address, r.word, r.reads, r.writes)))
    return tokens, details


def compose_r15(X, H, t, base_rels, base_gets, base_cost, arm):
    tokens, details = build_tokens_r15(X, H, arm)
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
    return {
        'rows_out': tuple(tuple(r) for r in rows_out),
        'history_out': tuple(tuple(r) for r in H_new),
        'accepted_obj': tuple(accepted), 'token_relations': tokens,
        'accepted_token_obj': tuple(acc_tok), 'token_details': details,
        'gets': gets, 'status': status, 'requested_cost': requested,
        'charged_cost': charged, 'compare_charged': compare_charged,
        'composition_cost_charged': comp_charged, 'token_cost': tcost,
        'raw_total': raw, 'X': X, 'cleared': cleared, 'retained': retained,
        'base_relations': base_rels,
        'material_changed': [[j, k, v, w] for j, k, v, w in C.diff(X, rows_out) if st.M <= k < st.BORN],
    }


def model_step_r15(state, arm):
    base, H, t, X, active, occ, base_rels, base_gets, base_cost, releases, gates = R._prelude(state)
    res = compose_r15(X, H, t, base_rels, base_gets, base_cost, arm)
    nw = st.World(base.profile, res['rows_out'], t + 1, base.tape, base.cursor + 1,
                  st.GRANT - res['charged_cost'])
    nhw = st.HistoryWorld(nw, res['history_out'])
    return C.state_dict(nw, nhw), res, (base, H, t, X, active, occ, base_rels, base_gets, base_cost)


def firstfill_regression(event_loader, d_r9):
    out = {}
    ff = d_r9['historical_firstfill_local']
    for arm in ARMS:
        passed = 0
        failed = []
        tok_acc = 0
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
            res = compose_r15(X, H, t, base_rels, gets, base_cost, arm)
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
    version_events = []
    witnesses = []
    per_start = []
    for fx, sb, start in starts:
        cur = {arm: start for arm in ARMS}
        start_words = {arm: set((u, b, w) for (u, b, w) in complete_words(start['rows'])) for arm in ARMS}
        seen_versions = {arm: {} for arm in ARMS}
        seq = []
        for step in range(1, HORIZON + 1):
            for arm in ARMS:
                prev = cur[arm]
                ns, info, pre = model_step_r15(prev, arm)
                X = info['X']
                Y = info['rows_out']
                before_words = complete_words(X)
                after_words = complete_words(Y)
                # only versions visible in S1 (complete_words already S1)
                new_versions = sorted(set(after_words) - set(before_words), key=lambda x: (x[0], x[1], x[2]))
                lost_versions = sorted(set(before_words) - set(after_words), key=lambda x: (x[0], x[1], x[2]))
                changed_versions = sorted((k for k in before_words if k in after_words and before_words[k] != after_words[k]),
                                          key=lambda x: (x[0], x[1], x[2]))
                start_set = start_words[arm]
                acc_token_words = []
                for r in info['accepted_token_obj']:
                    ident = (r.actor, r.address - st.M, tuple(r.word))
                    is_new_vs_start = ident not in start_set
                    first_seen = seen_versions[arm].get(ident)
                    accepted_new = is_new_vs_start and first_seen is not None and first_seen < fx + step
                    acc_token_words.append({'identity': [r.actor, r.address - st.M, list(r.word)],
                                            'kind': r.kind, 'writes': [[list(k), v] for k, v in r.writes],
                                            'new_vs_start': is_new_vs_start,
                                            'first_seen_step': first_seen,
                                            'created_before_this_step': bool(is_new_vs_start and first_seen is not None and first_seen < fx + step)})
                    if is_new_vs_start:
                        summary[arm]['accepted_token_new_vs_start'] += 1
                    if accepted_new:
                        summary[arm]['accepted_token_new_version_created_before'] += 1
                for ident in new_versions:
                    if ident not in seen_versions[arm]:
                        seen_versions[arm][ident] = fx + step
                for ident in after_words:
                    if ident not in seen_versions[arm]:
                        seen_versions[arm][ident] = fx + step
                summary[arm].update({
                    'steps': 1, 'commit': int(info['status'] == 'COMMIT'),
                    'qreject': int(info['status'] == 'Q_REJECT'),
                    'tokens_generated': len(info['token_relations']),
                    'tokens_accepted': len(info['accepted_token_obj']),
                    'material_changed_keys': len(info['material_changed']),
                    'filled_cells': sum(1 for j, k, v, w in info['material_changed'] if v == 3 and w in (0, 1, 2)),
                    'new_rule_versions_after_step': len(new_versions),
                    'lost_rule_versions_after_step': len(lost_versions),
                    'changed_rule_versions_after_step': len(changed_versions),
                })
                if arm != 'frozen' and acc_token_words:
                    for a in acc_token_words:
                        if a['created_before_this_step']:
                            version_events.append({'fixture': fx, 'branch': sb, 'step': fx + step, 'arm': arm,
                                                   **a, 'new_versions_after_step': len(new_versions),
                                                   'material_changed': info['material_changed']})
                # targeted causal removal for first newly-created rule version execution witness
                if arm != 'frozen' and len(witnesses) < 6:
                    for a in acc_token_words:
                        if a['created_before_this_step']:
                            # find matching token relation identity in info['token_relations']
                            match = [r for r in info['token_relations']
                                     if [r.actor, r.address - st.M, list(r.word)] == a['identity']]
                            if not match:
                                continue
                            tok_ident = match[0]
                            base, H, t, X, active, occ, base_rels, base_gets, base_cost = pre
                            toks, details = build_tokens_r15(X, H, arm)
                            toks2 = tuple(r for r in toks if r != tok_ident)
                            # construct composition with base + toks2
                            offered = tuple(sorted(tuple(base_rels) + tuple(toks2), key=lambda r: (r.actor, r.address, r.kind, r.word, r.reads, r.writes)))
                            gets = dict(base_gets)
                            for rr in toks2:
                                gets[rr] = set(k for k, v in rr.reads)
                            delta = {(j, k): (H[j][k], X[j][k]) for j in range(st.C) for k in range(st.BORN + 1) if H[j][k] != X[j][k]}
                            eff = {r: R.uh._effective_reads(r) for r in offered}
                            eligible = tuple(r for r in offered if r.writes and (eff[r] & delta.keys()))
                            # reuse frozen prepare/compose via local helper
                            raw = base_cost + C.FIXED_HISTORY_COST + sum(1 + len(eff[r]) for r in offered) + C.LATENT_RETENTION_COST
                            (_, nonmat, nontern, invalid, rejected, part, pv, mat_conf, lookups, matcost) = C._prepare_composition(X, eligible)
                            req = raw + matcost + R.token_cost(toks2)
                            if req <= st.GRANT:
                                rows2, att, commit, _, _, _, _, _, status2 = C._compose_ub1(X, part, pv, mat_conf, tuple(lookups), t)
                            else:
                                rows2, status2 = X, 'CREDIT_REJECT'
                            rd = C.diff(rows2, Y)
                            witnesses.append({
                                'fixture': fx, 'branch': sb, 'step': fx + step, 'arm': arm,
                                'rule_identity': a['identity'], 'first_seen_step': a['first_seen_step'],
                                'writes': a['writes'], 'remove_rule_rowdiff_fields': len(rd),
                                'remove_rule_matdiff_fields': sum(1 for x in rd if st.M <= x[1] < st.BORN),
                                'remove_rule_diff': rd[:10], 'enabled_status': info['status'],
                                'disabled_status': status2,
                            })
                            break
                cur[arm] = ns
            seq.append({'step': fx + step})
        per_start.append({'fixture': fx, 'branch': sb})
    # controls on isolated word
    base_e = C.load_event(5448, args.archive)
    base_state, _, _ = C.candidate_post_state_from_event(base_e)
    def iso_word(offset, word4):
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
            raise RuntimeError('control state illegal')
        return s
    controls = {}
    for label, offset, word4 in [('ALL_offset1', 1, (0, 1, 2, 0)), ('OWN_offset1', 1, (0, 1, 2, 0))]:
        s = iso_word(offset, word4)
        arm = 'RWEL_ALL' if label.startswith('ALL') else 'RWEL_OWN'
        toks, det = build_tokens_r15(s['rows'], s['history'], arm)
        controls[label] = {'token_count': len(toks), 'details': det, 'legal_state': True}
    # hole target control: choose word whose computed target is hole? Use all-hole except word; computed target may land outside word -> hole => skipped.
    ff = firstfill_regression(lambda t: C.load_event(t, args.archive), D_R9)
    out = {
        'schema': 'C_UH2_R15_RULE_VERSION_EXECUTION_V1',
        'role': 'B/C R15 zero-native newly-formed rule-version execution prototype; pending independent D audit and A adjudication',
        'inputs': {'r12_script_sha256': R12_SHA, 'd_r9_result_sha256': D_R9_SHA,
                   'core_script_sha256': sha(Path(C.__file__).read_bytes())},
        'prototype_contract': {
            'state':'frozen full Q only; no external persistent token/rule side table; rules deterministic from current X/H',
            'rule_identity':'R=(unit, material offset b, word content); new version if identity not present in start state complete words',
            'RWEL_ALL':'complete contiguous 4-cell word (offset0..88 in S1) code=w0+3w1+9w2+27w3; target=(b+code)%92; skip if target HOLE; write target=(old+1)%3; reads word+target; no control/status/lifecycle writes',
            'RWEL_OWN':'target=b+(code%4) within own word; same skip-on-hole and old+1 mod3 write',
            'composition':'frozen _prepare_composition/_compose_ub1 material table; strict World/HistoryWorld; token cost sum(4+2|writes|)',
        },
        'arms': list(ARMS),
        'horizon': HORIZON,
        'summary': {arm: dict(summary[arm]) for arm in ARMS},
        'version_execution_events': version_events[:200],
        'causal_rule_removal_witnesses': witnesses,
        'controls': controls,
        'historical_firstfill_local_regression': ff,
        'boundary': [
            'researcher-defined candidate meta-law; not frozen historical semantics and not A/D validated',
            'fixed zero-native 18 starts x4 steps; no natural run/READY_TO_RUN',
            'new rule version defined by word content/position identity; no claim of Stage9/10 without independent audit',
            'preserve strict state/material table/60-cell regression; source auth/full D04 after selection',
        ],
        'native_calls': list(C.NATIVE_GUARD),
    }
    args.out.write_text(json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps({'summary': out['summary'], 'events': len(version_events),
                      'witnesses': witnesses[:6], 'controls': controls,
                      'firstfill': {a: ff[a]['passed'] for a in ff}, 'native': out['native_calls']},
                     ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
