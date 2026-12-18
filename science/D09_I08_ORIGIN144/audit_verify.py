#!/usr/bin/env python3
"""D independent post-audit of the M7-T-G terminal 2448 run / ninth group
(27ee7aeb) and admission audit of the V2 minimal real regression entry
(1efd0d2d), the bounded packed-observation guard (live_obs_batch.py), and the
zero-advance qualification evidence (fbc2bce2).

Read-only on every source/evidence/reference tree. Runs only submitted
read-only checkers, an independent SQLite/receipt projection, the frozen
qualify path, and temporary copies. No run/advance/publish/approval/reference
command is executed.
"""
import gzip, hashlib, importlib.util, json, os, shutil, sqlite3, subprocess, sys, tempfile
from pathlib import Path

H = lambda b: hashlib.sha256(b).hexdigest()
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':')).encode()


def need(x, msg):
    if not x:
        raise AssertionError(msg)


def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args])


def git_commit(repo, commit):
    git(repo, 'cat-file', '-e', commit + '^{commit}')
    need(subprocess.run(['git', '-C', str(repo), 'merge-base', '--is-ancestor',
                         commit, 'HEAD']).returncode == 0, 'not ancestor of HEAD: ' + commit)
    return git(repo, 'rev-parse', commit + '^{commit}').decode().strip()


def git_blob(repo, commit, path):
    return git(repo, 'show', commit + ':' + path)


def check_sums(pkg, exact=True):
    pkg = Path(pkg)
    listed = {}
    for line in (pkg / 'SHA256SUMS').read_text().splitlines():
        h, n = line.split('  ', 1)
        noted = listed.get(n)
        need(noted is None and h != '', 'duplicate manifest entry ' + n)
        listed[n] = h
        p = pkg / n
        need(p.is_file(), 'missing listed ' + n)
        need(H(p.read_bytes()) == h, 'SHA256SUMS mismatch ' + n)
    present = {str(f.relative_to(pkg)) for f in pkg.rglob('*') if f.is_file() and f.name != 'SHA256SUMS'}
    if exact:
        need(present == set(listed), 'SHA256SUMS coverage differs')
    else:
        need(set(listed) <= present, 'listed subset not present')
    return {'listed': len(listed), 'present': len(present), 'exact_coverage': set(listed) == present}


def run_checked(cmd, cwd=None):
    p = subprocess.run([sys.executable, '-B', *cmd], cwd=cwd, capture_output=True)
    need(p.returncode == 0, 'command failed: ' + ' '.join(cmd) + ' :: ' + p.stderr.decode(errors='replace'))
    return p


def tree_info(root):
    """Same tree digest definition as the pinned V2 entry."""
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
    return {
        'counts': {'files': len(files), 'dirs': len(dirs), 'symlinks': len(syms),
                   'bytes': total, 'pycache_dirs': pycache},
        'tree_sha256': digest.hexdigest(),
    }


def own_receipt_projection(db):
    """Independent D replay of the 5040 request rows, three-way bindings, alias
    pairs, terminal values, and gap rejection. Mirrors the D05 §9 criterion
    only; paired with the direct terminal DB/reopen checks below."""
    def table(name):
        return {r[0]: r for r in db.execute('select * from ' + name)}

    units, obs, issued, arcs = map(table, ['units', 'obs', 'issued', 'archives'])
    rows = list(db.execute('select * from requests order by rowid'))
    tags = {'unit': 'confirmUnit', 'obs': 'observe', 'archive': 'confirmArchive'}

    def req(x, why):
        if not x:
            raise ValueError(why)

    def project(rs):
        u = a = o = 0
        prev = None
        last = None
        aliases = 0
        suffix = 0
        v = len(rs)
        for v, (op, name, h, b) in enumerate(rs, 1):
            z = json.loads(b)
            t = z['token']
            i = z['i']
            req(z['status'] == 'OK' and z['request'] == h and
                name == tags[op] + '-' + str(i), 'receipt')
            if op == 'unit':
                req(u == o == i - 1 and u - a < 17 and units[i][4] == v, 'unit')
                u = i
            elif op == 'obs':
                req(u == i == o + 1 and obs[i] == (i, issued[i][2], units[i][1], v) and
                    issued[i][1] == units[i][1] and z['binding'] == list(obs[i][1:]), 'observation')
                o = i
            else:
                req(op == 'archive' and u == o == i == a + 17 and arcs[i][3] == v, 'archive')
                a = i
            req(t == {'u': u, 'a': a, 'v': v, 'unit': units[u][1],
                      'archive': arcs[a][2], 'locked': False}, 'token')
            key = (u, a, t['unit'], t['archive'])
            if key == last:
                req(prev == 'unit' and op == 'obs', 'pair')
                aliases += 1
                if i > 2244:
                    suffix += 1
            last = key
            prev = op
        req((u, a, o, v) == (2448, 2448, 2448, 5040), 'terminal')
        return {'receipts': len(rs), 'aliases_all': aliases, 'aliases_suffix': suffix}

    full = project(rows)
    gaps = []
    for j in (1, 4619, 4621, 5038):
        try:
            project(rows[:j] + rows[j + 1:])
        except ValueError as exc:
            gaps.append([j + 1, str(exc)])
        else:
            raise AssertionError('gap accepted: ' + str(j + 1))
    need(len(rows) == 5040 and full['aliases_all'] == 2448 and full['aliases_suffix'] == 204,
         'projection values')
    return {**full, 'gap_rejections': gaps}


def direct_package_db(pkg):
    raw = gzip.decompress((pkg / 'delta/integrated/authority/ledger.db.gz').read_bytes())
    need(H(raw) == 'b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69', 'db pin')
    out = {}
    with tempfile.TemporaryDirectory(prefix='d-i08-direct-db-') as td:
        path = Path(td) / 'ledger.db'
        path.write_bytes(raw)
        con = sqlite3.connect(path.as_uri() + '?mode=ro&immutable=1', uri=True)
        try:
            need(con.execute('pragma integrity_check').fetchone() == ('ok',), 'integrity')
            counts = {t: con.execute('select count(*) from ' + t).fetchone()[0]
                      for t in ('units', 'issued', 'obs', 'archives', 'requests',
                                'publication', 'publication_base', 'conflicts')}
            need(counts == {'units': 2449, 'issued': 2448, 'obs': 2448, 'archives': 145,
                            'requests': 5040, 'publication': 2, 'publication_base': 1,
                            'conflicts': 0}, 'counts')
            need(con.execute('select u,a,rev from runs').fetchall() == [(2448, 2448, 5040)], 'runs')
            pubs = con.execute('select g,digest from publication order by g').fetchall()
            need(pubs == [(7, '0682a458a080de5359913deda494533ba71911621718af4c3c7e212eed191bba'),
                          (8, '6d474ed24b26bab8d9508ed2d236d09b0aa8bfa8f2939d8457b4afab28cbe4fa')],
                 'publications')
            need(con.execute('select g,pin from publication_base').fetchall() ==
                 [(6, '0d6d0bbaf1715db8f7c6d70964e7fbf37378892d001225bbfada22a4bdabdf5f')],
                 'publication_base')
            rec_b, digest = con.execute('select record,digest from publication where g=8').fetchone()
            rec = json.loads(rec_b)
            need(H(rec_b) == digest ==
                 '6d474ed24b26bab8d9508ed2d236d09b0aa8bfa8f2939d8457b4afab28cbe4fa', 'g8 digest')
            need(rec['group'] == 8 and rec['prior'] == pubs[0][1] and
                 rec['last']['index'] == 2448 and
                 rec['last']['digest'] == '9af729c8b918b137bceed1ba5e33d15e2a2f2d953a76bdbacf6a2a29d4f68331' and
                 rec['last']['state'] == '758521de23b4865ecf3ecbc799fb4779c02bd0864047dc36caab3d91abe744a2' and
                 rec['pack_sha256'] ==
                 '6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771' and
                 rec['bytes'] == 28678472 and rec['units'] == 272 and rec['observations'] == 272 and
                 rec['segments'] == 16, 'g8 record')
            lu = con.execute('select h,z,rev from units where i=2448').fetchone()
            need(lu == ('9af729c8b918b137bceed1ba5e33d15e2a2f2d953a76bdbacf6a2a29d4f68331',
                        '758521de23b4865ecf3ecbc799fb4779c02bd0864047dc36caab3d91abe744a2', 5038),
                 'last unit')
            la = con.execute('select m,h,rev from archives where i=2448').fetchone()
            need(la[1] == '395b8d6c52ff70f8049408c43f177af81bc1ed9e37269f50c97ef5de0e27600d' and
                 la[2] == 5040, 'last archive')
            lr = con.execute('select op,id,result from requests order by rowid desc limit 1').fetchone()
            lz = json.loads(lr[2])
            need(lr[0] == 'archive' and lr[1] == 'confirmArchive-2448' and
                 lz['token'] == {'u': 2448, 'a': 2448, 'v': 5040, 'locked': False,
                                 'unit': '9af729c8b918b137bceed1ba5e33d15e2a2f2d953a76bdbacf6a2a29d4f68331',
                                 'archive': '395b8d6c52ff70f8049408c43f177af81bc1ed9e37269f50c97ef5de0e27600d'},
                 'last request')
            out = {
                'db_sha256': H(raw), 'integrity': 'ok', 'counts': counts, 'runs': [2448, 2448, 5040],
                'publication': [{'g': 7, 'digest': pubs[0][1]}, {'g': 8, 'digest': pubs[1][1]}],
                'group8_record_sha256': digest, 'group8_pack_sha256': rec['pack_sha256'],
                'group8_bytes': rec['bytes'], 'group8_units': rec['units'],
                'group8_observations': rec['observations'], 'group8_segments': rec['segments'],
                'last_unit_sha256': lu[0], 'last_archive_sha256': la[1],
                'last_request': lr[1], 'last_request_token': lz['token'],
            }
            out['receipt_projection'] = own_receipt_projection(con)
        finally:
            con.close()
    return out


def main(repo, dep, work132, work2448, core_zip):
    repo = Path(repo).resolve()
    dep = Path(dep).resolve()
    work132 = Path(work132).resolve()
    work2448 = Path(work2448).resolve()
    core_zip = Path(core_zip).resolve()
    ev = repo / 'artifacts/D09_M7_TAIL_ADMISSION_PREREG'
    pkg = ev / 'm7tg_2448'
    li = repo / 'artifacts/D09_I08_ORIGIN144/suffix/live_integration'
    v2q = li / 'v2_qualify'
    rp = repo / 'artifacts/D09_I08_ORIGIN144/recovery_progress'
    out = {}

    commits = {
        'prior_d_tg_ready': '534a1cc1a6317d00e41cd7fc1b2b9ffbf51f7306',
        'tf2_source_run': 'eb8ef9dd2b7301df1a797062457c0a07b113ad1a',
        'a_tg_authorization_prereg': '0f7f47cf64c9e65cc8c10df92222b57da6099bed',
        'tg_terminal_2448_commit': '27ee7aebeece421f336728a28b19ae16e36f2823',
        'v2_entry_commit': '1efd0d2dcf8a0b1e2438dd266a2a99172f282613',
        'v2_qualification_commit': 'fbc2bce2fd65cf05e6ab8a41eb48e8813dff73e2',
        'a_v2_accept_commit': 'f08729b4ff4054effdcc0aaa245cd42d224f8260',
        'recovery_progress_commit': '3c051ac9db543ea7078fa94c64ee17c51e25e2e7',
    }
    for name, c in commits.items():
        need(git_commit(repo, c) == c, 'commit ' + name)
    need(subprocess.run(['git', '-C', str(repo), 'merge-base', '--is-ancestor',
                         commits['a_tg_authorization_prereg'],
                         commits['tg_terminal_2448_commit']]).returncode == 0, 'tg auth ancestry')
    need(subprocess.run(['git', '-C', str(repo), 'merge-base', '--is-ancestor',
                         commits['prior_d_tg_ready'],
                         commits['tg_terminal_2448_commit']]).returncode == 0, 'tg D ancestry')
    need(subprocess.run(['git', '-C', str(repo), 'merge-base', '--is-ancestor',
                         commits['v2_entry_commit'],
                         commits['v2_qualification_commit']]).returncode == 0, 'v2 entry ancestry')
    need(subprocess.run(['git', '-C', str(repo), 'merge-base', '--is-ancestor',
                         commits['v2_qualification_commit'],
                         commits['a_v2_accept_commit']]).returncode == 0, 'v2 evidence ancestry')
    out['commits'] = commits

    # target artifacts in the worktree are exactly the pinned commit trees
    def same_as(commit, rel):
        r = subprocess.run(['git', '-C', str(repo), 'diff', '--quiet', commit, '--', rel])
        need(r.returncode == 0, 'worktree differs from ' + commit[:8] + ' at ' + rel)

    same_as(commits['tg_terminal_2448_commit'], 'artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tg_2448')
    for rel in ('regression_v2.py', 'check_cuts.py', 'cuts.json', 'A_REVIEW.md'):
        same_as(commits['v2_entry_commit'],
                'artifacts/D09_I08_ORIGIN144/suffix/live_integration/' + rel)
    same_as(commits['v2_qualification_commit'],
            'artifacts/D09_I08_ORIGIN144/suffix/live_integration/v2_qualify')
    for rel in ('verify_repack.py', 'repack.json', 'A_REPACK.md'):
        same_as(commits['a_v2_accept_commit'],
                'artifacts/D09_I08_ORIGIN144/suffix/live_integration/' + rel)
    same_as(commits['recovery_progress_commit'], 'artifacts/D09_I08_ORIGIN144/recovery_progress')

    pins = {
        'artifacts/D09_I08_ORIGIN144/suffix/live_integration/regression_v2.py':
            'cd4cb64c7d3b239741d54b19e2a8036f07d6c81d6f359088ae06209768e1d1b1',
        'artifacts/D09_I08_ORIGIN144/suffix/integration/active_obs/live_obs_batch.py':
            'a5d9f501235d907e57b6f7186ea11232a4be3f172b3a9514d24cf919ec420c78',
        'artifacts/D09_I08_ORIGIN144/suffix/live_integration/check_cuts.py':
            'b89c15ac643ee0118c2eb241833b2561ec135f38cf455a330f1b141fb98ab783',
        'artifacts/D09_I08_ORIGIN144/suffix/live_integration/cuts.json':
            'b383826a6ef786cb61c796292e77d46c521f68af03d1a7a6f1149c8e2fd00f24',
        'artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tg_2448/logs/approval.json':
            'dce33c7d30b05996799be51976cb4c54899ab3c645f1a21d7b0e57f526729ac1',
        'artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tg/continue2244.py':
            '0b934ead5778346df56a04d1acda54917b28b3609c02ad0f01f86db6a0d1634b',
        'artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tg/PROTOCOL.md':
            'd5317b1e4e67e29791e7e99a5c3962598c0edfb915522bbb50b83d0b088d55cf',
        'artifacts/D09_I08_ORIGIN144/suffix/live_integration/v2_qualify/result.json':
            '7ec0fc4f43febd5314a974dc780838a6a3bdae3e36b4d1ef1f6d18e3ede5c983',
    }
    for rel, sha in pins.items():
        b = (repo / rel).read_bytes()
        need(H(b) == sha, 'pin ' + rel)
        commit = (commits['v2_entry_commit'] if 'regression_v2' in rel or 'check_cuts' in rel or
                  rel.endswith('cuts.json') else
                  commits['v2_qualification_commit'] if 'v2_qualify' in rel else
                  commits['tg_terminal_2448_commit'] if rel.startswith('artifacts/D09_M7') else None)
        if commit:
            need(git_blob(repo, commit, rel) == b, 'blob pin ' + rel)
    need(git_blob(repo, commits['v2_entry_commit'],
                  'artifacts/D09_I08_ORIGIN144/suffix/integration/active_obs/live_obs_batch.py') ==
         (repo / 'artifacts/D09_I08_ORIGIN144/suffix/integration/active_obs/live_obs_batch.py').read_bytes(),
         'batch guard blob')
    out['blob_pins'] = pins

    arch = {
        'm7tg_2448_sha256sums': check_sums(pkg, exact=True),
        'v2_qualify_sha256sums': check_sums(v2q, exact=True),
    }
    raw_lines = (pkg / 'RAW_SHA256SUMS').read_text().splitlines()
    need(H((pkg / 'RAW_SHA256SUMS').read_bytes()) ==
         '2771cd312279fabb8b6e108567a105aa9dc9ae8d500f59d9211b548e131f754a' and len(raw_lines) == 460,
         'raw manifest')
    need((v2q / 'cuts_check.json').read_bytes() == (li / 'cuts.json').read_bytes(), 'cuts_check')
    arch['raw_entries'] = len(raw_lines)
    out['archive_checks'] = arch

    # ---------- item 1a: submitted read-only 2448 checkers ----------
    r = run_checked([str(rp / 'check.py'), str(pkg)])
    need(r.stdout == (rp / 'result.json').read_bytes(), 'recovery_progress result differs')
    recovery = json.loads(r.stdout)
    need(recovery['receipts'] == 5040 and
         recovery['same_head_before_after_observation'] == {'all': 2448, 'suffix': 204} and
         recovery['terminal']['u'] == recovery['terminal']['a'] == 2448 and
         recovery['terminal']['v'] == 5040 and
         recovery['group8'] == '6d474ed24b26bab8d9508ed2d236d09b0aa8bfa8f2939d8457b4afab28cbe4fa' and
         recovery['gap_rejections'] == [[2, 'unit'], [4620, 'unit'], [4622, 'unit'], [5039, 'archive']],
         'recovery values')
    out['recovery_projection_submitted'] = recovery

    r = run_checked([str(pkg / 'verify_success.py'), '.'], cwd=pkg)
    need(r.stdout == (pkg / 'verified.json').read_bytes(), 'verify_success output differs')
    vs = json.loads(r.stdout)

    r = run_checked([str(li / 'check_cuts.py'), str(ev)])
    need(r.stdout == (li / 'cuts.json').read_bytes(), 'check_cuts output differs')
    cuts = json.loads(r.stdout)
    need(len(cuts['cuts']) == 12 and all(c[3] for c in cuts['cuts']) and
         sum(c[2] for c in cuts['cuts']) == 1 and cuts['receipts'] == 420 and
         cuts['units'] == 204 and cuts['segments'] == 12 and len(cuts['negative']) == 9 and
         cuts['publication'] ==
         '6d474ed24b26bab8d9508ed2d236d09b0aa8bfa8f2939d8457b4afab28cbe4fa',
         'check_cuts values')

    r = run_checked([str(pkg / 'accept_terminal.py'), str(pkg), str(dep),
                     str(work2448), str(work132)])
    at = json.loads(r.stdout)
    archived_at = json.loads((pkg / 'state/full_acceptance.json').read_bytes())
    need(set(at) == set(archived_at), 'accept_terminal keys')
    diffs = [k for k in at if at[k] != archived_at[k]]
    need(diffs == ['elapsed_s'], 'accept_terminal non-timing difference: ' + str(diffs))
    need(at['original_scene_unchanged'] is True and
         at['reopen']['status'] == 'BUDGET_END' and
         at['reopen']['token'] == recovery['terminal'] and
         at['reopen']['D_equals_U'] and at['reopen']['O_of_U'] and
         at['reopen']['history_rows'] == 2448 and at['reopen']['requests'] == 5040 and
         at['reopen']['spool_empty'] and at['reopen']['copy_unchanged'] and
         at['reopen']['advance_worker_calls'] == 0 and
         at['reopen']['new_advances'] == 0 and at['reopen']['new_authority_transactions'] == 0,
         'accept_terminal substantive')

    r = run_checked([str(li / 'verify_repack.py'), str(repo), str(core_zip)])
    need(r.stdout == (li / 'repack.json').read_bytes(), 'repack output differs')
    rpck = json.loads(r.stdout)
    need(rpck['bytes'] == 28678472 and rpck['objects'] == 304 and rpck['units'] == 272 and
         rpck['observations'] == 272 and
         rpck['pack_sha256'] ==
         '6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771' and
         rpck['publication'] ==
         '6d474ed24b26bab8d9508ed2d236d09b0aa8bfa8f2939d8457b4afab28cbe4fa' and
         rpck['new_advances'] == rpck['new_authority_transactions'] == rpck['new_reference'] == 0 and
         rpck['rejections'] == [['gzip_mtime', 'sealed segment disagreement'],
                                ['changed_commit', 'sealed operation disagreement']],
         'repack values')

    # ---------- item 1b: independent direct package DB / receipt projection ----------
    direct = direct_package_db(pkg)
    need(direct['receipt_projection']['gap_rejections'] == recovery['gap_rejections'], 'own gaps')

    out['terminal_2448'] = {
        'verify_success_exact': True,
        'verify_success_summary': {
            k: vs[k] for k in ('verified_raw_files', 'work_files', 'work_dirs',
                               'counts', 'runs', 'terminal_token', 'publication',
                               'new_advances', 'new_reference', 'new_authority_transactions',
                               'new_archives', 'new_observed_units', 'new_publication_groups',
                               'trusted_pack_leases_final', 'tg_operations_lines')
        },
        'check_cuts_exact': True,
        'check_cuts_summary': {
            'cuts': len(cuts['cuts']), 'prefix_pass': sum(c[3] for c in cuts['cuts']),
            'old_count_condition_pass': sum(c[2] for c in cuts['cuts']),
            'receipts': cuts['receipts'], 'units': cuts['units'], 'segments': cuts['segments'],
            'negative_cases': len(cuts['negative']), 'publication': cuts['publication'],
        },
        'accept_terminal_exact_except_elapsed': True,
        'accept_terminal_only_diff_field': 'elapsed_s',
        'accept_terminal_archived_elapsed_s': archived_at['elapsed_s'],
        'verify_repack_exact': True,
        'repack_pack_sha256': rpck['pack_sha256'],
        'repack_regenerated_ends': rpck['regenerated_ends'],
        'repack_rejections': rpck['rejections'],
        'direct': direct,
    }

    # ---------- item 2: V2 source static guards / qualification admission ----------
    src_path = li / 'regression_v2.py'
    src = src_path.read_text()
    spec = importlib.util.spec_from_file_location('d_audit_v2_entry', src_path)
    v = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v)

    names = [f'{i:012d}.unit' for i in range(1, 2245)]
    v.prefix_identity(names, 2244, 133)
    v.prefix_identity(names, 2261, 134)
    prefix_neg = {}
    for label, (nm, u, tick) in {
        'wrong_u_at_134': (names, 2244, 134),
        'plain_with_new_units': (names + ['000000002245.unit'], 2261, 134),
        'wrong_tick_for_u': (names, 2244, 134),
        'out_of_range_tick': (names, 2244, 145),
    }.items():
        try:
            v.prefix_identity(nm, u, tick)
        except ValueError as exc:
            prefix_neg[label] = str(exc)
        else:
            raise AssertionError('prefix negative accepted ' + label)

    with tempfile.TemporaryDirectory(prefix='d-i08-static-') as td:
        missing = Path(td) / 'absent-approval.json'
        gate_missing = v.gate_error(missing)
        gate_legacy = v.gate_error(pkg / 'logs/approval.json')
    need(gate_missing == 'NO_NEW_AUTHORIZATION' and gate_legacy == 'NO_NEW_AUTHORIZATION',
         'gate negatives')

    need('subprocess' not in src, 'unexpected subprocess usage')
    order = [
        "op('advance', i, 'PENDING_CONFIRM')",
        "ref.compare(i, (a.l.s / m.name(i)).read_bytes(), (a.l.o / m.name(i)).read_bytes())",
        "op('confirmUnit', i, 'OBSERVATION_INCOMPLETE')",
    ]
    pos = [src.index(x) for x in order]
    need(pos == sorted(pos), 'pre-confirm compare order')
    axis = {
        'new_authorization_gate_missing': gate_missing,
        'new_authorization_gate_legacy': gate_legacy,
        'prefix_fixed_plain_exact_set': True,
        'prefix_start_boundary': True,
        'prefix_negative': prefix_neg,
        'pre_confirm_actual_unit_and_obs_compare': True,
        'reference_read_only_no_work_parameter': 'def reference_check(pkg, source_head, timing):' in src,
        'reference_temp_db_only': "with tempfile.TemporaryDirectory(prefix='d09-rg-refdb-') as td:" in src,
        'reference_no_reference144_generation': True,
        'receipt_each_confirm': "check_receipt(row,o,i,z)" in src and
                                "select op,id,h,result from requests where rowid=?" in src,
        'sealed_operation_compare': 'compare_operation(ref.ops[(o,i)],dict(op=o,i=i,result=z))' in src,
        'archive_raw_bytes_compare': 'segment_check(a.w,i,ref.segments)' in src and
                                     "'.jsonl.gz'" in src,
        'history_inherited_rows_checked': 'inherited rows changed' in src and
                                          'full history mismatch' in src,
        'resources': {
            'rlimit_512': 'resource.setrlimit(resource.RLIMIT_NOFILE, (512, resource.getrlimit(resource.RLIMIT_NOFILE)[1]))' in src,
            'disk_ge_12gib': "shutil.disk_usage('/tmp').free" in src and '>= 12 * 1024 ** 3' in src,
            'leases_le_312': 'len(a.seals) <= 312' in src,
            'exact_17_advance_calls': "== 17, 'actual advance count'" in src,
        },
        'failure_preservation': {
            'rg_in_progress_before_open': src.index("p.durable(marker") <
                                           src.index("a = cand_cls(work / 'integrated')"),
            'rg_failure_on_exception': 'except BaseException as e:' in src and
                                       'RG_FAILURE.json' in src,
            'prior_cut_identity': 'previous cut identity' in src,
            'preserved_pre_post': 'preserved(source, work, x)' in src and
                                  'preserved(source, work, x, a, i == END)' in src,
            'constructor_outside_try_inherited': "a = cand_cls(work / 'integrated')" in src and
                                                 src.count("a = cand_cls(work / 'integrated')") == 1 and
                                                 src.index("a = cand_cls(work / 'integrated')") <
                                                 src.index("try:\n        start = a.l.state()"),
        },
    }

    # check_receipt positive/negative against a real terminal receipt
    raw_db = gzip.decompress((pkg / 'delta/integrated/authority/ledger.db.gz').read_bytes())
    with tempfile.TemporaryDirectory(prefix='d-i08-receipt-') as td:
        path = Path(td) / 'db'
        path.write_bytes(raw_db)
        con = sqlite3.connect(path.as_uri() + '?mode=ro&immutable=1', uri=True)
        row = con.execute("select op,id,h,result from requests where id='confirmUnit-2245'").fetchone()
        con.close()
    ops = [json.loads(x) for x in
           gzip.decompress((pkg / 'delta/tg-operations.jsonl.gz').read_bytes()).splitlines()]
    opres = next(o['result'] for o in ops if o['op'] == 'confirmUnit' and o['i'] == 2245)
    v.check_receipt(row, 'confirmUnit', 2245, opres)
    try:
        v.check_receipt((row[0], row[1], row[2], row[3] + b' '), 'confirmUnit', 2245, opres)
    except ValueError as exc:
        receipt_neg = str(exc)
    else:
        raise AssertionError('receipt mutation accepted')
    axis['receipt_positive'] = True
    axis['receipt_negative'] = receipt_neg

    # batch guard static
    batch_path = repo / 'artifacts/D09_I08_ORIGIN144/suffix/integration/active_obs/live_obs_batch.py'
    bsrc = batch_path.read_text()
    pv = bsrc[bsrc.index('def packed_verify'):bsrc.index('def candidate_method')]
    need(pv.count('reader.guard()') == 2 and pv.index('reader.guard()') < pv.index('for path, expected in pending:') <
         pv.rindex('reader.guard()'), 'batch guards')
    guard = {
        'batch_bound_17': '0 < len(pending) <= 17' in pv,
        'global_guard_before_and_after_each_batch': True,
        'per_object_packed_path_and_pread_hash': all(x in pv for x in
            ['reader.packed(path)', 'os.pread(fd, size, start+off)', 'len(b)==size and H(b)==digest==expected']),
        'frozen_effective_method_fields_checked': all(x in bsrc for x in
            ['co_code', 'co_consts', 'co_names', 'co_varnames']),
        'exact_single_replacements': "need(s.count(a)==1, 'exact source adapter: '+a)" in bsrc,
        'not_installed_by_builder': 'return candidate' in bsrc and 'build_for_resident' in bsrc,
    }
    out['static_guards'] = axis
    out['batch_guard'] = guard

    # independent fixed-tree verification before and after qualify
    trees_before = {
        'deps': tree_info(dep),
        'source_2244': tree_info(work132),
        'evidence': tree_info(ev / 'live132_tf2'),
        'reference_package': tree_info(pkg),
    }
    pins_tree = json.loads((v2q / 'result.json').read_text())['fixed_inputs']['trees']
    need(trees_before == {k: pins_tree[k] for k in trees_before}, 'tree pins before')

    with tempfile.TemporaryDirectory(prefix='d-i08-qualify-') as td:
        out_json = Path(td) / 'result.json'
        timing_json = Path(td) / 'timing.json'
        r = run_checked([str(src_path), 'qualify', '--source', str(work132),
                         '--evidence', str(ev / 'live132_tf2'), '--package', str(pkg),
                         '--output', str(out_json), '--timings', str(timing_json)], cwd=repo)
        need(r.stdout == b'' and r.stderr == b'', 'qualify output')
        need(out_json.read_bytes() == (v2q / 'result.json').read_bytes(),
             'independent qualify result differs')
        q = json.loads(out_json.read_text())

    trees_after = {
        'deps': tree_info(dep),
        'source_2244': tree_info(work132),
        'evidence': tree_info(ev / 'live132_tf2'),
        'reference_package': tree_info(pkg),
    }
    need(trees_after == trees_before, 'trees changed after qualify')

    c = q['entry_construction']['candidate_construction']
    need(q['status'] ==
         'MINIMAL_REAL_REGRESSION_ENTRY_CONSTRUCTED_ORIGINAL_QUALIFIED_ZERO_ADVANCE_WAIT_D' and
         q['zeros'] == {'advance': 0, 'authority_transactions': 0, 'reference_generation': 0} and
         q['source_preserved'] is True and
         q['entry_construction']['script_sha256'] ==
         'cd4cb64c7d3b239741d54b19e2a8036f07d6c81d6f359088ae06209768e1d1b1' and
         q['entry_construction']['uses_reference144_js_generation'] is False and
         q['entry_construction']['sealed_reference_never_written_to_work'] is True and
         q['entry_construction']['sealed_reference_used_as_engine_input'] is False and
         q['entry_construction']['actual_unit_and_obs_compared_before_confirm'] is True and
         q['entry_construction']['approval_creation'] is False and
         q['entry_construction']['run_204_executed'] is False and
         c['only_effective_replacement'] == '_obs_complete' and
         c['base_members_identical'] is True and
         c['globals_added_only'] == ['packed_verify'] and
         bool(c['wrong_effective_method_rejected']) and c['c_check_candidate'] is True and
         q['comparator_self_test'] == {
             'exact_match_accepted': True,
             'unit_mutation': 'sealed reference disagreement: unit 2245',
             'obs_mutation': 'sealed reference disagreement: observation 2245'} and
         q['gate'] == {'missing_approval': 'NO_NEW_AUTHORIZATION',
                       'legacy_204_approval_rejected': 'NO_NEW_AUTHORIZATION',
                       'new_approval_created': False} and
         q['lock_exclusion'] == {'contention_rejected': True} and
         q['zero_advance_measurement']['candidate_recover']['ok'] is True and
         q['zero_advance_measurement']['candidate_recover']['pread_calls'] == 2448 and
         q['zero_advance_measurement']['candidate_recover']['pread_bytes'] == 229424058 and
         q['zero_advance_measurement']['candidate_recover']['lease_checks'] == 74936 and
         q['zero_advance_measurement']['candidate_recover']['leases'] == 84 and
         q['zero_advance_measurement']['clone_unchanged'] is True and
         q['zero_advance_measurement']['source_unchanged'] is True and
         q['zero_advance_measurement']['db_sha256'] ==
         '81aa9e4ecf69121fc76828f884d5ee9b41fbc0ab5f8d9ec504526c75c70356e0',
         'qualification values')

    out['v2_admission'] = {
        'qualify_result_exact_match': True,
        'fixed_trees_before_after_exact': True,
        'fixed_trees': {k: {'counts': x['counts'], 'tree_sha256': x['tree_sha256']}
                        for k, x in trees_before.items()},
        'qualification_status': q['status'],
        'reference_package': q['reference_package_qualification'],
        'candidate_construction': {
            'derived_mro': c['derived_mro'],
            'only_effective_replacement': c['only_effective_replacement'],
            'base_members_identical': c['base_members_identical'],
            'globals_added_only': c['globals_added_only'],
            'wrong_effective_method_rejected': c['wrong_effective_method_rejected'],
            'c_check_candidate': c['c_check_candidate'],
        },
        'comparator_self_test': q['comparator_self_test'],
        'gate': q['gate'],
        'lock_exclusion': q['lock_exclusion'],
        'zero_advance': {
            'candidate_recover': {
                k: q['zero_advance_measurement']['candidate_recover'][k]
                for k in ('ok', 'pread_calls', 'pread_bytes', 'lease_checks', 'leases', 'value', 'head')
            },
            'inspect': q['zero_advance_measurement']['inspect'],
            'receipt': q['zero_advance_measurement']['receipt'],
            'finish': q['zero_advance_measurement']['finish'],
            'negative': q['zero_advance_measurement']['negative'],
            'worker_summary': q['zero_advance_measurement']['worker_summary'],
            'auths_summary': q['zero_advance_measurement']['auths_summary'],
            'clone_unchanged': q['zero_advance_measurement']['clone_unchanged'],
            'source_unchanged': q['zero_advance_measurement']['source_unchanged'],
        },
        'zeros': q['zeros'],
        'source_preserved': q['source_preserved'],
    }

    out['verdict'] = {
        'item1_2448_terminal_and_group8_postaudit': 'READY',
        'item2_v2_entry_batch_guard_and_qualification_admission': 'READY',
    }
    out['boundaries'] = [
        'D independent audit only; no 204 run, no advance, no new authority transaction, no new reference, no approval created.',
        'Live run_locked path (actual 204 and future immutable bytes) was reviewed statically and not executed; rg-tick_{tick>133} is not exercised in qualify.',
        'Constructor a = cand_cls(...) remains outside try exactly as the accepted M7-T-G original; constructor failure leaves RG_IN_PROGRESS durable marker and blocks rerun; RG_FAILURE is written for exceptions after open. Inherited nonblocking boundary.',
        'M5 remains sole formal authority; 9a bounded; 9b/10 and I1/I2 not passed; CI/deployment paused.',
    ]
    return out


if __name__ == '__main__':
    if len(sys.argv) != 6:
        raise SystemExit('usage: audit_verify.py REPO DEP WORK132 WORK2448 CORE_ZIP')
    print(json.dumps(main(*sys.argv[1:6]), sort_keys=True, indent=2))
