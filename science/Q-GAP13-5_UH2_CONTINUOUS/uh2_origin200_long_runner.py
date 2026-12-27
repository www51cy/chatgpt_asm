#!/usr/bin/env python3
"""D/user-gated UH2 original-root long runner (max 68488 native transitions).

v5 partial remediation after D v4 static audit: separates D admission content
from carrier commit (d_admission_commit) and binds D audit-report blob at prior
d_audit_commit; fixed global claim under host /var/tmp; failure receipts use
sibling and host fallbacks when primary create fails; quarantine/mirror logical
and allocated bytes included in storage accounting. Still no cross-host claim,
no authenticated publisher identity, no remote-loss failover, and no real
authority acceptance => BLOCKED_NOT_ADMITTED; no native call.
"""
if not __debug__:
    raise RuntimeError('assertions required')
from pathlib import Path
import gzip, hashlib, json, os, re, shutil, socket, subprocess, sys, time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
SRC = ROOT / 'bases/U1-R/src'
ROOT_GZ = ROOT / 'artifacts/U1_R_UNIFIED/unified_history_v2/uh2_origin200_root.json.gz'
GLOBAL_CLAIM_PATH = Path('/var/tmp/uh2_origin200_global_one_shot_claim.json')
ROOT_SHA = 'e941beb38a11d2e982d01ee6ea7f766b7c52b25b011717a77772fbbd7309c75e'
ROOT_GZ_SHA = 'fecfe43a156bd41a37630eea64c791fb15fcaf2c9a334ff90fb0e7f60a179a5f'
RUNNER_SCHEMA = 'u1r-uh2-origin200-long-runner-v1'
D_SCHEMA = 'u1r-uh2-origin200-d-admission-v1'
D_DECISION = 'ADMIT_UH2_ORIGIN200_LONG_68488'
U_SCHEMA = 'u1r-uh2-origin200-user-authorization-v1'
BUDGET = 68488
SEGMENT_SIZE = 128
CAPS = {'attempt': 4096, 'event': 65536, 'boundary': 16384, 'verified': 4096}
STORAGE_BOUND = 9546563584
RESERVE = 2 << 30
PATH_KEYS = ('archive_root', 'remote_archive_root', 'claim_file', 'remote_claim_file', 'result_file', 'global_claim_file')
FROZEN = {
    'bases/U1-R/src/u1r/__init__.py': 'c359377aab7371acfc99ce37dd5cdca28d90ddfbf7d38600a543c7679633b686',
    'bases/U1-R/src/u1r/state.py': 'aa20dec2b941997ad3fd67b4aa14b88fe9a32c3e08f2a459c3900dd8a221e1c9',
    'bases/U1-R/src/u1r/physics.py': '2814b5ae1523ec64feb053beef6c67d6b6bf9040f8ecdeda04dab9e5d999c1ca',
    'bases/U1-R/src/u1r/relations.py': '431f3f6e51f93496fbaab65633b286a5345ba695ee580feb408c70097df24eeb',
    'bases/U1-R/src/u1r/resources.py': '64ea91b41d8c6b044f673a1301c47c1e373817f52363d9bd6e211f550929ce59',
    'bases/U1-R/src/u1r/transition.py': 'fde052e5802c4b6ae91d1b385fe8557b4ab693182412fafac5348d9cd0f28a05',
    'bases/U1-R/src/u1r/observe.py': 'ff3adbdb87454ca6c39cc388e3f7b37060b46d4fd0b736d73531a17118d377f4',
    'bases/U1-R/src/u1r/unified_basis_v1.py': '6d29d53d905734f4f379a0689808b459194c6fc67f24e670eddce5088fb8d63c',
    'bases/U1-R/src/u1r/combination_v1.py': '6b4306a8b3297bad335e204a4c8f136bee9ee592dd06345f3fd7b542bfcfec18',
    'bases/U1-R/src/u1r/unified_history_v2.py': '1802885ae7852492173330d3d039b6ac8072274417b3a0c2356510bd50d5f9e3',
    'artifacts/U1_R_UNIFIED/unified_history_v2/uh2_origin200_root.json.gz': ROOT_GZ_SHA,
    'science/Q-GAP13-5_UH2_CONTINUOUS/uh2_lifecycle_observer.py': '4c5647f68bdf06acdac658c46fe32d6e919dd43b255083dd9c607b58bd506f9e',
    'science/Q-GAP13-5_UH2_CONTINUOUS/uh2_segment_archive.py': 'ee683b473fe8a5aea755364754f250daaee0272818c95a41e6f66e51b1b48a4e',
}

def sha(b): return hashlib.sha256(b).hexdigest()
def canon(x): return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
def read(p): return json.loads(Path(p).read_text())
def refusal(msg): raise SystemExit('REFUSED: ' + msg)
def actual_host_identity():
    host = socket.gethostname()
    try:
        mid = Path('/etc/machine-id').read_text().strip()
    except Exception:
        mid = ''
    return host if not mid else host + ':' + sha(mid.encode())[:16]

def git_bytes(*args):
    r = subprocess.run(['git', '-C', str(ROOT)] + list(args), capture_output=True)
    if r.returncode != 0:
        raise ValueError('git check failed: ' + ' '.join(args))
    return r.stdout

def git_commit_exists(rev):
    if not re.fullmatch(r'[0-9a-f]{40}', str(rev)): return False
    r = subprocess.run(['git', '-C', str(ROOT), 'cat-file', '-t', str(rev)], capture_output=True)
    return r.returncode == 0 and r.stdout.strip() == b'commit'

def git_is_ancestor(a, b):
    r = subprocess.run(['git', '-C', str(ROOT), 'merge-base', '--is-ancestor', str(a), str(b)])
    return r.returncode == 0

def git_blob_at(commit, rel):
    return git_bytes('show', f'{commit}:{rel}')

def rel_inside_root(p):
    p = Path(p).resolve()
    try:
        rel = p.relative_to(ROOT.resolve())
    except ValueError:
        raise ValueError('authority file must be committed under repository root: ' + str(p))
    return p, str(rel).replace(os.sep, '/')

def check_static():
    if not __debug__: refusal('assertions required')
    for rel, h in FROZEN.items():
        p = ROOT / rel
        if not p.is_file() or sha(p.read_bytes()) != h:
            refusal('frozen lock mismatch ' + rel)
    if sha(ROOT_GZ.read_bytes()) != ROOT_GZ_SHA: refusal('root gzip SHA mismatch')
    cp = gzip.decompress(ROOT_GZ.read_bytes())
    if sha(cp) != ROOT_SHA: refusal('root canonical SHA mismatch')
    sys.path.insert(0, str(SRC))
    from u1r import unified_history_v2 as uh, state as st
    w = uh.restore_uh2(cp)
    if w.checkpoint() != cp: refusal('root checkpoint not canonical')
    if w.base.tick != 0 or w.base.cursor != 0 or len(w.base.tape) != BUDGET:
        refusal('root tick/cursor/tape length mismatch')
    if any(t == st.ABSENT for t in w.base.tape): refusal('root tape has ABSENT')
    if w.history != w.base.rows: refusal('root history not equal rows')
    return dict(root_sha256=ROOT_SHA, root_gzip_sha256=ROOT_GZ_SHA,
                tick=w.base.tick, cursor=w.base.cursor, tape_tokens=len(w.base.tape),
                profile=w.base.profile, budget=BUDGET, segment_size=SEGMENT_SIZE,
                caps=CAPS, storage_bound_bytes=STORAGE_BOUND, reserve_bytes=RESERVE,
                runner_sha256=sha(Path(__file__).read_bytes()),
                archive_interface_sha256=FROZEN['science/Q-GAP13-5_UH2_CONTINUOUS/uh2_segment_archive.py'],
                host_identity=actual_host_identity())

def check_bound_paths(d, args):
    paths = d.get('paths')
    if type(paths) is not dict or set(paths) != set(PATH_KEYS): raise ValueError('D paths schema')
    got = dict(archive_root=str(Path(args.archive_root).resolve()),
               remote_archive_root=str(Path(args.remote_archive_root).resolve()),
               claim_file=str(Path(args.claim_file).resolve()),
               remote_claim_file=str(Path(args.remote_claim_file).resolve()),
               result_file=str(Path(args.result_file).resolve()),
               global_claim_file=str(Path(GLOBAL_CLAIM_PATH).resolve()))
    if paths != got: raise ValueError('D bound paths do not match exact CLI resolved paths')
    if len({paths['archive_root'], paths['remote_archive_root'], paths['claim_file'], paths['remote_claim_file'], paths['result_file'], paths['global_claim_file']}) != 6:
        raise ValueError('bound paths must all be distinct')
    return paths

def validate_authority(d_path, u_path, host_identity, user_authorization_commit, d_admission_commit):
    check_static()
    dp = Path(d_path); up = Path(u_path)
    if not dp.is_file() or not up.is_file(): refusal('D and user files required')
    try:
        dp, drel = rel_inside_root(dp); up, urel = rel_inside_root(up)
        d = read(dp); u = read(up)
    except Exception as exc:
        refusal('authority source/path error: ' + str(exc))
    runner_sha = sha(Path(__file__).read_bytes())
    archive_sha = FROZEN['science/Q-GAP13-5_UH2_CONTINUOUS/uh2_segment_archive.py']
    host_actual = actual_host_identity()
    if host_identity != host_actual: refusal('CLI host identity != actual host')
    if d.get('schema') != D_SCHEMA or d.get('decision') != D_DECISION: refusal('D schema/decision mismatch')
    if d.get('runner_sha256') != runner_sha: refusal('D runner binding mismatch')
    if d.get('root_sha256') != ROOT_SHA: refusal('D root binding mismatch')
    if d.get('archive_interface_sha256') != archive_sha: refusal('D archive interface mismatch')
    if d.get('budget_transitions') != BUDGET or d.get('segment_size') != SEGMENT_SIZE: refusal('D budget/segment mismatch')
    if not git_commit_exists(d.get('reviewed_commit')) or not git_commit_exists(d.get('d_audit_commit')) or not git_commit_exists(d_admission_commit):
        refusal('D/admission commit does not exist in repository')
    if d['reviewed_commit'] == d['d_audit_commit']: refusal('D audit commit must follow reviewed commit')
    if not git_is_ancestor(d['reviewed_commit'], d['d_audit_commit']): refusal('D audit commit not descendant of reviewed commit')
    if not git_is_ancestor(d['d_audit_commit'], d_admission_commit) or d_admission_commit == d['d_audit_commit']:
        refusal('D admission commit must follow d_audit_commit')
    if git_blob_at(d_admission_commit, drel) != dp.read_bytes(): refusal('D admission file not identical to committed blob at d_admission_commit')
    report_path = d.get('d_audit_report_path'); report_sha = d.get('d_audit_report_sha256')
    if type(report_path) is not str or type(report_sha) is not str: refusal('D audit report path/hash missing')
    try:
        report_rel = str(Path(report_path).resolve().relative_to(ROOT.resolve())).replace(os.sep, '/')
    except Exception:
        refusal('D audit report path outside repo')
    if sha(git_blob_at(d['d_audit_commit'], report_rel)) != report_sha:
        refusal('D audit report blob/hash mismatch at d_audit_commit')
    if git_blob_at(d['reviewed_commit'], 'science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py') != Path(__file__).read_bytes():
        refusal('runner blob at reviewed_commit != running file')
    if git_blob_at(d['reviewed_commit'], 'science/Q-GAP13-5_UH2_CONTINUOUS/uh2_segment_archive.py') != (ROOT / 'science/Q-GAP13-5_UH2_CONTINUOUS/uh2_segment_archive.py').read_bytes():
        refusal('archive blob at reviewed_commit mismatch')
    if sha(git_blob_at(d['reviewed_commit'], 'artifacts/U1_R_UNIFIED/unified_history_v2/uh2_origin200_root.json.gz')) != ROOT_GZ_SHA:
        refusal('root blob at reviewed_commit mismatch')
    if type(d.get('host_identity')) is not str or d['host_identity'] != host_actual: refusal('D host identity != actual host')
    if type(d.get('run_id')) is not str or not re.fullmatch(r'[A-Za-z0-9._-]{8,128}', d['run_id']): refusal('D run_id invalid')
    if d.get('caps') != CAPS or d.get('storage_bound_bytes') != STORAGE_BOUND: refusal('D caps/storage mismatch')
    if d.get('one_shot') is not True or d.get('no_retry') is not True: refusal('D one-shot/no-retry missing')
    if type(d.get('paths')) is not dict or set(d['paths']) != set(PATH_KEYS): refusal('D paths missing')
    if d['paths'].get('global_claim_file') != str(GLOBAL_CLAIM_PATH.resolve()): refusal('D global claim path mismatch')
    # User authorization must be a later committed blob and bind D bytes, paths, run id and runner.
    if not git_commit_exists(user_authorization_commit): refusal('user authorization commit does not exist')
    if not git_is_ancestor(d_admission_commit, user_authorization_commit) or user_authorization_commit == d_admission_commit: refusal('user commit not descendant of D admission commit')
    if git_blob_at(user_authorization_commit, urel) != up.read_bytes(): refusal('user file not identical to committed blob')
    if git_blob_at(user_authorization_commit, 'science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py') != Path(__file__).read_bytes():
        refusal('runner changed after D reviewed commit')
    if u.get('schema') != U_SCHEMA or u.get('authorized') is not True: refusal('user schema/authorization missing')
    if u.get('runner_sha256') != runner_sha or u.get('root_sha256') != ROOT_SHA: refusal('user runner/root mismatch')
    if u.get('d_admission_sha256') != sha(dp.read_bytes()): refusal('user D-admission hash mismatch')
    if u.get('budget_transitions') != BUDGET or u.get('host_identity') != host_actual: refusal('user budget/host mismatch')
    if u.get('one_shot') is not True or u.get('no_retry') is not True: refusal('user one-shot/no-retry missing')
    if u.get('run_id') != d['run_id'] or u.get('paths') != d['paths']: refusal('user run_id/paths mismatch')
    scope = str(u.get('scope', ''))
    if 'UH2' not in scope or '68488' not in scope: refusal('user scope missing UH2/68488')
    return d, u, sha(dp.read_bytes()), sha(up.read_bytes()), runner_sha

def create_claim(path, payload):
    p = Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(str(p), os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try: os.write(fd, payload); os.fsync(fd)
    finally: os.close(fd)
    dfd = os.open(str(p.parent), os.O_RDONLY | os.O_DIRECTORY)
    try: os.fsync(dfd)
    finally: os.close(dfd)
    return sha(p.read_bytes())

def checked_bytes(kind, payload):
    if type(payload) is not bytes: payload = canon(payload)
    if len(payload) > CAPS[kind]:
        raise ValueError(f'{kind} bytes {len(payload)} exceed cap {CAPS[kind]}')
    return payload

def gz(b): return gzip.compress(b, compresslevel=6, mtime=0)

def persist_oversize_quarantine(qdir, label, data, archive_mod):
    chunks = max(1, (len(data) + archive_mod.CAP - 1) // archive_mod.CAP)
    names = []; total = 0
    for k in range(chunks):
        chunk = data[k*archive_mod.CAP:(k+1)*archive_mod.CAP]
        nm = f'{label}.chunk_{k:05d}.bin'; archive_mod.persist(qdir / nm, chunk); names.append(nm); total += len(chunk)
    meta = canon(dict(label=label, total_bytes=len(data), sha256=sha(data), chunks=names))
    archive_mod.persist(qdir / (label + '.manifest.json'), meta); total += len(meta)
    return total, meta

def mirror_segment(local, remote, n, archive_mod):
    src = archive_mod.segpath(local, n); dst = archive_mod.segpath(remote, n)
    archive_mod.mkdir(dst); total = 0
    for p in sorted(src.iterdir()):
        b = archive_mod.read(p); archive_mod.persist(dst / p.name, b); total += len(b)
    return total

def check_resources(local, remote, total_bytes=0):
    remain = STORAGE_BOUND - total_bytes
    if remain < 0: raise RuntimeError('storage bound exceeded before call')
    need = remain + RESERVE
    if shutil.disk_usage(local.parent).free < need or shutil.disk_usage(remote.parent).free < need:
        raise RuntimeError('disk free below remaining storage bound + reserve')

def allocated_tree_bytes(paths):
    total = 0
    for root in paths:
        root = Path(root)
        if not root.exists(): continue
        for p in root.rglob('*'):
            if p.is_file(): total += p.stat().st_blocks * 512
    return total

def persist_failure_receipt(result, result_obj):
    errors = []
    candidates = [result, result.with_name(result.name + '.FAILURE_FALLBACK.json'),
                  Path('/var/tmp') / (result.name + '.UH2_FAILURE_UNCERTAIN.json')]
    data = None
    out = None
    for idx, target in enumerate(candidates):
        obj = dict(result_obj)
        if errors: obj['receipt_write_errors'] = list(errors)
        try:
            create_claim(target, canon(obj) + b'\n')
            return str(target), errors
        except Exception as exc:
            errors.append(dict(target=str(target), error=type(exc).__name__, message=str(exc)))
    raise RuntimeError('failure receipt could not be persisted: ' + json.dumps(errors))

def run_authorized(args, step_fn=None):
    d, u, dsha, usha, runner_sha = validate_authority(args.d_admission_file, args.user_authorization_file, args.host_identity, args.user_authorization_commit, args.d_admission_commit)
    local = Path(args.archive_root).resolve(); remote = Path(args.remote_archive_root).resolve()
    claim_l = Path(args.claim_file).resolve(); claim_r = Path(args.remote_claim_file).resolve()
    result = Path(args.result_file).resolve()
    try:
        check_bound_paths(d, args)
    except Exception as exc:
        refusal(str(exc))
    if local.exists() or remote.exists() or claim_l.exists() or claim_r.exists() or result.exists() or GLOBAL_CLAIM_PATH.exists():
        refusal('archive/claim/result/global-claim path already exists (no retry)')
    if not remote.parent.exists(): refusal('remote root parent missing')
    try:
        check_resources(local, remote, 0)
    except Exception as exc:
        refusal(str(exc))
    attempt_count = 0; completed = 0; fields = 0; local_bytes = 0; mirror_bytes = 0; total_bytes = 0; allocated_bytes = 0
    result_obj = dict(schema='u1r-uh2-origin200-long-result-v1', state='FAILED', executed=False,
                      runner_sha256=runner_sha, d_admission_sha256=dsha, user_authorization_sha256=usha,
                      budget_transitions=BUDGET, host_identity=actual_host_identity(), run_id=d['run_id'],
                      claim_global_sha256=None, claim_local_sha256=None, claim_remote_sha256=None,
                      attempt_count=0, completed=0)
    try:
        claims = dict(schema='u1r-uh2-origin200-long-claim-v1',
                      state='DURABLY_CLAIMED_BEFORE_FIRST_CALL', timestamp_unix=time.time(),
                      runner_sha256=runner_sha, d_admission_sha256=dsha, user_authorization_sha256=usha,
                      root_sha256=ROOT_SHA, budget_transitions=BUDGET, host_identity=actual_host_identity(),
                      run_id=d['run_id'], bound_paths=d['paths'], one_shot_consumed=True,
                      no_retry_after_interruption=True)
        payload = canon(claims) + b'\n'
        gsha = create_claim(GLOBAL_CLAIM_PATH, payload); result_obj['claim_global_sha256'] = gsha
        lsha = create_claim(claim_l, payload); result_obj['claim_local_sha256'] = lsha
        rsha = create_claim(claim_r, payload); result_obj['claim_remote_sha256'] = rsha
        archive_mod = __import__('uh2_segment_archive')
        from u1r import unified_history_v2 as uh
        if step_fn is None: step_fn = uh.step_uh2
        root_gz = ROOT_GZ.read_bytes()
        w, head0 = archive_mod.begin(local, root_gz, ROOT_SHA, SEGMENT_SIZE)
        wr, head0r = archive_mod.begin(remote, root_gz, ROOT_SHA, SEGMENT_SIZE)
        if head0 != head0r: raise RuntimeError('local/remote identity mismatch')
        tracker = archive_mod.Lifecycle('LONG_RUN', w.base.rows)
        head = head0; n = 0; start = 0; first = None; entries = {}
        for i in range(1, BUDGET + 1):
            if i == 1 or (i - 1) % SEGMENT_SIZE == 0:
                n = (i - 1) // SEGMENT_SIZE + 1
                dseg = archive_mod.segpath(local, n); archive_mod.mkdir(dseg)
                start = i; first = sha(w.checkpoint()); entries = {}
            check_resources(local, remote, total_bytes)
            attempt = dict(before=w.digest(), before_checkpoint_sha256=sha(w.checkpoint()), state='ABOUT_TO_CALL_NO_RETRY', step=i)
            ab = checked_bytes('attempt', canon(attempt))
            archive_mod.persist(dseg / archive_mod.name('attempt', i), ab)
            local_bytes += len(ab); total_bytes += len(ab); attempt_count += 1
            before_w = w
            after, event = step_fn(before_w)
            event_raw = canon(event); boundary_raw = after.checkpoint()
            event_file = gz(event_raw); boundary_file = gz(boundary_raw)
            try:
                checked_bytes('event', event_file); checked_bytes('boundary', boundary_file)
            except ValueError:
                qdir = result.parent / 'QUARANTINE'; qdir.mkdir(parents=True, exist_ok=True)
                qb1, _ = persist_oversize_quarantine(qdir, f'event_{i:05d}', event_file, archive_mod)
                qb2, _ = persist_oversize_quarantine(qdir, f'boundary_{i:05d}', boundary_file, archive_mod)
                local_bytes += qb1 + qb2; total_bytes += qb1 + qb2
                raise
            archive_mod.persist(dseg / archive_mod.name('event', i), event_file)
            archive_mod.persist(dseg / archive_mod.name('boundary', i), boundary_file)
            local_bytes += len(event_file) + len(boundary_file); total_bytes += len(event_file) + len(boundary_file)
            verified = dict(checkpoint_sha256=sha(boundary_raw), event_sha256=sha(event_raw), step=i, world_digest=after.digest())
            vb = checked_bytes('verified', canon(verified))
            unit = {'attempt': ab, 'event': event_file, 'boundary': boundary_file, 'verified': vb}
            verified_after, mfields = archive_mod.check_unit(before_w, i, unit, tracker)
            if verified_after.checkpoint() != after.checkpoint(): raise RuntimeError('verified after mismatch')
            archive_mod.persist(dseg / archive_mod.name('verified', i), vb)
            local_bytes += len(vb); total_bytes += len(vb); fields += mfields; completed = i; w = after
            for kind in archive_mod.KINDS:
                entries[archive_mod.name(kind, i)] = archive_mod.info(unit[kind], kind)
            if i % SEGMENT_SIZE == 0 or i == BUDGET:
                image = archive_mod.close_image(n, start, i, head, ROOT_SHA, first, sha(w.checkpoint()), entries)
                cb = canon(image)
                archive_mod.persist(dseg / 'CLOSE.json', cb); local_bytes += len(cb); total_bytes += len(cb); head = sha(cb)
                seg_logical = sum(archive_mod.read(p).__len__() for p in dseg.iterdir() if p.is_file())
                if total_bytes + seg_logical > STORAGE_BOUND: raise RuntimeError('mirror would exceed storage bound')
                mbytes = mirror_segment(local, remote, n, archive_mod); mirror_bytes += mbytes; total_bytes += mbytes
                allocated_bytes = allocated_tree_bytes([local, remote])
                if total_bytes > STORAGE_BOUND or allocated_bytes > STORAGE_BOUND:
                    raise RuntimeError('storage bound exceeded (logical or allocated)')
        check_resources(local, remote, total_bytes)
        local_audit = archive_mod.audit(local, ROOT_SHA, BUDGET, head)
        remote_audit = archive_mod.audit(remote, ROOT_SHA, BUDGET, head)
        if local_audit != remote_audit: raise RuntimeError('local/remote audit mismatch')
        result_obj.update(state='PASS_UH2_ORIGIN200_LONG_68488', executed=True,
                          completed=completed, attempt_count=attempt_count, fields=fields,
                          close_head=head, end_checkpoint_sha256=local_audit['end_checkpoint_sha256'],
                          local_audit=local_audit, remote_audit=remote_audit,
                          local_bytes=local_bytes, mirror_bytes=mirror_bytes, total_bytes=total_bytes, allocated_bytes=allocated_bytes,
                          budget_exhausted=True)
        create_claim(result, canon(result_obj) + b'\n')
        print(json.dumps({'state': result_obj['state'], 'completed': completed}, sort_keys=True))
    except Exception as exc:
        result_obj.update(state='FAILED', executed=False, error=str(exc), error_type=type(exc).__name__,
                          completed=completed, attempt_count=attempt_count,
                          local_bytes=local_bytes, mirror_bytes=mirror_bytes, total_bytes=total_bytes,
                          allocated_bytes=allocated_bytes)
        try:
            receipt_path, receipt_errors = persist_failure_receipt(result, result_obj)
            result_obj['failure_receipt_path'] = receipt_path
        except Exception as receipt_exc:
            raise RuntimeError('fatal: ' + str(exc) + '; failure receipt persistence failed: ' + str(receipt_exc))
        raise SystemExit(2)

def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description='UH2 origin200 long runner (D/user gated; no implicit execution)')
    ap.add_argument('--preflight-only', action='store_true')
    ap.add_argument('--validate-authority-only', action='store_true')
    ap.add_argument('--execute-after-d-admission', action='store_true')
    ap.add_argument('--d-admission-file'); ap.add_argument('--user-authorization-file')
    ap.add_argument('--user-authorization-commit'); ap.add_argument('--d-admission-commit')
    ap.add_argument('--archive-root'); ap.add_argument('--remote-archive-root')
    ap.add_argument('--claim-file'); ap.add_argument('--remote-claim-file')
    ap.add_argument('--result-file'); ap.add_argument('--host-identity')
    args = ap.parse_args(argv)
    if args.preflight_only:
        if len(sys.argv) > 2: refusal('preflight-only takes no other arguments')
        forbidden = []
        def guard(frame, event, arg):
            if event != 'call' or '/u1r/' not in frame.f_code.co_filename.replace('\\', '/'):
                return
            n = frame.f_code.co_name
            if n.startswith(('step', 'advance', 'evolve', '_evolve', 'prepare')) or n in ('_successor', 'physical', '_physical'):
                forbidden.append(n); raise RuntimeError('native forbidden: ' + n)
        sys.setprofile(guard)
        try: info = check_static()
        finally: sys.setprofile(None)
        if forbidden: refusal('native preflight call')
        info['native_calls'] = 0
        print(canon(info).decode()); return 0
    if args.validate_authority_only:
        d, u, dsha, usha, rsha = validate_authority(args.d_admission_file, args.user_authorization_file, args.host_identity, args.user_authorization_commit, args.d_admission_commit)
        print(canon(dict(valid=True, d_admission_sha256=dsha, user_authorization_sha256=usha, runner_sha256=rsha)).decode()); return 0
    if not args.execute_after_d_admission: refusal('explicit --preflight-only or --execute-after-d-admission required')
    need = ['d_admission_file', 'user_authorization_file', 'd_admission_commit', 'user_authorization_commit', 'archive_root', 'remote_archive_root', 'claim_file', 'remote_claim_file', 'result_file', 'host_identity']
    if any(not getattr(args, n) for n in need): refusal('missing execute binding argument')
    run_authorized(args); return 0

if __name__ == '__main__':
    main()
