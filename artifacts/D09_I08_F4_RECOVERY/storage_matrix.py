"""F4-3 remediation: synthetic storage error injection and corruption rejection.

Ordinary-exception storage faults (ENOSPC/EROFS/partial body write) are injected
at named syscalls/paths on a synthetic fixture store at unit 271; the failure
must propagate, leave no temporary residue, and a retry must converge exactly
to the uninterrupted baseline at unit 273.  At-rest archive/obs/spool corruption
on a baseline store at unit 273 must be rejected by cold-open recovery and
accepted again after restoration.  Real power loss/device reordering (I1) and
other non-injected boundaries are recorded explicitly; zero natural ticks.
"""
import errno, gc, importlib.util, json, os, pathlib, shutil, sys, tempfile
from pathlib import Path
if not __debug__: raise RuntimeError('assertions required')
import service as S

H, J = S.H, S.J
name = S.name

def load_long():
    os.environ['M5_DESIGN'] = str(S.DESIGN)
    spec = importlib.util.spec_from_file_location('long_ledger_f4s', S.PRIMARY / 'long' / 'ledger.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def canon(d):
    out = {}
    for p in sorted((d / 'writer' / 'segments').iterdir()):
        if p.name.startswith('.'): continue
        out[p.name] = H(p.read_bytes())
    return out

def residue(d):
    hits = []
    for sub in ('units', 'segments', 'obs'):
        for p in sorted((d / 'writer' / sub).iterdir()):
            if p.name.startswith('.'):
                hits.append(sub + '/' + p.name.split('-')[0])
    return hits

def units_in(d, sub):
    return sorted(p.name for p in (d / 'writer' / sub).glob('*.unit'))

def fd_target(fd):
    try: return os.readlink(f'/proc/self/fd/{fd}')
    except OSError: return ''

class Inject:
    def __init__(self, LL, d, scenario):
        self.LL = LL; self.d = d; self.scenario = scenario
        self.restore = []
        self.fired = 0
        self._patch(scenario)
    def _wrap_fsync(self, pred):
        orig = os.fsync
        def hook(fd):
            if pred(fd_target(fd)):
                self.fired += 1
                raise OSError(errno.ENOSPC, 'No space left on device')
            return orig(fd)
        self._set('os.fsync', hook)
    def _wrap_link(self, pred):
        orig = os.link
        def hook(src, dst, *a, **k):
            if pred(src, dst):
                self.fired += 1
                raise OSError(errno.EROFS, 'Read-only file system')
            return orig(src, dst, *a, **k)
        self._set('os.link', hook)
    def _set(self, attr, val):
        obj, nm = attr.split('.')
        assert obj == 'os'
        old = getattr(os, nm)
        setattr(os, nm, val)
        self.restore.append((os, nm, old))
    def _patch(self, scenario):
        seg = str(self.d / 'writer' / 'segments')
        if scenario == 'unit_put_fsync_enospc':
            self._wrap_fsync(lambda t: '/writer/units/.tmp-' in t)
        elif scenario == 'publish_body_fsync_enospc':
            self._wrap_fsync(lambda t: '/writer/segments/.pending-body-' in t)
        elif scenario == 'publish_body_link_erofs':
            self._wrap_link(lambda src, dst: str(Path(dst).parent) == seg and
                            str(dst).endswith('.jsonl.gz'))
        elif scenario == 'publish_partial_body_write_enospc':
            am = sys.modules['d04_stream_archive']
            Orig = am.Segment
            outer = self
            class FailSeg(Orig):
                def __init__(self, *a, **k):
                    super().__init__(*a, **k); self.n = 0
                def add(self, b):
                    self.n += 1
                    if self.n == 100:
                        outer.fired += 1
                        raise OSError(errno.ENOSPC, 'No space left on device')
                    return super().add(b)
            am.Segment = FailSeg
            self.restore.append((am, 'Segment', Orig))
        else:
            raise ValueError(scenario)
    def undo(self):
        while self.restore:
            obj, nm, old = self.restore.pop()
            setattr(obj, nm, old)

SCENARIOS = [
    ('unit_put_fsync_enospc', errno.ENOSPC, 271, 0, 542),
    ('publish_body_fsync_enospc', errno.ENOSPC, 272, 0, 544),
    ('publish_body_link_erofs', errno.EROFS, 272, 0, 544),
    ('publish_partial_body_write_enospc', errno.ENOSPC, 272, 0, 544),
]

def corrupt_case(LL, base, keep, mutate, label):
    sd = base / ('corrupt_' + label)
    shutil.copytree(keep, sd)
    r = LL.Run(sd, 'fixture', False)
    state0, prior0, index0 = r.l.state(), r.prior, r.index
    undo = mutate(sd)
    try:
        try:
            r.recover()
        except Exception as e:
            err = type(e).__name__
        else:
            raise AssertionError(label + ' not rejected')
    finally:
        undo()
    r.recover()
    assert r.l.state() == state0 and r.prior == prior0 and r.index == index0
    assert r.l.history() == keep_rows[0][:273]
    r.close()
    return dict(mutation=label, rejected=True, exception=err,
                restored_recovery_matches=True)

def main():
    global keep_rows
    outdir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    LL = load_long()
    _, frows = S.fixture()
    keep_rows = [frows]
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp).resolve()
        template = tmp / 'template'; template.mkdir()
        r = LL.Run(template, 'fixture', True)
        for _ in range(271): r.advance()
        assert r.index == 271 and r.l.state()['a'] == 0
        r.close()
        keep = tmp / 'baseline'; shutil.copytree(template, keep)
        r = LL.Run(keep, 'fixture', False)
        assert r.advance() == frows[271]
        state272 = r.l.state(); man1 = r.l.archived(272)
        assert r.advance() == frows[272]
        state273 = r.l.state(); prior273 = r.prior
        r.close()
        base_canon = canon(keep)
        assert len(base_canon) == 2, base_canon
        expected_spool = [name(273)]; expected_obs = [name(273)]
        # ----- ordinary-exception storage fault injection -----
        injected = {}
        for scenario, en, eu, ea, ev in SCENARIOS:
            sd = tmp / ('fault_' + scenario)
            shutil.copytree(template, sd)
            r = LL.Run(sd, 'fixture', False)
            inj = Inject(LL, sd, scenario)
            try:
                try:
                    r.advance()
                except OSError as e:
                    exc = dict(type=type(e).__name__, errno=e.errno,
                               expected_errno=en, message=str(e))
                else:
                    raise AssertionError(scenario + ' did not fail')
            finally:
                inj.undo()
            assert inj.fired == 1, (scenario, inj.fired)
            assert exc['errno'] == en, (scenario, exc)
            st = r.l.state()
            assert (st['u'], st['a'], st['v']) == (eu, ea, ev), (scenario, st)
            assert r.index == eu, (scenario, r.index)
            assert residue(sd) == [], (scenario, residue(sd))
            assert canon(sd) == {}, (scenario, canon(sd))
            assert len(units_in(sd, 'units')) == eu, scenario
            if eu == 271:
                row272 = r.advance()
                assert row272 == frows[271]
                assert r.l.state() == state272 and r.l.archived(272) == man1
            row273 = r.advance()
            assert row273 == frows[272]
            assert r.l.state() == state273 and r.prior == prior273
            assert r.l.archived(272) == man1 and r.l.history() == frows[:273]
            assert canon(sd) == base_canon
            assert units_in(sd, 'units') == expected_spool
            assert units_in(sd, 'obs') == expected_obs
            assert residue(sd) == []
            r.close()
            injected[scenario] = dict(
                injected_errno=errno.errorcode[en], error=exc,
                injected_count=inj.fired,
                post_failure_state=st, post_failure_canonical=[],
                post_failure_residue=[], post_failure_spool_units=eu,
                retry_matches_baseline=True, final_state=state273,
                final_spool=expected_spool, final_obs=expected_obs,
                naturalUnits=0)
            gc.collect()
        # ----- at-rest corruption rejection and restoration -----
        corrupt = {}
        def body_mut(path):
            orig = path.read_bytes()
            def undo(): path.write_bytes(orig)
            return orig, undo
        # archive body bit flip
        def flip(sd):
            body, _ = S.paths(sd / 'writer' / 'segments', man1)
            orig = body.read_bytes()
            b = bytearray(orig); b[len(b) // 2] ^= 1
            body.write_bytes(bytes(b))
            return lambda: body.write_bytes(orig)
        corrupt['archive_body_bitflip'] = corrupt_case(LL, tmp, keep, flip, 'archive_body_bitflip')
        def trunc(sd):
            body, _ = S.paths(sd / 'writer' / 'segments', man1)
            orig = body.read_bytes()
            body.write_bytes(orig[:-20])
            return lambda: body.write_bytes(orig)
        corrupt['archive_body_truncated'] = corrupt_case(LL, tmp, keep, trunc, 'archive_body_truncated')
        def meta_bad(sd):
            _, meta = S.paths(sd / 'writer' / 'segments', man1)
            orig = meta.read_bytes()
            meta.write_bytes(orig + b' ')
            return lambda: meta.write_bytes(orig)
        corrupt['archive_manifest_corrupt'] = corrupt_case(LL, tmp, keep, meta_bad, 'archive_manifest_corrupt')
        def meta_missing(sd):
            _, meta = S.paths(sd / 'writer' / 'segments', man1)
            orig = meta.read_bytes()
            meta.unlink()
            return lambda: meta.write_bytes(orig)
        corrupt['archive_manifest_missing'] = corrupt_case(LL, tmp, keep, meta_missing, 'archive_manifest_missing')
        def obs_corrupt(sd):
            p = sd / 'writer' / 'obs' / name(273)
            orig = p.read_bytes()
            p.write_bytes(orig + b'x')
            return lambda: p.write_bytes(orig)
        corrupt['obs_tail_corrupt'] = corrupt_case(LL, tmp, keep, obs_corrupt, 'obs_tail_corrupt')
        def obs_missing(sd):
            p = sd / 'writer' / 'obs' / name(273)
            orig = p.read_bytes()
            p.unlink()
            return lambda: p.write_bytes(orig)
        corrupt['obs_tail_missing'] = corrupt_case(LL, tmp, keep, obs_missing, 'obs_tail_missing')
        def spool_corrupt(sd):
            p = sd / 'writer' / 'units' / name(273)
            orig = p.read_bytes()
            p.write_bytes(orig + b'x')
            return lambda: p.write_bytes(orig)
        corrupt['spool_tail_corrupt'] = corrupt_case(LL, tmp, keep, spool_corrupt, 'spool_tail_corrupt')
        out = dict(
            injected=injected,
            corruption=corrupt,
            model_boundaries=[
                'true power loss, device reordering, torn sectors and filesystem journal semantics (I1) are explicitly not modeled or reproduced',
                'mount-level disk-full/read-only devices are modeled only by syscall/path error injection (ENOSPC/EROFS), not by filling or remounting a real filesystem',
                'at-rest corruption coverage is limited to the listed archive/obs/spool mutations; arbitrary adversarial filesystem images are out of scope',
                'multi-host, network filesystems and concurrent non-protocol writers are out of scope (single writer exclusive lock only)',
                'long-range production throughput and deployment are not certified',
            ],
            storage_contract=[
                'OSError from unit/archive/obs writes propagates to the caller without acknowledging the unit/archive',
                'ordinary-exception cleanup removes .tmp-/.pending-* temporary files; SIGKILL residue is only .pending-* / .tmp-* and is never canonical',
                'canonical archive segment files are accepted only after body+manifest match trusted manifest/chain; corrupted or incomplete canonical bytes are rejected and recoverable by restoring trusted bytes',
                'sqlite hot journal / uncommitted creation state is rolled back on cold open (covered in crash_matrix)',
                'recovery and retry are idempotent and converge to uninterrupted baseline state/events/manifest/canonical bytes',
            ],
            scope='synthetic fixture only; zero natural ticks; origin root not advanced',
            naturalUnits=0)
    (outdir / 'storage.json').write_text(json.dumps(out, indent=2, sort_keys=True) + '\n')

if __name__ == '__main__':
    main()
