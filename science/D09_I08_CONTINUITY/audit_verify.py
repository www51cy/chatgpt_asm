#!/usr/bin/env python3
"""D independent read-only verifier for the joint V2/V3 continuity and remote
recovery submission (artifacts/D09_I08_ORIGIN144_CONTINUITY_D_SUBMISSION).

Zero natural units. Never sets D09_NATURAL_AUTHORIZATION, never runs
natural_runner.py run, never runs a natural origin command, never modifies any
repository file. Synthetic exercises use fresh temporary directories only.
The long-running reproduce.sh (~hours on the slow audit host) is not started by
this fast verifier; its actual observed run is reported in AUDIT.md.
"""
import gzip
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

if not __debug__:
    raise RuntimeError('assertions required')

TOKEN = 'D09_NATURAL_AUTHORIZATION'
H = lambda b: hashlib.sha256(b).hexdigest()
J = lambda x: json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
ZERO = '0' * 64

CHECKS = {}


def check(name, condition, detail=''):
    if not condition:
        raise AssertionError(f'{name} failed: {detail}')
    CHECKS[name] = {'pass': True, 'detail': str(detail)}


def load(p):
    return json.loads(Path(p).read_bytes())


def sha_file(p):
    return H(Path(p).read_bytes())


def git(repo, *args, check_rc=True, binary=False):
    p = subprocess.run(['git', '-C', str(repo), *args], capture_output=True)
    if check_rc and p.returncode != 0:
        raise AssertionError('git failed: ' + ' '.join(args) + ' :: ' +
                             p.stderr.decode(errors='replace'))
    return p.stdout if binary else p.stdout.decode()


def run(cmd, cwd=None, timeout=180):
    env = os.environ.copy()
    env.pop(TOKEN, None)
    return subprocess.run(cmd, capture_output=True, cwd=cwd, env=env, timeout=timeout)


def blob(repo, commit, path):
    return git(repo, 'cat-file', 'blob', f'{commit}:{path}', binary=True)


def main(repo):
    repo = Path(repo).resolve()
    SUB = repo / 'artifacts/D09_I08_ORIGIN144_CONTINUITY_D_SUBMISSION'
    P = repo / 'artifacts/D09_I08_ORIGIN144'
    V2 = P / 'continuity'
    V3 = P / 'remote_recovery'
    LONG = P / 'long'
    PKG = repo / 'artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE'
    RRREL = 'artifacts/D09_I08_ORIGIN144/remote_recovery'
    out = {}

    # ---- submission and commit binding ---------------------------------
    sub_doc = SUB / 'D_SUBMISSION.md'
    sub_json = SUB / 'submission.json'
    check('submission::doc_sha', sha_file(sub_doc) ==
          '1609da1e2a97793957eb26d50d1707790ff69a79598f268201fb7546ff52cf93', sha_file(sub_doc))
    check('submission::json_sha', sha_file(sub_json) ==
          'ad3cc610b1b414615bf47e0d604a631269ee518a5628e7bcedecc1fbb4a743f0', sha_file(sub_json))
    s = load(sub_json)
    check('submission::format', s['format'] == 'd09-i08-continuity-recovery-d-audit-submission-v1')
    check('submission::document_binding', s['submissionDocument'] == {
        'path': 'artifacts/D09_I08_ORIGIN144_CONTINUITY_D_SUBMISSION/D_SUBMISSION.md',
        'sha256': sha_file(sub_doc)}, s['submissionDocument'])
    check('submission::zero_state', s['state_at_submission'] == {
        'naturalUnits': 0, 'originRootAdvancement': 0,
        'execution': 'NOT_AUTHORIZED',
        'auditStatus': 'UNAUDITED_PENDING_INDEPENDENT_D_AUDIT',
        'v3EngineeringLimitedAcceptance': 'synthetic fixture only; no natural entry'},
        s['state_at_submission'])
    aobj = s['auditObject']
    v2c = aobj['v2']
    v3c = aobj['v3']
    head = git(repo, 'rev-parse', 'HEAD').strip()
    commits = {
        'v2Input': v2c['inputCommit'],
        'v2Prereg': v2c['preregCommit'],
        'v2Evidence': v2c['evidenceCommit'],
        'v3Prereg': v3c['preregCommit'],
        'v3Published272': v3c['published272Commit'],
        'v3Evidence': v3c['evidenceCommit'],
        'v3Close': v3c['closeCommit'],
        'submission': '476a7e7ff21cac605e9b30bc1cabcedbd591c840',
    }
    for k, c in commits.items():
        check(f'commit::{k}_exists', git(repo, 'cat-file', '-t', c).strip() == 'commit', c)
        check(f'commit::{k}_ancestor', subprocess.run(
            ['git', '-C', str(repo), 'merge-base', '--is-ancestor', c, 'HEAD']).returncode == 0, c)
    check('commit::v2_evidence_sha', commits['v2Evidence'] ==
          'e0e8b3ccd9ded8a20e10fbd3f1ce2e6329b8e413')
    check('commit::v2_prereg_sha', commits['v2Prereg'] ==
          '27ec29e891ebc3b97d29c7487c7f597287541df2')
    check('commit::v3_published272_sha', commits['v3Published272'] ==
          '890a0bcd2f085f31f4bbf29b590231769e883611')
    check('commit::v3_evidence_sha', commits['v3Evidence'] ==
          '4fc3d4202ff5582c4dddd609bfab31a18e194370')
    check('commit::v3_close_sha', commits['v3Close'] ==
          'cee6fd1a7d9db8f03c1aa9d24e063e9aeb6a26a7')
    check('commit::v2_evidence_ancestor_of_v3_prereg',
          subprocess.run(['git', '-C', str(repo), 'merge-base', '--is-ancestor',
                          commits['v2Evidence'], commits['v3Prereg']]).returncode == 0)

    def name_status(commit):
        rows = [l for l in git(repo, 'show', '--name-status', '--format=', commit).splitlines() if l.strip()]
        return [(l.split('\t')[0], l.split('\t', 1)[1]) for l in rows]

    subns = name_status(commits['submission'])
    check('commit::submission_added', sorted(p for st, p in subns if st == 'A') == [
        'artifacts/D09_I08_ORIGIN144_CONTINUITY_D_SUBMISSION/D_SUBMISSION.md',
        'artifacts/D09_I08_ORIGIN144_CONTINUITY_D_SUBMISSION/submission.json'], subns)
    check('commit::submission_modified', sorted(p for st, p in subns if st == 'M') == [
        'CURRENT.md', 'artifacts/D09_I08_ORIGIN144/HANDOFF.md'], subns)
    closens = name_status(commits['v3Close'])
    check('commit::v3_close_only_report_and_current', sorted(closens) == sorted([
        ('A', 'artifacts/D09_I08_ORIGIN144/remote_recovery/publication.json'),
        ('M', 'CURRENT.md'), ('M', 'artifacts/D09_I08_ORIGIN144/HANDOFF.md')]), closens)

    def changed_since(base, paths):
        return [l for l in git(repo, 'diff', '--name-only', base, 'HEAD', '--', *paths).splitlines() if l.strip()]

    check('frozen::v2_package_unchanged_since_evidence',
          changed_since(commits['v2Evidence'], ['artifacts/D09_I08_ORIGIN144/continuity']) == [])
    check('frozen::v3_package_unchanged_since_close',
          changed_since(commits['v3Close'], ['artifacts/D09_I08_ORIGIN144/remote_recovery']) == [])
    frozen_paths = [
        'artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE',
        'artifacts/D09_I08_ORIGIN144_NATURAL_PREREG',
        'artifacts/D09_I08_ORIGIN144/long',
        'artifacts/D09_I08_ORIGIN144/metered',
        'artifacts/D09_I08_ORIGIN144/unified',
        'artifacts/D09_I08_ORIGIN144/resident_history',
        'design', 'engineering/d09/authority.py',
    ]
    check('frozen::physics_runner_prereg_evidence_unchanged_since_runner_freeze',
          changed_since('b6c1a8655e5db2e71bbb599edabd6fe9d42e2477', frozen_paths) == [])
    out['commit_binding'] = {
        'audited_head_before_d_commit': head,
        'submission_commit': commits['submission'],
        'commits': commits,
    }

    # ---- V2 package hashes, code identity, evidence -------------------
    for name, expected in v2c['packageFilesSha256'].items():
        check(f'v2::package_sha::{name}', sha_file(V2 / name) == expected, expected)
    sums_ok = subprocess.run(['sha256sum', '-c', 'SHA256SUMS'], cwd=V2, capture_output=True).returncode == 0
    check('v2::sha256sums_all_ok', sums_ok)
    code = {'protocol': sha_file(V2 / 'PROTOCOL.md'),
            'driver': sha_file(V2 / 'window.py'),
            'runner': sha_file(PKG / 'natural_runner.py')}
    check('v2::code_identity', code == v2c['codeBindings'], code)
    check('v2::frozen_runner_sha', code['runner'] ==
          'a78315563d93bdd6fd46137eb61915753fa833b0fad68da57eb9cc336b630b90')
    check('v2::long_raw_sha', sha_file(LONG / 'verified.jsonl.gz') ==
          'a234a40d0879518607e5660102b08c433e78763daf08294b9ead570186639406')
    verified = load(V2 / 'verified.json')
    check('v2::verified_summary', verified['verifiedUnits'] == 4352 and
          verified['rawSHA'] == '21a66f22eed943ea73c1d949f5df91c783040674117f6973f22c882d1cc479a3' and
          verified['naturalUnits'] == 0 and verified['code'] == code and
          verified['anchorChain'] == sha_file(V2 / 'seals.json'),
          {k: verified[k] for k in ('verifiedUnits', 'rawSHA', 'naturalUnits', 'anchorChain')})
    check('v2::verified_rejections_8', verified['rejections'] == [
        'wrong_anchor', 'missing_obs', 'extra_tail', 'error_stop',
        'power_cut_after_unit', 'stale', 'archive_damage', 'terminal_reopen'],
        verified['rejections'])
    seals = load(V2 / 'seals.json')
    cuts = [48, 272, 1904, 3585, 4352]
    ok = len(seals) == 5
    prev = ZERO
    prior_u = 0
    for cut, item in zip(cuts, seals):
        se, t = item['seal'], item['seal']['state']['token']
        ok &= (item['anchor'] == H(J(se)))
        ok &= (se['prev'] == prev)
        ok &= (se['first'] == prior_u + 1)
        ok &= (t['u'] == cut and t['locked'] is False)
        ok &= (se['code'] == code and se['mode'] == 'fixture' and se['auth'] == ZERO)
        ok &= (se['status'] == ('FIXTURE_END' if cut == 4352 else 'PAUSED'))
        ok &= (se['requested'] == (cut in (48, 3585)))
        if cut == 4352:
            ok &= (t['a'] == 4352 and t['v'] == 2 * 4352 + 4352 // 272)
        else:
            ok &= (t['a'] == (cut // 272) * 272 and t['v'] == 2 * cut + cut // 272)
        ok &= (se['state']['identity']['run'] == 'I08-fixture-v1')
        ok &= (se['state']['root'] ==
               'e823e277bcec547d8e177e049deecdf7c890c60d5af18478f136ae43a3f7f2ae')
        prev = item['anchor']
        prior_u = cut
    check('v2::seals_chain_and_invariants', ok)
    terminal_token = seals[-1]['seal']['state']['token']
    check('v2::terminal_token_matches_long_result',
          terminal_token == load(LONG / 'result.json')['fixture'])
    rec_out = subprocess.run([sys.executable, '-B', str(V2 / 'reconcile.py')],
                             capture_output=True, cwd=repo)
    check('v2::reconcile_rc', rec_out.returncode == 0, rec_out.stderr[-300:].decode(errors='replace'))
    check('v2::reconcile_output_equals_reconciled_json',
          rec_out.stdout == (V2 / 'reconciled.json').read_bytes(), H(rec_out.stdout))
    reconciled = load(V2 / 'reconciled.json')
    check('v2::reconciled_origin_grants', reconciled['grantSeals'][0][:3] == [48, 1, 91] and
          reconciled['grantSeals'][1][:3] == [3585, 2, 53] and
          reconciled['grantSeals'][1][3] == load(P / 'metered/consumption.json')['start'] and
          reconciled['units'] == 4352 and reconciled['bytesChain'] == verified['rawSHA'],
          reconciled)
    out['v2_evidence'] = {
        'verifiedUnits': verified['verifiedUnits'], 'rawSHA': verified['rawSHA'],
        'anchorChain': verified['anchorChain'], 'rejections': verified['rejections'],
        'windowSeconds': verified['windowSeconds'], 'naturalUnits': 0,
        'specific_seals': [{'cut': it['seal']['state']['token']['u'],
                            'a': it['seal']['state']['token']['a'],
                            'v': it['seal']['state']['token']['v'],
                            'status': it['seal']['status'],
                            'requested': it['seal']['requested'],
                            'anchor': it['anchor']} for it in seals],
    }

    # ---- V2 schedule & budget arithmetic ------------------------------
    lh = load(V2 / 'local_host.json')
    budget = load(V2 / 'budget.json')
    check('v2::local_host_zero_natural', lh['naturalUnits'] == 0)
    check('v2::local_host_fixture_head_matches_seal',
          all(lh['fixtureHead'][k] == terminal_token[k] for k in ('u', 'a', 'v', 'unit', 'archive', 'locked')),
          lh['fixtureHead'])
    check('v2::local_host_natural_origin',
          lh['origin'] == '86926d72c434fb5a4b561583eb585027e05554fc067ef7c5e22a61cfcb5a1d13' and
          lh['identity']['run'] == 'I08-origin-v1' and
          lh['identity']['tape'] == '85d4f67ddd1a48f326b8fd38b3c4855cac41b8ca210f4bd9966347f3cf13cc11' and
          lh['token']['u'] == lh['token']['a'] == lh['token']['v'] == 0 and
          lh['token']['locked'] is False)
    total = 68488 * 17 + 1
    step = 4096 * 17
    ends = list(range(step, total, step)) + [total]
    check('v2::window_plan_17', len(ends) == 17 and ends == budget['windowEnds'] and
          ends[-1] == 1164297 and ends[-2] == 1114112 and
          ends[-1] - ends[-2] == 2952 * 17 + 1 and
          budget['historyUnitsPerFullWindow'] == 69632 and
          budget['normalTail'] == 50184 and budget['tailEOF'] == 1, ends)
    cold = lh['copyColdSeconds'] * (sum(ends) + sum(ends[:-1])) / 4352 / 3600
    check('v2::cold_and_backup_hours', abs(cold - budget['coldAndBackupHours']) < 1e-12, cold)

    def extrapolate(t):
        total_s = core_s = 0.0
        peak = 0.0
        prev_end = 0
        for end in ends:
            ut = t * (end - prev_end) / 4352
            reread = lh['copyColdSeconds'] * (prev_end + end) / 4352
            wmin = (ut + reread) / 60
            core_s += t * (end - prev_end) / 4352
            total_s += ut + reread
            peak = max(peak, wmin)
            prev_end = end
        return {'coreHours': core_s / 3600, 'totalHours': total_s / 3600,
                'peakMinutes': peak}

    direct = extrapolate(lh['fixtureSeconds'])
    seg = extrapolate(sum(t for u, t in verified['windowSeconds']))
    for label, got, want in [('direct', direct, budget['direct']),
                             ('segmented', seg, budget['segmentedSample'])]:
        for key in ('coreHours', 'totalHours', 'peakMinutes'):
            check(f'v2::budget_{label}_{key}', abs(got[key] - want[key]) < 1e-9,
                  {'recomputed': got[key], 'stored': want[key]})
    check('v2::budget_zero_natural_and_open', budget['execution'] == 'NOT_AUTHORIZED' and
          budget['continuousWindowVerified'] is False and
          budget['estimatedBytes'] == lh['doublePlusRebuild'] == 5840519040 and
          budget['availableBytes'] == lh['diskFree'] == 19171614720 and
          budget['availableRAM'] == lh['availableMemory'] == 9754656768 and
          budget['observedRAM'] == lh['peakRSSproxy'] == 125530112)
    ratio = total / 4352
    derived_double = int(3 * lh['finalSampleBytes'] * ratio + 3 * lh['peakSampleBytes'])
    check('v2::double_plus_rebuild_derivation',
          derived_double == lh['doublePlusRebuild'] and
          2 * lh['finalSampleBytes'] <= lh['twoCopiesBytes'] <=
          2 * lh['finalSampleBytes'] + 1000000,
          {'derived_double': derived_double,
           'twoCopiesBytes': lh['twoCopiesBytes'],
           'twoCopiesMinus2Final': lh['twoCopiesBytes'] - 2 * lh['finalSampleBytes']})
    check('v2::budget_not_upper_bound_declaration',
          budget['continuousWindowVerified'] is False and budget['execution'] == 'NOT_AUTHORIZED')
    out['v2_budget'] = {
        'local_host_node': lh['node'], 'local_host_python': lh['python'],
        'fixtureSeconds': lh['fixtureSeconds'], 'copyColdSeconds': lh['copyColdSeconds'],
        'segmentedSampleSumSeconds': round(sum(t for u, t in verified['windowSeconds']), 4),
        'direct': direct, 'segmentedSample': seg,
        'coldAndBackupHours': cold,
        'estimatedBytes': budget['estimatedBytes'], 'availableBytes': budget['availableBytes'],
        'ratio_available_to_estimate': budget['availableBytes'] / budget['estimatedBytes'],
        'continuousWindowVerified': False, 'execution': 'NOT_AUTHORIZED',
        'not_an_upper_bound': True,
    }

    # ---- static protocol/implementation checks + safe auth probes ------
    window_src = (V2 / 'window.py').read_text()
    need_window = [
        "if not __debug__ or 'D09_NATURAL_AUTHORIZATION' in os.environ",
        "assert d==ROOT/'i08-local-authority-v2' and end is None and signal_at is None",
        "a=n.validate_authorization(authfile)",
        "v=a['document']['continuityV2']",
        "assert v['identity']==identity() and v['location']=='local' and v['windowTicks']==4096",
        "assert v['review']=='PASS' and len(v['reviewSha256'])==64",
        "assert sha(ROOT/'science/D09_I08_CONTINUITY/AUDIT.md')==v['reviewSha256']",
        "if fresh:\n  d.mkdir();(d/'store').mkdir();(d/'seals').mkdir()",
        "def latest(d,anchor,mode,auth):",
        "tip['status']=='PAUSED' and tip['first']==last+1",
        "if natural:end=min((r.index//69632+1)*69632,n.PHYSICAL_UNITS)",
        "if natural:os.environ['D09_NATURAL_AUTHORIZATION']='AUTHORIZED'",
        "finally:\n  os.environ.pop('D09_NATURAL_AUTHORIZATION',None);lock.close()",
        "assert s['a']==(u if u==r.limit else (u//272)*272)",
        "assert s['v']==2*u+(s['a']+271)//272",
        "for sig in (signal.SIGTERM,signal.SIGINT):signal.signal(sig,request)",
        "if natural:g,_=n.validate_unit_output(i,x)",
        "hits,ops=n.tally_port_markers(x['events'])",
    ]
    missing = [x for x in need_window if x not in window_src]
    check('v2::window_static_features', missing == [], missing)
    check('v2::auth_validation_precedes_mkdir',
          window_src.index("a=n.validate_authorization(authfile)") <
          window_src.index("if fresh:\n  d.mkdir()"))
    remote_src = (V3 / 'remote.py').read_text()
    need_remote = [
        "assert __debug__ and 'D09_NATURAL_AUTHORIZATION' not in os.environ",
        "def safe(s):",
        "assert p.parts and p.parts[0] in ('store','seals','lock')",
        "assert H(data)==expected==latest",
        "m['schema']=='ASM-V3-fixture-1'",
        "assert m['units']==(4352 if terminal else 272)",
        "assert m['previous']!='NEW' if terminal else m['previous']=='NEW'",
        "assert len(names)==len(set(names))",
        "assert objects=={p.name for p in (src/'objects').iterdir()}",
        "for h in objects:assert H((src/'objects'/h).read_bytes())==h",
        "assert check(d,m['anchor'],terminal)==m['proof']",
    ]
    missing = [x for x in need_remote if x not in remote_src]
    check('v3::remote_static_features', missing == [], missing)
    check('v3::no_origin_mode_in_remote',
          'origin' not in remote_src.replace('origin mode', ''))

    natural_dir = repo / 'i08-local-authority-v2'
    check('natural::dir_absent_before_probe', not natural_dir.exists())
    bad_auth = repo / 'tmp_d_bad_auth_probe.json'
    # put malformed probe file in /tmp, never in the repository
    with tempfile.TemporaryDirectory(prefix='d_audit_probe_', dir='/tmp') as td:
        missing_path = Path(td) / 'missing.json'
        malformed_path = Path(td) / 'malformed.json'
        malformed_path.write_bytes(b'{}')
        for label, authp in [('missing', missing_path), ('malformed', malformed_path)]:
            r = run([sys.executable, '-B', str(V2 / 'window.py'), 'origin',
                     str(authp), 'NEW'], cwd=repo, timeout=120)
            check(f'v2::natural_gate_{label}_rejected',
                  r.returncode != 0 and r.stdout == b'', r.stderr[-200:].decode(errors='replace'))
            check(f'v2::natural_gate_{label}_created_no_dir', not natural_dir.exists())
    check('natural::dir_absent_after_probes', not natural_dir.exists())
    out['natural_gate_probes'] = {
        'missing_auth': 'rejected before data directory creation',
        'malformed_auth': 'rejected before data directory creation',
        'data_dir': str(natural_dir.relative_to(repo)),
        'data_dir_exists': False,
        'naturalUnits': 0,
    }

    # ---- V3 read-only independent restore / negative reproduction ------
    ver3 = load(V3 / 'verified.json')
    pub = load(V3 / 'publication.json')
    latest_stored = load(V3 / 'LATEST.json')
    for name, expected in v3c['packageFilesSha256'].items():
        check(f'v3::package_sha::{name}', sha_file(V3 / name) == expected, expected)
    check('v3::zero_natural', ver3['naturalUnits'] == 0 and ver3['originRootAdvancement'] == 0)
    check('v3::verified_bindings',
          ver3['inputHead'] == commits['v2Evidence'] and
          ver3['prereg'] == commits['v3Prereg'] and
          ver3['published272'] == commits['v3Published272'] and
          ver3['verifiedUnits'] == 4352 and
          ver3['remoteReadbackObjects'] == 6 and
          ver3['terminalFiles'] == 39 and ver3['terminalObjects'] == 48,
          {k: ver3[k] for k in ('inputHead', 'prereg', 'published272',
                                'verifiedUnits', 'remoteReadbackObjects')})
    objdir = V3 / 'objects'
    objs = {p.name for p in objdir.iterdir()}
    check('v3::objects_count_49', len(objs) == 49, len(objs))
    check('v3::objects_content_addressed',
          all(H(p.read_bytes()) == p.name for p in objdir.iterdir()))
    trees = {k: sorted(l for l in git(repo, 'ls-tree', '-r', '--name-only',
                                      commits[k], '--', RRREL).splitlines() if l.strip())
             for k in ('v3Published272', 'v3Evidence')}
    check('v3::commit_890a0bcd_9_files', len(trees['v3Published272']) == 9, len(trees['v3Published272']))
    tree4352 = trees['v3Evidence']
    check('v3::commit_4fc3d420_tree_shape',
          len(tree4352) == 59 and len([x for x in tree4352 if '/objects/' in x]) == 49 and
          len([x for x in tree4352 if '/objects/' not in x]) == 10,
          {'total': len(tree4352), 'objects': len([x for x in tree4352 if '/objects/' in x])})
    check('v3::publication_bindings',
          pub['input'] == commits['v3Published272'] and pub['terminal'] == commits['v3Evidence'] and
          pub['firstReadback'] == 9 and pub['terminalReadback'] == 56 and
          pub['latest'] == latest_stored and
          pub['oldPublicationRejectedAgainstActualLatest'] is True and
          pub['rawSHA'] == ver3['rawSHA'] and pub['naturalUnits'] == 0, pub)
    check('v3::latest_stored_matches_commit',
          (V3 / 'LATEST.json').read_bytes() ==
          blob(repo, commits['v3Evidence'], f'{RRREL}/LATEST.json'))
    out['v3_reported_readback_counts'] = {
        'firstReadback': pub['firstReadback'],
        'tree_890a0bcd_files': len(trees['v3Published272']),
        'terminalReadback': pub['terminalReadback'],
        'tree_4fc3d420_files_total': len(tree4352),
        'tree_4fc3d420_objects': len([x for x in tree4352 if '/objects/' in x]),
        'tree_4fc3d420_nonobjects': len([x for x in tree4352 if '/objects/' not in x]),
        'note': ('firstReadback=9 matches tree file count at 890a0bcd; '
                 'terminalReadback=56 is an A process observation not derivable '
                 'from tree counts (59=49+10) or commit change count (51); '
                 'all tree files/objects were independently hash-checked.'),
    }

    def make_dl(commit, manifest_rel, outdir):
        outdir.mkdir()
        data = blob(repo, commit, f'{RRREL}/{manifest_rel}')
        m = json.loads(data)
        (outdir / 'manifest.json').write_bytes(data)
        refs = {h for f in m['files'] for h in f['chunks']}
        (outdir / 'objects').mkdir()
        for h in sorted(refs):
            b = blob(repo, commit, f'{RRREL}/objects/{h}')
            assert H(b) == h
            (outdir / 'objects' / h).write_bytes(b)
        return m, data, refs

    with tempfile.TemporaryDirectory(prefix='d_audit_v3_', dir='/tmp') as td:
        T = Path(td)
        dl272 = T / 'dl272'
        m272, d272, refs272 = make_dl(commits['v3Published272'], 'run/272.json', dl272)
        check('v3::manifest272_sha', H(d272) ==
              '82f06daf9e116d66d82c1385367f9a2abfafec252ef5bf8fcb52bbe6a87d3efa')
        c272 = {'files': len(m272['files']), 'refs': sum(len(f['chunks']) for f in m272['files']),
                'unique': len(refs272), 'dirs': len(m272['dirs'])}
        check('v3::manifest272_counts', c272 ==
              {'files': 8, 'refs': 8, 'unique': 6, 'dirs': 8}, c272)
        r = run([sys.executable, '-B', str(V3 / 'remote.py'), 'restore', str(dl272),
                 str(T / 'r272'), H(d272), H(d272)])
        check('v3::restore272_rc', r.returncode == 0, r.stderr.decode(errors='replace'))
        p272 = json.loads(r.stdout)
        check('v3::restore272_proof_matches_verified',
              p272 == ver3['restored'] and
              p272['anchor'] == ver3['first']['anchor'] and
              p272['seal'] == ver3['first']['seal'] and
              p272['rawSHA'] == '6af4d20744ae8cba6ee3467ccc1dd594d6b63478d5e1b5f7f96c1e291d67f392' and
              p272['units'] == 272, p272['anchor'])
        cs = run(['sha256sum', '-c', str(V3 / 'SHA256SUMS-272')], cwd=T / 'r272')
        check('v3::checksums272_ok', cs.returncode == 0 and
              len(cs.stdout.decode().strip().splitlines()) == 8)
        neg = run([sys.executable, '-B', str(V3 / 'negative.py'), str(dl272)])
        check('v3::negative_rc', neg.returncode == 0, neg.stderr.decode(errors='replace'))
        njson = json.loads(neg.stdout)
        check('v3::negative_exact_10', njson == ver3['negative'] and
              njson['passed'] == 10 and njson['naturalUnits'] == 0, njson)
        stale_dest = T / 'stale_dest'
        st = run([sys.executable, '-B', str(V3 / 'remote.py'), 'restore', str(dl272),
                  str(stale_dest), H(d272),
                  v3c['packageFilesSha256']['run/4352.json']])
        check('v3::old272_rejected_against_latest4352',
              st.returncode != 0 and not stale_dest.exists())

        dl4352 = T / 'dl4352'
        m4352, d4352, refs4352 = make_dl(commits['v3Evidence'], 'run/4352.json', dl4352)
        check('v3::manifest4352_sha', H(d4352) ==
              '54e7bfdac7005134a004871c8c3158358a678b3e5a4cf1977a6ab632e57973f8')
        c4352 = {'files': len(m4352['files']),
                 'refs': sum(len(f['chunks']) for f in m4352['files']),
                 'unique': len(refs4352), 'dirs': len(m4352['dirs'])}
        check('v3::manifest4352_counts', c4352 ==
              {'files': 39, 'refs': 50, 'unique': 48, 'dirs': 8}, c4352)
        check('v3::object_union_exact', refs272 | refs4352 == objs and len(refs272 & refs4352) == 5,
              {'intersection': len(refs272 & refs4352), 'union': len(refs272 | refs4352)})
        r = run([sys.executable, '-B', str(V3 / 'remote.py'), 'restore', str(dl4352),
                 str(T / 'r4352'), H(d4352), H(d4352), 'terminal'])
        check('v3::restore4352_terminal_rc', r.returncode == 0, r.stderr.decode(errors='replace'))
        p4352 = json.loads(r.stdout)
        check('v3::restore4352_proof_matches_verified',
              p4352['anchor'] == ver3['terminal']['anchor'] and
              p4352['seal'] == ver3['terminal']['seal'] and
              p4352['rawSHA'] == '21a66f22eed943ea73c1d949f5df91c783040674117f6973f22c882d1cc479a3' and
              p4352['units'] == 4352, p4352['anchor'])
        cs = run(['sha256sum', '-c', str(V3 / 'SHA256SUMS-4352')], cwd=T / 'r4352')
        check('v3::checksums4352_ok', cs.returncode == 0 and
              len(cs.stdout.decode().strip().splitlines()) == 39)
        check('v3::manifest_proofs_match_restores', m272['proof'] == p272 and m4352['proof'] == p4352)
        latest = load(V3 / 'LATEST.json')
        check('v3::latest_binding',
              latest['manifestSHA'] == H(d4352) and latest['anchor'] == p4352['anchor'] and
              latest['previous'] == H(d272) and latest['unit'] == 4352 and
              m4352['previous'] == H(d272) and m272['previous'] == 'NEW')
        tail = ver3['unpublishedTail']
        tt = tail['seal']['state']['token']
        check('v3::unpublished_tail_identity',
              (tt['u'], tt['a'], tt['v']) == (300, 272, 601) and
              tail['seal']['prev'] == ver3['first']['anchor'] and
              tail['seal']['first'] == 273 and tail['seal']['status'] == 'PAUSED' and
              tail['anchor'] not in {p272['anchor'], p4352['anchor'], latest['anchor']})
        seals4352 = sorted(p.name for p in (T / 'r4352' / 'seals').iterdir())
        check('v3::restored_seals_only_published',
              seals4352 == ['000000000272.json', '000000004352.json'], seals4352)
        s272 = load(T / 'r4352' / 'seals/000000000272.json')
        s4352 = load(T / 'r4352' / 'seals/000000004352.json')
        check('v3::terminal_seal_state',
              s272['status'] == 'PAUSED' and s4352['status'] == 'FIXTURE_END' and
              s4352['prev'] == H((T / 'r4352' / 'seals/000000000272.json').read_bytes()) and
              s4352['first'] == 273 and
              s4352['state']['token'] == {
                  'a': 4352, 'u': 4352, 'v': 8720, 'locked': False,
                  'unit': '9bc43238c9f34e07f04d603911527327a331270c90a6ef5aee444551457572e2',
                  'archive': '6829ad90790017c385d59615cb53f788d5b88a4b07008a1e2772cbc348908ee4'})
        ident = s4352['state']['identity']
        check('v3::fixture_identity_separate_from_natural',
              ident['run'] == 'I08-fixture-v1' and
              ident['tape'] == 'e5d5a5a0d538c5ffdcf668f99cf9e2dc8dcc1528df110f5814abd7c7f25ff4fa' and
              s4352['state']['root'] ==
              'e823e277bcec547d8e177e049deecdf7c890c60d5af18478f136ae43a3f7f2ae' and
              s4352['mode'] == 'fixture' and s4352['auth'] == ZERO and
              ident['engine'] == '10c503609a61ca57a58d0f824d6472551289b343586d01a0bea3e8bd755459e0' and
              ident['journal'] == '2cf7519b616f237f00b17b1f22b85324e070682676d48990fa2ebdbd698dfc35',
              ident)
        out['v3_restore_and_negative'] = {
            'manifest272': c272, 'manifest4352': c4352,
            'objects_total': len(objs), 'refs_intersection': len(refs272 & refs4352),
            'restore272_proof_matches_verified': True,
            'restore272_rawSHA': p272['rawSHA'],
            'checksums272': '8/8 OK',
            'negative': njson,
            'old272_rejected_against_latest4352': True,
            'restore4352_terminal_proof_matches_verified': True,
            'restore4352_rawSHA': p4352['rawSHA'],
            'checksums4352': '39/39 OK',
            'latest_binding': latest,
            'unpublished_tail': {'u': 300, 'a': 272, 'v': 601,
                                 'anchor': tail['anchor'], 'observed_units': 28},
            'fixture_identity': {'run': ident['run'], 'tape': ident['tape'],
                                 'root': s4352['state']['root'], 'mode': 'fixture', 'auth': ZERO},
            'natural_origin_not_used': '86926d72c434fb5a4b561583eb585027e05554fc067ef7c5e22a61cfcb5a1d13',
            'naturalUnits': 0, 'originRootAdvancement': 0,
        }

    # ---- read-only status of protected paths ---------------------------
    clean = git(repo, 'status', '--porcelain', '--', 'artifacts', 'design',
                'engineering', 'CURRENT.md', 'artifacts/D09_I08_ORIGIN144/HANDOFF.md')
    check('readonly::protected_paths_clean', clean.strip() == '', clean)
    check('readonly::natural_data_dir_absent', not (repo / 'i08-local-authority-v2').exists())

    out['checks'] = CHECKS
    out['all_checks_pass'] = True
    out['naturalUnits'] = 0
    out['originRootAdvancement'] = 0
    out['execution'] = 'NOT_AUTHORIZED'
    out['scope'] = ('D independent read-only verification of joint V2 local '
                    'windowed continuity and V3 remote fixture recovery '
                    'submission; zero natural units; synthetic temp dirs only; '
                    'no repository protected path modified.')
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]))
