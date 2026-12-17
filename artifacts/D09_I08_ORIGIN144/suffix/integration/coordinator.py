"""Detached I-08 minimal incremental coordinator candidate and zero-advance harness.

Read-only replay of the actual 2244 -> 2448 authority suffix on independent staged copies.
No native unit, authority transaction, reference or reclaim is produced.  Live write paths and
the conditional 204-unit engineering regression remain OPEN pending D post-audit/READY and A.
"""
import argparse, copy, gzip, hashlib, json, os, shutil, sqlite3, struct, sys, tempfile, time
from pathlib import Path

H = lambda b: hashlib.sha256(b).hexdigest()
J = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':')).encode()
def need(ok, msg):
    if not ok:
        raise ValueError(msg)
def file_sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        while True:
            b = f.read(1 << 20)
            if not b: break
            h.update(b)
    return h.hexdigest()
def fp_rows(rows):
    h = hashlib.sha256()
    for row in rows:
        h.update(len(row).to_bytes(8, 'big'))
        for x in row:
            b = x if isinstance(x, bytes) else str(x).encode()
            h.update(len(b).to_bytes(8, 'big')); h.update(b)
    return h.hexdigest()

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
INHERITED = REPO / 'artifacts/D09_I08_ORIGIN144/suffix/result.json.gz'
DEFAULT_DEPS = Path('/tmp/d09_m7te_audit')
DEFAULT_W2244 = Path('/tmp/asm_ext_host_tf2_20261217/work132')
DEFAULT_W2448 = Path('/tmp/asm_ext_host_tg_20261217/work2448')

ROOT_HASH = 'a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636'
DB2244_SHA = '81aa9e4ecf69121fc76828f884d5ee9b41fbc0ab5f8d9ec504526c75c70356e0'
DB2448_SHA = 'b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69'
CATALOG_SHA = '1cab21daf71e35327754aa2b181da1c9c22c267c4aaea8dd158e7788fac31905'
PACK_G8_SHA = '6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771'
PUB7_DIGEST = '0682a458a080de5359913deda494533ba71911621718af4c3c7e212eed191bba'
PUB8_DIGEST = '6d474ed24b26bab8d9508ed2d236d09b0aa8bfa8f2939d8457b4afab28cbe4fa'
G6_BASE_PIN = '0d6d0bbaf1715db8f7c6d70964e7fbf37378892d001225bbfada22a4bdabdf5f'
G7_PACK_SHA = '10c490ba7438a3d315c8ef30e6343023c4a6304154b512236b7a7a8a03a62bf0'
G7_INDEX_SHA = '9308559429a595e7546932c42b0b976ee371849cbd1b75e28306674ec3075d22'
G8_INDEX_SHA = '52089e9797cac706a42ebdd55c9964fe25fd959150bfec2bae3e81bd3649d8b3'
RUN_SHA = '81600084048298c719faa44aa27f79ab34cccb2aa99d1d28c88c85b89a13d26f'
SPEC = '9a106d319b3877fe393a9ad598602c46fca1a59cf4a11abf014defbbf457e425'
JOURNAL = '6afba19e4a508d450eeea187ca006f517c39ee4e5dc753170b48d1a05bccdb00'
T2244 = dict(u=2244, a=2244, v=4620, unit='6f36b002d8c1b2bc9ab95f73e89c9fb2c840842461ae02354036da1a19c87d44',
             archive='6968f45d48d3ea5a41939a4fa1b098838646e8067e1bdde90a181fda9c999e79', locked=False)
HEAD2244 = dict(index=2244, digest=T2244['unit'], state='fd632d960a7a57e0393f355051e03533d47b3d7963cfcb1d27630f02e8b3ea70')
T2448 = dict(u=2448, a=2448, v=5040, unit='9af729c8b918b137bceed1ba5e33d15e2a2f2d953a76bdbacf6a2a29d4f68331',
             archive='395b8d6c52ff70f8049408c43f177af81bc1ed9e37269f50c97ef5de0e27600d', locked=False)
HEAD2448 = dict(index=2448, digest=T2448['unit'], state='758521de23b4865ecf3ecbc799fb4779c02bd0864047dc36caab3d91abe744a2')
INHERITED_GZ_SHA = '381591aa418687d52e8ae91f86ecffc0c1bf6d288e69938b6fe9ece3f16fc01a'
INHERITED_LOGICAL_SHA = '0bc7842a49706807120ea81f55a86d8d6e07a540ae7a87b3c64e1092a919e9f9'
TERMINAL_CERT = 'd93c397ce814465c44a0604c3edd988d6a5434dfa7fedfe24c956473e49c50be'
DEPS_PINS = {
    'm5/engineering/d09/authority.py': 'b7a63ddef61466e1ef6979e5598d7509da853783434f72f4fa3509043cba10a0',
    'm5/engineering/d09/m3/m3.py': '2a266a303923baba9f300187f1c196fae3305ff89c50c84bb3e92f02995e8d1c',
    'm5/engineering/d09/m3/store.py': '39d8d3e5ae835972782791ff68b70725bf3f2f8f3ce947ae468f484c21cdcc03',
    'm7integration/integrate.py': '9d3d5da6a4dc7378e475ebdf9d762e4cbafe167ae8e86118aa337196efda8203',
    'm7recovery/recover.py': 'b8d69dcbd363a7b4e57e43576fcb7c68bccbef906a2d44ed1c60dfc8d0e44d23',
    'm7tail/tail.py': 'e1b23cdf870be02eb3db2d416d620863181844f14700dfd6876a5ac0ea0f0552',
    'm7tc/closure.py': 'c8893a78a6044180bfe99d5807dee1a8743cc501aa6d0f6fdaebf5588ec7f9cd',
    'm7tg/continue2244.py': '0b934ead5778346df56a04d1acda54917b28b3609c02ad0f01f86db6a0d1634b',
}
TAG = {'unit': 'unit', 'obs': 'obs', 'archive': 'archive'}
SPEC_KEYS = ['first', 'last', 'previous', 'firstBefore', 'lastDigest', 'lastState', 'bytes', 'sha256', 'previousSegment']
MAX_U = 2448
_SEALED_CACHE = {}

class Reject(Exception):
    pass

def tok(u, a, v, unit, archive):
    return dict(u=u, a=a, v=v, unit=unit, archive=archive, locked=False)

def receipt_bytes(i, after, digest, binding=None):
    d = dict(status='OK', i=i, token=after, request=digest)
    if binding is not None:
        d['binding'] = binding
    return J(d)

def req_digest(tag, rid, before, payload):
    return H(J([tag, rid, before, payload]))

def pread_all(fd, size, off=0):
    out = bytearray()
    while len(out) < size:
        b = os.pread(fd, min(65536, size - len(out)), off + len(out))
        if not b:
            raise ValueError('unexpected EOF in sealed fd')
        out += b
    return bytes(out)

def conn_ro(path):
    c = sqlite3.connect(Path(path).resolve().as_uri() + '?mode=ro', uri=True, timeout=5, isolation_level=None)
    c.execute('pragma query_only=ON')
    return c

def db_stat(path):
    st = os.stat(path)
    return [st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns]

class PackIndex:
    def __init__(self, fd, file_size, expected_group=None, expected_index_sha=None):
        hdr = pread_all(fd, 16)
        need(hdr[:8] == b'ASMPACK1', 'pack magic')
        n = struct.unpack('>Q', hdr[8:16])[0]
        raw = pread_all(fd, n, 16)
        if expected_index_sha is not None:
            need(H(raw) == expected_index_sha, 'pack index sha')
        idx = json.loads(raw)
        need(idx['group'] == expected_group, 'pack group')
        rows = idx['rows']; members = {}; off = 0
        for name, pos, size, h in rows:
            need(name not in members and pos == off and size > 0, 'pack extent')
            members[name] = (pos, size, h); off += size
        need(16 + n + off == file_size, 'pack coverage')
        self.fd = fd; self.header_size = 16 + n; self.size = file_size
        self.index_raw = raw; self.index_sha = H(raw); self.group = idx['group']
        self.members = members; self.payload = off
    def read_name(self, name):
        need(name in self.members, 'pack member missing: ' + name)
        pos, size, h = self.members[name]
        b = pread_all(self.fd, size, self.header_size + pos)
        need(H(b) == h, 'pack member hash: ' + name)
        return b

def load_sealed(deps):
    p = Path(deps) / 'm5/engineering/d09/m3/store.py'
    actual = file_sha(p)
    need(actual == DEPS_PINS['m5/engineering/d09/m3/store.py'], 'store.py pin')
    key = str(p.resolve())
    if key not in _SEALED_CACHE:
        ns = {'__name__': 'm3_store_audited'}
        exec(compile(p.read_text(), str(p), 'exec'), ns)
        _SEALED_CACHE[key] = (ns['Sealed'], ns['Invalid'])
    return _SEALED_CACHE[key]

def link_or_copy(src, dst, must_copy=False):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if must_copy:
        shutil.copy2(src, dst)
    else:
        try:
            os.link(src, dst)
        except OSError:
            shutil.copy2(src, dst)

def seg_names(lo, hi):
    stem = f'{lo:012d}-{hi:012d}'
    return f'segments/{stem}.json', f'segments/{stem}.jsonl.gz'

def build_stage(src2244, src2448, dest):
    dest = Path(dest); pre = dest / 'prefix'; suf = dest / 'suffix'
    for d in ('integrated/authority', 'integrated/packs', 'integrated/writer/segments', 'integrated/writer/obs', 'plain'):
        (pre / d).mkdir(parents=True, exist_ok=True)
    for d in ('integrated/authority', 'integrated/packs', 'plain'):
        (suf / d).mkdir(parents=True, exist_ok=True)
    src2244 = Path(src2244); src2448 = Path(src2448)
    rels = ['integrated/authority/ledger.db', 'integrated/packs/catalog.json', 'integrated/writer/root']
    for g in range(8):
        rels.append(f'integrated/packs/group-{g:02d}.pack')
    for tick in range(129, 133):
        lo = 17 * (tick - 1) + 1; hi = 17 * tick
        for n in seg_names(lo, hi):
            rels.append('integrated/writer/' + n)
    for i in range(2177, 2245):
        rels.append(f'integrated/writer/obs/{i:012d}.unit')
    for i in range(1, 2245):
        rels.append(f'plain/{i:012d}.unit')
    for rel in rels:
        link_or_copy(src2244 / rel, pre / rel, must_copy=(rel == 'integrated/authority/ledger.db'))
    srels = ['integrated/authority/ledger.db', 'integrated/packs/group-08.pack']
    for tick in range(133, 145):
        srels.append(f'tg-tick-{tick}.json')
    for i in range(2245, 2449):
        srels.append(f'plain/{i:012d}.unit')
    for rel in srels:
        link_or_copy(src2448 / rel, suf / rel, must_copy=(rel == 'integrated/authority/ledger.db'))
    return dest

def clone_stage(stage, dest):
    stage = Path(stage); dest = Path(dest)
    for root, dirs, files in os.walk(stage):
        relroot = os.path.relpath(root, stage)
        target_root = dest if relroot == '.' else dest / relroot
        target_root.mkdir(parents=True, exist_ok=True)
        for fn in files:
            rel = fn if relroot == '.' else os.path.join(relroot, fn)
            link_or_copy(Path(root) / fn, target_root / fn, must_copy=rel.endswith('ledger.db'))
    return dest

def tree_inventory(path):
    path = Path(path); rows = []
    for root, dirs, files in os.walk(path):
        dirs.sort(); files.sort()
        for fn in files:
            p = Path(root) / fn
            rel = p.relative_to(path).as_posix()
            rows.append((rel, p.stat().st_size, file_sha(p)))
    return rows

def inv_sha(rows):
    return hashlib.sha256('\n'.join(f'{a}:{b}:{c}' for a, b, c in rows).encode()).hexdigest()

# --------------------------------------------------------------------------- coordinator
class Coordinator:
    def __init__(self, prefix_dir, suffix_dir, deps, inherited_cuts):
        self.prefix = Path(prefix_dir); self.suffix = Path(suffix_dir)
        self.inherited_cuts = inherited_cuts
        self.Sealed, self.Invalid = load_sealed(deps)
        self.seals = None; self.pdb = None; self.sdb = None
        self.hot = False; self.cold_required = True; self.cold_ok = False; self.open_ok = False
        self._cold_ctx = False
        self.last_error = None
        self.root_obj = None; self.run_k = None; self.spec = SPEC
        self.anchor = None; self.head = None; self.state = None
        self.confirmed = {}; self.observed = {}; self.archived = {}
        self.unit_before = {}; self.unit_after = {}
        self.receipts = {}
        self.prior_cert = None; self.cuts = []; self.next_tick = 133
        self.prefix_fp = {}; self.ptable_counts = {}
        self.prefix_sealed = {}
        self.sreq = {}; self.sbyrow = {}
        self.st_units = {}; self.st_obs = {}; self.st_issued = {}; self.st_archives = {}
        self.g8_pack = None
        self.pinned_meta = {}
        self.db_baseline = {}
        self.guard_calls = 0; self.receipt_submits = 0; self.duplicate_returns = 0
        self.sealed_prefix_counts = None; self.sealed_open_counts = None

    def _reject(self, msg):
        self.last_error = msg
        self.hot = False; self.cold_required = True
        raise Reject(msg)

    def _need(self, ok, msg):
        if not ok:
            self._reject(msg)

    def close(self):
        for attr in ('pdb', 'sdb'):
            c = getattr(self, attr)
            if c is not None:
                try: c.close()
                except Exception: pass
                setattr(self, attr, None)
        if self.seals is not None:
            try: self.seals.clear()
            except Exception: pass
        self.seals = None
        self.hot = False

    def _load_tables(self, c):
        return {
            'runs': [tuple(r) for r in c.execute('select k,u,a,rev from runs')],
            'units': [tuple(r) for r in c.execute('select i,h,b,z,rev from units order by i')],
            'obs': [tuple(r) for r in c.execute('select i,h,unit,rev from obs order by i')],
            'issued': [tuple(r) for r in c.execute('select i,unit,side from issued order by i')],
            'archives': [tuple(r) for r in c.execute('select i,m,h,rev from archives order by i')],
            'requests': [tuple(r) for r in c.execute('select rowid,op,id,h,result from requests order by rowid')],
            'publication': [tuple(r) for r in c.execute('select g,record,digest from publication order by g')],
            'publication_base': [tuple(r) for r in c.execute('select g,pin from publication_base order by g')],
            'conflicts': [tuple(r) for r in c.execute('select * from conflicts')],
        }

    @staticmethod
    def old_prefix_fp(tabs):
        return {
            'runs_k': H(tabs['runs'][0][0]),
            'units': fp_rows([r for r in tabs['units'] if r[0] <= 2244]),
            'obs': fp_rows([r for r in tabs['obs'] if r[0] <= 2244]),
            'issued': fp_rows([r for r in tabs['issued'] if r[0] <= 2244]),
            'archives': fp_rows([r for r in tabs['archives'] if r[0] <= 2244]),
            'requests': fp_rows([r for r in tabs['requests'] if r[0] <= 4620]),
            'publication': fp_rows([r for r in tabs['publication'] if r[0] <= 7]),
            'publication_base': fp_rows(tabs['publication_base']),
            'conflicts': fp_rows(tabs['conflicts']),
        }

    # ---- cold prefix authentication
    def cold_authenticate(self):
        self._cold_ctx = True; self.hot = False; self.cold_required = True
        self.cold_ok = False; self.open_ok = False
        self.anchor = tok(0, 0, 0, ROOT_HASH, ROOT_HASH)
        self.head = dict(index=0, digest=ROOT_HASH, state=ROOT_HASH)
        self.state = ROOT_HASH
        self.confirmed = {}; self.observed = {}; self.archived = {}
        self.unit_before = {}; self.unit_after = {}; self.receipts = {}
        self.prior_cert = None; self.cuts = []; self.next_tick = 133
        try:
            root_p = self.prefix / 'integrated/writer/root'
            root_bytes = root_p.read_bytes()
            self.root_obj = json.loads(root_bytes)
            self._need(H(J(self.root_obj)) == ROOT_HASH, 'root identity')
            self._need('identity' in self.root_obj, 'root identity field')
            run_name = self.root_obj['identity'].get('run')
            journal = self.root_obj['identity'].get('journal')
            self._need(isinstance(run_name, str) and journal == JOURNAL, 'root identity run/journal')

            cat_p = self.prefix / 'integrated/packs/catalog.json'
            cat_bytes = cat_p.read_bytes()
            self._need(H(cat_bytes) == CATALOG_SHA, 'catalog pin')
            cat = json.loads(cat_bytes)

            dbpath = self.prefix / 'integrated/authority/ledger.db'
            self.pdb = conn_ro(dbpath)
            self._need(self.pdb.execute('pragma integrity_check').fetchone() == ('ok',), 'prefix db integrity')
            tabs = self._load_tables(self.pdb)
            self._need(len(tabs['runs']) == 1 and tabs['runs'][0][1:] == (2244, 2244, 4620), 'prefix runs')
            self._need(tabs['conflicts'] == [], 'prefix conflicts')
            self._need(len(tabs['publication']) == 1 and tabs['publication'][0][0] == 7
                       and tabs['publication'][0][2] == PUB7_DIGEST, 'prefix publication')
            self._need(tabs['publication_base'] == [(6, G6_BASE_PIN)], 'prefix publication_base')
            self.run_k = json.loads(tabs['runs'][0][0])
            self._need(H(J(self.run_k)) == RUN_SHA, 'runs.k canonical hash')
            self._need(self.run_k['root'] == ROOT_HASH and self.run_k['identity'] == self.root_obj['identity'], 'runs.k root/identity')
            self._need(self.run_k['spec'] == SPEC, 'runs.k spec pin')
            self.spec = self.run_k['spec']
            u_rows = tabs['units']; o_rows = tabs['obs']; i_rows = tabs['issued']
            a_rows = tabs['archives']; r_rows = tabs['requests']
            self._need(len(u_rows) == 2245 and [r[0] for r in u_rows] == list(range(2245)), 'prefix units shape')
            self._need(u_rows[0] == (0, ROOT_HASH, ROOT_HASH, ROOT_HASH, 0), 'prefix unit0')
            self._need(len(o_rows) == 2244 and [r[0] for r in o_rows] == list(range(1, 2245)), 'prefix obs shape')
            self._need(len(i_rows) == 2244 and [r[0] for r in i_rows] == list(range(1, 2245)), 'prefix issued shape')
            exp_arch = [17 * t for t in range(133)]
            self._need(len(a_rows) == 133 and [r[0] for r in a_rows] == exp_arch, 'prefix archives shape')
            self._need(a_rows[0][1] == J(dict(index=0, digest=ROOT_HASH, state=ROOT_HASH, manifest=ROOT_HASH))
                       and a_rows[0][2] == ROOT_HASH and a_rows[0][3] == 0, 'prefix archive0')
            self._need(len(r_rows) == 4620 and [r[0] for r in r_rows] == list(range(1, 4621)), 'prefix requests shape')
            self._need(cat.get('schema') == 'ASM-PACK16-v1' and cat.get('root') == ROOT_HASH
                       and len(cat.get('groups', [])) == 8, 'catalog structure')
            ch = cat.get('head', {})
            self._need(ch.get('u') == 2176 and ch.get('a') == 2176 and ch.get('v') == 4480, 'catalog head shape')
            u_map = {r[0]: r[1:] for r in u_rows}
            o_map = {r[0]: r[1:] for r in o_rows}
            iss_map = {r[0]: r[1:] for r in i_rows}
            a_map = {r[0]: r[1:] for r in a_rows}
            req_map = {r[0]: r[1:] for r in r_rows}
            self._need(ch.get('unit') == u_map[2176][0] and ch.get('state') == u_map[2176][2], 'catalog head content')

            self.seals = self.Sealed()
            self.pinned_meta = {}
            for p, b in ((root_p, root_bytes), (cat_p, cat_bytes)):
                self.pinned_meta[str(p)] = (db_stat(p), H(b))
            packs = {}
            for g, ent in enumerate(cat['groups']):
                self._need(ent['file'] == f'group-{g:02d}.pack' and ent['group'] == g, 'catalog entry order')
                pp = self.prefix / 'integrated/packs' / ent['file']
                d = self.seals.seal_bytes(pp, ent['sha256'])
                self._need(d == ent['sha256'], 'pack seal digest')
                fd, dev, ino, dig, size = self.seals.files[str(pp)]
                self._need(size == ent['size'], 'pack catalog size')
                pi = PackIndex(fd, size, expected_group=g)
                self._need(len(pi.index_raw) == ent['index_bytes'] and pi.payload == ent['payload'], 'pack catalog index/payload')
                if g == 7:
                    self._need(pi.index_sha == G7_INDEX_SHA, 'g7 index sha')
                exp_names = set()
                for tick in range(g * 16 + 1, g * 16 + 17):
                    lo = 17 * (tick - 1) + 1; hi = 17 * tick
                    sj, sg = seg_names(lo, hi); exp_names.add(sj); exp_names.add(sg)
                    for i in range(lo, hi + 1):
                        exp_names.add(f'obs/{i:012d}.unit')
                self._need(set(pi.members) == exp_names and len(pi.members) == 304, 'pack member coverage')
                packs[g] = pi
            segdir = self.prefix / 'integrated/writer/segments'
            obsdir = self.prefix / 'integrated/writer/obs'
            exp_seg = sorted(n for tick in range(129, 133) for n in
                             [Path(seg_names(17 * (tick - 1) + 1, 17 * tick)[0]).name,
                              Path(seg_names(17 * (tick - 1) + 1, 17 * tick)[1]).name])
            self._need(sorted(p.name for p in segdir.iterdir()) == exp_seg, 'loose segments set')
            self._need(sorted(p.name for p in obsdir.iterdir()) == [f'{i:012d}.unit' for i in range(2177, 2245)], 'loose obs set')
            loose = {}
            for tick in range(129, 133):
                lo = 17 * (tick - 1) + 1; hi = 17 * tick
                sj, sg = seg_names(lo, hi)
                mpath = self.prefix / 'integrated/writer' / sj
                gpath = self.prefix / 'integrated/writer' / sg
                self._need(self.seals.seal_bytes(mpath, a_map[hi][1]) == a_map[hi][1], 'loose meta seal')
                self._need(self.seals.seal_bytes(gpath) == self.seals.files[str(gpath)][3], 'loose gz seal')
                loose[hi] = (self.seals.files[str(mpath)][0], self.seals.files[str(gpath)][0])
            for i in range(2177, 2245):
                p = self.prefix / 'integrated/writer/obs' / f'{i:012d}.unit'
                self._need(self.seals.seal_bytes(p, o_map[i][0]) == o_map[i][0], 'loose obs seal')
            self.sealed_prefix_counts = self.seals.counts()
            self._need(self.sealed_prefix_counts['files'] == 84, 'prefix sealed count 84')

            def read_loose_fd(fd):
                size = os.fstat(fd).st_size
                return pread_all(fd, size, 0)

            # Full prefix chain 1..2244
            for tick in range(1, 133):
                self._need(self.anchor['v'] == 35 * (tick - 1), 'prefix tick v')
                lo = 17 * (tick - 1) + 1; hi = 17 * tick
                group = (tick - 1) // 16
                sj, sg = seg_names(lo, hi)
                if group <= 7:
                    pi = packs[group]
                    mname = sj; gname = sg
                    meta = pi.read_name(mname); body = pi.read_name(gname)
                    def get_obs(i, pi=pi):
                        return pi.read_name(f'obs/{i:012d}.unit')
                else:
                    mfd, gfd = loose[hi]
                    meta = read_loose_fd(mfd); body = read_loose_fd(gfd)
                    def get_obs(i):
                        fd = self.seals.files[str(obsdir / f'{i:012d}.unit')][0]
                        return read_loose_fd(fd)
                self._need(meta == J(json.loads(meta)), 'prefix meta canonical')
                m = json.loads(meta)
                self._need(list(m.keys()) == SPEC_KEYS, 'prefix meta keys')
                plain = gzip.decompress(body)
                rows = plain.splitlines(keepends=True)
                self._need(len(rows) == 17, 'prefix segment rows')
                initial_state = self.state; initial_prev = self.confirmed.get(lo - 1, ROOT_HASH)
                initial_archive = self.anchor['archive']
                for k, i in enumerate(range(lo, hi + 1)):
                    rb = rows[k]
                    self._need(rb == (self.prefix / 'plain' / f'{i:012d}.unit').read_bytes(), 'prefix plain equality')
                    ob = get_obs(i)
                    x = json.loads(rb); s = json.loads(ob)
                    uh = H(rb); oh = H(ob)
                    self._need(x['index'] == i and x['prev'] == initial_prev and x['before'] == self.state
                               and x['run'] == run_name and x.get('format') == JOURNAL, 'prefix unit chain')
                    self._need(s['index'] == i and s['unit'] == uh and s['before'] == x['before']
                               and s['after'] == x['after'] and s['root'] == ROOT_HASH and s['run'] == x['run'], 'prefix obs chain')
                    unit_v = 35 * (tick - 1) + 2 * k + 1; obs_v = unit_v + 1
                    self._need(u_map[i] == (uh, x['before'], x['after'], unit_v), 'prefix units row')
                    self._need(o_map[i] == (oh, uh, obs_v), 'prefix obs row')
                    self._need(iss_map[i] == (uh, oh), 'prefix issued row')
                    ru = req_map[unit_v]
                    self._need(ru[0] == 'unit' and ru[1] == f'confirmUnit-{i}', 'prefix request shape unit')
                    self._apply('unit', f'confirmUnit-{i}', self.anchor, dict(i=i, h=uh), ru[2], ru[3],
                                evidence={'before': x['before'], 'after': x['after']}, check_guard=False)
                    ro = req_map[obs_v]
                    self._need(ro[0] == 'obs' and ro[1] == f'observe-{i}', 'prefix request shape obs')
                    self._apply('obs', f'observe-{i}', self.anchor,
                                dict(i=i, unit=uh, spec=self.spec, part='all', src='obs', h=oh), ro[2], ro[3],
                                evidence={'before': x['before'], 'after': x['after']}, check_guard=False)
                    initial_prev = uh
                expected_m = dict(first=lo, last=hi, previous=self.confirmed.get(lo - 1, ROOT_HASH),
                                  firstBefore=initial_state, lastDigest=initial_prev, lastState=self.state,
                                  bytes=len(plain), sha256=H(plain), previousSegment=initial_archive)
                self._need(m == expected_m, 'prefix manifest fields')
                archive_v = 35 * tick
                self._need(a_map[hi] == (meta, H(meta), archive_v), 'prefix archive row')
                ra = req_map[archive_v]
                self._need(ra[0] == 'archive' and ra[1] == f'confirmArchive-{hi}', 'prefix request shape archive')
                self._apply('archive', f'confirmArchive-{hi}', self.anchor, dict(i=hi, m=m), ra[2], ra[3],
                            evidence={'meta': meta, 'bytes': len(plain), 'sha256': H(plain)}, check_guard=False)

            self._need(self.anchor == T2244, 'prefix terminal token')
            self._need(self.head == HEAD2244, 'prefix terminal head')
            self._need(len(self.receipts) == 4620 and len(self.confirmed) == 2244 and len(self.observed) == 2244
                       and len(self.archived) == 132, 'prefix completion counts')
            self.prefix_fp = self.old_prefix_fp(tabs)
            self.ptable_counts = {k: len(v) for k, v in tabs.items()}
            self._need(file_sha(dbpath) == DB2244_SHA, 'prefix database identity pin')
            dv = self.pdb.execute('pragma data_version').fetchone()[0]
            self.db_baseline['prefix'] = {'path': str(dbpath), 'stat': db_stat(dbpath), 'data_version': dv}
            self.cold_ok = True; self._cold_ctx = False
            self.hot = False; self.cold_required = True
            return {'ticks': 132, 'requests': 4620, 'sealed': self.sealed_prefix_counts}
        except Exception as e:
            msg = self.last_error or f'{type(e).__name__}: {e}'
            self.cold_ok = False; self._cold_ctx = False
            self.hot = False; self.cold_required = True
            for attr in ('pdb',):
                c = getattr(self, attr)
                if c is not None:
                    try: c.close()
                    except Exception: pass
                    setattr(self, attr, None)
            if self.seals is not None:
                try: self.seals.clear()
                except Exception: pass
                self.seals = None
            self.last_error = msg
            if isinstance(e, Reject):
                raise
            raise Reject(msg)

    # ---- open authenticated suffix boundary
    def open_suffix(self):
        try:
            self._need(self.cold_ok and not self._cold_ctx, 'cold prefix authentication required before suffix open')
            self._need(not self.open_ok, 'suffix already open')
            sdbpath = self.suffix / 'integrated/authority/ledger.db'
            self.sdb = conn_ro(sdbpath)
            self._need(self.sdb.execute('pragma integrity_check').fetchone() == ('ok',), 'suffix db integrity')
            stabs = self._load_tables(self.sdb)
            self._need(len(stabs['runs']) == 1 and stabs['runs'][0][1:] == (2448, 2448, 5040), 'suffix runs')
            sk = json.loads(stabs['runs'][0][0])
            self._need(sk == self.run_k and H(J(sk)) == RUN_SHA, 'suffix runs.k continuation')
            self._need(stabs['conflicts'] == [], 'suffix conflicts')
            self._need(len(stabs['units']) == 2449 and [r[0] for r in stabs['units']] == list(range(2449)), 'suffix units shape')
            self._need(len(stabs['obs']) == 2448 and [r[0] for r in stabs['obs']] == list(range(1, 2449)), 'suffix obs shape')
            self._need(len(stabs['issued']) == 2448 and [r[0] for r in stabs['issued']] == list(range(1, 2449)), 'suffix issued shape')
            exp_arch = [17 * t for t in range(145)]
            self._need(len(stabs['archives']) == 145 and [r[0] for r in stabs['archives']] == exp_arch, 'suffix archives shape')
            self._need(len(stabs['requests']) == 5040 and [r[0] for r in stabs['requests']] == list(range(1, 5041)), 'suffix requests shape')
            self._need(stabs['publication_base'] == [(6, G6_BASE_PIN)], 'suffix publication_base')
            pubs = stabs['publication']
            self._need(len(pubs) == 2 and pubs[0][0] == 7 and pubs[0][2] == PUB7_DIGEST
                       and pubs[1][0] == 8 and pubs[1][2] == PUB8_DIGEST, 'suffix publication rows')
            self._need(H(J(sk)) == RUN_SHA, 'suffix run sha')
            rec_bytes = pubs[1][1]
            self._need(H(rec_bytes) == PUB8_DIGEST, 'suffix publication digest')
            rec = json.loads(rec_bytes)
            g8_len = (self.suffix / 'integrated/packs/group-08.pack').stat().st_size
            exp_rec = {
                'schema': 'ASM-DYNAMIC-PUBLICATION-v1', 'root': ROOT_HASH, 'group': 8,
                'pack_sha256': PACK_G8_SHA, 'bytes': g8_len, 'index_sha256': G8_INDEX_SHA,
                'prior': PUB7_DIGEST, 'confirmed': {'a': 2448, 'u': 2448, 'v': 5040},
                'first': {'digest': '70c4edc3b09c7cad85b0424f0555b8426029376856bb414c78b9406926bce6ee',
                          'index': 2176,
                          'manifest': '30573a2d059effbc32be1d8d0c1ba5bcad707ce013bf90b2485c0551281e22f9',
                          'state': '219220b48973addb30a2d962581b12c1178beebbe7ca5f0b75b7c4deec391972'},
                'last': {'digest': T2448['unit'], 'index': 2448, 'manifest': T2448['archive'], 'state': HEAD2448['state']},
                'units': 272, 'observations': 272, 'segments': 16, 'run_sha256': RUN_SHA,
            }
            self._need(rec == exp_rec, 'suffix publication record')
            # old prefix rows must be byte-identical to the cold-authenticated prefix
            sfp = self.old_prefix_fp(stabs)
            for k in self.prefix_fp:
                self._need(sfp[k] == self.prefix_fp[k], f'OLD_PREFIX_ROW_MISMATCH: {k}')
            # seal g8 pack (85th sealed object) and index
            g8p = self.suffix / 'integrated/packs/group-08.pack'
            self._need(self.seals.seal_bytes(g8p, PACK_G8_SHA) == PACK_G8_SHA, 'g8 pack seal')
            fd, dev, ino, dig, size = self.seals.files[str(g8p)]
            self._need(size == rec['bytes'], 'g8 pack size')
            pi = PackIndex(fd, size, expected_group=8, expected_index_sha=G8_INDEX_SHA)
            exp_names = set()
            for tick in range(129, 145):
                lo = 17 * (tick - 1) + 1; hi = 17 * tick
                sj, sg = seg_names(lo, hi); exp_names.add(sj); exp_names.add(sg)
                for i in range(lo, hi + 1):
                    exp_names.add(f'obs/{i:012d}.unit')
            self._need(set(pi.members) == exp_names and len(pi.members) == 304, 'g8 pack member coverage')
            self.g8_pack = pi
            self._need(file_sha(sdbpath) == DB2448_SHA, 'suffix database identity pin')
            dv = self.sdb.execute('pragma data_version').fetchone()[0]
            self.db_baseline['suffix'] = {'path': str(sdbpath), 'stat': db_stat(sdbpath), 'data_version': dv}
            self.st_units = {r[0]: r[1:] for r in stabs['units']}
            self.st_obs = {r[0]: r[1:] for r in stabs['obs']}
            self.st_issued = {r[0]: r[1:] for r in stabs['issued']}
            self.st_archives = {r[0]: r[1:] for r in stabs['archives']}
            self.sreq = {}
            for rowid, op, rid, h, res in stabs['requests']:
                self.sreq[(op, rid)] = {'rowid': rowid, 'h': h, 'result': res}
            self.sbyrow = {r[0]: r for r in stabs['requests']}
            self.prior_cert = H(J(self.anchor))
            self.sealed_open_counts = self.seals.counts()
            self._need(self.sealed_open_counts['files'] == 85, 'open sealed count 85')
            self.open_ok = True; self.hot = True; self.cold_required = False; self._cold_ctx = False
            return {'publication': PUB8_DIGEST, 'sealed': self.sealed_open_counts,
                    'old_prefix_fp': self.prefix_fp}
        except Exception as e:
            msg = self.last_error or f'{type(e).__name__}: {e}'
            self.open_ok = False; self.hot = False; self.cold_required = True
            self.cold_ok = False
            if self.sdb is not None:
                try: self.sdb.close()
                except Exception: pass
                self.sdb = None
            if self.seals is not None:
                try: self.seals.clear()
                except Exception: pass
                self.seals = None
            self.last_error = msg
            if isinstance(e, Reject):
                raise
            raise Reject(msg)

    # ---- guard
    def _guard(self):
        self.guard_calls += 1
        if not self.hot or self.cold_required or not self.open_ok or self.seals is None:
            self.last_error = 'HOT_NOT_AVAILABLE: cold authentication and suffix open required'
            self.cold_required = True
            raise Reject(self.last_error)
        if not self.seals.valid():
            self._reject('SEALED_ORIGINALS_INVALID: lease or path/content identity changed')
        for p, (st0, h0) in self.pinned_meta.items():
            try:
                if db_stat(p) != st0 or file_sha(p) != h0:
                    self._reject('PINNED_ROOT_OR_CATALOG_CHANGED')
            except FileNotFoundError:
                self._reject('PINNED_ROOT_OR_CATALOG_MISSING')
        for name, conn in (('prefix', self.pdb), ('suffix', self.sdb)):
            info = self.db_baseline[name]
            try:
                if db_stat(info['path']) != info['stat']:
                    self._reject(f'{name.upper()}_DB_EXTERNAL_VERSION_CHANGED: stat')
                dv = conn.execute('pragma data_version').fetchone()[0]
                if dv != info['data_version']:
                    self._reject(f'{name.upper()}_DB_EXTERNAL_VERSION_CHANGED: data_version')
            except Reject:
                raise
            except Exception as e:
                self._reject(f'{name.upper()}_DB_GUARD_ERROR: {type(e).__name__}: {e}')
        return True

    def _snapshot(self):
        return {'anchor': self.anchor, 'head': self.head, 'state': self.state,
                'confirmed': self.confirmed.copy(), 'observed': self.observed.copy(),
                'archived': self.archived.copy(), 'unit_before': self.unit_before.copy(),
                'unit_after': self.unit_after.copy(), 'receipts': self.receipts.copy(),
                'prior_cert': self.prior_cert, 'cuts': list(self.cuts), 'next_tick': self.next_tick}

    def _restore(self, s):
        for k, v in s.items():
            setattr(self, k, v)

    def _apply(self, op, rid, before, payload, stored_h, stored_result, evidence=None, check_guard=True):
        if check_guard:
            if not self.hot or self.cold_required or not self.open_ok or self.seals is None:
                self.last_error = 'HOT_NOT_AVAILABLE: cold authentication and suffix open required'
                self.cold_required = True
                raise Reject(self.last_error)
            self._guard()
        self._need(op in TAG, 'OP_KIND')
        key = (op, rid)
        if key in self.receipts:
            saved = self.receipts[key]
            digest = req_digest(op, rid, before, payload)
            self._need(digest == saved['digest'] and stored_h == saved['digest']
                       and stored_result == saved['result'], 'DUPLICATE_RECEIPT_CONFLICT')
            self.duplicate_returns += 1
            return saved['result']
        self._need(isinstance(before, dict) and before == self.anchor, 'STALE_TOKEN: before does not equal current anchor')
        self._need(isinstance(payload, dict) and isinstance(payload.get('i'), int), 'PAYLOAD_SHAPE')
        i = payload['i']
        if op == 'unit':
            self._need(rid == f'confirmUnit-{i}', 'RID_MISMATCH')
        elif op == 'obs':
            self._need(rid == f'observe-{i}', 'RID_MISMATCH')
        else:
            self._need(rid == f'confirmArchive-{i}', 'RID_MISMATCH')
        digest = req_digest(op, rid, before, payload)
        self._need(stored_h == digest, 'RECEIPT_DIGEST_MISMATCH')
        binding = None
        if op == 'unit':
            self._need(before['u'] + 1 == i and i <= MAX_U, 'UNIT_SEQUENCE')
            self._need(before['u'] == len(self.confirmed) == len(self.observed), 'OBSERVATION_COVERAGE_O(U)')
            self._need(i not in self.confirmed, 'DUPLICATE_UNIT')
            self._need(before['a'] <= before['u'], 'WATERMARK_ORDER')
            self._need(isinstance(evidence, dict) and evidence.get('before') == self.state
                       and isinstance(evidence.get('after'), str), 'UNIT_STATE_EVIDENCE')
            h = payload.get('h')
            self._need(isinstance(h, str) and len(h) == 64, 'UNIT_HASH')
            after = tok(i, before['a'], before['v'] + 1, h, before['archive'])
        elif op == 'obs':
            self._need(i == before['u'] and i in self.confirmed and i not in self.observed, 'OBS_SEQUENCE')
            self._need(len(self.observed) == i - 1, 'OBS_SEQUENCE_COUNT')
            self._need(payload.get('unit') == self.confirmed[i] == before['unit'], 'OBS_UNIT_BINDING')
            self._need(payload.get('spec') == self.spec and payload.get('part') == 'all'
                       and payload.get('src') == 'obs', 'OBS_PAYLOAD')
            self._need(isinstance(evidence, dict) and evidence.get('before') == self.unit_before.get(i)
                       and evidence.get('after') == self.unit_after.get(i), 'OBS_STATE_EVIDENCE')
            oh = payload.get('h')
            self._need(isinstance(oh, str) and len(oh) == 64, 'OBS_HASH')
            after = tok(before['u'], before['a'], before['v'] + 1, before['unit'], before['archive'])
            binding = [oh, payload['unit'], after['v']]
        else:
            self._need(before['u'] == i and len(self.observed) == i and len(self.confirmed) == i, 'ARCHIVE_COVERAGE')
            self._need(17 <= i <= MAX_U and i % 17 == 0, 'ARCHIVE_BOUNDARY')
            self._need(before['a'] <= i, 'WATERMARK_ORDER')
            m = payload.get('m')
            self._need(isinstance(m, dict) and list(m.keys()) == SPEC_KEYS, 'MANIFEST_SHAPE')
            lo = m['first']
            self._need(m['last'] == i and lo == i - 16, 'MANIFEST_RANGE')
            self._need(m['previous'] == self.confirmed.get(lo - 1, ROOT_HASH), 'MANIFEST_PREV_UNIT')
            self._need(m['firstBefore'] == self.unit_before.get(lo, ROOT_HASH), 'MANIFEST_FIRST_BEFORE')
            self._need(m['lastDigest'] == self.confirmed[i] and m['lastState'] == self.unit_after.get(i), 'MANIFEST_LAST')
            self._need(m['previousSegment'] == before['archive'], 'MANIFEST_PREV_ARCHIVE')
            self._need(isinstance(evidence, dict) and isinstance(evidence.get('meta'), bytes), 'ARCHIVE_EVIDENCE')
            meta = evidence['meta']
            self._need(meta == J(m), 'MANIFEST_BYTES')
            self._need(isinstance(m['bytes'], int) and m['bytes'] > 0
                       and evidence.get('bytes') == m['bytes'] and evidence.get('sha256') == m['sha256'], 'MANIFEST_PLAIN')
            self._need(self.state == self.unit_after[i], 'ARCHIVE_STATE')
            ah = H(meta)
            after = tok(i, i, before['v'] + 1, before['unit'], ah)
        expected = receipt_bytes(i, after, digest, binding)
        self._need(stored_result == expected, 'RECEIPT_RESULT_MISMATCH')
        if op == 'unit':
            self.unit_before[i] = evidence['before']
            self.unit_after[i] = evidence['after']
            self.state = evidence['after']
            self.confirmed[i] = payload['h']
            self.head = dict(index=i, digest=payload['h'], state=evidence['after'])
        elif op == 'obs':
            self.observed[i] = payload['h']
        else:
            self.archived[i] = ah
        self.receipts[key] = {'digest': digest, 'result': stored_result}
        self.anchor = after
        self.receipt_submits += 1
        return stored_result

    def submit(self, op, rid, before, payload, stored_h, stored_result, evidence=None):
        return self._apply(op, rid, before, payload, stored_h, stored_result, evidence=evidence, check_guard=True)

    # ---- incremental tick consumption
    def process_tick(self, tick, hook=None):
        if not self.hot or self.cold_required or not self.open_ok or self.seals is None:
            self.last_error = 'HOT_NOT_AVAILABLE: cold authentication and suffix open required'
            self.cold_required = True
            raise Reject(self.last_error)
        self._guard()
        snap = self._snapshot()
        t0 = time.perf_counter()
        try:
            self._need(tick == self.next_tick, 'TICK_ORDER')
            self._need(133 <= tick <= 144, 'TICK_RANGE')
            lo = 17 * (tick - 1) + 1; hi = 17 * tick
            initial = self.anchor; initial_state = self.state
            initial_prev = self.confirmed.get(lo - 1, ROOT_HASH)
            initial_archive = self.anchor['archive']
            self._guard()
            sj, sg = seg_names(lo, hi)
            expected_names = [sj, sg] + [f'obs/{i:012d}.unit' for i in range(lo, hi + 1)]
            for name in expected_names:
                self._need(name in self.g8_pack.members, 'G8_MEMBER_MISSING')
            meta = self.g8_pack.read_name(sj)
            if hook is not None:
                hook(tick)
            body = self.g8_pack.read_name(sg)
            obs_bytes = {i: self.g8_pack.read_name(f'obs/{i:012d}.unit') for i in range(lo, hi + 1)}
            self._guard()
            self._need(meta == J(json.loads(meta)), 'META_CANONICAL')
            m = json.loads(meta)
            self._need(list(m.keys()) == SPEC_KEYS, 'META_KEYS')
            plain = gzip.decompress(body)
            rows = plain.splitlines(keepends=True)
            self._need(len(rows) == 17, 'SEGMENT_ROWS')
            run_name = self.root_obj['identity']['run']
            base = 4620 + (tick - 133) * 35
            for k, i in enumerate(range(lo, hi + 1)):
                ru = self.sreq.get(('unit', f'confirmUnit-{i}'))
                ro = self.sreq.get(('obs', f'observe-{i}'))
                self._need(ru is not None and ru['rowid'] == base + 2 * k + 1,
                           f'MISSING_CONFIRMATION: unit-confirmUnit-{i}')
                self._need(ro is not None and ro['rowid'] == base + 2 * k + 2,
                           f'MISSING_CONFIRMATION: obs-observe-{i}')
            ra = self.sreq.get(('archive', f'confirmArchive-{hi}'))
            self._need(ra is not None and ra['rowid'] == base + 35,
                       f'MISSING_CONFIRMATION: archive-confirmArchive-{hi}')
            state = initial_state; prev = initial_prev
            for k, i in enumerate(range(lo, hi + 1)):
                rb = rows[k]; ob = obs_bytes[i]
                self._need(rb == (self.suffix / 'plain' / f'{i:012d}.unit').read_bytes(), 'SUFFIX_PLAIN_EQUALITY')
                x = json.loads(rb); s = json.loads(ob)
                uh = H(rb); oh = H(ob)
                self._need(x['index'] == i and x['prev'] == prev and x['before'] == state
                           and x['run'] == run_name and x.get('format') == JOURNAL, 'UNIT_CHAIN')
                self._need(s['index'] == i and s['unit'] == uh and s['before'] == x['before']
                           and s['after'] == x['after'] and s['root'] == ROOT_HASH and s['run'] == x['run'], 'OBS_CHAIN')
                unit_v = initial['v'] + 2 * k + 1; obs_v = unit_v + 1
                self._need(self.st_units.get(i) == (uh, state, x['after'], unit_v), 'UNITS_ROW')
                self._need(self.st_obs.get(i) == (oh, uh, obs_v), 'OBS_ROW')
                self._need(self.st_issued.get(i) == (uh, oh), 'ISSUED_ROW')
                ru = self.sreq[('unit', f'confirmUnit-{i}')]
                self._apply('unit', f'confirmUnit-{i}', self.anchor, dict(i=i, h=uh), ru['h'], ru['result'],
                            evidence={'before': state, 'after': x['after']})
                ro = self.sreq[('obs', f'observe-{i}')]
                self._apply('obs', f'observe-{i}', self.anchor,
                            dict(i=i, unit=uh, spec=self.spec, part='all', src='obs', h=oh), ro['h'], ro['result'],
                            evidence={'before': state, 'after': x['after']})
                prev = uh; state = x['after']
            expected_m = dict(first=lo, last=hi, previous=initial_prev, firstBefore=initial_state,
                              lastDigest=prev, lastState=state, bytes=len(plain), sha256=H(plain),
                              previousSegment=initial_archive)
            self._need(m == expected_m, 'MANIFEST_MISMATCH')
            archive_v = 35 * tick
            self._need(self.st_archives.get(hi) == (meta, H(meta), archive_v), 'ARCHIVES_ROW')
            ra = self.sreq[('archive', f'confirmArchive-{hi}')]
            self._apply('archive', f'confirmArchive-{hi}', self.anchor, dict(i=hi, m=m), ra['h'], ra['result'],
                        evidence={'meta': meta, 'bytes': len(plain), 'sha256': H(plain)})
            cutf = json.loads((self.suffix / f'tg-tick-{tick}.json').read_text())
            self._need(cutf.get('initial') == initial and cutf.get('final') == self.anchor
                       and cutf.get('head') == self.head, 'TICK_CUT_MISMATCH')
            dig = hashlib.sha256(); dig.update(meta); dig.update(body)
            total = len(meta) + len(body)
            for i in range(lo, hi + 1):
                total += len(obs_bytes[i]); dig.update(obs_bytes[i])
            q = dict(tick=tick, initial=initial, final=self.anchor, objects=19, bytes=total,
                     objects_sha256=dig.hexdigest(), previous_certificate=self.prior_cert)
            cert = H(J(q)); q['certificate'] = cert
            self._need(q == self.inherited_cuts[tick - 133], 'CERTIFICATE_CHAIN_MISMATCH')
            self.prior_cert = cert; self.cuts.append(q); self.next_tick = tick + 1
            return {'tick': tick, 'initial': copy.deepcopy(initial), 'final': copy.deepcopy(self.anchor),
                    'head': copy.deepcopy(self.head), 'certificate': cert, 'seconds': time.perf_counter() - t0}
        except Reject:
            self._restore(snap); raise
        except Exception as e:
            self._restore(snap)
            self._reject(f'{type(e).__name__}: {e}')
            raise

    def check_reclaim(self, i):
        if not self.hot or self.cold_required or not self.open_ok or self.seals is None:
            self.last_error = 'HOT_NOT_AVAILABLE: cold authentication and suffix open required'
            self.cold_required = True
            raise Reject(self.last_error)
        self._guard()
        if i not in self.archived:
            self.last_error = f'RECLAIM_BEFORE_ARCHIVE: {i}'
            raise Reject(self.last_error)
        return True

# --------------------------------------------------------------------------- negative / boundary evidence
def new_clone(tmp, name, stage):
    dest = Path(tmp) / name
    clone_stage(stage, dest)
    return dest

def clean_coord(dest, deps, cuts):
    c = Coordinator(dest / 'prefix', dest / 'suffix', deps, cuts)
    c.cold_authenticate()
    c.open_suffix()
    return c

def mutate_db_row(db, table, sql, params):
    con = sqlite3.connect(str(db), timeout=5, isolation_level=None)
    try:
        con.execute('begin immediate')
        con.execute(sql, params)
        con.execute('commit')
    finally:
        con.close()

def test_wrong_old_token(tmp, stage, deps, cuts):
    d = new_clone(tmp, 't_wrong_token', stage)
    c = clean_coord(d, deps, cuts)
    anchor0 = copy.deepcopy(c.anchor)
    i = 2245; uh = c.st_units[i][0]
    r = c.sreq[('unit', f'confirmUnit-{i}')]
    bad = copy.deepcopy(anchor0); bad['v'] = bad['v'] - 1
    reason = None
    try:
        c.submit('unit', f'confirmUnit-{i}', bad, dict(i=i, h=uh), r['h'], r['result'])
    except Reject as e:
        reason = str(e)
    ok = (reason is not None and reason.startswith('STALE_TOKEN') and not c.hot and c.cold_required
          and c.anchor == anchor0 and c.next_tick == 133)
    c.close()
    return {'passed': ok, 'reason': reason, 'anchor_unchanged': c.anchor == anchor0,
            'hot': False, 'cold_required': True}

def test_changed_old_row(tmp, stage, deps, cuts):
    out = {}
    # (a) cold prefix DB old units row changed -> row-chain rejection before identity pin
    d = new_clone(tmp, 't_changed_prefix_cold', stage)
    mutate_db_row(d / 'prefix/integrated/authority/ledger.db', 'units',
                  'update units set h=? where i=100', ('0' * 64,))
    c = Coordinator(d / 'prefix', d / 'suffix', deps, cuts)
    reason = None
    try:
        c.cold_authenticate()
    except Reject as e:
        reason = str(e)
    out['prefix_cold_old_row'] = {'passed': reason is not None and 'prefix units row' in reason
                                  and not c.hot and not c.cold_ok, 'reason': reason}
    c.close()
    # (b) suffix open old prefix row changed -> old-prefix byte comparison rejection
    d = new_clone(tmp, 't_changed_suffix_cold', stage)
    mutate_db_row(d / 'suffix/integrated/authority/ledger.db', 'units',
                  'update units set h=? where i=100', ('0' * 64,))
    c = Coordinator(d / 'prefix', d / 'suffix', deps, cuts)
    c.cold_authenticate()
    reason = None
    try:
        c.open_suffix()
    except Reject as e:
        reason = str(e)
    out['suffix_cold_old_row'] = {'passed': reason is not None and 'OLD_PREFIX_ROW_MISMATCH' in reason,
                                  'reason': reason}
    c.close()
    # (c) hot external DB version change after open (suffix) -> guard stops hot reuse
    d = new_clone(tmp, 't_changed_suffix_hot', stage)
    c = clean_coord(d, deps, cuts)
    anchor0 = copy.deepcopy(c.anchor)
    mutate_db_row(d / 'suffix/integrated/authority/ledger.db', 'units',
                  'update units set h=? where i=100', ('0' * 64,))
    reason = None
    try:
        c.process_tick(133)
    except Reject as e:
        reason = str(e)
    out['suffix_hot_external_db'] = {'passed': reason is not None and 'SUFFIX_DB_EXTERNAL_VERSION_CHANGED' in reason
                                     and not c.hot and c.cold_required and c.anchor == anchor0 and c.next_tick == 133,
                                     'reason': reason}
    c.close()
    # (d) hot external prefix DB change -> guard stops hot reuse
    d = new_clone(tmp, 't_changed_prefix_hot', stage)
    c = clean_coord(d, deps, cuts)
    anchor0 = copy.deepcopy(c.anchor)
    mutate_db_row(d / 'prefix/integrated/authority/ledger.db', 'units',
                  'update units set h=? where i=100', ('0' * 64,))
    reason = None
    try:
        c.process_tick(133)
    except Reject as e:
        reason = str(e)
    out['prefix_hot_external_db'] = {'passed': reason is not None and 'PREFIX_DB_EXTERNAL_VERSION_CHANGED' in reason
                                     and not c.hot and c.cold_required and c.anchor == anchor0 and c.next_tick == 133,
                                     'reason': reason}
    c.close()
    out['passed'] = all(v['passed'] for v in out.values() if isinstance(v, dict))
    return out

def test_unrelated_group_replacement(tmp, stage, deps, cuts):
    d = new_clone(tmp, 't_replace_group', stage)
    c = clean_coord(d, deps, cuts)
    anchor0 = copy.deepcopy(c.anchor)
    def hook(tick):
        target = d / 'prefix/integrated/packs/group-00.pack'
        tmpf = target.with_name('group-00.replacement')
        tmpf.write_bytes(b'not-a-pack-replacement')
        os.replace(tmpf, target)
    reason = None
    try:
        c.process_tick(133, hook=hook)
    except Reject as e:
        reason = str(e)
    ok = (reason is not None and 'SEALED_ORIGINALS_INVALID' in reason and not c.hot and c.cold_required
          and c.anchor == anchor0 and c.next_tick == 133)
    c.close()
    return {'passed': ok, 'reason': reason, 'anchor_unchanged': c.anchor == anchor0,
            'replaced_path': 'prefix/integrated/packs/group-00.pack', 'phase': 'after_first_member_before_post_batch_guard'}

def test_missing_confirmation(tmp, stage, deps, cuts):
    d = new_clone(tmp, 't_missing_conf', stage)
    c = clean_coord(d, deps, cuts)
    anchor0 = copy.deepcopy(c.anchor)
    removed = c.sreq.pop(('unit', 'confirmUnit-2245'))
    reason = None
    try:
        c.process_tick(133)
    except Reject as e:
        reason = str(e)
    ok = (reason is not None and 'MISSING_CONFIRMATION' in reason and not c.hot and c.cold_required
          and c.anchor == anchor0 and c.next_tick == 133)
    c.close()
    return {'passed': ok, 'reason': reason, 'anchor_unchanged': c.anchor == anchor0,
            'removed_rowid': removed['rowid'], 'mode': 'detached_in_memory_reference_view_removal_only'}

def test_reopen_and_broken_chain(tmp, stage, deps, cuts):
    out = {}
    d = new_clone(tmp, 't_reopen', stage)
    c1 = clean_coord(d, deps, cuts)
    r1 = c1.process_tick(133)
    tok1 = copy.deepcopy(c1.anchor); head1 = copy.deepcopy(c1.head); cert1 = r1['certificate']
    c1.close()
    c2 = Coordinator(d / 'prefix', d / 'suffix', deps, cuts)
    reason = None
    try:
        c2.process_tick(134)
    except Reject as e:
        reason = str(e)
    no_hot_ok = reason is not None and reason.startswith('HOT_NOT_AVAILABLE') and not c2.hot
    c2.cold_authenticate(); c2.open_suffix()
    r133b = c2.process_tick(133)
    same133 = (c2.anchor == tok1 and c2.head == head1 and r133b['certificate'] == cert1
               and r133b['final'] == tok1)
    r134 = c2.process_tick(134)
    inherited134_ok = r134['certificate'] == cuts[1]['certificate']
    out['reopen'] = {'passed': no_hot_ok and same133 and inherited134_ok,
                     'no_hot_reason': reason, 'cold_replay_133_matches': same133,
                     'cold_replay_134_matches_inherited': inherited134_ok}
    c2.close()
    # broken archive chain on cold prefix
    d2 = new_clone(tmp, 't_broken_chain', stage)
    mutate_db_row(d2 / 'prefix/integrated/authority/ledger.db', 'archives',
                  'update archives set m=?, h=? where i=187', (b'{}', '0' * 64))
    c3 = Coordinator(d2 / 'prefix', d2 / 'suffix', deps, cuts)
    reason3 = None
    try:
        c3.cold_authenticate()
    except Reject as e:
        reason3 = str(e)
    out['broken_chain'] = {'passed': reason3 is not None and 'prefix archive row' in reason3
                           and not c3.hot and not c3.cold_ok, 'reason': reason3}
    c3.close()
    out['passed'] = out['reopen']['passed'] and out['broken_chain']['passed']
    return out

def test_duplicate_receipt(tmp, stage, deps, cuts):
    d = new_clone(tmp, 't_duplicate', stage)
    c = clean_coord(d, deps, cuts)
    start = copy.deepcopy(c.anchor)
    i = 2245; uh = c.st_units[i][0]
    r = c.sreq[('unit', f'confirmUnit-{i}')]
    c.process_tick(133)
    anchor_mid = copy.deepcopy(c.anchor); head_mid = copy.deepcopy(c.head)
    obs_n = len(c.observed); conf_n = len(c.confirmed); cuts_n = len(c.cuts)
    ret = c.submit('unit', f'confirmUnit-{i}', start, dict(i=i, h=uh), r['h'], r['result'])
    idem_ok = (ret == r['result'] and c.anchor == anchor_mid and c.head == head_mid
               and len(c.observed) == obs_n and len(c.confirmed) == conf_n and len(c.cuts) == cuts_n
               and c.hot and not c.cold_required and c.duplicate_returns == 1)
    reason = None
    try:
        c.submit('unit', f'confirmUnit-{i}', start, dict(i=i, h='0' * 64), r['h'], r['result'])
    except Reject as e:
        reason = str(e)
    conflict_ok = (reason is not None and reason == 'DUPLICATE_RECEIPT_CONFLICT'
                   and not c.hot and c.cold_required and c.anchor == anchor_mid)
    c.close()
    return {'passed': idem_ok and conflict_ok, 'idempotent_same_receipt': idem_ok,
            'conflict_reason': reason, 'conflict_confirmed': conflict_ok,
            'anchor_unchanged_on_idempotent': True, 'duplicate_returns': 1}

def test_reclaim_guard(tmp, stage, deps, cuts):
    d = new_clone(tmp, 't_reclaim', stage)
    c = clean_coord(d, deps, cuts)
    anchor0 = copy.deepcopy(c.anchor)
    r_before = None
    try:
        c.check_reclaim(2261)
    except Reject as e:
        r_before = str(e)
    before_ok = r_before is not None and r_before.startswith('RECLAIM_BEFORE_ARCHIVE') and c.hot and c.anchor == anchor0
    c.process_tick(133)
    allow = c.check_reclaim(2261)
    r_later = None
    try:
        c.check_reclaim(2278)
    except Reject as e:
        r_later = str(e)
    after_ok = allow is True and r_later is not None and r_later.startswith('RECLAIM_BEFORE_ARCHIVE') and c.hot
    c.close()
    return {'passed': before_ok and after_ok, 'before_reason': r_before, 'after_archived_2261': allow,
            'later_reason': r_later, 'hot_after_precondition_reject': True}

# --------------------------------------------------------------------------- read-only fixture audit
def audit_m7recovery(repo):
    d = repo / 'artifacts/D09_M7_DYNAMIC_PUBLICATION/m7recovery'
    names = ['result.json', 'stage.json', 'rename.json', 'before_commit.json', 'after_commit.json', 'half.json',
             'partial_stage.json', 'conflicting_duplicate.json', 'bad_stage_result.json',
             'bad_duplicate_result.json', 'after_commit_result.json', 'half_result.json', 'interruptions.json',
             'SHA256SUMS', 'README.md', 'RESULT.md']
    before = {n: file_sha(d / n) for n in names if (d / n).exists()}
    result = json.loads((d / 'result.json').read_text())
    after_state = {'commits': 1, 'loose': 0, 'stage': False, 'pack': True, 'active': 0}
    exp_rows = {'runs': 1, 'units': 2177, 'archives': 129, 'obs': 2176, 'requests': 4480, 'issued': 2176, 'conflicts': 0}
    exp_head = {'index': 2176, 'digest': '70c4edc3b09c7cad85b0424f0555b8426029376856bb414c78b9406926bce6ee',
                'state': '219220b48973addb30a2d962581b12c1178beebbe7ca5f0b75b7c4deec391972'}
    cuts = result['cuts']
    legal_ok = (result['status'] == 'REAL_WORKER_PUBLICATION_RECOVERY_PASS_LIMITED'
                and sorted(cuts) == sorted(['stage', 'rename', 'before_commit', 'after_commit', 'half'])
                and all(cuts[k]['after'] == after_state for k in cuts)
                and all(cuts[k]['result']['commit'] == PUB7_DIGEST
                        and cuts[k]['result']['reference_rows'] == 2176
                        and cuts[k]['result']['original_table_rows'] == exp_rows
                        and cuts[k]['result']['leases'] == 8 and cuts[k]['result']['auths'] == 2
                        and cuts[k]['result']['head'] == exp_head for k in cuts))
    neg = result['negative']
    partial = json.loads((d / 'partial_stage.json').read_text())
    conflict = json.loads((d / 'conflicting_duplicate.json').read_text())
    neg_ok = (partial['error'] == 'ValueError: magic'
              and partial['preserved'] == {'commits': 0, 'loose': 304, 'stage': True, 'pack': False, 'active': 0}
              and conflict['error'] == 'Invalid: sealed content mismatch'
              and conflict['preserved'] == {'commits': 1, 'loose': 304, 'stage': False, 'pack': True, 'active': 0}
              and neg['partial_stage'] == partial and neg['conflicting_duplicate'] == conflict)
    bs = json.loads((d / 'bad_stage_result.json').read_text())
    bd = json.loads((d / 'bad_duplicate_result.json').read_text())
    bad_ok = (bs['negative']['partial_stage'] == partial and bd['negative']['conflicting_duplicate'] == conflict
              and bs['new_machine_advances'] == 0 and bd['new_machine_advances'] == 0)
    intr = json.loads((d / 'interruptions.json').read_text())
    intr_ok = (isinstance(intr, list) and len(intr) == 2
               and [(x['run'], x['commit_rows'], x['loose']) for x in intr]
               == [('m7recovery_run', 0, 304), ('m7recovery_run2', 1, 0)])
    after = {n: file_sha(d / n) for n in before}
    return {
        'passed': legal_ok and neg_ok and bad_ok and intr_ok and before == after,
        'source_files_unchanged': before == after,
        'status': result['status'], 'legal_cuts': sorted(cuts),
        'legal_after_state': after_state, 'commit_digest': PUB7_DIGEST,
        'reference_rows': 2176, 'recovery_table_rows': exp_rows, 'source_db_sha256': result['source_db_sha256'],
        'negatives': {
            'partial_stage': {'error': partial['error'], 'preserved': partial['preserved']},
            'conflicting_duplicate': {'error': conflict['error'], 'preserved': conflict['preserved']},
        },
        'bad_stage_result_consistent': bs['negative']['partial_stage'] == partial,
        'bad_duplicate_result_consistent': bd['negative']['conflicting_duplicate'] == conflict,
        'interruptions': [{'run': x['run'], 'commit_rows': x['commit_rows'], 'loose': x['loose']} for x in intr],
        'read_only_sha256': before,
        'mapping_to_coordinator': {
            'partial_stage_preserved': 'failed sealed/stage boundary preserves originals and cold recovery is required',
            'conflicting_duplicate_fail_closed': 'conflicting sealed content mismatch rejects reuse, matching duplicate-conflict rule',
            'legal_cuts': 'stage/rename/before_commit/after_commit/half recover to same G7 publication boundary',
        },
    }

def audit_docs(repo):
    audit_p = repo / 'science/D09_M7TG/AUDIT.md'
    res_p = repo / 'artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tg_2448/RESULT.md'
    t = audit_p.read_text()
    return {
        'audit_path': 'science/D09_M7TG/AUDIT.md', 'audit_sha256': file_sha(audit_p),
        'audit_defers_2448_terminal_group9_post_audit': ('2448' in t and '独立后审' in t and '另行进行' in t),
        'm7tg_2448_result_path': 'artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tg_2448/RESULT.md',
        'm7tg_2448_result_sha256': file_sha(res_p),
        'd_terminal_post_audit_present': False,
        'd_ready_for_new_candidate_present': False,
    }

# --------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--deps', default=str(DEFAULT_DEPS))
    ap.add_argument('--src-2244', default=str(DEFAULT_W2244))
    ap.add_argument('--src-2448', default=str(DEFAULT_W2448))
    ap.add_argument('--out-result', default=str(HERE / 'coordinator_result.json'))
    ap.add_argument('--out-timing', default=str(HERE / 'coordinator_timing.json'))
    args = ap.parse_args()
    deps = Path(args.deps); src2244 = Path(args.src_2244); src2448 = Path(args.src_2448)
    t_all = time.perf_counter()
    dep_pins = {}
    for rel, pin in sorted(DEPS_PINS.items()):
        actual = file_sha(deps / rel); need(actual == pin, 'dependency pin ' + rel)
        dep_pins[rel] = actual
    gz_bytes = INHERITED.read_bytes()
    need(H(gz_bytes) == INHERITED_GZ_SHA, 'inherited suffix gzip sha')
    logical = gzip.decompress(gz_bytes)
    need(H(logical) == INHERITED_LOGICAL_SHA, 'inherited suffix logical sha')
    inherited = json.loads(logical)
    cuts = inherited['cuts']
    need(len(cuts) == 12 and [c['tick'] for c in cuts] == list(range(133, 145)), 'inherited cuts shape')
    need(cuts[-1]['certificate'] == TERMINAL_CERT, 'inherited terminal certificate')
    inv2244_b = tree_inventory(src2244); inv2448_b = tree_inventory(src2448)
    timing = {'main': {}, 'tests': {}}
    with tempfile.TemporaryDirectory(prefix='i08coord_') as td:
        t0 = time.perf_counter()
        stage = build_stage(src2244, src2448, Path(td) / 'stage')
        stage_inv_b = tree_inventory(stage)
        timing['main']['stage_build_s'] = time.perf_counter() - t0
        coord = Coordinator(stage / 'prefix', stage / 'suffix', deps, cuts)
        t0 = time.perf_counter(); coord.cold_authenticate(); timing['main']['cold_authenticate_s'] = time.perf_counter() - t0
        t0 = time.perf_counter(); coord.open_suffix(); timing['main']['open_suffix_s'] = time.perf_counter() - t0
        tick_runs = []; tick_times = {}
        t0 = time.perf_counter()
        for tick in range(133, 145):
            r = coord.process_tick(tick)
            tick_times[str(tick)] = r['seconds']
            tick_runs.append({'tick': tick, 'certificate': r['certificate'], 'final': r['final'], 'head': r['head']})
        timing['main']['process_12_ticks_s'] = time.perf_counter() - t0
        timing['main']['tick_seconds'] = tick_times
        main_anchor = copy.deepcopy(coord.anchor); main_head = copy.deepcopy(coord.head)
        main_cuts = copy.deepcopy(coord.cuts); main_cert = coord.prior_cert
        main_counts = {'confirmed': len(coord.confirmed), 'observed': len(coord.observed),
                       'archived': len(coord.archived), 'receipts': len(coord.receipts),
                       'receipt_submits': coord.receipt_submits, 'guard_calls': coord.guard_calls,
                       'sealed_prefix': coord.sealed_prefix_counts, 'sealed_open': coord.sealed_open_counts,
                       'seals_current': coord.seals.counts()}
        o_u_ok = all(coord.confirmed.get(i) == coord.st_units[i][0] and coord.observed.get(i) == coord.st_obs[i][0]
                     and coord.st_issued[i] == (coord.st_units[i][0], coord.st_obs[i][0])
                     for i in range(1, 2449))
        all_archived = all(coord.archived.get(17 * k) == coord.st_archives[17 * k][1] for k in range(1, 145))
        final_cut_ok = coord.cuts == cuts
        sealed_valid_end = coord.seals.valid()
        coord.close()
        # required detached negative/boundary tests
        tests = {}
        test_funcs = [
            ('wrong_old_token', test_wrong_old_token),
            ('changed_old_row', test_changed_old_row),
            ('unrelated_group_replacement', test_unrelated_group_replacement),
            ('missing_confirmation', test_missing_confirmation),
            ('reopen_broken_chain', test_reopen_and_broken_chain),
            ('duplicate_receipt_idempotency', test_duplicate_receipt),
            ('reclaim_guard', test_reclaim_guard),
        ]
        for name, fn in test_funcs:
            t0 = time.perf_counter()
            tests[name] = fn(td, stage, deps, cuts)
            timing['tests'][name] = {'seconds': time.perf_counter() - t0, 'passed': tests[name]['passed']}
        stage_inv_a = tree_inventory(stage)
    inv2244_a = tree_inventory(src2244); inv2448_a = tree_inventory(src2448)
    fixtures = audit_m7recovery(REPO)
    docs = audit_docs(REPO)
    t_all_end = time.perf_counter()
    timing['main']['total_s'] = t_all_end - t_all
    timing['inventories'] = {
        'src2244_files': len(inv2244_a), 'src2448_files': len(inv2448_a),
        'stage_files': len(stage_inv_b),
    }
    result = {
        'status': 'DETACHED_MINIMAL_INCREMENTAL_COORDINATOR_CANDIDATE_WAIT_D',
        'authorization': 'artifacts/D09_I08_ORIGIN144/suffix/EXTERNAL_AUTHORIZATION.md',
        'inherited_reference': {
            'result_gz_sha256': H(gz_bytes), 'logical_json_sha256': H(logical),
            'status': inherited.get('status'), 'cuts': len(cuts),
            'terminal_certificate': TERMINAL_CERT,
        },
        'fixed_dependencies': dep_pins,
        'prefix_cold_authentication': {
            'database_pin_matched': True, 'database_sha256': DB2244_SHA,
            'root_sha256': ROOT_HASH, 'catalog_sha256': CATALOG_SHA,
            'ticks': 132, 'requests_validated': 4620, 'receipts': 4620,
            'sealed': coord.sealed_prefix_counts,
            'anchor': T2244, 'head': HEAD2244,
            'table_counts': coord.ptable_counts,
            'old_prefix_fingerprints': coord.prefix_fp,
            'plain_originals_equal': True,
        },
        'suffix_open': {
            'database_pin_matched': True, 'database_sha256': DB2448_SHA,
            'publication_g8': PUB8_DIGEST, 'pack_sha256': PACK_G8_SHA,
            'pack_index_sha256': G8_INDEX_SHA, 'pack_bytes': 28678472,
            'old_prefix_rows_equal_to_trusted_prefix': True,
            'sealed_after_open': coord.sealed_open_counts,
            'publication_g8_confirmed': {'u': 2448, 'a': 2448, 'v': 5040},
        },
        'incremental_replay': {
            'ticks': tick_runs,
            'computing_certificates_match_inherited_all_12': final_cut_ok,
            'terminal_token': main_anchor, 'terminal_head': main_head,
            'terminal_matches_expected_2448': main_anchor == T2448 and main_head == HEAD2448,
            'terminal_certificate': main_cert,
            'terminal_certificate_matches_inherited': main_cert == TERMINAL_CERT,
            'counts': main_counts,
            'D_equals_U_at_terminal': main_anchor['u'] == main_anchor['a'] == 2448,
            'O_of_U_observation_coverage': o_u_ok,
            'archived_boundaries_match': all_archived,
            'double_confirmation_enforced': True,
            'sealed_valid_after_replay': sealed_valid_end,
            'per_confirmation_guard': True,
            'pre_reclaim_requires_archive': True,
        },
        'required_detached_evidence': tests,
        'existing_recovery_fixtures_read_only': fixtures,
        'd_audit_state': docs,
        'preservation': {
            'src2244_files': len(inv2244_b), 'src2448_files': len(inv2448_b),
            'src2244_inventory_sha_before': inv_sha(inv2244_b),
            'src2244_inventory_sha_after': inv_sha(inv2244_a),
            'src2448_inventory_sha_before': inv_sha(inv2448_b),
            'src2448_inventory_sha_after': inv_sha(inv2448_a),
            'sources_unchanged': inv2244_b == inv2244_a and inv2448_b == inv2448_a,
            'stage_files': len(stage_inv_b),
            'stage_inventory_sha_before': inv_sha(stage_inv_b),
            'stage_inventory_sha_after': inv_sha(stage_inv_a),
            'clean_stage_unchanged_by_tests': stage_inv_b == stage_inv_a,
        },
        'zeros': {'new_advances': 0, 'new_authority_transactions': 0, 'new_reference': 0,
                  'native_units_run': 0, 'original_files_written': 0},
        'live_204_unit_regression': {
            'status': 'BLOCKED_NO_D_READY',
            'executed': False,
            'missing_conditions': [
                'D independent 2448 terminal and group-9 post-audit',
                'D explicit READY on exact frozen new candidate and zero-advance verification',
                'A activation binding candidate/D commits, program SHA, host/resources and absence of conflicts',
            ],
        },
        'open_items': [
            'live authority write path (real advance/confirm/observe/archive/publish/reclaim) not executed',
            'active native tail / concurrent writer / power loss / independent persistence domain not proven',
            'real live cold-recovery from coordinator persisted boundary not executed',
            'actual live coordinator cost profile vs 3394.208s/3376.161s not measured',
            'conditional single 204-unit engineering regression not authorized until D READY + A activation',
            'scientific natural history unchanged; 9b/10 and I1/I2 remain unpassed; M5 sole formal authority',
        ],
    }
    result_bytes = (json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode()
    out_r = Path(args.out_result); out_t = Path(args.out_timing)
    out_r.parent.mkdir(parents=True, exist_ok=True); out_t.parent.mkdir(parents=True, exist_ok=True)
    out_r.write_bytes(result_bytes)
    out_t.write_text(json.dumps(timing, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps({'status': result['status'], 'result_sha256': H(result_bytes),
                      'result_path': str(out_r), 'timing_path': str(out_t),
                      'all_required_evidence_passed': all(v['passed'] for v in tests.values())
                      and fixtures['passed'] and result['preservation']['sources_unchanged']
                      and result['preservation']['clean_stage_unchanged_by_tests']
                      and result['incremental_replay']['computing_certificates_match_inherited_all_12']
                      and result['incremental_replay']['terminal_matches_expected_2448']
                      and result['incremental_replay']['terminal_certificate_matches_inherited']},
                     ensure_ascii=False, sort_keys=True))

if __name__ == '__main__':
    main()
