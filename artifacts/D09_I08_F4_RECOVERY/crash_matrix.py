"""F4-1/F4-3 remediation: synthetic crash injection at origin creation/cold open
and inside archive publish/confirm/reclaim.

Every scenario runs in a forked child that is killed with SIGKILL at a named
internal point.  The parent then inspects the durable directory, applies the
explicit `.pending-*` cleanup rule (temporary files are never part of the
committed identity; canonical segment files are verified by manifest chain),
reopens through primary long/ledger.py Run and resumes one synthetic fixture
unit, comparing state/events/archive digests with an uninterrupted baseline.
Zero natural ticks; origin is only created/cold-opened (zero transitions).
"""
import gc, gzip, hashlib, importlib.util, json, os, pathlib, shutil, signal, sys, tempfile, traceback
from pathlib import Path
if not __debug__: raise RuntimeError('assertions required')
import service as S

H, J = S.H, S.J
name = S.name

def load_long():
    os.environ['M5_DESIGN'] = str(S.DESIGN)
    spec = importlib.util.spec_from_file_location('long_ledger_f4c', S.PRIMARY / 'long' / 'ledger.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def canon(d):
    out = {}
    for p in sorted((d / 'writer' / 'segments').iterdir()):
        if p.name.startswith('.'): continue
        out[p.name] = H(p.read_bytes())
    return out

def pending_info(d):
    ps = sorted(p for p in (d / 'writer' / 'segments').iterdir() if p.name.startswith('.pending-'))
    kinds = []
    sizes = {}
    for p in ps:
        kind = p.name.split('-')[1]
        kinds.append(kind)
        sizes[kind] = p.stat().st_size
    return dict(count=len(ps), kinds=sorted(kinds), sizes=sizes)

def cleanup_pending(d):
    info = pending_info(d)
    for p in (d / 'writer' / 'segments').iterdir():
        if p.name.startswith('.pending-'): p.unlink()
    assert pending_info(d)['count'] == 0
    return info

def run_child(fn, *args):
    sys.stdout.flush(); sys.stderr.flush()
    pid = os.fork()
    if pid == 0:
        try:
            fn(*args)
        except BaseException:
            traceback.print_exc()
            os._exit(1)
        os._exit(2)
    _, status = os.waitpid(pid, 0)
    assert os.WIFSIGNALED(status) and os.WTERMSIG(status) == signal.SIGKILL, ('not killed', status)

def KILL():
    os.kill(os.getpid(), signal.SIGKILL)

# ---------- origin create / cold open scenarios (zero transitions) ----------

def child_origin_put_before(d):
    LL = load_long()
    orig = LL.put
    def put_hook(p, b):
        KILL()
    LL.put = put_hook
    LL.Run(d, 'origin', True)

def child_origin_put_partial_temp(d):
    LL = load_long()
    def put_hook(p, b):
        fd, tmp = tempfile.mkstemp(dir=p.parent, prefix='.tmp-')
        with os.fdopen(fd, 'wb') as f:
            f.write(b[:len(b) // 2]); f.flush(); os.fsync(f.fileno())
        KILL()
    LL.put = put_hook
    LL.Run(d, 'origin', True)

def child_origin_root_linked_before_db(d):
    LL = load_long()
    def ledger_kill(*a, **k):
        KILL()
    LL.Ledger = ledger_kill
    LL.Run(d, 'origin', True)

def child_origin_after_db_before_recover(d):
    LL = load_long()
    def rec_kill(self, *a, **k):
        KILL()
    LL.Run.recover = rec_kill
    LL.Run(d, 'origin', True)

def child_origin_cold_open_recover_kill(d):
    LL = load_long()
    def rec_kill(self, *a, **k):
        KILL()
    LL.Run.recover = rec_kill
    LL.Run(d, 'origin', False)

# ---------- fixture archive publish / confirm / reclaim scenarios ----------

def _install_hooks(LL, d, stage, HOOK):
    am = sys.modules['d04_stream_archive']
    OrigSeg = am.Segment
    class HookSeg(OrigSeg):
        def add(self, b):
            if stage == 'publish_temp_partial':
                HOOK['adds'] += 1
                if HOOK['adds'] == 100: KILL()
            return super().add(b)
    am.Segment = HookSeg
    orig_scan = am.scan_body
    def scan_hook(*a, **k):
        if stage == 'publish_before_scan' and not HOOK['fired']:
            HOOK['fired'] = True; KILL()
        return orig_scan(*a, **k)
    am.scan_body = scan_hook
    orig_pl = am.publish_link
    def pl_hook(tmp, path):
        if not HOOK['fired']:
            is_body = str(path).endswith('.jsonl.gz')
            is_meta = str(path).endswith('.json')
            if stage == 'publish_body_link_before' and is_body:
                HOOK['fired'] = True; KILL()
            if stage == 'publish_body_link_after' and is_body:
                HOOK['fired'] = True
                assert not path.exists(); os.link(tmp, path); KILL()
            if stage == 'publish_manifest_link_before' and is_meta:
                HOOK['fired'] = True; KILL()
            if stage == 'publish_manifest_link_after' and is_meta:
                HOOK['fired'] = True
                assert not path.exists(); os.link(tmp, path); KILL()
        return orig_pl(tmp, path)
    am.publish_link = pl_hook
    orig_read = am.read_segment
    def read_hook(*a, **k):
        if stage == 'publish_before_readback' and not HOOK['fired']:
            HOOK['fired'] = True; KILL()
        return orig_read(*a, **k)
    am.read_segment = read_hook
    orig_ack = LL.Run.ack
    def ack_hook(self, op, i, **kw):
        if op == 'archive' and not HOOK['fired']:
            if stage == 'publish_after_return_before_ack':
                HOOK['fired'] = True; KILL()
            if stage == 'confirm_cut_before':
                HOOK['fired'] = True
                self.l.confirm(op, str(i), self.l.state(), dict(i=i, **kw), cut='before')
            if stage == 'confirm_cut_after':
                HOOK['fired'] = True
                self.l.confirm(op, str(i), self.l.state(), dict(i=i, **kw), cut='after')
        return orig_ack(self, op, i, **kw)
    LL.Run.ack = ack_hook
    orig_unlink = pathlib.Path.unlink
    spool = d / 'writer' / 'units'
    def unlink_hook(self, *a, **k):
        if self.parent == spool and self.name.endswith('.unit'):
            HOOK['unlinks'] += 1
            if stage == 'reclaim_mid_unlink' and HOOK['unlinks'] == 137:
                KILL()
            if stage == 'reclaim_last_unlink_after' and HOOK['unlinks'] == 272:
                res = orig_unlink(self, *a, **k); KILL()
        return orig_unlink(self, *a, **k)
    pathlib.Path.unlink = unlink_hook

def child_archive_crash(d, stage):
    LL = load_long()
    r = LL.Run(d, 'fixture', False)
    assert r.index == 271 and r.l.state()['u'] == 271 and r.l.state()['a'] == 0
    HOOK = dict(fired=False, adds=0, unlinks=0, stage=stage)
    _install_hooks(LL, d, stage, HOOK)
    r.advance()  # unit 272 crosses the first 272 boundary: publish/confirm/reclaim
    raise AssertionError('scenario returned without SIGKILL')

ARCHIVE_STAGES = [
    'publish_temp_partial',
    'publish_before_scan',
    'publish_body_link_before',
    'publish_body_link_after',
    'publish_manifest_link_before',
    'publish_manifest_link_after',
    'publish_before_readback',
    'publish_after_return_before_ack',
    'confirm_cut_before',
    'confirm_cut_after',
    'reclaim_mid_unlink',
    'reclaim_last_unlink_after',
]
POSTCOMMIT = {'confirm_cut_after', 'reclaim_mid_unlink', 'reclaim_last_unlink_after'}

def main():
    outdir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    LL = load_long()
    _, frows = S.fixture()
    out = dict(stages=[], naturalUnits=0,
               scope='synthetic fixture and origin creation/cold open only; zero natural ticks; origin root not advanced')
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp).resolve()
        # ----- fixture template at index 271 (no archive boundary yet) -----
        template = tmp / 'template'; template.mkdir()
        r = LL.Run(template, 'fixture', True)
        for _ in range(271): r.advance()
        assert r.index == 271 and r.l.state()['a'] == 0
        r.close()
        baseline = tmp / 'baseline'; shutil.copytree(template, baseline)
        r = LL.Run(baseline, 'fixture', False)
        b272 = r.advance()
        assert b272 == frows[271]
        state272 = r.l.state(); man1 = r.l.archived(272)
        b273 = r.advance()
        assert b273 == frows[272]
        state273 = r.l.state(); prior273 = r.prior
        r.close()
        base_canon = canon(baseline)
        assert len(base_canon) == 2, base_canon
        archive = {}
        for stage in ARCHIVE_STAGES:
            sd = tmp / ('scen_' + stage)
            shutil.copytree(template, sd)
            run_child(child_archive_crash, sd, stage)
            p_before = pending_info(sd)
            c_before = canon(sd)
            journal_before = (sd / 'authority' / 'ledger.db-journal').exists()
            spool_before = len(list((sd / 'writer' / 'units').glob('*.unit')))
            obs_before = len(list((sd / 'writer' / 'obs').glob('*.unit')))
            clean = cleanup_pending(sd)
            assert clean == p_before
            assert canon(sd) == c_before
            r = LL.Run(sd, 'fixture', False)
            rec_state = r.l.state(); rec_index = r.index
            hist_before = r.l.history()
            assert hist_before == frows[:272]
            if stage in POSTCOMMIT:
                assert rec_state == state272 and rec_index == 272, (stage, rec_state)
            else:
                assert rec_state['u'] == 272 and rec_state['a'] == 0 and rec_state['v'] == 544, (stage, rec_state)
                assert rec_state['unit'] == state272['unit']
                assert rec_index == 272
            resumed = r.advance()
            assert resumed == frows[272]
            assert r.l.state() == state273
            assert r.prior == prior273
            assert r.l.archived(272) == man1
            assert r.l.history() == frows[:273]
            assert canon(sd) == base_canon
            spool_after = sorted(p.name for p in (sd / 'writer' / 'units').glob('*.unit'))
            obs_after = sorted(p.name for p in (sd / 'writer' / 'obs').glob('*.unit'))
            assert spool_after == [name(273)] and obs_after == [name(273)], (stage, spool_after, obs_after)
            r.close()
            archive[stage] = dict(
                pending_before=p_before, canonical_after_crash=c_before,
                journal_before=journal_before,
                spool_units_before=spool_before, obs_files_before=obs_before,
                cleanup=clean,
                recovered_state=rec_state, recovered_index=rec_index,
                history_before_resume_units=len(hist_before),
                resumed_row_matches=True, final_state_matches_baseline=True,
                manifest1_matches_baseline=True, canonical_matches_baseline=True,
                spool_after=spool_after, obs_after=obs_after, naturalUnits=0)
            gc.collect()
        out['archive'] = archive

        # ----- origin create / cold open -----
        origin_base = tmp / 'origin_base'; origin_base.mkdir()
        r = LL.Run(origin_base, 'origin', True)
        origin_state = r.l.state(); r.close()
        origin_root = (origin_base / 'writer' / 'root').read_bytes()
        assert H(origin_root) == origin_state['unit']
        assert origin_root + b'\n' == (S.PRIMARY / 'long' / 'origin.json').read_bytes()
        origin = {}
        for stage in ('origin_create_before_root_put',
                      'origin_create_root_temp_partial',
                      'origin_create_root_linked_before_db'):
            sd = tmp / ('scen_' + stage); sd.mkdir()
            fn = {'origin_create_before_root_put': child_origin_put_before,
                  'origin_create_root_temp_partial': child_origin_put_partial_temp,
                  'origin_create_root_linked_before_db': child_origin_root_linked_before_db}[stage]
            run_child(fn, sd)
            db_exists = (sd / 'authority' / 'ledger.db').exists()
            root_exists = (sd / 'writer' / 'root').exists()
            tmps = list((sd / 'writer').glob('.tmp-*'))
            tmp_bytes = [p.stat().st_size for p in tmps]
            assert not db_exists, stage
            if stage == 'origin_create_before_root_put':
                assert not root_exists and not tmps
                assert sorted(p.name for p in (sd / 'writer').iterdir()) == ['alternate', 'obs', 'segments', 'units']
            if stage == 'origin_create_root_temp_partial':
                assert not root_exists and len(tmps) == 1 and tmps[0].stat().st_size == len(origin_root) // 2
            if stage == 'origin_create_root_linked_before_db':
                assert root_exists and (sd / 'writer' / 'root').read_bytes() == origin_root
            # Uncommitted origin creation: discard partial dir and create fresh.
            shutil.rmtree(sd); sd.mkdir()
            r = LL.Run(sd, 'origin', True)
            assert r.index == 0 and r.l.state() == origin_state
            r.close()
            assert (sd / 'writer' / 'root').read_bytes() == origin_root
            origin[stage] = dict(db_exists=db_exists, root_exists=root_exists,
                tmp_files=len(tmps), tmp_partial_bytes=tmp_bytes,
                recovery='discard_uncommitted_and_recreate', recovered_state=origin_state,
                root_matches_baseline=True, units=0, naturalUnits=0)
        # committed schema but killed before recover completes
        sd = tmp / 'scen_origin_after_db_before_recover'; sd.mkdir()
        run_child(child_origin_after_db_before_recover, sd)
        assert (sd / 'authority' / 'ledger.db').exists()
        assert (sd / 'writer' / 'root').read_bytes() == origin_root
        r = LL.Run(sd, 'origin', False)
        assert r.index == 0 and r.l.state() == origin_state and r.l.history() == []
        assert not list((sd / 'writer' / 'units').glob('*.unit'))
        assert not list((sd / 'writer' / 'obs').glob('*.unit'))
        r.close()
        origin['origin_after_db_before_recover'] = dict(
            db_exists=True, root_exists=True, recovery='cold_open_committed',
            recovered_state=origin_state, root_matches_baseline=True, units=0, history_units=0, naturalUnits=0)
        # cold open killed inside recover
        sd = tmp / 'scen_origin_cold_open_recover_kill'; shutil.copytree(origin_base, sd)
        before_db = H((sd / 'authority' / 'ledger.db').read_bytes())
        run_child(child_origin_cold_open_recover_kill, sd)
        assert H((sd / 'authority' / 'ledger.db').read_bytes()) == before_db
        r = LL.Run(sd, 'origin', False)
        assert r.index == 0 and r.l.state() == origin_state and r.l.history() == []
        r.close()
        origin['origin_cold_open_recover_kill'] = dict(
            db_exists=True, root_exists=True, recovery='cold_open_after_kill',
            recovered_state=origin_state, root_matches_baseline=True, units=0, history_units=0, naturalUnits=0)
        # cold open twice, zero units each time
        sd = tmp / 'origin_cold_twice'; shutil.copytree(origin_base, sd)
        for _ in range(2):
            r = LL.Run(sd, 'origin', False)
            assert r.index == 0 and r.l.state() == origin_state and r.l.history() == []
            assert not list((sd / 'writer' / 'units').glob('*.unit'))
            r.close()
        origin['origin_cold_open_twice'] = dict(
            opens=2, recovered_state=origin_state, units=0, naturalUnits=0)
        out['origin'] = origin
    (outdir / 'crash.json').write_text(json.dumps(out, indent=2, sort_keys=True) + '\n')

if __name__ == '__main__':
    main()
