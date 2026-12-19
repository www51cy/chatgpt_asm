"""M3 failure/fault tests. No new natural physics; disposable copies only.

Usage: python3 faults_m3.py <workdir>
<workdir>/m3_arm must be the completed fixed 68-unit StreamingResident arm.
Completed-arm cases exercise M3 changed storage/observation/cache interfaces.
Partial prefix-17 cases exercise M3 publication-tail recovery/cuts/negatives on
the same fixed M1 units 1..19 (constraint inherited from M2-T2).
"""
import hashlib, json, os, shutil, signal, sqlite3, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / 'multi'))
import m3
from authority import H, J, name
from store import breaks as lease_breaks

RUN = 'm1-cycle'; EPOCH = 'M1synthetic'; BUDGET = m3.BUDGET
EXPECT = dict(
    unit18='2a3c39d52998efc9e2395c83862925d0d6561db74cea277ba466c8f8d24c18b2',
    obs18='34f82b2061880cf19d055d54c57061bf021fb937e70507ef721371a2f465786a',
    side18='32e812689746110fe0e321f2a79a1ed6ae5121d0b14aad0207409912e807dd7e',
    receipt_confirm18='4388a52f1cd99845e727e577b282a164ad8b34754e16d970415c7ecb36a94ba4',
    receipt_observe18='62ec8be368527b103d237b5f046f92d46e5a8fc35e4fcdf5886e2a7cf6cf0390',
    unit19='b4db99c306501f96d6e88af5e7375a27d5b5de41192456651cf6e49e14439768',
    obs19='8bd13902b8ae301231a623e727deba849f7e8a1322dd563bb492aefa91418363',
    receipt_confirm19='6eae05fe73830688645b7e1801327a79c4a6aafa6f85c56d0ba104f670282541',
    receipt_observe19='fd50764d4f0eaccd3697c4fc99419ed3fb3a46174f9d4c1991e7b8faacceea1e',
)

def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def reject(fn, match=None):
    try:
        fn()
    except (ValueError, OSError, EOFError) as ex:
        msg = str(ex)
        if match:
            assert match in msg, msg
        return msg
    raise AssertionError('unexpected acceptance')

def open_copy(src, temp, tag):
    root = Path(temp) / tag / 'integrated'
    root.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(src, root)
    return root

def nonblock_write_error(path):
    code = ("import os,sys\ntry:\n fd=os.open(sys.argv[1],os.O_WRONLY|os.O_NONBLOCK)\n "
            "os.close(fd);print('OPENED')\nexcept OSError as e:\n print(e.errno)")
    out = subprocess.check_output([sys.executable, '-c', code, str(path)], text=True).strip()
    return out

def completed_cases(arm, temp):
    logs = {}
    src = Path(arm) / 'integrated'
    initial = None

    def recover_initial(app, expect='BUDGET_END'):
        r = app.act('recover')
        assert r['status'] == expect, r
        return r

    with tempfile.TemporaryDirectory(dir=temp) as td:
        root = open_copy(src, td, 'worker')
        app = m3.StreamingResident(root, RUN, EPOCH)
        try:
            r = recover_initial(app); initial = r['token']
            assert initial['u'] == initial['a'] == BUDGET and initial['v'] == 140
            before = len(m3.WORKER_CALLS); pid = app.proc.pid
            os.kill(pid, signal.SIGKILL); app.proc.wait()
            r2 = recover_initial(app)
            assert r2['token'] == initial and app.proc.pid != pid
            new = m3.WORKER_CALLS[before:]
            assert sum(x['starts'] for x in new) == 1
            assert sum(x['rows'] for x in new) == BUDGET
            assert any(x['kind'] == 'init' and x.get('phase') == 'restart' for x in new)
            logs['worker_sigkill_reopen'] = dict(reloaded=BUDGET, same_token=True, new_pid=True,
                                                 starts=sum(x['starts'] for x in new),
                                                 rows=sum(x['rows'] for x in new))
            p = app.w / 'root'; b = p.read_bytes(); p.write_bytes(b + b' ')
            try: logs['root_tamper'] = reject(lambda: app.act('recover'), 'wrong root')
            finally: p.write_bytes(b)
            assert recover_initial(app)['token'] == initial
            logs['root_tamper_restored'] = True
            # Missing confirmed observation original
            p = app.l.o / name(1); b = p.read_bytes(); held = root / 'held_obs1'; p.rename(held)
            try:
                rr = recover_initial(app, 'OBSERVATION_INCOMPLETE')
                assert rr['token'] == initial
                logs['missing_observation'] = 'OBSERVATION_INCOMPLETE'
            finally: held.rename(p)
            assert recover_initial(app)['token'] == initial
            # Tampered confirmed observation original
            p.write_bytes(b + b' ')
            try:
                rr = recover_initial(app, 'OBSERVATION_INCOMPLETE')
                assert rr['token'] == initial
                logs['observation_tamper'] = 'OBSERVATION_INCOMPLETE'
            finally: p.write_bytes(b)
            assert recover_initial(app)['token'] == initial
            # Truncated compressed archive
            p = sorted(app.l.a.glob('*.jsonl.gz'))[0]; b = p.read_bytes(); p.write_bytes(b[:-1])
            try: logs['archive_truncated'] = reject(lambda: app.act('recover'))
            finally: p.write_bytes(b)
            assert recover_initial(app)['token'] == initial
            # Missing archive body
            p = sorted(app.l.a.glob('*.jsonl.gz'))[0]; held = root / 'held_archive'; p.rename(held)
            try: logs['archive_missing'] = reject(lambda: app.act('recover'))
            finally: held.rename(p)
            assert recover_initial(app)['token'] == initial
            # Residual arbitrary stage -> PRESERVED_STAGE
            app.stage.mkdir(); (app.stage / 'residual').write_bytes(b'partial')
            try:
                rr = recover_initial(app, 'PRESERVED_STAGE')
                assert rr['token'] == initial and app.inspect(True) == 'PRESERVED_STAGE'
                logs['residual_stage'] = 'PRESERVED_STAGE'
            finally:
                shutil.rmtree(app.stage)
            assert recover_initial(app)['token'] == initial
            # Lease break by external nonblocking write-open on sealed observation
            p = app.l.o / name(1)
            b0 = lease_breaks(); r0 = len(m3.FULL_AUTHS)
            err = nonblock_write_error(p)
            assert err == '11', err
            delta = lease_breaks() - b0
            assert delta >= 1, delta
            assert recover_initial(app)['token'] == initial
            assert m3.FULL_AUTHS[-1]['reason'] == 'seal_invalidation' and m3.FULL_AUTHS[-1]['u'] == BUDGET
            logs['sealed_observation_lease_break'] = dict(child_errno=int(err), sigio_breaks=delta,
                reauth_reason=m3.FULL_AUTHS[-1]['reason'], new_fulls=len(m3.FULL_AUTHS) - r0)
            # Replace sealed observation path with altered bytes
            raw = p.read_bytes(); held = root / 'held_obs_replace'; p.rename(held); p.write_bytes(raw + b' ')
            try:
                rr = recover_initial(app, 'OBSERVATION_INCOMPLETE')
                assert rr['token'] == initial
                logs['sealed_observation_replaced'] = 'OBSERVATION_INCOMPLETE'
            finally:
                p.unlink(); held.rename(p)
            assert recover_initial(app)['token'] == initial
            # Lease break on sealed compressed archive source
            p = sorted(app.l.a.glob('*.jsonl.gz'))[0]
            b0 = lease_breaks(); r0 = len(m3.FULL_AUTHS)
            err = nonblock_write_error(p)
            assert err == '11', err
            delta = lease_breaks() - b0
            assert delta >= 1, delta
            r = recover_initial(app)
            assert r['token'] == initial
            assert m3.FULL_AUTHS[-1]['reason'] == 'seal_invalidation'
            logs['sealed_archive_lease_break'] = dict(child_errno=int(err), sigio_breaks=delta,
                reauth_reason=m3.FULL_AUTHS[-1]['reason'], new_fulls=len(m3.FULL_AUTHS) - r0)
            # Replace sealed compressed archive with corrupt source
            raw = p.read_bytes(); held = root / 'held_arch_replace'; p.rename(held); p.write_bytes(raw[:-3])
            try:
                msg = reject(lambda: app.act('recover'))
                assert app.l.state() == initial
                logs['sealed_archive_replaced'] = msg
            finally:
                p.unlink(); held.rename(p)
            assert recover_initial(app)['token'] == initial
            logs['sealed_archive_restored'] = True
            # Snapshot/cache disagreement
            sd = app.snap_digest; app.snap_digest = '0' * 64
            try: logs['snapshot_cache_disagreement'] = reject(lambda: app.act('recover'), 'snapshot')
            finally: app.snap_digest = sd
            assert recover_initial(app)['token'] == initial
            hits, misses = app.seals.checks, app.seals.counts()
            logs['seal_metadata_checks_before_close'] = hits
        finally:
            app.close()

    # authoritative DB negative cases (separate disposable copies)
    with tempfile.TemporaryDirectory(dir=temp) as td:
        root = open_copy(src, td, 'db_watermark')
        app = m3.StreamingResident(root, RUN, EPOCH)
        try:
            initial = recover_initial(app)['token']
            db = root / 'authority/ledger.db'
            con = sqlite3.connect(db); con.execute('update runs set u=67'); con.commit(); con.close()
            try: logs['wrong_watermark'] = reject(lambda: app.act('recover'), 'watermarks')
            finally:
                con = sqlite3.connect(db); con.execute('update runs set u=68'); con.commit(); con.close()
            assert recover_initial(app)['token'] == initial
        finally: app.close()

    with tempfile.TemporaryDirectory(dir=temp) as td:
        root = open_copy(src, td, 'db_issued')
        app = m3.StreamingResident(root, RUN, EPOCH)
        try:
            initial = recover_initial(app)['token']
            db = root / 'authority/ledger.db'
            con = sqlite3.connect(db)
            old_unit = con.execute('select unit from issued where i=1').fetchone()[0]
            con.execute('update issued set unit=? where i=1', ('0' * 64,)); con.commit(); con.close()
            try: logs['wrong_issued_identity'] = reject(lambda: app.act('recover'), 'issued unit')
            finally:
                con = sqlite3.connect(db); con.execute('update issued set unit=? where i=1', (old_unit,)); con.commit(); con.close()
            assert recover_initial(app)['token'] == initial
        finally: app.close()

    with tempfile.TemporaryDirectory(dir=temp) as td:
        root = open_copy(src, td, 'db_obs')
        app = m3.StreamingResident(root, RUN, EPOCH)
        try:
            initial = recover_initial(app)['token']
            db = root / 'authority/ledger.db'
            con = sqlite3.connect(db)
            old_h = con.execute('select h from obs where i=1').fetchone()[0]
            con.execute('update obs set h=? where i=1', ('0' * 64,)); con.commit(); con.close()
            try:
                rr = recover_initial(app, 'OBSERVATION_INCOMPLETE')
                assert rr['token'] == initial
                logs['sealed_observation_db_binding_tamper'] = 'OBSERVATION_INCOMPLETE'
            finally:
                con = sqlite3.connect(db); con.execute('update obs set h=? where i=1', (old_h,)); con.commit(); con.close()
            assert recover_initial(app)['token'] == initial
        finally: app.close()

    with tempfile.TemporaryDirectory(dir=temp) as td:
        root = open_copy(src, td, 'conflict')
        app = m3.StreamingResident(root, RUN, EPOCH)
        try:
            initial = recover_initial(app)['token']
            # real differing alternate body produces durable conflict lock
            from authority import put
            alt = app.w / 'alternate' / name(1)
            put(alt, (app.l.o / name(1)).read_bytes() + b' ')
            r = app.act('conflict', 1)
            assert r['status'] == 'CONFLICT' and r['token']['v'] == 141 and r['token']['locked']
            assert recover_initial(app, 'CONFLICT')['token'] == r['token']
            assert app.inspect(True) == 'CONFLICT'
            logs['conflict_lock'] = reject(lambda: app.act('finish'), 'incomplete')
            app.close()
            app = m3.StreamingResident(root, RUN, EPOCH)
            assert recover_initial(app, 'CONFLICT')['token'] == r['token']
            assert app.l.state()['u'] == BUDGET and not list(app.l.s.glob('*.unit'))
            logs['conflict_persistent'] = True
            logs['conflict_v'] = r['token']['v']
        finally: app.close()

    # resource limit via patched statvfs (no disk mutation)
    with tempfile.TemporaryDirectory(dir=temp) as td:
        root = open_copy(src, td, 'resource')
        app = m3.StreamingResident(root, RUN, EPOCH)
        try:
            initial = recover_initial(app)['token']
            orig = m3.os.statvfs
            class Low:
                f_bavail = 0; f_frsize = 4096; f_favail = 0
            m3.os.statvfs = lambda p: Low()
            try:
                rr = app.act('recover')
                assert rr['status'] == 'RESOURCE_LIMIT' and rr['token'] == initial
                assert app.inspect(True) == 'RESOURCE_LIMIT'
                logs['resource_limit'] = 'RESOURCE_LIMIT'
            finally:
                m3.os.statvfs = orig
            assert recover_initial(app)['token'] == initial
        finally: app.close()
    return logs

# ---------- partial fixed prefix 17 + published tail 18 ----------
PUB_SCRIPT = r'''
import sys,os,signal
from pathlib import Path
sys.path.insert(0, sys.argv[3]); sys.path.insert(0, sys.argv[4]); sys.path.insert(0, sys.argv[5])
import m3
from authority import name
orig=m3.put
def hooked(p,b):
    orig(p,b)
    if str(p).endswith('/units/'+name(18)):
        os.kill(os.getpid(),signal.SIGKILL)
m3.put=hooked
app=m3.StreamingResident(Path(sys.argv[1]),'m1-cycle','M1synthetic')
r=app.act('advance',18)
print('NOT_KILLED',r)
'''

CUT_SCRIPT = r'''
import sys,os,signal,json
from pathlib import Path
sys.path.insert(0, sys.argv[4]); sys.path.insert(0, sys.argv[5]); sys.path.insert(0, sys.argv[6])
import m3
cut=sys.argv[2]
if cut in ('before_rename','after_rename'):
    orig=m3.os.rename
    def ren(a,b):
        if cut=='before_rename': os.kill(os.getpid(),signal.SIGKILL)
        orig(a,b)
        if cut=='after_rename': os.kill(os.getpid(),signal.SIGKILL)
    m3.os.rename=ren
elif cut=='after_fsync':
    orig=m3.sync
    def sy(p):
        orig(p)
        if str(p).endswith('/writer'):
            os.kill(os.getpid(),signal.SIGKILL)
    m3.sync=sy
app=m3.StreamingResident(Path(sys.argv[1]),'m1-cycle','M1synthetic')
r=app.act('recover')
print('NOT_KILLED',json.dumps(r))
'''

RECOVER_SCRIPT = r'''
import sys,os,json,hashlib
from pathlib import Path
sys.path.insert(0, sys.argv[3]); sys.path.insert(0, sys.argv[4]); sys.path.insert(0, sys.argv[5])
import m3
from authority import H,J,name
root=Path(sys.argv[1]); successor=(sys.argv[2]=='successor')
app=m3.StreamingResident(root,'m1-cycle','M1synthetic')
out={}
try:
    r=app.act('recover',0)
    out['status']=r['status']; out['token']=r['token']
    wc=m3.WORKER_CALLS
    out['init_tails']=sum((x.get('profile',{}).get('tails') or 0) for x in wc if x['kind']=='init')
    out['tails_total']=sum((x.get('profile',{}).get('tails') or 0) for x in wc if x['kind']=='init')
    out['worker_kinds']=[x['kind'] for x in wc]
    kept=root/'writer'/'recovered-stage-000000000018'
    out['kept_files']=sorted(p.name for p in kept.iterdir()) if kept.exists() else None
    out['kept_hashes']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in kept.iterdir()} if kept.exists() else {}
    try:
        app.act('advance',18)
        out['advance18_before_confirm']='ACCEPTED'
    except Exception as ex:
        out['advance18_before_confirm']=str(ex)
    rc=app.act('confirmUnit',18); out['confirm18_status']=rc['status']; out['confirm18_token']=rc['token']
    out['confirm18_receipt']=hashlib.sha256(J(rc['receipt'])).hexdigest()
    ro=app.act('observe',18); out['observe18_status']=ro['status']; out['observe18_token']=ro['token']
    out['observe18_receipt']=hashlib.sha256(J(ro['receipt'])).hexdigest()
    if successor:
        # cache disagreement on active worker head
        wh=dict(app.worker_head); app.worker_head={'index':wh['index'],'digest':wh['digest'],'state':'0'*64}
        try:
            app.act('advance',19); out['worker_head_tamper']='ACCEPTED'
        except Exception as ex:
            out['worker_head_tamper']=str(ex)
        finally:
            app.worker_head=wh
        r19=app.act('advance',19); out['advance19_status']=r19['status']
        u19=hashlib.sha256((app.l.s/name(19)).read_bytes()).hexdigest(); out['unit19']=u19
        uobs=hashlib.sha256((app.l.o/name(19)).read_bytes()).hexdigest(); out['obs19']=uobs
        rc19=app.act('confirmUnit',19); out['confirm19_token']=rc19['token']
        out['confirm19_receipt']=hashlib.sha256(J(rc19['receipt'])).hexdigest()
        ro19=app.act('observe',19); out['observe19_status']=ro19['status']; out['observe19_token']=ro19['token']
        out['observe19_receipt']=hashlib.sha256(J(ro19['receipt'])).hexdigest()
finally:
    app.close()
print('RESULT '+json.dumps(out,sort_keys=True))
'''

NEG_SCRIPT = r'''
import sys,os,json,shutil
from pathlib import Path
sys.path.insert(0, sys.argv[3]); sys.path.insert(0, sys.argv[4]); sys.path.insert(0, sys.argv[5])
import m3
root=Path(sys.argv[1]); mode=sys.argv[2]
app=m3.StreamingResident(root,'m1-cycle','M1synthetic')
out={'mode':mode}; out['before_state']=app.l.state()
try:
    r=app.act('recover',0)
    out['result']=r
except Exception as ex:
    out['rejected']=type(ex).__name__+': '+str(ex)
finally:
    try: out['after_state']=app.l.state()
    except Exception as ex: out['after_state_error']=str(ex)
    stage=root/'writer/inflight'
    out['stage_exists']=stage.exists()
    out['stage_files']=sorted(p.name for p in stage.iterdir()) if stage.exists() else []
    app.close()
print('RESULT '+json.dumps(out,sort_keys=True))
'''

def subprocess_run(args):
    r = subprocess.run([sys.executable, '-c', args[0]] + [str(x) for x in args[1:]],
                       capture_output=True, text=True, timeout=180)
    return r

def parse_result(stdout):
    for line in stdout.splitlines():
        if line.startswith('RESULT '):
            return json.loads(line[len('RESULT '):])
    raise AssertionError('no RESULT in output: ' + stdout[-2000:])

def make_partial_dir(workdir, temp):
    root = Path(temp) / 'pub_setup' / 'integrated'
    root.parent.mkdir(parents=True, exist_ok=True)
    app = m3.StreamingResident(root, RUN, EPOCH, True)
    try:
        assert app.act('configure')['status'] == 'READY'
        for i in range(1, 18):
            assert app.act('advance', i)['status'] == 'PENDING_CONFIRM'
            assert app.act('confirmUnit', i)['status'] == 'OBSERVATION_INCOMPLETE'
            assert app.act('observe', i)['status'] == 'READY'
        assert app.act('packSegment', 17)['status'] == 'READY'
        assert app.act('confirmArchive', 17)['status'] == 'READY'
        assert app.act('reclaim', 17)['status'] == 'READY'
        r = app.act('recover')
        assert r['status'] == 'READY' and r['token']['u'] == 17 and r['token']['a'] == 17 and r['token']['v'] == 35
    finally:
        app.close()
    return root

def tail_cases(workdir, temp):
    logs = {}
    paths = [str(HERE), str(HERE.parent.parent), str(HERE.parent / 'multi')]
    # Need Path('/root/...')? parent chain: HERE=/repo/engineering/d09/m3; HERE.parent.parent=/repo/engineering, HERE.parent=/repo/engineering/d09
    paths = [str(HERE), str(HERE.parent), str(HERE.parent / 'multi')]
    partial = make_partial_dir(workdir, temp)
    # publish unit 18 and SIGKILL at terminal spool publication point
    r = subprocess.run([sys.executable, '-c', PUB_SCRIPT, str(partial), '', paths[0], paths[1], paths[2]],
                       capture_output=True, text=True, timeout=180)
    assert r.returncode == -signal.SIGKILL, (r.returncode, r.stdout, r.stderr)
    stage = partial / 'writer/inflight'
    files = sorted(p.name for p in stage.iterdir())
    assert files == ['000000000018.unit', 'm1-cycle-18.gz'], files
    assert (partial / 'writer/units' / name(18)).is_file()
    assert (partial / 'writer/obs' / name(18)).is_file()
    h_unit = sha_file(stage / name(18)); h_side = sha_file(stage / 'm1-cycle-18.gz')
    h_obs = sha_file(partial / 'writer/obs' / name(18))
    assert h_unit == EXPECT['unit18'] and h_side == EXPECT['side18'] and h_obs == EXPECT['obs18']
    logs['published_tail'] = dict(stage_files=files, unit18=h_unit, obs18=h_obs, side_gz=h_side,
                                  watermarks=[17, 17, 35])
    # recovery cuts
    for cut in ('before_rename', 'after_rename', 'after_fsync'):
        case_root = open_copy(partial, temp, 'cut_' + cut)
        # stage copy hashes before
        r = subprocess.run([sys.executable, '-c', CUT_SCRIPT, str(case_root), cut, '', *paths],
                           capture_output=True, text=True, timeout=180)
        assert r.returncode == -signal.SIGKILL, (cut, r.returncode, r.stdout, r.stderr)
        st = case_root / 'writer/inflight'
        kept = case_root / 'writer/recovered-stage-000000000018'
        if cut == 'before_rename':
            assert st.is_dir() and kept.exists() is False
        else:
            assert st.exists() is False and kept.is_dir()
        # recover in fresh process (optional successor only for after_fsync)
        rec = subprocess_run([RECOVER_SCRIPT, str(case_root), 'successor' if cut == 'after_fsync' else 'plain', *paths])
        assert rec.returncode == 0, (cut, rec.stdout, rec.stderr)
        out = parse_result(rec.stdout)
        assert out['status'] == 'PENDING_CONFIRM'
        assert out['token']['u'] == 17 and out['token']['a'] == 17 and out['token']['v'] == 35
        assert out['confirm18_token']['u'] == 18 and out['confirm18_token']['a'] == 17 and out['confirm18_token']['v'] == 36
        assert out['observe18_token']['u'] == 18 and out['observe18_token']['a'] == 17 and out['observe18_token']['v'] == 37
        assert out['confirm18_receipt'] == EXPECT['receipt_confirm18']
        assert out['observe18_receipt'] == EXPECT['receipt_observe18']
        assert out['confirm18_status'] == 'OBSERVATION_INCOMPLETE'
        assert out['observe18_status'] == 'READY'
        assert out['advance18_before_confirm'] and 'PENDING_CONFIRM' in out['advance18_before_confirm']
        assert out['kept_files'] == ['000000000018.unit', 'm1-cycle-18.gz']
        assert out['kept_hashes'][name(18)] == EXPECT['unit18']
        assert out['kept_hashes']['m1-cycle-18.gz'] == EXPECT['side18']
        assert out['init_tails'] == 1, out
        entry = dict(cut=cut, restart_replays=out['init_tails'], retained_unchanged=True,
                     watermarks=out['token'] and [out['token']['u'], out['token']['a'], out['token']['v']],
                     confirm18_receipt=out['confirm18_receipt'], observe18_receipt=out['observe18_receipt'],
                     refused_advance_before_confirm=out['advance18_before_confirm'])
        if cut == 'after_fsync':
            assert out['worker_head_tamper'] and 'worker head' in out['worker_head_tamper']
            assert out['advance19_status'] == 'PENDING_CONFIRM'
            assert out['unit19'] == EXPECT['unit19'] and out['obs19'] == EXPECT['obs19']
            assert out['confirm19_token']['u'] == 19 and out['confirm19_token']['a'] == 17 and out['confirm19_token']['v'] == 38
            assert out['observe19_token']['u'] == 19 and out['observe19_token']['a'] == 17 and out['observe19_token']['v'] == 39
            assert out['confirm19_receipt'] == EXPECT['receipt_confirm19']
            assert out['observe19_receipt'] == EXPECT['receipt_observe19']
            assert out['observe19_status'] == 'READY'
            entry['successor'] = dict(unit=19, unit_sha256=out['unit19'], observation_sha256=out['obs19'],
                status=out['observe19_status'], watermarks=[19, 17, 39],
                receipt_sha256=dict(confirmUnit=out['confirm19_receipt'], observe=out['observe19_receipt']),
                worker_head_tamper=out['worker_head_tamper'])
        logs['cut_' + cut] = entry
    # negatives on copies of publication state
    for mode, desc in (('missing_prior_observation', 'missing_prior_observation'),
                       ('corrupt_stage_observation', 'corrupt_stage_observation'),
                       ('corrupt_archive', 'corrupt_archive')):
        case_root = open_copy(partial, temp, 'neg_' + mode)
        if mode == 'missing_prior_observation':
            p = case_root / 'writer/obs' / name(1); p.rename(case_root / 'held_obs1')
        elif mode == 'corrupt_stage_observation':
            p = case_root / 'writer/inflight/m1-cycle-18.gz'; p.write_bytes(p.read_bytes()[:-3])
        elif mode == 'corrupt_archive':
            p = sorted((case_root / 'writer/segments').glob('*.jsonl.gz'))[0]
            p.write_bytes(p.read_bytes()[:-2])
        rec = subprocess_run([NEG_SCRIPT, str(case_root), mode, *paths])
        assert rec.returncode == 0, (mode, rec.stdout, rec.stderr)
        out = parse_result(rec.stdout)
        assert 'rejected' in out, out
        assert out['before_state'] == out['after_state'], out
        assert out['stage_exists'] is True
        assert out['stage_files'] == ['000000000018.unit', 'm1-cycle-18.gz']
        logs['negative_' + mode] = dict(rejected=out['rejected'], stage_unchanged=True,
            watermarks=[out['after_state']['u'], out['after_state']['a'], out['after_state']['v']])
    return logs

def main(workdir):
    workdir = Path(workdir).resolve()
    arm = workdir / 'm3_arm'
    assert (arm / 'integrated').is_dir(), arm
    m3.reset()
    with tempfile.TemporaryDirectory(prefix='m3-faults-') as temp:
        completed = completed_cases(arm, temp)
        tail = tail_cases(workdir, temp)
    res = dict(scope='DISPOSABLE_COMPLETED_ARM_AND_FIXED_PREFIX17_PUBLISHED_TAIL',
               additional_natural_units=0, tests=completed, tail_tests=tail)
    (workdir / 'faults.json').write_text(json.dumps(res, indent=2) + '\n')
    print(json.dumps(res, indent=2))

if __name__ == '__main__':
    main(sys.argv[1])
