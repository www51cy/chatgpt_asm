"""Minimal real regression entry constructed from the original M7-T-G run_locked.

Construction + original-artifact qualification + zero-advance actual measurement
only.  The real 204-unit entry (`run`) is gated by a new, not-yet-existing
authorization and is NOT executed here; no approval is created.

Design:
  * real M7-T-G frozen stack (closure -> integrated/recovering/Tail) in the same
    privilege domain, real authority DB/worker/confirmation/recovery paths;
  * candidate is an independent derived class replacing only effective
    Tail._obs_complete with the frozen bounded packed-observation fallback;
  * the sealed 204 future original unit AND observation bytes from the
    m7tg_2448 archive are read-only comparison material only: never written
    into work, never provided to the engine or worker, never used as tail input;
    the old reference144.js generation call is not used;
  * after each real advance, actual spool unit bytes AND actual writer/obs bytes
    are compared byte-for-byte with the sealed reference BEFORE confirmUnit;
  * original start/failure/archive/reclaim/publish/observation/original/recovery
    obligations, markers and durable records are preserved;
  * full timing includes external inventory/preserved, lock measurement and I/O.
"""
import fcntl, gzip, hashlib, importlib.util, json, os, resource, shutil, socket, sqlite3, struct, sys, tempfile, time
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
ARTIFACTS = REPO / 'artifacts'
PREREG = ARTIFACTS / 'D09_M7_TAIL_ADMISSION_PREREG'
PKG = PREREG / 'm7tg_2448'
EVIDENCE = PREREG / 'live132_tf2'
DEPS = Path('/tmp/d09_m7te_audit')
M5 = DEPS / 'm5'
SOURCE_DIR = Path('/tmp/asm_ext_host_tf2_20261217/work132')
CAND_PATH = HERE.parent / 'integration' / 'active_obs' / 'live_obs_batch.py'

H = lambda b: hashlib.sha256(b).hexdigest()
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':')).encode()

IO = {'file_read_bytes': 0, 'file_read_calls': 0, 'pread_calls': 0, 'pread_bytes': 0}


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def filehash(p, count=True):
    p = Path(p)
    h = hashlib.sha256()
    with p.open('rb') as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            if count:
                IO['file_read_bytes'] += len(b)
                IO['file_read_calls'] += 1
            h.update(b)
    return h.hexdigest()


def readfile(p):
    b = Path(p).read_bytes()
    IO['file_read_bytes'] += len(b)
    IO['file_read_calls'] += 1
    return b


DEP_PINS = {
    'm7tc/closure.py': 'c8893a78a6044180bfe99d5807dee1a8743cc501aa6d0f6fdaebf5588ec7f9cd',
    'm7tc/resume.py': '340c996a63374746d5b73559d69c5382dadf18e0c1afb86dc7ea2d036a6c2628',
    'm7tail/tail.py': 'e1b23cdf870be02eb3db2d416d620863181844f14700dfd6876a5ac0ea0f0552',
    'm7integration/integrate.py': '9d3d5da6a4dc7378e475ebdf9d762e4cbafe167ae8e86118aa337196efda8203',
    'm7recovery/recover.py': 'b8d69dcbd363a7b4e57e43576fcb7c68bccbef906a2d44ed1c60dfc8d0e44d23',
    'm5/engineering/d09/m3/m3.py': '2a266a303923baba9f300187f1c196fae3305ff89c50c84bb3e92f02995e8d1c',
    'm5/engineering/d09/m3/store.py': '39d8d3e5ae835972782791ff68b70725bf3f2f8f3ce947ae468f484c21cdcc03',
    'm5/engineering/d09/multi/controller.py': '64f29e4ab5102d81734131dd4235ed6d416cadac3d04614006fefb1d3f5867f5',
    'm5/engineering/d09/authority.py': 'b7a63ddef61466e1ef6979e5598d7509da853783434f72f4fa3509043cba10a0',
    'm5/engineering/d09/m5/extend.py': 'add479771b1c257a6ef1b3ac5b4c7bd4a4c05f15787f02604409e04f5ba48726',
    'm7tg/continue2244.py': '0b934ead5778346df56a04d1acda54917b28b3609c02ad0f01f86db6a0d1634b',
    'm5/run/integrated/authority/ledger.db': 'a5e78b405bc3c2c98d0f97eb9fff9d0104e10e0b660e04ce04a5a98bdbfb8931',
}
CAND_SHA = 'a5d9f501235d907e57b6f7186ea11232a4be3f172b3a9514d24cf919ec420c78'

TREE_PINS = {
    'deps': {'counts': {'files': 5169, 'dirs': 63, 'symlinks': 0, 'bytes': 525598155, 'pycache_dirs': 12},
             'tree_sha256': '0b35ad0a77696fd15a47906e50836f00ebae2a60e5c85daeb74d4f66e24909fb'},
    'source_2244': {'counts': {'files': 2360, 'dirs': 11, 'symlinks': 0, 'bytes': 244373512, 'pycache_dirs': 0},
                    'tree_sha256': '0f07d42b04dd307f916d0425b9f91fe02c4a63d2a028cd970c8c9c889204008c'},
    'evidence': {'counts': {'files': 51, 'dirs': 8, 'symlinks': 0, 'bytes': 949067, 'pycache_dirs': 0},
                 'tree_sha256': '4b910fbf7ab363f7ffc588563cabf92a4fdced1cce7f1ec8f0db88edb7dcf4be'},
    'reference_package': {'counts': {'files': 522, 'dirs': 10, 'symlinks': 0, 'bytes': 9187342, 'pycache_dirs': 0},
                          'tree_sha256': '04683034ed3812501dcddfdc89db9c27e6d98adb7e5d1fea96ad143e2e699a7f'},
}

START = 2244
END = 2448
INV = '9c6bc8b719b01aba21cf75e83d4fdc04cdcbbf0200fdeb10019831f86c5daeb2'
EV_INV_GZ_SHA = '7229316b359be8db03dd3d64b67f96c75307b5b2d215b8f62f1286b0722a6619'
DB = '81aa9e4ecf69121fc76828f884d5ee9b41fbc0ab5f8d9ec504526c75c70356e0'
PRIOR = '0682a458a080de5359913deda494533ba71911621718af4c3c7e212eed191bba'
G8_DIGEST = '6d474ed24b26bab8d9508ed2d236d09b0aa8bfa8f2939d8457b4afab28cbe4fa'
SOURCE_COMMIT = 'eb8ef9dd2b7301df1a797062457c0a07b113ad1a'
CUT = 'b086ff19a00683a165cf6e160cc8022d82dd7998ff290502f8571db15f7ea286'
TERMINAL = 'cc3b31bfb317a13a936ae15a2784339c5abebb71667ea2a689f8fd0efe008b52'
CLOSURE = DEP_PINS['m7tc/closure.py']
RESUME = DEP_PINS['m7tc/resume.py']
M5_ROOT_DB = DEP_PINS['m5/run/integrated/authority/ledger.db']

RAW_SHA = '2771cd312279fabb8b6e108567a105aa9dc9ae8d500f59d9211b548e131f754a'
PKG_TERMINAL_SHA = 'ed328bd3d59de6af9821807e929cefa814ddbc56e32b06dabc6c9c9bae485888'
PKG_INV_GZ_SHA = '55da1c350ea89f39265418264aad1c4a6c19ab3b3fbb4bfe6c0be068ec56046d'
PKG_INV_RAW_SHA = '3b2efde54b0fc4224cfa6a5c4678daec2cb67644b6de59ac7a1f3dd622ef95b9'
PKG_RAW_TOTAL_BYTES = 55377845
PKG_PAIR_AGG = '4018e71f0bd774e60b683aae10b640637ff0a6493d4aed1745c78b959553a920'
PKG_APPROVAL_SHA = 'dce33c7d30b05996799be51976cb4c54899ab3c645f1a21d7b0e57f526729ac1'
PKG_DB = 'b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69'
PKG_TOKEN = {
    'u': 2448, 'a': 2448, 'v': 5040, 'locked': False,
    'unit': '9af729c8b918b137bceed1ba5e33d15e2a2f2d953a76bdbacf6a2a29d4f68331',
    'archive': '395b8d6c52ff70f8049408c43f177af81bc1ed9e37269f50c97ef5de0e27600d',
}
PKG_HEAD = {'index': 2448, 'digest': '9af729c8b918b137bceed1ba5e33d15e2a2f2d953a76bdbacf6a2a29d4f68331',
            'state': '758521de23b4865ecf3ecbc799fb4779c02bd0864047dc36caab3d91abe744a2'}
SOURCE_TOKEN = {
    'u': 2244, 'a': 2244, 'v': 4620, 'locked': False,
    'unit': '6f36b002d8c1b2bc9ab95f73e89c9fb2c840842461ae02354036da1a19c87d44',
    'archive': '6968f45d48d3ea5a41939a4fa1b098838646e8067e1bdde90a181fda9c999e79',
}
SOURCE_HEAD = {'index': 2244, 'digest': '6f36b002d8c1b2bc9ab95f73e89c9fb2c842461ae02354036da1a19c87d44',
               'state': 'fd632d960a7a57e0393f355051e03533d47b3d7963cfcb1d27630f02e8b3ea70'}
SOURCE_HEAD['digest'] = SOURCE_TOKEN['unit']


def token(t):
    return (t['u'], t['a'], t['v'])


def boundary(u):
    return (u, u, 2 * u + u // 17)


def tree_info(root):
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
            b = readfile(p)
            total += len(b)
            files[rel] = H(b)
            digest.update(rel.encode() + b'\0' + files[rel].encode() + b'\n')
    return {
        'files': files, 'dirs': sorted(dirs), 'symlinks': syms,
        'counts': {'files': len(files), 'dirs': len(dirs), 'symlinks': len(syms),
                   'bytes': total, 'pycache_dirs': pycache},
        'tree_sha256': digest.hexdigest(),
    }


def info_summary(info):
    return {'counts': info['counts'], 'tree_sha256': info['tree_sha256']}


def inv(q):
    return {str(f.relative_to(q)): filehash(f) for f in sorted(Path(q).rglob('*')) if f.is_file()}


def dirs(q):
    return sorted(str(f.relative_to(q)) for f in Path(q).rglob('*') if f.is_dir())


def ro(q):
    return sqlite3.connect((Path(q) / 'integrated/authority/ledger.db').as_uri() + '?mode=ro&immutable=1', uri=True)


class PreadCounter:
    def __init__(self):
        self.calls = 0
        self.bytes = 0
        self.orig = None

    def __enter__(self):
        self.orig = os.pread

        def wrapped(fd, n, off):
            self.calls += 1
            b = self.orig(fd, n, off)
            self.bytes += len(b)
            IO['pread_calls'] += 1
            IO['pread_bytes'] += len(b)
            return b

        os.pread = wrapped
        return self

    def __exit__(self, *a):
        os.pread = self.orig
        return False


def measure(a, pc, timing, key, fn):
    c0 = a.seals.checks
    p0, b0 = pc.calls, pc.bytes
    t0 = time.perf_counter()
    try:
        val = fn()
        rec = {'ok': True, 'value': val}
    except Exception as e:
        rec = {'ok': False, 'error_type': type(e).__name__, 'error': str(e)}
    timing[key] = time.perf_counter() - t0
    rec['pread_calls'] = pc.calls - p0
    rec['pread_bytes'] = pc.bytes - b0
    rec['lease_checks'] = a.seals.checks - c0
    return rec


class Reference:
    def __init__(self, units, obs, refs):
        self._units = units
        self._obs = obs
        self._refs = refs

    def tick(self, t):
        return self._refs[t]

    def unit(self, i):
        return self._units[i]

    def obs(self, i):
        return self._obs[i]

    def compare(self, i, unit_bytes, obs_bytes):
        need(unit_bytes == self._units[i], 'sealed reference disagreement: unit ' + str(i))
        need(obs_bytes == self._obs[i], 'sealed reference disagreement: observation ' + str(i))


# ---- dependency / candidate loading ----

def load_deps():
    pins = {rel: filehash(DEPS / rel) for rel in DEP_PINS}
    need(pins == DEP_PINS, 'dependency pin mismatch')
    need(filehash(CAND_PATH) == CAND_SHA, 'candidate pin mismatch')
    if str(DEPS / 'm7tc') not in sys.path:
        sys.path.insert(0, str(DEPS / 'm7tc'))
    global c, p, batch
    import closure as c
    p = c.t.p
    spec = importlib.util.spec_from_file_location('live_obs_batch_frozen', CAND_PATH)
    batch = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(batch)
    need(filehash(CAND_PATH) == CAND_SHA and filehash(DEPS / 'm7tc/closure.py') == CLOSURE, 'pins after import')
    return pins


def construct_candidate(allow):
    global m, base_cls, cand_cls
    resource.setrlimit(resource.RLIMIT_NOFILE, (512, resource.getrlimit(resource.RLIMIT_NOFILE)[1]))
    if str(M5 / 'design') not in sys.path:
        sys.path.insert(0, str(M5 / 'design'))
    m, base, before, after = c.configure(M5, allow_advance=allow)
    m.reset()
    c.check(m, base)
    wrong = None
    try:
        batch.build_for_resident(m, type('WrongTail', (base,), {'_obs_complete': lambda self: True}))
    except ValueError as e:
        wrong = str(e)
    else:
        raise ValueError('wrong effective method accepted')
    cand_fn = batch.build_for_resident(m, base)
    Cand = type('CandidateObsTail', (base,), {'_obs_complete': cand_fn})
    need(Cand.__mro__ == (Cand,) + base.__mro__, 'derived mro changed')
    need({k for k in Cand.__dict__ if not k.startswith('__')} == {'_obs_complete'}, 'candidate extra changes')
    for owner in base.__mro__:
        for name in owner.__dict__:
            if name.startswith('__') or name == '_obs_complete':
                continue
            need(getattr(Cand, name) is getattr(base, name), 'effective member changed ' + name)
    og = base._obs_complete.__globals__
    cg = cand_fn.__globals__
    extra = sorted(set(cg) - set(og))
    missing = sorted(set(og) - set(cg))
    changed = sorted(k for k in og if k in cg and k != '_obs_complete' and not (cg[k] is og[k] or cg[k] == og[k]))
    need(extra == ['packed_verify'] and not missing and not changed and cg.get('_obs_complete') is cand_fn,
         'candidate globals changed')
    need(cg['packed_verify'] is batch.packed_verify, 'packed_verify identity')
    c.check(m, Cand)
    base_cls, cand_cls = base, Cand
    return {
        'derived_mro': [x.__name__ for x in Cand.__mro__],
        'only_effective_replacement': '_obs_complete',
        'base_members_identical': True,
        'globals_added_only': ['packed_verify'],
        'wrong_effective_method_rejected': wrong,
        'configure_snapshot_before': before,
        'configure_snapshot_after': after,
        'c_check_candidate': True,
    }


# ---- original source qualification (same obligations as M7-T-G continue2244) ----

def source_check(source, evidence, timing):
    source = Path(source)
    evidence = Path(evidence)
    t0 = time.perf_counter()
    raw = gzip.decompress(readfile(evidence / 'state/work132_inventory.json.gz'))
    need(H(raw) == INV, 'source inventory identity')
    x = json.loads(raw)
    need(len(x['files']) == 2360, 'source inventory count')
    need(inv(source) == x['files'], 'source exact inventory')
    need(dirs(source) == x['dirs'], 'source directories')
    timing['source_inventory_inv_s'] = time.perf_counter() - t0
    t0 = time.perf_counter()
    need(filehash(evidence / 'state/work132_inventory.json.gz') == EV_INV_GZ_SHA, 'evidence inventory gz pin')
    need(filehash(source / 'integrated/authority/ledger.db') == DB, 'source DB identity')
    need(filehash(source / 'TF_CUT-5.json') == CUT and filehash(evidence / 'state/terminal_check.json') == TERMINAL,
         'source cut identity')
    cut = json.loads(readfile(source / 'TF_CUT-5.json'))
    terminal = json.loads(readfile(evidence / 'state/terminal_check.json'))
    r = dict(final=terminal['terminal_token_full'], head=cut['head'])
    need(tuple(cut['final']) == boundary(START) == token(r['final']) and cut['new_advances'] == 0 and
         r['head']['index'] == START and r['head']['digest'] == r['final']['unit'], 'closure result')
    for name in ('IN_PROGRESS.json', 'TAIL_IN_PROGRESS.json'):
        need((source / name).is_file(), 'inherited marker ' + name)
    need(not any((source / n).exists() for n in ('TF_IN_PROGRESS.json', 'TF_FAILURE.json',
                                                  'TG_IN_PROGRESS.json', 'TG_FAILURE.json', 'TG_ORIGIN.json')),
         'inherited stop identity')
    need(filehash(DEPS / 'm7tc/closure.py') == CLOSURE and filehash(DEPS / 'm7tc/resume.py') == RESUME and
         filehash(M5 / 'run/integrated/authority/ledger.db') == M5_ROOT_DB, 'frozen dependencies')
    need(shutil.disk_usage(DEPS).free >= 12 * 1024 ** 3 and
         resource.getrlimit(resource.RLIMIT_NOFILE)[1] >= 512, 'resource guard')
    timing['source_pin_and_markers_s'] = time.perf_counter() - t0
    return x, r


def preserved(source, work, x, a=None, published=False):
    need(inv(source) == x['files'] and dirs(source) == x['dirs'], 'source changed')
    for n, h in x['files'].items():
        if n == 'integrated/authority/ledger.db':
            continue
        f = work / n
        if f.is_file():
            need(filehash(f) == h, 'inherited ' + n)
        else:
            prefix = 'integrated/writer/'
            need(published and a is not None and n.startswith(prefix) and n[len(prefix):] in p.names(8),
                 'unexpected missing ' + n)
            need(a.reader.packed(f) and H(a.reader.read(f)) == h, 'packed original ' + n)


# ---- sealed reference package verification (read-only) ----

def reference_check(pkg, source_head, timing):
    pkg = Path(pkg)
    t0 = time.perf_counter()
    need(filehash(pkg / 'RAW_SHA256SUMS') == RAW_SHA, 'RAW_SHA256SUMS pin')
    need(filehash(pkg / 'state/terminal_check.json') == PKG_TERMINAL_SHA, 'package terminal pin')
    need(filehash(pkg / 'state/work_inventory.json.gz') == PKG_INV_GZ_SHA, 'package inventory gz pin')
    lines = readfile(pkg / 'RAW_SHA256SUMS').decode().splitlines()
    need(len(lines) == 460, 'raw entry count')
    names = []
    raw_sums = {}
    for line in lines:
        d, n = line.split('  ', 1)
        need(len(d) == 64 and n not in raw_sums, 'raw manifest line')
        names.append(n)
        raw_sums[n] = d
    delta_files = sorted(str(q.relative_to(pkg / 'delta')) for q in (pkg / 'delta').rglob('*') if q.is_file())
    need(len(delta_files) == 460 and set(delta_files) == {n + '.gz' for n in names}, 'delta file set')
    raw = {}
    total = 0
    for n in names:
        pth = pkg / 'delta' / (n + '.gz')
        with gzip.open(pth, 'rb') as f:
            h = hashlib.sha256()
            chunks = []
            while True:
                b = f.read(1 << 20)
                if not b:
                    break
                h.update(b)
                total += len(b)
                if n != 'integrated/packs/group-08.pack':
                    chunks.append(b)
        need(h.hexdigest() == raw_sums[n], 'raw digest ' + n)
        if n != 'integrated/packs/group-08.pack':
            raw[n] = b''.join(chunks)
    need(total == PKG_RAW_TOTAL_BYTES, 'raw total bytes')
    c = Counter()
    for n in names:
        if n.startswith('plain/'):
            c['plain'] += 1
        elif n.startswith('integrated/writer/obs/'):
            c['obs'] += 1
        elif n.startswith('integrated/writer/segments/'):
            c['segments'] += 1
        elif n.startswith('tg-reference-'):
            c['references'] += 1
        elif n.startswith('tg-tick-'):
            c['ticks'] += 1
        elif n == 'tg-operations.jsonl':
            c['operations'] += 1
        elif n == 'TG_ORIGIN.json':
            c['origin'] += 1
    need(c == {'plain': 204, 'obs': 204, 'segments': 24, 'references': 12, 'ticks': 12,
               'operations': 1, 'origin': 1}, 'raw category counts')
    timing['reference_raw_read_hash_s'] = time.perf_counter() - t0

    t0 = time.perf_counter()
    tc = json.loads(raw['state/terminal_check.json']) if 'state/terminal_check.json' in raw else json.loads(
        readfile(pkg / 'state/terminal_check.json'))
    inv_raw = gzip.decompress(readfile(pkg / 'state/work_inventory.json.gz'))
    need(H(inv_raw) == PKG_INV_RAW_SHA, 'package inventory raw pin')
    tinv = json.loads(inv_raw)
    need(len(tinv['files']) == 2515 and len(tinv['dirs']) == 11, 'package inventory counts')
    need(tc['raw_sha256sums_hashes'] == raw_sums, 'terminal raw map')
    need(tc['terminal_files'] == 2515 and tc['terminal_dirs'] == 11, 'terminal counts fields')
    need(tc['db_sha256'] == PKG_DB and tc['source_db_sha256'] == DB and tc['db_integrity'] == 'ok', 'terminal db pin')
    need(tc['runs'] == {'u': 2448, 'a': 2448, 'rev': 5040}, 'terminal runs')
    need(tc['counts'] == {'units': 2449, 'issued': 2448, 'obs': 2448, 'archives': 145,
                          'requests': 5040, 'publication': 2, 'conflicts': 0}, 'terminal counts')
    need(tc['new_advances'] == 204 and tc['new_reference'] == 204 and tc['new_authority_transactions'] == 420 and
         tc['new_archives'] == 12 and tc['new_publication_groups'] == [8] and
         tc['new_obs_from_pack'] == 204 and tc['new_observed_units'] == 204 and
         tc['new_segments_from_pack'] == 12 and tc['trusted_pack_leases_final'] == 9 and
         tc['original_inventory_sha256'] == INV and tc['approval_sha256'] == PKG_APPROVAL_SHA, 'terminal fields')
    need(tc['last_unit'] == {'i': 2448, 'h': PKG_HEAD['digest'], 'z': PKG_HEAD['state'], 'rev': 5038}, 'last unit')
    need(tc['last_archive'] == {'i': 2448, 'h': PKG_TOKEN['archive'], 'rev': 5040}, 'last archive')
    need(tc['last_request']['id'] == 'confirmArchive-2448' and
         tc['last_request']['result']['token'] == PKG_TOKEN, 'last request')
    pub = tc['publication']
    need(len(pub) == 2 and pub[0] == {'g': 7, 'digest': PRIOR} and
         pub[1]['g'] == 8 and pub[1]['digest'] == G8_DIGEST and
         pub[1]['pack_sha256'] == raw_sums['integrated/packs/group-08.pack'], 'publication fields')
    matched_inv = sum(1 for n in names if tinv['files'].get(n) == raw_sums[n])
    unmatched = sorted(n for n in names if tinv['files'].get(n) != raw_sums[n])
    need(matched_inv == 232 and unmatched == sorted(n for n in names if n.startswith('integrated/writer/obs/') or
                                                   n.startswith('integrated/writer/segments/')),
         'package raw/inventory binding')
    timing['reference_metadata_s'] = time.perf_counter() - t0

    t0 = time.perf_counter()
    units = {}
    obs = {}
    for i in range(2245, 2449):
        un = f'plain/{i:012d}.unit'
        on = f'integrated/writer/obs/{i:012d}.unit'
        need(un in raw and on in raw, 'reference member ' + str(i))
        ub = raw[un]
        ob = raw[on]
        x = json.loads(ub)
        z = json.loads(ob)
        need(J(x) + b'\n' == ub, 'canonical plain ' + str(i))
        need(J(z) == ob, 'canonical obs ' + str(i))
        need(x['index'] == i and z['index'] == i, 'index field ' + str(i))
        units[i] = ub
        obs[i] = ob
    pairs = [[i, H(units[i]), H(obs[i])] for i in range(2245, 2449)]
    need(H(J(pairs)) == PKG_PAIR_AGG, 'sealed pair aggregate')
    db_raw = raw['integrated/authority/ledger.db']
    need(H(db_raw) == PKG_DB, 'sealed db pin')
    with tempfile.TemporaryDirectory(prefix='d09-rg-refdb-') as td:
        dbp = Path(td) / 'terminal.db'
        dbp.write_bytes(db_raw)
        con = sqlite3.connect(dbp.resolve().as_uri() + '?mode=ro&immutable=1', uri=True)
        try:
            need(con.execute('pragma integrity_check').fetchone() == ('ok',), 'sealed db integrity')
            need(con.execute('select count(*) from units').fetchone() == (2449,), 'db units')
            need(con.execute('select u,a,rev from runs').fetchone() == (2448, 2448, 5040), 'db runs')
            pr = con.execute('select g,digest from publication order by g').fetchall()
            need(pr == [(7, PRIOR), (8, G8_DIGEST)], 'db publications')
            need(con.execute('select * from publication_base').fetchall() ==
                 [(6, '0d6d0bbaf1715db8f7c6d70964e7fbf37378892d001225bbfada22a4bdabdf5f')], 'db publication base')
            prev_digest = source_head['digest']
            prev_state = source_head['state']
            for i in range(2245, 2449):
                x = json.loads(units[i])
                need(x['prev'] == prev_digest and x['before'] == prev_state, 'plain chain ' + str(i))
                need(con.execute('select h,b,z from units where i=?', (i,)).fetchone() ==
                     (H(units[i]), x['before'], x['after']), 'units binding ' + str(i))
                need(con.execute('select h,unit from obs where i=?', (i,)).fetchone() ==
                     (H(obs[i]), H(units[i])), 'obs binding ' + str(i))
                need(con.execute('select unit,side from issued where i=?', (i,)).fetchone() ==
                     (H(units[i]), H(obs[i])), 'issued binding ' + str(i))
                prev_digest = H(units[i])
                prev_state = x['after']
            need(prev_digest == PKG_HEAD['digest'] and prev_state == PKG_HEAD['state'], 'terminal head chain')
            need(con.execute('select u,a,rev from runs').fetchone() == (2448, 2448, 5040), 'db runs final')
        finally:
            con.close()
    timing['reference_chain_and_db_s'] = time.perf_counter() - t0

    t0 = time.perf_counter()
    refs = {}
    prev = source_head
    for tick in range(133, 145):
        ref = json.loads(raw[f'tg-reference-{tick}.json'])
        need(ref['advances'] == 17 and ref['before'] == prev, 'reference origin ' + str(tick))
        first = 2244 + (tick - 133) * 17 + 1
        last = first + 16
        xlast = json.loads(units[last])
        head = {'index': last, 'digest': H(units[last]), 'state': xlast['after']}
        need(ref['head'] == head, 'reference head ' + str(tick))
        refs[tick] = ref
        prev = head
    need(prev == PKG_HEAD, 'reference terminal head')
    need(json.loads(raw['tg-reference-144.json'])['head'] == PKG_HEAD and
         refs[133]['before'] == source_head, 'reference endpoints')
    need('TG_ORIGIN.json' in raw, 'origin presence')
    ops = [json.loads(l) for l in raw['tg-operations.jsonl'].splitlines()]
    need(len(ops) == 650, 'operations count')
    expected_ops = []
    for i in range(2245, 2449):
        expected_ops.extend([('advance', i), ('confirmUnit', i), ('observe', i)])
        if i % 17 == 0:
            expected_ops.extend([('packSegment', i), ('confirmArchive', i), ('reclaim', i)])
    expected_ops.extend([('finish', 0), ('publish', None)])
    need([(o['op'], o.get('i')) for o in ops] == expected_ops, 'operations order')
    for o in ops:
        if o['op'] == 'advance':
            need(o['result']['status'] == 'PENDING_CONFIRM', 'advance status')
        elif o['op'] == 'confirmUnit':
            need(o['result']['status'] == 'OBSERVATION_INCOMPLETE', 'confirm status')
        elif o['op'] == 'observe':
            need(o['result']['status'] == ('BUDGET_END' if o['i'] == 2448 else 'READY'), 'observe status')
        elif o['op'] == 'publish':
            need(o['commit'] == G8_DIGEST, 'publish commit')
        elif o['op'] == 'finish':
            need(o['result']['status'] == 'BUDGET_END' and o['result']['token'] == PKG_TOKEN, 'finish result')
    timing['reference_ticks_ops_s'] = time.perf_counter() - t0
    summary = {
        'raw_entries': len(names), 'raw_total_bytes': total,
        'raw_category_counts': dict(sorted(c.items())),
        'raw_sha256sums_sha256': RAW_SHA,
        'terminal_check_sha256': PKG_TERMINAL_SHA,
        'inventory_gz_sha256': PKG_INV_GZ_SHA,
        'inventory_raw_sha256': PKG_INV_RAW_SHA,
        'terminal_inventory': {'files': 2515, 'dirs': 11},
        'terminal_db_sha256': PKG_DB,
        'terminal_counts': tc['counts'],
        'terminal_token': PKG_TOKEN,
        'terminal_head': PKG_HEAD,
        'publication': [{'g': 7, 'digest': PRIOR}, {'g': 8, 'digest': G8_DIGEST}],
        'sealed_reference_units': 204, 'sealed_reference_observations': 204,
        'paired_aggregate_sha256': PKG_PAIR_AGG,
        'sealed_plain_obs_chain_to_terminal_head': True,
        'sealed_db_units_obs_issued_bindings': 204,
        'reference_ticks': 12, 'references_chain_origin_head': True,
        'operations_lines': 650, 'operations_order_and_statuses': True,
        'raw_inventory_hash_matches': matched_inv,
    }
    reference = Reference(units, obs, refs)
    reference.ops = {(o['op'],o.get('i')):o for o in ops}
    reference.segments = {n:b for n,b in raw.items() if n.startswith('integrated/writer/segments/')}
    return reference, summary


# ---- gate: new authorization required; old/absent approval never authorizes ----

def prefix_identity(names, u, tick):
    # Only the original reference prefix exists on disk. Authenticated history
    # beyond START lives in the actual writer and is checked after cold recovery.
    need(133 <= tick <= 144 and u == 17*(tick-1), 'start boundary')
    need(set(names) == {f'{i:012d}.unit' for i in range(1,START+1)}, 'plain prefix inventory')


def check_receipt(row, op, i, result):
    tag = {'confirmUnit':'unit','observe':'obs','confirmArchive':'archive'}[op]
    receipt = result['receipt']
    need(row == (tag, f'{op}-{i}', receipt['request'], J(receipt)) and
         receipt['token'] == result['token'] and receipt['i']==i and receipt['status']=='OK',
         'actual authority receipt disagreement')


def compare_operation(expected, obj):
    need(J(expected)==J(obj), 'sealed operation disagreement')


def segment_check(writer, i, expected):
    for ext in ('.json','.jsonl.gz'):
        rel = f'segments/{i-16:012d}-{i:012d}'+ext
        need((writer / rel).read_bytes()==expected['integrated/writer/'+rel], 'sealed segment disagreement')


def sample_cost():
    usage = resource.getrusage(resource.RUSAGE_SELF)
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    io = {k:int(v) for k,v in (line.split(':') for line in Path('/proc/self/io').read_text().splitlines())}
    return dict(wall_ns=time.perf_counter_ns(), driver_cpu_ns=time.process_time_ns(),
                driver_maxrss_kib=usage.ru_maxrss, child_maxrss_kib=children.ru_maxrss, proc_io=io)


def gate(approval):
    approval = Path(approval)
    need(approval.is_file(), 'NO_NEW_AUTHORIZATION')
    a = json.loads(readfile(approval))
    need(a.get('decision') == 'A_MINIMAL_REAL_REGRESSION_204_AFTER_D_READY' and
         a.get('range') == [2245, 2448] and a.get('source_commit') == SOURCE_COMMIT and
         a.get('authorized_host') == 'd282-run' and a.get('start_db_sha256') == DB and
         a.get('inventory_sha256') == INV and a.get('root') == p.ROOT and
         a.get('prior') == PRIOR and a.get('reference_package_sha256') == RAW_SHA and
         a.get('candidate_sha256') == CAND_SHA, 'NO_NEW_AUTHORIZATION')
    need(all(isinstance(a.get(k), str) and len(a[k]) == 40 and all(ch in '0123456789abcdef' for ch in a[k])
             for k in ('frozen_commit', 'closure_d_commit', 'd_review_commit', 'a_authorization_commit')),
         'commit identity')
    need(a.get('sha256') == {'regression_v2.py': filehash(Path(__file__)),
                             'live_obs_batch.py': CAND_SHA,
                             'closure.py': CLOSURE, 'resume.py': RESUME}, 'frozen source mismatch')
    return filehash(approval)


# ---- minimal real regression entry (construction only; not executed here) ----

def log(path, obj):
    with Path(path).open('a') as f:
        f.write(json.dumps(obj, separators=(',', ':')) + '\n')
        f.flush()
        os.fsync(f.fileno())


def run(source, evidence, pkg, work, approval, tick, timing=None):
    if timing is None:
        timing = {}
    if 'c' not in globals():
        load_deps()
    ah = gate(approval)
    need(133 <= tick <= 144, 'tick range')
    need(socket.gethostname() == 'd282-run', 'qualified host identity')
    need(Path(work).parent.is_dir() and not Path(work).parent.is_symlink(), 'work parent')
    need(all(not Path(work).is_relative_to(q) and not Path(q).is_relative_to(work)
             for q in (Path(source), Path(evidence), Path(pkg))), 'distinct work')
    lockpath = Path(work).with_name(Path(work).name + '.rg.lock')
    with os.fdopen(os.open(lockpath, os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW, 0o600), 'wb') as lock:
        t0 = time.perf_counter()
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        timing['outer_lock_acquire_s'] = time.perf_counter() - t0
        return run_locked(Path(source), Path(evidence), Path(pkg), Path(work), ah, tick, timing)


def run_locked(source, evidence, pkg, work, ah, tick, timing=None):
    if timing is None:
        timing = {}
    if 'c' not in globals():
        load_deps()
    t_start = time.perf_counter()
    t0 = time.perf_counter()
    x, r = source_check(source, evidence, timing)
    ref, ref_summary = reference_check(pkg, r['head'], timing)
    timing['run_preflight_s'] = time.perf_counter() - t0
    need(not work.is_relative_to(source) and not source.is_relative_to(work), 'distinct work')
    marker = work / 'RG_IN_PROGRESS.json'
    origin = work / 'RG_ORIGIN.json'
    identity = dict(inventory_sha256=INV, source_db_sha256=DB, approval_sha256=ah,
                    source_commit=SOURCE_COMMIT, reference_package_sha256=RAW_SHA, candidate_sha256=CAND_SHA)
    if not work.exists():
        need(tick == 133, 'first tick')
        t0 = time.perf_counter()
        shutil.copytree(source, work)
        timing['run_copy_source_s'] = time.perf_counter() - t0
        need(inv(work) == x['files'], 'copy identity')
        t0 = time.perf_counter()
        p.durable(origin, p.J(identity))
        timing['run_origin_durable_s'] = time.perf_counter() - t0
    need(origin.is_file() and json.loads(origin.read_bytes()) == identity, 'origin identity')
    need(not marker.exists() and not (work / 'RG_FAILURE.json').exists(), 'PRESERVED_INCOMPLETE_RUN')
    need(not (work / f'rg-tick-{tick}.json').exists(), 'duplicate tick')
    if tick == 133:
        need({n: h for n, h in inv(work).items() if n != 'RG_ORIGIN.json'} == x['files'] and
             dirs(work) == x['dirs'], 'first copy identity')
    else:
        name = f'rg-tick-{tick - 1}.json'
        prev = json.loads((work / name).read_bytes())
        found = inv(work)
        found.pop(name)
        need(prev['approval_sha256'] == ah and token(prev['final']) == boundary((tick - 1) * 17) and
             prev['inventory_sha256'] == H((json.dumps(found, sort_keys=True, separators=(',', ':')) + '\n').encode()) and
             prev['dirs'] == dirs(work), 'previous cut identity')
    t0 = time.perf_counter()
    preserved(source, work, x)
    timing['run_preserved_pre_s'] = time.perf_counter() - t0
    t0 = time.perf_counter()
    construct_candidate(True)
    timing['run_configure_candidate_s'] = time.perf_counter() - t0
    plain = work / 'plain'
    t0 = time.perf_counter()
    p.durable(marker, p.J(dict(initial_boundary=boundary((tick - 1) * 17), approval_sha256=ah, tick=tick)))
    timing['run_marker_durable_s'] = time.perf_counter() - t0
    a = cand_cls(work / 'integrated')
    try:
        start = a.l.state()
        u = start['u']
        need(u == (tick - 1) * 17 and START <= u < END and token(start) == boundary(u), 'clean next boundary')
        if u == START:
            need(start == r['final'] and filehash(work / 'integrated/authority/ledger.db') == DB, 'first slice origin')
        else:
            prev = json.loads((work / f'rg-tick-{tick - 1}.json').read_bytes())
            need(prev['final'] == start and prev['approval_sha256'] == ah, 'previous slice identity')
        need(a.l.one('select digest from publication where g=7') == (PRIOR,) and
             not start['locked'], 'prefix identity')
        prefix_identity([q.name for q in plain.iterdir()],u,tick)
        c.check(m, cand_cls)
        t0 = time.perf_counter()
        need(a.act('recover') == dict(token=start, status='READY'), 'recovery')
        timing['run_recover_s'] = time.perf_counter() - t0
        if u > START:
            need(a.l.history()[START:] == [ref.unit(j) for j in range(START+1,u+1)], 'prior actual history')
        ref_tick = ref.tick(tick)
        need(ref_tick['before'] == a.worker_head and ref_tick['advances'] == 17, 'sealed reference origin')
        timing['operations'] = []

        def op(o, i=0, status=None):
            c.check(m, cand_cls)
            t1 = time.perf_counter()
            before = sample_cost()
            z = a.act(o, i)
            timing['operations'].append(dict(op=o, i=i, before=before, after=sample_cost()))
            timing['run_op_total_s'] = timing.get('run_op_total_s', 0.0) + (time.perf_counter() - t1)
            log(work / 'rg-operations.jsonl', dict(op=o, i=i, result=z))
            need(status is None or z['status'] == status, 'status ' + o)
            compare_operation(ref.ops[(o,i)],dict(op=o,i=i,result=z))
            if o in ('confirmUnit','observe','confirmArchive'):
                row = a.l.one('select op,id,h,result from requests where rowid=?', z['token']['v'])
                check_receipt(row,o,i,z)
            if o == 'packSegment':
                segment_check(a.w,i,ref.segments)
            return z

        for i in range(u + 1, u + 18):
            op('advance', i, 'PENDING_CONFIRM')
            # Sealed reference bytes are comparison-only; actual unit AND actual
            # observation must agree byte-for-byte BEFORE confirmation.
            ref.compare(i, (a.l.s / m.name(i)).read_bytes(), (a.l.o / m.name(i)).read_bytes())
            op('confirmUnit', i, 'OBSERVATION_INCOMPLETE')
            op('observe', i, 'READY' if i < END else 'BUDGET_END')
        i = u + 17
        op('packSegment', i)
        op('confirmArchive', i)
        op('reclaim', i)
        final = a.l.state()
        need(token(final) == boundary(i) and not list(a.l.s.iterdir()) and
             a.worker_head == ref_tick['head'] and len(a.seals) <= 312, 'boundary/reference/lease')
        need(a._obs_complete() and a.l.one('select count(*) from conflicts') == (0,), 'observation/conflict')
        if i == END:
            old = a.l.one('select record,digest from publication where g=7')
            c.check(m, cand_cls)
            t1 = time.perf_counter()
            before = sample_cost()
            h = a.publish()
            timing['operations'].append(dict(op='publish',before=before,after=sample_cost()))
            compare_operation(ref.ops[('publish',None)],dict(op='publish',commit=h))
            record = a.l.one('select record,digest from publication where g=8')
            need(record[1]==H(record[0])==h==G8_DIGEST,'publication disagreement')
            timing['run_publish_s'] = timing.get('run_publish_s', 0.0) + (time.perf_counter() - t1)
            need(a.l.one('select record,digest from publication where g=7') == old, 'old publication changed')
            rec = json.loads(a.l.one('select record from publication where g=8')[0])
            need(rec['prior'] == PRIOR and rec['last']['index'] == END and len(a.seals) == 9, 'new group')
            op('finish', status='BUDGET_END')
            need(a.l.state() == final, 'final token')
            log(work / 'rg-operations.jsonl', dict(op='publish', commit=h))
        # Full history is compared against old plain 1..2244 plus sealed future
        # reference units held in memory; sealed bytes are never written to work.
        hist = a.l.history()
        need(hist[:START] == [(plain / m.name(j)).read_bytes() for j in range(1, START + 1)] and
             hist[START:i] == [ref.unit(j) for j in range(START + 1, i + 1)] and
             len(hist) == i, 'full history mismatch')
        orig = ro(source)
        try:
            for table in ('units', 'archives', 'obs', 'requests', 'issued', 'publication', 'conflicts'):
                need(set(orig.execute('select * from ' + table)) <= set(a.l.sql('select * from ' + table)),
                     'inherited rows changed ' + table)
        finally:
            orig.close()
        need(a.l.one('select count(*) from requests') == (boundary(i)[2],), 'transaction count')
        need(sum(w['kind'] == 'advance' for w in m.WORKER_CALLS) == 17, 'actual advance count')
        t1 = time.perf_counter()
        preserved(source, work, x, a, i == END)
        timing['run_preserved_post_s'] = time.perf_counter() - t1
        result = dict(initial=start, final=final, approval_sha256=ah, head=a.worker_head,
                      leases=len(a.seals), auths=m.FULL_AUTHS,
                      boundaries=m.BOUNDARIES, worker_calls=m.WORKER_CALLS,
                      sealed_reference_origin=ref_summary['paired_aggregate_sha256'])
    except BaseException as e:
        p.durable(work / 'RG_FAILURE.json', p.J(dict(error=repr(e), last=a.l.state())))
        raise
    finally:
        a.close()
    found = inv(work)
    found.pop(marker.name)
    result.update(inventory_sha256=H((json.dumps(found, sort_keys=True, separators=(',', ':')) + '\n').encode()),
                  dirs=dirs(work), elapsed_s=time.perf_counter() - t_start)
    result['timings_before_cut'] = dict(timing)
    p.durable(work / f'rg-tick-{tick}.json', p.J(result))
    marker.unlink()
    p.syncdir(work)
    timing['run_locked_total_s'] = time.perf_counter() - t_start
    return result


# ---- zero-advance qualification of the constructed entry ----

def qualify(source, evidence, pkg, timing):
    t_start = time.perf_counter()
    host = socket.gethostname()
    need(host == 'd282-run', 'host identity')
    need(resource.getrlimit(resource.RLIMIT_NOFILE)[0] >= 512, 'rlimit soft')
    disk_free = shutil.disk_usage('/tmp').free
    need(disk_free >= 12 * 1024 ** 3, 'disk free')
    t0 = time.perf_counter()
    pins = load_deps()
    timing['pins_files_s'] = time.perf_counter() - t0

    t0 = time.perf_counter()
    trees_before = {'deps': tree_info(DEPS), 'source_2244': tree_info(source),
                    'evidence': tree_info(evidence), 'reference_package': tree_info(pkg)}
    for key, pin in TREE_PINS.items():
        need(info_summary(trees_before[key]) == pin, 'tree pin mismatch ' + key)
    timing['external_inventory_before_s'] = time.perf_counter() - t0

    t0 = time.perf_counter()
    construction = construct_candidate(False)
    timing['configure_and_construct_s'] = time.perf_counter() - t0

    t0 = time.perf_counter()
    gate_missing = gate_error(Path(tempfile.gettempdir()) / 'd09-no-such-approval.json')
    gate_legacy = gate_error(pkg / 'logs/approval.json')
    need(gate_missing == 'NO_NEW_AUTHORIZATION' and gate_legacy == 'NO_NEW_AUTHORIZATION',
         'authorization gate')
    timing['gate_negative_checks_s'] = time.perf_counter() - t0

    t0 = time.perf_counter()
    lockpath = Path(tempfile.mkdtemp(prefix='d09-rg-lock-')) / 'work.rg.lock'
    lock_t = {}
    try:
        l1 = os.open(lockpath, os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW, 0o600)
        l2 = None
        try:
            t1 = time.perf_counter()
            fcntl.flock(l1, fcntl.LOCK_EX | fcntl.LOCK_NB)
            lock_t['first_exclusive_s'] = time.perf_counter() - t1
            t1 = time.perf_counter()
            l2 = os.open(lockpath, os.O_WRONLY | os.O_NOFOLLOW)
            try:
                fcntl.flock(l2, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                lock_t['contention_rejected'] = True
            else:
                lock_t['contention_rejected'] = False
            lock_t['contention_check_s'] = time.perf_counter() - t1
            need(lock_t['contention_rejected'], 'lock exclusion failed')
        finally:
            if l2 is not None:
                os.close(l2)
            os.close(l1)
    finally:
        shutil.rmtree(lockpath.parent)
    timing['lock_exclusion_test_s'] = time.perf_counter() - t0

    t0 = time.perf_counter()
    source_inv_t = {}
    x, r = source_check(source, evidence, source_inv_t)
    timing.update(source_inv_t)
    timing['source_qualification_s'] = time.perf_counter() - t0
    need(r['final'] == SOURCE_TOKEN and r['head'] == SOURCE_HEAD, 'source token/head pin')

    t0 = time.perf_counter()
    ref, ref_summary = reference_check(pkg, r['head'], timing)
    timing['reference_package_check_total_s'] = time.perf_counter() - t0

    # Comparator self-test uses sealed originals in memory only; no engine/confirm.
    t0 = time.perf_counter()
    cmp_st = {}
    ref.compare(2245, ref.unit(2245), ref.obs(2245))
    cmp_st['exact_match_accepted'] = True
    try:
        ref.compare(2245, ref.unit(2245)[:-1] + b' ', ref.obs(2245))
    except ValueError as e:
        cmp_st['unit_mutation'] = str(e)
    else:
        raise ValueError('comparator accepted mutated unit')
    try:
        ref.compare(2245, ref.unit(2245), ref.obs(2245) + b' ')
    except ValueError as e:
        cmp_st['obs_mutation'] = str(e)
    else:
        raise ValueError('comparator accepted mutated obs')
    need(not m.WORKER_CALLS, 'comparator invoked worker')
    timing['comparator_self_test_s'] = time.perf_counter() - t0

    t0 = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix='d09-rg-qual-') as td:
        w = Path(td) / 'work'
        t1 = time.perf_counter()
        shutil.copytree(source, w)
        timing['qualify_clone_copy_s'] = time.perf_counter() - t1
        t1 = time.perf_counter()
        clone_before = inv(w)
        need(clone_before == x['files'], 'copy identity')
        timing['qualify_clone_inventory_s'] = time.perf_counter() - t1
        m.reset()
        ops = {}
        with PreadCounter() as pc:
            t1 = time.perf_counter()
            a = cand_cls(w / 'integrated')
            timing['qualify_open_resident_s'] = time.perf_counter() - t1
            try:
                ops['recover'] = measure(a, pc, timing, 'qualify.recover',
                                         lambda: a.act('recover'))
                need(ops['recover']['ok'] and ops['recover']['value'] == dict(token=r['final'], status='READY'),
                     'qualify reopen')
                need(a.worker_head == r['head'], 'qualify head')
                ops['recover']['head'] = a.worker_head
                ops['recover']['leases'] = len(a.seals)

                t1 = time.perf_counter()
                need(a._obs_complete(), 'qualify obs complete')
                hist = a.l.history()
                need(hist == [(w / 'plain' / m.name(j)).read_bytes() for j in range(1, START + 1)],
                     'qualify history')
                need(a.l.one('select count(*) from requests') == (4620,) and
                     a.l.one('select digest from publication where g=7') == (PRIOR,), 'qualify authority')
                timing['qualify_obs_history_requests_s'] = time.perf_counter() - t1

                ops['inspect'] = measure(a, pc, timing, 'qualify.inspect', lambda: a.inspect(False))
                need(ops['inspect']['ok'] and ops['inspect']['value'] == 'READY', 'qualify inspect')
                ops['receipt'] = measure(a, pc, timing, 'qualify.receipt', lambda: a.act('receipt', 2244))
                need(ops['receipt']['ok'] and ops['receipt']['value']['status'] == 'READY' and
                     ops['receipt']['value']['token'] == SOURCE_TOKEN and
                     ops['receipt']['value']['digest'] == SOURCE_TOKEN['unit'], 'qualify receipt')
                ops['receipt']['row_sha256'] = H(json.dumps(
                    ops['receipt']['value']['row'], sort_keys=True, ensure_ascii=False,
                    separators=(',', ':')).encode())
                del ops['receipt']['value']['row']
                ops['receipt']['value']['row_sha256'] = ops['receipt']['row_sha256']
                ops['finish'] = measure(a, pc, timing, 'qualify.finish', lambda: a.act('finish'))
                need(not ops['finish']['ok'] and ops['finish']['error'] == 'incomplete', 'qualify finish')

                negs = {}
                for op, idx in [('advance', 2245), ('confirmUnit', 2245), ('observe', 2245),
                                ('packSegment', 2261), ('confirmArchive', 2261), ('reclaim', 2261)]:
                    rec = measure(a, pc, timing, 'qualify.neg.' + op, lambda op=op, idx=idx: a.act(op, idx))
                    need(not rec['ok'] and rec['error'] == 'NO_ADVANCE_AUTHORIZATION' and
                         rec['pread_calls'] == 0 and rec['lease_checks'] == 0, 'qualify neg ' + op)
                    negs[op] = rec
                rec = measure(a, pc, timing, 'qualify.neg.inspect_true', lambda: a.inspect(True))
                need(not rec['ok'] and rec['error'] == 'NO_ADVANCE_AUTHORIZATION', 'qualify inspect true')
                negs['inspect(True)'] = rec
                rec = measure(a, pc, timing, 'qualify.neg.publish', lambda: a.publish())
                need(not rec['ok'] and rec['error'] == 'NO_PUBLICATION_AUTHORIZATION', 'qualify publish')
                negs['publish'] = rec
                rec = measure(a, pc, timing, 'qualify.neg.bounded', lambda: a.act('advance', 2449))
                need(not rec['ok'] and rec['error'] == 'bounded index', 'qualify bounded')
                negs['advance:2449'] = rec
                ops['negative'] = negs

                ops['post_state'] = {'token': a.l.state(), 'head': a.worker_head,
                                     'seals_counts': a.seals.counts()}
                need(a.l.state() == SOURCE_TOKEN and a.worker_head == SOURCE_HEAD, 'qualify state')
                need(not any(call['kind'] == 'advance' for call in m.WORKER_CALLS), 'qualify advance calls')
                ops['worker_summary'] = {'total': len(m.WORKER_CALLS),
                                         'advance_calls': sum(call['kind'] == 'advance' for call in m.WORKER_CALLS)}
                t1 = time.perf_counter()
                preserved(source, w, x, a, False)
                timing['qualify_preserved_s'] = time.perf_counter() - t1
                ops['auths_summary'] = {'count': len(m.FULL_AUTHS),
                                        'observation_sealed': m.FULL_AUTHS[-1]['observation_sealed'],
                                        'observation_missing': m.FULL_AUTHS[-1]['observation_missing']}
            finally:
                a.close()
        t1 = time.perf_counter()
        clone_after = inv(w)
        need(clone_after == x['files'] and dirs(w) == x['dirs'], 'qualify clone changed')
        db_sha = filehash(w / 'integrated/authority/ledger.db')
        need(db_sha == DB, 'qualify db changed')
        timing['qualify_clone_final_inventory_s'] = time.perf_counter() - t1
    timing['qualify_zero_advance_arm_s'] = time.perf_counter() - t0

    t0 = time.perf_counter()
    need(filehash(CAND_PATH) == CAND_SHA, 'candidate pin final')
    after_pins = {rel: filehash(DEPS / rel) for rel in DEP_PINS}
    need(after_pins == DEP_PINS and filehash(CAND_PATH) == CAND_SHA, 'pins changed')
    trees_after = {'deps': tree_info(DEPS), 'source_2244': tree_info(source),
                   'evidence': tree_info(evidence), 'reference_package': tree_info(pkg)}
    for key, pin in TREE_PINS.items():
        need(info_summary(trees_after[key]) == pin, 'source tree changed ' + key)
    timing['external_inventory_after_s'] = time.perf_counter() - t0

    timing['total_s'] = time.perf_counter() - t_start
    timing['host'] = host
    timing['python'] = sys.version.split()[0]
    timing['resources'] = {
        'disk_free_bytes': disk_free,
        'rlimit_nofile_soft': resource.getrlimit(resource.RLIMIT_NOFILE)[0],
        'rlimit_nofile_hard': resource.getrlimit(resource.RLIMIT_NOFILE)[1],
        'ru_maxrss_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }
    timing['io_counters'] = dict(IO)
    timing['real_operation_mutual_exclusion'] = {
        'outer_lock_path_pattern': 'work.rg.lock', 'exclusive_nb': True,
        'contention_rejected': lock_t['contention_rejected'],
        'first_exclusive_s': lock_t['first_exclusive_s'],
        'contention_check_s': lock_t['contention_check_s'],
        'layering': ['new_authorization_gate', 'outer_flock', 'source_and_reference_preflight',
                     'origin_and_marker_durable', 'resident_recover', 'per_operation_c_check_and_log',
                     'sealed_reference_compare_before_confirm', 'archive_reclaim_publish_finish',
                     'history_and_inherited_rows', 'preserved_inventory'],
    }
    result = {
        'status': 'MINIMAL_REAL_REGRESSION_ENTRY_CONSTRUCTED_ORIGINAL_QUALIFIED_ZERO_ADVANCE_WAIT_D',
        'host': host,
        'fixed_inputs': {
            'dependency_files': pins,
            'candidate_sha256': CAND_SHA,
            'trees': TREE_PINS,
            'source_db_sha256': DB,
            'source_token': SOURCE_TOKEN,
            'source_head': SOURCE_HEAD,
        },
        'entry_construction': {
            'script_sha256': filehash(Path(__file__)),
            'derived_from': 'M7-T-G continue2244.py run_locked (sha256 ' + DEP_PINS['m7tg/continue2244.py'] + ')',
            'uses_reference144_js_generation': False,
            'sealed_reference_never_written_to_work': True,
            'sealed_reference_used_as_engine_input': False,
            'actual_unit_and_obs_compared_before_confirm': True,
            'approval_creation': False,
            'run_204_executed': False,
            'candidate_construction': construction,
        },
        'gate': {
            'missing_approval': gate_missing,
            'legacy_204_approval_rejected': gate_legacy,
            'new_approval_created': False,
        },
        'source_qualification': {
            'status': 'READY_2244_ZERO_ADVANCE_SOURCE_PINS',
            'inventory': {'files': len(x['files']), 'dirs': len(x['dirs']), 'inventory_sha256': INV},
            'final': r['final'], 'head': r['head'],
            'inherited_markers_preserved': ['IN_PROGRESS.json', 'TAIL_IN_PROGRESS.json'],
            'stop_markers_absent': True,
        },
        'reference_package_qualification': ref_summary,
        'lock_exclusion': {'contention_rejected': lock_t['contention_rejected']},
        'comparator_self_test': cmp_st,
        'zero_advance_measurement': {
            'candidate_recover': ops['recover'],
            'inspect': ops['inspect'],
            'receipt': ops['receipt'],
            'finish': ops['finish'],
            'negative': ops['negative'],
            'post_state': ops['post_state'],
            'worker_summary': ops['worker_summary'],
            'auths_summary': ops['auths_summary'],
            'clone_unchanged': True,
            'db_sha256': db_sha,
            'source_unchanged': True,
        },
        'boundaries': {
            'independent_d_audit': 'PENDING_NO_D_AUDIT',
            'executor_signed_ready': False,
            'live_204_execution': 'NOT_EXECUTED_BLOCKED_NO_NEW_AUTHORIZATION_AND_NO_D_READY',
            'run_locked_command_executed': False,
            'new_approval_generated': False,
            'note': 'construction, original qualification, and zero-advance actual measurement only',
        },
        'zeros': {'advance': 0, 'authority_transactions': 0, 'reference_generation': 0},
        'source_preserved': True,
    }
    return result, timing


def gate_error(approval):
    try:
        gate(approval)
    except ValueError as e:
        return str(e)
    raise ValueError('gate accepted unexpected approval ' + str(approval))


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='mode', required=True)
    q = sub.add_parser('qualify')
    q.add_argument('--source', type=Path, default=SOURCE_DIR)
    q.add_argument('--evidence', type=Path, default=EVIDENCE)
    q.add_argument('--package', type=Path, default=PKG)
    q.add_argument('--output', type=Path, required=True)
    q.add_argument('--timings', type=Path, required=True)
    rp = sub.add_parser('run')
    rp.add_argument('source', type=Path)
    rp.add_argument('evidence', type=Path)
    rp.add_argument('package', type=Path)
    rp.add_argument('work', type=Path)
    rp.add_argument('approval', type=Path)
    rp.add_argument('tick', type=int)
    a = ap.parse_args()
    if a.mode == 'qualify':
        result, timing = qualify(a.source.resolve(), a.evidence.resolve(), a.package.resolve(), {})
        a.output.write_text(json.dumps(result, sort_keys=True, indent=2) + '\n')
        a.timings.write_text(json.dumps(timing, sort_keys=True, indent=2) + '\n')
    else:
        # Deliberately unreachable without a future new authorization approval;
        # the gate rejects absent/legacy approvals and no approval is created here.
        result = run(a.source.resolve(), a.evidence.resolve(), a.package.resolve(), a.work.resolve(),
                     a.approval.resolve(), a.tick)
        print(json.dumps(result, sort_keys=True, indent=2))
