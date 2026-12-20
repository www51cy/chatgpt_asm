"""D independent read-only audit verifier for A's TAIL_BUDGET + CAS lease rehearsal.

No natural units, no window/origin execution, no authorization issuance.
Writes only science/D09_I08_REMOTE_WINDOW/tail_budget_verified.json.
"""
import sys, os, json, hashlib, subprocess, re, copy, importlib.util
from pathlib import Path
sys.dont_write_bytecode = True
assert 'D09_NATURAL_AUTHORIZATION' not in os.environ, 'natural token must be absent'
ROOT = Path(__file__).resolve().parents[2]
WP = ROOT / 'artifacts/D09_I08_ORIGIN144/window_publish'
SCI = ROOT / 'science/D09_I08_REMOTE_WINDOW'
LE = WP / 'lease_evidence'
RR = ROOT / 'artifacts/D09_I08_ORIGIN144/remote_recovery'

def H(b):
    return hashlib.sha256(b).hexdigest()
def J(o):
    return json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
def sha(p):
    return H(Path(p).read_bytes())
def rj(p):
    b = Path(p).read_bytes(); return json.loads(b), b
def git(*args, check=True, timeout=40):
    p = subprocess.run(['git', *args], cwd=ROOT, capture_output=True, timeout=timeout)
    if check and p.returncode != 0:
        raise AssertionError('git failed: %r: %s' % (args, p.stderr.decode(errors='replace')))
    return p.stdout
def gitblob(revpath):
    return git('cat-file', 'blob', revpath)

checks = {}
def ck(name, cond, detail=None):
    if not cond:
        raise AssertionError('CHECK FAILED: ' + name + (': ' + repr(detail) if detail is not None else ''))
    checks[name] = detail if detail is not None else 'PASS'

def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, str(path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

# ---------- 1. commit/ref/workspace bindings ----------
HEAD = git('rev-parse', 'HEAD').decode().strip()
ck('binding::head_expected', HEAD == '7fabe7c4cb9865f3639dc47ab40edf673b2e01b5', HEAD)
commits = {
    'prereg_tail': 'fbbf57df0a9126561a74fb2d6d662248c3cf5edd',
    'tail_candidate': '35710580f314c845e2ecfa9ecac84f978fa7c7f7',
    'prereg_lease': '6678cfe6139a06b3b6b243e409251b10465bbd0c',
    'lease_submit': '7fabe7c4cb9865f3639dc47ab40edf673b2e01b5',
    'prior_d': '371d7f66b9eeb721f7cf89929272ab3708d04953',
    'prior_a': '9002932cbcf1d7b8c70018629e134c69c98e502e',
    'basis_2177': '3e9acd56ceba42fb328c2e4e430ce1b05ac8c76e',
    'attempt': '4be6bc6f6f5262d613a4f9ab82f22a39c36ced80',
    'reserve': '9a0c2d9950bacbbc3d193415ded16ed39d338733',
    'cas_control': '9e48e23544a8150c670bd6fb8f61848ee6e7631c',
}
for k, c in commits.items():
    ck('binding::commit_exists_' + k, git('cat-file', '-t', c).strip() == b'commit', c)
ck('binding::parent_prereg_tail', git('rev-parse', commits['prereg_tail'] + '^').decode().strip() == commits['prior_d'])
ck('binding::parent_tail_candidate', git('rev-parse', commits['tail_candidate'] + '^').decode().strip() == commits['prereg_tail'])
ck('binding::parent_prereg_lease', git('rev-parse', commits['prereg_lease'] + '^').decode().strip() == commits['tail_candidate'])
ck('binding::parent_lease_submit', git('rev-parse', commits['lease_submit'] + '^').decode().strip() == commits['prereg_lease'])
# remote refs (live)
def ls_remote(ref):
    out = git('ls-remote', 'origin', ref).decode().strip()
    return out.split()[0] if out else None
remote_main = ls_remote('refs/heads/engineering/e1-e2-u1-matrix-contract')
remote_branch = ls_remote('refs/heads/i08-window-lease-rehearsal-20261220')
ck('binding::remote_main_head', remote_main == HEAD, remote_main)
ck('binding::remote_rehearsal_branch_head', remote_branch == commits['cas_control'], remote_branch)
ck('binding::rehearsal_parent_attempt', git('rev-parse', commits['attempt'] + '^').decode().strip() == commits['basis_2177'])
ck('binding::rehearsal_parent_reserve', git('rev-parse', commits['reserve'] + '^').decode().strip() == commits['attempt'])
ck('binding::rehearsal_parent_control', git('rev-parse', commits['cas_control'] + '^').decode().strip() == commits['reserve'])
# only expected paths changed since prior D commit
expected_diff = {
    'M CURRENT.md',
    'M artifacts/D09_I08_ORIGIN144/HANDOFF.md',
    'A artifacts/D09_I08_ORIGIN144/window_publish/LEASE_REHEARSAL.md',
    'A artifacts/D09_I08_ORIGIN144/window_publish/LEASE_REHEARSAL_SHA256SUMS',
    'A artifacts/D09_I08_ORIGIN144/window_publish/TAIL_BUDGET.md',
    'A artifacts/D09_I08_ORIGIN144/window_publish/TAIL_BUDGET_SHA256SUMS',
    'A artifacts/D09_I08_ORIGIN144/window_publish/lease_evidence/attempt_receipt.json',
    'A artifacts/D09_I08_ORIGIN144/window_publish/lease_evidence/initial.json',
    'A artifacts/D09_I08_ORIGIN144/window_publish/lease_evidence/latest.json',
    'A artifacts/D09_I08_ORIGIN144/window_publish/lease_evidence/manifest.json',
    'A artifacts/D09_I08_ORIGIN144/window_publish/lease_evidence/remote_receipt.json',
    'A artifacts/D09_I08_ORIGIN144/window_publish/lease_evidence/reserved.json',
    'A artifacts/D09_I08_ORIGIN144/window_publish/lease_evidence/verified.json',
    'A artifacts/D09_I08_ORIGIN144/window_publish/lease_evidence/verify.py',
    'A artifacts/D09_I08_ORIGIN144/window_publish/lease_rehearsal.py',
    'A artifacts/D09_I08_ORIGIN144/window_publish/tail_budget.json',
    'A artifacts/D09_I08_ORIGIN144/window_publish/tail_budget.py',
}
actual_diff = {l.replace('\t', ' ') for l in git('diff', '--name-status', commits['prior_d'] + '..HEAD').decode().splitlines()}
ck('binding::diff_since_prior_d_exact', actual_diff == expected_diff, sorted(actual_diff ^ expected_diff))
ck('binding::no_protected_diff', git('diff', '--name-only', commits['prior_d'] + '..HEAD', '--',
    'science', 'artifacts/D09_I08_ORIGIN144/continuity',
    'artifacts/D09_I08_ORIGIN144/remote_recovery',
    'artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE',
    'artifacts/D09_I08_ORIGIN144/window_publish/publish.py',
    'artifacts/D09_I08_ORIGIN144/window_publish/verify.py',
    'artifacts/D09_I08_ORIGIN144/window_publish/resource.py',
    'artifacts/D09_I08_ORIGIN144/window_publish/run',
    'artifacts/D09_I08_ORIGIN144/window_publish/objects').strip() == b'')
# prior artifact hashes unchanged in worktree
prior_hashes = {
    SCI / 'AUDIT.md': '4a73de20251866f0f1b2f22ca95f6621f4598a9572890a25e3c3f150334762b6',
    SCI / 'audit_verify.py': '174562b837bd85c355cbae9e89dd5b778d330f77c4e4f10b736a70c68e6f9d16',
    SCI / 'audit_verified.json': '474416153cc8cc3e5f1e704f4255ad3da4f51ee32c1910cdfa6dd28f6c350f79',
    ROOT / 'science/D09_I08_CONTINUITY/AUDIT.md': 'a296bb30aee51bb254871c89e3dabd7d1bc1eada1be5d65bcfa7298c047c3a99',
    WP / 'publish.py': '0c8173bd264384716a068bb5c86957a8869dfac2404ccceced67d6846cd3bba6',
    ROOT / 'artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE/natural_runner.py': 'a78315563d93bdd6fd46137eb61915753fa833b0fad68da57eb9cc336b630b90',
}
for p, h in prior_hashes.items():
    ck('binding::unchanged_' + str(p.relative_to(ROOT)), sha(p) == h, sha(p))
# worktree: no tracked modifications, only untracked under this D science dir
st = git('status', '--porcelain', '-uall').decode().splitlines()
bad = []
for line in st:
    if not line.startswith('?? '):
        bad.append(line)
    elif not line[3:].startswith('science/D09_I08_REMOTE_WINDOW/'):
        bad.append(line)
ck('binding::worktree_only_d_science_untracked', not bad, bad)
# no natural directory / pycache
ck('binding::no_natural_fixed_dir', not (ROOT / 'i08-local-authority-v2').exists())
pyc = [str(p) for p in WP.rglob('__pycache__')] + [str(p) for p in WP.rglob('*.pyc')]
ck('binding::no_pycache_in_window_publish', not pyc, pyc)
# SHA256SUMS files
def parse_sums(path, base):
    entries = {}
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        h, name = line.split('  ', 1)
        entries[name] = h
        ck('sums::hash_' + name, sha(base / name) == h, h)
    return entries
tail_sums = parse_sums(WP / 'TAIL_BUDGET_SHA256SUMS', WP)
ck('sums::tail_names', set(tail_sums) == {'tail_budget.py', 'tail_budget.json', 'TAIL_BUDGET.md'}, sorted(tail_sums))
lease_sums = parse_sums(WP / 'LEASE_REHEARSAL_SHA256SUMS', WP)
ck('sums::lease_names', set(lease_sums) == {
    'lease_rehearsal.py', 'LEASE_REHEARSAL.md', 'lease_evidence/attempt_receipt.json',
    'lease_evidence/initial.json', 'lease_evidence/latest.json', 'lease_evidence/manifest.json',
    'lease_evidence/remote_receipt.json', 'lease_evidence/reserved.json',
    'lease_evidence/verified.json', 'lease_evidence/verify.py'}, sorted(lease_sums))

# ---------- 2. independent tail-budget recomputation ----------
# Bind constants to frozen source, do not merely trust A JSON
nr = (ROOT / 'artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE/natural_runner.py').read_text()
ck('tail::frozen_runner_constants',
   re.search(r'^TICKS = 68488$', nr, re.M) and
   re.search(r'^UNITS_PER_FULL_TICK = 17$', nr, re.M) and
   re.search(r'^NORMAL_UNITS = TICKS \* UNITS_PER_FULL_TICK$', nr, re.M) and
   re.search(r'^EOF_INDEX = NORMAL_UNITS \+ 1$', nr, re.M) and
   re.search(r'^PHYSICAL_UNITS = EOF_INDEX$', nr, re.M))
win_src = (ROOT / 'artifacts/D09_I08_ORIGIN144/continuity/window.py').read_text()
ck('tail::window_natural_formula_source', 'end=min((r.index//69632+1)*69632,n.PHYSICAL_UNITS)' in win_src)
N = 68488 * 17 + 1
W = 69632
assert N == 1164297 and 68488 * 17 == 1164296 and W == 4096 * 17
ck('tail::constants', N == 1164297 and W == 69632 and N - 1 == 1164296 and 4096 * 17 == W,
   dict(N=N, W=W, normal=N - 1))
def wend(u):
    if type(u) is not int or not 0 <= u < N:
        raise ValueError('u')
    return min((u // W + 1) * W, N)
def wcharge(u):
    if not 0 < u < N:
        raise ValueError('no already-published positive anchor or terminal')
    return wend(u) - u
# independent window enumeration
starts = [i * W for i in range(16)] + [16 * W]
windows = [dict(start=s, end=wend(s), units=wend(s) - s) for s in starts]
ck('tail::windows_17_sum_N', len(windows) == 17 and sum(x['units'] for x in windows) == N and
   windows[-1] == dict(start=1114112, end=1164297, units=50185))
# independent exhaustive anchor domain
count = 0; maxc = 0; minc = W
for u in range(N):
    if u > 0:
        c = wend(u) - u
        assert 1 <= c <= W and wend(u) <= N
        count += 1
        maxc = max(maxc, c); minc = min(minc, c)
    if u == 0:
        try:
            wcharge(0); raise AssertionError('u=0 accepted')
        except ValueError:
            pass
ck('tail::exhaustive_positive_anchors', count == 1164296 and maxc == W and minc == 1,
   dict(count=count, max=maxc, min=minc))
for bad_u in (-1, N, N + 1, '2177'):
    try:
        wend(bad_u); raise AssertionError('bad u accepted')
    except ValueError:
        pass
# independent ticket implementation
ZERO64 = '0' * 64
def my_ticket(*, published, actual_latest, mode, old_process_dead, infra_loss,
              scientific_error, receipt_readback, reserved, requested_first, requested_last):
    u, anchor = published
    if mode != 'origin' or not isinstance(anchor, str) or len(anchor) != 64 or anchor == ZERO64 \
       or any(ch not in '0123456789abcdef' for ch in anchor):
        raise ValueError('origin anchor required')
    if published != actual_latest:
        raise ValueError('not latest')
    if reserved != 0:
        raise ValueError('one global recovery ticket only')
    if not old_process_dead or not infra_loss or scientific_error or not receipt_readback:
        raise ValueError('evidence gate')
    if type(u) is not int or not 0 <= u < N:
        raise ValueError('u')
    b = wend(u)
    if not 0 < u < N:
        raise ValueError('no already-published positive anchor or terminal')
    c = b - u
    if requested_first != u + 1 or requested_last != b:
        raise ValueError('not exact remaining original window')
    if c > W or N + c > N + W:
        raise ValueError('budget')
    return dict(anchor=anchor, published=u, first=u + 1, last=b, chargedUpperBound=c,
                totalPhysicalCallsUpperBound=N + c, ticketsAfterReservation=1,
                execution='NOT_AUTHORIZED')
dummy = '1' * 64; u0 = W
kw = dict(published=(u0, dummy), actual_latest=(u0, dummy), mode='origin',
          old_process_dead=True, infra_loss=True, scientific_error=False,
          receipt_readback=True, reserved=0, requested_first=u0 + 1, requested_last=2 * W)
ht = my_ticket(**kw)
ck('tail::hypothetical_ticket_math', ht['chargedUpperBound'] == W and ht['totalPhysicalCallsUpperBound'] == 1233929
   and ht['first'] == W + 1 and ht['last'] == 2 * W and ht['execution'] == 'NOT_AUTHORIZED', ht)
# fixture chain
base_m, base_b = rj(RR / 'run/272.json')
mid_m, mid_b = rj(WP / 'run/2177.json')
end_m, end_b = rj(WP / 'run/4352.json')
base_h, mid_h, end_h = H(base_b), H(mid_b), H(end_b)
ck('tail::fixture_chain_previous_seal_first',
   mid_m['previous'] == base_h and mid_m['proof']['seal']['prev'] == base_m['anchor'] and
   mid_m['proof']['seal']['first'] == base_m['units'] + 1 == 273 and
   end_m['previous'] == mid_h and end_m['proof']['seal']['prev'] == mid_m['anchor'] and
   end_m['proof']['seal']['first'] == mid_m['units'] + 1 == 2178 and
   [base_m['units'], mid_m['units'], end_m['units']] == [272, 2177, 4352] and
   mid_m['proof']['seal']['state']['token']['u'] == 2177,
   dict(base=base_h, mid=mid_h, end=end_h))
real_expected = dict(units=[272, 2177, 4352], newUnits=[1905, 2175], midSHA=mid_h, endSHA=end_h,
                     publishedChainMonotoneNoDuplicateAcceptedPrefix=True)
tb, tb_raw = rj(WP / 'tail_budget.json')
ck('tail::json_window_bounds_match', tb['windowBounds'] == windows)
ck('tail::json_scalar_fields',
   tb['physicalTrajectoryUnits'] == N and tb['normalUnits'] == N - 1 and
   tb['maximumExtraCalls'] == W and tb['maximumPhysicalCalls'] == N + W and
   tb['numberOfWindows'] == 17 and tb['enumeratedPositiveAnchors'] == count and
   tb['maximumCharge'] == maxc and tb['minimumCharge'] == minc and
   tb['hypotheticalTicket'] == ht and tb['execution'] == 'NOT_AUTHORIZED' and
   tb['naturalUnits'] == 0 and tb['fixtureUnits'] == 0)
ck('tail::real_fixture_prefix_evidence', tb['realFixturePrefixEvidence'] == real_expected, real_expected)
# run A's tail_budget.py and require byte identity with committed JSON
p = subprocess.run([sys.executable, '-B', str(WP / 'tail_budget.py'),
                    str(WP / 'run/2177.json'), str(WP / 'run/4352.json'), str(RR / 'run/272.json')],
                   cwd=ROOT, capture_output=True, timeout=120)
ck('tail::a_script_runs_byte_identical', p.returncode == 0 and p.stdout == tb_raw and p.stderr == b'',
   dict(rc=p.returncode, stderr=p.stderr.decode(errors='replace')[:200]))
# load A modules for negative controls
tbmod = load_module(WP / 'tail_budget.py', 'd_audit_tail_budget')
cases = {
    'no_first_anchor': dict(published=(0, dummy), actual_latest=(0, dummy), requested_first=1, requested_last=W),
    'terminal': dict(published=(N, dummy), actual_latest=(N, dummy), requested_first=N + 1, requested_last=N),
    'stale': dict(actual_latest=(u0 + 1, dummy)), 'wrong_anchor': dict(actual_latest=(u0, '2' * 64)),
    'second_replay': dict(reserved=1), 'process_alive': dict(old_process_dead=False),
    'unknown_infrastructure': dict(infra_loss=False), 'scientific_failure': dict(scientific_error=True),
    'unconfirmed_ticket': dict(receipt_readback=False), 'replay_published': dict(requested_first=u0),
    'skip_prefix': dict(requested_first=u0 + 2), 'overrun': dict(requested_last=2 * W + 1),
    'fixture_as_natural': dict(mode='fixture', published=(2177, mid_m['anchor']),
                                actual_latest=(2177, mid_m['anchor']),
                                requested_first=2178, requested_last=wend(2177)),
}
rejected = []
for name, patch in cases.items():
    call = dict(kw, **patch)
    try:
        my_ticket(**call); raise AssertionError('D accepted ' + name)
    except ValueError:
        pass
    try:
        tbmod.ticket(**call); raise AssertionError('A accepted ' + name)
    except ValueError:
        rejected.append(name)
ck('tail::13_negative_cases_rejected', set(rejected) == set(cases) and
   set(tb['rejections']) == set(cases), sorted(rejected))
ck('tail::a_hypothetical_equals_d', tbmod.ticket(**kw) == ht)

# ---------- 3. independent lease rehearsal verification ----------
latest_raw = (LE / 'latest.json').read_bytes()
manifest_raw = (LE / 'manifest.json').read_bytes()
initial_raw = (LE / 'initial.json').read_bytes()
reserved_raw = (LE / 'reserved.json').read_bytes()
attempt_receipt, _ = rj(LE / 'attempt_receipt.json')
remote_receipt, _ = rj(LE / 'remote_receipt.json')
verified, _ = rj(LE / 'verified.json')
pointer = json.loads(latest_raw)
ck('lease::evidence_manifest_equals_published_2177',
   manifest_raw == (WP / 'run/2177.json').read_bytes() and H(manifest_raw) == 'f6d3a4c0bcc2b318dda6e9df9aa3de28a879ef48cb544be3c6fb1c38e3cfc02a')
ck('lease::evidence_latest_equals_rehearsal_branch_latest',
   latest_raw == gitblob(commits['cas_control'] + ':artifacts/D09_I08_ORIGIN144/window_publish/LATEST.json') and
   latest_raw == gitblob(commits['basis_2177'] + ':artifacts/D09_I08_ORIGIN144/window_publish/LATEST.json') and
   H(latest_raw) == 'c88f617343866ee564b7aa9206dd849717730f3b559572c0433b095447dceb6e')
ck('lease::branch_2177_manifest_equals_evidence',
   gitblob(commits['cas_control'] + ':artifacts/D09_I08_ORIGIN144/window_publish/run/2177.json') == manifest_raw)
# pointer referenced objects exist and hash-match
obj_bad = []
for h, rel in pointer['objects'].items():
    if not re.fullmatch('[0-9a-f]{64}', h):
        obj_bad.append((h, 'bad-name')); continue
    fp = ROOT / rel
    if not fp.is_file() or sha(fp) != h:
        obj_bad.append((h, rel))
ck('lease::pointer_objects_exist_hash_match', not obj_bad and len(pointer['objects']) == 24,
   obj_bad)
ck('lease::pointer_previous_manifest_binding',
   pointer['previous'] == '82f06daf9e116d66d82c1385367f9a2abfafec252ef5bf8fcb52bbe6a87d3efa' and
   sha(ROOT / pointer['previousManifestPath']) == pointer['previous'])
# independent canonical implementation
def my_anchor(ptr, raw):
    m = json.loads(raw)
    assert H(raw) == ptr['manifestSHA'] and raw == J(m), 'manifest bytes'
    assert m['schema'] == 'ASM-V2-remote-window-1', 'schema'
    q = m['proof']['seal']; t = q['state']['token']
    assert q['mode'] == 'fixture' and q['status'] == 'PAUSED' and q['state']['identity']['run'] == 'I08-fixture-v1', 'rehearsal requires fixture pause'
    u = m['units']
    assert u == ptr['unit'] == t['u'] and 0 < u < 4352, 'unit'
    assert ptr['anchor'] == m['anchor'] == H(J(q)), 'anchor'
    assert ptr['previous'] == m['previous'] and not t['locked'], 'previous/lock'
    return dict(unit=u, anchor=m['anchor'], manifestSHA=H(raw), first=u + 1, last=4352)
def my_initial(ptr, raw, branch, head):
    assert branch == 'i08-window-lease-rehearsal-20261220', 'isolated branch only'
    a = my_anchor(ptr, raw)
    q = dict(schema='ASM-CAS-LEASE-REHEARSAL-1', scope='fixture-rehearsal-no-execution',
             branch=branch, latest=a, sourceHead=head, ticketsUsed=0,
             status='ATTEMPT_RECORDED_NO_EXECUTION', execution='NOT_AUTHORIZED')
    q['attemptID'] = H(J(q)); return q
def my_reserve(state, ptr, raw, receipt, classification):
    assert state['schema'] == 'ASM-CAS-LEASE-REHEARSAL-1' and state['scope'] == 'fixture-rehearsal-no-execution' and state['execution'] == 'NOT_AUTHORIZED', 'not rehearsal'
    assert state['status'] == 'ATTEMPT_RECORDED_NO_EXECUTION' and state['ticketsUsed'] == 0, 'already consumed'
    assert state['latest'] == my_anchor(ptr, raw), 'latest changed'
    assert receipt['stateSHA'] == H(J(state)) and receipt['verifiedReadback'] is True and len(receipt['commit']) == 40, 'readback'
    assert classification == 'SIMULATED_INFRA_LOSS_NO_MACHINE_RAN', 'not simulated classified loss'
    n = dict(state); n.update(status='RECOVERY_RESERVED_NO_EXECUTION', ticketsUsed=1,
                              priorReceipt=receipt, classification=classification,
                              chargedUpperBound=state['latest']['last'] - state['latest']['unit'])
    n['recoveryID'] = H(J(n)); return n
source_head = git('rev-parse', commits['attempt'] + '^').decode().strip()
ck('lease::source_head_is_branch_basis', source_head == commits['basis_2177'] == '3e9acd56ceba42fb328c2e4e430ce1b05ac8c76e')
init_obj = my_initial(pointer, manifest_raw, 'i08-window-lease-rehearsal-20261220', source_head)
ck('lease::initial_recomputed_bytes', J(init_obj) == initial_raw and
   init_obj['attemptID'] == '849cbb3094e1ff8590fd83beb66fca854d9f27e35dc0b9d08c23eeae60e41dc7')
res_obj = my_reserve(init_obj, pointer, manifest_raw, attempt_receipt, 'SIMULATED_INFRA_LOSS_NO_MACHINE_RAN')
ck('lease::reserved_recomputed_bytes', J(res_obj) == reserved_raw and
   res_obj['recoveryID'] == '0fef217a68f48c2ba0bbd10b25e9c432637dacbdb204d0f2d32595f4a08c8402' and
   res_obj['ticketsUsed'] == 1 and res_obj['chargedUpperBound'] == 2175 and
   res_obj['execution'] == 'NOT_AUTHORIZED')
# remote branch state blob/content binding
state_path = 'artifacts/D09_I08_ORIGIN144/window_publish/lease_rehearsal/STATE.json'
ck('lease::attempt_receipt_fields',
   attempt_receipt['commit'] == commits['attempt'] and len(attempt_receipt['commit']) == 40 and
   attempt_receipt['stateSHA'] == H(initial_raw) and
   attempt_receipt['stateSHA'] == 'f2f11486f95e09d7f3e45c3c5d589428832458dc3d6a7d9b490d6a9d06120ee0' and
   attempt_receipt['gitBlob'] == '5648d1dd1fd994e81ffc30bbb9c1c2e79cf1b544' and
   attempt_receipt['verifiedReadback'] is True)
ck('lease::remote_state_matches_evidence',
   gitblob(commits['attempt'] + ':' + state_path) == initial_raw and
   gitblob(commits['reserve'] + ':' + state_path) == reserved_raw and
   gitblob(commits['cas_control'] + ':' + state_path) == reserved_raw and
   git('rev-parse', commits['attempt'] + ':' + state_path).decode().strip() == '5648d1dd1fd994e81ffc30bbb9c1c2e79cf1b544' and
   git('rev-parse', commits['reserve'] + ':' + state_path).decode().strip() == 'da232240bd120d9fd12a00593275fb07f4efbeed')
ck('lease::branch_diff_only_two_rehearsal_files',
   set(l.replace('\t', ' ') for l in git('diff', '--name-status', commits['basis_2177'] + '..' + commits['cas_control']).decode().splitlines()) == {
       'A artifacts/D09_I08_ORIGIN144/window_publish/lease_rehearsal/CAS_CONTROL.json',
       'A artifacts/D09_I08_ORIGIN144/window_publish/lease_rehearsal/STATE.json'})
ck('lease::reserve_commit_touches_only_state',
   set(l.replace('\t', ' ') for l in git('diff', '--name-status', commits['attempt'] + '..' + commits['reserve']).decode().splitlines()) == {
       'M ' + state_path})
ck('lease::control_commit_touches_only_cas_control',
   set(l.replace('\t', ' ') for l in git('diff', '--name-status', commits['reserve'] + '..' + commits['cas_control']).decode().splitlines()) == {
       'A artifacts/D09_I08_ORIGIN144/window_publish/lease_rehearsal/CAS_CONTROL.json'})
cas_control = json.loads(gitblob(commits['cas_control'] + ':artifacts/D09_I08_ORIGIN144/window_publish/lease_rehearsal/CAS_CONTROL.json'))
ck('lease::cas_control_content',
   cas_control == dict(scope='fixture-rehearsal-no-execution', stateCommit=commits['reserve'],
                       control='identical candidate with stale then current expected head; no state change'), cas_control)
# remote receipt internal consistency with actual refs/history
ck('lease::remote_receipt_fields',
   remote_receipt['source'] == commits['basis_2177'] and
   remote_receipt['branch'] == 'i08-window-lease-rehearsal-20261220' and
   remote_receipt['attempt'] == attempt_receipt and
   remote_receipt['reservation']['commit'] == commits['reserve'] and
   remote_receipt['reservation']['stateSHA'] == H(reserved_raw) == 'fc4cf90385a5a6b616eb6f366ce8757644ed48dd9168b68021c6a658d5182f1b' and
   remote_receipt['reservation']['gitBlob'] == 'da232240bd120d9fd12a00593275fb07f4efbeed' and
   remote_receipt['reservation']['verifiedReadback'] is True and
   remote_receipt['stale']['expectedStale'] == commits['attempt'] and
   remote_receipt['stale']['attemptedDescendant'] == '03b180823ad539f0dd8580e659bc859aea2619ef' and
   remote_receipt['stale']['actual'] == commits['reserve'] and
   remote_receipt['stale']['response'] == {'error': 'Action failed', 'error_code': 'UNKNOWN'} and
   remote_receipt['stale']['failedAsIntended'] is True and
   remote_receipt['sameCandidateCAS'] == {
       'target': commits['cas_control'], 'stale': commits['attempt'], 'head': commits['reserve'],
       'staleResult': {'error': 'Action failed', 'error_code': 'UNKNOWN'},
       'headAfterStale': commits['reserve'], 'correctResult': {'success': True},
       'headAfterCorrect': commits['cas_control'], 'stateBlob': 'da232240bd120d9fd12a00593275fb07f4efbeed',
       'passed': True} and
   remote_receipt['deletedAndRefetchedStates'] == 2 and remote_receipt['machineUnits'] == 0 and
   remote_receipt['authorized'] is False)
# failed stale descendant not present in local objects/remote history
absent = subprocess.run(['git', 'cat-file', '-e', '03b180823ad539f0dd8580e659bc859aea2619ef'], cwd=ROOT, capture_output=True)
ck('lease::stale_failed_descendant_absent_from_history', absent.returncode != 0)
# A verify.py output byte-identical and negative controls reproduced independently
pv = subprocess.run([sys.executable, '-B', str(LE / 'verify.py')], cwd=ROOT, capture_output=True, timeout=60)
ck('lease::a_verify_runs_byte_identical', pv.returncode == 0 and pv.stdout == (LE / 'verified.json').read_bytes() and pv.stderr == b'',
   dict(rc=pv.returncode, stderr=pv.stderr.decode(errors='replace')[:200]))
ck('lease::verified_summary',
   verified['negativeRejects'] == 12 and len(verified['negatives']) == 12 and
   verified['deterministicBytes'] == 2 and verified['machineUnits'] == 0 and
   verified['restoredSHA256'] == [H(initial_raw), H(reserved_raw)])
lmod = load_module(WP / 'lease_rehearsal.py', 'd_audit_lease_rehearsal')
def changed(o, k, v):
    q = copy.deepcopy(o); q[k] = v; return q
lcases = {
    'duplicate': lambda: lmod.reserve(res_obj, pointer, manifest_raw, attempt_receipt, 'SIMULATED_INFRA_LOSS_NO_MACHINE_RAN'),
    'wrong_unit': lambda: lmod.reserve(init_obj, changed(pointer, 'unit', 2178), manifest_raw, attempt_receipt, 'SIMULATED_INFRA_LOSS_NO_MACHINE_RAN'),
    'wrong_anchor': lambda: lmod.reserve(init_obj, changed(pointer, 'anchor', ZERO64), manifest_raw, attempt_receipt, 'SIMULATED_INFRA_LOSS_NO_MACHINE_RAN'),
    'wrong_manifest': lambda: lmod.reserve(init_obj, pointer, manifest_raw + b' ', attempt_receipt, 'SIMULATED_INFRA_LOSS_NO_MACHINE_RAN'),
    'wrong_state_hash': lambda: lmod.reserve(init_obj, pointer, manifest_raw, changed(attempt_receipt, 'stateSHA', ZERO64), 'SIMULATED_INFRA_LOSS_NO_MACHINE_RAN'),
    'unverified_receipt': lambda: lmod.reserve(init_obj, pointer, manifest_raw, changed(attempt_receipt, 'verifiedReadback', False), 'SIMULATED_INFRA_LOSS_NO_MACHINE_RAN'),
    'invalid_receipt_commit_length': lambda: lmod.reserve(init_obj, pointer, manifest_raw, changed(attempt_receipt, 'commit', 'bad'), 'SIMULATED_INFRA_LOSS_NO_MACHINE_RAN'),
    'scientific_error': lambda: lmod.reserve(init_obj, pointer, manifest_raw, attempt_receipt, 'SCIENTIFIC_ERROR'),
    'unknown_loss': lambda: lmod.reserve(init_obj, pointer, manifest_raw, attempt_receipt, 'UNKNOWN'),
    'main_branch': lambda: lmod.initial(pointer, manifest_raw, 'engineering/e1-e2-u1-matrix-contract', source_head),
    'natural_scope': lambda: lmod.reserve(changed(init_obj, 'scope', 'natural'), pointer, manifest_raw, attempt_receipt, 'SIMULATED_INFRA_LOSS_NO_MACHINE_RAN'),
    'execution_authorized': lambda: lmod.reserve(changed(init_obj, 'execution', 'AUTHORIZED'), pointer, manifest_raw, attempt_receipt, 'SIMULATED_INFRA_LOSS_NO_MACHINE_RAN'),
}
msgs = {}
for name, fn in lcases.items():
    try:
        fn(); raise AssertionError('A accepted ' + name)
    except ValueError as e:
        msgs[name] = str(e)
ck('lease::12_negative_reproduce_a_messages', msgs == verified['negatives'], msgs)
# extra independent negatives
extra = {
    'ptr_previous_mismatch': lambda: lmod.reserve(init_obj, changed(pointer, 'previous', ZERO64), manifest_raw, attempt_receipt, 'SIMULATED_INFRA_LOSS_NO_MACHINE_RAN'),
    'ptr_manifestsha_mismatch': lambda: lmod.reserve(init_obj, changed(pointer, 'manifestSHA', ZERO64), manifest_raw, attempt_receipt, 'SIMULATED_INFRA_LOSS_NO_MACHINE_RAN'),
    'state_latest_altered': lambda: lmod.reserve(changed(init_obj, 'latest', changed(init_obj['latest'], 'anchor', ZERO64)), pointer, manifest_raw, attempt_receipt, 'SIMULATED_INFRA_LOSS_NO_MACHINE_RAN'),
    'state_tickets_used_altered': lambda: lmod.reserve(changed(init_obj, 'ticketsUsed', 1), pointer, manifest_raw, attempt_receipt, 'SIMULATED_INFRA_LOSS_NO_MACHINE_RAN'),
    'state_status_altered': lambda: lmod.reserve(changed(init_obj, 'status', 'OTHER'), pointer, manifest_raw, attempt_receipt, 'SIMULATED_INFRA_LOSS_NO_MACHINE_RAN'),
}
extra_msgs = {}
for name, fn in extra.items():
    try:
        fn(); raise AssertionError('A accepted extra ' + name)
    except ValueError as e:
        extra_msgs[name] = str(e)
ck('lease::5_extra_negatives_rejected', len(extra_msgs) == 5, extra_msgs)

# ---------- 4. source static & scope boundaries ----------
tbsrc = (WP / 'tail_budget.py').read_text()
lrsrc = (WP / 'lease_rehearsal.py').read_text()
forbidden = ['write_bytes', 'write_text', 'mkdir', 'unlink', 'rename', 'subprocess', 'socket',
             'urllib', 'requests', 'os.environ', '.advance(', 'window.py', 'natural_runner',
             'D09_NATURAL_AUTHORIZATION']
ck('static::tail_budget_no_exec_io_tokens', not any(t in tbsrc for t in forbidden),
   [t for t in forbidden if t in tbsrc])
ck('static::lease_rehearsal_no_exec_io_tokens',
   not any(t in lrsrc for t in forbidden) and 'open(' not in lrsrc,
   [t for t in forbidden if t in lrsrc] + (['open('] if 'open(' in lrsrc else []))
ck('static::both_declare_not_authorized', 'NOT_AUTHORIZED' in tbsrc and 'NOT_AUTHORIZED' in lrsrc)
# resource linear claim checked only as arithmetic consistency of prior A model, not measurement
res, _ = rj(WP / 'resource.json')
ck('boundary::resource_unchanged_model_arithmetic',
   res['naturalWindow'] == W and res['windowEnds'] == [x['end'] for x in windows] and
   res['totalFullColdLinear'] == 5299589718 and 2 * res['totalFullColdLinear'] == 10599179436 and
   res['continuousWindowVerified'] is False and res['naturalUnits'] == 0,
   dict(totalFullColdLinear=res['totalFullColdLinear'], doubledLinear=2 * res['totalFullColdLinear'],
        continuousWindowVerified=res['continuousWindowVerified']))
# zero natural artifacts in diff (explicit)
diff_files = [line.split('\t')[-1] for line in git('diff', '--name-only', commits['prior_d'] + '..HEAD').decode().splitlines()]
ck('boundary::no_natural_artifact_added_since_prior_d',
   all(('window_publish/' in p or p in ('CURRENT.md', 'artifacts/D09_I08_ORIGIN144/HANDOFF.md')) for p in diff_files)
   and len(diff_files) == 17)

result = dict(
    schema='D09-TAIL-BUDGET-AUDIT-VERIFY-1',
    auditor='D independent scientific auditor (read-only, zero natural)',
    head=HEAD, remoteMainHead=remote_main, remoteRehearsalBranchHead=remote_branch,
    checkedCommits=commits,
    sha256=dict(
        tail_budget_py=sha(WP / 'tail_budget.py'),
        tail_budget_json=sha(WP / 'tail_budget.json'),
        TAIL_BUDGET_md=sha(WP / 'TAIL_BUDGET.md'),
        lease_rehearsal_py=sha(WP / 'lease_rehearsal.py'),
        LEASE_REHEARSAL_md=sha(WP / 'LEASE_REHEARSAL.md'),
        remote_receipt=sha(LE / 'remote_receipt.json'),
        verify_py=sha(LE / 'verify.py'),
        verified_json=sha(LE / 'verified.json'),
        tail_budget_audit_verify_py=sha(Path(__file__)),
    ),
    tailBudget=dict(
        N=N, normalUnits=N - 1, W=W, windows=len(windows), lastWindowUnits=50185,
        maximumExtraCalls=W, maximumPhysicalCalls=N + W,
        maxCharge=maxc, minCharge=minc, enumeratedPositiveAnchors=count,
        aScriptOutputByteIdentical=True, negativeCasesRejected=len(rejected),
        hypotheticalTicketEqualsD=True,
    ),
    leaseRehearsal=dict(
        branch='i08-window-lease-rehearsal-20261220', branchHead=commits['cas_control'],
        sourceHead=commits['basis_2177'], attemptCommit=commits['attempt'],
        reserveCommit=commits['reserve'], controlCommit=commits['cas_control'],
        initialSHA=H(initial_raw), reservedSHA=H(reserved_raw),
        chargedUpperBound=res_obj['chargedUpperBound'], ticketsUsed=1,
        fixtureOnly=True, simulatedLossClassification='SIMULATED_INFRA_LOSS_NO_MACHINE_RAN',
        aScriptOutputByteIdentical=True, negativesReproduced=12, extraNegativesRejected=5,
        staleFailedDescendantPresent=False,
    ),
    checks=checks, passedChecks=len(checks), allChecksPass=True,
    machineUnits=0, naturalUnits=0, execution='NOT_AUTHORIZED',
    naturalAuthorizationIssued=False, authorizationSignedByD=False,
)
out = SCI / 'tail_budget_verified.json'
data = json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True).encode() + b'\n'
out.write_bytes(data)
print(json.dumps(dict(out=str(out), sha256=H(data), passedChecks=len(checks), allChecksPass=True,
                      naturalUnits=0, execution='NOT_AUTHORIZED'), sort_keys=True))
