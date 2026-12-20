"""D independent read-only audit verifier for I08 general-window remote continuation.

Reads committed artifacts only, restores/packs published fixture snapshots in
isolated /tmp directories, runs negative controls and authorization-gate probes.
Never sets D09_NATURAL_AUTHORIZATION, never advances a unit, never issues or
signs an authorization.
"""
import sys
sys.dont_write_bytecode = True
import os, json, gzip, hashlib, subprocess, tempfile, shutil, sqlite3, re, fcntl, time, traceback
from pathlib import Path

if not __debug__ or 'D09_NATURAL_AUTHORIZATION' in os.environ:
    raise SystemExit('invalid environment')

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'artifacts/D09_I08_ORIGIN144'
WP = BASE / 'window_publish'
RR = BASE / 'remote_recovery'
SELF = Path(__file__).resolve().parent

sys.path.insert(0, str(WP))
import publish as p  # noqa: E402
w = p.w
n = w.n
J, H = w.J, w.H
ZERO = w.ZERO

C_00 = '00cd3288d22d965bc72aa68952415db37a07412f'
C_9F = '9f52d30d34b3406eaa1d3ec62f820ba06b0114e9'
C_3E = '3e9acd56ceba42fb328c2e4e430ce1b05ac8c76e'
C_A4 = 'a4d6eb23d812fadfa37ccda2a45ba7a9b3b6c728'
C_5C = '5c1359654ddc67e5043866d82e5dbcc9964afe13'
C_E5 = 'e52620a2ac4d59bcfd765c71719ba58d60bc5ae4'
C_90 = '9002932cbcf1d7b8c70018629e134c69c98e502e'
OLD_D_COMMIT = 'ee0e271f7a5eb8e5c867c29fa03b5d809583c732'

SHA2177 = 'f6d3a4c0bcc2b318dda6e9df9aa3de28a879ef48cb544be3c6fb1c38e3cfc02a'
SHA4352 = 'b06001ee46b7a8bcbf394405db007d864fde81664b15e53c4a137acb0f538135'
SHA_OLD272 = '82f06daf9e116d66d82c1385367f9a2abfafec252ef5bf8fcb52bbe6a87d3efa'
SHA_OLD4352 = '54e7bfdac7005134a004871c8c3158358a678b3e5a4cf1977a6ab632e57973f8'
ANCHOR_MID = 'f1de43634e0e987d33ceac8e470868a4d495a2268d58e74924d5a7fdd7a69356'
ANCHOR_END = 'f2b3b85056708dcebc7c41df5e887274ae352587807d16517f9f37fbdf5f99d0'
ANCHOR_OLD272 = 'a53a06850d9ab47724a99b41333f636a551accaab911018b8d56a4b45da6af0b'
RAW_MID = 'fbe18fd8d5230df105288c8d9f71f2f49b0847f0664544584af98d19f6bb2896'
RAW_END = '21a66f22eed943ea73c1d949f5df91c783040674117f6973f22c882d1cc479a3'
ADAPTER_SHA = '0c8173bd264384716a068bb5c86957a8869dfac2404ccceced67d6846cd3bba6'

checks = []


def ck(name, fn):
    detail = fn()
    checks.append(dict(name=name, ok=True, detail=detail))
    print('PASS', name, flush=True)
    return detail


def git(*args):
    return subprocess.check_output(['git', '-C', str(ROOT), *args])


def gtext(*args):
    return git(*args).decode().strip()


def sha_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def expect_reject(fn):
    try:
        fn()
    except Exception as e:
        return type(e).__name__ + ': ' + str(e)[:160]
    raise AssertionError('call was accepted')


def commit_changes(sha):
    out = gtext('diff-tree', '--no-commit-id', '--name-status', '-r', sha)
    d = {}
    for line in out.splitlines():
        st, path = line.split('\t', 1)
        d[path] = st
    return d


def stage(dst, manifest_path, objset, objpaths):
    dst = Path(dst)
    dst.mkdir(parents=True)
    shutil.copyfile(manifest_path, dst / 'manifest.json')
    o = dst / 'objects'
    o.mkdir()
    for h in sorted(objset):
        src = objpaths[h]
        assert sha_file(src) == h
        shutil.copyfile(src, o / h)
    return dst


def rows_rawsha(d):
    writer = Path(d) / 'store/writer'
    h = hashlib.sha256()
    count = 0
    for pth in sorted((writer / 'segments').glob('*.jsonl.gz')):
        with gzip.open(pth, 'rb') as f:
            for line in f:
                count += 1
                h.update(line)
    for pth in sorted((writer / 'units').glob('*.unit')):
        count += 1
        h.update(pth.read_bytes())
    return count, h.hexdigest()


def verify_tree(d, m, terminal):
    d = Path(d)
    q = m['proof']
    seal = q['seal']
    t = seal['state']['token']
    files = [x for x in d.rglob('*') if x.is_file()]
    assert len(files) == len(m['files'])
    assert w.inventory(d / 'store') == seal['files']
    assert not (d / 'STOPPED_ERROR').exists()
    assert w.inventory(d)  # non-empty inventory binding recorded by caller
    with sqlite3.connect('file:' + str(d / 'store/authority/ledger.db') + '?mode=ro&immutable=1', uri=True) as c:
        assert c.execute('pragma integrity_check').fetchone() == ('ok',)
        assert c.execute('select u,a,rev from runs').fetchone() == (t['u'], t['a'], t['v'])
        assert c.execute('select count(*) from obs').fetchone() == (t['u'],)
        assert c.execute('select count(*) from units').fetchone() == (t['u'] + 1,)
    expected = list(range(t['a'] + 1, t['u'] + 1))
    for folder in ('units', 'obs'):
        stems = [int(x.stem) for x in sorted((d / 'store/writer' / folder).glob('*.unit'))]
        assert stems == expected
    assert not list((d / 'store').rglob('.tmp-*')) and not list((d / 'store').rglob('.pending-*'))
    count, raw = rows_rawsha(d)
    assert count == t['u'] and raw == q['rawSHA']
    assert terminal == (seal['status'] != 'PAUSED')
    return dict(files=len(files), units=count, rawSHA=raw, token=t,
                sealStatus=seal['status'], storeInventory=seal['files'],
                treeInventory=w.inventory(d))


def main():
    assert not (ROOT / 'i08-local-authority-v2').exists()

    # ---------------- binding to commits / files ----------------
    def chain():
        assert gtext('rev-parse', 'HEAD') == C_90
        for short, full in [('00cd3288', C_00), ('9f52d30d', C_9F), ('3e9acd56', C_3E),
                            ('a4d6eb23', C_A4), ('5c135965', C_5C), ('e52620a2', C_E5),
                            ('9002932c', C_90), ('ee0e271f', OLD_D_COMMIT)]:
            assert gtext('rev-parse', short + '^{commit}') == full
        order = [C_00, C_9F, C_3E, C_A4, C_5C, C_E5, C_90]
        for a, b in zip(order, order[1:]):
            subprocess.check_call(['git', '-C', str(ROOT), 'merge-base', '--is-ancestor', a, b])
        return [gtext('log', '-1', '--format=%s', c) for c in order]
    ck('commits::head_and_ancestry', chain)

    sums = {}
    def sums_check():
        lines = (WP / 'SHA256SUMS').read_text().splitlines()
        expected = {'publish.py', 'verify.py', 'resource.py', 'resource.json', 'recovery_receipt.json',
                    'observed_before_rehost.json', 'verified.json', 'negative.json', 'mid_restore.json',
                    'end_restore.json', 'mid_repack.json', 'end_repack.json', 'RESULT.md'}
        names = set()
        for line in lines:
            h, name = line.split(None, 1)
            name = name.strip()
            assert re.fullmatch('[0-9a-f]{64}', h)
            assert sha_file(WP / name) == h
            sums[name] = h
            names.add(name)
        assert names == expected
        return sums
    ck('files::window_publish_sha256sums', sums_check)

    def host_sums():
        out = {}
        for line in (WP / 'HOST_ADMISSION_SHA256SUMS').read_text().splitlines():
            h, name = line.split(None, 1)
            name = name.strip()
            assert sha_file(WP / name) == h
            out[name] = h
        assert set(out) == {'host_admission.py', 'host_admission.json', 'HOST_ADMISSION.md'}
        return out
    ck('files::host_admission_sha256sums', host_sums)

    def commit_file_binding():
        rel = lambda name: 'artifacts/D09_I08_ORIGIN144/window_publish/' + name
        for name in sums:
            blob = git('cat-file', 'blob', f'{C_5C}:{rel(name)}')
            assert blob == (WP / name).read_bytes()
        for name in ('HOST_ADMISSION.md', 'host_admission.json', 'host_admission.py', 'HOST_ADMISSION_SHA256SUMS'):
            assert git('cat-file', 'blob', f'{C_90}:{rel(name)}') == (WP / name).read_bytes()
        assert git('cat-file', 'blob', f'{C_3E}:{rel("run/2177.json")}') == (WP / 'run/2177.json').read_bytes()
        assert git('cat-file', 'blob', f'{C_A4}:{rel("run/4352.json")}') == (WP / 'run/4352.json').read_bytes()
        assert git('cat-file', 'blob', f'{C_A4}:{rel("LATEST.json")}') == (WP / 'LATEST.json').read_bytes()
        return dict(bound_5c135965=sorted(sums), bound_9002932c=4)
    ck('files::commit_blob_bindings', commit_file_binding)

    def commit_diff_sets():
        rel = lambda name: 'artifacts/D09_I08_ORIGIN144/window_publish/' + name
        ch = commit_changes(C_9F)
        assert ch == {'artifacts/D09_I08_ORIGIN144/HANDOFF.md': 'M'}, ch
        ch = commit_changes(C_3E)
        added = {k for k, v in ch.items() if v == 'A'}
        obj_added = [k for k in added if '/objects/' in k]
        assert set(ch) == added and len(added) == 7
        assert set(added) == {rel('LATEST.json'), rel('run/2177.json')} | set(obj_added)
        assert len(obj_added) == 5
        mid_added_bytes = sum((ROOT / k).stat().st_size for k in obj_added)
        assert mid_added_bytes == 679109
        ch = commit_changes(C_A4)
        added = {k for k, v in ch.items() if v == 'A'}
        modified = {k for k, v in ch.items() if v == 'M'}
        assert modified == {rel('LATEST.json')} and set(ch) == added | modified
        obj_added_end = [k for k in added if '/objects/' in k]
        assert set(added) == {rel('run/4352.json')} | set(obj_added_end) and len(obj_added_end) == 1
        assert sum((ROOT / k).stat().st_size for k in obj_added_end) == 826
        ch = commit_changes(C_5C)
        expected_5c = {
            'CURRENT.md': 'M', 'artifacts/D09_I08_ORIGIN144/HANDOFF.md': 'M',
            rel('RESULT.md'): 'A', rel('SHA256SUMS'): 'A', rel('end_repack.json'): 'A',
            rel('end_restore.json'): 'A', rel('mid_repack.json'): 'A', rel('mid_restore.json'): 'A',
            rel('negative.json'): 'A', rel('observed_before_rehost.json'): 'A', rel('publish.py'): 'A',
            rel('recovery_receipt.json'): 'A', rel('resource.json'): 'A', rel('resource.py'): 'A',
            rel('verified.json'): 'A', rel('verify.py'): 'A'}
        assert ch == expected_5c, (ch, expected_5c)
        assert commit_changes(C_E5) == {'artifacts/D09_I08_ORIGIN144/HANDOFF.md': 'M'}
        ch90 = commit_changes(C_90)
        ex90 = {'CURRENT.md': 'M', 'artifacts/D09_I08_ORIGIN144/HANDOFF.md': 'M',
                rel('HOST_ADMISSION.md'): 'A', rel('HOST_ADMISSION_SHA256SUMS'): 'A',
                rel('host_admission.json'): 'A', rel('host_admission.py'): 'A'}
        assert ch90 == ex90, (ch90, ex90)
        return dict(mid_new_objects=5, mid_new_bytes=mid_added_bytes, end_new_objects=1, end_new_bytes=826)
    ck('commits::diff_content_expected', commit_diff_sets)

    def protected():
        changed = gtext('diff', '--name-only', C_00 + '..HEAD').splitlines()
        allowed_current = {'CURRENT.md', 'artifacts/D09_I08_ORIGIN144/HANDOFF.md'}
        wp_prefix = 'artifacts/D09_I08_ORIGIN144/window_publish/'
        extra = [x for x in changed if x not in allowed_current and not x.startswith(wp_prefix)]
        assert not extra, extra
        prefixes = ['artifacts/D09_I08_ORIGIN144/continuity', 'artifacts/D09_I08_ORIGIN144/remote_recovery',
                    'artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE',
                    'artifacts/D09_I08_ORIGIN144_CONTINUITY_D_SUBMISSION',
                    'artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_D_SUBMISSION',
                    'artifacts/D09_I08_ORIGIN144/unified', 'science/D09_I08_CONTINUITY']
        diff2 = gtext('diff', '--name-only', OLD_D_COMMIT + '..HEAD', '--', *prefixes).splitlines()
        assert not diff2, diff2
        prefixes3 = ['artifacts/D09_I08_ORIGIN144/db_increment', 'artifacts/D09_I08_ORIGIN144/large_blocks',
                     'artifacts/D09_I08_ORIGIN144/admission_v3']
        diff3 = gtext('diff', '--name-only', C_00 + '..HEAD', '--', *prefixes3).splitlines()
        assert not diff3, diff3
        st = gtext('status', '--porcelain')
        for line in st.splitlines():
            assert line.startswith('?? science/D09_I08_REMOTE_WINDOW/'), line
        return dict(changed_after_00cd=len(changed), protected_unchanged=True)
    ck('protected::frozen_prior_audits_unchanged', protected)

    # ---------------- manifest / package structure ----------------
    lat = json.loads((WP / 'LATEST.json').read_bytes())
    m2177 = json.loads((WP / 'run/2177.json').read_bytes())
    m4352 = json.loads((WP / 'run/4352.json').read_bytes())
    old272 = json.loads((RR / 'run/272.json').read_bytes())
    old4352 = json.loads((RR / 'run/4352.json').read_bytes())
    rec = json.loads((WP / 'recovery_receipt.json').read_bytes())
    host = json.loads((WP / 'host_admission.json').read_bytes())
    res = json.loads((WP / 'resource.json').read_bytes())
    obs = json.loads((WP / 'observed_before_rehost.json').read_bytes())
    vj = json.loads((WP / 'verified.json').read_bytes())
    neg = json.loads((WP / 'negative.json').read_bytes())

    def manifest_structure():
        assert sha_file(WP / 'run/2177.json') == SHA2177
        assert sha_file(WP / 'run/4352.json') == SHA4352
        assert sha_file(RR / 'run/272.json') == SHA_OLD272
        assert sha_file(RR / 'run/4352.json') == SHA_OLD4352
        for m in (m2177, m4352):
            raw = J(m)
            assert raw in ((WP / 'run/2177.json').read_bytes(), (WP / 'run/4352.json').read_bytes())
            assert m['schema'] == 'ASM-V2-remote-window-1'
            assert m['proof']['mode'] == 'fixture' and m['proof']['auth'] == ZERO
            assert m['anchor'] == H(J(m['proof']['seal']))
            seal = m['proof']['seal']
            assert seal['code'] == w.identity() and seal['requested'] is False and seal['ports'] == {}
            assert seal['state']['identity']['run'] == 'I08-fixture-v1'
            assert seal['state']['root'] == 'e823e277bcec547d8e177e049deecdf7c890c60d5af18478f136ae43a3f7f2ae'
            assert seal['state']['identity']['engine'] == '10c503609a61ca57a58d0f824d6472551289b343586d01a0bea3e8bd755459e0'
            assert seal['state']['identity']['journal'] == '2cf7519b616f237f00b17b1f22b85324e070682676d48990fa2ebdbd698dfc35'
            assert seal['state']['identity']['tape'] == 'e5d5a5a0d538c5ffdcf668f99cf9e2dc8dcc1528df110f5814abd7c7f25ff4fa'
            names = m['dirs'] + [f['path'] for f in m['files']]
            assert len(names) == len(set(names))
            for name in names:
                p.r.safe(name)
        assert m2177['previous'] == SHA_OLD272 and m2177['units'] == 2177 and m2177['anchor'] == ANCHOR_MID
        assert m4352['previous'] == SHA2177 and m4352['units'] == 4352 and m4352['anchor'] == ANCHOR_END
        assert m2177['proof']['units'] == 2177 and m2177['proof']['rawSHA'] == RAW_MID
        assert m4352['proof']['units'] == 4352 and m4352['proof']['rawSHA'] == RAW_END
        s1, s2 = m2177['proof']['seal'], m4352['proof']['seal']
        assert s1['status'] == 'PAUSED' and s1['first'] == 273 and s1['prev'] == ANCHOR_OLD272
        assert s1['state']['token']['u'] == 2177 and s1['state']['token']['a'] == 2176 and s1['state']['token']['v'] == 4362
        assert s1['state']['token']['a'] == s1['state']['token']['u'] // 272 * 272
        assert s1['state']['token']['v'] == 2 * 2177 + (2176 + 271) // 272
        assert s2['status'] == 'FIXTURE_END' and s2['first'] == 2178 and s2['prev'] == ANCHOR_MID
        assert s2['state']['token']['u'] == 4352 and s2['state']['token']['a'] == 4352 and s2['state']['token']['v'] == 8720
        assert s2['state']['token']['v'] == 2 * 4352 + (4352 + 271) // 272 == 8720
        assert old272['schema'] == 'ASM-V3-fixture-1' and old272['previous'] == 'NEW'
        assert old272['units'] == 272 and old272['anchor'] == ANCHOR_OLD272
        assert old272['proof']['seal']['status'] == 'PAUSED' and old272['proof']['seal']['first'] == 1
        assert old272['proof']['seal']['prev'] == ZERO
        assert old272['proof']['seal']['state']['token'] == dict(
            u=272, a=272, v=545, locked=False,
            archive=old272['proof']['seal']['state']['token']['archive'],
            unit=old272['proof']['seal']['state']['token']['unit'])
        assert old4352['units'] == 4352 and old4352['anchor'] == 'ecaea99a67a1b54d9ccee4e28acf26a51cd735b791e156d34b520fa7a9950ca8'
        assert old4352['proof']['seal']['state'] == s2['state']
        assert old4352['proof']['seal']['state']['token'] == s2['state']['token']
        assert old4352['proof']['rawSHA'] == RAW_END
        # sizes / counts
        assert (len(m2177['files']), len(m2177['dirs']), sum(len(f['chunks']) for f in m2177['files']),
                len({h for f in m2177['files'] for h in f['chunks']}), sum(f['size'] for f in m2177['files'])) == (25, 8, 26, 24, 3579436)
        assert (len(m4352['files']), len(m4352['dirs']), sum(len(f['chunks']) for f in m4352['files']),
                len({h for f in m4352['files'] for h in f['chunks']}), sum(f['size'] for f in m4352['files'])) == (40, 8, 42, 40, 7096050)
        tail = [f['path'] for f in m2177['files'] if f['path'].startswith(('store/writer/units/', 'store/writer/obs/')) and f['path'].endswith('.unit')]
        assert tail == ['store/writer/obs/000000002177.unit', 'store/writer/units/000000002177.unit']
        assert [f['path'] for f in m4352['files'] if f['path'].startswith(('store/writer/units/', 'store/writer/obs/')) and f['path'].endswith('.unit')] == []
        return dict(mid_files=25, end_files=40)
    ck('manifests::structure_chain_state', manifest_structure)

    def latest_object_binding():
        assert lat['unit'] == 4352 and lat['anchor'] == ANCHOR_END and lat['manifestSHA'] == SHA4352
        assert lat['previous'] == SHA2177 and lat['scope'] == 'fixture'
        assert sha_file(ROOT / lat['manifestPath']) == SHA4352
        assert sha_file(ROOT / lat['previousManifestPath']) == SHA2177
        assert lat['manifestPath'] == 'artifacts/D09_I08_ORIGIN144/window_publish/run/4352.json'
        assert lat['previousManifestPath'] == 'artifacts/D09_I08_ORIGIN144/window_publish/run/2177.json'
        end_objs = {h for f in m4352['files'] for h in f['chunks']}
        mid_objs = {h for f in m2177['files'] for h in f['chunks']}
        assert set(lat['objects']) == end_objs
        for h, path in lat['objects'].items():
            assert re.fullmatch('[0-9a-f]{64}', h)
            assert sha_file(ROOT / path) == h
        union = mid_objs | end_objs
        assert len(union) == 44
        assert rec['count'] == 44 and rec['bytes'] == 2847107
        assert rec['commit'] == C_A4
        assert rec['latestChecked'] is True and rec['recoveryAfterEnvironmentLoss'] is True
        assert rec['wallMs'] == 28619 and sum(o['ms'] for o in rec['objects']) == 77449
        rh = {o['hash'] for o in rec['objects']}
        assert len(rh) == 44 and rh == union
        rpath = {o['hash']: o['path'] for o in rec['objects']}
        assert all(lat['objects'][h] == rpath[h] for h in end_objs)
        for o in rec['objects']:
            path = ROOT / o['path']
            b = path.read_bytes()
            assert sha_file(path) == o['hash'] and len(b) == o['bytes']
            gh = subprocess.check_output(['git', '-C', str(ROOT), 'hash-object', '-t', 'blob', '--stdin'], input=b).decode().strip()
            assert gh == o['gitBlob']
            assert gtext('rev-parse', C_A4 + ':' + o['path']) == o['gitBlob']
        return dict(union=44, latest_objects=len(lat['objects']), receipt_bytes=rec['bytes'])
    ck('objects::latest_receipt_git_binding', latest_object_binding)

    def object_reuse_claims():
        rpath = {o['hash']: o['path'] for o in rec['objects']}
        mid_objs = {h for f in m2177['files'] for h in f['chunks']}
        end_objs = {h for f in m4352['files'] for h in f['chunks']}

        def exists_at(commit, h):
            p = subprocess.run(['git', '-C', str(ROOT), 'rev-parse', f'{commit}:{rpath[h]}'],
                               capture_output=True, text=True)
            return p.returncode == 0

        parent_mid = gtext('rev-parse', C_3E + '^')
        added_mid = {h for h in mid_objs if not exists_at(parent_mid, h)}
        assert len(added_mid) == 5 and all(exists_at(C_3E, h) for h in mid_objs)
        assert sum((ROOT / rpath[h]).stat().st_size for h in added_mid) == 679109
        assert sum((ROOT / rpath[h]).stat().st_size for h in mid_objs) == 1090385
        parent_end = gtext('rev-parse', C_A4 + '^')
        added_end = {h for h in end_objs if not exists_at(parent_end, h)}
        assert len(added_end) == 1 and all(exists_at(C_A4, h) for h in end_objs)
        assert sum((ROOT / rpath[h]).stat().st_size for h in added_end) == 826
        assert sum((ROOT / rpath[h]).stat().st_size for h in end_objs) == 2168824
        return dict(mid_new=5, mid_reused=19, mid_cold_bytes=1090385,
                    end_new=1, end_reused=39, end_encoded_bytes=2168824)
    ck('objects::commit_reuse_and_sizes', object_reuse_claims)

    def store_equivalence():
        so = {f['path']: f['sha'] for f in old4352['files'] if f['path'].startswith('store/')}
        sn = {f['path']: f['sha'] for f in m4352['files'] if f['path'].startswith('store/')}
        assert len(so) == len(sn) == 36 and so == sn
        new_only = sorted(set(f['path'] for f in m4352['files']) - set(f['path'] for f in old4352['files']))
        assert new_only == ['seals/000000002177.json']
        return dict(store_files=36, new_extra_file=new_only)
    ck('manifests::old_v3_store_equivalence', store_equivalence)

    # ---------------- resource / host / observed evidence ----------------
    def resource_model():
        t = json.loads((WP / 'end_repack.json').read_bytes())['result']
        N = 1164297
        W = 69632
        ends = list(range(W, N, W)) + [N]
        r = t['rawBytes'] / t['units']
        z = t['encodedBytes'] / t['units']
        seconds = obs['mid']['runSeconds'] + obs['end']['runSeconds']
        calc = dict(fixtureCap=4352, naturalWindow=W, ratio=W / 4352, windowEnds=ends,
                    finalRawLinear=int(r * N), finalEncodedLinear=int(z * N),
                    twoRawPlusEncodedLinear=int((2 * r + z) * N),
                    totalFullColdLinear=int(z * sum(ends)),
                    localHoursLinear=seconds * N / 4080 / 3600,
                    continuousWindowVerified=False, naturalUnits=0)
        for k, v in calc.items():
            if isinstance(v, float):
                assert abs(res[k] - v) < 1e-9 * max(1.0, abs(v)), (k, res[k], v)
            else:
                assert res[k] == v, (k, res[k], v)
        assert res['fixtureCap'] == 4352 and res['naturalWindow'] == 69632 and res['ratio'] == 16.0
        assert res['windowEnds'] == [69632, 139264, 208896, 278528, 348160, 417792, 487424, 557056, 626688,
                                      696320, 765952, 835584, 905216, 974848, 1044480, 1114112, 1164297]
        assert res['workspaceFreeNow'] > 0 and res['previousTmpfsFreeObserved'] == 5088858112
        assert res['continuousWindowVerified'] is False and res['naturalUnits'] == 0
        assert 'Non-upper-bound' in res['caveat']
        assert obs['naturalUnits'] == 0
        assert obs['mid']['commit'].startswith(C_3E) and obs['end']['commit'].startswith(C_A4)
        assert obs['mid']['runSeconds'] == 7.205 and obs['end']['runSeconds'] == 8.279
        assert obs['mid']['newObjects'] == 5 and obs['mid']['newBytes'] == 679109 and obs['mid']['reused'] == 19
        assert obs['mid']['coldObjects'] == 24 and obs['mid']['coldBytes'] == 1090385 and obs['mid']['coldMs'] == 23783
        assert obs['end']['newObjects'] == 1 and obs['end']['newBytes'] == 826 and obs['end']['reused'] == 39
        assert 'available' in obs['status'] and 'authoritative' in obs['status']
        assert 'connector Action failed' in obs['end']['firstColdFailure']
        return dict(localHoursLinear=res['localHoursLinear'], twoRawPlusEncoded=res['twoRawPlusEncodedLinear'])
    ck('resource::linear_model_recompute', resource_model)

    def host_admission_evidence():
        assert host['adapterSHA'] == sha_file(WP / 'publish.py') == ADAPTER_SHA
        assert host['windowIdentity'] == w.identity()
        fz, fs = n.check_freeze_manifest()
        assert host['freezeSHA'] == fs
        ns, patch = n.load_derived_ledger()
        assert host['derived'] == patch
        assert host['python'] == '3.12.16' and host['node'] == 'v24.24.0'
        assert host['naturalUnits'] == 0 and host['fixtureUnits'] == 0
        assert host['continuousWindowVerified'] is False and host['originAuthorityCreated'] is False
        assert host['storageModelBytes'] == res['twoRawPlusEncodedLinear'] == 4377062208
        assert host['root'].startswith('/workspace/') and host['mount'] == {'device': '/dev/vdb', 'filesystem': 'ext4', 'mount': '/workspace'}
        assert host['freeBytesBefore'] == host['freeBytesAfter']
        r = host['reservation']
        assert r['freeBefore'] == r['freeAfterRelease']
        assert 0 <= host['freeBytesBefore'] - r['freeBefore'] <= 1048576
        assert r['requestedBytes'] == 6000000000 and r['allocatedBytes'] == 6000005120 and r['allocatedBytes'] >= r['requestedBytes']
        assert r['freeBefore'] - r['freeDuring'] == r['allocatedBytes'] and r['passed'] is True and r['seconds'] > 0
        hc = host['historicalCopy']
        assert hc['files'] == 40 and hc['bytes'] == 7096050 and hc['sameVolume'] is True and hc['seconds'] > 0
        assert hc['inventory'] == 'da227d32a39aa4bbd939f1726e2cbd95bafc2a2a1393bdc4b87545269005bb14'
        assert len(host['origin']) == 2
        o1, o2 = host['origin']
        assert o1['create'] is True and o2['create'] is False
        assert o1['state'] == o2['state'] and o1['bytes'] == o2['bytes'] == 2079
        assert o1['mro'] == ['Run', 'object'] and o2['mro'] == ['Run', 'object']
        st = o1['state']
        assert st['identity']['run'] == 'I08-origin-v1'
        assert st['identity']['engine'] == '10c503609a61ca57a58d0f824d6472551289b343586d01a0bea3e8bd755459e0'
        assert st['identity']['journal'] == '2cf7519b616f237f00b17b1f22b85324e070682676d48990fa2ebdbd698dfc35'
        assert st['identity']['tape'] == '85d4f67ddd1a48f326b8fd38b3c4855cac41b8ca210f4bd9966347f3cf13cc11'
        assert st['image'] == st['root'] == '86926d72c434fb5a4b561583eb585027e05554fc067ef7c5e22a61cfcb5a1d13'
        t = st['token']
        assert (t['u'], t['a'], t['v'], t['locked']) == (0, 0, 0, False)
        assert t['archive'] == t['unit'] == '0574eb1c510e2a7a169b1b860564ce9f74674bb74d5841918e9fb9aceafbecbb'
        assert st['globals']['tick_cursor'] == 0 and st['globals']['work_remaining'] == 0 and st['globals']['terminal'] == 0
        mr = host['missingAuthorizationReject']
        assert mr['status'] == 1 and 'authorization file missing' in mr['stderr'] and mr['seconds'] > 0
        assert host['freeInodes'] > 0 and host['memoryAvailable'] > 0 and host['seconds'] > 0
        return dict(host_freezeSHA=fs, host_origin_root=st['root'], host_reservation_seconds=r['seconds'])
    ck('host_admission::evidence_internal_consistency', host_admission_evidence)

    def static_sources():
        pub = (WP / 'publish.py').read_text()
        ver = (WP / 'verify.py').read_text()
        rs = (WP / 'resource.py').read_text()
        ha = (WP / 'host_admission.py').read_text()
        for name, src in [('publish.py', pub), ('verify.py', ver), ('resource.py', rs), ('host_admission.py', ha)]:
            assert '.advance(' not in src, name
            assert 'w.run(' not in src, name
            assert 'D09_NATURAL_AUTHORIZATION=' not in src, name
        for s in ["assert mode in ('fixture','origin')", "if mode=='fixture':", 'assert not authfile',
                  'a=n.validate_authorization(authfile)', "v['location']=='local'", "v['windowTicks']==4096",
                  "w.sha(w.ROOT/'science/D09_I08_CONTINUITY/AUDIT.md')==v['reviewSha256']",
                  "v=a['document']['continuityRemoteWindow']", "v['review']=='PASS'",
                  "v['sourceSHA']==w.sha(Path(__file__))",
                  "v['reviewSHA']==w.sha(w.ROOT/'science/D09_I08_REMOTE_WINDOW/AUDIT.md')",
                  "return a['sha256']", "assert not (d/'STOPPED_ERROR').exists()",
                  "assert prev==anchor and w.inventory(d/'store')==q['files']",
                  "assert q['status']==('FIXTURE_END' if mode=='fixture' else 'COMPLETED_EOF') and u==limit",
                  "assert t['a']==(u if terminal else u//272*272) and t['v']==2*u+(t['a']+271)//272",
                  'fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)', 'assert not out.exists() and d not in out.parents',
                  'assert expected==latest and not out.exists()', "assert m['schema']==SCHEMA and m['previous']==previousSHA",
                  'assert objects=={p.name for p in (src/\'objects\').iterdir()}',
                  "identity=json.loads((n.LONG/('origin.json' if mode=='origin' else 'fixture.json')).read_bytes())",
                  "assert not any((d/(DB+x)).exists() for x in ('-wal','-shm','-journal'))",
                  'run=ns[\'Run\'](out/\'store\',mode,False)',
                  "assert w.checkpoint(run)==q['seal']['state']",
                  "assert (d==w.ROOT/'i08-local-authority-v2')==(mode=='origin')"]:
            assert s in pub, s
        for s in ['stale_latest', 'wrong_previous', 'natural_missing_authority', 'corrupt_active_tail',
                  'missing_active_tail', 'missing_tail_at_pack', 'error_stop', 'busy_writer',
                  'wrong_local_anchor', 'naturalUnits']:
            assert s in ver, s
        for s in ['posix_fallocate', 'assert not authority.exists()', 'n.check_freeze_manifest()',
                  'n.load_derived_ledger()', "window.py", 'authorization file missing',
                  "assert not authority.exists() and 'D09_NATURAL_AUTHORIZATION' not in os.environ"]:
            assert s in ha, s
        return dict(sources_scanned=['publish.py', 'verify.py', 'resource.py', 'host_admission.py'])
    ck('sources::static_required_features', static_sources)

    # ---------------- authorization gate probes ----------------
    def auth_probes():
        out = {}
        out['fixture_with_authfile'] = expect_reject(lambda: p.authorized('fixture', '/tmp/whatever'))
        assert out['fixture_with_authfile'].startswith('AssertionError')
        out['bad_mode'] = expect_reject(lambda: p.authorized('bogus', None))
        assert not (ROOT / 'i08-local-authority-v2').exists()
        with tempfile.TemporaryDirectory(prefix='d_remote_window_auth_') as td:
            td = Path(td)
            missing = td / 'missing.json'
            out['origin_missing'] = expect_reject(lambda: p.authorized('origin', str(missing)))
            assert 'authorization file missing' in out['origin_missing']
            bad = td / 'malformed.json'
            bad.write_bytes(b'{')
            out['origin_malformed'] = expect_reject(lambda: p.authorized('origin', str(bad)))
            empty = td / 'empty.json'
            empty.write_bytes(b'{}')
            out['origin_empty'] = expect_reject(lambda: p.authorized('origin', str(empty)))
            assert not (ROOT / 'i08-local-authority-v2').exists()
        env = dict(os.environ)
        env.pop('D09_NATURAL_AUTHORIZATION', None)
        with tempfile.TemporaryDirectory(prefix='d_remote_window_cli_') as td:
            proc = subprocess.run([sys.executable, '-B', str(BASE / 'continuity/window.py'), 'origin',
                                   str(Path(td) / 'missing_cli.json'), 'NEW'],
                                  capture_output=True, text=True, timeout=30, env=env, cwd=ROOT)
            assert proc.returncode != 0 and not (ROOT / 'i08-local-authority-v2').exists()
            assert 'authorization file missing' in proc.stderr
            out['window_cli_missing_authority'] = dict(rc=proc.returncode, stderr_last=proc.stderr.strip().splitlines()[-1][:160])
        assert 'D09_NATURAL_AUTHORIZATION' not in os.environ
        out['fixed_natural_dir_absent'] = not (ROOT / 'i08-local-authority-v2').exists()
        out['remote_audit_doc_preexisting'] = (ROOT / 'science/D09_I08_REMOTE_WINDOW/AUDIT.md').exists()
        return out
    ck('auth::missing_malformed_and_fixture_rejected', auth_probes)

    # ---------------- independent restore / pack / negatives ----------------
    receipt_paths = {o['hash']: ROOT / o['path'] for o in rec['objects']}
    mid_objs = {h for f in m2177['files'] for h in f['chunks']}
    end_objs = {h for f in m4352['files'] for h in f['chunks']}
    results = {}

    with tempfile.TemporaryDirectory(prefix='d_remote_window_') as td:
        td = Path(td)
        src_mid = stage(td / 'src_mid', WP / 'run/2177.json', mid_objs, receipt_paths)
        src_end = stage(td / 'src_end', WP / 'run/4352.json', end_objs, receipt_paths)

        def restore_mid():
            out = td / 'out_mid'
            t0 = time.monotonic()
            proof = p.restore(src_mid, out, SHA2177, SHA2177, RR / 'run/272.json', SHA_OLD272, 'fixture', None)
            sec = time.monotonic() - t0
            assert proof == m2177['proof']
            info = verify_tree(out, m2177, terminal=False)
            assert info['sealStatus'] == 'PAUSED'
            assert info['files'] == 25 and info['units'] == 2177 and info['rawSHA'] == RAW_MID
            assert info['token']['u'] == 2177 and info['token']['a'] == 2176 and info['token']['v'] == 4362
            return dict(seconds=sec, **{k: info[k] for k in ('files', 'units', 'rawSHA', 'token', 'sealStatus', 'storeInventory', 'treeInventory')})
        results['restore_mid'] = ck('restore::mid_2177_from_published_manifest', restore_mid)

        def logical_repack_check(out, pub_manifest, stored, pub_chunk_objs, tdpath):
            r = stored
            out = Path(out)
            new_m = json.loads((out / 'manifest.json').read_bytes())
            got = {x.name: x.read_bytes() for x in (out / 'objects').iterdir()}
            assert set(got) == {h for f in new_m['files'] for h in f['chunks']}
            for h, b in got.items():
                assert hashlib.sha256(b).hexdigest() == h
            for k in pub_manifest:
                if k != 'files':
                    assert pub_manifest[k] == new_m[k], k
            assert [f['path'] for f in pub_manifest['files']] == [f['path'] for f in new_m['files']]
            header_diffs = 0
            patched_ok = 0
            for a, b in zip(pub_manifest['files'], new_m['files']):
                assert a['path'] == b['path'] and a['size'] == b['size'] and a['sha'] == b['sha']
                if a['chunks'] == b['chunks']:
                    for h in a['chunks']:
                        assert got[h] == pub_chunk_objs[h].read_bytes()
                    continue
                assert not a['path'].endswith('.gz'), a['path']
                pub_stream = b''.join(pub_chunk_objs[h].read_bytes() for h in a['chunks'])
                new_stream = b''.join(got[h] for h in b['chunks'])
                assert len(pub_stream) == len(new_stream), a['path']
                assert pub_stream[:9] == new_stream[:9] == b'\x1f\x8b\x08\x00\x00\x00\x00\x00\x02'
                assert pub_stream[10:] == new_stream[10:], a['path']
                assert pub_stream[9] != new_stream[9], a['path']
                assert new_stream[:9] + pub_stream[9:10] + new_stream[10:] == pub_stream
                assert gzip.decompress(new_stream) == gzip.decompress(pub_stream)
                header_diffs += 1
                patched_ok += 1
            byte_equal = (out / 'manifest.json').read_bytes() == J(pub_manifest)
            return dict(byteExactManifest=byte_equal, headerOsByteDifferences=header_diffs,
                        patchedChunksEqualPublished=patched_ok,
                        dHostManifestSHA=w.H((out / 'manifest.json').read_bytes()),
                        hostPython=sys.version.split()[0])

        def repack_mid():
            out = td / 'repack_mid'
            t0 = time.monotonic()
            r = p.pack(td / 'out_mid', out, ANCHOR_MID, 'fixture', RR / 'run/272.json', SHA_OLD272, None)
            sec = time.monotonic() - t0
            stored = json.loads((WP / 'mid_repack.json').read_bytes())['result']
            assert stored['manifestSHA'] == SHA2177 and stored['units'] == 2177 and stored['files'] == 25 and stored['objects'] == 24
            assert stored['encodedBytes'] == 1090385 and stored['rawBytes'] == 3579436
            logical = logical_repack_check(out, m2177, stored, receipt_paths, td)
            assert {k: v for k, v in r.items() if k != 'manifestSHA'} == {k: v for k, v in stored.items() if k != 'manifestSHA'}
            assert r['units'] == 2177 and r['files'] == 25 and r['objects'] == 24
            assert r['encodedBytes'] == 1090385 and r['rawBytes'] == 3579436
            assert r['manifestSHA'] == sha_file(out / 'manifest.json')
            if logical['byteExactManifest']:
                assert r['manifestSHA'] == SHA2177
            return dict(seconds=sec, **r, **logical)
        results['repack_mid'] = ck('pack::mid_2177_logical_repack_and_compressor_identity', repack_mid)

        def restore_end():
            out = td / 'out_end'
            t0 = time.monotonic()
            proof = p.restore(src_end, out, SHA4352, SHA4352, WP / 'run/2177.json', SHA2177, 'fixture', None)
            sec = time.monotonic() - t0
            assert proof == m4352['proof']
            info = verify_tree(out, m4352, terminal=True)
            assert info['sealStatus'] == 'FIXTURE_END'
            assert info['files'] == 40 and info['units'] == 4352 and info['rawSHA'] == RAW_END
            assert info['token']['u'] == 4352 and info['token']['a'] == 4352 and info['token']['v'] == 8720
            assert info['treeInventory'] == host['historicalCopy']['inventory']
            return dict(seconds=sec, **{k: info[k] for k in ('files', 'units', 'rawSHA', 'token', 'sealStatus', 'storeInventory', 'treeInventory')})
        results['restore_end'] = ck('restore::terminal_4352_from_published_manifest', restore_end)

        def repack_end():
            out = td / 'repack_end'
            t0 = time.monotonic()
            r = p.pack(td / 'out_end', out, ANCHOR_END, 'fixture', WP / 'run/2177.json', SHA2177, None)
            sec = time.monotonic() - t0
            stored = json.loads((WP / 'end_repack.json').read_bytes())['result']
            assert stored['manifestSHA'] == SHA4352 and stored['units'] == 4352 and stored['files'] == 40 and stored['objects'] == 40
            assert stored['encodedBytes'] == 2168824 and stored['rawBytes'] == 7096050
            logical = logical_repack_check(out, m4352, stored, receipt_paths, td)
            assert {k: v for k, v in r.items() if k != 'manifestSHA'} == {k: v for k, v in stored.items() if k != 'manifestSHA'}
            assert r['units'] == 4352 and r['files'] == 40 and r['objects'] == 40
            assert r['encodedBytes'] == 2168824 and r['rawBytes'] == 7096050
            assert r['manifestSHA'] == sha_file(out / 'manifest.json')
            if logical['byteExactManifest']:
                assert r['manifestSHA'] == SHA4352
            return dict(seconds=sec, **r, **logical)
        results['repack_end'] = ck('pack::terminal_4352_logical_repack_and_compressor_identity', repack_end)

        def tape_continuity():
            with gzip.open(n.LONG / 'verified.jsonl.gz', 'rb') as f:
                h_all = hashlib.sha256()
                h_pre = hashlib.sha256()
                count = 0
                for line in f:
                    h_all.update(line)
                    if count < 2177:
                        h_pre.update(line)
                    count += 1
            assert count == 4352
            assert h_all.hexdigest() == RAW_END and h_pre.hexdigest() == RAW_MID
            assert results['restore_end']['rawSHA'] == h_all.hexdigest()
            assert results['restore_mid']['rawSHA'] == h_pre.hexdigest()
            return dict(tape_lines=count, tape_full= h_all.hexdigest(), tape_prefix_2177=h_pre.hexdigest())
        ck('continuity::frozen_tape_prefix_and_full_sha', tape_continuity)

        def independent_rejections():
            o = td / 'neg'
            o.mkdir()
            rej = {}
            fixed = ROOT / 'i08-local-authority-v2'

            def probe(name, fn):
                rej[name] = expect_reject(fn)

            probe('stale_latest', lambda: p.restore(src_end, o / 'o1', SHA4352, SHA2177,
                                                    WP / 'run/2177.json', SHA2177, 'fixture', None))
            assert not (o / 'o1').exists()
            probe('wrong_previous_sha', lambda: p.restore(src_end, o / 'o2', SHA4352, SHA4352,
                                                          WP / 'run/2177.json', 'a' * 64, 'fixture', None))
            assert not (o / 'o2').exists()
            probe('wrong_prior_manifest_bytes', lambda: p.restore(src_end, o / 'o3', SHA4352, SHA4352,
                                                                  RR / 'run/272.json', SHA2177, 'fixture', None))
            assert not (o / 'o3').exists()
            probe('natural_missing_authority', lambda: p.restore(src_mid, o / 'o4', SHA2177, SHA2177,
                                                                 RR / 'run/272.json', SHA_OLD272, 'origin', td / 'noauth.json'))
            assert not (o / 'o4').exists() and not fixed.exists()
            probe('fixture_with_authfile', lambda: p.restore(src_mid, o / 'o5', SHA2177, SHA2177,
                                                             RR / 'run/272.json', SHA_OLD272, 'fixture', str(td / 'x')))
            assert not (o / 'o5').exists()
            bad1 = td / 'bad_corrupt'
            shutil.copytree(src_end, bad1)
            victim = next(iter(sorted(end_objs)))
            vp = bad1 / 'objects' / victim
            b = vp.read_bytes()
            vp.write_bytes(bytes([b[0] ^ 1]) + b[1:])
            probe('corrupt_object', lambda: p.restore(bad1, o / 'o6', SHA4352, SHA4352,
                                                      WP / 'run/2177.json', SHA2177, 'fixture', None))
            assert not (o / 'o6').exists()
            bad2 = td / 'bad_missing'
            shutil.copytree(src_end, bad2)
            (bad2 / 'objects' / victim).unlink()
            probe('missing_object', lambda: p.restore(bad2, o / 'o7', SHA4352, SHA4352,
                                                      WP / 'run/2177.json', SHA2177, 'fixture', None))
            assert not (o / 'o7').exists()
            paused1 = td / 'paused_missing_tail'
            shutil.copytree(td / 'out_mid', paused1)
            (paused1 / 'store/writer/units/000000002177.unit').unlink()
            probe('missing_active_tail_at_pack', lambda: p.pack(paused1, o / 'o8', ANCHOR_MID, 'fixture',
                                                                RR / 'run/272.json', SHA_OLD272, None))
            assert not (o / 'o8').exists()
            paused2 = td / 'paused_stopped'
            shutil.copytree(td / 'out_mid', paused2)
            (paused2 / 'STOPPED_ERROR').touch()
            probe('error_stop_check', lambda: p.check(paused2, ANCHOR_MID, 'fixture', ZERO))
            paused3 = td / 'paused_busy'
            shutil.copytree(td / 'out_mid', paused3)
            lf = (paused3 / 'lock').open('rb')
            fcntl.flock(lf, fcntl.LOCK_EX | fcntl.LOCK_NB)
            try:
                probe('busy_writer', lambda: p.pack(paused3, o / 'o10', ANCHOR_MID, 'fixture',
                                                    RR / 'run/272.json', SHA_OLD272, None))
            finally:
                fcntl.flock(lf, fcntl.LOCK_UN)
                lf.close()
            assert not (o / 'o10').exists()
            probe('wrong_local_anchor', lambda: p.pack(td / 'out_mid', o / 'o11', '1' * 64, 'fixture',
                                                       RR / 'run/272.json', SHA_OLD272, None))
            assert not (o / 'o11').exists()
            probe('wrong_expected_previous', lambda: p.pack(td / 'out_mid', o / 'o12', ANCHOR_MID, 'fixture',
                                                            RR / 'run/272.json', 'a' * 64, None))
            assert not (o / 'o12').exists()
            assert not fixed.exists()
            assert all(v for v in rej.values())
            return rej
        results['independent_rejections'] = ck('negative::independent_12_probes', independent_rejections)

        def run_a_verify_py():
            vs = td / 'verify_mid_src'
            vs.mkdir()
            shutil.copyfile(WP / 'run/2177.json', vs / 'manifest.json')
            (vs / 'LATEST.json').write_bytes(git('cat-file', 'blob', f'{C_3E}:artifacts/D09_I08_ORIGIN144/window_publish/LATEST.json'))
            shutil.copyfile(RR / 'run/272.json', vs / 'prior.json')
            (vs / 'objects').mkdir()
            for h in mid_objs:
                shutil.copyfile(receipt_paths[h], vs / 'objects' / h)
            paused = td / 'paused_for_verify'
            shutil.copytree(td / 'out_mid', paused)
            env = dict(os.environ)
            env.pop('D09_NATURAL_AUTHORIZATION', None)
            proc = subprocess.run([sys.executable, '-B', str(WP / 'verify.py'), str(vs), str(paused)],
                                  capture_output=True, text=True, timeout=300, env=env, cwd=WP)
            assert proc.returncode == 0, proc.stderr[-1000:]
            out = json.loads(proc.stdout)
            names = sorted(out['rejections'])
            expected = sorted(['stale_latest', 'wrong_previous', 'natural_missing_authority', 'corrupt_active_tail',
                               'missing_active_tail', 'missing_tail_at_pack', 'error_stop', 'busy_writer',
                               'wrong_local_anchor'])
            assert names == expected and out['naturalUnits'] == 0
            assert sorted(neg['rejections']) == expected and neg['naturalUnits'] == 0
            return dict(rejections=names, naturalUnits=0)
        results['verify_py_rejections'] = ck('negative::a_verify_py_tail_controls_reproduced', run_a_verify_py)

    # ---------------- save ----------------
    out = dict(
        audit='D09_I08_REMOTE_WINDOW independent audit verification',
        head=gtext('rev-parse', 'HEAD'),
        boundCommits=dict(prereg=C_9F, published2177=C_3E, publishedTerminal=C_A4, submitted=C_5C,
                          hostPrereg=C_E5, hostEvidence=C_90),
        checks=checks,
        checkCount=len(checks),
        all_checks_pass=all(c['ok'] for c in checks),
        naturalUnits=0,
        originRootAdvancement=0,
        naturalAuthorizationIssued=False,
        execution='NOT_AUTHORIZED',
        results=results,
        observedEvidenceNotIndependentlyVerifiable=[
            'mid/end local runSeconds 7.205/8.279 and cold 23.783s tool-observed only; original local receipts lost after host switch',
            'host_admission /workspace ext4 freeBytes/memory/missing-auth timing are A-local observations; internal arithmetic and hashes validated',
            'recovery_receipt wallMs 28.619s tool transcript; object bytes/hashes/git blobs independently bound at commit a4d6eb23',
            'earlier local adapter source identity not persisted remotely; current source 0c8173bd matches byte-exact repacks from published manifests',
        ],
    )
    path = SELF / 'audit_verified.json'
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + '\n')
    print(json.dumps(dict(checks=len(checks), all_checks_pass=out['all_checks_pass'], output=str(path)), ensure_ascii=False))


if __name__ == '__main__':
    try:
        main()
    except BaseException:
        traceback.print_exc()
        try:
            (SELF / 'audit_verified.json').write_text(json.dumps(
                dict(checks=checks, checkCount=len(checks), all_checks_pass=False, error=traceback.format_exc()),
                ensure_ascii=False, indent=2, sort_keys=True) + '\n')
        except BaseException:
            pass
        sys.exit(1)
