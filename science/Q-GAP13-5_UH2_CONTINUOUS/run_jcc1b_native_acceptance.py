#!/usr/bin/env python3
"""Dormant one-shot JCC1b native acceptance runner. Refuses unless locked D admission and user authorization files bind this prereg/executor; no run has been executed in this commit."""
import hashlib, json, os, pathlib, platform, re, sys, time
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREREG = HERE / 'jcc1b_native_acceptance_prereg_v1.json'
INIT = HERE / 'jcc1b_absent10_prestart_d_verified.json'
CLAIM = HERE / 'JCC1B_NATIVE_ONE_SHOT_CLAIM.json'

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def eq(a, b, label):
    if a != b:
        raise AssertionError('%s: actual=%r expected=%r' % (label, a, b))

def main():
    if len(sys.argv) != 7 or sys.argv[2] != '--execute-after-d-admission' or sys.argv[3] != '--d-admission-file' or sys.argv[5] != '--user-authorization-file':
        raise SystemExit('REFUSED: usage OUT --execute-after-d-admission --d-admission-file D --user-authorization-file U')
    out_path = pathlib.Path(sys.argv[1]); d_path = pathlib.Path(sys.argv[4]); u_path = pathlib.Path(sys.argv[6])
    prereg_sha = sha(PREREG)
    d = json.loads(PREREG.read_text())
    runner_sha = sha(pathlib.Path(__file__))
    eq(d.get('schema'), 'u1r-uh2-jcc1b-native-acceptance-prereg-v1', 'prereg schema')
    eq(d.get('status'), 'PREREGISTERED_NOT_AUTHORIZED_NO_RUN', 'prereg status')
    eq(d.get('locked_runner_sha256'), runner_sha, 'locked runner sha')
    eq(d.get('host_lock', {}).get('hostname'), platform.node(), 'hostname lock')
    eq(d.get('host_lock', {}).get('python_executable'), sys.executable, 'python executable lock')
    eq(d.get('host_lock', {}).get('python_version'), sys.version, 'python version lock')
    eq(d.get('initial_checkpoint', {}).get('file'), str(INIT.relative_to(ROOT)), 'initial checkpoint path')
    eq(sha(INIT), d['initial_checkpoint']['file_sha256'], 'initial checkpoint file sha')
    if hashlib.sha256((ROOT / d['analysis_evidence']['path']).read_bytes()).hexdigest() != d['analysis_evidence']['sha256']:
        raise SystemExit('REFUSED: analysis evidence sha mismatch')
    for rel, h in d['frozen_files'].items():
        if sha(ROOT / rel) != h:
            raise SystemExit('REFUSED: frozen file mismatch ' + rel)
    for rel, h in d['analysis_locked_files'].items():
        if sha(ROOT / rel) != h:
            raise SystemExit('REFUSED: analysis locked file mismatch ' + rel)
    if not d_path.is_file() or not u_path.is_file():
        raise SystemExit('REFUSED: D admission and user authorization files required')
    adm = json.loads(d_path.read_text()); user = json.loads(u_path.read_text())
    if not (adm.get('schema') == 'u1r-uh2-jcc1b-d-admission-v1'
            and adm.get('decision') == 'ADMIT_JCC1B_NATIVE_10'
            and adm.get('prereg_sha256') == prereg_sha
            and adm.get('executor_sha256') == runner_sha
            and re.fullmatch(r'[0-9a-f]{40}', str(adm.get('d_audit_commit', '')))
            and 'JCC1b' in str(adm.get('scope', '')) and '10' in str(adm.get('scope', ''))):
        raise SystemExit('REFUSED: D admission does not bind JCC1b-10/prereg/executor')
    if not (user.get('schema') == 'u1r-uh2-jcc1b-user-authorization-v1'
            and user.get('authorized') is True
            and user.get('budget_transitions') == 10
            and user.get('prereg_sha256') == prereg_sha
            and 'JCC1b' in str(user.get('scope', '')) and '10' in str(user.get('scope', ''))):
        raise SystemExit('REFUSED: user authorization missing')
    if CLAIM.exists() or out_path.exists():
        raise SystemExit('REFUSED: one-shot claim or result already exists (no retry)')
    claim = {'schema': 'u1r-uh2-jcc1b-one-shot-claim-v1', 'state': 'DURABLY_CLAIMED_BEFORE_FIRST_CALL',
             'timestamp_unix': time.time(), 'prereg_sha256': prereg_sha, 'executor_sha256': runner_sha,
             'candidate': 'JCC1b_W4_synced_H', 'budget_transitions': 10, 'one_shot_consumed': True,
             'no_retry_after_interruption': True, 'result_file': out_path.name}
    payload = (json.dumps(claim, sort_keys=True, indent=2) + '\n').encode()
    fd = os.open(str(CLAIM), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try:
        os.write(fd, payload); os.fsync(fd)
    finally:
        os.close(fd)
    dfd = os.open(str(HERE), os.O_RDONLY)
    try:
        os.fsync(dfd)
    finally:
        os.close(dfd)
    sys.path.insert(0, str(ROOT / 'bases/U1-R/src'))
    from u1r import unified_history_v2 as uh
    chain = d['predicted_boundary_chain']
    out = {'schema': 'u1r-uh2-jcc1b-native-acceptance-result-v1', 'prereg_sha256': prereg_sha,
           'executor_sha256': runner_sha, 'one_shot_claim_sha256': sha(CLAIM), 'state': 'FAILED',
           'executed': False, 'steps': [], 'budget_transitions': 10}
    w = uh.restore_uh2(INIT.read_bytes())
    eq(w.digest(), d['initial_checkpoint']['world_digest'], 'initial digest')
    try:
        for i in range(10):
            before = w.digest()
            a, e = uh.step_uh2(w)
            eq(e['before'], before, 'step%d before' % i)
            eq(e['after'], a.digest(), 'step%d after' % i)
            eq(a.digest(), chain['boundary_world_digests'][i + 1], 'step%d boundary digest' % i)
            eq(e['charged_cost'], chain['requested_costs'][i], 'step%d charged cost' % i)
            eq(e['requested_cost'], chain['requested_costs'][i], 'step%d requested cost' % i)
            eq(e['status'], 'COMMIT', 'step%d status' % i)
            eq(a.image(), chain['boundary_images'][i + 1], 'step%d complete boundary image' % i)
            eq(a.checkpoint(), uh.checkpoint_uh2(uh.restore_uh2(uh.checkpoint_uh2(a))), 'step%d checkpoint roundtrip' % i)
            out['steps'].append({'step': i + 1, 'before': before, 'after': a.digest(),
                                 'charged_cost': e['charged_cost'], 'requested_cost': e['requested_cost'],
                                 'status': e['status'], 'relation_changes': e.get('relation_changes'),
                                 'input_changes': e.get('input_changes'), 'age_releases': e.get('age_releases'),
                                 'gate': e.get('gate'), 'committed_writes': e.get('committed_writes')})
            w = a
        eq(w.digest(), d['predicted_endpoint']['world_digest'], 'endpoint digest')
        eq(w.digest(), chain['boundary_world_digests'][10], 'endpoint chain digest')
        eq(sha(pathlib.Path(w.checkpoint())) if False else hashlib.sha256(w.checkpoint()).hexdigest(), d['predicted_endpoint']['checkpoint_sha256'], 'endpoint checkpoint sha')
        eq(w.base.tick, 10, 'endpoint tick'); eq(w.base.cursor, 10, 'endpoint cursor'); eq(w.base.credit, 12527, 'endpoint credit')
        out.update({'state': 'PASS_JCC1B_NATIVE_10', 'executed': True, 'total_calls': 10,
                    'endpoint_world_digest': w.digest(), 'endpoint_checkpoint_sha256': hashlib.sha256(w.checkpoint()).hexdigest()})
    except Exception as exc:
        out.update({'state': 'FAILED_STOPPED_NO_RETRY', 'error': str(exc), 'error_type': type(exc).__name__,
                    'completed_steps': len(out['steps'])})
        out_path.write_text(json.dumps(out, sort_keys=True, indent=2) + '\n')
        raise SystemExit(2)
    out_path.write_text(json.dumps(out, sort_keys=True, indent=2) + '\n')

if __name__ == '__main__':
    main()
