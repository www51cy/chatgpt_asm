#!/usr/bin/env python3
"""D/user-gated UH2 original-root long runner (max 68488 native transitions).

v20 (single-host cooperative fast-resumable recovery candidate with non-replay anchored archive verification): preserves v19/v18/v17/v16/v15/v14/v12/v13
production binding, bounded tmpfs Git scratch, pre-push CAS whitelist,
terminal receipt chain/remote tip verification, audit attachments and
state-only history protection. Adds segment-boundary power-loss resume:
- only last contiguous disk receipt and remote PUBLISHED segment K is used;
- full receipt commit/manifest history is verified against a fresh remote
  history clone before any local archive/cold mutation;
- unpublised segments >K are quarantined (never deleted), local/cold prefix
  audited and boundary checkpoint restored;
- existing claims are verified read-only before quarantine; resume failure
  writes bounded failure receipt without mutating archives;
- new unique bounded tmpfs scratch per resume; resume journal recorded;
- production step_uh2 sequence stays strictly sequential; a 2-thread pool
  only compresses independent event/boundary gzip bytes.
- resume history additionally binds initial UNARMED state to local identity,
  nonempty exact manifest file lists to CLOSE, and reports actual storage/
  quarantine residuals if post-quarantine verification fails.
- v17/v18: active-segment archive writes go through page cache/create-only fast
  paths with one filesystem syncfs per closed segment; cold restore syncfs
  once; v18 restores full independent POST-PUBLISHED cold download and
  byte-for-byte payload verification (v17 state-only final readback was
  rejected by independent D after remote loose-object corruption).
v19 adds production tree-object cache acceleration (commits/trees only; no
current-segment payload blobs) with independent fresh PUBLISHED payload
readback, network-transient fetch/ls-remote retries, and an explicit one-shot
recovery mode for the v18 failed run where remote segment 251 is PUBLISHED
while its receipt was not written after a final-fetch failure. Recovery
verifies old evidence/claims/receipts, remote parent/state/tree whitelists and
fresh full PUBLISHED payload bytes, appends only a new receipt with explicit
recovery provenance, preserves all v18 failure artifacts, and continues the
remaining native budget without replaying steps 1..32128.
v20 replaces the recovery-prefix and recovery-terminal full transition replay
`archive.audit` with `fast_archive_verify`: anchored byte/inventory/CLOSE hash
chain verification of local and cold archives (all files hashed against
canonical CLOSE entries, exact local/cold agreement via same CLOSE manifest,
receipt chain + final boundary world restore/canonical checkpoint). It does not
re-run physics event verification; 47 event JSON fields/transition counters are
bound by fixed event schema count and file bytes are hash-anchored. v19
execution was stopped before any claim/result because repeated replay audit
was CPU-heavy.
Native calls require real v20 D admission and user authorization; fake
callbacks remain zero-native mechanism tests only.
"""
if not __debug__:
    raise RuntimeError('assertions required')
from pathlib import Path
import errno, gzip, hashlib, json, os, re, shutil, socket, stat, subprocess, sys, time
from contextlib import contextmanager
from concurrent.futures import ThreadPoolExecutor

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
SRC = ROOT / 'bases/U1-R/src'
ROOT_GZ = ROOT / 'artifacts/U1_R_UNIFIED/unified_history_v2/uh2_origin200_root.json.gz'
HOST_RECEIPT_DIR = Path('/var/tmp').resolve()
GLOBAL_CLAIM_PATH = HOST_RECEIPT_DIR / 'uh2_origin200_global_one_shot_claim_v20.json'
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
RECEIPT_RESERVE = 1 << 20  # within STORAGE_BOUND, not additional allowance
RECEIPT_CAP = 64 << 10
GIT_SCRATCH_FS_BYTES = 512 << 20  # dedicated bounded tmpfs for all Git scratch
NATIVE_BLOCKER = 'BLOCKED_NOT_ADMITTED: final production admission and user one-time authorization not complete'
PRODUCTION_SCOPE = 'SINGLE_HOST_COOPERATIVE_V1'
PUBLICATION_URL = 'https://github.com/www51cy/chatgpt_asm'
PUBLICATION_BRANCH_PREFIX = 'run/uh2-origin200-'
PUBLICATION_MODE = 'SYNC_STAGED_COLD_READBACK_PUBLISHED'
CAPACITY_POLICY = 'SAFE_STOP_AT_STORAGE_BOUND_NO_RETRY'
RESUME_POLICY = 'LAST_PUBLISHED_SEGMENT_BOUNDARY_V1'
CONCURRENCY_POLICY = 'NATIVE_SEQUENTIAL_IO_COMPRESSION_THREADS_2'
IO_COMPRESSION_WORKERS = 2
WORST_CASE_SINGLE_COPY_BYTES = BUDGET * sum(CAPS.values())
WORST_CASE_DUAL_COPY_BYTES = 2 * WORST_CASE_SINGLE_COPY_BYTES
PATH_KEYS = ('archive_root', 'remote_archive_root', 'claim_file', 'remote_claim_file', 'result_file', 'global_claim_file')
RECOVERY_SCHEMA = 'UH2_V18_PUBLISHED_SEGMENT251_RECOVERY_V1'
RECOVERY_KEYS = (
    'schema', 'v18_result_file', 'v18_result_sha256', 'v18_claim_files', 'v18_claim_sha256',
    'v18_receipts_dir', 'v18_receipt_count', 'v18_receipt_chain_head', 'v18_last_receipt_sha256',
    'v18_runner_sha256', 'v18_d_admission_sha256', 'v18_user_authorization_sha256',
    'failed_segment', 'failed_count', 'failed_attempt_count',
    'remote_published_commit', 'remote_staged_commit', 'remote_previous_published_commit',
    'remote_state',
)
RECOVERY_RECEIPT_SCHEMA = 'UH2_V19_RECOVERED_PUBLISHED_RECEIPT_V1'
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
    'artifacts/D09_I08_ORIGIN144/unified/candidate/D04_MICROPROGRAM_CONTRACT.json': '10c07c4bf98bc32165f97db5b9d0e94d84ef0ee5fcda4a402f4812da34a12d4d',
    'design/D04_SHA48_MICROPROGRAM.json': 'bb536f149291990824f22defcac6333af5b151636073141d8ef1e3155037b27f',
    'artifacts/U1_R_UNIFIED/unified_history_v2/uh2_origin200_root.json.gz': ROOT_GZ_SHA,
    'science/Q-GAP13-5_UH2_CONTINUOUS/uh2_lifecycle_observer.py': '4c5647f68bdf06acdac658c46fe32d6e919dd43b255083dd9c607b58bd506f9e',
    'science/Q-GAP13-5_UH2_CONTINUOUS/uh2_segment_archive.py': 'ee683b473fe8a5aea755364754f250daaee0272818c95a41e6f66e51b1b48a4e',
}
ENGINEERING_LOCKS = {
    'science/Q-GAP13-5_UH2_CONTINUOUS/uh2_i08_segment_publication.py': '2e1c0a91b60596b7879dd9a65f784cc16ce42b3762d9d9926f72507b5fb83670',
    'artifacts/D09_I08_ORIGIN144/continuity/window.py': '8885ea4c9a4386c376f4273a2d482d65b6954ea183fcfcb48092de800d179d76',
    'artifacts/D09_I08_ORIGIN144/db_increment/publication.py': '6353eb124f14fceadb93e552ea7dfa416c02f40b595cd4e2fbf8d99fb4adaa6c',
    'artifacts/D09_I08_ORIGIN144/window_publish/publish.py': '0c8173bd264384716a068bb5c86957a8869dfac2404ccceced67d6846cd3bba6',
    'artifacts/D09_I08_ORIGIN144/cloud_execute/driver.py': 'fef7e25808558ef5933a29eb5596b1a15991a687e64b36d356e98d0cc60a437d',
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
    try: return git_bytes('show', f'{commit}:{rel}')
    except ValueError as exc: refusal('authority Git blob unavailable: ' + str(exc))

def rel_inside_root(p):
    p = Path(p).resolve()
    try:
        rel = p.relative_to(ROOT.resolve())
    except ValueError:
        raise ValueError('authority file must be committed under repository root: ' + str(p))
    return p, str(rel).replace(os.sep, '/')

def check_static():
    if not __debug__: refusal('assertions required')
    for rel, h in (FROZEN | ENGINEERING_LOCKS).items():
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
                host_identity=actual_host_identity(), native_admitted=False,
                receipt_reserve_bytes=RECEIPT_RESERVE, publication_engineering_locks=ENGINEERING_LOCKS,
                native_blocker=NATIVE_BLOCKER, production_scope=PRODUCTION_SCOPE,
                publication_url=PUBLICATION_URL, publication_branch_prefix=PUBLICATION_BRANCH_PREFIX,
                publication_mode=PUBLICATION_MODE, capacity_policy=CAPACITY_POLICY,
                resume_policy=RESUME_POLICY, concurrency_policy=CONCURRENCY_POLICY,
                io_compression_workers=IO_COMPRESSION_WORKERS,
                git_scratch_fs_bytes=GIT_SCRATCH_FS_BYTES,
                worst_case_single_copy_bytes=WORST_CASE_SINGLE_COPY_BYTES,
                worst_case_dual_copy_bytes=WORST_CASE_DUAL_COPY_BYTES,
                worst_case_dual_exceeds_bound_by=WORST_CASE_DUAL_COPY_BYTES - STORAGE_BOUND)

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
    # A path may not be an ancestor of another bound destination. This keeps
    # the run-owned namespaces and archive accounting independent.
    pp = [Path(v) for v in paths.values()]
    if any(x in y.parents or y in x.parents for i,x in enumerate(pp) for y in pp[i+1:]):
        raise ValueError('bound paths must not overlap')
    return paths

def validate_recovery_scope(d, u):
    rd = d.get('recovery'); ru = u.get('recovery')
    if rd is None and ru is None:
        return None
    if type(rd) is not dict or type(ru) is not dict or rd != ru:
        refusal('D/user recovery binding missing or mismatched')
    if set(rd) != set(RECOVERY_KEYS):
        refusal('recovery binding fields mismatch')
    if rd.get('schema') != RECOVERY_SCHEMA:
        refusal('recovery schema mismatch')
    for k in ('v18_result_sha256', 'v18_claim_sha256', 'v18_receipt_chain_head', 'v18_last_receipt_sha256',
              'v18_runner_sha256', 'v18_d_admission_sha256', 'v18_user_authorization_sha256'):
        if not re.fullmatch(r'[0-9a-f]{64}', str(rd.get(k))): refusal('recovery hash format ' + k)
    for k in ('remote_published_commit', 'remote_staged_commit', 'remote_previous_published_commit'):
        if not re.fullmatch(r'[0-9a-f]{40}', str(rd.get(k))): refusal('recovery commit format ' + k)
    if type(rd.get('v18_result_file')) is not str or not os.path.isabs(rd['v18_result_file']): refusal('recovery v18 result path')
    if type(rd.get('v18_receipts_dir')) is not str or not os.path.isabs(rd['v18_receipts_dir']): refusal('recovery v18 receipts path')
    cf = rd.get('v18_claim_files')
    if type(cf) is not dict or set(cf) != {'global', 'local', 'remote'} or any(type(v) is not str or not os.path.isabs(v) for v in cf.values()):
        refusal('recovery v18 claim paths')
    for k in ('v18_receipt_count', 'failed_segment', 'failed_count', 'failed_attempt_count'):
        if type(rd.get(k)) is not int or rd[k] <= 0: refusal('recovery integer ' + k)
    if rd['failed_segment'] != rd['v18_receipt_count'] + 1 or rd['failed_count'] != rd['failed_segment'] * SEGMENT_SIZE:
        refusal('recovery segment/count relation')
    if rd['failed_attempt_count'] != rd['failed_count']:
        refusal('recovery attempt/count relation')
    if not (1 <= rd['failed_segment'] <= (BUDGET + SEGMENT_SIZE - 1) // SEGMENT_SIZE):
        refusal('recovery segment range')
    st = rd.get('remote_state')
    if type(st) is not dict or set(st) != {'schema', 'run_id', 'root', 'phase', 'seq', 'count', 'head', 'manifest_sha256', 'staged_commit'}:
        refusal('recovery remote_state schema')
    if st.get('schema') != 'UH2_I08_CLOSED_SEGMENT_FIXTURE_V1' or st.get('phase') != 'PUBLISHED':
        refusal('recovery remote_state identity/phase')
    if st.get('root') != ROOT_SHA or st.get('run_id') != d.get('run_id'): refusal('recovery remote_state run/root')
    if st.get('seq') != rd['failed_segment'] or st.get('count') != rd['failed_count']: refusal('recovery remote_state seq/count')
    if st.get('staged_commit') != rd['remote_staged_commit']: refusal('recovery remote_state staged commit')
    if not re.fullmatch(r'[0-9a-f]{64}', str(st.get('head'))) or not re.fullmatch(r'[0-9a-f]{64}', str(st.get('manifest_sha256'))):
        refusal('recovery remote_state hashes')
    return rd

def validate_recovery_runtime(rd, d, args, result, archive_mod):
    if os.path.abspath(rd['v18_result_file']) == os.path.abspath(str(result)):
        raise RuntimeError('recovery v18 result equals new result')
    v18 = Path(rd['v18_result_file'])
    if not v18.is_file() or sha(v18.read_bytes()) != rd['v18_result_sha256']:
        raise RuntimeError('v18 failure result missing or hash mismatch')
    raw = v18.read_bytes()
    try: obj = json.loads(raw)
    except Exception as exc: raise RuntimeError('v18 failure result invalid: ' + str(exc))
    if raw != canon(obj) + b'\n': raise RuntimeError('v18 failure result noncanonical')
    if obj.get('state') != 'FAILED' or obj.get('executed') is not False: raise RuntimeError('v18 result not FAILED')
    if obj.get('error') != 'Git operation failed: fetch exit=128' or obj.get('error_type') != 'RuntimeError':
        raise RuntimeError('v18 failure error identity mismatch')
    if obj.get('completed') != rd['failed_count'] or obj.get('attempt_count') != rd['failed_attempt_count']:
        raise RuntimeError('v18 failure count mismatch')
    if obj.get('runner_sha256') != rd['v18_runner_sha256']: raise RuntimeError('v18 runner sha mismatch')
    if obj.get('d_admission_sha256') != rd['v18_d_admission_sha256'] or obj.get('user_authorization_sha256') != rd['v18_user_authorization_sha256']:
        raise RuntimeError('v18 authorization sha mismatch')
    if obj.get('run_id') != d['run_id']:
        raise RuntimeError('v18 result identity')
    if obj.get('budget_transitions') != BUDGET or obj.get('host_identity') != actual_host_identity(): raise RuntimeError('v18 budget/host mismatch')
    if obj.get('production_scope') != PRODUCTION_SCOPE or obj.get('publication_url') != PUBLICATION_URL: raise RuntimeError('v18 production identity')
    if obj.get('publication_branch') != d.get('publication_branch') or obj.get('publication_mode') != PUBLICATION_MODE: raise RuntimeError('v18 publication mode/branch')
    if obj.get('capacity_policy') != CAPACITY_POLICY or obj.get('resume_policy') != RESUME_POLICY: raise RuntimeError('v18 policy mismatch')
    if obj.get('publication_uncertain') is not True: raise RuntimeError('v18 publication_uncertain missing')
    if obj.get('claim_global_sha256') != rd['v18_claim_sha256'] or obj.get('claim_local_sha256') != rd['v18_claim_sha256'] or obj.get('claim_remote_sha256') != rd['v18_claim_sha256']:
        raise RuntimeError('v18 result claim hashes mismatch')
    # Old claims immutable and identical.
    cf = rd['v18_claim_files']; raws = []
    for k in ('global', 'local', 'remote'):
        cp = Path(cf[k])
        if not cp.is_file(): raise RuntimeError('v18 claim missing ' + k)
        raws.append(cp.read_bytes())
    if not (raws[0] == raws[1] == raws[2]): raise RuntimeError('v18 claim bytes differ')
    if sha(raws[0]) != rd['v18_claim_sha256']: raise RuntimeError('v18 claim sha mismatch')
    try: claim = json.loads(raws[0])
    except Exception as exc: raise RuntimeError('v18 claim JSON invalid: ' + str(exc))
    if raws[0] != canon(claim) + b'\n': raise RuntimeError('v18 claim noncanonical')
    if claim.get('schema') != 'u1r-uh2-origin200-long-claim-v1' or claim.get('state') != 'DURABLY_CLAIMED_BEFORE_FIRST_CALL': raise RuntimeError('v18 claim identity')
    if claim.get('runner_sha256') != rd['v18_runner_sha256'] or claim.get('d_admission_sha256') != rd['v18_d_admission_sha256'] or claim.get('user_authorization_sha256') != rd['v18_user_authorization_sha256']:
        raise RuntimeError('v18 claim authority mismatch')
    if claim.get('root_sha256') != ROOT_SHA or claim.get('budget_transitions') != BUDGET or claim.get('host_identity') != actual_host_identity():
        raise RuntimeError('v18 claim root/budget/host mismatch')
    if claim.get('run_id') != d['run_id'] or claim.get('one_shot_consumed') is not True or claim.get('no_retry_after_interruption') is not True:
        raise RuntimeError('v18 claim run/one-shot mismatch')
    bp = claim.get('bound_paths')
    if type(bp) is not dict or bp.get('result_file') != rd['v18_result_file'] or bp.get('claim_file') != cf['local'] or bp.get('remote_claim_file') != cf['remote'] or bp.get('global_claim_file') != cf['global']:
        raise RuntimeError('v18 claim bound paths mismatch')
    if bp.get('archive_root') != d['paths']['archive_root'] or bp.get('remote_archive_root') != d['paths']['remote_archive_root']:
        raise RuntimeError('v18 claim archive paths mismatch')
    # Old receipt chain prefix immutable and matching result summary.
    old_rd = Path(rd['v18_receipts_dir'])
    if not old_rd.is_dir(): raise RuntimeError('v18 receipts dir missing')
    pfx_count = rd['v18_receipt_count']; pfx_dir = old_rd
    files = sorted(p.name for p in pfx_dir.iterdir() if p.is_file())
    expected_names = [f'segment_{n:05d}.json' for n in range(1, pfx_count + 1)]
    if files != expected_names: raise RuntimeError('v18 receipt file inventory mismatch')
    last_path = pfx_dir / expected_names[-1]
    if rd['v18_last_receipt_sha256'] != rd['v18_receipt_chain_head']: raise RuntimeError('v18 last receipt/chain head binding mismatch')
    if sha(last_path.read_bytes()) != rd['v18_last_receipt_sha256']: raise RuntimeError('v18 last receipt hash mismatch')
    first_raw = (pfx_dir / 'segment_00001.json').read_bytes()
    try: first_obj = json.loads(first_raw)
    except Exception as exc: raise RuntimeError('v18 first receipt invalid: ' + str(exc))
    initial_head = first_obj.get('previous_published_commit')
    if not re.fullmatch(r'[0-9a-f]{40}', str(initial_head)): raise RuntimeError('v18 initial published commit invalid')
    from uh2_i08_segment_publication import verify_receipt_files
    vr = verify_receipt_files(pfx_dir, Path(d['paths']['archive_root']), pfx_count, SEGMENT_SIZE, initial_head, rd['v18_receipt_chain_head'])
    if not vr['complete']: raise RuntimeError('v18 receipt chain invalid')
    last = json.loads(last_path.read_bytes())
    ps = obj.get('publication_summary') or {}
    if ps.get('last_segment') != pfx_count or ps.get('receipt_count') != pfx_count or ps.get('chain_head') != rd['v18_receipt_chain_head']:
        raise RuntimeError('v18 summary/receipt chain mismatch')
    if ps.get('last_published_commit') != rd['remote_previous_published_commit'] or ps.get('last_published_commit') != last.get('published'):
        raise RuntimeError('v18 summary/previous published commit mismatch')
    if last.get('segment') != pfx_count or last.get('count') != pfx_count * SEGMENT_SIZE: raise RuntimeError('v18 last receipt segment/count mismatch')
    if ps.get('last_head') != last.get('head') or ps.get('last_manifest_sha256') != last.get('manifest_sha256') or ps.get('last_published_count') != last.get('count'):
        raise RuntimeError('v18 summary/last receipt fields mismatch')
    rc = ps.get('receipt_chain') or {}
    if rc.get('complete') is not True or rc.get('last_segment') != pfx_count or rc.get('chain_head') != rd['v18_receipt_chain_head']:
        raise RuntimeError('v18 summary receipt chain invalid')
    return dict(v18_result=obj, v18_raw=raw, last_receipt=last, chain_head=rd['v18_receipt_chain_head'],
                initial_head=initial_head, v18_receipts_dir=pfx_dir)

def validate_authority(d_path, u_path, host_identity, user_authorization_commit, d_admission_commit):
    check_static()
    if not d_path or not u_path: refusal('D and user files required')
    dp = Path(d_path); up = Path(u_path)
    if not dp.is_file() or not up.is_file(): refusal('D and user files required')
    try:
        dp, drel = rel_inside_root(dp); up, urel = rel_inside_root(up)
        d = read(dp); u = read(up)
        if type(d) is not dict or type(u) is not dict: raise ValueError('D and user must be JSON objects')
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
        rp = Path(report_path)
        report_rel = str((ROOT / rp).resolve().relative_to(ROOT.resolve())).replace(os.sep, '/')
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
    for rel, expected in (FROZEN | ENGINEERING_LOCKS).items():
        if sha(git_blob_at(d['reviewed_commit'], rel)) != expected:
            refusal('reviewed frozen blob mismatch ' + rel)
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
    validate_recovery_scope(d, u)
    return d, u, sha(dp.read_bytes()), sha(up.read_bytes()), runner_sha

PRODUCTION_FIELDS = ('production_scope', 'publication_url', 'publication_branch', 'publication_mode', 'capacity_policy', 'resume_policy')

def production_scope_status(d, u=None):
    expected = dict(production_scope=PRODUCTION_SCOPE, publication_url=PUBLICATION_URL,
                    publication_branch=PUBLICATION_BRANCH_PREFIX + str(d.get('run_id')),
                    publication_mode=PUBLICATION_MODE, capacity_policy=CAPACITY_POLICY,
                    resume_policy=RESUME_POLICY)
    missing_d = [k for k in PRODUCTION_FIELDS if d.get(k) != expected[k]]
    if u is None:
        return dict(d_missing=missing_d, u_missing=[], ready=not missing_d)
    missing_u = [k for k in PRODUCTION_FIELDS if u.get(k) != expected[k]]
    return dict(d_missing=missing_d, u_missing=missing_u, ready=not missing_d and not missing_u)

def validate_production_scope(d, u):
    st = production_scope_status(d, u)
    if st['d_missing']:
        refusal('BLOCKED_NOT_ADMITTED: final production admission fields missing/mismatch: ' + ','.join(st['d_missing']))
    if st['u_missing']:
        refusal('BLOCKED_NOT_ADMITTED: user production fields missing/mismatch: ' + ','.join(st['u_missing']))
    return True

def write_all(fd, payload):
    """Only return after the entire buffer was accepted; zero progress is EIO."""
    data = memoryview(payload)
    while data:
        try: n = os.write(fd, data)
        except InterruptedError: continue
        if not isinstance(n, int) or not 0 < n <= len(data):
            raise OSError(errno.EIO, 'write made invalid or zero progress')
        data = data[n:]


def create_claim(path, payload):
    """Create only. Never remove an uncertain or partial claim/receipt.
    Verify complete bytes and inode via an independent final pathname read.
    Ancestor dirs must already exist; the bound parent itself is no-follow.
    """
    p = Path(path)
    if type(payload) is not bytes or not payload:
        raise ValueError('claim payload must be nonempty bytes')
    dfd = os.open(str(p.parent), os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fd = os.open(p.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=dfd)
        try:
            write_all(fd, payload); os.fsync(fd)
            made = os.fstat(fd)
        finally: os.close(fd)
        os.fsync(dfd)
        # Re-read via the original parent dirfd (write/fsync/readback path).
        fd = os.open(p.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=dfd)
        try:
            actual = os.fstat(fd)
            if not stat.S_ISREG(actual.st_mode) or (made.st_dev,made.st_ino) != (actual.st_dev,actual.st_ino) or actual.st_size != len(payload):
                raise OSError(errno.EIO, 'claim final inode/size mismatch')
            out = bytearray()
            while len(out) < len(payload)+1:
                chunk = os.read(fd, min(65536, len(payload)+1-len(out)))
                if not chunk: break
                out.extend(chunk)
            if bytes(out) != payload:
                raise OSError(errno.EIO, 'claim final bytes mismatch')
        finally: os.close(fd)
        # Bind the claim to the caller's absolute path too. If the parent
        # directory was renamed/replaced while writing, the old dfd can still
        # hold complete bytes while the bound path points elsewhere/absent.
        made_dir = os.fstat(dfd)
        try:
            pfd = os.open(str(p.parent), os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        except OSError as exc:
            raise OSError(errno.EIO, 'bound claim parent unavailable after write: ' + str(exc))
        try:
            bound_dir = os.fstat(pfd)
            if (bound_dir.st_dev, bound_dir.st_ino) != (made_dir.st_dev, made_dir.st_ino):
                raise OSError(errno.EIO, 'bound claim parent changed during write')
            fd2 = os.open(p.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=pfd)
            try:
                actual2 = os.fstat(fd2)
                if not stat.S_ISREG(actual2.st_mode) or (made.st_dev,made.st_ino) != (actual2.st_dev,actual2.st_ino) or actual2.st_size != len(payload):
                    raise OSError(errno.EIO, 'bound claim path inode/size mismatch')
                out2 = bytearray()
                while len(out2) < len(payload)+1:
                    chunk = os.read(fd2, min(65536, len(payload)+1-len(out2)))
                    if not chunk: break
                    out2.extend(chunk)
                if bytes(out2) != payload:
                    raise OSError(errno.EIO, 'bound claim path bytes mismatch')
            finally:
                os.close(fd2)
            try:
                pfd2 = os.open(str(p.parent), os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            except OSError as exc:
                raise OSError(errno.EIO, 'bound claim parent disappeared after verify: ' + str(exc))
            try:
                bound_dir2 = os.fstat(pfd2)
                if (bound_dir2.st_dev, bound_dir2.st_ino) != (bound_dir.st_dev, bound_dir.st_ino):
                    raise OSError(errno.EIO, 'bound claim parent changed during verification')
            finally:
                os.close(pfd2)
        finally:
            os.close(pfd)
        return sha(payload)
    finally: os.close(dfd)


class RunStorage:
    """Host-side conservative accounting (single-host cooperative scope).

    Tracks every run-written pathname, .partial, and affected directory using
    incremental stat deltas. Multiple hard-link names of one physical inode are
    charged once by (st_dev, st_ino); this avoids double-charging residual
    final/.partial aliases and keeps the receipt reserve usable. Not a remote
    authentication/quota proof. Predict block-rounded growth + directory
    overhead before every operation; measure afterwards. No universal
    filesystem allocation bound is asserted. Keep a dedicated receipt reserve
    within STORAGE_BOUND.
    """
    def __init__(self, limit=None, receipt_reserve=None, bounded_scratch_root=None, bounded_scratch_cap=None):
        self.limit = STORAGE_BOUND if limit is None else limit
        self.receipt_reserve = RECEIPT_RESERVE if receipt_reserve is None else receipt_reserve
        self.records = {}
        self.by_inode = {}
        self._logical = self._allocated = 0
        self.reserved_logical = self.reserved_allocated = 0
        self.retained = {}
        self.uncertain_operations = []
        self.bounded_scratch_root = Path(bounded_scratch_root).resolve() if bounded_scratch_root is not None else None
        self.bounded_scratch_cap = bounded_scratch_cap

    def _in_scratch(self, p):
        if self.bounded_scratch_root is None: return False
        p = Path(p).resolve()
        return p == self.bounded_scratch_root or self.bounded_scratch_root in p.parents

    def scratch_snapshot(self):
        if self.bounded_scratch_root is None: return None
        root = self.bounded_scratch_root
        try:
            du = shutil.disk_usage(root)
            return dict(path=str(root), cap_bytes=self.bounded_scratch_cap,
                        total_bytes=du.total, used_bytes=du.used, free_bytes=du.free)
        except Exception as exc:
            return dict(path=str(root), cap_bytes=self.bounded_scratch_cap, error=type(exc).__name__+':'+str(exc))

    def reserve(self, p, amount, label='reserved'):
        p = Path(p)
        if self.uncertain_operations:
            raise RuntimeError('storage accounting uncertain; stop, no retry')
        if not isinstance(amount, int) or amount < 0: raise ValueError('invalid reservation')
        if self._in_scratch(p):
            if self.bounded_scratch_root is None or not self.bounded_scratch_root.is_dir():
                raise RuntimeError('bounded git scratch filesystem missing')
            free = shutil.disk_usage(self.bounded_scratch_root).free
            if amount > free:
                raise RuntimeError('git scratch reservation exceeds bounded scratch filesystem free space')
            return dict(label=label, amount=amount, active=True, scratch=True)
        self.observe(p.parent)
        cap = self.limit - self.receipt_reserve
        if self.logical + self.reserved_logical + amount > cap or self.allocated + self.reserved_allocated + amount > cap:
            raise RuntimeError('git scratch reservation would exceed storage bound before write')
        if shutil.disk_usage(p.parent).free < amount:
            raise RuntimeError('filesystem free below git scratch reservation')
        self.reserved_logical += amount; self.reserved_allocated += amount
        return dict(label=label, amount=amount, active=True, scratch=False)

    def release_reservation(self, token):
        if token and token.get('active'):
            if not token.get('scratch'):
                self.reserved_logical -= token['amount']; self.reserved_allocated -= token['amount']
            token['active'] = False

    def max_used(self):
        return max(self.logical + self.reserved_logical, self.allocated + self.reserved_allocated)

    def reconcile_tree(self, root, label, mark_uncertain=False):
        root = Path(root)
        if root.exists():
            for p in [root, *sorted(root.rglob('*'))]:
                try: self.observe(p)
                except Exception as exc:
                    self.uncertain_operations.append(f'{label}:unobserved:{p}:{type(exc).__name__}:{str(exc)[:160]}')
        if mark_uncertain:
            self.uncertain_operations.append(label + ':failure_residual_retained')
        return self.snapshot()

    def retained_totals(self):
        missing = [v for k,v in self.retained.items() if k not in self.by_inode]
        return sum(v[0] for v in missing), sum(v[1] for v in missing)

    @property
    def logical(self): return self._logical + self.retained_totals()[0]

    @property
    def allocated(self): return self._allocated + self.retained_totals()[1]

    def retain(self, st):
        if stat.S_ISREG(st.st_mode) or stat.S_ISDIR(st.st_mode):
            self.retained[(st.st_dev,st.st_ino)] = (st.st_size if stat.S_ISREG(st.st_mode) else 0,st.st_blocks*512)

    def observe(self, p):
        p = Path(p)
        if self._in_scratch(p):
            return
        old = self.records.get(p, (0, 0, None))
        old_key = old[2]
        try:
            st = p.lstat()
        except (FileNotFoundError, NotADirectoryError):
            now = (0, 0, None)
        else:
            if not (stat.S_ISREG(st.st_mode) or stat.S_ISDIR(st.st_mode)):
                raise RuntimeError('unexpected storage object ' + str(p))
            now = (st.st_size if stat.S_ISREG(st.st_mode) else 0,
                   st.st_blocks * 512, (st.st_dev, st.st_ino))
        new_key = now[2]
        if old_key == new_key:
            if new_key is not None:
                cnt, ol, oa = self.by_inode[new_key]
                self._logical += now[0] - ol
                self._allocated += now[1] - oa
                self.by_inode[new_key] = (cnt, now[0], now[1])
        else:
            if old_key is not None:
                cnt, ol, oa = self.by_inode[old_key]
                if cnt == 1:
                    del self.by_inode[old_key]
                    self._logical -= ol
                    self._allocated -= oa
                else:
                    self.by_inode[old_key] = (cnt - 1, ol, oa)
            if new_key is not None:
                if new_key in self.by_inode:
                    cnt, ol, oa = self.by_inode[new_key]
                    if (ol, oa) != (now[0], now[1]):
                        self._logical += now[0] - ol
                        self._allocated += now[1] - oa
                    self.by_inode[new_key] = (cnt + 1, now[0], now[1])
                else:
                    self.by_inode[new_key] = (1, now[0], now[1])
                    self._logical += now[0]
                    self._allocated += now[1]
        self.records[p] = now

    def project(self, p, size, emergency=False, directory=False):
        p = Path(p)
        if self.uncertain_operations and not emergency: raise RuntimeError("storage accounting uncertain; stop, no retry")
        if self._in_scratch(p):
            root = self.bounded_scratch_root
            if root is None or not root.is_dir(): raise RuntimeError('bounded git scratch filesystem missing')
            v = os.statvfs(root); block = max(4096, v.f_frsize, v.f_bsize)
            predicted = ((max(size,1)+block-1)//block)*block + 2*block
            if shutil.disk_usage(root).free < predicted:
                raise RuntimeError('bounded git scratch filesystem full before write')
            return predicted
        parent = p.parent
        self.observe(parent)
        # Do not silently assume remote storage identity from statvfs.
        v = os.statvfs(parent)
        block = max(4096, v.f_frsize, v.f_bsize)
        predicted = ((max(size,1)+block-1)//block)*block + 2*block
        cap = self.limit if emergency else self.limit-self.receipt_reserve
        if self.logical + self.reserved_logical + size > cap or self.allocated + self.reserved_allocated + predicted > cap:
            raise RuntimeError('storage bound would be exceeded before write')
        if shutil.disk_usage(parent).free < predicted:
            raise RuntimeError('filesystem free below projected write')
        return predicted

    def checked(self, p, size, op, partial=None, emergency=False, directory=False):
        p = Path(p)
        self.project(p,size,emergency,directory)
        dfd=os.open(p.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:
            try:
                value=op()
            finally:
                made=os.fstat(dfd)
                try: bound=p.parent.stat(follow_symlinks=False)
                except OSError: bound=None
                moved=bound is None or (made.st_dev,made.st_ino)!=(bound.st_dev,bound.st_ino)
                if moved:
                    # The original open directory still identifies residuals
                    # even if the bound name was replaced. Charge these inodes
                    # once, preserve all bytes, and stop all non-receipt writes.
                    # Known allocation is a lower bound when paths moved.
                    self.retain(made)
                    for q in (p,partial):
                        if q is not None:
                            try:self.retain(os.stat(Path(q).name,dir_fd=dfd,follow_symlinks=False))
                            except OSError:pass
                    self.uncertain_operations.append(str(p))
                for q in (p,p.parent,partial):
                    if q is not None:self.observe(q)
                if moved:raise OSError(errno.EIO,"bound storage parent moved; known residuals retained; accounting uncertain")
        finally:os.close(dfd)
        if self._in_scratch(p):
            return value
        cap=self.limit if emergency else self.limit-self.receipt_reserve
        if max(self.logical+self.reserved_logical,self.allocated+self.reserved_allocated)>cap:
            raise RuntimeError('storage bound exceeded after write')
        return value

    def claim(self, p, data, emergency=False):
        return self.checked(p,len(data),lambda: create_claim(p,data),emergency=emergency)

    @contextmanager
    def archive_writes(self, mod):
        orig_persist, orig_mkdir = mod.persist, mod.mkdir
        def persist(p,b,*args,**kwargs):
            p=Path(p)
            def write():
                orig_persist(p,b,*args,**kwargs)
                if mod.read(p)!=b: raise OSError(errno.EIO,'archive final bytes mismatch')
            return self.checked(p,len(b),write,partial=p.with_name('.'+p.name+'.partial'))
        def mkdir(p):
            return self.checked(p,0,lambda: orig_mkdir(p),directory=True)
        mod.persist,mod.mkdir=persist,mkdir
        try: yield
        finally: mod.persist,mod.mkdir=orig_persist,orig_mkdir

    def pre_call(self, local_segment, remote_parent):
        projected_logical = 2*sum(CAPS.values())
        projected_allocated = 0
        for parent in (local_segment,remote_parent):
            v = os.statvfs(parent)
            block = max(4096,v.f_frsize,v.f_bsize)
            projected_allocated += sum(((n+block-1)//block)*block+2*block for n in CAPS.values())
        cap = self.limit-self.receipt_reserve
        if self.logical+self.reserved_logical+projected_logical > cap or self.allocated+self.reserved_allocated+projected_allocated > cap:
            raise RuntimeError('next capped unit would exceed storage bound before call')

    def snapshot(self):
        return dict(logical_bytes=self.logical, allocated_bytes=self.allocated,
                    reserved_logical_bytes=self.reserved_logical, reserved_allocated_bytes=self.reserved_allocated,
                    effective_logical_bytes=self.logical+self.reserved_logical,
                    effective_allocated_bytes=self.allocated+self.reserved_allocated,
                    tracked_paths=len(self.records), unique_inodes=len(self.by_inode),
                    receipt_reserve_bytes=self.receipt_reserve, retained_inodes=len(self.retained),
                    retained_logical_bytes=self.retained_totals()[0], retained_allocated_bytes=self.retained_totals()[1],
                    accounting_uncertain=bool(self.uncertain_operations), uncertain_operations=len(self.uncertain_operations),
                    bounded_git_scratch=self.scratch_snapshot())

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

def mirror_segment(local, remote, n, archive_mod, publisher=None, storage=None):
    if publisher is not None:
        return publisher.publish(local,remote,n,archive_mod,storage)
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

FAST_EVENT_FIELDS = 47
def fast_archive_verify(base, expected_root, expected_count, expected_head, archive_mod, expected_segment_size=None):
    """Anchored non-replay verification for complete closed archives.

    Verifies exact top-level/segment inventory, canonical identity/CLOSE chain,
    every listed file's bytes+sha256 against its CLOSE entry, local==cold
    sharing the same CLOSE anchor, and final boundary checkpoint/world restore.
    It deliberately does not verify event/checkpoint raw_sha256 for every
    intermediate transition or re-run physics; those compressed bytes are
    SHA256-anchored here and were produced/verified by the producer, with the
    final world independently restored. User/event semantic replay is handled
    at runtime by the native phase as before, not here.
    """
    base=Path(base); expected_count=int(expected_count)
    if expected_count<=0 or not re.fullmatch(r'[0-9a-f]{64}',str(expected_root)) or not re.fullmatch(r'[0-9a-f]{64}',str(expected_head)):
        raise RuntimeError('fast archive anchor args')
    ib=(base/'identity.json')
    if not ib.is_file() or ib.is_symlink(): raise RuntimeError('fast archive identity missing')
    ibr=ib.read_bytes(); ident=archive_mod.decode(ibr)
    if ibr!=archive_mod.canon(ident): raise RuntimeError('fast archive identity noncanonical')
    if set(ident)!={'schema','root_sha256','root_gzip_sha256','segment_size'} or ident.get('schema')!=archive_mod.SCHEMA:
        raise RuntimeError('fast archive identity schema')
    if ident.get('root_sha256')!=expected_root: raise RuntimeError('fast archive root mismatch')
    size=SEGMENT_SIZE if expected_segment_size is None else int(expected_segment_size)
    if ident.get('segment_size')!=size: raise RuntimeError('fast archive segment_size mismatch')
    gz=(base/'boundary_00000.json.gz')
    if not gz.is_file() or gz.is_symlink(): raise RuntimeError('fast archive root boundary missing')
    gzb=archive_mod.read(gz)
    if sha(gzb)!=ident.get('root_gzip_sha256'): raise RuntimeError('fast archive root gzip sha')
    root_raw=archive_mod.raw(gzb)
    if sha(root_raw)!=expected_root: raise RuntimeError('fast archive root raw sha')
    root_w=archive_mod.uh.restore_uh2(root_raw)
    if root_w.checkpoint()!=root_raw: raise RuntimeError('fast archive root canonical')
    nseg=(expected_count+size-1)//size
    expected_top={'identity.json','boundary_00000.json.gz'}|{f'segment_{n:05d}' for n in range(1,nseg+1)}
    got_top=set()
    for q in base.iterdir():
        if q.name in expected_top: got_top.add(q.name)
        else: raise RuntimeError('fast archive unexpected top entry: '+q.name)
    if got_top!=expected_top: raise RuntimeError('fast archive top inventory mismatch')
    prev=sha(ibr); fields=0; files_seen=0; bytes_seen=0; steps=0; final_raw=None
    for n in range(1,nseg+1):
        d=base/f'segment_{n:05d}'
        if not d.is_dir() or d.is_symlink(): raise RuntimeError('fast archive segment dir missing/non-dir')
        cb_path=d/'CLOSE.json'
        if not cb_path.is_file() or cb_path.is_symlink(): raise RuntimeError('fast archive CLOSE missing')
        cb=cb_path.read_bytes(); c=archive_mod.decode(cb)
        if cb!=archive_mod.canon(c): raise RuntimeError('fast archive CLOSE noncanonical')
        if c.get('schema')!=archive_mod.SCHEMA or c.get('segment')!=n: raise RuntimeError('fast archive CLOSE schema/segment')
        start=(n-1)*size+1; end=min(n*size,expected_count)
        if c.get('start')!=start or c.get('end')!=end: raise RuntimeError('fast archive CLOSE range')
        if c.get('previous')!=prev or c.get('root_sha256')!=expected_root: raise RuntimeError('fast archive CLOSE chain/root')
        fmap=c.get('files')
        if type(fmap) is not dict: raise RuntimeError('fast archive CLOSE files map')
        expected_names={archive_mod.name(k,i) for i in range(start,end+1) for k in archive_mod.KINDS}
        if set(fmap)!=expected_names: raise RuntimeError('fast archive CLOSE file list mismatch')
        disk_entries={q.name:q for q in d.iterdir() if q.name!='CLOSE.json'}
        if set(disk_entries)!=expected_names: raise RuntimeError('fast archive segment inventory mismatch')
        for nm in sorted(expected_names):
            q=disk_entries[nm]
            if not q.is_file() or q.is_symlink(): raise RuntimeError('fast archive nonregular '+nm)
            b=archive_mod.read(q); kind=nm.split('_',1)[0]
            ent=fmap[nm]
            if type(ent) is not dict or ent.get('bytes')!=len(b) or ent.get('sha256')!=sha(b):
                raise RuntimeError('fast archive entry bytes/sha mismatch '+nm)
            if set(ent)!={'bytes','sha256','raw_sha256'} or not re.fullmatch(r'[0-9a-f]{64}',str(ent.get('raw_sha256'))):
                raise RuntimeError('fast archive entry shape '+nm)
            if kind not in ('event','boundary'):
                if ent.get('raw_sha256')!=ent.get('sha256'):
                    raise RuntimeError('fast archive raw/sha mismatch '+nm)
            if kind=='event':
                steps+=1; fields+=FAST_EVENT_FIELDS
            files_seen+=1; bytes_seen+=len(b)
        prev=sha(cb)
        if n==nseg:
            if prev!=expected_head: raise RuntimeError('fast archive final CLOSE head mismatch')
            bpath=d/archive_mod.name('boundary',end)
            if not bpath.is_file() or bpath.is_symlink(): raise RuntimeError('fast archive final boundary missing')
            final_raw=archive_mod.raw(archive_mod.read(bpath))
    if prev!=expected_head or final_raw is None or steps!=expected_count:
        raise RuntimeError('fast archive count/head mismatch')
    w=archive_mod.uh.restore_uh2(final_raw)
    if w.checkpoint()!=final_raw or w.base.tick!=expected_count or w.base.cursor!=expected_count:
        raise RuntimeError('fast archive final world mismatch')
    return dict(verified=expected_count,closed=expected_count,head=prev,fields=fields,tail=None,
                end_checkpoint_sha256=sha(final_raw),
                summary=dict(mode='FAST_BYTE_CHAIN_NONREPLAY_V1',segments_closed=nseg,
                             files_verified=files_seen,file_bytes_verified=bytes_seen,steps=steps),
                terminal='COMPLETE_ANCHORED')

def receipt_paths(result):
    return [result, result.with_name(result.name + '.FAILURE_FALLBACK.json'),
            HOST_RECEIPT_DIR / (result.name + '.UH2_FAILURE_UNCERTAIN.json')]


def persist_failure_receipt(result, result_obj, storage=None):
    errors = []
    for target in receipt_paths(result):
        obj = dict(result_obj)
        if errors: obj['receipt_write_errors'] = list(errors)
        try:
            data = canon(obj) + b'\n'
            if len(data) > RECEIPT_CAP: raise ValueError('failure receipt exceeds cap')
            if storage is None: create_claim(target,data)
            else: storage.claim(target,data,emergency=True)
            return str(target), errors
        except Exception as exc:
            errors.append(dict(target=str(target), error=type(exc).__name__, message=str(exc)[:1024],
                               existing_path_must_be_preserved=os.path.lexists(target)))
    raise RuntimeError('failure receipt could not be persisted: ' + json.dumps(errors,sort_keys=True))


def ensure_bounded_git_scratch(path, other_paths, size=GIT_SCRATCH_FS_BYTES):
    """Create and verify a dedicated size-bounded tmpfs for all Git scratch.
    Failure receipts/archive stay on the main filesystem, outside this quota.
    """
    p=Path(path)
    if os.path.lexists(p): raise RuntimeError('bounded scratch path already exists')
    p.mkdir(mode=0o700)
    r=subprocess.run(['mount','-t','tmpfs','-o',f'size={int(size)},mode=0700','tmpfs',str(p)],capture_output=True,text=True)
    if r.returncode!=0 or not os.path.ismount(p):
        try:p.rmdir()
        except Exception:pass
        raise RuntimeError('failed to mount bounded git scratch tmpfs: '+r.stderr.strip()[:200])
    v=os.statvfs(p); total=v.f_blocks*v.f_frsize
    if total<=0 or total>int(size):
        raise RuntimeError(f'bounded git scratch filesystem capacity mismatch: {total} > {size}')
    st=os.stat(p)
    for q in other_paths:
        qp=Path(q)
        if qp.exists() and os.stat(qp).st_dev==st.st_dev:
            raise RuntimeError('bounded git scratch must be on a distinct filesystem from run evidence')
    du=shutil.disk_usage(p)
    return dict(path=str(p),size_bytes=int(size),total_bytes=total,free_bytes=du.free,mounted_by_runner=True)

def syncfs_path(path):
    import ctypes
    fd=os.open(str(path),os.O_RDONLY|os.O_DIRECTORY)
    try:
        libc=ctypes.CDLL(None,use_errno=True)
        rc=libc.syncfs(fd)
        if rc!=0:
            raise OSError(ctypes.get_errno(),'syncfs failed')
    finally:
        os.close(fd)

def fast_persist_bytes(p,b):
    from pathlib import Path as _P
    p=_P(p)
    if len(b)>4*1024*1024: raise ValueError('file cap')
    q=p.with_name('.'+p.name+'.partial')
    fd=os.open(q,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    try: write_all(fd,b)
    finally: os.close(fd)
    os.link(q,p,follow_symlinks=False)
    q.unlink()

def fast_mkdir_path(p):
    from pathlib import Path as _P
    _P(p).mkdir(mode=0o700)

@contextmanager
def fast_archive_context(archive_mod):
    orig_p,orig_m=archive_mod.persist,archive_mod.mkdir
    archive_mod.persist=fast_persist_bytes
    archive_mod.mkdir=fast_mkdir_path
    try: yield
    finally:
        archive_mod.persist=orig_p;archive_mod.mkdir=orig_m

def claim_core(d,u,dsha,usha,runner_sha):
    return dict(schema='u1r-uh2-origin200-long-claim-v1',
                state='DURABLY_CLAIMED_BEFORE_FIRST_CALL',
                runner_sha256=runner_sha,d_admission_sha256=dsha,user_authorization_sha256=usha,
                root_sha256=ROOT_SHA,budget_transitions=BUDGET,host_identity=actual_host_identity(),
                run_id=d['run_id'],bound_paths=d['paths'],one_shot_consumed=True,
                no_retry_after_interruption=True)

def verify_existing_claims(d,u,dsha,usha,runner_sha):
    paths=[GLOBAL_CLAIM_PATH,Path(d['paths']['claim_file']),Path(d['paths']['remote_claim_file'])]
    raws=[]
    for p in paths:
        if not p.is_file(): raise RuntimeError('resume claim missing: '+str(p))
        raws.append(p.read_bytes())
    if not (raws[0]==raws[1]==raws[2]): raise RuntimeError('resume claim bytes differ')
    try: obj=json.loads(raws[0])
    except Exception as exc: raise RuntimeError('resume claim JSON invalid: '+str(exc))
    if raws[0]!=canon(obj)+b'\n': raise RuntimeError('resume claim noncanonical')
    core=claim_core(d,u,dsha,usha,runner_sha)
    for k,v in core.items():
        if obj.get(k)!=v: raise RuntimeError('resume claim field mismatch: '+k)
    if type(obj.get('timestamp_unix')) not in (int,float): raise RuntimeError('resume claim timestamp missing')
    return sha(raws[0])

def next_resume_index(result):
    rb=Path(result).with_name(Path(result).name+'.RESUME_QUARANTINE')
    existing=sorted([p for p in rb.glob('resume_*') if p.is_dir()]) if rb.exists() else []
    return max([int(p.name.split('_')[-1]) for p in existing]+[0])+1

def resume_read_prefix(local,receipts_dir,archive_mod):
    rd=Path(receipts_dir)
    if not rd.is_dir(): raise RuntimeError('resume receipt directory missing')
    files={}
    for p in sorted(rd.iterdir()):
        if not p.is_file(): continue
        m=re.fullmatch(r'segment_(\d{5})\.json',p.name)
        if not m: raise RuntimeError('unexpected receipt file in resume: '+p.name)
        files[int(m.group(1))]=p
    if not files: raise RuntimeError('no published segment receipts to resume')
    nums=sorted(files)
    if nums!=list(range(1,nums[-1]+1)): raise RuntimeError('resume receipt segments not contiguous')
    K=nums[-1];last_raw=files[K].read_bytes()
    try:last=json.loads(last_raw)
    except Exception as exc: raise RuntimeError('resume last receipt invalid: '+str(exc))
    if last_raw!=canon(last)+b'\n': raise RuntimeError('resume last receipt noncanonical')
    last_count=last.get('count');last_head=last.get('head');last_published=last.get('published')
    exp_count=min(K*SEGMENT_SIZE,BUDGET)
    if last_count!=exp_count: raise RuntimeError(f'resume last receipt count {last_count} != {exp_count}')
    from uh2_i08_segment_publication import verify_receipt_files
    first=json.loads(files[1].read_bytes());initial_head=first.get('previous_published_commit')
    if not re.fullmatch(r'[0-9a-f]{40}',str(initial_head)): raise RuntimeError('resume initial commit missing')
    chain_head=sha(last_raw)
    vr=verify_receipt_files(rd,local,K,SEGMENT_SIZE,initial_head,chain_head)
    if not vr['complete']: raise RuntimeError('resume receipt chain invalid: '+json.dumps(vr,sort_keys=True))
    if vr['last_published_commit']!=last_published or vr['last_head']!=last_head or vr['last_count']!=last_count: raise RuntimeError('resume receipt last fields mismatch')
    close=archive_mod.segpath(Path(local),K)/'CLOSE.json'
    if not close.is_file(): raise RuntimeError('resume local close missing')
    cobj=archive_mod.decode(close.read_bytes())
    last_checkpoint=cobj.get('after_checkpoint_sha256')
    if not re.fullmatch(r'[0-9a-f]{64}',str(last_checkpoint)): raise RuntimeError('resume close checkpoint missing')
    return dict(segment=K,count=last_count,head=last_head,published=last_published,initial_head=initial_head,
                chain_head=chain_head,last_receipt=last,receipt_verify=vr,last_checkpoint=last_checkpoint)

def resume_restore_prefix(local,remote,result,archive_mod,info):
    K=info['segment'];last_count=info['count'];last_head=info['head']
    info['restore_started']=True
    resume_base=Path(result).with_name(Path(result).name+'.RESUME_QUARANTINE')
    idx=next_resume_index(result)
    qdir=resume_base/f'resume_{idx:04d}';qdir.mkdir(parents=True)
    info.update(resume_index=idx,quarantine_dir=str(qdir),moved=[])
    moved=info['moved']
    for label,base in (('archive',Path(local)),('cold_archive',Path(remote))):
        for p in sorted(base.glob('segment_*')):
            if not p.is_dir(): raise RuntimeError('unexpected segment object: '+str(p))
            m=re.fullmatch(r'segment_(\d{5})',p.name)
            if not m: raise RuntimeError('unexpected segment directory: '+str(p))
            if int(m.group(1))>K:
                dst=qdir/label/p.name;dst.parent.mkdir(parents=True,exist_ok=True)
                shutil.move(str(p),str(dst));moved.append(dict(source=str(p),destination=str(dst)))
    la=archive_mod.audit(Path(local),ROOT_SHA,last_count,last_head)
    ra=archive_mod.audit(Path(remote),ROOT_SHA,last_count,last_head)
    if la!=ra: raise RuntimeError('resume local/cold prefix audit mismatch')
    if la.get('tail') is not None: raise RuntimeError('resume prefix has tail')
    if la.get('end_checkpoint_sha256')!=info['last_checkpoint']: raise RuntimeError('resume endpoint checkpoint mismatch')
    bpath=archive_mod.segpath(Path(local),K)/archive_mod.name('boundary',last_count)
    cp=archive_mod.raw(archive_mod.read(bpath))
    if sha(cp)!=la['end_checkpoint_sha256']: raise RuntimeError('resume boundary hash mismatch')
    w=archive_mod.uh.restore_uh2(cp)
    if w.checkpoint()!=cp or w.base.cursor!=last_count or w.base.tick!=last_count: raise RuntimeError('resume world checkpoint mismatch')
    info.update(audit=la,world=w)
    return dict(info)

def run_authorized(args, step_fn=None, publisher_factory=None, production=False, resume=False, recovery=False):
    if resume and recovery: refusal('resume and recovery modes are mutually exclusive')
    d, u, dsha, usha, runner_sha = validate_authority(args.d_admission_file, args.user_authorization_file, args.host_identity, args.user_authorization_commit, args.d_admission_commit)
    rec_binding = validate_recovery_scope(d, u)
    if recovery and rec_binding is None: refusal('recovery authorization binding missing')
    if rec_binding is not None and not recovery: refusal('recovery authorization requires recovery mode')
    if production:
        validate_production_scope(d, u)
    native_default = bool(production and step_fn is None)
    if step_fn is None:
        if not production: refusal(NATIVE_BLOCKER)
        from u1r import unified_history_v2 as uh
        step_fn = uh.step_uh2
    local = Path(args.archive_root).resolve(); remote = Path(args.remote_archive_root).resolve()
    claim_l = Path(args.claim_file).resolve(); claim_r = Path(args.remote_claim_file).resolve()
    result = Path(args.result_file).resolve()
    try:
        check_bound_paths(d, args)
    except Exception as exc:
        refusal(str(exc))
    qdir = result.with_name(result.name + '.QUARANTINE')
    publish_receipts_dir = result.with_name(result.name + '.SEGMENT_RECEIPTS')
    audit_local_path = result.with_name(result.name + '.LOCAL_AUDIT.json')
    audit_remote_path = result.with_name(result.name + '.REMOTE_AUDIT.json')
    recovery_journal_path = result.with_name(result.name + '.RECOVERY_JOURNAL.json')
    resume_idx=next_resume_index(result) if resume else None
    if resume:
        if not result.parent.exists(): refusal('run parent missing')
        if os.path.lexists(result) or os.path.lexists(audit_local_path) or os.path.lexists(audit_remote_path):
            refusal('resume requires absent result/audit attachments')
        if not local.is_dir() or not remote.is_dir(): refusal('resume archive roots missing')
        publish_scratch=result.with_name(result.name + f'.PUBLISH_SCRATCH_RESUME_{resume_idx:04d}')
        resume_journal_path=result.with_name(result.name + f'.RESUME_{resume_idx:04d}.json')
        if os.path.lexists(publish_scratch) or os.path.lexists(resume_journal_path):
            refusal('resume scratch/journal path already exists')
        if not (publish_receipts_dir.is_dir()): refusal('resume receipt directory missing')
    elif recovery:
        if not result.parent.exists(): refusal('run parent missing')
        if not local.is_dir() or not remote.is_dir(): refusal('recovery archive roots missing')
        publish_scratch = result.with_name(result.name + '.PUBLISH_SCRATCH')
        resume_journal_path = None
        recovery_destinations = [claim_l,claim_r,GLOBAL_CLAIM_PATH,qdir,publish_scratch,publish_receipts_dir,
                                 audit_local_path,audit_remote_path,recovery_journal_path,*receipt_paths(result)]
        if len(set(recovery_destinations))!=len(recovery_destinations) or any(x in y.parents or y in x.parents for i,x in enumerate(recovery_destinations) for y in recovery_destinations[i+1:]):
            refusal('derived recovery storage paths overlap')
        if any(os.path.lexists(p) for p in recovery_destinations):
            refusal('recovery claim/result/scratch path already exists (no retry)')
    else:
        publish_scratch = result.with_name(result.name + '.PUBLISH_SCRATCH')
        resume_journal_path=None
        destinations = [local,remote,claim_l,claim_r,GLOBAL_CLAIM_PATH,qdir,publish_scratch,publish_receipts_dir,
                        audit_local_path,audit_remote_path,*receipt_paths(result)]
        if recovery: destinations.append(recovery_journal_path)
        if len(set(destinations))!=len(destinations) or any(x in y.parents or y in x.parents for i,x in enumerate(destinations) for y in destinations[i+1:]):
            refusal('derived storage paths overlap')
        if any(os.path.lexists(p) for p in destinations):
            refusal('archive/claim/result/global-claim path already exists (no retry)')
    if not remote.parent.exists(): refusal('remote root parent missing')
    try:
        check_resources(local, remote, 0)
    except Exception as exc:
        refusal(str(exc))
    scratch_info=None
    if production and not resume:
        try:
            scratch_info=ensure_bounded_git_scratch(publish_scratch,
                [result.parent,local.parent,remote.parent,claim_l.parent,claim_r.parent],GIT_SCRATCH_FS_BYTES)
        except Exception as exc:
            refusal('bounded git scratch unavailable: '+str(exc))
    storage = RunStorage(bounded_scratch_root=(publish_scratch if (production and not resume) else None),
                         bounded_scratch_cap=(GIT_SCRATCH_FS_BYTES if (production and not resume) else None))
    publisher = None
    recovery_finalized = False
    attempt_count = 0; completed = 0; fields = 0; local_bytes = 0; mirror_bytes = 0
    result_obj = dict(schema='u1r-uh2-origin200-long-result-v1', state='FAILED', executed=False,
                      runner_sha256=runner_sha, d_admission_sha256=dsha, user_authorization_sha256=usha,
                      budget_transitions=BUDGET, host_identity=actual_host_identity(), run_id=d['run_id'],
                      production_mode=production, production_scope=PRODUCTION_SCOPE,
                      publication_url=PUBLICATION_URL, publication_branch=d.get('publication_branch'),
                      publication_mode=PUBLICATION_MODE, capacity_policy=CAPACITY_POLICY,
                      resume_policy=RESUME_POLICY, concurrency_policy=CONCURRENCY_POLICY,
                      io_compression_workers=IO_COMPRESSION_WORKERS,
                      bounded_git_scratch=scratch_info,
                      claim_global_sha256=None, claim_local_sha256=None, claim_remote_sha256=None,
                      attempt_count=0, completed=0, claim_status=dict.fromkeys(('global','local','remote'),'NOT_ATTEMPTED'),
                      no_retry_after_claim_attempt=True)
    if recovery:
        result_obj['recovery_mode']=True
    compression_pool=ThreadPoolExecutor(max_workers=IO_COMPRESSION_WORKERS) if production else None
    try:
        archive_mod = __import__('uh2_segment_archive')
        if resume:
            # All read-only checks happen BEFORE any archive/cold mutation.
            claim_sha=verify_existing_claims(d,u,dsha,usha,runner_sha)
            resume_info=resume_read_prefix(local,publish_receipts_dir,archive_mod)
            if production:
                scratch_info=ensure_bounded_git_scratch(publish_scratch,
                    [result.parent,local.parent,remote.parent,claim_l.parent,claim_r.parent],GIT_SCRATCH_FS_BYTES)
                result_obj['bounded_git_scratch']=scratch_info
                storage.bounded_scratch_root=Path(publish_scratch).resolve()
                storage.bounded_scratch_cap=GIT_SCRATCH_FS_BYTES
            else:
                publish_scratch.mkdir(mode=0o700)
            # Build publisher and verify remote state/history BEFORE quarantine.
            if publisher_factory is None and production:
                from uh2_i08_segment_publication import Publisher
                def production_factory(local,remote,storage):
                    return Publisher(PUBLICATION_URL, d['publication_branch'], resume_info['published'], publish_scratch/'work',
                                     storage, ROOT_SHA, SEGMENT_SIZE, d['run_id'],
                                     allow_production=True, initial_state_head=None,
                                     receipt_dir=publish_receipts_dir)
                publisher_factory=production_factory
            if publisher_factory is not None:
                publisher=publisher_factory(local,remote,storage)
            if publisher is None or not hasattr(publisher,'attach_resume'): raise RuntimeError('resume publisher missing attach_resume')
            publisher.attach_resume(local,resume_info['published'],resume_info['segment'],resume_info['count'],
                resume_info['head'],resume_info['last_checkpoint'],resume_info['initial_head'],
                resume_info['chain_head'],resume_info['last_receipt'])
            # Only after all prechecks pass, quarantine unaccepted segments and restore prefix.
            resume_info=resume_restore_prefix(local,remote,result,archive_mod,resume_info)
            for root in (local,remote,publish_receipts_dir,result.with_name(result.name+'.RESUME_QUARANTINE')):
                if root.exists(): storage.reconcile_tree(root,'resume_scan',False)
            for cpath in (claim_l,claim_r,GLOBAL_CLAIM_PATH): storage.observe(cpath)
            if storage.max_used() > STORAGE_BOUND - RECEIPT_RESERVE:
                raise RuntimeError('resume prefix exceeds storage bound')
            claim_status={k:'DURABLE_VERIFIED' for k in ('global','local','remote')}
            result_obj.update(claim_global_sha256=claim_sha,claim_local_sha256=claim_sha,claim_remote_sha256=claim_sha,
                              claim_status=claim_status,
                              resumed_from_segment=resume_info['segment'],resumed_from_count=resume_info['count'],
                              resume_index=resume_info['resume_index'],resume_quarantine=resume_info['quarantine_dir'],
                              resume_moved_paths=resume_info['moved'])
            storage.claim(resume_journal_path,canon(dict(schema='UH2_RESUME_JOURNAL_V1',
                runner_sha256=runner_sha,d_admission_sha256=dsha,user_authorization_sha256=usha,run_id=d['run_id'],
                resume_index=resume_info['resume_index'],last_published_segment=resume_info['segment'],
                last_published_count=resume_info['count'],last_published_head=resume_info['head'],
                last_published_commit=resume_info['published'],receipt_chain_head=resume_info['chain_head'],
                quarantine_dir=resume_info['quarantine_dir'],moved=resume_info['moved'],
                resumed_at_unix=time.time()))+b'\n')
            result_obj['resume_journal_path']=str(resume_journal_path)
            w=resume_info['world'];head=resume_info['head'];last_count=resume_info['count'];K=resume_info['segment']
            attempt_count=last_count;completed=last_count;fields=resume_info['audit']['fields']
            n=K;start=0;first=None;entries={}
        elif recovery:
            # Read-only validation of immutable v18 failure evidence and local/
            # cold archive prefix BEFORE any new claim or archive mutation.
            old = validate_recovery_runtime(rec_binding, d, args, result, archive_mod)
            st = rec_binding['remote_state']
            K = rec_binding['failed_segment']; last_count = st['count']
            la = fast_archive_verify(local, ROOT_SHA, last_count, st['head'], archive_mod)
            ra = fast_archive_verify(remote, ROOT_SHA, last_count, st['head'], archive_mod)
            if la != ra: raise RuntimeError('recovery local/cold archive audit mismatch')
            if la.get('verified') != last_count or la.get('closed') != last_count or la.get('tail') is not None:
                raise RuntimeError('recovery archive not fully closed at expected count')
            if la.get('head') != st['head']: raise RuntimeError('recovery archive head mismatch')
            bpath = archive_mod.segpath(local, K) / archive_mod.name('boundary', last_count)
            if not bpath.is_file(): raise RuntimeError('recovery boundary missing')
            cp = archive_mod.raw(archive_mod.read(bpath))
            if sha(cp) != la.get('end_checkpoint_sha256'): raise RuntimeError('recovery boundary checkpoint hash mismatch')
            w = archive_mod.uh.restore_uh2(cp)
            if w.checkpoint() != cp or w.base.cursor != last_count or w.base.tick != last_count:
                raise RuntimeError('recovery world checkpoint mismatch')
            # Validated old prefix accounting (fail-closed; no unverified recovery claims).
            attempt_count = old['v18_result']['attempt_count']
            completed = old['v18_result']['completed']
            fields = la['fields']
            local_bytes = old['v18_result'].get('segment_payload_local_bytes', 0)
            mirror_bytes = old['v18_result'].get('segment_payload_mirror_bytes', 0)
            result_obj.update(v18_result_file=rec_binding['v18_result_file'],
                              v18_result_sha256=rec_binding['v18_result_sha256'],
                              v18_receipt_chain_head=rec_binding['v18_receipt_chain_head'],
                              recovered_segment=K, recovered_count=last_count)
            for root in (local,remote,Path(rec_binding['v18_receipts_dir'])):
                if root.exists(): storage.reconcile_tree(root,'recovery_scan',False)
            for cpath in rec_binding['v18_claim_files'].values():
                storage.observe(Path(cpath))
            if storage.max_used() > STORAGE_BOUND - RECEIPT_RESERVE:
                raise RuntimeError('recovery prefix exceeds storage bound')
            if publisher_factory is None and production:
                from uh2_i08_segment_publication import Publisher
                def recovery_factory(local,remote,storage):
                    return Publisher(PUBLICATION_URL, d['publication_branch'], None, publish_scratch/'work',
                                     storage, ROOT_SHA, SEGMENT_SIZE, d['run_id'],
                                     allow_production=True, initial_state_head=None,
                                     receipt_dir=publish_receipts_dir)
                publisher_factory=recovery_factory
            if publisher_factory is not None:
                publisher=publisher_factory(local,remote,storage)
            if publisher is None or not hasattr(publisher,'recover_published') or not hasattr(publisher,'finalize_recovered'):
                raise RuntimeError('recovery publisher missing recover/finalize methods')
            # All remote parent/state/tree/payload verification happens BEFORE
            # any new claim or evidence mutation (read-only wrt evidence).
            info = publisher.recover_published(local,remote,K,rec_binding,old['last_receipt'],
                                               old['chain_head'],old['initial_head'],audits={'local':la,'remote':ra})
            mirror_bytes += info['restored_bytes']
            # Only after complete read-only verification: write new one-shot claims.
            claims = dict(claim_core(d,u,dsha,usha,runner_sha),timestamp_unix=time.time())
            payload = canon(claims) + b'\n'
            for name, path in (('global',GLOBAL_CLAIM_PATH),('local',claim_l),('remote',claim_r)):
                result_obj['claim_status'][name] = 'ATTEMPTED_UNCERTAIN_NO_RETRY'
                result_obj['claim_'+name+'_sha256'] = storage.claim(path,payload)
                result_obj['claim_status'][name] = 'DURABLE_VERIFIED'
            claim_sha = result_obj['claim_global_sha256']
            for cpath in (claim_l,claim_r,GLOBAL_CLAIM_PATH):
                storage.observe(cpath)
            from uh2_i08_segment_publication import verify_receipt_files, append_segment_receipt
            if os.path.lexists(publish_receipts_dir): raise RuntimeError('recovery receipts dir already exists')
            storage.checked(publish_receipts_dir,0,lambda: publish_receipts_dir.mkdir(mode=0o700),directory=True)
            for k in range(1, rec_binding['v18_receipt_count']+1):
                rawk = (Path(rec_binding['v18_receipts_dir'])/f'segment_{k:05d}.json').read_bytes()
                storage.claim(publish_receipts_dir/f'segment_{k:05d}.json', rawk)
            vcp = verify_receipt_files(publish_receipts_dir,local,rec_binding['v18_receipt_count'],SEGMENT_SIZE,
                                       old['initial_head'],old['chain_head'])
            if not vcp['complete']: raise RuntimeError('recovery receipt prefix copy verification failed')
            rec_obj = dict(segment=info['segment'],count=info['count'],head=info['head'],
                           manifest_sha256=info['manifest_sha256'],staged=info['staged_commit'],
                           published=info['published_commit'],previous_published_commit=info['previous_published_commit'],
                           source_files=info['source_files'],restored_bytes=info['restored_bytes'],
                           initial_publication_storage=None,
                           recovery=dict(schema=RECOVERY_RECEIPT_SCHEMA,
                               v18_result_sha256=rec_binding['v18_result_sha256'],
                               v18_runner_sha256=rec_binding['v18_runner_sha256'],
                               v18_receipt_chain_head=old['chain_head'],
                               v18_last_receipt_sha256=rec_binding['v18_last_receipt_sha256'],
                               remote_published_commit=info['published_commit'],
                               remote_staged_commit=info['staged_commit'],
                               remote_previous_published_commit=info['previous_published_commit'],
                               fresh_remote_published_readback=True,
                               historical_storage_metrics_available=False,
                               recovery_runner_sha256=runner_sha,
                               d_admission_sha256=dsha,user_authorization_sha256=usha))
            rpath, rdigest, rec_obj = append_segment_receipt(publish_receipts_dir, rec_obj,
                                                             old['chain_head'], storage)
            publisher.finalize_recovered(local,rec_obj,rpath,rdigest)
            recovery_finalized = True
            storage.claim(recovery_journal_path, canon(dict(schema='UH2_V19_RECOVERY_JOURNAL_V1',
                runner_sha256=runner_sha,d_admission_sha256=dsha,user_authorization_sha256=usha,run_id=d['run_id'],
                v18_result_sha256=rec_binding['v18_result_sha256'],v18_receipt_chain_head=old['chain_head'],
                recovered_segment=info['segment'],recovered_count=info['count'],recovered_head=info['head'],
                recovered_manifest_sha256=info['manifest_sha256'],staged_commit=info['staged_commit'],
                published_commit=info['published_commit'],previous_published_commit=info['previous_published_commit'],
                receipt_sha256=rdigest,receipt_path=rpath,precomputed_fields=la['fields'],
                recovered_at_unix=time.time()))+b'\n')
            storage.reconcile_tree(publish_receipts_dir,'recovery_receipts_scan',False)
            storage.observe(recovery_journal_path)
            result_obj.update(claim_global_sha256=claim_sha,claim_local_sha256=claim_sha,claim_remote_sha256=claim_sha,
                              claim_status={k:'DURABLE_VERIFIED' for k in ('global','local','remote')},
                              recovered_segment=info['segment'],recovered_count=info['count'],
                              recovered_from_v18_result_sha256=rec_binding['v18_result_sha256'],
                              recovery_receipt_path=str(rpath),recovery_receipt_sha256=rdigest,
                              recovery_chain_head=rdigest,recovery_restored_bytes=info['restored_bytes'],
                              recovery_journal_path=str(recovery_journal_path))
            head = info['head']
            n = K; start = 0; first = None; entries = {}
        else:
            claims = dict(claim_core(d,u,dsha,usha,runner_sha),timestamp_unix=time.time())
            payload = canon(claims) + b'\n'
            for name, path in (('global',GLOBAL_CLAIM_PATH),('local',claim_l),('remote',claim_r)):
                result_obj['claim_status'][name] = 'ATTEMPTED_UNCERTAIN_NO_RETRY'
                result_obj['claim_'+name+'_sha256'] = storage.claim(path,payload)
                result_obj['claim_status'][name] = 'DURABLE_VERIFIED'
            with fast_archive_context(archive_mod), storage.archive_writes(archive_mod):
                root_gz = ROOT_GZ.read_bytes()
                w, head0 = archive_mod.begin(local, root_gz, ROOT_SHA, SEGMENT_SIZE)
                wr, head0r = archive_mod.begin(remote, root_gz, ROOT_SHA, SEGMENT_SIZE)
                if head0 != head0r: raise RuntimeError('local/remote identity mismatch')
                head=head0;last_count=0;n=0;start=0;first=None;entries={}
                if publisher_factory is None and production:
                    from uh2_i08_segment_publication import Publisher
                    init_head = sha((local/'identity.json').read_bytes())
                    def production_factory(local,remote,storage):
                        return Publisher(PUBLICATION_URL, d['publication_branch'], None, publish_scratch/'work',
                                         storage, ROOT_SHA, SEGMENT_SIZE, d['run_id'],
                                         allow_production=True, initial_state_head=init_head,
                                         receipt_dir=publish_receipts_dir)
                    publisher_factory=production_factory
                if publisher_factory is not None:
                    publisher=publisher_factory(local,remote,storage)
                if production:
                    if publisher is None or not hasattr(publisher,'initialize'): raise RuntimeError('production publisher missing initialize')
                    publisher.initialize()
                # loop handled below inside same with for normal flow
                tracker = archive_mod.Lifecycle('LONG_RUN', w.base.rows)
                for i in range(last_count + 1, BUDGET + 1):
                    if i == 1 or (i - 1) % SEGMENT_SIZE == 0:
                        n = (i - 1) // SEGMENT_SIZE + 1
                        dseg = archive_mod.segpath(local, n); archive_mod.mkdir(dseg)
                        start = i; first = sha(w.checkpoint()); entries = {}
                    check_resources(local, remote, storage.max_used())
                    storage.pre_call(dseg,remote)
                    attempt = dict(before=w.digest(), before_checkpoint_sha256=sha(w.checkpoint()), state='ABOUT_TO_CALL_NO_RETRY', step=i)
                    ab = checked_bytes('attempt', canon(attempt))
                    archive_mod.persist(dseg / archive_mod.name('attempt', i), ab)
                    local_bytes += len(ab); attempt_count += 1
                    before_w = w
                    after, event = step_fn(before_w)
                    event_raw = canon(event); boundary_raw = after.checkpoint()
                    if compression_pool is not None:
                        fe=compression_pool.submit(gz,event_raw); fb=compression_pool.submit(gz,boundary_raw)
                        event_file=fe.result(); boundary_file=fb.result()
                    else:
                        event_file = gz(event_raw); boundary_file = gz(boundary_raw)
                    try:
                        checked_bytes('event', event_file); checked_bytes('boundary', boundary_file)
                    except ValueError:
                        archive_mod.mkdir(qdir)
                        qb1, _ = persist_oversize_quarantine(qdir, f'event_{i:05d}', event_file, archive_mod)
                        qb2, _ = persist_oversize_quarantine(qdir, f'boundary_{i:05d}', boundary_file, archive_mod)
                        local_bytes += qb1 + qb2
                        raise
                    archive_mod.persist(dseg / archive_mod.name('event', i), event_file)
                    archive_mod.persist(dseg / archive_mod.name('boundary', i), boundary_file)
                    local_bytes += len(event_file) + len(boundary_file)
                    verified = dict(checkpoint_sha256=sha(boundary_raw), event_sha256=sha(event_raw), step=i, world_digest=after.digest())
                    vb = checked_bytes('verified', canon(verified))
                    unit = {'attempt': ab, 'event': event_file, 'boundary': boundary_file, 'verified': vb}
                    verified_after, mfields = archive_mod.check_unit(before_w, i, unit, tracker)
                    if verified_after.checkpoint() != after.checkpoint(): raise RuntimeError('verified after mismatch')
                    archive_mod.persist(dseg / archive_mod.name('verified', i), vb)
                    local_bytes += len(vb); fields += mfields; completed = i; w = after
                    for kind in archive_mod.KINDS:
                        entries[archive_mod.name(kind, i)] = archive_mod.info(unit[kind], kind)
                    if i % SEGMENT_SIZE == 0 or i == BUDGET:
                        image = archive_mod.close_image(n, start, i, head, ROOT_SHA, first, sha(w.checkpoint()), entries)
                        cb = canon(image)
                        archive_mod.persist(dseg / 'CLOSE.json', cb); local_bytes += len(cb); head = sha(cb)
                        
                        syncfs_path(local)

                        mbytes = mirror_segment(local, remote, n, archive_mod,publisher,storage); mirror_bytes += mbytes
        if resume or recovery:
            with fast_archive_context(archive_mod), storage.archive_writes(archive_mod):
                tracker = archive_mod.Lifecycle('LONG_RUN', w.base.rows)
                for i in range(last_count + 1, BUDGET + 1):
                    if (i - 1) % SEGMENT_SIZE == 0:
                        n = (i - 1) // SEGMENT_SIZE + 1
                        dseg = archive_mod.segpath(local, n); archive_mod.mkdir(dseg)
                        start = i; first = sha(w.checkpoint()); entries = {}
                    check_resources(local, remote, storage.max_used())
                    storage.pre_call(dseg,remote)
                    attempt = dict(before=w.digest(), before_checkpoint_sha256=sha(w.checkpoint()), state='ABOUT_TO_CALL_NO_RETRY', step=i)
                    ab = checked_bytes('attempt', canon(attempt))
                    archive_mod.persist(dseg / archive_mod.name('attempt', i), ab)
                    local_bytes += len(ab); attempt_count += 1
                    before_w = w
                    after, event = step_fn(before_w)
                    event_raw = canon(event); boundary_raw = after.checkpoint()
                    if compression_pool is not None:
                        fe=compression_pool.submit(gz,event_raw); fb=compression_pool.submit(gz,boundary_raw)
                        event_file=fe.result(); boundary_file=fb.result()
                    else:
                        event_file = gz(event_raw); boundary_file = gz(boundary_raw)
                    try:
                        checked_bytes('event', event_file); checked_bytes('boundary', boundary_file)
                    except ValueError:
                        archive_mod.mkdir(qdir)
                        qb1, _ = persist_oversize_quarantine(qdir, f'event_{i:05d}', event_file, archive_mod)
                        qb2, _ = persist_oversize_quarantine(qdir, f'boundary_{i:05d}', boundary_file, archive_mod)
                        local_bytes += qb1 + qb2
                        raise
                    archive_mod.persist(dseg / archive_mod.name('event', i), event_file)
                    archive_mod.persist(dseg / archive_mod.name('boundary', i), boundary_file)
                    local_bytes += len(event_file) + len(boundary_file)
                    verified = dict(checkpoint_sha256=sha(boundary_raw), event_sha256=sha(event_raw), step=i, world_digest=after.digest())
                    vb = checked_bytes('verified', canon(verified))
                    unit = {'attempt': ab, 'event': event_file, 'boundary': boundary_file, 'verified': vb}
                    verified_after, mfields = archive_mod.check_unit(before_w, i, unit, tracker)
                    if verified_after.checkpoint() != after.checkpoint(): raise RuntimeError('verified after mismatch')
                    archive_mod.persist(dseg / archive_mod.name('verified', i), vb)
                    local_bytes += len(vb); fields += mfields; completed = i; w = after
                    for kind in archive_mod.KINDS:
                        entries[archive_mod.name(kind, i)] = archive_mod.info(unit[kind], kind)
                    if i % SEGMENT_SIZE == 0 or i == BUDGET:
                        image = archive_mod.close_image(n, start, i, head, ROOT_SHA, first, sha(w.checkpoint()), entries)
                        cb = canon(image)
                        archive_mod.persist(dseg / 'CLOSE.json', cb); local_bytes += len(cb); head = sha(cb)
                        
                        syncfs_path(local)

                        mbytes = mirror_segment(local, remote, n, archive_mod,publisher,storage); mirror_bytes += mbytes
        check_resources(local, remote, storage.max_used())
        if recovery:
            local_audit = fast_archive_verify(local, ROOT_SHA, BUDGET, head, archive_mod)
            remote_audit = fast_archive_verify(remote, ROOT_SHA, BUDGET, head, archive_mod)
        else:
            local_audit = archive_mod.audit(local, ROOT_SHA, BUDGET, head)
            remote_audit = archive_mod.audit(remote, ROOT_SHA, BUDGET, head)
        if local_audit != remote_audit: raise RuntimeError('local/remote audit mismatch')
        lab=canon(local_audit)+b'\n';rab=canon(remote_audit)+b'\n'
        storage.claim(audit_local_path,lab);storage.claim(audit_remote_path,rab)
        def audit_meta(meta,path,raw):
            return dict(path=str(path),sha256=sha(raw),bytes=len(raw),verified=meta.get('verified'),
                        closed=meta.get('closed'),fields=meta.get('fields'),head=meta.get('head'),
                        end_checkpoint_sha256=meta.get('end_checkpoint_sha256'),
                        tail_present=meta.get('tail') is not None,terminal=meta.get('terminal'))
        expected_segments=(BUDGET+SEGMENT_SIZE-1)//SEGMENT_SIZE
        terminal=None
        if publisher is not None and hasattr(publisher,'verify_terminal'):
            terminal=publisher.verify_terminal(local,expected_segments)
            if not terminal.get('terminal_complete'):
                small=dict(complete=terminal.get('complete'),receipt_chain=terminal.get('receipt_chain'),
                           remote_tip=terminal.get('remote_tip'),expected_tip=terminal.get('expected_tip'),
                           missing_count=terminal.get('missing_count'),error_count=terminal.get('error_count'))
                raise RuntimeError('terminal receipt/Git chain verification failed: '+json.dumps(small,sort_keys=True))
        elif production:
            raise RuntimeError('production publisher missing verify_terminal')
        final_state = ('PASS_UH2_ORIGIN200_LONG_68488' if (production and native_default)
                       else ('PASS_PRODUCTION_MECHANICS_FIXTURE_NOT_ADMITTED' if production
                             else 'PASS_FIXTURE_REPLAY_ONLY_NOT_ADMITTED'))
        pub_summary=(publisher.summary(local,expected_segments) if publisher is not None and hasattr(publisher,'summary') else None)
        result_obj.update(state=final_state, executed=bool(production and native_default),
                          completed=completed, attempt_count=attempt_count, fields=fields,
                          close_head=head, end_checkpoint_sha256=local_audit['end_checkpoint_sha256'],
                          local_audit_attachment=audit_meta(local_audit,audit_local_path,lab),
                          remote_audit_attachment=audit_meta(remote_audit,audit_remote_path,rab),
                          audits_equal=True,
                          segment_payload_local_bytes=local_bytes, segment_payload_mirror_bytes=mirror_bytes,
                          storage_before_receipt=storage.snapshot(),
                          budget_exhausted=True, fixture_budget_exhausted=not production,
                          publication_summary=pub_summary,publication_terminal=terminal)
        rb = canon(result_obj) + b'\n'
        if len(rb)>RECEIPT_CAP: raise ValueError('success receipt exceeds cap')
        storage.claim(result,rb,emergency=True)
        print(json.dumps({'state': result_obj['state'], 'completed': completed}, sort_keys=True))
    except Exception as exc:
        if resume:
            # Report actual on-disk state even if failure happened after quarantine.
            try:
                for root in (local,remote,publish_receipts_dir,result.with_name(result.name+'.RESUME_QUARANTINE')):
                    if root.exists(): storage.reconcile_tree(root,'resume_failure_scan',False)
                for cpath in (claim_l,claim_r,GLOBAL_CLAIM_PATH):
                    if cpath.exists(): storage.observe(cpath)
                if isinstance(locals().get('resume_info'),dict):
                    ri=resume_info
                    if 'quarantine_dir' in ri: result_obj['resume_quarantine']=ri.get('quarantine_dir')
                    if 'moved' in ri: result_obj['resume_moved_paths']=ri.get('moved')
                    if 'resume_index' in ri: result_obj['resume_index']=ri.get('resume_index')
                    if 'segment' in ri:
                        result_obj['resumed_from_segment']=ri.get('segment');result_obj['resumed_from_count']=ri.get('count')
                    if ri.get('restore_started'):
                        storage.uncertain_operations.append('resume_restore_failed_after_quarantine')
            except Exception as scan_exc:
                storage.uncertain_operations.append('resume_failure_scan_error:'+type(scan_exc).__name__)
        elif recovery:
            try:
                for root in (local,remote,publish_receipts_dir,Path(rec_binding['v18_receipts_dir'])):
                    if root.exists(): storage.reconcile_tree(root,'recovery_failure_scan',False)
                for cpath in (claim_l,claim_r,GLOBAL_CLAIM_PATH):
                    if cpath.exists(): storage.observe(cpath)
                for cpath in rec_binding['v18_claim_files'].values():
                    if Path(cpath).exists(): storage.observe(Path(cpath))
            except Exception as scan_exc:
                storage.uncertain_operations.append('recovery_failure_scan_error:'+type(scan_exc).__name__)
        result_obj.update(state='FAILED', executed=False, error=str(exc)[:2048], error_type=type(exc).__name__,
                          completed=completed, attempt_count=attempt_count,
                          segment_payload_local_bytes=local_bytes, segment_payload_mirror_bytes=mirror_bytes,
                          storage_before_receipt=storage.snapshot(),
                          publication_summary=(publisher.summary(local,getattr(publisher,'seq',0)) if publisher is not None and hasattr(publisher,'summary') else None),
                          publication_uncertain=((recovery and not recovery_finalized) or (publisher is not None and publisher.failed)))
        try:
            receipt_path, receipt_errors = persist_failure_receipt(result, result_obj, storage)
            result_obj['failure_receipt_path'] = receipt_path
        except Exception as receipt_exc:
            raise RuntimeError('fatal: ' + str(exc) + '; failure receipt persistence failed: ' + str(receipt_exc))
        raise SystemExit(2)
    finally:
        if compression_pool is not None:
            compression_pool.shutdown(wait=True)

def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description='UH2 origin200 long runner (D/user gated; no implicit execution)')
    ap.add_argument('--preflight-only', action='store_true')
    ap.add_argument('--validate-authority-only', action='store_true')
    ap.add_argument('--execute-after-d-admission', action='store_true')
    ap.add_argument('--resume-after-interruption', action='store_true')
    ap.add_argument('--recover-v18-published-unreceipted', action='store_true')
    ap.add_argument('--d-admission-file'); ap.add_argument('--user-authorization-file')
    ap.add_argument('--user-authorization-commit'); ap.add_argument('--d-admission-commit')
    ap.add_argument('--archive-root'); ap.add_argument('--remote-archive-root')
    ap.add_argument('--claim-file'); ap.add_argument('--remote-claim-file')
    ap.add_argument('--result-file'); ap.add_argument('--host-identity')
    args = ap.parse_args(argv)
    if sum((args.preflight_only,args.validate_authority_only,args.execute_after_d_admission)) != 1:
        refusal('exactly one mode required')
    if args.resume_after_interruption and not args.execute_after_d_admission:
        refusal('--resume-after-interruption requires --execute-after-d-admission')
    if args.recover_v18_published_unreceipted and not args.execute_after_d_admission:
        refusal('--recover-v18-published-unreceipted requires --execute-after-d-admission')
    if args.recover_v18_published_unreceipted and args.resume_after_interruption:
        refusal('recovery and resume flags are mutually exclusive')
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
        pst=production_scope_status(d,u)
        print(canon(dict(valid=True, native_admitted=False, native_blocker=NATIVE_BLOCKER,
                         production_fields_ready=pst['ready'],
                         missing_d_production_fields=pst['d_missing'],
                         missing_u_production_fields=pst['u_missing'],
                         d_admission_sha256=dsha, user_authorization_sha256=usha, runner_sha256=rsha)).decode()); return 0
    if not args.execute_after_d_admission: refusal('explicit --preflight-only or --execute-after-d-admission required')
    need = ['d_admission_file', 'user_authorization_file', 'd_admission_commit', 'user_authorization_commit', 'archive_root', 'remote_archive_root', 'claim_file', 'remote_claim_file', 'result_file', 'host_identity']
    if any(not getattr(args, n) for n in need): refusal('missing execute binding argument')
    run_authorized(args, production=True, resume=args.resume_after_interruption,
                   recovery=args.recover_v18_published_unreceipted); return 0

if __name__ == '__main__':
    main()
