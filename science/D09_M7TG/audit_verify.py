#!/usr/bin/env python3
"""D independent post-audit of successful M7-T-F2 (eb8ef9dd) and admission audit
of exact M7-T-G candidate + actual read-only 2244 qualification. Read-only with
respect to all source/evidence trees; executes only bounded local verification,
an isolated read-only reopen, and the candidate's read-only qualify path.
No advance/publish/reference command is executed.
"""
import gzip, hashlib, json, os, re, resource, shutil, sqlite3, subprocess, sys, tempfile
from pathlib import Path

H = lambda b: hashlib.sha256(b).hexdigest()
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':')).encode()

def need(x, msg):
    if not x:
        raise AssertionError(msg)

def inv(p):
    return {str(f.relative_to(p)): H(f.read_bytes()) for f in p.rglob('*') if f.is_file()}

def dirs(p):
    return sorted(str(f.relative_to(p)) for f in p.rglob('*') if f.is_dir())

def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args])

def git_commit(repo, commit):
    git(repo, 'cat-file', '-e', commit + '^{commit}')
    need(subprocess.run(['git', '-C', str(repo), 'merge-base', '--is-ancestor', commit, 'HEAD']).returncode == 0,
         'commit not ancestor: ' + commit)
    return git(repo, 'rev-parse', commit + '^{commit}').decode().strip()

def git_blob(repo, commit, path):
    return git(repo, 'show', commit + ':' + path)

def check_sums(pkg, exact=True):
    listed = {}
    for line in (pkg / 'SHA256SUMS').read_text().splitlines():
        h, n = line.split('  ', 1)
        listed[n] = h
    for n, h in listed.items():
        p = pkg / n
        need(p.is_file(), 'missing listed ' + n)
        need(H(p.read_bytes()) == h, 'SHA256SUMS mismatch ' + n)
    files = {str(f.relative_to(pkg)): H(f.read_bytes())
             for f in pkg.rglob('*') if f.is_file() and f.name != 'SHA256SUMS'}
    for n, h in files.items():
        need(n in listed or not exact, 'unlisted file ' + n)
        if n in listed:
            need(listed[n] == h, 'listed hash mismatch ' + n)
    return {'listed': len(listed), 'present': len(files), 'exact_coverage': set(listed) == set(files)}

def read_raw(pkg):
    out = {}
    for line in (pkg / 'RAW_SHA256SUMS').read_text().splitlines():
        d, n = line.split('  ', 1)
        b = gzip.decompress((pkg / 'delta' / (n + '.gz')).read_bytes())
        need(H(b) == d, 'raw digest ' + n)
        out[n] = b
    return out

def main(repo, ev, dep, work=None):
    ev = Path(ev).resolve(); dep = Path(dep).resolve()
    repo = Path(repo).resolve()
    work = Path(work).resolve() if work else None
    out = {}

    # ---- commit identity / exact blobs ----
    commits = {
        'failed_attempt': '03ba1cb700823a6fe83dfa09ba3cf2a2e97fc119',
        'candidate_commit': '237c9ef36e1978da1ef29a8d5bc1b625b1f823bc',
        'd_ready_tf2': 'a0fcf339875d1254f4e3312c570c0d7e8c909ab5',
        'a_correction': '8eb345e25706d78828e3e08f83faa823434befc0',
        'successful_run': 'eb8ef9dd2b7301df1a797062457c0a07b113ad1a',
        'a_prereg': '0f7f47cf64c9e65cc8c10df92222b57da6099bed',
        'qualify_evidence': 'fdb736402ec7d102848e8371c48032b1e7ffca29',
    }
    for k, c in commits.items():
        need(git_commit(repo, c) == c, 'commit ' + k)
    out['commits'] = commits

    tf2 = ev / 'live132_tf2'; stopped = ev / 'live132_stopped'
    m7tg = ev / 'm7tg'; qual = ev / 'm7tg_qualify'
    need(not work or (work.is_dir() and not work.is_symlink()), 'work path')

    # ---- exact candidate/source file bindings ----
    cand_repo = m7tg / 'continue2244.py'; proto_repo = m7tg / 'PROTOCOL.md'
    cand_dep = dep / 'm7tg' / 'continue2244.py'; proto_dep = dep / 'm7tg' / 'PROTOCOL.md'
    need(H(cand_repo.read_bytes()) == '0b934ead5778346df56a04d1acda54917b28b3609c02ad0f01f86db6a0d1634b', 'candidate sha')
    need(H(proto_repo.read_bytes()) == 'd5317b1e4e67e29791e7e99a5c3962598c0edfb915522bbb50b83d0b088d55cf', 'protocol sha')
    need(cand_repo.read_bytes() == cand_dep.read_bytes(), 'dep candidate differs')
    need(proto_repo.read_bytes() == proto_dep.read_bytes(), 'dep protocol differs')
    for rel in ['continue2244.py', 'PROTOCOL.md', 'authorization_parameters.json', 'plan.json',
                'qualification.json', 'archive_recheck.json', 'verify_prereg.py', 'AUTHORIZATION.md']:
        need(git_blob(repo, commits['a_prereg'], 'artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tg/' + rel) ==
             (m7tg / rel).read_bytes(), 'a_prereg blob ' + rel)
    for rel in ['README.md', 'RESULT.md', 'verify_qualify.py', 'run_qualify.py', 'verified.json', 'result.json']:
        need(git_blob(repo, commits['qualify_evidence'], 'artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tg_qualify/' + rel) ==
             (qual / rel).read_bytes(), 'qual evidence blob ' + rel)
    for rel, h in [('slice132.py', 'f7b55af712d9a6299cc4132bf71da7ec8e100b42ef038b2e4ece4050b5b8ddf6'),
                   ('PROTOCOL.md', '6a0ad939ea067e25f3fd75fbd23f1f87139b45d77d4b2f6a4aeef2501c7df465')]:
        b = git_blob(repo, commits['candidate_commit'], 'artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tf2/' + rel)
        need(H(b) == h and b == (ev / 'm7tf2' / rel).read_bytes(), 'tf2 candidate blob ' + rel)
    need(git_blob(repo, commits['d_ready_tf2'], 'science/D09_M7TF2/AUDIT.md') ==
         (repo / 'science/D09_M7TF2/AUDIT.md').read_bytes(), 'D tf2 audit blob')

    # ---- successful run archive (live132_tf2) ----
    tf2_sums = check_sums(tf2)
    p = subprocess.run([sys.executable, '-B', 'verify_success.py', '.'], cwd=tf2, capture_output=True)
    need(p.returncode == 0 and p.stderr == b'', 'verify_success failed')
    need(p.stdout == (tf2 / 'verified.json').read_bytes(), 'verify_success output differs')
    vs = json.loads(p.stdout)
    raw = read_raw(tf2)
    expected_raw = {
        'TF_ORIGIN.json', 'TF_OPERATIONS.jsonl',
        *[f'TF_CUT-{k}.json' for k in range(6)],
        'integrated/authority/ledger.db',
        *[f'integrated/writer/obs/{i:012d}.unit' for i in range(2241, 2245)],
        'integrated/writer/segments/000000002228-000000002244.json',
        'integrated/writer/segments/000000002228-000000002244.jsonl.gz',
    }
    need(set(raw) == expected_raw and len(raw) == 15, 'tf2 raw set')
    approval_bytes = (tf2 / 'logs/approval.json').read_bytes()
    approval_sha = H(approval_bytes)
    need(approval_sha == 'b19914e4ef63664b6e51a8c3ae1b41ad13e0c4bedbd91827ca10f3250c2d77f8', 'approval sha')
    a = json.loads(approval_bytes)
    expected_approval = {
        'decision': 'A_STABLE_HOST_SLICE132_AFTER_D_READY',
        'authorized_host': 'd282-run',
        'failed_attempt_commit': commits['failed_attempt'],
        'frozen_commit': commits['candidate_commit'],
        'stopped_d_commit': commits['d_ready_tf2'],
        'd_review_commit': commits['d_ready_tf2'],
        'a_authorization_commit': commits['a_correction'],
        'source_commit': 'a2c4bfee45dc1bd3b6c4b22db1676474eb4cb943',
        'start_db_sha256': 'eac170968250cd1f63e721b80dc5235000493d26e00441e94e673ebfe216dd53',
        'inventory_sha256': '0e9538808be0239ab5db150d944aa39162cb343cea3b1e973da3fda4288dbf4d',
        'reference_sha256': '6ed7b9bd2c6079bac85e0bedbf816951b1a81171b6d064a15879e1d7139bedde',
        'root': 'a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636',
        'prior': '0682a458a080de5359913deda494533ba71911621718af4c3c7e212eed191bba',
        'range': [2241, 2244], 'slices': [0, 1, 2, 3, 4, 5],
        'expected_initial': [2240, 2227, 4610], 'expected_final': [2244, 2244, 4620],
        'max_new_advances': 4, 'max_new_authority_transactions': 10,
    }
    for k, v in expected_approval.items():
        need(a.get(k) == v, 'approval field ' + k)
    need(a['sha256'] == {
        'slice132.py': 'f7b55af712d9a6299cc4132bf71da7ec8e100b42ef038b2e4ece4050b5b8ddf6',
        'PROTOCOL.md': '6a0ad939ea067e25f3fd75fbd23f1f87139b45d77d4b2f6a4aeef2501c7df465',
        'closure.py': 'c8893a78a6044180bfe99d5807dee1a8743cc501aa6d0f6fdaebf5588ec7f9cd',
        'resume.py': '340c996a63374746d5b73559d69c5382dadf18e0c1afb86dc7ea2d036a6c2628',
    }, 'approval sha map')
    need(json.loads(raw['TF_ORIGIN.json']) == {
        'approval_sha256': approval_sha,
        'inventory_sha256': expected_approval['inventory_sha256'],
        'source_commit': expected_approval['source_commit'],
    }, 'TF_ORIGIN')
    steps = [
        ([2240, 2227, 4610], [2240, 2227, 4611], 0),
        ([2240, 2227, 4611], [2241, 2227, 4613], 1),
        ([2241, 2227, 4613], [2242, 2227, 4615], 1),
        ([2242, 2227, 4615], [2243, 2227, 4617], 1),
        ([2243, 2227, 4617], [2244, 2227, 4619], 1),
        ([2244, 2227, 4619], [2244, 2244, 4620], 0),
    ]
    walls = []; rss = []
    for k, (ini, fin, adv) in enumerate(steps):
        c = json.loads(raw[f'TF_CUT-{k}.json'])
        need((c['slice'], c['initial'], c['final'], c['new_advances']) == (k, ini, fin, adv), 'cut ' + str(k))
        need(c['approval_sha256'] == approval_sha, 'cut approval')
        need((tf2 / 'logs' / f'slice-{k}.stdout').read_bytes() == raw[f'TF_CUT-{k}.json'], 'slice stdout')
        need((tf2 / 'logs' / f'slice-{k}.stderr').read_bytes() == b'', 'slice stderr')
        ext = json.loads((tf2 / 'logs' / f'slice-{k}.external.json').read_bytes())
        need(ext['slice'] == k and ext['exit_code'] == 0 and ext['wall_elapsed_s'] > 0 and
             ext['end_wall_ns'] > ext['start_wall_ns'], 'slice external')
        tm = (tf2 / 'logs' / f'slice-{k}.time').read_text()
        need('Exit status: 0' in tm, 'slice time exit')
        m = re.search(r'Maximum resident set size \(kbytes\): (\d+)', tm)
        need(m, 'slice rss')
        walls.append(ext['wall_elapsed_s']); rss.append(int(m.group(1)))
    ops = [json.loads(x) for x in raw['TF_OPERATIONS.jsonl'].decode().splitlines()]
    expected_ops = [(0, 'observe', 2240, 'READY')]
    for k, i in [(1, 2241), (2, 2242), (3, 2243), (4, 2244)]:
        expected_ops += [(k, 'advance', i, 'PENDING_CONFIRM'),
                         (k, 'confirmUnit', i, 'OBSERVATION_INCOMPLETE'),
                         (k, 'observe', i, 'READY')]
    expected_ops += [(5, 'packSegment', 2244, 'READY'), (5, 'confirmArchive', 2244, 'READY'),
                     (5, 'reclaim', 2244, 'READY')]
    need(len(ops) == 16, 'ops count')
    for o, (k, op, i, status) in zip(ops, expected_ops):
        need((o['slice'], o['op'], o['i'], o['result']['status']) == (k, op, i, status), 'op row')
    out['successful_run'] = {
        'sums': tf2_sums, 'approval_sha256': approval_sha, 'raw_files': len(raw),
        'slices': [{'slice': k, 'exit': 0, 'wall_s': walls[k], 'rss_kib': rss[k], 'final': steps[k][1]}
                   for k in range(6)],
        'operations': len(ops), 'verify_success_sha_matches': True,
        'terminal_token': vs['terminal_token'], 'terminal_counts': vs['counts'],
        'terminal_db_sha256': vs['db_sha256'], 'terminal_publication': vs['publication'],
    }

    # ---- stopped132 archive and terminal scene preservation ----
    st_sums = check_sums(stopped, exact=False)
    st_inv_bytes = (stopped / 'inventory.json').read_bytes()
    need(H(st_inv_bytes) == '0e9538808be0239ab5db150d944aa39162cb343cea3b1e973da3fda4288dbf4d', 'stopped inventory sha')
    st_inv = json.loads(st_inv_bytes)
    need(len(st_inv['files']) == 2359 and len(st_inv['dirs']) == 11, 'stopped inventory extent')
    st_raw = read_raw(stopped)
    expected_st = {'TAIL_IN_PROGRESS.json', 'TAIL_ORIGIN.json', 'integrated/authority/ledger.db',
                   'tail-operations.jsonl', 'tail-reference-132.json'}
    expected_st |= {f'integrated/writer/obs/{i:012d}.unit' for i in range(2228, 2241)}
    expected_st |= {f'integrated/writer/units/{i:012d}.unit' for i in range(2228, 2241)}
    expected_st |= {f'plain/{i:012d}.unit' for i in range(2228, 2245)}
    need(set(st_raw) == expected_st and len(st_raw) == 48, 'stopped raw set')
    for n, b in st_raw.items():
        need(st_inv['files'][n] == H(b), 'stopped raw vs inventory ' + n)
    need(set(st_inv['source']) <= set(st_inv['files']), 'stopped source subset')
    src_diff = [k for k, v in st_inv['source'].items() if st_inv['files'].get(k) != v]
    need(src_diff == ['integrated/authority/ledger.db'], 'stopped source diff')
    need(set(st_inv['changed']) == (set(st_inv['files']) - set(st_inv['source'])) |
         {'integrated/authority/ledger.db'}, 'stopped changed set')

    term_inv_raw = gzip.decompress((tf2 / 'state/work132_inventory.json.gz').read_bytes())
    need(H(term_inv_raw) == '9c6bc8b719b01aba21cf75e83d4fdc04cdcbbf0200fdeb10019831f86c5daeb2', 'terminal inventory raw sha')
    term_inv = json.loads(term_inv_raw)
    need(len(term_inv['files']) == 2360 and len(term_inv['dirs']) == 11, 'terminal inventory extent')
    for n, b in raw.items():
        need(term_inv['files'][n] == H(b), 'terminal raw vs inventory ' + n)
    if work:
        w_inv = inv(work); w_dirs = dirs(work)
        need(w_inv == term_inv['files'] and w_dirs == term_inv['dirs'], 'actual work132 differs from committed terminal inventory')
    st_keys, term_keys = set(st_inv['files']), set(term_inv['files'])
    removed = st_keys - term_keys
    added = term_keys - st_keys
    need(removed == {f'integrated/writer/units/{i:012d}.unit' for i in range(2228, 2241)}, 'reclaimed set')
    need(added == set(raw) - {'integrated/authority/ledger.db'}, 'added set')
    changed_common = {k for k in (st_keys & term_keys) if st_inv['files'][k] != term_inv['files'][k]}
    need(changed_common == {'integrated/authority/ledger.db'}, 'common changed set')
    for n, b in st_raw.items():
        if n == 'integrated/authority/ledger.db' or n.startswith('integrated/writer/units/'):
            continue
        need(term_inv['files'][n] == H(b), 'stopped preserved changed file ' + n)
    for marker in ['IN_PROGRESS.json', 'TAIL_IN_PROGRESS.json', 'TAIL_ORIGIN.json',
                   'inherited_FAILURE.json', 'RESUME_ORIGIN.json']:
        need(term_inv['files'][marker] == st_inv['files'][marker], 'marker preservation ' + marker)
    for absent in ['TF_IN_PROGRESS.json', 'TF_FAILURE.json', 'TG_IN_PROGRESS.json', 'TG_FAILURE.json', 'TG_ORIGIN.json']:
        need(absent not in term_inv['files'], 'unexpected terminal marker ' + absent)
    for name in ['integrated/packs/catalog.json'] + [f'integrated/packs/group-{g:02d}.pack' for g in range(8)]:
        need(term_inv['files'][name] == st_inv['files'][name], 'old pack preservation ' + name)
    if work:
        cat = json.loads((work / 'integrated/packs/catalog.json').read_bytes())
        need(cat['schema'] == 'ASM-PACK16-v1' and len(cat['groups']) == 8, 'catalog shape')
        need(cat['root'] == expected_approval['root'], 'catalog root')
        need(cat['ledger_sha256'] == 'a5e78b405bc3c2c98d0f97eb9fff9d0104e10e0b660e04ce04a5a98bdbfb8931', 'catalog ledger')
        need(cat['head'] == {'a': 2176, 'state': '219220b48973addb30a2d962581b12c1178beebbe7ca5f0b75b7c4deec391972',
                             'u': 2176, 'unit': '70c4edc3b09c7cad85b0424f0555b8426029376856bb414c78b9406926bce6ee',
                             'v': 4480}, 'catalog head')
        for g in range(8):
            e = cat['groups'][g]
            need(e['file'] == f'group-{g:02d}.pack' and e['group'] == g, 'catalog entry')
            need(w_inv[f'integrated/packs/{e["file"]}'] == e['sha256'], 'catalog pack hash')
    else:
        w_inv = None

    # ---- DB integrity, old row preservation, publication ----
    db_raw = raw['integrated/authority/ledger.db']
    need(H(db_raw) == '81aa9e4ecf69121fc76828f884d5ee9b41fbc0ab5f8d9ec504526c75c70356e0', 'terminal db sha')
    st_db = st_raw['integrated/authority/ledger.db']
    need(H(st_db) == 'eac170968250cd1f63e721b80dc5235000493d26e00441e94e673ebfe216dd53', 'stopped db sha')
    tables = ['units', 'archives', 'obs', 'requests', 'issued', 'publication', 'conflicts']
    with tempfile.TemporaryDirectory() as tmp:
        tf = Path(tmp) / 'term.db'; sf = Path(tmp) / 'stop.db'
        tf.write_bytes(db_raw); sf.write_bytes(st_db)
        tc = sqlite3.connect(tf.resolve().as_uri() + '?mode=ro&immutable=1', uri=True)
        sc = sqlite3.connect(sf.resolve().as_uri() + '?mode=ro&immutable=1', uri=True)
        need(tc.execute('pragma integrity_check').fetchone()[0] == 'ok', 'terminal db integrity')
        need(sc.execute('pragma integrity_check').fetchone()[0] == 'ok', 'stopped db integrity')
        term_counts = {t: tc.execute('select count(*) from ' + t).fetchone()[0]
                       for t in tables + ['publication_base']}
        stop_counts = {t: sc.execute('select count(*) from ' + t).fetchone()[0]
                       for t in tables + ['publication_base']}
        need(term_counts == {'units': 2245, 'issued': 2244, 'obs': 2244, 'archives': 133,
                             'requests': 4620, 'publication': 1, 'conflicts': 0, 'publication_base': 1},
             'terminal counts')
        need(stop_counts == {'units': 2241, 'issued': 2240, 'obs': 2239, 'archives': 132,
                             'requests': 4610, 'publication': 1, 'conflicts': 0, 'publication_base': 1},
             'stopped counts')
        for t in tables + ['publication_base']:
            old = set(sc.execute('select * from ' + t))
            new = set(tc.execute('select * from ' + t))
            need(old <= new, 'old rows not preserved ' + t)
        need(tc.execute('select u,a,rev from runs').fetchone() == (2244, 2244, 4620), 'terminal runs')
        need(sc.execute('select u,a,rev from runs').fetchone() == (2240, 2227, 4610), 'stopped runs')
        need(tc.execute('select g,digest from publication').fetchall() ==
             [(7, expected_approval['prior'])], 'terminal publication')
        need(tc.execute('select * from publication_base').fetchall() ==
             [(6, '0d6d0bbaf1715db8f7c6d70964e7fbf37378892d001225bbfada22a4bdabdf5f')], 'publication base')
        last_archive = tc.execute('select i,h from archives order by i desc limit 1').fetchone()
        lu = tc.execute('select i,h,b,z from units where i=2244').fetchone()
        need(lu[0] == 2244 and lu[1] == '6f36b002d8c1b2bc9ab95f73e89c9fb2c840842461ae02354036da1a19c87d44' and
             lu[3] == 'fd632d960a7a57e0393f355051e03533d47b3d7963cfcb1d27630f02e8b3ea70', 'last unit')
        need(last_archive == (2244, '6968f45d48d3ea5a41939a4fa1b098838646e8067e1bdde90a181fda9c999e79'), 'last archive')
        last_req = json.loads(tc.execute('select result from requests order by rowid desc limit 1').fetchone()[0])
        expected_token = {
            'u': 2244, 'a': 2244, 'v': 4620, 'locked': False,
            'unit': '6f36b002d8c1b2bc9ab95f73e89c9fb2c840842461ae02354036da1a19c87d44',
            'archive': '6968f45d48d3ea5a41939a4fa1b098838646e8067e1bdde90a181fda9c999e79',
        }
        need(last_req['token'] == expected_token, 'last request token')
        anchor = tc.execute('select h,b,z from units where i=2227').fetchone()
        arch2227 = tc.execute('select h from archives where i=2227').fetchone()[0]
        tc.close(); sc.close()
    out['stopped_and_terminal'] = {
        'stopped_sums': st_sums, 'stopped_raw_files': len(st_raw),
        'terminal_files': len(term_inv['files']), 'terminal_dirs': len(term_inv['dirs']),
        'preserved_old_files': len(st_keys & term_keys) - len(changed_common),
        'reclaimed_removed': len(removed), 'db_changed': len(changed_common),
        'added_files': len(added), 'terminal_counts': term_counts, 'stopped_counts': stop_counts,
        'old_rows_subset_all_tables': True,
        'terminal_db_sha256': H(db_raw),
    }

    # ---- segment archive reproduction + four new actual units ----
    seg_manifest_bytes = raw['integrated/writer/segments/000000002228-000000002244.json']
    seg_gz_bytes = raw['integrated/writer/segments/000000002228-000000002244.jsonl.gz']
    need(H(seg_manifest_bytes) == '6968f45d48d3ea5a41939a4fa1b098838646e8067e1bdde90a181fda9c999e79', 'segment manifest digest')
    need(H(seg_gz_bytes) == 'fad13aad0978fc339bdeeee1b85dbea9cfc4f13f887f7ca4800e67f30634c29a', 'segment gzip digest')
    seg_manifest = json.loads(seg_manifest_bytes)
    need(J(seg_manifest) == seg_manifest_bytes, 'segment manifest canonical')
    body = gzip.decompress(seg_gz_bytes)
    need(len(body) == 28748 and H(body) == '3e686e4191c6315a9748175dd8a34088981993c8aca7848e8c3fbb9e07b73867', 'segment body')
    rows = body.splitlines()
    need(body == b'\n'.join(rows) + b'\n' and len(rows) == 17, 'segment row framing')
    sys.path.insert(0, str(dep / 'm7tc')); import closure as c
    sys.path.insert(0, str(dep / 'm5/design')); from d04_stream_archive import Segment, LIMIT
    root_obj = json.loads((work / 'integrated/writer/root').read_bytes()) if work else None
    seg_reproduced = None
    if root_obj is not None:
        seg = Segment(root_obj, {'index': 2227, 'digest': anchor[0], 'state': anchor[2], 'manifest': arch2227}, LIMIT)
        for i in range(2228, 2245):
            b = (work / 'plain' / f'{i:012d}.unit').read_bytes()
            need(b == rows[i - 2228] + b'\n', 'plain vs segment row ' + str(i))
            seg.add(b)
        man2, end2 = seg.finish()
        need(man2 == seg_manifest and end2 == {'index': 2244, 'digest': expected_token['unit'],
                                               'state': 'fd632d960a7a57e0393f355051e03533d47b3d7963cfcb1d27630f02e8b3ea70',
                                               'manifest': H(seg_manifest_bytes)}, 'segment replay')
        need(end2['manifest'] == '6968f45d48d3ea5a41939a4fa1b098838646e8067e1bdde90a181fda9c999e79', 'segment end manifest')
        for i in range(2228, 2241):
            need(st_raw[f'integrated/writer/units/{i:012d}.unit'] ==
                 (work / 'plain' / f'{i:012d}.unit').read_bytes(), 'reclaimed original byte match ' + str(i))
        for i in range(2241, 2245):
            ob = raw[f'integrated/writer/obs/{i:012d}.unit']
            need(ob == (work / 'integrated/writer/obs' / f'{i:012d}.unit').read_bytes(), 'new obs raw ' + str(i))
            need((work / 'plain' / f'{i:012d}.unit').read_bytes() ==
                 st_raw[f'plain/{i:012d}.unit'], 'plain new unit vs stopped original ' + str(i))
            need(term_inv['files'][f'integrated/writer/obs/{i:012d}.unit'] == H(ob), 'new obs inventory')
        seg_reproduced = True
    out['segment'] = {
        'manifest_sha256': H(seg_manifest_bytes), 'body_sha256': H(body), 'rows': len(rows),
        'bytes': len(body), 'last_digest': seg_manifest['lastDigest'], 'last_state': seg_manifest['lastState'],
        'reproduced': seg_reproduced,
    }

    # ---- micro-action checker on all 17 loose observations ----
    need(work is not None, 'work scene required for observer/micro-action and reopen checks')
    m, cls, _, _ = c.configure(dep / 'm5'); c.check(m, cls); m.reset()
    dbpath = work / 'integrated/authority/ledger.db'
    db = sqlite3.connect(dbpath.as_uri() + '?mode=ro&immutable=1', uri=True)
    root_hash = H((work / 'integrated/writer/root').read_bytes())
    prev = json.loads((work / 'plain' / '000000002227.unit').read_bytes())['state']
    reports = []; neg = []
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        for i in range(2228, 2245):
            b = (work / 'plain' / f'{i:012d}.unit').read_bytes()
            raw_obs = (work / 'integrated/writer/obs' / f'{i:012d}.unit').read_bytes()
            x = json.loads(b); z = json.loads(raw_obs)
            need(J(z) == raw_obs, 'canonical obs ' + str(i))
            need(db.execute('select unit,side from issued where i=?', (i,)).fetchone() ==
                 (H(b), H(raw_obs)), 'issued binding ' + str(i))
            need(db.execute('select h,unit from obs where i=?', (i,)).fetchone() ==
                 (H(raw_obs), H(b)), 'obs row binding ' + str(i))
            need(db.execute('select h,b,z from units where i=?', (i,)).fetchone() ==
                 (H(b), x['before'], x['after']), 'units row binding ' + str(i))
            token = dict(z, file=f"{x['run']}-{i}.gz", sha256=H(raw_obs), steps=len(z['steps']))
            pp = d / token['file']
            pp.write_bytes(gzip.compress(raw_obs, mtime=0))
            r = m.m1.ports.check(d, token, b, prev, root_hash, 'ORIGIN_LIVE')
            reports.append({'i': i, 'words': r['words'], 'ports': r['ports'], 'links': len(r['links'])})
            if i == 2244:
                bad = json.loads(raw_obs); bad['unit'] = '0' * 64
                badraw = J(bad); pp.write_bytes(gzip.compress(badraw, mtime=0))
                badtok = dict(bad, file=token['file'], sha256=H(badraw), steps=len(bad['steps']))
                try:
                    m.m1.ports.check(d, badtok, b, prev, root_hash, 'ORIGIN_LIVE')
                except AssertionError:
                    neg.append('wrong_unit_even_with_new_digest')
                else:
                    raise AssertionError('wrong unit accepted')
                bad = json.loads(raw_obs); bad['steps'][0][3][0][2] = '18446744073709551615'
                badraw = J(bad); pp.write_bytes(gzip.compress(badraw, mtime=0))
                badtok = dict(bad, file=token['file'], sha256=H(badraw), steps=len(bad['steps']))
                try:
                    m.m1.ports.check(d, badtok, b, prev, root_hash, 'ORIGIN_LIVE')
                except AssertionError:
                    neg.append('altered_access_even_with_new_digest')
                else:
                    raise AssertionError('altered access accepted')
            prev = x['state']
    need(not m.WORKER_CALLS, 'unexpected worker calls during micro actions')
    for i in range(2241, 2245):
        need(raw[f'integrated/writer/obs/{i:012d}.unit'] ==
             (work / 'integrated/writer/obs' / f'{i:012d}.unit').read_bytes(), 'new actual obs original ' + str(i))
        need(term_inv['files'][f'plain/{i:012d}.unit'] == st_inv['files'][f'plain/{i:012d}.unit'],
             'plain 2241..2244 unchanged from prior reference original')
    db.close()
    out['micro_actions'] = {
        'observations_verified': len(reports), 'negative': neg,
        'total_words': sum(r['words'] for r in reports),
        'total_ports': sum(r['ports'] for r in reports),
        'total_links': sum(r['links'] for r in reports),
    }

    # ---- independent read-only reopen, D=U and O(U), zero advance/txn/ref ----
    resource.setrlimit(resource.RLIMIT_NOFILE, (512, resource.getrlimit(resource.RLIMIT_NOFILE)[1]))
    m2, cls2, _, _ = c.configure(dep / 'm5'); c.check(m2, cls2); m2.reset()
    expected_head = {'index': 2244, 'digest': expected_token['unit'], 'state': 'fd632d960a7a57e0393f355051e03533d47b3d7963cfcb1d27630f02e8b3ea70'}
    with tempfile.TemporaryDirectory(prefix='d-reopen-') as tmp:
        wc = Path(tmp) / 'work'; shutil.copytree(work, wc)
        a = cls2(wc / 'integrated')
        try:
            r = a.act('recover')
            need(r['status'] == 'READY' and r['token'] == expected_token, 'reopen recover')
            need(a.worker_head == expected_head, 'reopen head')
            need(a.l.one('select u,a,rev from runs') == (2244, 2244, 4620), 'reopen runs D=U')
            need(a.l.state() == expected_token and not list(a.l.s.iterdir()), 'reopen state/spool')
            hist = a.l.history()
            need(hist == [(wc / 'plain' / m2.name(i)).read_bytes() for i in range(1, 2245)], 'reopen history')
            need(a._obs_complete(), 'reopen O(U)')
            need(a.l.one('select count(*) from requests') == (4620,), 'reopen requests')
            need(a.l.one('select digest from publication where g=7') == (expected_approval['prior'],), 'reopen publication')
            neg2 = {}
            for op, i in [('advance', 2245), ('confirmUnit', 2245), ('observe', 2245), ('packSegment', 2261)]:
                try:
                    a.act(op, i)
                except ValueError as e:
                    neg2[op] = str(e)
                else:
                    raise AssertionError('unauthorized accepted ' + op)
            try:
                a.publish()
            except ValueError as e:
                neg2['publish'] = str(e)
            else:
                raise AssertionError('unauthorized publish accepted')
            need(a.l.state() == expected_token and a.l.one('select count(*) from requests') == (4620,), 'reopen unchanged')
            need(not any(w['kind'] == 'advance' for w in m2.WORKER_CALLS), 'reopen advance calls')
            calls = len(m2.WORKER_CALLS)
        finally:
            a.close()
        need(inv(wc) == w_inv and dirs(wc) == term_inv['dirs'], 'reopen copy modified')
    out['reopen'] = {
        'status': 'READY', 'token': expected_token, 'head': expected_head,
        'D_equals_U': True, 'O_of_U': True, 'history_rows': len(hist), 'spool_empty': True,
        'requests': 4620, 'negative': neg2, 'advance_worker_calls': 0,
        'reference_runs': 0, 'worker_startup_calls': calls, 'copy_unchanged': True,
        'new_advances': 0, 'new_authority_transactions': 0,
    }

    # ---- A prereg parameters / candidate plan / refusal gates ----
    params = json.loads((m7tg / 'authorization_parameters.json').read_text())
    need(params == {
        'decision': 'A_CONTINUE_2244_AFTER_D_READY', 'authorized_host': 'd282-run',
        'range': [2245, 2448], 'ticks': [133, 144],
        'source_commit': commits['successful_run'],
        'start_db_sha256': '81aa9e4ecf69121fc76828f884d5ee9b41fbc0ab5f8d9ec504526c75c70356e0',
        'inventory_sha256': '9c6bc8b719b01aba21cf75e83d4fdc04cdcbbf0200fdeb10019831f86c5daeb2',
        'root': 'a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636',
        'prior': '0682a458a080de5359913deda494533ba71911621718af4c3c7e212eed191bba',
        'sha256': {
            'continue2244.py': H(cand_dep.read_bytes()),
            'PROTOCOL.md': H(proto_dep.read_bytes()),
            'closure.py': 'c8893a78a6044180bfe99d5807dee1a8743cc501aa6d0f6fdaebf5588ec7f9cd',
            'resume.py': '340c996a63374746d5b73559d69c5382dadf18e0c1afb86dc7ea2d036a6c2628',
        },
        'expected_initial': [2244, 2244, 4620], 'expected_final': [2448, 2448, 5040],
        'max_new_actual_advances': 204, 'max_new_reference_advances': 204,
        'max_new_authority_transactions': 420, 'expected_new_archives': 12,
        'expected_publication_group': 8,
    }, 'authorization parameters')
    need(H((dep / 'm7tc/closure.py').read_bytes()) == params['sha256']['closure.py'], 'closure pin')
    need(H((dep / 'm7tc/resume.py').read_bytes()) == params['sha256']['resume.py'], 'resume pin')
    need(H((dep / 'm5/run/integrated/authority/ledger.db').read_bytes()) ==
         'a5e78b405bc3c2c98d0f97eb9fff9d0104e10e0b660e04ce04a5a98bdbfb8931', 'M5 ledger pin')
    p = subprocess.run([sys.executable, '-B', str(cand_dep), 'plan'], capture_output=True)
    need(p.returncode == 0 and p.stderr == b'', 'plan command')
    need(p.stdout == (m7tg / 'plan.json').read_bytes(), 'plan differs')
    plan = json.loads(p.stdout)
    need([x['tick'] for x in plan] == list(range(133, 145)) and len(plan) == 12, 'plan ticks')
    need(all(a1['final'] == b1['initial'] for a1, b1 in zip(plan, plan[1:])), 'plan chaining')
    need(plan[0]['initial'] == [2244, 2244, 4620] and plan[-1]['final'] == [2448, 2448, 5040], 'plan endpoints')
    need(sum(x['actual'] for x in plan) == sum(x['reference'] for x in plan) == 204 and
         sum(x['transactions'] for x in plan) == 420 and sum(x['publish'] for x in plan) == 1 and
         plan[-1]['publish'], 'plan totals')
    p = subprocess.run([sys.executable, '-B', str(m7tg / 'verify_prereg.py'), str(cand_dep),
                        str(tf2 / 'logs/approval.json')], capture_output=True)
    need(p.returncode == 0 and p.stderr == b'', 'prereg verifier')
    need(p.stdout == (m7tg / 'qualification.json').read_bytes(), 'prereg qualification differs')
    gate_neg = {}
    with tempfile.TemporaryDirectory() as tmp:
        q = Path(tmp)
        for name, ap in [('missing', q / 'missing'), ('old', tf2 / 'logs/approval.json')]:
            r = subprocess.run([sys.executable, '-B', str(cand_dep), 'run', str(q / 'source'),
                                str(q / 'evidence'), str(q / 'work'), str(ap), '133'], capture_output=True)
            need(r.returncode == 1 and b'NO_NEW_AUTHORIZATION' in r.stderr, 'gate negative ' + name)
            need(not list(q.iterdir()), 'gate negative created files ' + name)
            gate_neg[name] = {'exit': r.returncode, 'work_created': False, 'lock_created': False}
    out['candidate_static_and_plan'] = {
        'candidate_sha256': H(cand_dep.read_bytes()), 'protocol_sha256': H(proto_dep.read_bytes()),
        'plan_ticks': len(plan), 'planned_actual': 204, 'planned_reference': 204,
        'planned_transactions': 420, 'planned_publications': 1, 'plan_byte_equal': True,
        'prereg_qualification_equal': True, 'gate_negative': gate_neg,
    }

    # ---- actual qualify evidence package and independent qualify replay ----
    q_sums = check_sums(qual)
    p = subprocess.run([sys.executable, '-B', 'verify_qualify.py', '.'], cwd=qual, capture_output=True)
    need(p.returncode == 0 and p.stderr == b'', 'verify_qualify failed')
    need(p.stdout == (qual / 'verified.json').read_bytes(), 'verify_qualify output differs')
    qv = json.loads(p.stdout)
    need(qv['status'] == 'READY_2244_ZERO_ADVANCE_WAIT_D' and qv['token'] == expected_token and
         qv['history_rows'] == 2244 and qv['requests'] == 4620 and qv['leases'] == 84 and
         qv['new_advances'] == 0 and qv['new_authority_transactions'] == 0 and
         qv['qualify_exit_code'] == 0 and qv['source_files'] == 2360, 'qualification verified values')
    need(qv['negative'] == {
        'advance': 'NO_ADVANCE_AUTHORIZATION', 'confirmUnit': 'NO_ADVANCE_AUTHORIZATION',
        'observe': 'NO_ADVANCE_AUTHORIZATION', 'packSegment': 'NO_ADVANCE_AUTHORIZATION',
        'publish': 'NO_PUBLICATION_AUTHORIZATION'}, 'qualify negative values')
    # Independent actual read-only qualify invocation on the same actual source/evidence.
    before_inv = inv(work)
    p = subprocess.run([sys.executable, '-B', str(cand_dep), 'qualify', str(work), str(tf2)],
                       capture_output=True)
    need(p.returncode == 0 and p.stderr == b'', 'independent qualify failed')
    need(p.stdout == (qual / 'logs/qualify.stdout').read_bytes(), 'independent qualify stdout differs')
    after_inv = inv(work)
    need(after_inv == before_inv == term_inv['files'], 'independent qualify changed source')
    # static source guards required for admission review (exact text patterns in candidate)
    src = cand_dep.read_text()
    snippets = [
        "START=2244; END=2448",
        "'A_CONTINUE_2244_AFTER_D_READY'",
        "a.get('range')==[2245,2448]",
        "socket.gethostname()=='d282-run'",
        "prev['inventory_sha256']",
        "TG_IN_PROGRESS.json",
        "TG_FAILURE.json",
        "a.reader.packed(f) and p.H(a.reader.read(f))==h",
        "rec['prior']==PRIOR",
        "rec['last']['index']==END",
        "len(a.seals)==9",
        "len(a.seals)<=312",
        "shutil.disk_usage(ROOT).free>=12*1024**3",
        "resource.getrlimit(resource.RLIMIT_NOFILE)[1]>=512",
        "for table in ('units','archives','obs','requests','issued','publication','conflicts')",
        "new_advances=0,new_authority_transactions=0",
        "need(not marker.exists() and not (work/'TG_FAILURE.json').exists(),'PRESERVED_INCOMPLETE_RUN')",
        "p.durable(work/'TG_FAILURE.json',p.J(dict(error=repr(e),last=a.l.state())))",
        "need(a.l.history()==[(plain/m.name(j)).read_bytes() for j in range(1,i+1)],'full history mismatch')",
        "sum(w['kind']=='advance' for w in m.WORKER_CALLS)==17",
    ]
    for s in snippets:
        need(s in src, 'missing static guard: ' + s)
    out['qualification'] = {
        'sums': q_sums, 'verify_qualify_sha_matches': True,
        'actual': {'status': qv['status'], 'external_wall_elapsed_s': qv['external_wall_elapsed_s'],
                   'max_rss_kib': qv['max_rss_kib'], 'exit_code': qv['qualify_exit_code'],
                   'history_rows': qv['history_rows'], 'requests': qv['requests'], 'leases': qv['leases']},
        'independent_qualify': {'exit_code': 0, 'stdout_byte_equal': True, 'source_unchanged': True},
        'static_guards': len(snippets), 'negative': qv['negative'],
    }

    out['status'] = 'READY_D_POSTAUDIT_AND_CANDIDATE_ADMISSION'
    out['new_advances'] = 0
    out['new_authority_transactions'] = 0
    out['new_reference'] = 0
    out['positive_path_executed'] = False
    return out

if __name__ == '__main__':
    repo, ev, dep = sys.argv[1:4]
    work = sys.argv[4] if len(sys.argv) > 4 else None
    print(json.dumps(main(repo, ev, dep, work), sort_keys=True, indent=2))
