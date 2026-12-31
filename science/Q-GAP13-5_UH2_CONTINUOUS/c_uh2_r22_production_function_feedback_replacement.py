#!/usr/bin/env python3
"""R22 zero-native complete production-function feedback maintenance/replacement test.

Inherits unchanged R20 SMC law and D R20/R21 fixed archived starts and D12
source-separated joins (no tuning/new roles/starts/horizon beyond the same
fixed 6-step censoring window). Defines a complete multi-target production map
per D12 case: level1 consumer output key/value + level2 productive cross-word
actual-GET follower target/value map. Evaluates under:
  * baseline,
  * identity suppression (old source writer relation identities excluded),
  * full source-position suppression (all legal complete words at the original
    source writer offsets excluded persistently).
Measures separately relation identity, material output value, productive
function target-map matching, feedback into replacement producer word,
single-key X restoration, feedback block, and later accepted regeneration.
No natural run; strict World/HistoryWorld; explicit archive; native guard.
"""
import argparse, collections, concurrent.futures, hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import c_uh2_r21_feedback_consumption_replacement as R21
import c_uh2_r20_smc_consumed_reformation as R20

C = R20.C
R = R20.R
st = C.st
R21_SCRIPT_SHA = '489a27dfb124be33d6cd3a1995bedcfe45aa75b34edad874f45bb55961eb59f6'
R21_RESULT_SHA = '7312369b499fd00d3358d9db6645d78e2c474d8b24d50aba4e298c4de135e46d'
R20_SCRIPT_SHA = R21.R20_SCRIPT_SHA
R20_RESULT_SHA = R21.R20_RESULT_SHA
D_R21_AUDIT_SHA = '4132b464f4587f0bb6a8257c1f45c5b4676469866a0dfb986d2ff94a7a68987d'
R18_SHA = R21.R18_SHA
R12_SHA = R21.R12_SHA
CORE_SHA = R21.CORE_SHA
D_R9_SHA = R21.D_R9_SHA
FIXTURES = R20.FIXTURES
_WORKER_ARCHIVE = None


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def init_worker(archive):
    global _WORKER_ARCHIVE
    R20.init_worker(archive)
    _WORKER_ARCHIVE = archive


def model_step_filtered(state, exclude_positions=None, exclude_ids=None):
    """Unchanged SMC relation law; optional counterfactual filters only."""
    exclude_positions = set(exclude_positions or ())
    exclude_ids = set(exclude_ids or ())
    base, H, t, X, active, occ, base_rels, base_gets, base_cost, releases, gates = R._prelude(state)
    tokens, details = R20.build_smc(X, H, 'SMC')
    keep = []
    for rel in tokens:
        off = rel.address - st.M
        ident = (rel.actor, off, tuple(rel.word), rel.kind)
        if off in exclude_positions:
            continue
        if ident in exclude_ids:
            continue
        keep.append(rel)
    keep = tuple(keep)
    res = R20.P.compose(X, H, t, base_rels, base_gets, base_cost, keep, [])
    nw = st.World(base.profile, res['rows_out'], t + 1, base.tape,
                  base.cursor + 1, st.GRANT - res['charged_cost'])
    nhw = st.HistoryWorld(nw, res['history_out'])
    return C.state_dict(nw, nhw), res


def run_traj(start, nsteps, exclude_positions=None, exclude_ids=None):
    cur = start
    steps = []
    for k in range(1, nsteps + 1):
        ns, res = model_step_filtered(cur, exclude_positions, exclude_ids)
        steps.append((cur, res, ns))
        cur = ns
    return steps


def accepted_smc_info(res):
    out = []
    for r in res['accepted_token_obj']:
        if r.kind != 'SMC':
            continue
        writes = []
        for kk, v in r.writes:
            kk = tuple(kk)
            writes.append({'key': [kk[0], kk[1]], 'offset': kk[1] - st.M,
                           'value': int(v), 'old': int(res['X'][kk[0]][kk[1]]),
                           'new': int(res['rows_out'][kk[0]][kk[1]]),
                           'productive': int(res['X'][kk[0]][kk[1]]) != int(res['rows_out'][kk[0]][kk[1]])})
        out.append({'actor': r.actor, 'offset': r.address - st.M,
                    'word': list(r.word), 'writes': writes,
                    'reads': [[list(k), int(v)] for k, v in r.reads],
                    'identity': [r.actor, r.address - st.M, list(r.word), 'SMC']})
    return out


def actual_get_followers_info(res, key_abs, value):
    if res is None:
        return []
    out = []
    for r in res['accepted_token_obj']:
        if r.kind != 'SMC':
            continue
        hit = False
        for k, v in r.reads:
            if tuple(k) == tuple(key_abs) and int(v) == int(value):
                hit = True
                break
        if not hit:
            continue
        writes = []
        for kk, v in r.writes:
            kk = tuple(kk)
            writes.append({'key': [kk[0], kk[1]], 'offset': kk[1] - st.M,
                           'value': int(v), 'old': int(res['X'][kk[0]][kk[1]]),
                           'new': int(res['rows_out'][kk[0]][kk[1]]),
                           'productive': int(res['X'][kk[0]][kk[1]]) != int(res['rows_out'][kk[0]][kk[1]])})
        word_span = range(r.address, r.address + 4)
        in_word = tuple(key_abs)[1] in word_span
        out.append({'actor': r.actor, 'offset': r.address - st.M,
                    'word': list(r.word), 'writes': writes,
                    'identity': [r.actor, r.address - st.M, list(r.word), 'SMC'],
                    'productive': any(w['productive'] for w in writes),
                    'cross_word_read': bool(in_word)})
    return out


def evaluate_offset_output(steps, rstep, key_abs, newv, baseline_followers_map):
    """Measure identity/value/function replacement at output and next step."""
    pre_r, res_r, post_r = steps[rstep - 1]
    # accepted roles at rstep writing output key with changed value newv
    writers = []
    for r in res_r['accepted_token_obj']:
        if r.kind != 'SMC':
            continue
        for kk, v in r.writes:
            kk = tuple(kk)
            if kk == tuple(key_abs):
                writers.append({
                    'identity': [r.actor, r.address - st.M, list(r.word), 'SMC'],
                    'value': int(v), 'old': int(res_r['X'][kk[0]][kk[1]]),
                    'new': int(res_r['rows_out'][kk[0]][kk[1]]),
                    'matches_baseline_new': int(res_r['rows_out'][kk[0]][kk[1]]) == int(newv),
                })
    output_productively_matches_baseline = any(
        w['matches_baseline_new'] and w['new'] != w['old'] for w in writers)
    if rstep < len(steps):
        pre_n, res_n, post_n = steps[rstep]
        key_val_pre = int(pre_n['rows'][key_abs[0]][key_abs[1]])
        followers_new = actual_get_followers_info(res_n, key_abs, newv)
        # cross-word productive followers only (R22 productive function);
        # only valid as replacement function if a candidate writer actually
        # productively produced baseline new output at rstep.
        cross_prod = [f for f in followers_new if f['cross_word_read'] and f['productive']]
        follow_map = {}
        if output_productively_matches_baseline:
            for f in cross_prod:
                for w in f['writes']:
                    if w['productive']:
                        follow_map[json.dumps(w['key'])] = w['new']
        func_match = (len(follow_map) > 0 and follow_map == baseline_followers_map)
        map_shared_keys = set(follow_map) & set(baseline_followers_map)
        value_matches = sum(1 for k in map_shared_keys if follow_map[k] == baseline_followers_map[k])
        followers_identities = [f['identity'] for f in followers_new]
        followers_cross_prod_identities = [f['identity'] for f in cross_prod]
        followers_productive_map = follow_map
        # feedback into any writing producer's word span (writers at rstep)
        feedback_to_writers = []
        follower_rows = [(f['identity'], f['writes']) for f in followers_new]
        for wr in writers:
            woff = wr['identity'][1]
            for fid, writes in follower_rows:
                for fw in writes:
                    toff = fw['key'][1] - st.M
                    if woff <= toff <= woff + 3:
                        feedback_to_writers.append({'producer_identity': wr['identity'],
                                                    'follower_identity': fid,
                                                    'write': fw})
        # regeneration: accepted writers to output key in later steps rstep+1..6
        later_writers = []
        for idx in range(rstep, len(steps)):
            preL, resL, postL = steps[idx]
            for r in resL['accepted_token_obj']:
                if r.kind != 'SMC':
                    continue
                for kk, v in r.writes:
                    kk = tuple(kk)
                    if kk == tuple(key_abs) and int(resL['rows_out'][kk[0]][kk[1]]) == int(newv):
                        later_writers.append({'step': idx + 1,
                                              'identity': [r.actor, r.address - st.M, list(r.word), 'SMC'],
                                              'write': {'value': int(v),
                                                        'old': int(resL['X'][kk[0]][kk[1]]),
                                                        'new': int(resL['rows_out'][kk[0]][kk[1]])}})
    else:
        key_val_pre = None
        followers_new = []
        cross_prod = []
        follow_map = {}
        func_match = False
        map_shared_keys = set()
        value_matches = 0
        followers_identities = []
        followers_cross_prod_identities = []
        followers_productive_map = {}
        feedback_to_writers = []
        later_writers = []
    return {
        'writers_at_output': writers,
        'output_value_matches_baseline': any(w['matches_baseline_new'] for w in writers),
        'output_productively_matches_baseline': output_productively_matches_baseline,
        'output_value_at_pre_next': key_val_pre,
        'actual_get_followers': followers_identities,
        'cross_word_productive_followers': followers_cross_prod_identities,
        'productive_follower_target_map': followers_productive_map,
        'baseline_map_keys_covered': len(map_shared_keys),
        'baseline_map_value_matches': value_matches,
        'baseline_follower_map_size': len(baseline_followers_map),
        'full_productive_function_map_match': func_match,
        'feedback_to_writers_immediate': feedback_to_writers,
        'later_accepted_writers_to_output': later_writers,
        'output_regenerated_later': any(x['step'] > rstep for x in later_writers),
    }


def task_case(item):
    C.install_guard()
    orec, jrec = item
    archive = _WORKER_ARCHIVE
    fx, sb = orec['fixture'], orec['branch']
    rstep = orec['reader_step']
    rd = orec['reader']
    ractor, roff, rword = rd[0], rd[2], rd[3]
    base_start = R20.candidate_start(fx, sb, archive)
    # baseline 6 steps
    base_steps = run_traj(base_start, 6)
    pre_r, res_r, post_r = base_steps[rstep - 1]
    rin = []
    for r in res_r['accepted_token_obj']:
        if r.kind == 'SMC' and r.actor == ractor and r.address - st.M == roff and list(r.word) == list(rword):
            rin.append(r)
    if not rin:
        raise RuntimeError('D12 reader missing')
    w0 = rin[0].writes[0]
    key_abs = (tuple(w0[0])[0], tuple(w0[0])[1])
    oldv = int(res_r['X'][key_abs[0]][key_abs[1]])
    newv = int(res_r['rows_out'][key_abs[0]][key_abs[1]])
    # baseline follower map (cross-word productive actual GET next step)
    pre_n, res_n, post_n = base_steps[rstep]
    followers_base = actual_get_followers_info(res_n, key_abs, newv)
    cross_base = [f for f in followers_base if f['cross_word_read'] and f['productive']]
    base_map = {}
    for f in cross_base:
        for w in f['writes']:
            if w['productive']:
                base_map[json.dumps(w['key'])] = w['new']
    base_eval = evaluate_offset_output(base_steps, rstep, key_abs, newv, base_map)
    # source identities/positions from D join antecedents
    source_ids = []
    source_positions = []
    source_words = []
    for g in jrec['antecedents']:
        for a in g:
            ws = a['writer']
            source_ids.append((ws[0], ws[2], tuple(ws[3]), 'SMC'))
            source_positions.append(int(ws[2]))
            source_words.append(list(ws[3]))
    source_ids = sorted(set(source_ids))
    source_positions = sorted(set(source_positions))
    # identity suppression arm
    steps_id = run_traj(base_start, 6, exclude_ids=set(source_ids))
    eval_id = evaluate_offset_output(steps_id, rstep, key_abs, newv, base_map)
    source_pos_accepted_id = []
    for idx, (pre, res, post) in enumerate(steps_id):
        for r in res['accepted_token_obj']:
            if r.kind == 'SMC' and (r.address - st.M) in source_positions:
                source_pos_accepted_id.append({'step': idx + 1,
                                               'identity': [r.actor, r.address - st.M, list(r.word), 'SMC']})
    # strong source-position suppression arm (all words at original offsets)
    steps_pos = run_traj(base_start, 6, exclude_positions=set(source_positions))
    eval_pos = evaluate_offset_output(steps_pos, rstep, key_abs, newv, base_map)
    source_pos_accepted_pos = []
    for idx, (pre, res, post) in enumerate(steps_pos):
        for r in res['accepted_token_obj']:
            if r.kind == 'SMC' and (r.address - st.M) in source_positions:
                source_pos_accepted_pos.append({'step': idx + 1,
                                                'identity': [r.actor, r.address - st.M, list(r.word), 'SMC']})
    # pulse causal tests under position suppression for any output-matching writer
    pulse_tests = []
    repl_writers = eval_pos['writers_at_output']
    # unique identities matching baseline new value and changed
    uniq_repl = {}
    for w in repl_writers:
        if w['matches_baseline_new'] and w['new'] != w['old']:
            uniq_repl[json.dumps(w['identity'])] = w['identity']
    for k, wid in uniq_repl.items():
        wident = (wid[0], wid[1], tuple(wid[2]), wid[3])
        # remove replacement writer only at rstep while retaining source-position suppression
        pre_rp, res_rp, post_rp = steps_pos[rstep - 1]
        ns_no, res_no = model_step_filtered(pre_rp, exclude_positions=set(source_positions),
                                            exclude_ids={wident})
        if rstep < 6:
            p_foll, r_foll = model_step_filtered(ns_no, exclude_positions=set(source_positions))
            follow_no = actual_get_followers_info(r_foll, key_abs, newv)
        else:
            p_foll = r_foll = None
            follow_no = []
        # single-key X restore output key to baseline new value on removed state
        rows = [list(r) for r in ns_no['rows']]
        rows[key_abs[0]][key_abs[1]] = newv
        sx = dict(ns_no, rows=tuple(tuple(r) for r in rows))
        lx = C.is_legal_state(sx)
        if lx and rstep < 6:
            p_res, r_res = model_step_filtered(sx, exclude_positions=set(source_positions))
            follow_x = actual_get_followers_info(r_res, key_abs, newv)
        else:
            p_res = r_res = None
            follow_x = []
        # H-only control: baseline history with removed rows
        # reconstruct baseline pre-next state after rstep = steps_pos[rstep]
        pre_base_next = steps_pos[rstep][0]
        sh = dict(ns_no, history=pre_base_next['history'])
        lh = C.is_legal_state(sh)
        if lh and rstep < 6:
            p_h, r_h = model_step_filtered(sh, exclude_positions=set(source_positions))
            follow_h = actual_get_followers_info(r_h, key_abs, newv)
        else:
            p_h = r_h = None
            follow_h = []
        pulse_tests.append({
            'replacement_identity': wid,
            'followers_before_removal': len(eval_pos['actual_get_followers']),
            'remove_replacement_key_value': int(ns_no['rows'][key_abs[0]][key_abs[1]]),
            'remove_replacement_followers_new': len(follow_no),
            'single_key_X_legal': lx,
            'single_key_X_followers_new': len(follow_x),
            'H_only_legal': lh,
            'H_only_followers_new': len(follow_h),
            'remove_and_restore_legal': C.is_legal_state(ns_no),
        })
    # also pulse tests under identity suppression if different replacement writers
    pulse_tests_id = []
    uniq_repl_id = {}
    for w in eval_id['writers_at_output']:
        if w['matches_baseline_new'] and w['new'] != w['old']:
            uniq_repl_id[json.dumps(w['identity'])] = w['identity']
    for k, wid in uniq_repl_id.items():
        wident = (wid[0], wid[1], tuple(wid[2]), wid[3])
        pre_rp, res_rp, post_rp = steps_id[rstep - 1]
        # use union exclude_ids
        ns_no, res_no = model_step_filtered(pre_rp, exclude_ids=set(source_ids) | {wident})
        if rstep < 6:
            p_foll, r_foll = model_step_filtered(ns_no, exclude_ids=set(source_ids))
            follow_no = actual_get_followers_info(r_foll, key_abs, newv)
        else:
            follow_no = []
        rows = [list(r) for r in ns_no['rows']]
        rows[key_abs[0]][key_abs[1]] = newv
        sx = dict(ns_no, rows=tuple(tuple(r) for r in rows))
        lx = C.is_legal_state(sx)
        follow_x = []
        if lx and rstep < 6:
            p_res, r_res = model_step_filtered(sx, exclude_ids=set(source_ids))
            follow_x = actual_get_followers_info(r_res, key_abs, newv)
        pulse_tests_id.append({
            'replacement_identity': wid,
            'followers_before_removal': len(eval_id['actual_get_followers']),
            'remove_replacement_key_value': int(ns_no['rows'][key_abs[0]][key_abs[1]]),
            'remove_replacement_followers_new': len(follow_no),
            'single_key_X_legal': lx,
            'single_key_X_followers_new': len(follow_x),
            'remove_and_restore_legal': C.is_legal_state(ns_no),
        })
    return {
        'fixture': fx, 'branch': sb, 'reader_step': rstep,
        'output_key_abs': list(key_abs),
        'output_old': oldv, 'output_new': newv,
        'source_positions': source_positions,
        'source_words': source_words,
        'baseline_follower_target_map': base_map,
        'baseline_evaluation': base_eval,
        'identity_suppression': {
            'evaluation': eval_id,
            'source_position_accepted_occurrences': source_pos_accepted_id,
            'source_position_accepted_count': len(source_pos_accepted_id),
            'pulse_tests': pulse_tests_id,
        },
        'position_suppression': {
            'evaluation': eval_pos,
            'source_position_accepted_occurrences': source_pos_accepted_pos,
            'source_position_accepted_count': len(source_pos_accepted_pos),
            'pulse_tests': pulse_tests,
        },
        'native_calls': tuple(C.NATIVE_GUARD),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--archive', type=Path, default=C.ARCHIVE_DEFAULT)
    ap.add_argument('--d-r9', type=Path, default=HERE / 'd_r9_increment_result.json')
    ap.add_argument('--workers', type=int, default=8)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    if sha_file(HERE / 'c_uh2_r21_feedback_consumption_replacement.py') != R21_SCRIPT_SHA:
        raise RuntimeError('R21 script SHA mismatch')
    if sha_file(HERE / 'c_uh2_r21_feedback_consumption_replacement_result.json') != R21_RESULT_SHA:
        raise RuntimeError('R21 result SHA mismatch')
    if sha_file(HERE / 'c_uh2_r20_smc_consumed_reformation.py') != R20_SCRIPT_SHA:
        raise RuntimeError('R20 script SHA mismatch')
    if sha_file(HERE / 'c_uh2_r20_smc_consumed_reformation_result.json') != R20_RESULT_SHA:
        raise RuntimeError('R20 result SHA mismatch')
    if sha_file(HERE / 'D_UH2_R21_FEEDBACK_CONSUMPTION_REPLACEMENT_AUDIT.md') != D_R21_AUDIT_SHA:
        raise RuntimeError('D R21 audit SHA mismatch')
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
    join_records, origins = R21.load_d_inputs()
    jrs = join_records['records']
    ors = origins['records']
    if len(jrs) != 12 or len(ors) != 12:
        raise RuntimeError('D12 count mismatch')
    items = [(o, R21.join_for_origin(jrs, o)) for o in ors]
    archive = str(args.archive)
    all_native = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers,
                                                initializer=init_worker,
                                                initargs=(archive,)) as ex:
        cases = list(ex.map(task_case, items, chunksize=1))
    for r in cases:
        all_native.extend(r.get('native_calls', ()))
    # fixed 4-step summary + label + regression inherited checks
    branch_args = [(fx, sb, archive) for fx in FIXTURES for sb in ('F', 'C')]
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers,
                                                initializer=init_worker,
                                                initargs=(archive,)) as ex:
        branches = list(ex.map(R20.task_branch, branch_args, chunksize=1))
    fixed4 = collections.Counter()
    label = collections.Counter()
    for r in branches:
        fixed4.update({k: v for k, v in r['summary'].items()
                       if k not in ('max_requested_cost', 'max_charged_cost', 'min_charged_cost')})
        fixed4['max_requested_cost'] = max(fixed4.get('max_requested_cost', 0),
                                           r['summary'].get('max_requested_cost', 0))
        fixed4['max_charged_cost'] = max(fixed4.get('max_charged_cost', 0),
                                         r['summary'].get('max_charged_cost', 0))
        fixed4['min_charged_cost'] = (min(fixed4['min_charged_cost'], r['summary']['min_charged_cost'])
                                      if 'min_charged_cost' in fixed4 else r['summary']['min_charged_cost'])
        label.update(r['label_erasure'])
        all_native.extend(r.get('native_calls', ()))
    reg_summary, reg_records = R20.firstfill_regression(D9, args.archive)
    # aggregate R22 criteria
    summary = collections.Counter()
    for rec in cases:
        summary['cases'] += 1
        base_map = rec['baseline_follower_target_map']
        summary['baseline_cross_word_productive_map_nonempty'] += int(bool(base_map))
        summary['baseline_cross_word_productive_target_entries'] += len(base_map)
        for arm in ('identity_suppression', 'position_suppression'):
            ev = rec[arm]['evaluation']
            prefix = 'identity_' if arm == 'identity_suppression' else 'position_'
            summary[prefix + 'output_value_matches_baseline'] += int(ev['output_productively_matches_baseline'])
            summary[prefix + 'replacement_writer_cases'] += int(bool(ev['writers_at_output']))
            summary[prefix + 'full_productive_function_map_match'] += int(ev['full_productive_function_map_match'])
            summary[prefix + 'productive_map_partial_shared_keys'] += ev['baseline_map_keys_covered']
            summary[prefix + 'productive_map_value_matches'] += ev['baseline_map_value_matches']
            summary[prefix + 'output_regenerated_later'] += int(ev['output_regenerated_later'])
            summary[prefix + 'feedback_to_replacement_writer_immediate'] += len(ev['feedback_to_writers_immediate'])
        summary['identity_source_position_accepted_cases'] += int(
            rec['identity_suppression']['source_position_accepted_count'] > 0)
        summary['identity_source_position_accepted_occurrences'] += rec['identity_suppression']['source_position_accepted_count']
        summary['position_source_position_accepted_cases'] += int(
            rec['position_suppression']['source_position_accepted_count'] > 0)
        summary['position_source_position_accepted_occurrences'] += rec['position_suppression']['source_position_accepted_count']
        for pt in rec['position_suppression']['pulse_tests']:
            summary['position_pulse_tests'] += 1
            before = pt['followers_before_removal']
            summary['position_pulse_removal_removes_all_followers'] += int(
                before > 0 and pt['remove_replacement_followers_new'] == 0)
            summary['position_pulse_single_X_restores_all_followers'] += int(
                before > 0 and pt['single_key_X_followers_new'] == before)
            summary['position_pulse_H_only_restores_followers'] += int(
                pt['H_only_followers_new'] > 0)
        for pt in rec['identity_suppression']['pulse_tests']:
            summary['identity_pulse_tests'] += 1
            before = pt['followers_before_removal']
            summary['identity_pulse_removal_removes_all_followers'] += int(
                before > 0 and pt['remove_replacement_followers_new'] == 0)
            summary['identity_pulse_single_X_restores_all_followers'] += int(
                before > 0 and pt['single_key_X_followers_new'] == before)
    summary['full_R22_function_feedback_maintenance_replacement_regeneration_met'] = 0
    for rec in cases:
        for arm in ('identity_suppression', 'position_suppression'):
            ev = rec[arm]['evaluation']
            if (ev['output_productively_matches_baseline'] and ev['full_productive_function_map_match']
                    and ev['output_regenerated_later']):
                summary['full_R22_function_feedback_maintenance_replacement_regeneration_met'] += 1
    out = {
        'schema': 'C_UH2_R22_PRODUCTION_FUNCTION_FEEDBACK_REPLACEMENT_V1',
        'role': 'B/C R22 zero-native complete production-function feedback maintenance/replacement test; pending independent D audit and A adjudication',
        'status': 'R22_ZERO_NATIVE_SUBMITTED_FOR_INDEPENDENT_D_AUDIT',
        'inputs': {
            'r21_script_sha256': R21_SCRIPT_SHA,
            'r21_result_sha256': R21_RESULT_SHA,
            'r20_script_sha256': R20_SCRIPT_SHA,
            'r20_result_sha256': R20_RESULT_SHA,
            'd_r21_audit_sha256': D_R21_AUDIT_SHA,
            'r18_sha256': R18_SHA, 'r12_sha256': R12_SHA,
            'core_sha256': CORE_SHA, 'd_r9_sha256': D_R9_SHA,
            'input_commit': '8ce1b71fd36ede3451b3bd736bd6ecc69549e8c5',
        },
        'candidate_contract': {
            'candidate': 'unchanged R20 SMC fixed law; no tuning/new roles/starts/horizon beyond same fixed 6-step censoring window',
            'production_function_definition': 'per D12 case: level1 consumer output material key/value at rstep; level2 multi-target productive cross-word actual-GET follower target map at rstep+1; separate identity material-value and target-map matching; full function match requires exact productive target map equality; regeneration requires later accepted writer (step>rstep) rewriting output key to baseline new value',
            'suppression_arms': 'identity suppression excludes exact old source (actor,offset,word,kind) identities; strong source-position suppression persistently excludes all legal complete words at same source positions (offset-level filter)',
            'R22_question': 'can own-output feedback maintain/replace/regenerate complete production function after strong source-position suppression, with exact feedback blocking, single-key X restoration and later accepted regeneration (not value persistence/single pulse/partial map)?',
        },
        'summary': {
            'd12_cases': dict(summary),
            'fixed4_trajectory': dict(fixed4),
            'label_erasure': dict(label),
            'regression_60_firstfill': reg_summary,
            'grant': int(st.GRANT),
        },
        'case_records': cases,
        'regression_records': reg_records,
        'boundary': [
            'Zero-native fixed archived starts, unchanged SMC candidate law, same step<=6 window; no natural run/READY/old budget reuse/D04/source/Stage9/10.',
            'No new candidate/roles/windows/starts/search; R22 defined complete multi-target production map and evaluated identity vs full source-position suppression from D R21 corrected assets.',
            'All target/identity differences separately counted; single-pulse material replacement without later accepted regeneration does not satisfy full function maintenance/replacement/regeneration.',
            'Strong position suppression is diagnostic counterfactual sensitivity, not general impossibility proof; step7+ remains unobserved.',
            'SMC fusion/label negative controls retained; 60 firstfill regression local with full material/H differences; no irreducibility/whole-machine equivalence claim.',
        ],
        'native_calls': sorted(set(all_native)),
    }
    args.out.write_text(json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps(out['summary'], ensure_ascii=False, sort_keys=True, indent=2, default=str))


if __name__ == '__main__':
    main()
