"""Zero-advance actual M3/M7 integration comparison of the I08 bounded
packed-observation fallback candidate on the frozen 2240 interrupted scene
and read-only 2244/2448 work scenes. No unit/transaction/reference generation.

Original arms are the configured frozen M7-T-G stack; candidate arms are an
independent derived class replacing only effective Tail._obs_complete using
the pinned active_obs/live_obs_batch.build_for_resident construction.
"""
import fcntl, hashlib, importlib.util, json, os, resource, shutil, sqlite3, sys, tempfile, time
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
DEPS = Path('/tmp/d09_m7te_audit')
M5 = DEPS / 'm5'
SCENE = Path('/tmp/d09_s132_scene')
WORK132 = Path('/tmp/asm_ext_host_tf2_20261217/work132')
WORK2448 = Path('/tmp/asm_ext_host_tg_20261217/work2448')
CAND_PATH = HERE.parent / 'integration' / 'active_obs' / 'live_obs_batch.py'

H = lambda b: hashlib.sha256(b).hexdigest()
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':')).encode()


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def filehash(p):
    p = Path(p)
    h = hashlib.sha256()
    with p.open('rb') as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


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
    'scene_2240': {'counts': {'files': 2359, 'dirs': 11, 'symlinks': 0, 'bytes': 244305385, 'pycache_dirs': 0},
                   'tree_sha256': '433f5605aeab89fef309c0e58cfa7da51d1b05979f43042aec1f12ec08659cd8'},
    'work132_2244': {'counts': {'files': 2360, 'dirs': 11, 'symlinks': 0, 'bytes': 244373512, 'pycache_dirs': 0},
                     'tree_sha256': '0f07d42b04dd307f916d0425b9f91fe02c4a63d2a028cd970c8c9c889204008c'},
    'work2448_2448': {'counts': {'files': 2515, 'dirs': 11, 'symlinks': 0, 'bytes': 267317401, 'pycache_dirs': 0},
                      'tree_sha256': '34da0312d2308a1829f2b4de99ff25c3799b804a789f76164964f5c15aad7e08'},
}
SCENE_DB_SHA = 'eac170968250cd1f63e721b80dc5235000493d26e00441e94e673ebfe216dd53'
WORK132_DB_SHA = '81aa9e4ecf69121fc76828f884d5ee9b41fbc0ab5f8d9ec504526c75c70356e0'
WORK2448_DB_SHA = 'b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69'

EXPECTED_2240_TOKEN = {
    'u': 2240, 'a': 2227, 'v': 4610, 'locked': False,
    'unit': 'e8f379f370226f012c1600a0f03723ce365c9df99b186ca70ae846a4059f3ff6',
    'archive': '8a778448eab125174476a52ff2428fd2490c99ee7c841316d6e190a8e54c9d77',
}
EXPECTED_2240_HEAD = {
    'index': 2240, 'digest': 'e8f379f370226f012c1600a0f03723ce365c9df99b186ca70ae846a4059f3ff6',
    'state': '5f08fd8c3410b380cbf8ba46b2d5263946c770ae53007d19b56afacb30248627',
}
EXPECTED_2240_AUTH = {
    'u': 2240, 'a': 2227, 'has_tail': False, 'tail_unit': None, 'reason': 'initialize',
    'rows_validated': 2240, 'archive_rows': 2227, 'spool_rows': 13, 'history_rows': 2240,
    'observation_sealed': 2239, 'observation_missing': 1, 'sealed_files': 77,
    'sealed_counts': {'files': 77, 'bytes': 236510188},
}
EXPECTED_2240_RECEIPT_ROW_SHA = 'b051b2e1b3701de567ef47c8ed50acf4a98f556d2a91ae405719aa0120f3cb87'
EXPECTED_2240_LEASES = {'files': 77, 'bytes': 236510188}
EXPECTED_FALLBACK_CHECK_DELTA = 315392

EXPECTED_132_TOKEN = {
    'u': 2244, 'a': 2244, 'v': 4620, 'locked': False,
    'unit': '6f36b002d8c1b2bc9ab95f73e89c9fb2c840842461ae02354036da1a19c87d44',
    'archive': '6968f45d48d3ea5a41939a4fa1b098838646e8067e1bdde90a181fda9c999e79',
}
EXPECTED_132_HEAD = {
    'index': 2244, 'digest': '6f36b002d8c1b2bc9ab95f73e89c9fb2c840842461ae02354036da1a19c87d44',
    'state': 'fd632d960a7a57e0393f355051e03533d47b3d7963cfcb1d27630f02e8b3ea70',
}
EXPECTED_132_AUTH = {
    'u': 2244, 'a': 2244, 'has_tail': False, 'tail_unit': None, 'reason': 'initialize',
    'rows_validated': 2244, 'archive_rows': 2244, 'spool_rows': 0, 'history_rows': 2244,
    'observation_sealed': 2244, 'observation_missing': 0, 'sealed_files': 84,
    'sealed_counts': {'files': 84, 'bytes': 236582154},
}
EXPECTED_2448_TOKEN = {
    'u': 2448, 'a': 2448, 'v': 5040, 'locked': False,
    'unit': '9af729c8b918b137bceed1ba5e33d15e2a2f2d953a76bdbacf6a2a29d4f68331',
    'archive': '395b8d6c52ff70f8049408c43f177af81bc1ed9e37269f50c97ef5de0e27600d',
}
EXPECTED_2448_HEAD = {
    'index': 2448, 'digest': '9af729c8b918b137bceed1ba5e33d15e2a2f2d953a76bdbacf6a2a29d4f68331',
    'state': '758521de23b4865ecf3ecbc799fb4779c02bd0864047dc36caab3d91abe744a2',
}
EXPECTED_2448_AUTH = {
    'u': 2448, 'a': 2448, 'has_tail': False, 'tail_unit': None, 'reason': 'initialize',
    'rows_validated': 2448, 'archive_rows': 2448, 'spool_rows': 0, 'history_rows': 2448,
    'observation_sealed': 2448, 'observation_missing': 0, 'sealed_files': 9,
    'sealed_counts': {'files': 9, 'bytes': 258102530},
}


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
            b = p.read_bytes()
            total += len(b)
            files[rel] = H(b)
            digest.update(rel.encode() + b'\0' + files[rel].encode() + b'\n')
    return {
        'files': files,
        'dirs': sorted(dirs),
        'symlinks': syms,
        'counts': {'files': len(files), 'dirs': len(dirs), 'symlinks': len(syms),
                   'bytes': total, 'pycache_dirs': pycache},
        'tree_sha256': digest.hexdigest(),
    }


def info_summary(info):
    return {'counts': info['counts'], 'tree_sha256': info['tree_sha256']}


class PreadCounter:
    def __init__(self):
        self.calls = 0
        self.bytes = 0
        self.hook = None
        self.orig = None

    def __enter__(self):
        self.orig = os.pread

        def wrapped(fd, n, off):
            self.calls += 1
            if self.hook is not None:
                self.hook(self.calls, fd, n, off)
            b = self.orig(fd, n, off)
            self.bytes += len(b)
            return b

        os.pread = wrapped
        return self

    def __exit__(self, exc_type, exc, tb):
        os.pread = self.orig
        return False


def sorted_obj(x):
    if isinstance(x, dict):
        return {k: sorted_obj(v) for k, v in sorted(x.items())}
    if isinstance(x, list):
        return [sorted_obj(v) for v in x]
    return x


def norm_auths(auths):
    out = []
    for a in auths:
        d = {k: v for k, v in a.items() if k not in ('ns', 'worker_pid', 'iid')}
        out.append(sorted_obj(d))
    return out


def norm_workers(calls):
    kinds = Counter(c['kind'] for c in calls)
    return {'total': len(calls), 'kinds': dict(sorted(kinds.items())),
            'advance_calls': kinds.get('advance', 0)}


def norm_stats(stats):
    out = {}
    for phase, d in sorted(stats.items()):
        out[phase] = {k: int(v) for k, v in sorted(d.items()) if not k.endswith('_ns')}
    return out


def measure(a, pc, timing, key, fn):
    c0 = a.seals.checks
    n0 = pc.calls
    b0 = pc.bytes
    t0 = time.perf_counter()
    try:
        val = fn()
        rec = {'ok': True, 'value': val}
    except Exception as e:
        rec = {'ok': False, 'error_type': type(e).__name__, 'error': str(e)}
    dt = time.perf_counter() - t0
    rec['pread_calls'] = pc.calls - n0
    rec['pread_bytes'] = pc.bytes - b0
    rec['lease_checks'] = a.seals.checks - c0
    timing[key] = dt
    return rec


def quarantine(w):
    q = w / 'integrated/writer/m3-active-nzmsa1ji'
    t = w / 'integrated/writer/preserved-m3-active-nzmsa1ji'
    need(q.is_dir() and not q.is_symlink(), 'scene active residue existence')
    need(not os.path.lexists(t), 'quarantine target absent')
    q.rename(t)
    fd = os.open(w / 'integrated/writer', os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def clone_scene(td, prep=None):
    w = Path(td) / 'work'
    shutil.copytree(SCENE, w)
    if prep:
        prep(w)
    return w


def validate_construction(m, base, batch):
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
    public_keys = {k for k in Cand.__dict__ if not k.startswith('__')}
    need(public_keys == {'_obs_complete'}, 'unexpected candidate changes')
    names = set()
    for owner in base.__mro__:
        for name, val in owner.__dict__.items():
            if name.startswith('__') or name == '_obs_complete':
                continue
            names.add(name)
            need(getattr(Cand, name) is getattr(base, name), 'effective member changed ' + name)
    need(Cand._obs_complete is cand_fn, 'candidate method missing')
    need(base._obs_complete is not cand_fn, 'candidate replaced base in place')
    og = base._obs_complete.__globals__
    cg = cand_fn.__globals__
    extra = sorted(set(cg) - set(og))
    missing = sorted(set(og) - set(cg))
    changed = sorted(k for k in og if k in cg and k != '_obs_complete' and not (cg[k] is og[k] or cg[k] == og[k]))
    need(extra == ['packed_verify'] and not missing and not changed, 'candidate globals changed')
    need(cg.get('_obs_complete') is cand_fn, 'candidate self binding')
    need(cg['packed_verify'] is batch.packed_verify, 'candidate packed_verify identity')
    return Cand, cand_fn, {
        'derived_mro': [x.__name__ for x in Cand.__mro__],
        'only_effective_replacement': '_obs_complete',
        'base_members_identical': True,
        'globals_added_only': ['packed_verify'],
        'packed_verify_identity': True,
        'wrong_effective_method_rejected': wrong,
    }


def run_main_arm(arm, cls, timing):
    tag = 'scene2240.' + arm
    with tempfile.TemporaryDirectory(prefix='d09-obs-main-') as td:
        t0 = time.perf_counter()
        w = clone_scene(td, quarantine)
        timing[tag + '.clone_and_quarantine'] = time.perf_counter() - t0
        t0 = time.perf_counter()
        baseline = tree_info(w)
        timing[tag + '.baseline_inventory'] = time.perf_counter() - t0
        m.reset()
        with PreadCounter() as pc:
            a = cls(w / 'integrated')
            try:
                ops = {}
                ops['recover'] = measure(a, pc, timing, tag + '.recover', lambda: a.act('recover'))
                ops['recover']['head'] = sorted_obj(a.worker_head)
                ops['recover']['worker'] = norm_workers(m.WORKER_CALLS)
                ops['recover']['auths'] = norm_auths(m.FULL_AUTHS)
                ops['recover']['seals_counts'] = a.seals.counts()
                ops['recover']['packed_groups'] = len(a.reader.groups)
                ops['recover']['obs_sealed'] = len(a.obs_sealed)
                ops['recover']['snap_obs'] = len(a.snap_obs)
                need(ops['recover']['ok'] and ops['recover']['value'] == {'token': EXPECTED_2240_TOKEN, 'status': 'OBSERVATION_INCOMPLETE'}, 'recover result ' + arm)
                need(ops['recover']['head'] == EXPECTED_2240_HEAD, 'recover head ' + arm)
                need(ops['recover']['seals_counts'] == EXPECTED_2240_LEASES, 'recover seals ' + arm)
                need(ops['recover']['packed_groups'] == 8 and ops['recover']['obs_sealed'] == 2239 and ops['recover']['snap_obs'] == 2239, 'packed counts ' + arm)
                need(len(ops['recover']['auths']) == 1 and ops['recover']['auths'][0] == EXPECTED_2240_AUTH, 'recover auths ' + arm)
                need(ops['recover']['worker']['total'] == 134 and ops['recover']['worker']['advance_calls'] == 0, 'recover worker ' + arm)

                ops['inspect'] = measure(a, pc, timing, tag + '.inspect', lambda: a.inspect(False))
                need(ops['inspect']['ok'] and ops['inspect']['value'] == 'OBSERVATION_INCOMPLETE', 'inspect status ' + arm)

                ops['receipt'] = measure(a, pc, timing, tag + '.receipt', lambda: a.act('receipt', 2240))
                need(ops['receipt']['ok'], 'receipt ' + arm)
                rv = ops['receipt']['value']
                need(rv['token'] == EXPECTED_2240_TOKEN and rv['status'] == 'OBSERVATION_INCOMPLETE', 'receipt token/status ' + arm)
                need(rv['digest'] == EXPECTED_2240_HEAD['digest'], 'receipt digest ' + arm)
                ops['receipt']['row_sha256'] = H(json.dumps(rv['row'], sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode())
                need(ops['receipt']['row_sha256'] == EXPECTED_2240_RECEIPT_ROW_SHA, 'receipt row ' + arm)
                del ops['receipt']['value']['row']
                ops['receipt']['value']['row_sha256'] = ops['receipt']['row_sha256']

                ops['finish'] = measure(a, pc, timing, tag + '.finish', lambda: a.act('finish'))
                need(not ops['finish']['ok'] and ops['finish']['error_type'] == 'ValueError' and ops['finish']['error'] == 'incomplete', 'finish error ' + arm)

                negs = {}
                for op, idx in [('advance', 2241), ('confirmUnit', 2241), ('observe', 2241),
                                ('packSegment', 2244), ('confirmArchive', 2244), ('reclaim', 2244)]:
                    rec = measure(a, pc, timing, tag + '.neg.' + op + '.' + str(idx),
                                  lambda op=op, idx=idx: a.act(op, idx))
                    need(not rec['ok'] and rec['error_type'] == 'ValueError' and rec['error'] == 'NO_ADVANCE_AUTHORIZATION', 'negative ' + op + ' ' + arm)
                    need(rec['pread_calls'] == 0 and rec['pread_bytes'] == 0 and rec['lease_checks'] == 0, 'negative read ' + op + ' ' + arm)
                    negs[op + ':' + str(idx)] = rec
                rec = measure(a, pc, timing, tag + '.neg.inspect_true', lambda: a.inspect(True))
                need(not rec['ok'] and rec['error'] == 'NO_ADVANCE_AUTHORIZATION', 'inspect(True) ' + arm)
                negs['inspect(True)'] = rec
                rec = measure(a, pc, timing, tag + '.neg.publish', lambda: a.publish())
                need(not rec['ok'] and rec['error'] == 'NO_PUBLICATION_AUTHORIZATION', 'publish negative ' + arm)
                negs['publish'] = rec
                ops['negative'] = negs

                state = a.l.state()
                head = a.worker_head
                ops['post_state'] = {
                    'token': sorted_obj(state), 'head': sorted_obj(head),
                    'seals_counts': a.seals.counts(), 'auth_count': len(m.FULL_AUTHS),
                    'worker': norm_workers(m.WORKER_CALLS),
                }
                need(state == EXPECTED_2240_TOKEN and head == EXPECTED_2240_HEAD, 'post state ' + arm)
                need(ops['post_state']['seals_counts'] == EXPECTED_2240_LEASES, 'post seals ' + arm)
                stats = norm_stats(m.STATS)
                auths = norm_auths(m.FULL_AUTHS)
                workers = norm_workers(m.WORKER_CALLS)
            finally:
                a.close()
        t0 = time.perf_counter()
        after = tree_info(w)
        timing[tag + '.final_inventory'] = time.perf_counter() - t0
        db_sha = filehash(w / 'integrated/authority/ledger.db')
        need(db_sha == SCENE_DB_SHA, 'DB changed ' + arm)
        need(after['files'] == baseline['files'] and after['dirs'] == baseline['dirs'] and after['symlinks'] == baseline['symlinks'], 'clone originals changed ' + arm)
        return {
            'ops': ops,
            'stats_normalized': stats,
            'worker_summary': workers,
            'auths': auths,
            'db_sha256': db_sha,
            'clone_tree_sha256': after['tree_sha256'],
            'clone_unchanged_after_quarantine': True,
            'zero_advance': workers['advance_calls'] == 0,
        }


def parity_of_arms(arms):
    o = arms['original']
    c = arms['candidate']
    semantic_ops = {}
    for k in o['ops']:
        if k in ('recover', 'inspect', 'finish'):
            vo = {kk: vv for kk, vv in o['ops'][k].items() if kk not in ('pread_calls', 'pread_bytes', 'lease_checks')}
            vc = {kk: vv for kk, vv in c['ops'][k].items() if kk not in ('pread_calls', 'pread_bytes', 'lease_checks')}
            need(vo == vc, 'semantic op mismatch ' + k)
            semantic_ops[k] = True
        elif k == 'receipt':
            vo = {kk: vv for kk, vv in o['ops'][k].items() if kk not in ('pread_calls', 'pread_bytes', 'lease_checks', 'row_sha256')}
            vc = {kk: vv for kk, vv in c['ops'][k].items() if kk not in ('pread_calls', 'pread_bytes', 'lease_checks', 'row_sha256')}
            need(vo == vc and o['ops'][k]['row_sha256'] == c['ops'][k]['row_sha256'], 'receipt mismatch')
            semantic_ops[k] = True
        elif k == 'negative':
            need(set(o['ops'][k]) == set(c['ops'][k]), 'negative keys')
            for nk in o['ops'][k]:
                need(o['ops'][k][nk]['error'] == c['ops'][k][nk]['error'] and o['ops'][k][nk]['error_type'] == c['ops'][k][nk]['error_type'], 'negative mismatch ' + nk)
            semantic_ops[k] = True
        elif k == 'post_state':
            need(o['ops'][k] == c['ops'][k], 'post state mismatch')
            semantic_ops[k] = True
    for k in ('recover', 'inspect', 'receipt', 'finish'):
        need(o['ops'][k]['pread_calls'] == c['ops'][k]['pread_calls'] and
             o['ops'][k]['pread_bytes'] == c['ops'][k]['pread_bytes'], 'pread mismatch ' + k)
        need(o['ops'][k]['lease_checks'] - c['ops'][k]['lease_checks'] == EXPECTED_FALLBACK_CHECK_DELTA,
             'lease delta mismatch ' + k)
    need(o['stats_normalized'] == c['stats_normalized'], 'stats mismatch')
    need(o['worker_summary'] == c['worker_summary'], 'worker mismatch')
    need(o['auths'] == c['auths'], 'auths mismatch')
    need(o['db_sha256'] == c['db_sha256'] == SCENE_DB_SHA, 'db mismatch')
    need(o['clone_tree_sha256'] == c['clone_tree_sha256'], 'clone tree mismatch')
    need(o['zero_advance'] and c['zero_advance'], 'advance occurred')
    return {
        'semantic_ops_equal': semantic_ops,
        'pread_calls_bytes_equal_by_op': True,
        'lease_checks_old_minus_candidate_by_op': {k: o['ops'][k]['lease_checks'] - c['ops'][k]['lease_checks'] for k in ('recover', 'inspect', 'receipt', 'finish')},
        'expected_lease_check_delta': EXPECTED_FALLBACK_CHECK_DELTA,
        'normalized_stats_equal': True,
        'worker_calls_equal': True,
        'auths_equal': True,
        'db_and_receipts_unchanged': True,
        'old_originals_unchanged': True,
        'zero_advance': True,
        'zero_authority_transactions': True,
        'zero_reference': True,
    }


def strip_metrics(x):
    if isinstance(x, dict):
        return {k: strip_metrics(v) for k, v in x.items()
                if k not in ('pread_calls', 'pread_bytes', 'lease_checks')}
    if isinstance(x, list):
        return [strip_metrics(v) for v in x]
    return x


def fault_pair(label, prep, action, timing):
    arms = {}
    for arm, cls in [('original', base_cls), ('candidate', cand_cls)]:
        with tempfile.TemporaryDirectory(prefix='d09-obs-fault-') as td:
            w = clone_scene(td, prep)
            m.reset()
            with PreadCounter() as pc:
                a = cls(w / 'integrated')
                try:
                    rec = action(w, a, m, pc, timing, label, arm)
                finally:
                    a.close()
            arms[arm] = rec
    need(strip_metrics(arms['original']) == strip_metrics(arms['candidate']),
         'fault arm parity ' + label)
    return {'original': arms['original'], 'candidate': arms['candidate'], 'parity': True}


def build_faults(timing):
    faults = {}

    def prep_none(w):
        pass

    def prep_q(w):
        quarantine(w)

    def prep_stage(w):
        quarantine(w)
        (w / 'integrated/writer/inflight').mkdir()

    def prep_pack_tamper(w):
        quarantine(w)
        p = w / 'integrated/packs/group-00.pack'
        b = p.read_bytes()
        p.write_bytes(b[:-1] + bytes([b[-1] ^ 1]))

    def prep_catalog_tamper(w):
        quarantine(w)
        p = w / 'integrated/packs/catalog.json'
        p.write_bytes(p.read_bytes() + b'\n')

    def prep_wrong_db_hash(w):
        quarantine(w)
        db = w / 'integrated/authority/ledger.db'
        con = sqlite3.connect(str(db))
        try:
            con.execute('update obs set h=? where i=1', ('0' * 64,))
            con.commit()
        finally:
            con.close()

    # 1. original preserved-active-residue fault (no quarantine)
    def act_residue(w, a, m, pc, timing, label, arm):
        r1 = measure(a, pc, timing, f'{label}.{arm}.recover', lambda: a.act('recover'))
        r2 = measure(a, pc, timing, f'{label}.{arm}.inspect', lambda: a.inspect(False))
        for r in (r1, r2):
            need(not r['ok'] and r['error'] == 'PRESERVED_ACTIVE_RESIDUE', 'residue error ' + arm)
            need(r['pread_calls'] == 0 and r['lease_checks'] == 0, 'residue counters ' + arm)
        out = {'recover': r1, 'inspect': r2, 'seals': len(a.seals), 'checks': a.seals.checks,
               'auths': len(m.FULL_AUTHS), 'worker_calls': len(m.WORKER_CALLS),
               'pread_calls': pc.calls, 'pread_bytes': pc.bytes}
        need(out['seals'] == 0 and out['checks'] == 0 and out['auths'] == 0 and out['worker_calls'] == 0 and pc.calls == 0, 'residue side effects ' + arm)
        return out

    faults['preserved_active_residue'] = fault_pair('preserved_active_residue', prep_none, act_residue, timing)

    # 2. preserved stage (quarantine + inflight dir)
    def act_stage(w, a, m, pc, timing, label, arm):
        r1 = measure(a, pc, timing, f'{label}.{arm}.recover', lambda: a.act('recover'))
        r2 = measure(a, pc, timing, f'{label}.{arm}.inspect', lambda: a.inspect(False))
        for r in (r1, r2):
            need(not r['ok'] and r['error'] == 'PRESERVED_STAGE', 'stage error ' + arm)
            need(r['pread_calls'] == 0 and r['lease_checks'] == 0, 'stage counters ' + arm)
        out = {'recover': r1, 'inspect': r2, 'seals': len(a.seals), 'checks': a.seals.checks,
               'auths': len(m.FULL_AUTHS), 'worker_calls': len(m.WORKER_CALLS),
               'pread_calls': pc.calls, 'pread_bytes': pc.bytes}
        need(out['seals'] == 0 and out['checks'] == 0 and out['auths'] == 0 and out['worker_calls'] == 0 and pc.calls == 0, 'stage side effects ' + arm)
        return out

    faults['preserved_stage'] = fault_pair('preserved_stage', prep_stage, act_stage, timing)

    # 3. packed original tamper (sealed content mismatch)
    def act_pack_tamper(w, a, m, pc, timing, label, arm):
        r = measure(a, pc, timing, f'{label}.{arm}.recover', lambda: a.act('recover'))
        need(not r['ok'] and r['error_type'] == 'Invalid' and r['error'] == 'sealed content mismatch', 'pack tamper error ' + arm)
        out = {'recover': r, 'seals': len(a.seals), 'checks': a.seals.checks,
               'auths': len(m.FULL_AUTHS), 'worker_calls': len(m.WORKER_CALLS),
               'pread_calls': pc.calls, 'pread_bytes': pc.bytes}
        need(out['seals'] == 0 and out['checks'] == 0 and out['auths'] == 0 and out['worker_calls'] == 0, 'pack tamper side effects ' + arm)
        return out

    faults['packed_original_tamper'] = fault_pair('packed_original_tamper', prep_pack_tamper, act_pack_tamper, timing)

    # 4. catalog tamper
    def act_catalog_tamper(w, a, m, pc, timing, label, arm):
        r = measure(a, pc, timing, f'{label}.{arm}.recover', lambda: a.act('recover'))
        need(not r['ok'] and r['error'] == 'catalog identity', 'catalog tamper error ' + arm)
        out = {'recover': r, 'seals': len(a.seals), 'checks': a.seals.checks,
               'auths': len(m.FULL_AUTHS), 'worker_calls': len(m.WORKER_CALLS)}
        need(out['seals'] == 0 and out['checks'] == 0 and out['auths'] == 0 and out['worker_calls'] == 0, 'catalog tamper side effects ' + arm)
        return out

    faults['catalog_tamper'] = fault_pair('catalog_tamper', prep_catalog_tamper, act_catalog_tamper, timing)

    # 5. root tamper after successful hot recovery
    def act_root_tamper(w, a, m, pc, timing, label, arm):
        r0 = measure(a, pc, timing, f'{label}.{arm}.recover', lambda: a.act('recover'))
        need(r0['ok'] and r0['value']['status'] == 'OBSERVATION_INCOMPLETE', 'root tamper initial recover ' + arm)
        root = w / 'integrated/writer/root'
        b = root.read_bytes()
        root.write_bytes(b[:-1] + bytes([b[-1] ^ 1]))
        r1 = measure(a, pc, timing, f'{label}.{arm}.inspect', lambda: a.inspect(False))
        r2 = measure(a, pc, timing, f'{label}.{arm}.recover2', lambda: a.act('recover'))
        for r in (r1, r2):
            need(not r['ok'] and r['error'] == 'wrong root', 'root tamper error ' + arm)
            need(r['pread_calls'] == 0 and r['lease_checks'] == 0, 'root tamper counters ' + arm)
        out = {'initial_recover': r0, 'inspect': r1, 'recover_again': r2,
               'seals': len(a.seals), 'seals_counts': a.seals.counts(),
               'auths': len(m.FULL_AUTHS), 'worker_calls': len(m.WORKER_CALLS)}
        need(out['seals'] == 77 and out['seals_counts'] == EXPECTED_2240_LEASES and out['auths'] == 1 and out['worker_calls'] == 134, 'root tamper side effects ' + arm)
        return out

    faults['root_tamper_after_auth'] = fault_pair('root_tamper_after_auth', prep_q, act_root_tamper, timing)

    # 6. wrong real authority observation hash in cloned DB
    def act_wrong_db(w, a, m, pc, timing, label, arm):
        r = measure(a, pc, timing, f'{label}.{arm}.recover', lambda: a.act('recover'))
        need(not r['ok'] and r['error_type'] == 'ValueError' and r['error'] == 'packed observation', 'wrong DB hash error ' + arm)
        out = {'recover': r, 'seals': len(a.seals), 'checks': a.seals.checks,
               'auths': len(m.FULL_AUTHS), 'worker_calls': len(m.WORKER_CALLS)}
        need(out['seals'] == 0 and out['checks'] == 5164 and out['auths'] == 0 and out['worker_calls'] == 134, 'wrong DB hash side effects ' + arm)
        return out

    faults['wrong_authority_observation_hash'] = fault_pair('wrong_authority_observation_hash', prep_wrong_db_hash, act_wrong_db, timing)

    # 7. intra-batch real path replacement on hot incomplete inspect
    def act_intra(w, a, m, pc, timing, label, arm):
        r0 = measure(a, pc, timing, f'{label}.{arm}.recover', lambda: a.act('recover'))
        need(r0['ok'] and r0['value']['status'] == 'OBSERVATION_INCOMPLETE', 'intra recover ' + arm)
        q = w / 'integrated/packs/group-07.pack'
        saved = w.parent / 'saved-group-07.pack'
        st = {'n': 0, 'done': False}

        def hook(call_no, fd, n, off):
            st['n'] += 1
            if st['n'] == 5:
                q.rename(saved)
                q.write_bytes(b'wrong inode')
                st['done'] = True

        pc.hook = hook
        try:
            r1 = measure(a, pc, timing, f'{label}.{arm}.inspect', lambda: a.inspect(False))
        finally:
            pc.hook = None
        need(not r1['ok'] and r1['error'] == 'lease/path identity' and st['done'], 'intra path error ' + arm)
        out = {'recover': r0, 'inspect': r1, 'triggered': st['done'],
               'seals': len(a.seals), 'seals_counts': a.seals.counts(),
               'auths': len(m.FULL_AUTHS), 'worker_calls': len(m.WORKER_CALLS)}
        if arm == 'original':
            need(r1['pread_calls'] == 5 and r1['pread_bytes'] == 395098 and r1['lease_checks'] == 778, 'intra old counts')
        else:
            need(r1['pread_calls'] == 17 and r1['pread_bytes'] == 1809612 and r1['lease_checks'] == 162, 'intra cand counts')
        need(out['seals'] == 77 and out['seals_counts'] == EXPECTED_2240_LEASES and out['auths'] == 1 and out['worker_calls'] == 134, 'intra side effects ' + arm)
        return out

    faults['intra_batch_real_path_replace'] = fault_pair('intra_batch_real_path_replace', prep_q, act_intra, timing)

    # 8. inter-batch real path swap triggered inside reader.packed at object 18
    def act_inter_swap(w, a, m, pc, timing, label, arm):
        r0 = measure(a, pc, timing, f'{label}.{arm}.recover', lambda: a.act('recover'))
        need(r0['ok'] and r0['value']['status'] == 'OBSERVATION_INCOMPLETE', 'inter swap recover ' + arm)
        orig_packed = a.reader.packed
        q = w / 'integrated/packs/group-07.pack'
        saved = w.parent / 'saved-group-07.pack'
        st = {'done': False}

        def packed(path):
            if not st['done'] and path.name == '000000000018.unit':
                q.rename(saved)
                q.write_bytes(b'wrong inode')
                st['done'] = True
            return orig_packed(path)

        a.reader.packed = packed
        try:
            r1 = measure(a, pc, timing, f'{label}.{arm}.inspect', lambda: a.inspect(False))
        finally:
            a.reader.packed = orig_packed
        need(not r1['ok'] and r1['error'] == 'lease/path identity' and st['done'], 'inter swap error ' + arm)
        out = {'recover': r0, 'inspect': r1, 'triggered': st['done'],
               'seals': len(a.seals), 'seals_counts': a.seals.counts(),
               'auths': len(m.FULL_AUTHS), 'worker_calls': len(m.WORKER_CALLS)}
        if arm == 'original':
            need(r1['pread_calls'] == 17 and r1['pread_bytes'] == 1809612 and r1['lease_checks'] == 2703, 'inter swap old counts')
        else:
            need(r1['pread_calls'] == 17 and r1['pread_bytes'] == 1809612 and r1['lease_checks'] == 239, 'inter swap cand counts')
        need(out['seals'] == 77 and out['seals_counts'] == EXPECTED_2240_LEASES and out['auths'] == 1 and out['worker_calls'] == 134, 'inter swap side effects ' + arm)
        return out

    faults['inter_batch_real_path_swap'] = fault_pair('inter_batch_real_path_swap', prep_q, act_inter_swap, timing)

    # 9. inter-batch real lease invalidation at same object 18 trigger
    def act_inter_lease(w, a, m, pc, timing, label, arm):
        r0 = measure(a, pc, timing, f'{label}.{arm}.recover', lambda: a.act('recover'))
        need(r0['ok'] and r0['value']['status'] == 'OBSERVATION_INCOMPLETE', 'lease recover ' + arm)
        orig_packed = a.reader.packed
        q = w / 'integrated/packs/group-07.pack'
        fd = a.reader.s.files[str(q)][0]
        st = {'done': False}

        def packed(path):
            if not st['done'] and path.name == '000000000018.unit':
                fcntl.fcntl(fd, 1024, 2)  # F_SETLEASE / F_UNLCK
                st['done'] = True
            return orig_packed(path)

        a.reader.packed = packed
        try:
            r1 = measure(a, pc, timing, f'{label}.{arm}.inspect', lambda: a.inspect(False))
        finally:
            a.reader.packed = orig_packed
        need(not r1['ok'] and r1['error'] == 'lease/path identity' and st['done'], 'lease error ' + arm)
        out = {'recover': r0, 'inspect': r1, 'triggered': st['done'],
               'seals': len(a.seals), 'seals_counts': a.seals.counts(),
               'auths': len(m.FULL_AUTHS), 'worker_calls': len(m.WORKER_CALLS)}
        if arm == 'original':
            need(r1['pread_calls'] == 17 and r1['pread_bytes'] == 1809612 and r1['lease_checks'] == 2703, 'lease old counts')
        else:
            need(r1['pread_calls'] == 17 and r1['pread_bytes'] == 1809612 and r1['lease_checks'] == 239, 'lease cand counts')
        need(out['seals'] == 77 and out['seals_counts'] == EXPECTED_2240_LEASES and out['auths'] == 1 and out['worker_calls'] == 134, 'lease side effects ' + arm)
        return out

    faults['inter_batch_real_lease_invalidation'] = fault_pair('inter_batch_real_lease_invalidation', prep_q, act_inter_lease, timing)

    return faults


def candidate_direct_negatives(timing):
    out = {}
    with tempfile.TemporaryDirectory(prefix='d09-obs-direct-') as td:
        w = clone_scene(td, quarantine)
        m.reset()
        with PreadCounter() as pc:
            a = cand_cls(w / 'integrated')
            try:
                r0 = measure(a, pc, timing, 'direct.candidate.recover', lambda: a.act('recover'))
                need(r0['ok'] and r0['value']['status'] == 'OBSERVATION_INCOMPLETE', 'direct recover')
                p1 = a.l.o / '000000000001.unit'
                h1 = a.l.one('select h from obs where i=?', 1)[0]

                r = measure(a, pc, timing, 'direct.wrong_expected_authority_hash',
                            lambda: batch.packed_verify(a.reader, [(p1, '0' * 64)]))
                need(not r['ok'] and r['error'] == 'packed observation identity', 'direct wrong expected hash')
                out['wrong_expected_authority_hash'] = r

                ck = 'obs/000000000001.unit'
                g = 0
                off, size, digest = a.reader.cache[g][2][ck]
                a.reader.cache[g][2][ck] = (off, size, '0' * 64)
                try:
                    r = measure(a, pc, timing, 'direct.wrong_cached_member_digest',
                                lambda: batch.packed_verify(a.reader, [(p1, h1)]))
                finally:
                    a.reader.cache[g][2][ck] = (off, size, digest)
                need(not r['ok'] and r['error'] == 'packed observation identity', 'direct wrong cache hash')
                out['wrong_cached_member_digest'] = r

                r = measure(a, pc, timing, 'direct.empty_batch', lambda: batch.packed_verify(a.reader, []))
                need(not r['ok'] and r['error'] == 'packed batch bound', 'direct empty batch')
                out['empty_batch'] = r

                batch18 = [(a.l.o / f'{i:012d}.unit', a.l.one('select h from obs where i=?', i)[0]) for i in range(1, 19)]
                r = measure(a, pc, timing, 'direct.eighteen_batch', lambda: batch.packed_verify(a.reader, batch18))
                need(not r['ok'] and r['error'] == 'packed batch bound', 'direct 18 batch')
                out['eighteen_batch'] = r

                p2177 = a.l.o / '000000002177.unit'
                h2177 = a.l.one('select h from obs where i=?', 2177)[0]
                r = measure(a, pc, timing, 'direct.non_packed_path', lambda: batch.packed_verify(a.reader, [(p2177, h2177)]))
                need(not r['ok'] and r['error'] == 'not packed', 'direct nonpacked')
                out['non_packed_path'] = r

                q = w / 'integrated/packs/group-07.pack'
                saved = w.parent / 'saved-direct-group07.pack'
                st = {'n': 0, 'done': False}

                def hook(call_no, fd, n, off_):
                    st['n'] += 1
                    if st['n'] == 1:
                        q.rename(saved)
                        q.write_bytes(b'wrong inode')
                        st['done'] = True

                pc.hook = hook
                try:
                    r = measure(a, pc, timing, 'direct.unrelated_pack_replace_trailing_guard',
                                lambda: batch.packed_verify(a.reader, [(p1, h1)]))
                finally:
                    pc.hook = None
                need(not r['ok'] and r['error'] == 'lease/path identity' and st['done'], 'direct trailing guard')
                r['triggered'] = st['done']
                out['unrelated_pack_replace_trailing_guard'] = r
                out['recover'] = r0
            finally:
                a.close()
    return out


def run_read_only_scene(label, src, expected, timing):
    arms = {}
    for arm, cls in [('original', base_cls), ('candidate', cand_cls)]:
        tag = label + '.' + arm
        with tempfile.TemporaryDirectory(prefix='d09-obs-ro-') as td:
            t0 = time.perf_counter()
            w = Path(td) / 'work'
            shutil.copytree(src, w)
            timing[tag + '.clone'] = time.perf_counter() - t0
            t0 = time.perf_counter()
            before = tree_info(w)
            timing[tag + '.baseline_inventory'] = time.perf_counter() - t0
            m.reset()
            with PreadCounter() as pc:
                a = cls(w / 'integrated')
                try:
                    ops = {}
                    r = measure(a, pc, timing, tag + '.recover', lambda: a.act('recover'))
                    need(r['ok'] and r['value'] == {'token': expected['token'], 'status': expected['status']}, label + ' recover ' + arm)
                    r['head'] = sorted_obj(a.worker_head)
                    need(r['head'] == expected['head'], label + ' head ' + arm)
                    r['auths'] = norm_auths(m.FULL_AUTHS)
                    need(len(r['auths']) == 1 and r['auths'][0] == expected['auth'], label + ' auth ' + arm)
                    r['seals_counts'] = a.seals.counts()
                    ops['recover'] = r

                    r = measure(a, pc, timing, tag + '.inspect', lambda: a.inspect(False))
                    need(r['ok'] and r['value'] == expected['status'], label + ' inspect ' + arm)
                    ops['inspect'] = r

                    r = measure(a, pc, timing, tag + '.receipt', lambda: a.act('receipt', expected['token']['u']))
                    need(r['ok'] and r['value']['status'] == expected['status'] and
                         r['value']['token'] == expected['token'] and
                         r['value']['digest'] == expected['token']['unit'], label + ' receipt ' + arm)
                    r['row_sha256'] = H(json.dumps(r['value']['row'], sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode())
                    del r['value']['row']
                    r['value']['row_sha256'] = r['row_sha256']
                    ops['receipt'] = r

                    r = measure(a, pc, timing, tag + '.finish', lambda: a.act('finish'))
                    if expected['status'] == 'BUDGET_END':
                        need(r['ok'] and r['value'] == {'token': expected['token'], 'status': 'BUDGET_END'}, label + ' finish ' + arm)
                        ops['finish'] = r
                    else:
                        need(not r['ok'] and r['error'] == 'incomplete', label + ' finish ' + arm)
                        ops['finish'] = r

                    negs = {}
                    for op in ('advance', 'confirmUnit', 'observe'):
                        rec = measure(a, pc, timing, f'{tag}.neg.{op}.outofrange',
                                      lambda op=op: a.act(op, 2449))
                        need(not rec['ok'] and rec['error'] == 'bounded index' and
                             rec['pread_calls'] == 0 and rec['lease_checks'] == 0, label + ' bounded ' + op + ' ' + arm)
                        negs[op + ':outofrange'] = rec
                    u = expected['token']['u']
                    in_idx = {'advance': min(u + 1, 2448), 'confirmUnit': min(u + 1, 2448),
                              'observe': min(u + 1, 2448), 'packSegment': u,
                              'confirmArchive': u, 'reclaim': u}
                    for op in ('advance', 'confirmUnit', 'observe', 'packSegment', 'confirmArchive', 'reclaim'):
                        idx = in_idx[op]
                        rec = measure(a, pc, timing, f'{tag}.neg.{op}.inrange',
                                      lambda op=op, idx=idx: a.act(op, idx))
                        need(not rec['ok'] and rec['error'] == 'NO_ADVANCE_AUTHORIZATION' and
                             rec['pread_calls'] == 0 and rec['lease_checks'] == 0, label + ' authz ' + op + ' ' + arm)
                        negs[op + ':inrange'] = rec
                    rec = measure(a, pc, timing, tag + '.neg.inspect_true', lambda: a.inspect(True))
                    need(not rec['ok'] and rec['error'] == 'NO_ADVANCE_AUTHORIZATION', label + ' inspect true ' + arm)
                    negs['inspect(True)'] = rec
                    rec = measure(a, pc, timing, tag + '.neg.publish', lambda: a.publish())
                    need(not rec['ok'] and rec['error'] == 'NO_PUBLICATION_AUTHORIZATION', label + ' publish ' + arm)
                    negs['publish'] = rec
                    ops['negative'] = negs

                    ops['post_state'] = {'token': sorted_obj(a.l.state()), 'head': sorted_obj(a.worker_head),
                                         'seals_counts': a.seals.counts()}
                    need('token' in expected and ops['post_state']['token'] == expected['token'] and
                         ops['post_state']['head'] == expected['head'], label + ' post ' + arm)
                    stats = norm_stats(m.STATS)
                    auths = norm_auths(m.FULL_AUTHS)
                    workers = norm_workers(m.WORKER_CALLS)
                finally:
                    a.close()
            t0 = time.perf_counter()
            after = tree_info(w)
            timing[tag + '.final_inventory'] = time.perf_counter() - t0
            need(after['files'] == before['files'] and after['dirs'] == before['dirs'] and
                 after['symlinks'] == before['symlinks'], label + ' clone changed ' + arm)
            db_sha = filehash(w / 'integrated/authority/ledger.db')
            need(db_sha == expected['db_sha256'], label + ' db changed ' + arm)
            arms[arm] = {'ops': ops, 'stats_normalized': stats, 'worker_summary': workers,
                         'auths': auths, 'db_sha256': db_sha,
                         'clone_tree_sha256': after['tree_sha256'],
                         'zero_advance': workers['advance_calls'] == 0}
    # compare arms; no fallback expected on complete prefixes => same checks/preads
    o, c = arms['original'], arms['candidate']
    for k in o['ops']:
        if k in ('recover', 'inspect', 'receipt', 'finish'):
            vo = {kk: vv for kk, vv in o['ops'][k].items() if kk not in ('pread_calls', 'pread_bytes', 'lease_checks')}
            vc = {kk: vv for kk, vv in c['ops'][k].items() if kk not in ('pread_calls', 'pread_bytes', 'lease_checks')}
            need(vo == vc, label + ' op mismatch ' + k)
            need(o['ops'][k]['pread_calls'] == c['ops'][k]['pread_calls'] and
                 o['ops'][k]['pread_bytes'] == c['ops'][k]['pread_bytes'] and
                 o['ops'][k]['lease_checks'] == c['ops'][k]['lease_checks'], label + ' counters mismatch ' + k)
        elif k in ('negative', 'post_state'):
            need(o['ops'][k] == c['ops'][k], label + ' state mismatch ' + k)
    need(o['stats_normalized'] == c['stats_normalized'] and o['worker_summary'] == c['worker_summary'] and
         o['auths'] == c['auths'] and o['db_sha256'] == c['db_sha256'] and
         o['clone_tree_sha256'] == c['clone_tree_sha256'], label + ' parity mismatch')
    need(o['zero_advance'] and c['zero_advance'], label + ' advance occurred')
    return {'original': o, 'candidate': c,
            'parity': {'status_token_head_equal': True, 'auths_equal': True, 'stats_equal': True,
                       'worker_calls_equal': True, 'pread_calls_bytes_equal': True,
                       'lease_checks_equal': True, 'db_unchanged': True,
                       'old_originals_unchanged': True, 'zero_advance': True,
                       'zero_authority_transactions': True, 'zero_reference': True}}


def main():
    global m, base_cls, cand_cls, batch
    t_start = time.perf_counter()
    timing = {'phase_start': t_start}
    host = os.uname().nodename
    need(host == 'd282-run', 'host identity')
    need(resource.getrlimit(resource.RLIMIT_NOFILE)[0] >= 512, 'rlimit')
    disk_free = shutil.disk_usage('/tmp').free
    need(disk_free >= 12 * 1024 ** 3, 'disk free')

    t0 = time.perf_counter()
    pins = {rel: filehash(DEPS / rel) for rel in DEP_PINS}
    need(pins == DEP_PINS, 'dependency pin mismatch')
    need(filehash(CAND_PATH) == CAND_SHA, 'candidate pin mismatch')
    timing['phase_pin_files'] = time.perf_counter() - t0

    t0 = time.perf_counter()
    trees = {'deps': tree_info(DEPS), 'scene_2240': tree_info(SCENE),
             'work132_2244': tree_info(WORK132), 'work2448_2448': tree_info(WORK2448)}
    for key, pin in TREE_PINS.items():
        need(info_summary(trees[key]) == pin, 'tree pin mismatch ' + key)
    scene_inv = trees['scene_2240']
    work132_inv = trees['work132_2244']
    work2448_inv = trees['work2448_2448']
    timing['phase_tree_inventory'] = time.perf_counter() - t0

    sys.path.insert(0, str(DEPS / 'm7tc'))
    import closure as c
    spec = importlib.util.spec_from_file_location('live_obs_batch_frozen', CAND_PATH)
    batch = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(batch)
    need(filehash(CAND_PATH) == CAND_SHA, 'candidate pin changed after import')

    t0 = time.perf_counter()
    m, base, before_cfg, after_cfg = c.configure(M5, allow_advance=False)
    c.check(m, base)
    m.reset()
    Cand, cand_fn, construction = validate_construction(m, base, batch)
    base_cls, cand_cls = base, Cand
    timing['phase_configure_and_construct'] = time.perf_counter() - t0

    # Main 2240 zero-advance arms.
    t0 = time.perf_counter()
    arms = {'original': run_main_arm('original', base_cls, timing),
            'candidate': run_main_arm('candidate', cand_cls, timing)}
    parity = parity_of_arms(arms)
    timing['phase_main_2240'] = time.perf_counter() - t0

    # Fault matrix on 2240 clones.
    t0 = time.perf_counter()
    faults = build_faults(timing)
    timing['phase_faults_2240'] = time.perf_counter() - t0

    # Candidate-specific direct negatives and real path replacement on recovered candidate clone.
    t0 = time.perf_counter()
    direct = candidate_direct_negatives(timing)
    timing['phase_candidate_direct_negatives'] = time.perf_counter() - t0

    # Read-only READY / BUDGET_END comparisons on real work scenes.
    t0 = time.perf_counter()
    ro132 = run_read_only_scene('work132_READY_2244', WORK132, {
        'status': 'READY', 'token': EXPECTED_132_TOKEN, 'head': EXPECTED_132_HEAD,
        'auth': EXPECTED_132_AUTH, 'db_sha256': WORK132_DB_SHA}, timing)
    timing['phase_work132_readonly'] = time.perf_counter() - t0
    t0 = time.perf_counter()
    ro2448 = run_read_only_scene('work2448_BUDGET_END_2448', WORK2448, {
        'status': 'BUDGET_END', 'token': EXPECTED_2448_TOKEN, 'head': EXPECTED_2448_HEAD,
        'auth': EXPECTED_2448_AUTH, 'db_sha256': WORK2448_DB_SHA}, timing)
    timing['phase_work2448_readonly'] = time.perf_counter() - t0

    # Source preservation.
    t0 = time.perf_counter()
    after_pins = {rel: filehash(DEPS / rel) for rel in DEP_PINS}
    need(after_pins == DEP_PINS and filehash(CAND_PATH) == CAND_SHA, 'pins changed')
    after_trees = {'deps': tree_info(DEPS), 'scene_2240': tree_info(SCENE),
                   'work132_2244': tree_info(WORK132), 'work2448_2448': tree_info(WORK2448)}
    for key, pin in TREE_PINS.items():
        need(info_summary(after_trees[key]) == pin, 'source tree changed ' + key)
    timing['phase_final_inventory'] = time.perf_counter() - t0
    timing['total_s'] = time.perf_counter() - t_start
    timing['host'] = host
    timing['python'] = sys.version.split()[0]
    timing['resources'] = {
        'disk_free_bytes': disk_free,
        'rlimit_nofile_soft': resource.getrlimit(resource.RLIMIT_NOFILE)[0],
        'rlimit_nofile_hard': resource.getrlimit(resource.RLIMIT_NOFILE)[1],
        'ru_maxrss_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }

    result = {
        'status': 'ZERO_ADVANCE_ACTUAL_M3_M7_INTEGRATION_CANDIDATE_WAIT_D',
        'host': host,
        'fixed_inputs': {
            'dependency_files': DEP_PINS,
            'candidate_sha256': CAND_SHA,
            'trees': TREE_PINS,
            'scene_db_sha256': SCENE_DB_SHA,
            'work132_db_sha256': WORK132_DB_SHA,
            'work2448_db_sha256': WORK2448_DB_SHA,
            'configure_snapshot_before': before_cfg,
            'configure_snapshot_after': after_cfg,
        },
        'candidate_construction': construction,
        'scene_2240': {
            'inventory': info_summary(scene_inv),
            'quarantine': {'from': 'integrated/writer/m3-active-nzmsa1ji',
                           'to': 'integrated/writer/preserved-m3-active-nzmsa1ji',
                           'parent_fsync': True, 'source_untouched': True},
            'expected': {'token': EXPECTED_2240_TOKEN, 'head': EXPECTED_2240_HEAD,
                         'receipt_row_sha256': EXPECTED_2240_RECEIPT_ROW_SHA,
                         'sealed_counts': EXPECTED_2240_LEASES,
                         'auth': EXPECTED_2240_AUTH},
            'arms': arms,
            'parity': parity,
            'faults': faults,
            'candidate_direct_negatives': direct,
        },
        'read_only_ready_budget': {
            'work132_2244_READY': {'source_tree': info_summary(work132_inv), **ro132},
            'work2448_2448_BUDGET_END': {'source_tree': info_summary(work2448_inv), **ro2448},
        },
        'boundaries': {
            'independent_d_audit': 'PENDING_NO_D_AUDIT',
            'executor_signed_ready': False,
            'live_204_comparison': 'NOT_EXECUTED_BLOCKED_NO_D_READY',
            'note': 'zero-advance integration comparison only; no D audit, no approval creation, no 204 execution',
        },
        'zeros': {'advance': 0, 'authority_transactions': 0, 'reference': 0},
        'source_preserved': True,
    }
    return result, timing


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', type=Path, required=True)
    ap.add_argument('--timings', type=Path, required=True)
    args = ap.parse_args()
    result, timing = main()
    args.output.write_text(json.dumps(result, sort_keys=True, indent=2) + '\n')
    args.timings.write_text(json.dumps(timing, sort_keys=True, indent=2) + '\n')
