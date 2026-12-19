"""F4 remediation: whole-machine authority service binding.

Frozen M5 sources are read only and hash-verified.  The only source substitution
is the confirmation bound 1217 -> MAX_UNIT, exactly as in primary long/ledger.py.
The frozen serve() IPC dispatcher is invoked unchanged; its Ledger factory is
bound to a proxy whose recover() is the whole-machine fixture check (the frozen
M5 recover()/prepare() remain dense-word/import only and are not claimed as
whole-machine implementations).  No natural root advance is accepted.
"""
import gzip, hashlib, json, os, sys
from pathlib import Path
if not __debug__: raise RuntimeError('assertions required')
ROOT_DIR = Path(os.environ.get('F4_ROOT', Path(__file__).resolve().parents[2])).resolve()
PRIMARY = ROOT_DIR / 'artifacts' / 'D09_I08_ORIGIN144'
DESIGN = ROOT_DIR / 'design'
AUTH_SRC = ROOT_DIR / 'engineering' / 'd09' / 'authority.py'
ARCHIVE_SRC = DESIGN / 'd04_stream_archive.py'
H = lambda b: hashlib.sha256(b).hexdigest()
assert H(AUTH_SRC.read_bytes()) == 'b7a63ddef61466e1ef6979e5598d7509da853783434f72f4fa3509043cba10a0'
assert H(ARCHIVE_SRC.read_bytes()) == 'c3b5ebbbf4ae0ac0f5f8c2577a1a66b124d7812815f633d870e7bb1c673f4586'
_source = AUTH_SRC.read_text()
assert _source.count('1<=i<=1217') == 1
_ns = {'__file__': str(AUTH_SRC)}
exec(compile(_source.replace('1<=i<=1217', '1<=i<=MAX_UNIT'), str(AUTH_SRC), 'exec'), _ns)
J = _ns['J']; require = _ns['require']; Segment = _ns['Segment']
paths = _ns['paths']; root_anchor = _ns['root_anchor']; name = _ns['name']
projection = _ns['projection']; publish = _ns['publish']
reclaim_copies = _ns['reclaim_copies']; put = _ns['put']
SPEC_VALUE = H(b'I08-required-events-slots-receipt-v1')
LIMIT = 4352
B = 272
ROW_LIMIT = 65536
archive_mod = sys.modules.get('d04_stream_archive')

def configure(root_bytes, limit=LIMIT):
    _ns['ROOT'] = H(root_bytes)
    _ns['SPEC'] = SPEC_VALUE
    _ns['MAX_UNIT'] = limit
    return H(root_bytes)

def fixture():
    root = (PRIMARY / 'long' / 'fixture.json').read_bytes()
    rows = gzip.decompress((PRIMARY / 'long' / 'verified.jsonl.gz').read_bytes()).splitlines(keepends=True)
    assert len(rows) == 4352 and all(b.endswith(b'\n') for b in rows)
    root_obj = json.loads(root)
    assert J(root_obj) == root
    assert H(root) == '591586ca88f731899a7fed4f35db47bfa38eac364f0d3c4d3917270e38e7ac9b'
    return root, rows

def obs_check(l, i, b, archived):
    r = l.one('select h,unit from obs where i=?', i)
    if not r: return False
    v = projection(b)
    require(r == (H(v), H(b)), 'observation digest')
    p = l.o / name(i)
    if not archived or p.exists():
        require(p.read_bytes() == v, 'observation file')
    return True

def whole_recover(l, root_bytes, limit=LIMIT, advance=False):
    """Read-only recovery validation for the 4352-unit synthetic whole machine."""
    if advance: raise ValueError('advance closed for whole-machine fixture')
    t = l.state(); u, a = t['u'], t['a']
    if t['locked']:
        return dict(status='CONFLICT', u=u, a=a, d=u, head=t['unit'], token=t)
    require(0 <= a <= u <= limit and u - a <= B, 'bounds')
    require(a == limit or a % B == 0, 'boundary')
    root_obj = json.loads(root_bytes)
    require(J(root_obj) == root_bytes, 'root canonical')
    z = root_anchor(root_obj)
    prior = root_obj
    complete = True
    for (i,) in l.sql('select i from archives where i>0 order by i'):
        m = l.archived(i)
        require(m['first'] == z['index'] + 1 and i == min(z['index'] + B, limit), 'archive order')
        z = l.segment(m)
        require(z == l.anchor(i), 'archive anchor')
        with gzip.open(paths(l.a, m)[0], 'rb') as f:
            for k in range(m['first'], i + 1):
                b = f.readline(ROW_LIMIT + 1)
                require(b and b.endswith(b'\n'), 'archive row')
                if not obs_check(l, k, b, True): complete = False
                prior = json.loads(b)['state']
    require(z == l.anchor(a), 'tail anchor')
    tail = Segment(root_obj, z, ROW_LIMIT)
    missing = None
    for i in range(a + 1, u + 1):
        b = l.original(i); tail.add(b)
        x = json.loads(b)
        require((H(b), x['before'], x['after']) == l.unit(i), 'tail unit')
        prior = x['state']
        if not obs_check(l, i, b, False):
            require(i == u, 'obs gap')
            missing = b; complete = False
    require(tail.head['digest'] == t['unit'], 'tail digest')
    require(H(J(prior)) == l.unit(u)[2], 'last state')
    names = {p.name for p in l.s.glob('*.unit')}
    allowed = {name(i) for i in range(1, min(u + 1, limit) + 1)}
    require(names <= allowed, 'spool gap')
    pending = name(u + 1) in names and u + 1 <= limit
    if not complete: status = 'OBSERVATION_INCOMPLETE'
    elif pending: status = 'RECOVERY_REQUIRED'
    elif u == limit: status = 'BUDGET_END'
    else: status = 'READY'
    return dict(status=status, u=u, a=a, d=u + int(pending), head=t['unit'], token=t,
                missing=missing is not None)

def fixture_precheck(real, root_bytes, rows_path, limit=LIMIT):
    """Fixture-only prefix check (analogous to test prepare): verify canonical
    fixture rows chain from the synthetic root and populate checked digests.
    It mutates no ledger runs/units/archives/obs rows and rejects any other root."""
    require(H(root_bytes) == '591586ca88f731899a7fed4f35db47bfa38eac364f0d3c4d3917270e38e7ac9b', 'fixture root')
    rows = gzip.decompress(Path(rows_path).read_bytes()).splitlines(keepends=True)
    require(len(rows) >= limit, 'fixture length')
    root_obj = json.loads(root_bytes)
    seg = Segment(root_obj, root_anchor(root_obj), ROW_LIMIT)
    checked = {}
    for i in range(1, limit + 1):
        b = rows[i - 1]; seg.add(b); checked[i] = H(b)
    real.checked = checked
    return dict(index=limit, digest=seg.head['digest'], rows=limit, checked=limit)

class _Proxy:
    def __init__(self, real, root_bytes, limit, rows_path):
        self._real = real; self._root = root_bytes; self._limit = limit
        self._rows_path = rows_path
    def __getattr__(self, k):
        return getattr(self._real, k)
    def prepare(self, *a, **k):
        return fixture_precheck(self._real, self._root, self._rows_path, self._limit)
    def recover(self, advance=False):
        return whole_recover(self._real, self._root, self._limit, advance)

def serve_bound(conn, home, w, epoch, create, root_path, rows_path, limit=LIMIT):
    home, w = Path(home), Path(w)
    root_path, rows_path = Path(root_path), Path(rows_path)
    root_bytes = root_path.read_bytes()
    configure(root_bytes, limit)
    orig_Ledger = _ns['Ledger']
    def factory(home, w, epoch, create):
        return _Proxy(orig_Ledger(home, w, epoch, create), root_bytes, limit, rows_path)
    _ns['Ledger'] = factory
    _ns['serve'](conn, home, w, epoch, create)

def legacy_scope_probe():
    """Record why frozen M5 recover/prepare are not whole-machine paths."""
    lines = _source.splitlines()
    hits = []
    for n, line in enumerate(lines, 1):
        if '1217' in line or '1215' in line:
            hits.append([n, line.strip()])
    return dict(
        frozen_recover_has_dense_bounds=[n for n, _ in hits if n > 100] or [n for n, _ in hits],
        hardcoded_1217_1215_lines=[[n, s] for n, s in hits],
        dense_worker=("worker(stage,self.w/'root',u,t['unit'],...)" in _source),
        substitute_confirm_bound_only=True,
        whole_machine_recovery='service.whole_recover (remediation binding); frozen recover/prepare not claimed',
    )
