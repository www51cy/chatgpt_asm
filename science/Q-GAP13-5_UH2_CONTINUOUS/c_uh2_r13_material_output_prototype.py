#!/usr/bin/env python3
"""R13 zero-native material-output coupling prototype (SWC/MUSC2).

Builds on the R12 prototype module without modifying frozen bases:
  * frozen baseline
  * CPR (control-prefix condition token; R12 baseline)
  * CWR (R12 aligned complete-word tokens; control-only owner interface)
  * SWC: sliding-window Material-Output Rule Coupling. Every contiguous
        complete non-hole 4-cell word at material offsets 0..88 in an
        allocated S=1 unit decodes by frozen op/arg; non-lifecycle same-unit
        ops READ/LOAD/WRITE(2, both arg parities as explicit new owner
        interface)/NEXT0/SET0/ZERO0 are allowed. Op2 writes own material at
        P0 from R0. ALLOC/SEAL/HALT/unsupported and lifecycle writes are not
        executed; no cross-slot writes or status changes.
  * MUSC2: CPR condition relation + SWC tokens gated to words within checked
        guard prefix (word_end <= first_hole).
Fixed legal fixtures, strict World/HistoryWorld state validation, frozen
material table/history, explicit token cost, 60-cell firstfill regression.
Zero-native; no natural run; prototype candidate meta-law only.
"""
import argparse, collections, hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import c_uh2_mcl1_r9_core as C
import c_uh2_r12_musc1_prototype as R

R12_SCRIPT_SHA = '33db28dca3ebf69453982ad2a522352380019ad92d093f6512fde6423cccdf8e'
D_R9_RESULT_SHA = 'c321a72e9e20dc0430c60774efa93df7337a875ee3ecfc18c1def7c0f903664d'
FIXTURES = [692, 1294, 5448, 6392, 6599, 24402, 28309, 36592, 37016]
HORIZON = 3
ARMS = ('frozen', 'CPR', 'CWR', 'SWC', 'MUSC2')
st = C.st
rel = C.rel
uh = C.uh


def sha(b):
    return hashlib.sha256(b).hexdigest()


R12_BUILD = R.build_tokens


def build_tokens_r13(X, H, arm):
    if arm in ('frozen', 'CPR', 'CWR'):
        return R12_BUILD(X, H, arm)
    if arm not in ('SWC', 'MUSC2'):
        raise ValueError('arm')
    tokens = []
    details = []
    if arm == 'MUSC2':
        cpr_toks, cpr_det = R12_BUILD(X, H, 'CPR')
        tokens.extend(cpr_toks)
        details.extend(cpr_det)
    for u in range(st.C):
        row = X[u]
        if row[st.S] != 1:
            continue
        mat = [int(row[st.M + b]) for b in range(92)]
        first_hole = next((b for b, v in enumerate(mat) if v == 3), 92)
        for b in range(0, 89):
            word = tuple(mat[b:b + 4])
            if 3 in word:
                continue
            if arm == 'MUSC2' and not (b + 4 <= first_hole):
                details.append({'kind': 'SWC_PREFIX_GATED', 'unit': u, 'word_start_material': b,
                                'word': list(word), 'first_hole_material': first_hole})
                continue
            op = 3 * word[0] + word[1]
            arg = 3 * word[2] + word[3]
            addr = st.M + b
            reads = {(u, st.M + b + i): mat[b + i] for i in range(4)}
            writes = None
            kind = None
            if op == 1:  # READ
                p = int(row[st.P0])
                if not (0 <= p < 92):
                    continue
                kind = 'CWR_READ'
                reads[(u, st.P0)] = p
                reads[(u, st.R0)] = int(row[st.R0])
                reads[(u, st.M + p)] = mat[p]
                writes = {(u, st.R0): mat[p]}
            elif op == 6:  # LOAD
                p = int(row[st.P0]) if arg == 8 else arg
                if not (0 <= p < 92):
                    continue
                kind = 'CWR_LOAD'
                if arg == 8:
                    reads[(u, st.P0)] = int(row[st.P0])
                reads[(u, st.R0)] = int(row[st.R0])
                reads[(u, st.M + p)] = mat[p]
                writes = {(u, st.R0): mat[p]}
            elif op == 2:  # new owner interface: both arg parities same-unit material write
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
            if kind is not None and writes is not None:
                r = R.make_rel(u, addr, word, kind, reads, writes)
                tokens.append(r)
                details.append({'kind': kind, 'unit': u, 'word_start_material': b,
                                'word': list(word), 'op': op, 'arg': arg,
                                'writes': [[list(k), v] for k, v in writes.items()],
                                'arg_parity': arg % 2 if op == 2 else None})
            else:
                details.append({'kind': 'SWC_SKIPPED', 'unit': u, 'word_start_material': b,
                                'word': list(word), 'op': op, 'arg': arg,
                                'reason': 'lifecycle_or_unsupported_or_invalid'})
    tokens = tuple(sorted(tokens, key=lambda r: (r.actor, r.address, r.kind, r.word, r.reads, r.writes)))
    return tokens, details


R.build_tokens = build_tokens_r13
R.ARMS = ARMS


def firstfill_regression(event_loader, d_r9):
    out = {}
    ff = d_r9['historical_firstfill_local']
    for arm in ARMS:
        passed = 0
        failed = []
        mat_tokens = 0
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
            res = R.compose_snapshot(X, H, t, base_rels, gets, base_cost, arm)
            val = int(res['rows_out'][1][int(field)])
            tokset = set(res['token_relations'])
            for r in res['accepted_obj']:
                if r in tokset and any(st.M <= k[1] < st.BORN for k, v in r.writes):
                    mat_tokens += 1
            if val == int(expected):
                passed += 1
            else:
                failed.append({'step': step, 'field': field, 'expected': expected,
                               'arm_value': val, 'status': res['status']})
        out[arm] = {'passed': passed, 'total': len(ff), 'failed': failed[:10],
                    'accepted_token_material_write_relations': mat_tokens}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--d-r9', type=Path, default=HERE / 'd_r9_increment_result.json')
    ap.add_argument('--archive', type=Path, default=C.ARCHIVE_DEFAULT)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    if sha((HERE / 'c_uh2_r12_musc1_prototype.py').read_bytes()) != R12_SCRIPT_SHA:
        raise RuntimeError('R12 script SHA mismatch')
    if sha(args.d_r9.read_bytes()) != D_R9_RESULT_SHA:
        raise RuntimeError('D R9 result SHA mismatch')
    D_R9 = json.loads(args.d_r9.read_bytes())
    C.install_guard()
    starts = []
    for fixture in FIXTURES:
        e = C.load_event(fixture, args.archive)
        fs = C.state_from_event_post(e)
        cs, _, _ = C.candidate_post_state_from_event(e)
        starts.append((fixture, 'F', fs))
        starts.append((fixture, 'C', cs))
    summary = {arm: collections.Counter() for arm in ARMS}
    kinds = {arm: collections.Counter() for arm in ARMS}
    material_events = []
    per_start = []
    for fixture, sb, start in starts:
        cur = {arm: start for arm in ARMS}
        steps = []
        for step in range(1, HORIZON + 1):
            prev = {arm: cur[arm] for arm in ARMS}
            infos = {}
            for arm in ARMS:
                ns, info = R.model_step_arm(cur[arm], arm)
                cur[arm] = ns
                infos[arm] = info
                tokset = set(info['token_relations'])
                acc_toks = [r for r in info['accepted_obj'] if r in tokset]
                tok_mat_rel = [r for r in acc_toks if any(st.M <= k[1] < st.BORN for k, v in r.writes)]
                tok_mat_changed = sum(1 for j, k, v, w in C.diff(info['X'], info['rows_out'])
                                      if st.M <= k < st.BORN and (j, k) in {(kk[0], kk[1]) for r in tok_mat_rel for kk, vv in r.writes})
                summary[arm].update({
                    'steps': 1, 'commit': int(info['status'] == 'COMMIT'), 'qreject': int(info['status'] == 'Q_REJECT'),
                    'tokens_generated': info['metrics']['offered_tokens'],
                    'tokens_accepted': info['metrics']['accepted_tokens'],
                    'token_actual_get_keys': info['metrics']['token_actual_get_keys'],
                    'token_control_write_relations': sum(1 for r in acc_toks if any(k[1] in (st.P0, st.R0) for k, v in r.writes)),
                    'token_material_write_relations': len(tok_mat_rel),
                    'token_material_fields_changed': tok_mat_changed,
                    'material_cells_changed': info['metrics']['material_cells_changed'],
                    'child_material_cells_changed': info['metrics']['child_material_cells_changed'],
                    'filled_cells': info['metrics']['filled_cells'],
                    'complete_windows_delta': info['metrics']['complete_windows_delta'],
                    'total_changed_fields': info['metrics']['total_changed_fields'],
                    'token_cost': info['token_cost'],
                    'accepted': info['metrics']['accepted'],
                })
                kinds[arm].update(info['metrics']['token_accepted_kinds'])
                if arm not in ('frozen',):
                    fr = infos['frozen']
                    rd = C.diff(fr['rows_out'], info['rows_out'])
                    hd = C.diff(fr['history_out'], info['history_out'])
                    summary[arm]['rowdiff_steps_vs_frozen'] += int(bool(rd))
                    summary[arm]['rowdiff_fields_vs_frozen'] += len(rd)
                    summary[arm]['histdiff_steps_vs_frozen'] += int(bool(hd))
                    # token-disable intervention at this pre-state
                    _, info_off = R.model_step_arm(prev[arm], arm, disable_tokens=True)
                    rd2 = C.diff(info_off['rows_out'], info['rows_out'])
                    hd2 = C.diff(info_off['history_out'], info['history_out'])
                    if rd2 or hd2 or info['status'] != info_off['status']:
                        summary[arm]['token_disable_changed_output_steps'] += 1
                    if tok_mat_rel and rd2:
                        summary[arm]['token_material_disable_rowdiff_steps'] += 1
                    if tok_mat_rel:
                        summary[arm]['token_material_accept_steps'] += 1
                        # one frozen successor step from enabled vs disabled next state
                        _, en = R.model_step_arm(cur[arm], 'frozen')
                        _, dis = R.model_step_arm(info_off['state'], 'frozen')
                        succ_diff = (sorted((r.actor, r.address) for r in en['accepted_obj']) != sorted((r.actor, r.address) for r in dis['accepted_obj']) or
                                     en['metrics']['material_cells_changed'] != dis['metrics']['material_cells_changed'] or
                                     en['metrics']['filled_cells'] != dis['metrics']['filled_cells'])
                        if succ_diff:
                            summary[arm]['token_material_successor_diff_steps'] += 1
                        material_events.append({
                            'fixture': fixture, 'start_branch': sb, 'step': fixture + step, 'arm': arm,
                            'token_material_write_relations': len(tok_mat_rel),
                            'token_material_fields_changed': tok_mat_changed,
                            'token_material_write_kinds': [r.kind for r in tok_mat_rel],
                            'disable_rowdiff_fields': len(rd2),
                            'successor_diff': bool(succ_diff),
                            'enabled_successor_accepted_ids': sorted([[r.actor, r.address] for r in en['accepted_obj']]),
                            'disabled_successor_accepted_ids': sorted([[r.actor, r.address] for r in dis['accepted_obj']]),
                            'enabled_successor_material_changed': en['metrics']['material_cells_changed'],
                            'disabled_successor_material_changed': dis['metrics']['material_cells_changed'],
                        })
            steps.append({'step': fixture + step,
                          'arms': {a: {'status': infos[a]['status'],
                                       'tokens_gen': infos[a]['metrics']['offered_tokens'],
                                       'tokens_acc': infos[a]['metrics']['accepted_tokens'],
                                       'tok_mat_rel': sum(1 for r in infos[a]['accepted_obj'] if r in set(infos[a]['token_relations']) and any(st.M <= k[1] < st.BORN for k, v in r.writes)),
                                       'mat_changed': infos[a]['metrics']['material_cells_changed'],
                                       'filled': infos[a]['metrics']['filled_cells'],
                                       'window_delta': infos[a]['metrics']['complete_windows_delta']}
                                   for a in ARMS}})
        per_start.append({'fixture': fixture, 'start_branch': sb, 'steps': steps})
    # sliding-window token controls on fixed legal state
    e = C.load_event(5448, args.archive)
    base_state, _, _ = C.candidate_post_state_from_event(e)
    def make_var(mods):
        rows = [list(r) for r in base_state['rows']]
        hist = [list(r) for r in base_state['history']]
        # isolate sliding/direct word controls: all slot1 material holes except specified cells
        for b in range(92):
            rows[1][st.M + b] = 3
            hist[1][st.M + b] = 3
        for slot, field, val in mods:
            rows[slot][field] = val
            hist[slot][field] = val
        s = dict(base_state, rows=tuple(tuple(r) for r in rows), history=tuple(tuple(r) for r in hist))
        if not C.is_legal_state(s):
            raise RuntimeError('control state illegal')
        return s
    swc_controls = {}
    # sliding words at material start not aligned: op2 even/odd material write
    for label, word4 in [('WRITE_EVEN', (0, 2, 0, 0)), ('WRITE_ODD', (0, 2, 0, 1)),
                         ('READ', (0, 1, 0, 0)), ('LOAD', (2, 0, 0, 0)),
                         ('UNSUPPORTED', (2, 1, 0, 0)), ('HOLE', (0, 2, 3, 3))]:
        mods = [(1, st.M + 1 + i, word4[i]) for i in range(4)]  # unaligned offset 1
        s = make_var(mods)
        toks, det = build_tokens_r13(s['rows'], s['history'], 'SWC')
        swc_controls[label] = {'token_count': len(toks), 'kinds': [x['kind'] for x in det if x.get('kind', '') != 'SWC_SKIPPED'],
                               'write_kinds': [x.get('kind') for x in det if x.get('kind', '').startswith('CWR_')],
                               'legal_state': True}
    ff = firstfill_regression(lambda t: C.load_event(t, args.archive), D_R9)
    out = {
        'schema': 'C_UH2_R13_MATERIAL_OUTPUT_PROTOTYPE_V1',
        'role': 'B/C R13 zero-native sliding-window material-output coupling prototype; pending independent D audit and A adjudication',
        'inputs': {'r12_script_sha256': R12_SCRIPT_SHA, 'd_r9_result_sha256': D_R9_RESULT_SHA,
                   'core_script_sha256': sha(Path(C.__file__).read_bytes())},
        'prototype_contract': {
            'Q_state': 'frozen full state only; no persistent token side table; tokens deterministic from X/H',
            'arms': list(ARMS),
            'SWC': 'every contiguous complete non-hole 4-cell material word at offsets 0..88 in S=1 allocated units; frozen op/arg decode; same-unit non-lifecycle READ/LOAD/WRITE(both arg parities explicit new owner interface; own material M+P0=R0)/control; ALLOC/SEAL/HALT/unsupported/lifecycle excluded; no birth/status shortcut',
            'MUSC2': 'CPR condition relation + SWC tokens gated to word_end<=first_hole',
            'preserve': 'frozen material table, strict World/HistoryWorld output/input, 60-cell historical firstfill regression full path',
            'token_cost': 'sum(4+2|writes|) per token added to frozen raw+material cost; no D04 claim',
        },
        'four_arm_runs': per_start,
        'four_arm_summary': {arm: dict(summary[arm]) for arm in ARMS},
        'token_accepted_kind_totals': {arm: dict(kinds[arm]) for arm in ARMS},
        'swc_controls': swc_controls,
        'material_events': material_events,
        'historical_firstfill_local_regression': ff,
        'boundary': [
            'Prototype candidate meta-law only; researcher-defined sliding-window op2 parity owner interface, not frozen history-formed rule',
            'Fixed zero-native 18 starts x3 steps x5 arms; no natural run/READY_TO_RUN',
            'if material output/successor/reproduction absent, record negative and eliminate; no window expansion',
            'source auth/full D04 after selection; preserve strict state/table/60-cell regression',
        ],
        'native_calls': list(C.NATIVE_GUARD),
    }
    args.out.write_text(json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps({'summary': out['four_arm_summary'],
                      'kinds': out['token_accepted_kind_totals'],
                      'controls': swc_controls,
                      'firstfill': ff,
                      'native_calls': out['native_calls']}, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
