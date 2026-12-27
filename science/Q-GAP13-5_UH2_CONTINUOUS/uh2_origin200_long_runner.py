#!/usr/bin/env python3
"""D/user-gated UH2 original-root long runner (68488 native transitions max).

No authority file present -> refuses without claiming or calling a machine.
The execute route requires exact D admission + user authorization bound to this
runner/root/archive interface/budget/host, creates local and remote one-shot
claims before the first call, uses immutable raw files and the existing
uh2_segment_archive layout, and never retries after an attempted call.
"""
if not __debug__:
    raise RuntimeError('assertions required')
from pathlib import Path
import gzip, hashlib, json, os, re, shutil, sys, time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SRC = ROOT / 'bases/U1-R/src'
ROOT_GZ = ROOT / 'artifacts/U1_R_UNIFIED/unified_history_v2/uh2_origin200_root.json.gz'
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
                archive_interface_sha256=FROZEN['science/Q-GAP13-5_UH2_CONTINUOUS/uh2_segment_archive.py'])

def validate_authority(d_path, u_path, host_identity):
    check_static()
    dp, up = Path(d_path), Path(u_path)
    if not dp.is_file() or not up.is_file(): refusal('D and user files required')
    d = read(dp); u = read(up)
    runner_sha = sha(Path(__file__).read_bytes())
    archive_sha = FROZEN['science/Q-GAP13-5_UH2_CONTINUOUS/uh2_segment_archive.py']
    if d.get('schema') != D_SCHEMA or d.get('decision') != D_DECISION:
        refusal('D schema/decision mismatch')
    if d.get('runner_sha256') != runner_sha: refusal('D runner binding mismatch')
    if d.get('root_sha256') != ROOT_SHA: refusal('D root binding mismatch')
    if d.get('archive_interface_sha256') != archive_sha: refusal('D archive interface mismatch')
    if d.get('budget_transitions') != BUDGET or d.get('segment_size') != SEGMENT_SIZE:
        refusal('D budget/segment binding mismatch')
    if not re.fullmatch(r'[0-9a-f]{40}', str(d.get('reviewed_commit', ''))) or not re.fullmatch(r'[0-9a-f]{40}', str(d.get('d_audit_commit', ''))):
        refusal('D commit binding missing')
    if type(d.get('host_identity')) is not str or not d['host_identity'] or d['host_identity'] != host_identity:
        refusal('D host identity mismatch')
    if d.get('caps') != CAPS or d.get('storage_bound_bytes') != STORAGE_BOUND:
        refusal('D caps/storage mismatch')
    if d.get('one_shot') is not True or d.get('no_retry') is not True:
        refusal('D one-shot/no-retry binding missing')
    if u.get('schema') != U_SCHEMA or u.get('authorized') is not True:
        refusal('user schema/authorization missing')
    if u.get('runner_sha256') != runner_sha or u.get('root_sha256') != ROOT_SHA:
        refusal('user runner/root binding mismatch')
    if u.get('d_admission_sha256') != sha(dp.read_bytes()):
        refusal('user D-admission hash mismatch')
    if u.get('budget_transitions') != BUDGET or u.get('host_identity') != host_identity:
        refusal('user budget/host binding mismatch')
    if u.get('one_shot') is not True or u.get('no_retry') is not True:
        refusal('user one-shot/no-retry binding missing')
    scope = str(u.get('scope', ''))
    if 'UH2' not in scope or '68488' not in scope: refusal('user scope missing UH2/68488')
    return d, u, sha(dp.read_bytes()), sha(up.read_bytes()), runner_sha

def create_claim(path, payload, remote=False):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(str(p), os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        os.write(fd, payload); os.fsync(fd)
    finally:
        os.close(fd)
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

def mirror_segment(local, remote, n, archive_mod):
    src = archive_mod.segpath(local, n); dst = archive_mod.segpath(remote, n)
    archive_mod.mkdir(dst)
    for p in sorted(src.iterdir()):
        archive_mod.persist(dst / p.name, archive_mod.read(p))

def run_authorized(args):
    d, u, dsha, usha, runner_sha = validate_authority(args.d_admission_file, args.user_authorization_file, args.host_identity)
    local = Path(args.archive_root).resolve(); remote = Path(args.remote_archive_root).resolve()
    claim_l = Path(args.claim_file).resolve(); claim_r = Path(args.remote_claim_file).resolve()
    result = Path(args.result_file).resolve()
    if local.exists() or remote.exists() or claim_l.exists() or claim_r.exists() or result.exists():
        refusal('archive/claim/result path already exists (no retry)')
    if not remote.parent.exists(): refusal('remote root parent missing')
    if shutil.disk_usage(local.parent).free < RESERVE or shutil.disk_usage(remote.parent).free < RESERVE:
        refusal('host free space below reserve')
    # Claims are both created before importing/restoring the machine or calling step.
    claims = dict(schema='u1r-uh2-origin200-long-claim-v1',
                  state='DURABLY_CLAIMED_BEFORE_FIRST_CALL', timestamp_unix=time.time(),
                  runner_sha256=runner_sha, d_admission_sha256=dsha, user_authorization_sha256=usha,
                  root_sha256=ROOT_SHA, budget_transitions=BUDGET, host_identity=args.host_identity,
                  archive_root=str(local), remote_archive_root=str(remote), one_shot_consumed=True,
                  no_retry_after_interruption=True)
    payload = canon(claims) + b'\n'
    if claim_l == claim_r or local == remote: refusal('local and remote must be distinct')
    lsha = create_claim(claim_l, payload)
    # If remote claim fails, local claim remains consumed: conservative no-retry.
    rsha = create_claim(claim_r, payload)
    archive_mod = __import__('uh2_segment_archive')
    from u1r import unified_history_v2 as uh
    root_gz = ROOT_GZ.read_bytes()
    w, head0 = archive_mod.begin(local, root_gz, ROOT_SHA, SEGMENT_SIZE)
    wr, head0r = archive_mod.begin(remote, root_gz, ROOT_SHA, SEGMENT_SIZE)
    if head0 != head0r: refusal('local/remote identity mismatch')
    tracker = archive_mod.Lifecycle('LONG_RUN', w.base.rows)
    attempt_count = 0; completed = 0; fields = 0; head = head0; n = 0; start = 0; first = None; entries = {}; bytes_written = 0
    result_obj = dict(schema='u1r-uh2-origin200-long-result-v1', state='FAILED', executed=False,
                      runner_sha256=runner_sha, d_admission_sha256=dsha, user_authorization_sha256=usha,
                      claim_local_sha256=lsha, claim_remote_sha256=rsha, budget_transitions=BUDGET,
                      attempt_count=attempt_count, completed=completed)
    try:
        for i in range(1, BUDGET + 1):
            if i == 1 or (i - 1) % SEGMENT_SIZE == 0:
                n = (i - 1) // SEGMENT_SIZE + 1
                dseg = archive_mod.segpath(local, n); archive_mod.mkdir(dseg)
                start = i; first = sha(w.checkpoint()); entries = {}
            if shutil.disk_usage(local.parent).free < RESERVE or shutil.disk_usage(remote.parent).free < RESERVE:
                refusal('disk reserve crossed')
            attempt = dict(before=w.digest(), before_checkpoint_sha256=sha(w.checkpoint()), state='ABOUT_TO_CALL_NO_RETRY', step=i)
            ab = checked_bytes('attempt', canon(attempt))
            archive_mod.persist(dseg / archive_mod.name('attempt', i), ab)
            bytes_written += len(ab); attempt_count += 1
            before_w = w
            after, event = uh.step_uh2(w)
            event_raw = canon(event); boundary_raw = after.checkpoint()
            event_file = gz(event_raw); boundary_file = gz(boundary_raw)
            try:
                checked_bytes('event', event_file); checked_bytes('boundary', boundary_file)
            except ValueError as cap_exc:
                qdir = Path(args.result_file).parent / 'QUARANTINE'; qdir.mkdir(parents=True, exist_ok=True)
                archive_mod.persist(qdir / f'event_{i:05d}.json.gz.partial', event_file if len(event_file) <= archive_mod.CAP else b'')
                archive_mod.persist(qdir / f'boundary_{i:05d}.json.gz.partial', boundary_file if len(boundary_file) <= archive_mod.CAP else b'')
                raise
            archive_mod.persist(dseg / archive_mod.name('event', i), event_file)
            archive_mod.persist(dseg / archive_mod.name('boundary', i), boundary_file)
            bytes_written += len(event_file) + len(boundary_file)
            verified = dict(checkpoint_sha256=sha(boundary_raw), event_sha256=sha(event_raw), step=i, world_digest=after.digest())
            vb = checked_bytes('verified', canon(verified))
            unit = {'attempt': ab, 'event': event_file, 'boundary': boundary_file, 'verified': vb}
            verified_after, mfields = archive_mod.check_unit(before_w, i, unit, tracker)
            if verified_after.checkpoint() != after.checkpoint(): refusal('verified after mismatch')
            archive_mod.persist(dseg / archive_mod.name('verified', i), vb)
            bytes_written += len(vb); fields += mfields; completed = i; w = after
            for kind in archive_mod.KINDS:
                entries[archive_mod.name(kind, i)] = archive_mod.info(unit[kind], kind)
            if i % SEGMENT_SIZE == 0 or i == BUDGET:
                image = archive_mod.close_image(n, start, i, head, ROOT_SHA, first, sha(w.checkpoint()), entries)
                cb = canon(image)
                archive_mod.persist(dseg / 'CLOSE.json', cb); bytes_written += len(cb); head = sha(cb)
                mirror_segment(local, remote, n, archive_mod)
                if bytes_written > STORAGE_BOUND: refusal('storage bound exceeded')
        local_audit = archive_mod.audit(local, ROOT_SHA, BUDGET, head)
        remote_audit = archive_mod.audit(remote, ROOT_SHA, BUDGET, head)
        if local_audit != remote_audit: refusal('local/remote audit mismatch')
        result_obj.update(state='PASS_UH2_ORIGIN200_LONG_68488', executed=True,
                          completed=completed, attempt_count=attempt_count, fields=fields,
                          close_head=head, end_checkpoint_sha256=local_audit['end_checkpoint_sha256'],
                          local_audit=local_audit, remote_audit=remote_audit,
                          bytes_written=bytes_written, budget_exhausted=True)
        result.write_bytes(canon(result_obj) + b'\n')
        print(json.dumps({'state': result_obj['state'], 'completed': completed}, sort_keys=True))
    except Exception as exc:
        result_obj.update(state='FAILED', executed=False, error=str(exc), error_type=type(exc).__name__,
                          completed=completed, attempt_count=attempt_count)
        # create-only failure receipt; never overwrite claim or prior evidence
        try:
            fd = os.open(str(result), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            os.write(fd, canon(result_obj) + b'\n'); os.fsync(fd); os.close(fd)
        except FileExistsError:
            pass
        raise SystemExit(2)

def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description='UH2 origin200 long runner (D/user gated; no implicit execution)')
    ap.add_argument('--preflight-only', action='store_true')
    ap.add_argument('--validate-authority-only', action='store_true')
    ap.add_argument('--execute-after-d-admission', action='store_true')
    ap.add_argument('--d-admission-file'); ap.add_argument('--user-authorization-file')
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
                forbidden.append(n); raise RuntimeError('native entry forbidden in preflight: ' + n)
        sys.setprofile(guard)
        try:
            info = check_static()
        finally:
            sys.setprofile(None)
        if forbidden: refusal('native preflight call')
        info['native_calls'] = len(forbidden)
        print(canon(info).decode()); return 0
    if args.validate_authority_only:
        d, u, dsha, usha, rsha = validate_authority(args.d_admission_file, args.user_authorization_file, args.host_identity)
        print(canon(dict(valid=True, d_admission_sha256=dsha, user_authorization_sha256=usha, runner_sha256=rsha)).decode()); return 0
    if not args.execute_after_d_admission:
        refusal('explicit --preflight-only or --execute-after-d-admission required')
    need = ['d_admission_file', 'user_authorization_file', 'archive_root', 'remote_archive_root', 'claim_file', 'remote_claim_file', 'result_file', 'host_identity']
    if any(not getattr(args, n) for n in need): refusal('missing execute binding argument')
    run_authorized(args)
    return 0

if __name__ == '__main__':
    main()
