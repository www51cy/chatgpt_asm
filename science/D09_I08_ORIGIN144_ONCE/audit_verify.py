#!/usr/bin/env python3
"""D independent post-audit of the actual one-shot 204-unit V2 real regression
comparison on d282-run (execution archive a7b06d64) and A's manager comparison
(2a2e62f1), against the sealed M7-T-G reference package (27ee7aeb).

Read-only on all committed evidence, frozen source/reference trees, the live
run scene and the durable claim. Runs only the submitted read-only checkers
(verify_once.py, compare.py) and temporary-copy SQLite/pack inspection.
No advance, no run, no approval, no authority transaction, no marker removal.
"""
import collections
import gzip
import hashlib
import json
import os
import re
import sqlite3
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

H = lambda b: hashlib.sha256(b).hexdigest()
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':')).encode()


def need(x, msg):
    if not x:
        raise AssertionError(msg)


def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args])


def git_commit(repo, c):
    need(subprocess.run(['git', '-C', str(repo), 'cat-file', '-e', c + '^{commit}']).returncode == 0,
         'missing commit ' + c)
    need(subprocess.run(['git', '-C', str(repo), 'merge-base', '--is-ancestor', c, 'HEAD']).returncode == 0,
         'not ancestor of HEAD: ' + c)
    return git(repo, 'rev-parse', c + '^{commit}').decode().strip()


def git_blob(repo, commit, path):
    return git(repo, 'show', commit + ':' + path)


def run_checked(cmd, cwd=None):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True)
    need(p.returncode == 0, 'command failed: ' + ' '.join(map(str, cmd)) + ' :: ' +
         p.stderr.decode(errors='replace'))
    return p


def check_sums(pkg, exact=True):
    pkg = Path(pkg)
    listed = {}
    for line in (pkg / 'SHA256SUMS').read_text().splitlines():
        h, n = line.split('  ', 1)
        need(n not in listed and len(h) == 64, 'manifest line ' + n)
        listed[n] = h
        p = pkg / n
        need(p.is_file(), 'missing listed ' + n)
        need(H(p.read_bytes()) == h, 'SHA256SUMS mismatch ' + n)
    present = {str(f.relative_to(pkg)) for f in pkg.rglob('*')
               if f.is_file() and f.name != 'SHA256SUMS'}
    if exact:
        need(present == set(listed), 'SHA256SUMS coverage differs')
    else:
        need(set(listed) <= present, 'listed subset not present')
    return {'listed': len(listed), 'present': len(present), 'exact_coverage': set(listed) == present,
            'entries': listed}


def load_raw(pkg, sums_name='RAW_SHA256SUMS', only=None):
    lines = (Path(pkg) / sums_name).read_text().splitlines()
    listed = {}
    for line in lines:
        h, n = line.split('  ', 1)
        need(n not in listed and len(h) == 64, 'raw manifest line ' + n)
        listed[n] = h
    out = {}
    for n in (listed if only is None else only):
        p = Path(pkg) / 'delta' / (n + '.gz')
        need(p.is_file(), 'missing delta ' + n)
        b = gzip.decompress(p.read_bytes())
        need(H(b) == listed[n], 'raw hash ' + n)
        out[n] = b
    if only is None:
        delta_names = {str(p.relative_to(Path(pkg) / 'delta'))[:-3]
                       for p in (Path(pkg) / 'delta').rglob('*.gz')}
        need(delta_names == set(listed), 'delta set differs')
    return out, listed


def tree_scan(root):
    root = Path(root)
    files = {}
    dirs = []
    syms = []
    total = 0
    pycache = 0
    digest = hashlib.sha256()
    for cur, ds, fs in os.walk(root, followlinks=False):
        cur = Path(cur)
        ds.sort()
        fs.sort()
        for d in ds:
            p = cur / d
            dirs.append(str(p.relative_to(root)))
            if d == '__pycache__':
                pycache += 1
        for f in fs:
            p = cur / f
            rel = str(p.relative_to(root))
            if p.is_symlink():
                syms.append(rel)
                continue
            b = p.read_bytes()
            total += len(b)
            files[rel] = H(b)
            digest.update(rel.encode() + b'\0' + files[rel].encode() + b'\n')
    return {'counts': {'files': len(files), 'dirs': len(dirs), 'symlinks': len(syms),
                       'bytes': total, 'pycache_dirs': pycache},
            'tree_sha256': digest.hexdigest(), 'files': files, 'dirs': sorted(dirs)}


def parse_time(path):
    s = Path(path).read_text()
    def grab(pat, conv):
        m = re.search(pat, s)
        need(m is not None, 'time field missing ' + path.name + ' ' + pat)
        return conv(m.group(1))
    return {
        'user': grab(r'User time \(seconds\): ([0-9.]+)', float),
        'sys': grab(r'System time \(seconds\): ([0-9.]+)', float),
        'rss': grab(r'Maximum resident set size \(kbytes\): (\d+)', int),
        'exit': grab(r'Exit status: (\d+)', int),
    }


ROOT_HASH = 'a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636'
SRC_TOKEN = {'u': 2244, 'a': 2244, 'v': 4620,
             'unit': '6f36b002d8c1b2bc9ab95f73e89c9fb2c840842461ae02354036da1a19c87d44',
             'archive': '6968f45d48d3ea5a41939a4fa1b098838646e8067e1bdde90a181fda9c999e79',
             'locked': False}
FINAL = {'u': 2448, 'a': 2448, 'v': 5040,
         'unit': '9af729c8b918b137bceed1ba5e33d15e2a2f2d953a76bdbacf6a2a29d4f68331',
         'archive': '395b8d6c52ff70f8049408c43f177af81bc1ed9e37269f50c97ef5de0e27600d',
         'locked': False}
APPROVAL_SHA = 'a3360842c9f1463c6bc07dbdf03fbeb0254fbb154505dae6e8c08851eab5593e'
PAIR_AGG = '4018e71f0bd774e60b683aae10b640637ff0a6493d4aed1745c78b959553a920'
G8_DIGEST = '6d474ed24b26bab8d9508ed2d236d09b0aa8bfa8f2939d8457b4afab28cbe4fa'
G8_PACK = '6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771'
DB_SHA = 'b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69'
SRC_DB_SHA = '81aa9e4ecf69121fc76828f884d5ee9b41fbc0ab5f8d9ec504526c75c70356e0'
SRC_INV_SHA = '9c6bc8b719b01aba21cf75e83d4fdc04cdcbbf0200fdeb10019831f86c5daeb2'
TG_RAW_SHA = '2771cd312279fabb8b6e108567a105aa9dc9ae8d500f59d9211b548e131f754a'
MANAGER_RESULT_SHA = '5f549b275b865fe918bf2d3f2e50208a5fb1af8c58cf13c2d21833cdf6aedd5a'
BASELINE_NS = 3394208079789


def boundary(u):
    return {'u': u, 'a': u, 'v': 2 * u + u // 17, 'locked': False}


def replay_requests(rows, units, obs, issued, arcs, terminal=(2448, 2448, 2448, 5040)):
    """Independent replay of the full receipt chain and alias structure."""
    need([r[0] for r in rows] == list(range(1, len(rows) + 1)), 'rowid contiguity')
    tags = {'unit': 'confirmUnit', 'obs': 'observe', 'archive': 'confirmArchive'}
    u = a = o = 0
    last = None
    prev = None
    aliases = suffix = 0
    for v, (rowid, op, rid, h, b) in enumerate(rows, 1):
        z = json.loads(b)
        need(z['status'] == 'OK' and z['request'] == h and J(z) == b, 'receipt canonical ' + str(v))
        i = z['i']
        need(op in tags and rid == tags[op] + '-' + str(i), 'request id ' + str(v))
        if op == 'unit':
            need(u == o == i - 1 and u - a < 17, 'unit order ' + str(i))
            u = i
            need(units[i][3] == v, 'unit rev ' + str(i))
        elif op == 'obs':
            need(u == i == o + 1, 'obs order ' + str(i))
            need(issued[i] == (units[i][0], obs[i][0]) and
                 obs[i][1] == units[i][0] and obs[i][2] == v, 'observation binding ' + str(i))
            need(z.get('binding') == [obs[i][0], units[i][0], v], 'receipt binding ' + str(i))
            o = i
        else:
            need(i % 17 == 0 and u == o == i == a + 17 and arcs[i][2] == v, 'archive order ' + str(i))
            a = i
        token = {'u': u, 'a': a, 'v': v, 'unit': units[u][0], 'archive': arcs[a][1],
                 'locked': False}
        need(z['token'] == token, 'token ' + str(v))
        key = (u, a, token['unit'], token['archive'])
        if key == last:
            need(prev == 'unit' and op == 'obs', 'alias pair ' + str(v))
            aliases += 1
            if i > 2244:
                suffix += 1
        last = key
        prev = op
    need((u, a, o, v) == terminal, 'terminal state')
    return {'receipts': len(rows), 'receipts_unit': sum(r[1] == 'unit' for r in rows),
            'receipts_obs': sum(r[1] == 'obs' for r in rows),
            'receipts_archive': sum(r[1] == 'archive' for r in rows),
            'aliases_all': aliases, 'aliases_suffix': suffix}


def main(repo, source_work, live_run, claim_path):
    repo = Path(repo).resolve()
    source_work = Path(source_work).resolve()
    live_run = Path(live_run).resolve()
    claim_path = Path(claim_path)
    li = repo / 'artifacts/D09_I08_ORIGIN144/suffix/live_integration'
    once = li / 'once_aa06b534'
    manager = li / 'manager_204'
    ev = repo / 'artifacts/D09_M7_TAIL_ADMISSION_PREREG'
    tg = ev / 'm7tg_2448'
    src_ev = ev / 'live132_tf2'
    out = {}

    # ---------- commits / worktree / pins ----------
    commits = {
        'prior_d_audit': 'dc0c256d464a288d13c3d21c6e87ea943220d79a',
        'a_execution_authorization': 'aa06b534aa4f916fcd46b19b3d179653884c94d0',
        'v2_entry_commit': '1efd0d2dcf8a0b1e2438dd266a2a99172f282613',
        'v2_qualification_commit': 'fbc2bce2fd65cf05e6ab8a41eb48e8813dff73e2',
        'tg_terminal_2448_commit': '27ee7aebeece421f336728a28b19ae16e36f2823',
        'tf2_source_run_commit': 'eb8ef9dd2b7301df1a797062457c0a07b113ad1a',
        'execution_archive_commit': 'a7b06d646aadf4eec407b094bda6c9483451e785',
        'manager_comparison_commit': '2a2e62f1475ef25d1e5a0854da56ad0646208256',
    }
    for c in commits.values():
        need(git_commit(repo, c) == c, 'commit ' + c)
    for older, newer in [('prior_d_audit', 'a_execution_authorization'),
                         ('a_execution_authorization', 'execution_archive_commit'),
                         ('execution_archive_commit', 'manager_comparison_commit'),
                         ('v2_entry_commit', 'v2_qualification_commit')]:
        need(subprocess.run(['git', '-C', str(repo), 'merge-base', '--is-ancestor',
                             commits[older], commits[newer]]).returncode == 0,
             'ancestry ' + older + '->' + newer)
    need(subprocess.run(['git', '-C', str(repo), 'diff', '--quiet',
                         commits['execution_archive_commit'], '--',
                         'artifacts/D09_I08_ORIGIN144/suffix/live_integration/once_aa06b534']).returncode == 0,
         'once archive worktree != a7b06d64')
    need(subprocess.run(['git', '-C', str(repo), 'diff', '--quiet',
                         commits['manager_comparison_commit'], '--',
                         'artifacts/D09_I08_ORIGIN144/suffix/live_integration/manager_204']).returncode == 0,
         'manager worktree != 2a2e62f1')
    need(subprocess.run(['git', '-C', str(repo), 'diff', '--quiet',
                         commits['v2_entry_commit'], '--',
                         'artifacts/D09_I08_ORIGIN144/suffix/live_integration/regression_v2.py']).returncode == 0,
         'regression_v2 worktree != v2 entry')
    need(subprocess.run(['git', '-C', str(repo), 'diff', '--quiet',
                         commits['v2_entry_commit'], '--',
                         'artifacts/D09_I08_ORIGIN144/suffix/integration/active_obs/live_obs_batch.py']).returncode == 0,
         'live_obs_batch worktree != v2 entry')
    pins = {
        'artifacts/D09_I08_ORIGIN144/suffix/live_integration/execute_once.py':
            '2799c3579f705f81bb8697f91bee11204af52083988807b0bdea636be1564cd5',
        'artifacts/D09_I08_ORIGIN144/suffix/live_integration/regression_v2.py':
            'cd4cb64c7d3b239741d54b19e2a8036f07d6c81d6f359088ae06209768e1d1b1',
        'artifacts/D09_I08_ORIGIN144/suffix/integration/active_obs/live_obs_batch.py':
            'a5d9f501235d907e57b6f7186ea11232a4be3f172b3a9514d24cf919ec420c78',
        'artifacts/D09_I08_ORIGIN144/suffix/live_integration/once_aa06b534/verify_once.py':
            '14f14e966652c0c9706936876554eb811169a70d9acc3704fe3f0ef47f3dcdcc',
        'artifacts/D09_I08_ORIGIN144/suffix/live_integration/once_aa06b534/verified.json':
            '7ffe975a9b2032e2a8bb5115f6f93f67f700a86311bd9dda070be104381fdf38',
        'artifacts/D09_I08_ORIGIN144/suffix/live_integration/once_aa06b534/RESULT.md':
            'cb58f2c3899c019a3cb9d08ce419cbf0cc29a7932f1652244e69bf72c5811751',
        'artifacts/D09_I08_ORIGIN144/suffix/live_integration/manager_204/compare.py':
            'e47179e2ab59c5519fd0d457bb952c1514cdf1a9c6c1f8d90937808daa18dff8',
        'artifacts/D09_I08_ORIGIN144/suffix/live_integration/manager_204/result.json':
            MANAGER_RESULT_SHA,
        'artifacts/D09_I08_ORIGIN144/suffix/live_integration/manager_204/RESULT.md':
            'b48dd62480a27de387fac1c0324676e69eaa0b96f1e8fe46234f2c6de083c01a',
    }
    for rel, sha in pins.items():
        need(H((repo / rel).read_bytes()) == sha, 'pin ' + rel)
    need(git_blob(repo, commits['a_execution_authorization'],
                  'artifacts/D09_I08_ORIGIN144/suffix/live_integration/execute_once.py') ==
         (li / 'execute_once.py').read_bytes(), 'execute_once blob at aa06b534')
    need(git_blob(repo, commits['v2_entry_commit'],
                  'artifacts/D09_I08_ORIGIN144/suffix/live_integration/regression_v2.py') ==
         (li / 'regression_v2.py').read_bytes(), 'regression_v2 blob at 1efd0d2d')
    need(git_blob(repo, commits['v2_entry_commit'],
                  'artifacts/D09_I08_ORIGIN144/suffix/integration/active_obs/live_obs_batch.py') ==
         (repo / 'artifacts/D09_I08_ORIGIN144/suffix/integration/active_obs/live_obs_batch.py').read_bytes(),
         'live_obs_batch blob at 1efd0d2d')
    out['commits'] = commits
    out['pins'] = pins

    # ---------- archive manifests and submitted verifier reproduction ----------
    once_man = check_sums(once, exact=True)
    need(once_man['listed'] == 78 and once_man['present'] == 78 and
         len([p for p in once.rglob('*') if p.is_file()]) == 79, 'once archive file count')
    need((once / 'RAW_SHA256SUMS').read_bytes().hex() != '' and
         H((once / 'RAW_SHA256SUMS').read_bytes()) ==
         '50c3d3dec3d14c85e2ece64a5338f38396cd2c1dfe2a8461994c3c98e52feed3', 'raw manifest pin')
    need(H((once / 'SHA256SUMS').read_bytes()) ==
         '72fe02f3bfa8bccadcd911dce8cca3140f91acc1f2a99cbae930408369c07580', 'sums manifest pin')
    once_raw, once_raw_sums = load_raw(once)
    need(len(once_raw) == 16, 'once raw count')
    expected_raw = {'RG_ORIGIN.json', 'integrated/authority/ledger.db',
                    'integrated/packs/group-08.pack', 'rg-operations.jsonl'} | {
                        f'rg-tick-{t}.json' for t in range(133, 145)}
    need(set(once_raw) == expected_raw, 'once raw keys')

    v1 = run_checked([sys.executable, '-B', str(once / 'verify_once.py'), str(once)])
    need(v1.stdout == (once / 'verified.json').read_bytes(), 'verify_once output != verified.json')
    v2 = run_checked([sys.executable, '-B', str(once / 'verify_once.py'), str(once)])
    need(v2.stdout == v1.stdout, 'verify_once nondeterministic')
    verified = json.loads(v1.stdout)

    m1 = run_checked([sys.executable, '-B', str(manager / 'compare.py'), str(once), str(ev)])
    need(m1.stdout == (manager / 'result.json').read_bytes(), 'compare output != result.json')
    need(H(m1.stdout) == MANAGER_RESULT_SHA, 'manager result sha')
    m2 = run_checked([sys.executable, '-B', str(manager / 'compare.py'), str(once), str(ev)])
    need(m2.stdout == m1.stdout, 'compare nondeterministic')
    manager_result = json.loads(m1.stdout)
    out['submitted_verifiers'] = {
        'once_manifest': {'listed': once_man['listed'], 'files_total': 79, 'exact_coverage': True},
        'once_raw_entries': len(once_raw),
        'verify_once_runs': 2, 'verify_once_exact': True,
        'verify_once_summary': verified,
        'compare_runs': 2, 'compare_exact': True,
        'compare_result_sha256': MANAGER_RESULT_SHA,
    }

    # ---------- approval / wrapper logs / per-tick logs / times ----------
    approval_b = (once / 'logs/approval.json').read_bytes()
    need(H(approval_b) == APPROVAL_SHA, 'approval sha')
    a = json.loads(approval_b)
    need(a['decision'] == 'A_MINIMAL_REAL_REGRESSION_204_AFTER_D_READY' and
         a['range'] == [2245, 2448] and a['authorized_host'] == 'd282-run' and
         a['start_db_sha256'] == SRC_DB_SHA and a['inventory_sha256'] == SRC_INV_SHA and
         a['root'] == ROOT_HASH and
         a['prior'] == '0682a458a080de5359913deda494533ba71911621718af4c3c7e212eed191bba' and
         a['reference_package_sha256'] == TG_RAW_SHA and
         a['candidate_sha256'] == pins['artifacts/D09_I08_ORIGIN144/suffix/integration/active_obs/live_obs_batch.py'] and
         a['frozen_commit'] == commits['v2_entry_commit'] and
         a['closure_d_commit'] == commits['prior_d_audit'] and
         a['d_review_commit'] == commits['prior_d_audit'] and
         a['a_authorization_commit'] == commits['a_execution_authorization'] and
         a['qualification_commit'] == commits['v2_qualification_commit'] and
         a['source_commit'] == commits['tf2_source_run_commit'] and
         a['tape_gz_sha256'] == 'cdee7601150cea51c5c996023358e69bcc61d29b44c791420303b0a86c24a5cd' and
         a['sha256'] == {
             'regression_v2.py': 'cd4cb64c7d3b239741d54b19e2a8036f07d6c81d6f359088ae06209768e1d1b1',
             'live_obs_batch.py': 'a5d9f501235d907e57b6f7186ea11232a4be3f172b3a9514d24cf919ec420c78',
             'closure.py': 'c8893a78a6044180bfe99d5807dee1a8743cc501aa6d0f6fdaebf5588ec7f9cd',
             'resume.py': '340c996a63374746d5b73559d69c5382dadf18e0c1afb86dc7ea2d036a6c2628'},
         'approval critical pins')
    need(len(a['dependencies']) == 12, 'approval dependencies count')
    tree_pins = {
        'deps': (5169, 63, 525598155, '0b35ad0a77696fd15a47906e50836f00ebae2a60e5c85daeb74d4f66e24909fb'),
        'source_2244': (2360, 11, 244373512, '0f07d42b04dd307f916d0425b9f91fe02c4a63d2a028cd970c8c9c889204008c'),
        'evidence': (51, 8, 949067, '4b910fbf7ab363f7ffc588563cabf92a4fdced1cce7f1ec8f0db88edb7dcf4be'),
        'reference_package': (522, 10, 9187342, '04683034ed3812501dcddfdc89db9c27e6d98adb7e5d1fea96ad143e2e699a7f'),
    }
    for k, (nf, nd, nb, ts) in tree_pins.items():
        t = a['trees'][k]
        need((t['counts']['files'], t['counts']['dirs'], t['counts']['bytes'], t['tree_sha256']) ==
             (nf, nd, nb, ts), 'approval tree ' + k)
    need(a['host_preflight']['host'] == 'd282-run', 'approval host')
    need((once / 'logs/d09_i08_execute_once.exit').read_text() == '0\n', 'outer exit')
    need((once / 'logs/d09_i08_execute_once.stderr').read_bytes() == b'', 'outer stderr')
    need((once / 'logs/d09_i08_execute_once.stdout').read_bytes() == b'', 'outer stdout')
    need((once / 'logs/host_identity.txt').read_text().splitlines()[0] == 'd282-run', 'host identity')
    comp = json.loads((once / 'logs/completed.json').read_bytes())
    expected_log_names = {'approval.json', 'completed.json', 'host_identity.txt',
                          'd09_i08_execute_once.exit', 'd09_i08_execute_once.stdout',
                          'd09_i08_execute_once.stderr'} | {
        f'tick-{t}.{kind}' for t in range(133, 145)
        for kind in ('external.json', 'stdout', 'stderr', 'time')}
    need({p.name for p in (once / 'logs').iterdir()} == expected_log_names, 'logs file set')

    ticks_json = {}
    ext_logs = {}
    times = {}
    for t in range(133, 145):
        z = json.loads(once_raw[f'rg-tick-{t}.json'])
        ticks_json[t] = z
        stdout_b = (once / f'logs/tick-{t}.stdout').read_bytes()
        need(json.loads(stdout_b) == z, 'tick stdout json ' + str(t))
        need((once / f'logs/tick-{t}.stderr').read_bytes() == b'', 'tick stderr ' + str(t))
        e = json.loads((once / f'logs/tick-{t}.external.json').read_bytes())
        need(e['tick'] == t and e['exit_code'] == 0 and isinstance(e['wall_ns'], int), 'tick external ' + str(t))
        ext_logs[t] = e
        tm = parse_time(once / f'logs/tick-{t}.time')
        need(tm['exit'] == 0, 'time exit ' + str(t))
        times[t] = tm
    walls = [ext_logs[t]['wall_ns'] for t in range(133, 145)]
    need(comp == {'approval_sha256': APPROVAL_SHA, 'wall_ns': walls,
                  'external_seconds': sum(walls) / 1e9,
                  'baseline_seconds': 3394.208079789, 'final': FINAL,
                  'status': 'WAIT_POSTAUDIT'}, 'completed.json')
    out['logs'] = {
        'approval_sha256': APPROVAL_SHA, 'outer_exit': 0, 'outer_stdout_stderr_empty': True,
        'host': 'd282-run', 'completed': comp,
        'tick_logs': 12, 'tick_exits_all_zero': True,
        'stdout_json_equals_raw_tick': True,
        'time_totals': {
            'user_s': round(sum(times[t]['user'] for t in times), 2),
            'sys_s': round(sum(times[t]['sys'] for t in times), 2),
            'max_rss_kib': max(times[t]['rss'] for t in times),
            'per_tick_rss_kib': [times[t]['rss'] for t in range(133, 145)],
        },
    }

    # ---------- TG sealed reference raw and pair aggregate ----------
    need(H((tg / 'RAW_SHA256SUMS').read_bytes()) == TG_RAW_SHA, 'tg raw manifest sha')
    tg_names = {}
    for line in (tg / 'RAW_SHA256SUMS').read_text().splitlines():
        h, n = line.split('  ', 1)
        need(n not in tg_names, 'tg raw dup ' + n)
        tg_names[n] = h
    need(len(tg_names) == 460, 'tg raw count')
    # category sanity
    cat = collections.Counter(
        'plain' if n.startswith('plain/') else
        'obs' if n.startswith('integrated/writer/obs/') else
        'segments' if 'segments/' in n else 'other' for n in tg_names)
    need(cat['plain'] == 204 and cat['obs'] == 204 and cat['segments'] == 24, 'tg raw categories')
    need('tg-operations.jsonl' in tg_names and 'integrated/authority/ledger.db' in tg_names and
         'integrated/packs/group-08.pack' in tg_names, 'tg raw essential names')
    tg_need = {f'plain/{i:012d}.unit' for i in range(2245, 2449)} | \
              {f'integrated/writer/obs/{i:012d}.unit' for i in range(2245, 2449)}
    new_stems = [f'{lo:012d}-{lo + 16:012d}' for lo in range(2245, 2433, 17)]
    need(len(new_stems) == 12, 'new stem count')
    for stem in new_stems:
        tg_need |= {f'integrated/writer/segments/{stem}.json',
                    f'integrated/writer/segments/{stem}.jsonl.gz'}
    tg_need |= {'tg-operations.jsonl', 'integrated/authority/ledger.db',
                'integrated/packs/group-08.pack'} | {f'tg-tick-{t}.json' for t in range(133, 145)}
    tg_raw = {}
    for n in tg_need:
        need(n in tg_names, 'tg raw name missing ' + n)
        b = gzip.decompress((tg / 'delta' / (n + '.gz')).read_bytes())
        need(H(b) == tg_names[n], 'tg raw hash ' + n)
        tg_raw[n] = b
    tg_units = {i: tg_raw[f'plain/{i:012d}.unit'] for i in range(2245, 2449)}
    tg_obs = {i: tg_raw[f'integrated/writer/obs/{i:012d}.unit'] for i in range(2245, 2449)}
    pairs = [[i, H(tg_units[i]), H(tg_obs[i])] for i in range(2245, 2449)]
    need(H(J(pairs)) == PAIR_AGG, 'pair aggregate')
    for t in range(133, 145):
        need(ticks_json[t]['sealed_reference_origin'] == PAIR_AGG, 'tick pair origin ' + str(t))
        need(ticks_json[t]['approval_sha256'] == APPROVAL_SHA, 'tick approval ' + str(t))
        n_adv = sum(w.get('kind') == 'advance' for w in ticks_json[t]['worker_calls'])
        need(n_adv == 17, 'tick advance count ' + str(t))

    # ---------- independent DB / positive path / receipt replay ----------
    db_b = once_raw['integrated/authority/ledger.db']
    pack_b = once_raw['integrated/packs/group-08.pack']
    ops_b = once_raw['rg-operations.jsonl']
    need(H(db_b) == DB_SHA, 'db sha')
    need(H(pack_b) == G8_PACK and len(pack_b) == 28678472, 'pack sha/size')
    need(db_b == tg_raw['integrated/authority/ledger.db'], 'db != TG db')
    need(pack_b == tg_raw['integrated/packs/group-08.pack'], 'pack != TG pack')
    need(ops_b == tg_raw['tg-operations.jsonl'], 'ops != TG ops')
    ops = [json.loads(x) for x in ops_b.splitlines()]
    need(len(ops) == 650, 'ops lines')

    direct = {}
    with tempfile.TemporaryDirectory(prefix='d-i08-once-db-') as td:
        p = Path(td) / 'ledger.db'
        p.write_bytes(db_b)
        con = sqlite3.connect(p.as_uri() + '?mode=ro&immutable=1', uri=True)
        try:
            need(con.execute('pragma integrity_check').fetchone() == ('ok',), 'integrity')
            counts = {t: con.execute('select count(*) from ' + t).fetchone()[0]
                      for t in ('units', 'issued', 'obs', 'archives', 'requests',
                                'publication', 'publication_base', 'conflicts')}
            need(counts == {'units': 2449, 'issued': 2448, 'obs': 2448, 'archives': 145,
                            'requests': 5040, 'publication': 2, 'publication_base': 1,
                            'conflicts': 0}, 'counts')
            need(con.execute('select u,a,rev from runs').fetchall() == [(2448, 2448, 5040)], 'runs')
            units = {i: (h, b, z, rev) for i, h, b, z, rev in
                     con.execute('select i,h,b,z,rev from units')}
            obs = {i: (h, u, rev) for i, h, u, rev in
                   con.execute('select i,h,unit,rev from obs')}
            issued = {i: (u, s) for i, u, s in
                      con.execute('select i,unit,side from issued')}
            arcs = {i: (m, h, rev) for i, m, h, rev in
                    con.execute('select i,m,h,rev from archives')}
            rows = list(con.execute('select rowid,op,id,h,result from requests order by rowid'))
            pubs = con.execute('select g,record,digest from publication order by g').fetchall()
            pbase = con.execute('select g,pin from publication_base').fetchall()
            need(pbase == [(6, '0d6d0bbaf1715db8f7c6d70964e7fbf37378892d001225bbfada22a4bdabdf5f')],
                 'publication_base')
            need(pubs[0][0] == 7 and pubs[0][2] ==
                 '0682a458a080de5359913deda494533ba71911621718af4c3c7e212eed191bba' and
                 pubs[1][0] == 8 and pubs[1][2] == G8_DIGEST and
                 H(pubs[1][1]) == G8_DIGEST, 'publication rows')
            # full table integrity/contiguity/revs/archives chain
            need(set(units) == set(range(0, 2449)), 'units range')
            need(set(obs) == set(range(1, 2449)) and set(issued) == set(range(1, 2449)), 'obs/issued range')
            need(set(arcs) == set(range(0, 2449, 17)), 'archives range')
            need(units[0] == (ROOT_HASH, ROOT_HASH, ROOT_HASH, 0), 'unit 0')
            for i in range(1, 2449):
                need(units[i][3] == 2 * i - 1 + (i - 1) // 17, 'unit rev ' + str(i))
                need(obs[i][2] == 2 * i + (i - 1) // 17, 'obs rev ' + str(i))
                need(issued[i] == (units[i][0], obs[i][0]) and obs[i][1] == units[i][0],
                     'issued binding ' + str(i))
            for i in range(0, 2449, 17):
                m, h, rev = arcs[i]
                mj = json.loads(m)
                if i == 0:
                    need(mj == {'index': 0, 'digest': ROOT_HASH, 'state': ROOT_HASH,
                                'manifest': ROOT_HASH} and h == ROOT_HASH and rev == 0, 'archive 0')
                    continue
                need(H(m) == h and rev == 2 * i + 1 + (i - 1) // 17, 'archive hash/rev ' + str(i))
                need(mj['first'] == i - 16 and mj['last'] == i, 'archive bounds ' + str(i))
                need(mj['lastDigest'] == units[i][0] and mj['lastState'] == units[i][2],
                     'archive last ' + str(i))
                need(mj['firstBefore'] == units[i - 16][1], 'archive firstBefore ' + str(i))
                need(mj['previous'] == units[i - 17][0], 'archive previous ' + str(i))
                need(mj['previousSegment'] == arcs[i - 17][1], 'archive previousSegment ' + str(i))
            # new 204 units/obs match TG sealed raw bytes and chain
            prev_h = units[2244][0]
            prev_after = units[2244][2]
            for i in range(2245, 2449):
                ub = tg_units[i]
                ob = tg_obs[i]
                uj = json.loads(ub)
                oj = json.loads(ob)
                need(J(uj) + b'\n' == ub and J(oj) == ob, 'canonical sealed bytes ' + str(i))
                need(H(ub) == units[i][0] and H(ob) == obs[i][0], 'sealed hashes ' + str(i))
                need(uj['index'] == i and uj['prev'] == prev_h and uj['before'] == prev_after and
                     uj['after'] == units[i][2], 'unit chain ' + str(i))
                need(units[i][1] == uj['before'] and obs[i][1] == units[i][0] and
                     issued[i] == (units[i][0], obs[i][0]), 'DB binding ' + str(i))
                prev_h, prev_after = H(ub), uj['after']
            # full receipt replay
            replayed = replay_requests(rows, units, obs, issued, arcs)
            need(replayed['receipts_unit'] == 2448 and replayed['receipts_obs'] == 2448 and
                 replayed['receipts_archive'] == 144 and replayed['aliases_all'] == 2448 and
                 replayed['aliases_suffix'] == 204, 'replay totals')
            # new 420 receipts
            new_rows = [r for r in rows if r[0] >= 4621]
            new_counts = collections.Counter(r[1] for r in new_rows)
            need(len(new_rows) == 420 and new_counts == {'unit': 204, 'obs': 204, 'archive': 12},
                 'new receipts 420')
            # negative gap tests on projection replay
            gaps = []
            for j in (1, 4619, 4621, 5038):
                try:
                    replay_requests(rows[:j] + rows[j + 1:], units, obs, issued, arcs)
                except (ValueError, AssertionError, KeyError, IndexError) as exc:
                    gaps.append([j + 1, str(exc)])
                else:
                    raise AssertionError('gap accepted ' + str(j + 1))
            need([g[0] for g in gaps] == [2, 4620, 4622, 5039], 'gap rejection positions')
            # publication g8 record fields
            rec_b, digest = pubs[1][1], pubs[1][2]
            rec = json.loads(rec_b)
            need(rec['schema'] == 'ASM-DYNAMIC-PUBLICATION-v1' and rec['group'] == 8 and
                 rec['prior'] == pubs[0][2] and rec['root'] == ROOT_HASH and
                 rec['run_sha256'] == '81600084048298c719faa44aa27f79ab34cccb2aa99d1d28c88c85b89a13d26f' and
                 rec['index_sha256'] == '52089e9797cac706a42ebdd55c9964fe25fd959150bfec2bae3e81bd3649d8b3' and
                 rec['confirmed'] == {'a': 2448, 'u': 2448, 'v': 5040} and
                 rec['first'] == {'index': 2176, 'digest': units[2176][0],
                                  'manifest': arcs[2176][1], 'state': units[2176][2]} and
                 rec['last'] == {'index': 2448, 'digest': units[2448][0],
                                 'manifest': arcs[2448][1], 'state': units[2448][2]} and
                 rec['pack_sha256'] == G8_PACK and rec['bytes'] == len(pack_b) and
                 rec['units'] == 272 and rec['observations'] == 272 and rec['segments'] == 16,
                 'publication g8 record')
            # independent ops-log result verification against DB receipts
            req_by_op_i = {}
            for rowid, op, rid, h, res in rows:
                z = json.loads(res)
                req_by_op_i[(op, z['i'])] = z
            need(len(ops) == 650 and ops[-1] == {'op': 'publish', 'commit': G8_DIGEST} and
                 ops[-2]['op'] == 'finish' and ops[-2]['i'] == 0 and
                 ops[-2]['result'] == {'token': FINAL, 'status': 'BUDGET_END'}, 'ops tail')
            idx = 0
            token = dict(SRC_TOKEN)
            pack_manifest_matches = 0
            for i in range(2245, 2449):
                # advance
                x = ops[idx]; idx += 1
                need(x == {'op': 'advance', 'i': i,
                           'result': {'token': token, 'status': 'PENDING_CONFIRM'}},
                     'advance op ' + str(i))
                # confirmUnit
                x = ops[idx]; idx += 1
                zr = req_by_op_i[('unit', i)]
                need(x['op'] == 'confirmUnit' and x['i'] == i and
                     x['result'] == {'receipt': zr, 'token': zr['token'],
                                     'status': 'OBSERVATION_INCOMPLETE'}, 'confirmUnit op ' + str(i))
                token = zr['token']
                # observe
                x = ops[idx]; idx += 1
                zr = req_by_op_i[('obs', i)]
                st = 'BUDGET_END' if i == 2448 else 'READY'
                need(x['op'] == 'observe' and x['i'] == i and
                     x['result'] == {'receipt': zr, 'token': zr['token'], 'status': st},
                     'observe op ' + str(i))
                token = zr['token']
                if i % 17 == 0:
                    # packSegment
                    x = ops[idx]; idx += 1
                    man = arcs[i][0]
                    need(x['op'] == 'packSegment' and x['i'] == i and
                         x['result'] == {'manifest': json.loads(man), 'token': token, 'status': st},
                         'packSegment op ' + str(i))
                    pack_manifest_matches += 1
                    # confirmArchive
                    x = ops[idx]; idx += 1
                    zr = req_by_op_i[('archive', i)]
                    need(x['op'] == 'confirmArchive' and x['i'] == i and
                         x['result'] == {'receipt': zr, 'token': zr['token'], 'status': st},
                         'confirmArchive op ' + str(i))
                    token = zr['token']
                    # reclaim
                    x = ops[idx]; idx += 1
                    need(x == {'op': 'reclaim', 'i': i,
                               'result': {'token': token, 'status': st}}, 'reclaim op ' + str(i))
            idx += 2  # tail finish/publish already checked
            need(idx == 650, 'ops consumed count')
            need(token == FINAL, 'ops final token')
            need(pack_manifest_matches == 12, 'pack manifests matched')
            direct = {
                'db_sha256': H(db_b), 'counts': counts, 'runs': [2448, 2448, 5040],
                'archives_chain_ok': 145, 'unit_obs_issued_bindings_ok': 204,
                'rev_formulas_ok': True, 'receipt_replay': replayed,
                'new_receipts': {'count': 420, 'rows': '4621..5040',
                                 'by_op': dict(new_counts)},
                'gap_rejections': gaps,
                'ops_log': {'lines': 650, 'equals_tg_raw': True,
                            'advance_ops': 204, 'confirm_unit_ops': 204, 'observe_ops': 204,
                            'pack_segment_ops': 12, 'confirm_archive_ops': 12,
                            'reclaim_ops': 12, 'tail': ['finish', 'publish'],
                            'pack_manifest_matches': pack_manifest_matches},
                'publication': {
                    'g7_digest': pubs[0][2], 'g8_digest': G8_DIGEST,
                    'g8_record_sha256': H(rec_b), 'g8_pack_sha256': rec['pack_sha256'],
                    'g8_bytes': rec['bytes'], 'g8_units': rec['units'],
                    'g8_observations': rec['observations'], 'g8_segments': rec['segments'],
                },
            }
        finally:
            con.close()
    out['positive_path'] = direct

    # ---------- publication pack / recovery / inventory composition ----------
    need(pack_b[:8] == b'ASMPACK1', 'pack magic')
    n = struct.unpack('>Q', pack_b[8:16])[0]
    hdr_b = pack_b[16:16 + n]
    hdr = json.loads(hdr_b)
    need(J(hdr) == hdr_b, 'pack header canonical')
    need(hdr['group'] == 8 and len(hdr['rows']) == 304, 'pack header')
    rows_map = {}
    pos = 0
    for name, off, size, sha in hdr['rows']:
        need(name not in rows_map and off == pos and 0 <= size, 'pack row layout ' + name)
        blob = pack_b[16 + n + off:16 + n + off + size]
        need(len(blob) == size and H(blob) == sha, 'pack row hash ' + name)
        rows_map[name] = blob
        pos += size
    need(pos == len(pack_b) - 16 - n, 'pack data size')
    expected_pack_names = {f'obs/{i:012d}.unit' for i in range(2177, 2449)} | {
        f'segments/{stem}.{ext}' for stem in
        [f'{lo:012d}-{lo + 16:012d}' for lo in range(2177, 2433, 17)]
        for ext in ('json', 'jsonl.gz')}
    need(len(expected_pack_names) == 304 and set(rows_map) == expected_pack_names,
         'pack object set')
    old_stems = [f'{lo:012d}-{lo + 16:012d}' for lo in range(2177, 2245, 17)]
    need(len(old_stems) == 4, 'old stems')

    src_inv_gz = (src_ev / 'state/work132_inventory.json.gz').read_bytes()
    src_inv = json.loads(gzip.decompress(src_inv_gz))
    need(H(gzip.decompress(src_inv_gz)) == SRC_INV_SHA, 'source inventory sha')
    winv = json.loads(gzip.decompress((once / 'state/work_inventory.json.gz').read_bytes()))
    need(len(src_inv['files']) == 2360 and len(src_inv['dirs']) == 11, 'source inventory shape')
    need(len(winv['files']) == 2299 and len(winv['dirs']) == 11, 'work inventory shape')
    need(set(winv['dirs']) == set(src_inv['dirs']), 'dirs unchanged')

    # old pack objects match source inventory and source actual bytes
    old_obs = set(range(2177, 2245))
    old_seg_objs = {f'integrated/writer/segments/{stem}.{ext}' for stem in old_stems
                    for ext in ('json', 'jsonl.gz')}
    for i in range(2177, 2245):
        rel = f'integrated/writer/obs/{i:012d}.unit'
        blob = rows_map[f'obs/{i:012d}.unit']
        need(rel in src_inv['files'] and H(blob) == src_inv['files'][rel] and
             blob == (source_work / rel).read_bytes(), 'old obs pack/source ' + rel)
    for rel in old_seg_objs:
        stem_ext = rel.split('/')[-1]
        blob = rows_map[f'segments/{stem_ext}']
        need(rel in src_inv['files'] and H(blob) == src_inv['files'][rel] and
             blob == (source_work / rel).read_bytes(), 'old seg pack/source ' + rel)
    # new pack objects match TG sealed raw bytes and pack segment semantics
    for i in range(2245, 2449):
        need(rows_map[f'obs/{i:012d}.unit'] == tg_obs[i], 'new obs pack != TG ' + str(i))
    for stem in new_stems:
        for ext in ('json', 'jsonl.gz'):
            tg_name = f'integrated/writer/segments/{stem}.{ext}'
            need(rows_map[f'segments/{stem}.{ext}'] == tg_raw[tg_name],
                 'new segment pack != TG ' + stem + '.' + ext)
    # all 16 segments: canonical manifest, plain/gz semantics, archive linkage, chain
    seg_lines = {}
    for stem in [f'{lo:012d}-{lo + 16:012d}' for lo in range(2177, 2433, 17)]:
        man_b = rows_map[f'segments/{stem}.json']
        man = json.loads(man_b)
        lo = int(stem[:12])
        hi = int(stem[-12:])
        need(J(man) == man_b, 'seg manifest canonical ' + stem)
        plain = gzip.decompress(rows_map[f'segments/{stem}.jsonl.gz'])
        lines = plain.splitlines(keepends=True)
        need(len(lines) == 17, 'seg lines ' + stem)
        need(man['bytes'] == len(plain) and man['sha256'] == H(plain), 'seg bytes/sha ' + stem)
        need(man['first'] == lo and man['last'] == hi, 'seg bounds ' + stem)
        need(man['lastDigest'] == H(lines[-1]) == units[hi][0], 'seg lastDigest ' + stem)
        need(man['lastState'] == json.loads(lines[-1])['after'] == units[hi][2],
             'seg lastState ' + stem)
        need(man['firstBefore'] == json.loads(lines[0])['before'] == units[lo][1],
             'seg firstBefore ' + stem)
        need(man['previous'] == units[lo - 1][0], 'seg previous ' + stem)
        if lo > 2177:
            prev_stem = f'{lo - 17:012d}-{lo - 1:012d}'
            need(man['previousSegment'] == H(rows_map[f'segments/{prev_stem}.json']),
                 'seg previousSegment chain ' + stem)
        else:
            need(man['previousSegment'] == '30573a2d059effbc32be1d8d0c1ba5bcad707ce013bf90b2485c0551281e22f9',
                 'seg group8 prior manifest')
        need(H(man_b) == arcs[hi][1] and arcs[hi][0] == man_b, 'seg archive row link ' + stem)
        seg_lines[stem] = lines
    # removed 76 and exact inventory composition
    removed = set(src_inv['files']) - set(winv['files'])
    expected_removed = {f'integrated/writer/obs/{i:012d}.unit' for i in range(2177, 2245)} | old_seg_objs
    need(removed == expected_removed and len(removed) == 76, 'removed file set')
    added = set(winv['files']) - set(src_inv['files'])
    changed = {k for k in winv['files'] if k in src_inv['files'] and
               winv['files'][k] != src_inv['files'][k]}
    expected_added = {'RG_ORIGIN.json', 'integrated/packs/group-08.pack', 'rg-operations.jsonl'} | \
                     {f'rg-tick-{t}.json' for t in range(133, 145)}
    need(added == expected_added and len(added) == 15, 'added file set')
    need(changed == {'integrated/authority/ledger.db'}, 'changed files')
    need(set(once_raw) == added | changed, 'delta equals added+changed')
    composition = {k: v for k, v in src_inv['files'].items() if k not in removed}
    for k in once_raw:
        composition[k] = H(once_raw[k])
    need(composition == winv['files'], 'exact inventory composition')
    # source references unchanged, no new references
    src_refs = sorted(k for k in src_inv['files'] if 'reference' in k.lower())
    need(src_refs == ['reference-129.json', 'reference-130.json', 'reference-131.json',
                      'tail-reference-132.json'], 'source references')
    need(all(k in winv['files'] and winv['files'][k] == src_inv['files'][k] for k in src_refs),
         'source references changed')
    need(not any('reference' in k.lower() for k in added) and
         not any('reference' in k.lower() for k in once_raw), 'new reference present')
    # work_diff and terminal_check files
    wd = json.loads((once / 'state/work_diff_vs_source.json').read_bytes())
    need(set(wd['added_files']) == added and set(wd['removed_files']) == removed and
         wd['changed_files'] == ['integrated/authority/ledger.db'] and
         wd['added_dirs'] == [] and wd['removed_dirs'] == [] and
         wd['source_files'] == 2360 and wd['work_files'] == 2299 and
         wd['source_db_sha256'] == SRC_DB_SHA and wd['work_db_sha256'] == DB_SHA,
         'work_diff_vs_source.json')
    tc = json.loads((once / 'state/terminal_check.json').read_bytes())
    need(tc['db_integrity'] == 'ok' and tc['db_sha256'] == DB_SHA and
         tc['counts'] == {'archives': 145, 'conflicts': 0, 'issued': 2448, 'obs': 2448,
                          'publication': 2, 'requests': 5040, 'units': 2449} and
         tc['group8'] == {'bytes': 28678472, 'observations': 272, 'pack_sha256': G8_PACK,
                          'segments': 16, 'units': 272} and
         tc['last_unit'] == {'h': units[2448][0], 'i': 2448, 'rev': 5038, 'z': units[2448][2]} and
         tc['last_archive'] == {'h': arcs[2448][1], 'i': 2448,
                                'rev': 5040} and
         tc['last_request']['id'] == 'confirmArchive-2448' and
         tc['last_request']['op'] == 'archive' and tc['last_request']['token'] == FINAL and
         tc['removed_files'] == 76 and tc['added_files'] == 15 and tc['changed_files'] == 1 and
         tc['removed_categories'] == {'integrated/writer/obs': 68,
                                      'integrated/writer/segments': 8} and
         tc['source_files'] == 2360 and tc['work_files'] == 2299 and
         tc['source_dirs'] == 11 and tc['work_dirs'] == 11, 'terminal_check.json')
    data_sha = json.loads((once_raw['RG_ORIGIN.json']).decode())
    need(data_sha == {'approval_sha256': APPROVAL_SHA,
                      'candidate_sha256': pins['artifacts/D09_I08_ORIGIN144/suffix/integration/active_obs/live_obs_batch.py'],
                      'inventory_sha256': SRC_INV_SHA,
                      'reference_package_sha256': TG_RAW_SHA,
                      'source_commit': commits['tf2_source_run_commit'],
                      'source_db_sha256': SRC_DB_SHA}, 'RG_ORIGIN identity')
    out['publication_recovery'] = {
        'pack': {'magic': 'ASMPACK1', 'rows': 304, 'obs_objects': 272,
                 'segment_objects': 32, 'segments': 16, 'bytes': len(pack_b),
                 'sha256': G8_PACK, 'equals_tg_raw': True},
        'segments': {'count': 16, 'lines_each': 17, 'manifest_checks_ok': True,
                     'old_source_match': 4, 'new_tg_match': 12},
        'obs': {'old_source_match': 68, 'new_tg_match': 204},
        'removed_recovered_from_pack': len(removed),
        'removed_categories': {'integrated/writer/obs': 68,
                               'integrated/writer/segments': 8},
        'inventory_composition_exact': True,
        'source_references_unchanged': src_refs,
        'new_reference_files': 0,
        'work_diff_exact': True,
        'terminal_check_exact': True,
        'rg_origin_identity_exact': True,
    }

    # ---------- tick chains, leases, auths (once vs TG) ----------
    leases = [ticks_json[t]['leases'] for t in range(133, 145)]
    need(leases == [103, 122, 141, 160, 179, 198, 217, 236, 255, 274, 293, 9],
         'leases sequence')
    prev_final = dict(SRC_TOKEN)
    auths_count = 0
    for t in range(133, 145):
        z = ticks_json[t]
        hi = 17 * t
        tgz = json.loads(tg_raw[f'tg-tick-{t}.json'])
        need(z['initial'] == prev_final, 'once initial chain ' + str(t))
        expected_final = boundary(hi)
        expected_final['unit'] = units[hi][0]
        expected_final['archive'] = arcs[hi][1]
        need(z['final'] == expected_final, 'once final token ' + str(t))
        need(z['final'] == tgz['final'] and z['initial'] == tgz['initial'],
             'once vs TG tick tokens ' + str(t))
        need(z['head'] == {'index': hi, 'digest': units[hi][0], 'state': units[hi][2]},
             'once tick head ' + str(t))
        need(set(z['dirs']) == set(winv['dirs']), 'tick dirs ' + str(t))
        # advance worker heads for both arms
        for arm, tick in (('once', z), ('tg', tgz)):
            adv = [w for w in tick['worker_calls'] if w.get('kind') == 'advance']
            need(len(adv) == 17, arm + ' advance workers ' + str(t))
            for j, w in enumerate(adv):
                i = hi - 16 + j
                need(w['head'] == {'index': i, 'digest': H(tg_units[i]),
                                   'state': json.loads(tg_units[i])['after']},
                     arm + ' advance head ' + str(i))
        # TG tick reference chain and before/head
        prev_i = hi - 17
        before = {'index': prev_i, 'digest': units[prev_i][0] if prev_i >= 2245 else SRC_TOKEN['unit'],
                  'state': units[prev_i][2] if prev_i >= 2245 else
                  json.loads(tg_units[2245])['before']}
        # state after unit 2244 is before-state of unit 2245
        need(tgz['reference'] == {'advances': 17, 'before': before,
                                  'head': {'index': hi, 'digest': H(tg_units[hi]),
                                           'state': json.loads(tg_units[hi])['after']}},
             'tg reference ' + str(t))
        # auths
        auths = z['auths']
        need(len(auths) == (2 if t == 144 else 1), 'auths count ' + str(t))
        init = auths[0]
        u0 = 17 * (t - 1)
        need(init['reason'] == 'initialize' and init['u'] == u0 and init['a'] == u0 and
             init['observation_sealed'] == u0 and init['rows_validated'] == u0 and
             init['history_rows'] == u0 and init['archive_rows'] == u0 and
             init['observation_missing'] == 0 and init['spool_rows'] == 0 and
             init['has_tail'] is False and init['tail_unit'] is None and init['iid'] == 1,
             'initialize auth ' + str(t))
        auths_count += 1
        if t == 144:
            rec = auths[1]
            need(rec['reason'] == 'dynamic_publication_recovery' and rec['u'] == 2448 and
                 rec['a'] == 2448 and rec['observation_sealed'] == 2448 and
                 rec['rows_validated'] == 2448 and rec['history_rows'] == 2448 and
                 rec['archive_rows'] == 2448 and rec['observation_missing'] == 0 and
                 rec['sealed_files'] == 9 and rec['spool_rows'] == 0 and
                 rec['has_tail'] is False and rec['tail_unit'] is None and rec['iid'] == 1,
                 'dynamic publication recovery auth')
            auths_count += 1
        prev_final = z['final']
    # tick_summary consistency
    ts = json.loads((once / 'state/tick_summary.json').read_bytes())
    expected_ts_ticks = {}
    for t in range(133, 145):
        z = ticks_json[t]
        expected_ts_ticks[str(t)] = {
            'advance_calls': 17, 'exit_code': 0, 'external_ns': ext_logs[t]['wall_ns'],
            'final': z['final'], 'initial': z['initial'], 'inner_s': z['elapsed_s'],
            'inventory_sha256': z['inventory_sha256'], 'rss_kib': float(times[t]['rss']),
            'sealed_reference_origin': PAIR_AGG, 'sys_s': times[t]['sys'],
            'user_s': times[t]['user'],
        }
    expected_ts = {
        'advance_calls': 204, 'baseline_external_seconds': 3394.208079789,
        'baseline_inner_seconds': 3376.161,
        'external_ns': walls, 'external_ratio_to_baseline': sum(walls) / BASELINE_NS,
        'external_seconds': sum(walls) / 1e9,
        'inner_seconds': sum(ticks_json[t]['elapsed_s'] for t in range(133, 145)),
        'max_rss_kib': float(max(times[t]['rss'] for t in range(133, 145))),
        'sys_seconds': round(sum(times[t]['sys'] for t in range(133, 145)), 2),
        'ticks': expected_ts_ticks,
        'user_seconds': round(sum(times[t]['user'] for t in range(133, 145)), 2),
    }
    need(ts == expected_ts, 'tick_summary exact')
    out['ticks_chain'] = {
        'ticks': 12, 'advance_worker_heads_checked_per_arm': 204,
        'once_vs_tg_initial_final_equal': True, 'tg_reference_chain_ok': True,
        'leases': leases, 'auths_total': auths_count,
        'auths_initialize': 12, 'auths_dynamic_publication_recovery': 1,
        'tick_summary_exact': True,
    }

    # ---------- live preservation / source tree / markers ----------
    src_scan = tree_scan(source_work)
    need(src_scan['counts'] == {'files': 2360, 'dirs': 11, 'symlinks': 0,
                                'bytes': 244373512, 'pycache_dirs': 0} and
         src_scan['tree_sha256'] == tree_pins['source_2244'][3], 'source tree pin')
    need(src_scan['files'] == src_inv['files'] and src_scan['dirs'] == sorted(src_inv['dirs']),
         'source inventory vs source tree')
    live_scan = tree_scan(live_run / 'work')
    need(live_scan['files'] == winv['files'] and live_scan['dirs'] == sorted(winv['dirs']) and
         live_scan['counts']['files'] == 2299 and live_scan['counts']['dirs'] == 11,
         'live work inventory vs archive')
    need(H((source_work / 'integrated/authority/ledger.db').read_bytes()) == SRC_DB_SHA,
         'source db unchanged')
    claim_txt = claim_path.read_text().strip()
    claim = json.loads(claim_txt)
    need(claim == {'head': commits['a_execution_authorization'], 'work': str(live_run)},
         'claim marker')
    shared_live = ['approval.json', 'completed.json'] + [
        f'tick-{t}.{kind}' for t in range(133, 145)
        for kind in ('external.json', 'stderr', 'stdout', 'time')]
    live_files = {p.name: p for p in live_run.iterdir() if p.is_file()}
    need(set(live_files) == set(shared_live) | {'work.rg.lock'} and
         live_files['work.rg.lock'].stat().st_size == 0, 'live run file set')
    for nme in shared_live:
        need(live_files[nme].read_bytes() == (once / 'logs' / nme).read_bytes(),
             'live log matches archive ' + nme)
    bad_markers = []
    for root in (live_run, live_run / 'work'):
        for p in root.rglob('*'):
            if p.name in ('RG_FAILURE.json', 'RG_IN_PROGRESS.json', 'rg-tick-145.json'):
                bad_markers.append(str(p))
    need(not bad_markers, 'failure/145 markers present: ' + str(bad_markers))
    work_ticks = sorted(k for k in winv['files'] if k.startswith('rg-tick-'))
    need(work_ticks == [f'rg-tick-{t}.json' for t in range(133, 145)], 'work tick set')
    exec_src = (li / 'execute_once.py').read_text()
    wrapper_static = {
        'unused_claim_and_run_check': 'check(not os.path.lexists(claim) and not os.path.lexists(run),"previous attempt")' in exec_src,
        'durable_claim': 'v.p.durable(CLAIM,' in exec_src,
        'exact_12_ticks_range': 'for tick in range(133,145):' in exec_src,
        'requires_head_parent_prior_d': "check(git('branch','--show-current')==BRANCH and git('rev-parse','HEAD')==sys.argv[1]" in exec_src and
                                       "git('show','-s','--format=%P','HEAD')==D" in exec_src,
        'baseline_pinned': 'baseline_seconds=3394.208079789' in exec_src,
        'completed_status': "status='WAIT_POSTAUDIT'" in exec_src,
    }
    need(all(wrapper_static.values()), 'wrapper static checks')
    out['live_preservation'] = {
        'claim': {'present': True, 'head': claim['head'], 'work': claim['work']},
        'live_run_present': True, 'live_run_logs_match_archive': len(shared_live),
        'live_work_inventory_equals_archive': True,
        'live_work_counts': {'files': live_scan['counts']['files'],
                             'dirs': live_scan['counts']['dirs']},
        'source_tree_matches_pin': True,
        'source_tree_counts': src_scan['counts'],
        'source_tree_sha256': src_scan['tree_sha256'],
        'source_inventory_matches_source': True,
        'source_db_sha256': SRC_DB_SHA,
        'failure_and_145_markers_absent': True,
        'wrapper_one_shot_static': wrapper_static,
    }

    # ---------- cost accounting and independent manager recomputation ----------
    tg_ext = []
    tg_tick_elapsed = []
    tg_times = {t: parse_time(tg / f'logs/tick-{t}.time') for t in range(133, 145)}
    for t in range(133, 145):
        e = json.loads((tg / f'logs/tick-{t}.external.json').read_bytes())
        need(e['tick'] == t and e['exit_code'] == 0, 'tg external ' + str(t))
        tg_ext.append(e['end_wall_ns'] - e['start_wall_ns'])
        tz = json.loads(gzip.decompress((tg / 'delta' / f'tg-tick-{t}.json.gz').read_bytes()))
        tg_tick_elapsed.append(tz['elapsed_s'])
    need(sum(tg_ext) == BASELINE_NS and tg_ext[0] == 188460006106 and
         tg_ext[-1] == 384403411542, 'tg external sum')
    baseline_seconds = sum(tg_ext) / 1e9
    need(baseline_seconds == 3394.208079789, 'baseline seconds')
    v2_ns_total = sum(walls)
    need(v2_ns_total == 1007658916336, 'v2 ns sum')
    v2_seconds = v2_ns_total / 1e9
    need(v2_seconds == 1007.658916336, 'v2 seconds')
    speedup = BASELINE_NS / v2_ns_total
    drop = 100 * (1 - v2_ns_total / BASELINE_NS)
    faster = sum(tg_ext[k] > walls[k] for k in range(12))
    need(faster == 12, '12/12 faster')
    baseline_inner_full = sum(tg_tick_elapsed)
    need(round(baseline_inner_full, 3) == 3376.161, 'baseline inner rounded')
    v2_inner_full = sum(ticks_json[t]['elapsed_s'] for t in range(133, 145))
    tg_rss = max(tg_times[t]['rss'] for t in range(133, 145))
    v2_rss = max(times[t]['rss'] for t in range(133, 145))
    need(tg_rss == 150364 and v2_rss == 176924, 'rss peaks')
    rss_inc = 100 * (v2_rss - tg_rss) / tg_rss
    need(round(rss_inc, 2) == 17.66, 'rss increase percent')
    tg_user = round(sum(tg_times[t]['user'] for t in range(133, 145)), 2)
    tg_sys = round(sum(tg_times[t]['sys'] for t in range(133, 145)), 2)
    v2_user = round(sum(times[t]['user'] for t in range(133, 145)), 2)
    v2_sys = round(sum(times[t]['sys'] for t in range(133, 145)), 2)
    need((tg_user, tg_sys, v2_user, v2_sys) == (2177.26, 1225.49, 878.23, 135.32), 'time totals')

    # independent recomputation of manager comparison result
    totals = collections.defaultdict(collections.Counter)
    ticks_m = []
    for t in range(133, 145):
        z = ticks_json[t]
        wall = ext_logs[t]['wall_ns']
        tm = z['timings_before_cut']
        samples = tm['operations']
        lo = 17 * (t - 1) + 1
        hi = 17 * t
        exp = []
        for i in range(lo, hi + 1):
            exp += [('advance', i), ('confirmUnit', i), ('observe', i)]
            if i % 17 == 0:
                exp += [('packSegment', i), ('confirmArchive', i), ('reclaim', i)]
        if t == 144:
            exp += [('publish', None), ('finish', 0)]
        if t < 144:
            sl = ops[54 * (t - 133):54 * (t - 132)]
            need([(x['op'], x.get('i')) for x in sl] == exp, 'ops slice order ' + str(t))
        else:
            sl = ops[54 * (t - 133):54 * (t - 132)]
            need([(x['op'], x.get('i')) for x in sl] == exp[:54], 'ops slice order 144')
        need([(x['op'], x.get('i')) for x in samples] == exp, 'sample order ' + str(t))
        end = 0
        elapsed = collections.Counter()
        for x in samples:
            l = x['before']
            h = x['after']
            need(end <= l['wall_ns'] <= h['wall_ns'], 'sample overlap')
            end = h['wall_ns']
            d = totals[x['op']]
            d['calls'] += 1
            for k in ('driver_cpu_ns', 'wall_ns'):
                d[k] += h[k] - l[k]
            for k in ('rchar', 'wchar', 'read_bytes', 'write_bytes'):
                d[k] += h['proc_io'][k] - l['proc_io'][k]
            elapsed[x['op']] += h['wall_ns'] - l['wall_ns']
        recover = round(tm['run_recover_s'] * 1e9)
        rest = wall - recover - sum(elapsed.values())
        need(rest >= 0, 'non-overlap remainder negative')
        ticks_m.append({'tick': t, 'base_ns': tg_ext[t - 133], 'v2_ns': wall,
                        'recover_ns': recover, 'other_ns': rest,
                        'pair_ns': elapsed['confirmUnit'] + elapsed['observe'],
                        'leases': z['leases']})
    total = lambda k: sum(x[k] for x in ticks_m)
    b = total('base_ns')
    w = total('v2_ns')
    need(b == BASELINE_NS and w == 1007658916336, 'recompute totals')
    recomputed = {
        'subject': commits['execution_archive_commit'],
        'byte_equal': ['ledger.db', 'group-08.pack', 'operations.jsonl'],
        'paired_advances': 204,
        'recovered_from_pack': len(removed),
        'op_samples': {k: dict(v) for k, v in totals.items()},
        'ticks': ticks_m,
        'speedup': b / w,
        'wall_drop_percent': 100 * (1 - w / b),
        'faster_ticks': sum(x['base_ns'] > x['v2_ns'] for x in ticks_m),
        'confirm_observe_percent': 100 * total('pair_ns') / w,
        'recover_ns': total('recover_ns'),
        'other_ns': total('other_ns'),
        'pair_rchar': totals['confirmUnit']['rchar'] + totals['observe']['rchar'],
        'final': ticks_json[144]['final'],
    }
    need(recomputed['final'] == FINAL and recomputed == manager_result,
         'independent manager recompute mismatch')
    need(round(ticks_m[0]['pair_ns'] / 1e9, 2) == 46.92 and
         round(ticks_m[-1]['pair_ns'] / 1e9, 2) == 58.37, 'RESULT per-tick pair narrative')
    need(round(recomputed['recover_ns'] / 1e9, 3) == 84.977 and
         round(recomputed['other_ns'] / 1e9, 3) == 265.573 and
         round(recomputed['confirm_observe_percent'], 2) == 62.84 and
         round(recomputed['wall_drop_percent'], 2) == 70.31 and
         recomputed['pair_rchar'] == 93452262598 and
         round(recomputed['speedup'], 4) == 3.3684, 'RESULT narrative totals')
    out['cost_accounting'] = {
        'baseline_external_ns': BASELINE_NS,
        'baseline_external_seconds': baseline_seconds,
        'v2_external_ns': v2_ns_total,
        'v2_external_seconds': v2_seconds,
        'external_ratio': v2_ns_total / BASELINE_NS,
        'speedup': speedup,
        'wall_drop_percent': drop,
        'faster_ticks': faster,
        'baseline_inner_seconds_full': baseline_inner_full,
        'baseline_inner_reported_rounded': 3376.161,
        'v2_inner_seconds': v2_inner_full,
        'rss': {'baseline_max_rss_kib': tg_rss, 'v2_max_rss_kib': v2_rss,
                'increase_percent': rss_inc},
        'time': {'baseline_user_s': tg_user, 'baseline_sys_s': tg_sys,
                 'v2_user_s': v2_user, 'v2_sys_s': v2_sys},
        'manager_result_independent_equal': True,
        'manager_result_sha256': MANAGER_RESULT_SHA,
        'pair': {'first_tick_seconds': round(ticks_m[0]['pair_ns'] / 1e9, 2),
                 'last_tick_seconds': round(ticks_m[-1]['pair_ns'] / 1e9, 2),
                 'total_ns': total('pair_ns'),
                 'percent_of_v2': recomputed['confirm_observe_percent'],
                 'pair_rchar': recomputed['pair_rchar']},
        'recover_seconds': round(recomputed['recover_ns'] / 1e9, 3),
        'other_seconds': round(recomputed['other_ns'] / 1e9, 3),
        'leases': leases,
        'per_tick': ticks_m,
    }

    out['verdict'] = {
        'actual_once_204_run_and_manager_comparison_postaudit': 'READY',
    }
    out['boundaries'] = [
        'D independent post-audit only; no rerun of the 204-unit comparison, no advance, '
        'no new approval, no new authority transaction, no new reference, no 145 tick.',
        'Live site and durable one-shot claim preserved untouched; no marker removed; '
        'wrapper one-shot refusal remains in force.',
        'M5 remains sole formal authority; 9a bounded; 9b/10 and I1/I2 not passed; '
        'CI/deployment paused. Single paired run cannot identify batching causality; '
        'cost claims are limited to this paired run on d282-run.',
    ]
    return out


if __name__ == '__main__':
    if len(sys.argv) != 5:
        raise SystemExit('usage: audit_verify.py REPO SOURCE_WORK LIVE_RUN CLAIM')
    print(json.dumps(main(*sys.argv[1:5]), sort_keys=True, indent=2))
