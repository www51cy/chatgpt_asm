#!/usr/bin/env python3
"""R19 completion: full explicit-archive replay and 384-config dynamic domain.

Authorized by A R19 adjudication (R19_COMPLETION_FULL_DYNAMIC_REPLAY_AND_384_OLD_DOMAIN):
  * Do not modify audited R19 source/result. Verify their SHA256 and launch a full
    subprocess replay of the unchanged R19 script with explicit --archive and
    workers, comparing output bytes to the audited result SHA.
  * Dynamically execute the complete existing structural grid over both legal old
    values (384 configs = 192 first-old + 192 alternate-old), using the same
    candidate law, strict World/HistoryWorld validation and explicit archive passed
    to every worker. Baseline and all causal indicators are computed in one pass
    per config with the R19 definitions (writer unique/key change, reader accepted,
    downstream target change, exact writer/reader removal, X-only/H-only,
    replacement/blocking). No new predicates/roles/windows/material counts.
  * Distinguish submitted record arithmetic from true dynamics; report all
    invalid/negative/inconsistent outcomes.
Zero-native fixed/isolated legal controls only; no natural run/READY/budget reuse.
"""
import argparse, collections, concurrent.futures, hashlib, json, os, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import c_uh2_r19_independent_roles_material_exchange as Q

C = Q.C
R = Q.R
st = C.st
R19_SCRIPT_SHA = 'ae92cdd157f53df83c4bb3263ad9a16cd5333b54b461d295099f24e542b29ea0'
R19_RESULT_SHA = 'faa92e90782a386a1f95b800a66b6a119181cf717a7645c6e20498d19ade2b67'
R18_SHA = Q.R18_SHA
R12_SHA = Q.R12_SHA
CORE_SHA = Q.CORE_SHA
D_R9_SHA = Q.D_R9_SHA
_WORKER_ARCHIVE = None


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(p):
    return sha256_bytes(Path(p).read_bytes())


def init_worker(archive):
    global _WORKER_ARCHIVE
    Q.init_worker(archive)
    _WORKER_ARCHIVE = archive


def all_grid_configs():
    words = [Q.digits(c) for c in range(81)]
    PAW = [w for w in words if Q.pred_A(w)]
    PBW = [w for w in words if Q.pred_B(w)]
    bA = 16
    cfgs = []
    for wnew in PAW:
        for j in range(4):
            olds = []
            for o in range(3):
                if o == wnew[j]:
                    continue
                wold = tuple(o if i == j else wnew[i] for i in range(4))
                if not Q.pred_A(wold) and not Q.pred_B(wold):
                    olds.append(o)
            if not olds:
                continue
            for old_rank, old in enumerate(olds):
                wold = tuple(old if i == j else wnew[i] for i in range(4))
                for wB in PBW:
                    if Q.val_B(wB) != wnew[j]:
                        continue
                    key_off = bA + j
                    bB = (key_off - 7 * Q.word_code(wB) - 23) % 92
                    if not (0 <= bB <= 85):
                        continue
                    if not (bB + 3 < bA or bA + 3 < bB):
                        continue
                    cfgs.append({
                        'wold': wold, 'wnew': wnew, 'j': j, 'old': old,
                        'old_rank': old_rank, 'old_choices': olds,
                        'bA': bA, 'wB': wB, 'bB': bB,
                        'key_off': key_off, 'tA': Q.target_A(wnew, bA),
                        'tB': Q.target_B(wB, bB),
                    })
    return cfgs


def compact_cfg(cfg):
    return {
        'bA': cfg['bA'], 'bB': cfg['bB'], 'j': cfg['j'],
        'old': cfg['old'], 'old_rank': cfg['old_rank'],
        'old_choices': list(cfg['old_choices']),
        'wold': list(cfg['wold']), 'wnew': list(cfg['wnew']),
        'wB': list(cfg['wB']), 'key_off': cfg['key_off'],
        'tA': cfg['tA'], 'tB': cfg['tB'],
    }


def task_config(cfg):
    """Baseline + complete causal indicators for one config in a single pass."""
    C.install_guard()
    s = Q._build_grid_state(cfg)
    out = {'cfg': compact_cfg(cfg)}
    if not C.is_legal_state(s):
        out.update({'baseline': {'valid': False, 'reason': 'illegal_input'}})
        return out
    postA, resA = Q.model_step(s)
    key_abs = (1, st.M + cfg['key_off'])
    wr1 = Q.writers_on(resA, key_abs)
    acc1 = Q.accepted_role_info(resA)
    w_ok = any(r['actor'] == 1 and r['offset'] == cfg['bB'] and
               r['kind'] == 'ICR_B' and r['word'] == list(cfg['wB']) for r in acc1)
    key_post = int(postA['rows'][1][st.M + cfg['key_off']])
    key_pre = int(resA['X'][1][st.M + cfg['key_off']])
    base = {
        'legal_input': True, 'legal_postA': C.is_legal_state(postA),
        'status1': resA['status'],
        'writer_accepted': w_ok,
        'writers_on_key': wr1,
        'key_pre': key_pre, 'key_post': key_post,
        'key_changed': key_pre != key_post,
        'accepted_role_count_step1': len(acc1),
        'accepted_kinds_step1': dict(collections.Counter(r['kind'] for r in acc1)),
    }
    out['baseline'] = base
    if not (w_ok and len(wr1) == 1 and key_pre != key_post):
        base.update({'valid': False, 'reason': 'writer_not_unique_or_unchanged'})
        return out
    postB, resB = Q.model_step(postA)
    acc2 = Q.accepted_role_info(resB)
    readers = [r for r in acc2 if r['actor'] == 1 and r['offset'] == cfg['bA'] and
               r['kind'] == 'ICR_A' and r['word'] == list(cfg['wnew'])]
    tA = cfg['tA']
    tkey = (1, st.M + tA)
    tgt_pre = int(postA['rows'][tkey[0]][tkey[1]])
    tgt_post = int(postB['rows'][tkey[0]][tkey[1]])
    base.update({
        'legal_postB': C.is_legal_state(postB), 'status2': resB['status'],
        'reader_accepted': bool(readers),
        'reader_write_value': readers[0]['writes'][0]['value'] if readers else None,
        'downstream_target_pre': tgt_pre,
        'downstream_target_post': tgt_post,
        'downstream_target_changed': tgt_pre != tgt_post,
        'accepted_role_count_step2': len(acc2),
        'accepted_kinds_step2': dict(collections.Counter(r['kind'] for r in acc2)),
        'valid': bool(readers),
        'strong_changed_downstream': bool(readers and tgt_pre != tgt_post),
    })
    if not readers:
        base['reason'] = 'reader_not_accepted'
        return out
    # causal interventions (same definitions as R19 task_grid_causal)
    key = key_abs
    wident = (1, cfg['bB'], tuple(cfg['wB']), 'ICR_B')
    rident = (1, cfg['bA'], tuple(cfg['wnew']), 'ICR_A')
    postD, resD = Q.model_step(s, 'ICR', {wident})
    postD2, resD2 = Q.model_step(postD)
    postBr, resBr = Q.model_step(postA, 'ICR', {rident})
    sx = dict(postD, rows=postA['rows'])
    nx, resx = Q.model_step(sx) if C.is_legal_state(sx) else (None, None)
    sh = dict(postD, history=postA['history'])
    nh, resh = Q.model_step(sh) if C.is_legal_state(sh) else (None, None)
    rem_reader = [r for r in Q.accepted_role_info(resD2)
                  if r['actor'] == 1 and r['offset'] == cfg['bA'] and
                  r['kind'] == 'ICR_A' and r['word'] == list(cfg['wnew'])]
    x_reader = ([r for r in Q.accepted_role_info(resx)
                 if r['actor'] == 1 and r['offset'] == cfg['bA']] if resx else [])
    h_reader = ([r for r in Q.accepted_role_info(resh)
                 if r['actor'] == 1 and r['offset'] == cfg['bA']] if resh else [])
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
        nsv, resv = Q.model_step(sv)
        at_reader = [r for r in Q.accepted_role_info(resv)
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
            'target_changed_vs_baseline': int(nsv['rows'][tkey[0]][tkey[1]]) != tgt_post,
        })
    out['causal'] = {
        'writer_removal': {
            'key_changed': int(postD['rows'][key[0]][key[1]]) != int(postA['rows'][key[0]][key[1]]),
            'key_value': int(postD['rows'][key[0]][key[1]]),
            'reader_present': bool(rem_reader),
            'same_reader_present': bool(rem_reader),
            'target_value': int(postD2['rows'][tkey[0]][tkey[1]]),
            'target_changed_vs_baseline': int(postD2['rows'][tkey[0]][tkey[1]]) != tgt_post,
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
            'pre_target': tgt_pre, 'baseline_target': tgt_post,
            'removed_target': int(postBr['rows'][tkey[0]][tkey[1]]),
            'target_changed_vs_baseline': int(postBr['rows'][tkey[0]][tkey[1]]) != tgt_post,
            'legal': C.is_legal_state(postBr),
        },
        'native_calls': tuple(C.NATIVE_GUARD),
    }
    return out


def summarize(records):
    b = collections.Counter()
    c = collections.Counter()
    for rec in records:
        base = rec.get('baseline', {})
        b['total'] += 1
        if not base.get('legal_input', False):
            b['invalid'] += 1
            continue
        if not base.get('valid', False):
            b['invalid'] += 1
            b['reason_' + str(base.get('reason', 'invalid'))] += 1
            continue
        b['valid_exchange'] += 1
        b['legal_out'] += int(bool(base.get('legal_postA')) and bool(base.get('legal_postB')))
        b['strong_changed_downstream'] += int(bool(base.get('strong_changed_downstream')))
        ca = rec.get('causal')
        if not ca:
            continue
        c['contexts'] += 1
        wr = ca['writer_removal']
        c['writer_removal_key_changed'] += int(wr['key_changed'])
        c['writer_removal_reader_absent'] += int(not wr['same_reader_present'])
        c['writer_removal_target_changed'] += int(wr['target_changed_vs_baseline'])
        c['writer_removal_legal'] += int(wr['legal'])
        c['X_only_legal'] += int(ca['X_only']['legal'])
        c['X_only_reader_restored'] += int(any(
            x['kind'] == 'ICR_A' and x['word'] == rec['cfg']['wnew']
            for x in ca['X_only']['at_reader']))
        c['H_only_reader_restored'] += int(any(
            x['kind'] == 'ICR_A' and x['word'] == rec['cfg']['wnew']
            for x in ca['H_only']['at_reader']))
        c['reader_removal_target_changed'] += int(ca['reader_removal']['target_changed_vs_baseline'])
        c['reader_removal_legal'] += int(ca['reader_removal']['legal'])
        c['value_tests'] += len(ca['value_tests'])
        base_w = None
        # baseline reader write value from writer_removal? use baseline reader_write_value
        for vt in ca['value_tests']:
            if not vt.get('legal'):
                c['value_illegal'] += 1
                continue
            c['value_legal'] += 1
            changed_reader = (
                (not vt['same_reader_present']) or
                any(x['word'] != rec['cfg']['wnew'] or
                    x['write_key'] != rec['cfg']['tA'] or
                    x['write_value'] != base.get('reader_write_value')
                    for x in vt['reader_at_offset'])
            )
            c['value_changes_reader_state'] += int(changed_reader)
            c['value_changes_downstream_target'] += int(vt['target_changed_vs_baseline'])
            c['value_block_hole_reader_absent'] += int(
                vt['new_value'] == 3 and not vt['same_reader_present'])
    return dict(b), dict(c)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--archive', type=Path, default=C.ARCHIVE_DEFAULT)
    ap.add_argument('--workers', type=int, default=7)
    ap.add_argument('--replay-workers', type=int, default=5)
    ap.add_argument('--replay-out', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    if sha256_file(HERE / 'c_uh2_r19_independent_roles_material_exchange.py') != R19_SCRIPT_SHA:
        raise RuntimeError('R19 script SHA mismatch')
    if sha256_file(HERE / 'c_uh2_r19_independent_roles_material_exchange_result.json') != R19_RESULT_SHA:
        raise RuntimeError('R19 result SHA mismatch')
    if sha256_file(HERE / 'c_uh2_r18_dual_role_conflict_composition.py') != R18_SHA:
        raise RuntimeError('R18 script SHA mismatch')
    if sha256_file(HERE / 'c_uh2_r12_musc1_prototype.py') != R12_SHA:
        raise RuntimeError('R12 SHA mismatch')
    if sha256_file(HERE / 'c_uh2_mcl1_r9_core.py') != CORE_SHA:
        raise RuntimeError('core SHA mismatch')
    if sha256_file(HERE / 'd_r9_increment_result.json') != D_R9_SHA:
        raise RuntimeError('D R9 SHA mismatch')
    prior = json.loads((HERE / 'c_uh2_r19_independent_roles_material_exchange_result.json').read_bytes())
    cfgs = all_grid_configs()
    if len(cfgs) != 384:
        raise RuntimeError('full domain not 384')
    if any(cfg['j'] not in (0, 1) for cfg in cfgs):
        raise RuntimeError('unexpected changed position')
    if any(not (0 < cfg['old'] < 3) for cfg in cfgs):
        pass
    # Validate first-old subset matches audited _grid_configs structurally.
    first_cfgs = [c for c in cfgs if c['old_rank'] == 0]
    base_cfgs = Q._grid_configs()
    def key(cfg):
        return (tuple(cfg['wold']), tuple(cfg['wnew']), cfg['j'], cfg['old'],
                cfg['bA'], tuple(cfg['wB']), cfg['bB'])
    if [key(c) for c in first_cfgs] != [key(c) for c in base_cfgs]:
        raise RuntimeError('first-old subset mismatch with audited grid')
    archive = str(args.archive)
    # Start full R19 replay subprocess and run completion grid concurrently.
    replay_out = Path(args.replay_out)
    replay_out.parent.mkdir(parents=True, exist_ok=True)
    stdout_path = replay_out.with_suffix(replay_out.suffix + '.stdout')
    stderr_path = replay_out.with_suffix(replay_out.suffix + '.stderr')
    cmd = [sys.executable, str(HERE / 'c_uh2_r19_independent_roles_material_exchange.py'),
           '--archive', archive, '--workers', str(args.replay_workers),
           '--out', str(replay_out)]
    t0 = time.time()
    with open(stdout_path, 'w') as so, open(stderr_path, 'w') as se:
        proc = subprocess.Popen(cmd, stdout=so, stderr=se)
        with concurrent.futures.ProcessPoolExecutor(
                max_workers=args.workers, initializer=init_worker,
                initargs=(archive,)) as ex:
            records = list(ex.map(task_config, cfgs, chunksize=4))
        replay_rc = proc.wait()
    elapsed = time.time() - t0
    replay_actual_sha = sha256_file(replay_out) if replay_out.exists() else None
    replay = {
        'command': cmd, 'archive': archive, 'workers_replay': args.replay_workers,
        'workers_grid': args.workers, 'exit_code': replay_rc,
        'replay_output_sha256': replay_actual_sha,
        'expected_result_sha256': R19_RESULT_SHA,
        'byte_identical': replay_actual_sha == R19_RESULT_SHA,
        'replay_output_bytes': replay_out.stat().st_size if replay_out.exists() else None,
        'stdout_path': str(stdout_path), 'stderr_path': str(stderr_path),
        'stdout_bytes': stdout_path.stat().st_size,
        'stderr_bytes': stderr_path.stat().st_size,
        'elapsed_seconds_with_grid': round(elapsed, 3),
    }
    # Summaries and split by old rank
    all_base, all_causal = summarize(records)
    r0 = [r for r in records if r['cfg']['old_rank'] == 0]
    r1 = [r for r in records if r['cfg']['old_rank'] == 1]
    b0, c0 = summarize(r0)
    b1, c1 = summarize(r1)
    # Compare rank0 counts against audited R19 grid summaries (source-scope cross-check)
    prior_b = prior['summary']['isolated_grid_baseline']
    prior_c = prior['summary']['isolated_grid_causal']
    prior_match = {
        'baseline_total': prior_b['total'] == b0.get('total'),
        'baseline_valid': prior_b['valid_exchange'] == b0.get('valid_exchange'),
        'baseline_strong': prior_b['strong_changed_downstream'] == b0.get('strong_changed_downstream'),
        'causal_contexts': prior_c['contexts'] == c0.get('contexts'),
        'causal_writer_removal_reader_absent': prior_c['writer_removal_reader_absent'] == c0.get('writer_removal_reader_absent'),
        'causal_X_only_restored': prior_c['X_only_reader_restored'] == c0.get('X_only_reader_restored'),
        'causal_H_only_restored': prior_c['H_only_reader_restored'] == c0.get('H_only_reader_restored'),
        'causal_value_target_changed': prior_c['value_changes_downstream_target'] == c0.get('value_changes_downstream_target'),
    }
    native = []
    for rec in records:
        ca = rec.get('causal')
        if ca:
            native.extend(ca.get('native_calls', ()))
    out = {
        'schema': 'C_UH2_R19_COMPLETION_FULL_DYNAMIC_V1',
        'role': 'C R19 completion verification (no new candidate); pending D independent verification/A adjudication',
        'status': 'R19_COMPLETION_ZERO_NATIVE_SUBMITTED_FOR_D_VERIFICATION',
        'inputs': {
            'r19_script_sha256': R19_SCRIPT_SHA,
            'r19_result_sha256': R19_RESULT_SHA,
            'r18_script_sha256': R18_SHA,
            'r12_script_sha256': R12_SHA,
            'core_sha256': CORE_SHA,
            'd_r9_sha256': D_R9_SHA,
            'a_commit': '585471874056fd4da2fb03f06e20fb5436e1352c',
            'r19_commit': 'e7ec22fef3d679be41bde4097e7a5fde7ab8c599',
            'd_r19_commit': '061ad371edccec3e88ced0dc3bc63cf3f014e525',
        },
        'domain': {
            'definition': 'same structural grid as R19, both legal old values per source/position pair; no new predicates/roles/windows/material counts',
            'total_configs': len(cfgs),
            'first_old_configs': len(r0),
            'alternate_old_configs': len(r1),
            'old_values_per_structure': 2,
            'changed_positions': sorted(set(cfg['j'] for cfg in cfgs)),
            'first_old_matches_audited_grid': True,
        },
        'replay': replay,
        'summary': {
            'all_384_baseline': all_base,
            'all_384_causal': all_causal,
            'first_old_192_baseline': b0,
            'first_old_192_causal': c0,
            'alternate_old_192_baseline': b1,
            'alternate_old_192_causal': c1,
            'prior_first_old_summary_match': prior_match,
            'all_prior_matches': all(prior_match.values()),
            'native_calls': sorted(set(native)),
            'all_outputs_legal_baseline': all_base.get('legal_out') == all_base.get('valid_exchange'),
        },
        'records': records,
        'boundary': [
            'Completion only: audited R19 source/result files unchanged; no new predicates/roles/windows/material counts; no natural run/READY/old budget reuse.',
            'Replay output written to separate supplied path and compared byte SHA256 to audited R19 result; audited result file not overwritten.',
            '384 domain is complete both-old-values structural grid under fixed isolated template, not all legal machine states; all records are synthetic legal controls, not natural history.',
            'Dynamic indicators follow R19 definitions; reader state change and downstream target value change are separate counts; all negative/invalid outcomes reported.',
            'Source/D04 unresolved; Stage9/10 not passed.',
        ],
    }
    args.out.write_text(json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps({
        'replay': replay,
        'summary': out['summary'],
    }, ensure_ascii=False, sort_keys=True, indent=2))
    if replay_rc != 0 or not replay['byte_identical']:
        sys.exit(2)


if __name__ == '__main__':
    main()
