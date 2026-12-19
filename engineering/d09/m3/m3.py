"""D09 M3 bounded streaming resident.

M3-A: confirmed-prefix/observation originals are verified once under Linux read
leases (store.Sealed) and held invariant by kernel lease + path/inode/size
checks; any lease break or identity change forces full streaming re-auth.
M3-B: archives stream row-by-row through bounded validation batches to a
persistent Node worker holding one checkpoint packet; active spool/temp
buffers have executable fixed bounds; archive/DB/observation growth is
reported separately, never claimed bounded.
M3-C: original row bytes, manifests, ledger transactions, receipts and
observations remain the only authority; original format and engine match.
Original leader transactions in engineering/d09/authority.py are reused
unchanged; this module only wraps/overrides call dispatch and verification.
"""
import base64, gzip, hashlib, json, os, resource, select, shutil, subprocess, sys, tempfile, time
from collections import defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'multi'))
sys.path.insert(0, str(HERE.parent))
import controller as m1
from authority import H, J, put, require, sync, name, LIMIT, Segment, paths, root_anchor
from store import Sealed, Invalid, breaks

WIDTH = m1.WIDTH
BUDGET = m1.BUDGET
MAX_SIDE = m1.MAX_SIDE
STREAM_BATCH = WIDTH
SIDE_GZ_BOUND = MAX_SIDE + 65536
STAGE_BOUND = LIMIT + SIDE_GZ_BOUND
ACTIVE_SPOOL_FILES = WIDTH + 1
ACTIVE_SPOOL_BYTES = (WIDTH + 1) * LIMIT
ACTIVE_MEM_BOUND_KIB = 262144
BOUNDARY_POINTS = (WIDTH, 2 * WIDTH, 3 * WIDTH, 4 * WIDTH)
now = time.perf_counter_ns

STATS = {'normal': defaultdict(int), 'restart': defaultdict(int)}
WORKER_CALLS = []
BOUNDARIES = []
FULL_AUTHS = []
PEAKS = defaultdict(int)
_IDS = [0]

def reset():
    STATS['normal'].clear()
    STATS['restart'].clear()
    WORKER_CALLS.clear()
    BOUNDARIES.clear()
    FULL_AUTHS.clear()
    PEAKS.clear()
    _IDS[0] = 0

def peak(key, value):
    if value > PEAKS[key]:
        PEAKS[key] = value

class HashingReader:
    def __init__(self, fd):
        self.fd = fd
        self.h = hashlib.sha256()
        self.size = 0
        self.reads = 0
    def read(self, n=-1):
        if n is None or n < 0:
            chunks = []
            while True:
                b = os.read(self.fd, 65536)
                if not b: break
                self.h.update(b); self.size += len(b); self.reads += 1
                chunks.append(b)
            return b''.join(chunks)
        b = os.read(self.fd, n)
        if b:
            self.h.update(b); self.size += len(b); self.reads += 1
        return b

class StreamingResident(m1.System):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self._orig = {k: getattr(self.l, k) for k in ('confirm', 'history', 'observation', 'original', 'segment')}
        self.l.confirm = self._w_confirm
        self.l.history = self._w_history
        self.l.observation = self._w_observation
        self.l.original = self._w_original
        self.l.segment = self._w_segment
        self.seals = Sealed()
        self.proc = None
        self.active = None
        self.active_tmp = None
        self.worker_head = None
        self.worker_pid = None
        self.worker_rss = 0
        self.worker_cache = {'checkpointBytes': 0, 'tailBytes': 0}
        self.phase = 'restart'
        self.verified = False
        self.tail_verified = None
        self.snap_u = 0
        self.snap_a = 0
        self.snap_digest = None
        self.snap_after = None
        self.snap_state = None
        self.snap_prev_state = None
        self.snap_manifest = None
        self.snap_row = None
        self.snap_units = {}
        self.snap_obs = {}
        self.obs_sealed = set()
        self.sealed_archives = {}
        self.db_version = self.l.one('pragma data_version')[0]
        self._add('db_version_baselines')
        _IDS[0] += 1
        self.iid = _IDS[0]

    # ---- counters and worker plumbing ----
    def _add(self, key, n=1, phase=None):
        STATS[phase or self.phase][key] += n

    def _read_worker_line(self):
        require(select.select([self.proc.stdout], [], [], 30)[0], 'worker timeout')
        raw = self.proc.stdout.readline()
        require(raw, 'worker EOF')
        return json.loads(raw)

    def _record_worker(self, kind, res, wall, rows=0, tails=0, starts=0):
        prof = res.get('profile') or {}
        entry = dict(kind=kind, iid=self.iid, phase=self.phase, wall=wall, profile=prof,
                     rss=res.get('rss', 0), rows=rows, tails=tails, starts=starts)
        if 'head' in res: entry['head'] = res['head']
        if 'ns' in res: entry['ns'] = res['ns']
        if 'cache' in res: entry['cache'] = res['cache']
        WORKER_CALLS.append(entry)
        if res.get('rss', 0):
            self.worker_rss = max(self.worker_rss, res['rss'])
            peak('worker_rss_kib', res['rss'])
        c = res.get('cache')
        if c:
            self.worker_cache = c
            peak('worker_checkpoint_bytes', c.get('checkpointBytes', 0))
            peak('worker_tail_bytes', c.get('tailBytes', 0))

    def start_worker(self):
        self.stop_worker()
        t0 = now()
        self.active_tmp = tempfile.TemporaryDirectory(prefix='m3-active-', dir=self.w)
        self.active = Path(self.active_tmp.name)
        self.proc = subprocess.Popen(
            ['node', str(HERE / 'stream_worker.js'), str(self.w / 'root'), self.root, self.run, str(self.active)],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        res = self._read_worker_line()
        wall = now() - t0
        require(res.get('ok') and res.get('ready'), 'worker ready')
        self.worker_pid = self.proc.pid
        self._record_worker('ready', res, wall, rows=0, tails=0, starts=1)
        self._add('worker_spawns')
        self._add('worker_spawn_ns', wall)
        return res

    def stop_worker(self):
        if self.proc is not None:
            if self.proc.poll() is None:
                self.proc.terminate()
                try: self.proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    self.proc.kill(); self.proc.wait()
            for s in (self.proc.stdin, self.proc.stdout):
                try: s.close()
                except Exception: pass
            self.proc = None
        if self.active_tmp is not None:
            self.active_tmp.cleanup(); self.active_tmp = None
        self.active = None
        self.worker_head = None
        self.worker_pid = None
        self.worker_cache = {'checkpointBytes': 0, 'tailBytes': 0}
        self.verified = False

    def close(self):
        try:
            self.stop_worker()
            self.seals.clear()
            self.seals.reset_breaks()
        finally:
            super().close()

    def send_worker(self, q, kind, rows=0):
        t0 = now()
        try:
            msg = J(q)
            peak('worker_request_bytes', len(msg))
            self.proc.stdin.write(msg + b'\n')
            self.proc.stdin.flush()
            res = self._read_worker_line()
        except Exception:
            raise
        wall = now() - t0
        if not res.get('ok'):
            raise ValueError('worker: ' + str(res.get('error')))
        prof = res.get('profile') or {}
        tails = res.get('tails', prof.get('tails', 0))
        if kind == 'validate':
            got = prof.get('rows', 0)
            require(got == rows and rows <= STREAM_BATCH, 'worker batch')
            self._record_worker(kind, res, wall, rows=got, tails=0, starts=0)
            self._add('worker_validate_calls')
            self._add('worker_validate_rows', got)
            self._add('worker_validate_wall_ns', wall)
            peak('worker_batch_rows', rows)
        elif kind == 'init':
            self._record_worker(kind, res, wall, rows=prof.get('rows', 0), tails=tails, starts=0)
            self._add('worker_init_calls')
            self._add('worker_init_wall_ns', wall)
            self._add('worker_init_tails', tails)
        elif kind == 'advance':
            self._record_worker(kind, res, wall, rows=prof.get('rows', 0), tails=tails, starts=0)
            self._add('worker_advance_calls')
            self._add('worker_advance_wall_ns', wall)
            self._add('worker_advance_core_ns', res.get('ns', 0))
            self._add('worker_advance_side_ns', prof.get('side', 0))
        else:
            raise ValueError('worker command')
        return res

    # ---- guard and snapshot helpers ----
    def root_bytes(self):
        b = (self.w / 'root').read_bytes()
        self._add('root_reads')
        self._add('root_bytes', len(b))
        require(b == m1.config(self.run), 'wrong root')
        return b

    def _seals_valid(self):
        if breaks() != self.seals.breaks:
            self._add('sealed_break_detected')
            return False
        before = self.seals.checks
        ok = self.seals.valid()
        self._add('sealed_metadata_checks', self.seals.checks - before)
        self._add('sealed_valid_checks')
        return ok

    def _ensure_verified(self, root_checked=False):
        if not root_checked:
            self.root_bytes()
        if not self.verified:
            self._full_auth('initialize')
        if self.proc is None or self.proc.poll() is not None:
            self._add('worker_dead_restarts')
            self._full_auth('worker_dead')
        if not self._seals_valid():
            self._add('seal_invalidations')
            self._full_auth('seal_invalidation')

    def _seal_obs(self, i, h):
        p = self.l.o / name(i)
        if str(p) in self.seals.files:
            require(self.seals.seal_bytes(p, h) == h, 'observation seal')
            return
        try:
            size = p.stat().st_size
        except OSError:
            self._add('observation_seal_reads')
            self._add('observation_seal_hashes')
            raise
        self._add('observation_seal_reads')
        self._add('observation_seal_hashes')
        self._add('observation_seal_rows')
        self._add('observation_seal_bytes', size)
        self.seals.seal_bytes(p, h)

    def _db_version_check(self):
        v = self.l.one('pragma data_version')[0]
        self._add('db_version_checks')
        if v != self.db_version:
            self._add('db_version_changes')
            return False
        return True

    def _obs_complete(self):
        u = self.snap_u
        rows = self.l.one('select count(*) from obs o join units un on o.i=un.i and o.unit=un.h where o.i between 1 and ?', u)[0] if u > 0 else 0
        if rows == u and len(self.obs_sealed) == u and len(self.snap_obs) == u:
            return True
        complete = True
        for i in range(1, u + 1):
            r = self.l.one('select h,unit from obs where i=?', i)
            if not r or r[1] != self.snap_units.get(i):
                complete = False
                continue
            h = r[0]
            p = self.l.o / name(i)
            if i in self.obs_sealed and self.seals.check_path(p, h):
                continue
            self._add('observation_rechecks')
            try:
                size = p.stat().st_size
            except OSError:
                complete = False
                continue
            self._add('old_observation_reads')
            self._add('old_observation_hashes')
            self._add('old_observation_rows')
            self._add('old_observation_bytes', size)
            try:
                self.seals.seal_bytes(p, h)
            except (FileNotFoundError, Invalid, OSError):
                complete = False
                continue
            self.obs_sealed.add(i)
            self.snap_obs[i] = h
        return complete and len(self.obs_sealed) == u and len(self.snap_obs) == u

    def _temp_inventory(self):
        stage_files = []
        stage_bytes = 0
        if self.stage.exists() and self.stage.is_dir() and not self.stage.is_symlink():
            for p in sorted(self.stage.iterdir()):
                stage_files.append(p.name)
                if p.is_file(): stage_bytes += p.stat().st_size
        active_files = []
        active_bytes = 0
        if self.active is not None and self.active.exists():
            for p in sorted(self.active.iterdir()):
                active_files.append(p.name)
                if p.is_file(): active_bytes += p.stat().st_size
        return stage_files, stage_bytes, active_files, active_bytes

    def _sample_temp(self, label):
        stage_files, stage_bytes, active_files, active_bytes = self._temp_inventory()
        require(len(stage_files) <= 2, 'stage temp files')
        require(len(active_files) <= 1, 'active temp files')
        require(stage_bytes <= STAGE_BOUND, 'stage temp bound')
        require(active_bytes <= SIDE_GZ_BOUND, 'active temp bound')
        require(stage_bytes + active_bytes <= STAGE_BOUND, 'temp bound')
        self._add('temp_samples')
        peak('stage_temp_bytes', stage_bytes)
        peak('active_temp_bytes', active_bytes)
        peak('temp_total_bytes', stage_bytes + active_bytes)
        return dict(label=label, stage_files=stage_files, stage_bytes=stage_bytes,
                    active_files=active_files, active_bytes=active_bytes)

    # ---- streaming full authentication (restart / invalidation) ----
    def _full_auth(self, reason):
        t0 = now()
        self.phase = 'restart'
        self.verified = False
        self.tail_verified = None
        self._add('full_auth_runs')
        try:
            self.stop_worker()
            self.seals.clear(); self.seals.reset_breaks()
            self.root_bytes()
            l = self.l
            t = l.state(); u, a = t['u'], t['a']
            require(0 <= a <= u <= BUDGET, 'watermarks')
            require(u - a <= WIDTH, 'active segment window')
            require(not t['locked'], 'locked')
            expected = {name(i) for i in range(1, u + 2)}
            require({p.name for p in l.s.glob('*.unit')} <= expected, 'gap')
            self.start_worker()
            snap_units = {}
            prev_anchor = root_anchor(l.root)
            last_row = None
            last_digest = self.root
            last_after = self.root
            last_state = l.root
            prev_state = l.root
            batch = []
            validated = 0
            def flush():
                nonlocal batch, validated
                if batch:
                    self.send_worker({'cmd': 'validate', 'rows': batch}, 'validate', rows=len(batch))
                    validated += len(batch)
                    batch = []
            archived = l.sql('select i,m,h from archives where i>0 order by i').fetchall()
            total_rows = 0
            archive_rows = 0
            spool_rows = 0
            sealed_archives = {}
            for ai, mb, stored_h in archived:
                require(H(mb) == stored_h, 'archive manifest')
                m = json.loads(mb)
                require(J(m) == mb, 'archive manifest canonical')
                require(prev_anchor['index'] + 1 == m['first'] and m['last'] == ai, 'archive bounds')
                require(m['last'] - m['first'] + 1 <= WIDTH, 'segment limit')
                body_path, meta_path = paths(l.a, m)
                self._add('manifest_reads')
                self._add('manifest_hashes')
                try: msize = meta_path.stat().st_size
                except OSError: msize = 0
                self._add('manifest_bytes', msize)
                self.seals.seal_bytes(meta_path, stored_h)
                self._add('archive_manifest_seals')
                fd, dev, ino, size = self.seals.open_sealed(body_path)
                try:
                    hr = HashingReader(fd)
                    seg = Segment(l.root, prev_anchor, LIMIT)
                    rows_in = 0
                    with gzip.GzipFile(fileobj=hr, mode='rb') as f:
                        for idx in range(m['first'], m['last'] + 1):
                            b = f.readline(LIMIT + 1)
                            require(b, 'archive row missing')
                            seg.add(b)
                            x = json.loads(b)
                            require((H(b), x['before'], x['after']) == l.unit(idx), 'history')
                            pin = l.one('select unit from issued where i=?', idx)
                            require(pin is not None and pin[0] == H(b), 'issued unit')
                            sp = l.s / name(idx)
                            if sp.exists():
                                require(sp.read_bytes() == b, 'overlap')
                                self._add('overlap_reads'); self._add('overlap_bytes', len(b))
                            snap_units[idx] = H(b)
                            prev_state = last_state; last_state = x['state']
                            last_row = b; last_digest = H(b); last_after = x['after']
                            total_rows += 1; archive_rows += 1; rows_in += 1
                            self._add('history_rows'); self._add('history_row_bytes', len(b))
                            peak('history_row_max_bytes', len(b))
                            batch.append({'index': idx, 'bytes': base64.b64encode(b).decode('ascii')})
                            if len(batch) >= STREAM_BATCH: flush()
                        require(f.read(1) == b'', 'archive trailing rows')
                    require(hr.size == size, 'archive compressed size')
                    self._add('archive_body_reads'); self._add('archive_compressed_bytes', hr.size)
                    peak('archive_body_compressed_bytes', hr.size)
                    m2, z = seg.finish()
                    require(m2 == m and z == l.anchor(ai), 'archive chain')
                    require(rows_in == m['last'] - m['first'] + 1, 'archive row count')
                    try:
                        self.seals.register(body_path, fd, dev, ino, hr.h.hexdigest(), hr.size)
                    finally:
                        fd = None
                    sealed_archives[ai] = stored_h
                    prev_anchor = z
                except Exception:
                    if fd is not None:
                        try: os.close(fd)
                        except OSError: pass
                    raise
            require(total_rows == a, 'archive gap')
            require(prev_anchor == l.anchor(a), 'archive anchor')
            if a < u:
                sseg = Segment(l.root, prev_anchor, LIMIT)
                for idx in range(a + 1, u + 1):
                    p = l.s / name(idx)
                    require(p.is_file() and not p.is_symlink(), 'missing spool unit')
                    b = p.read_bytes()
                    require(len(b) <= LIMIT, 'spool row size')
                    sseg.add(b)
                    x = json.loads(b)
                    require(H(b) == l.unit(idx)[0] and (x['before'], x['after']) == l.unit(idx)[1:], 'history')
                    pin = l.one('select unit from issued where i=?', idx)
                    require(pin is not None and pin[0] == H(b), 'issued unit')
                    snap_units[idx] = H(b)
                    prev_state = last_state; last_state = x['state']
                    last_row = b; last_digest = H(b); last_after = x['after']
                    total_rows += 1; spool_rows += 1
                    self._add('spool_auth_reads'); self._add('spool_auth_bytes', len(b))
                    batch.append({'index': idx, 'bytes': base64.b64encode(b).decode('ascii')})
                    if len(batch) >= STREAM_BATCH: flush()
                sseg.finish()
            require(total_rows == u, 'prefix count')
            tail_file = l.s / name(u + 1)
            has_tail = tail_file.exists()
            tail_bytes = None
            tail_after = None
            if has_tail:
                require(u < BUDGET, 'budget')
                tail_bytes = tail_file.read_bytes()
                require(len(tail_bytes) <= LIMIT, 'tail size')
                tx = json.loads(tail_bytes)
                require(tx['index'] == u + 1 and tx['prev'] == last_digest and tx['before'] == last_after, 'tail chain')
                tail_after = tx['after']
                self._add('tail_checks')
            flush()
            d = u + (1 if has_tail else 0)
            require(d <= BUDGET, 'range')
            require(d - a <= WIDTH, 'active segment window')
            require(l.one('select count(*) from issued')[0] == d, 'lost issued unit')
            if u > 0:
                require(l.one('select count(*) from issued i join units un on i.i=un.i and i.unit=un.h where i.i between 1 and ?', u)[0] == u, 'issued unit')
            if has_tail:
                pin = l.one('select unit from issued where i=?', u + 1)
                require(pin is not None and pin[0] == H(tail_bytes), 'issued unit')
            checkpoint_b64 = base64.b64encode(last_row).decode('ascii') if u > 0 else None
            checkpoint_digest = H(last_row) if u > 0 else None
            tail_b64 = base64.b64encode(tail_bytes).decode('ascii') if has_tail else None
            tail_digest = H(tail_bytes) if has_tail else None
            if u > 0:
                require(last_row is not None and len(last_row) <= LIMIT, 'checkpoint row')
            res = self.send_worker(
                {'cmd': 'init', 'u': u, 'checkpoint': checkpoint_b64, 'checkpointDigest': checkpoint_digest,
                 'tail': tail_b64, 'tailDigest': tail_digest}, 'init')
            i = u + 1
            expected_head = {'index': i if has_tail else u,
                             'digest': tail_digest if has_tail else last_digest,
                             'state': tail_after if has_tail else last_after}
            require(res.get('head') == expected_head, 'worker head')
            require(res.get('tails', 0) == (1 if has_tail else 0), 'worker tails')
            self.worker_head = res['head']
            self.worker_rss = max(self.worker_rss, res.get('rss', 0))
            self.snap_u = u; self.snap_a = a
            self.snap_digest = last_digest; self.snap_after = last_after
            self.snap_state = l.root if u == 0 else last_state
            self.snap_prev_state = None if u == 0 else prev_state
            self.snap_manifest = t['archive']
            self.snap_row = last_row
            self.snap_units = snap_units
            self.snap_obs = {}
            self.obs_sealed = set()
            self.sealed_archives = sealed_archives
            require(self.snap_digest == t['unit'], 'unit anchor')
            require(self.snap_manifest == l.anchor(a)['manifest'], 'archive anchor')
            for idx in range(1, u + 1):
                r = l.one('select h,unit from obs where i=?', idx)
                if not r or r[1] != snap_units[idx]:
                    self._add('missing_observations')
                    continue
                h = r[0]
                p = l.o / name(idx)
                try:
                    size = p.stat().st_size
                except OSError:
                    self._add('confirmed_observation_missing')
                    continue
                self._add('confirmed_observation_reads')
                self._add('confirmed_observation_hashes')
                self._add('confirmed_observation_rows')
                self._add('confirmed_observation_bytes', size)
                peak('observation_raw_bytes', size)
                try:
                    self.seals.seal_bytes(p, h)
                except (FileNotFoundError, Invalid, OSError):
                    self._add('confirmed_observation_bad')
                    continue
                self.obs_sealed.add(idx)
                self.snap_obs[idx] = h
            if has_tail:
                raw = self.authenticate(tail_bytes)
                self._add('full_auth_tail_observation_auths')
                self.seals.seal_bytes(l.o / name(u + 1), H(raw))
                self._add('tail_observation_seal_reads')
                self._add('tail_observation_seal_hashes')
                self._add('tail_observation_seal_bytes', len(raw))
                self.tail_verified = dict(i=u + 1, unit=H(tail_bytes), side=H(raw), state=tail_after)
                self.l.checked[u + 1] = H(tail_bytes)
            if not self._seals_valid():
                raise ValueError('seal invalid after full auth')
            self.db_version = self.l.one('pragma data_version')[0]
            ns = now() - t0
            self.verified = True
            self.phase = 'normal'
            STATS['restart']['full_auth_ns'] += ns
            FULL_AUTHS.append(dict(iid=self.iid, u=u, a=a, has_tail=has_tail,
                tail_unit=H(tail_bytes) if has_tail else None, reason=reason,
                rows_validated=validated, archive_rows=archive_rows, spool_rows=spool_rows,
                history_rows=total_rows, observation_sealed=len(self.obs_sealed),
                observation_missing=u - len(self.obs_sealed),
                sealed_files=len(self.seals), sealed_counts=self.seals.counts(),
                worker_pid=self.worker_pid, ns=ns))
            if u == a and u in BOUNDARY_POINTS and not has_tail and len(self.obs_sealed) == u:
                self._record_boundary('full_auth')
            return FULL_AUTHS[-1]
        except Exception:
            try:
                self.stop_worker()
            finally:
                self.seals.clear(); self.seals.reset_breaks()
                self.verified = False; self.tail_verified = None; self.phase = 'restart'
            raise

    # ---- observation authentication ----
    def authenticate(self, b):
        t0 = now()
        self._add('authenticate_calls')
        try:
            x = json.loads(b); i = x['index']
            raw = (self.l.o / name(i)).read_bytes()
            self._add('observation_auth_reads')
            self._add('observation_auth_rows')
            self._add('observation_auth_bytes', len(raw))
            peak('observation_raw_bytes', len(raw))
            require(len(raw) <= MAX_SIDE, 'observation size')
            pin = self.l.one('select unit,side from issued where i=?', i)
            require(pin == (H(b), H(raw)), 'issued identity')
            meta = json.loads(raw)
            require(raw == J(meta), 'noncanonical observation')
            if i == 1:
                prev = self.l.root
            elif i - 1 == self.snap_u:
                prev = self.snap_state if self.snap_u > 0 else self.l.root
            elif i == self.snap_u and self.snap_prev_state is not None:
                prev = self.snap_prev_state
            else:
                self._add('previous_row_fallbacks')
                prev = json.loads(self.l.original(i - 1))['state']
            f = f'{self.run}-{i}.gz'
            token = dict(meta, file=f, sha256=H(raw), steps=len(meta['steps']))
            self._add('observation_auth_hashes')
            gz = gzip.compress(raw, compresslevel=1, mtime=0)
            require(len(gz) <= SIDE_GZ_BOUND, 'observation auth temp bound')
            peak('auth_temp_gz_bytes', len(gz))
            self._add('auth_temp_writes')
            self._add('auth_temp_bytes_written', len(gz))
            with tempfile.TemporaryDirectory(dir=self.w) as tmp:
                d = Path(tmp)
                (d / f).write_bytes(gz)
                m1.ports.check(d, token, b, prev, self.root, 'SYNTHETIC_LIVE')
            return raw
        finally:
            self._add('authenticate_ns', now() - t0)

    # ---- archive sealing at confirmation ----
    def _seal_archive(self, ai):
        if ai in self.sealed_archives:
            return self.sealed_archives[ai]
        l = self.l
        r = l.one('select m,h from archives where i=? and i>0', ai)
        require(r is not None, 'archive row')
        mb, stored_h = r
        require(H(mb) == stored_h, 'archive manifest')
        m = json.loads(mb)
        require(J(m) == mb, 'archive manifest canonical')
        body_path, meta_path = paths(l.a, m)
        self._add('manifest_reads'); self._add('manifest_hashes')
        try: msize = meta_path.stat().st_size
        except OSError: msize = 0
        self._add('manifest_bytes', msize)
        self.seals.seal_bytes(meta_path, stored_h)
        self._add('archive_manifest_seals')
        fd, dev, ino, size = self.seals.open_sealed(body_path)
        try:
            hr = HashingReader(fd)
            dh = hashlib.sha256(); total = 0
            with gzip.GzipFile(fileobj=hr, mode='rb') as f:
                while True:
                    chunk = f.read(65536)
                    if not chunk: break
                    dh.update(chunk); total += len(chunk)
            require(hr.size == size, 'archive compressed size')
            require(total == m['bytes'] and dh.hexdigest() == m['sha256'], 'archive content')
            try:
                self.seals.register(body_path, fd, dev, ino, hr.h.hexdigest(), hr.size)
            finally:
                fd = None
        except Exception:
            if fd is not None:
                try: os.close(fd)
                except OSError: pass
            raise
        self._add('archive_body_seal_reads')
        self._add('archive_body_seal_compressed_bytes', hr.size)
        self._add('archive_body_seal_uncompressed_rows')
        self._add('archive_body_seal_uncompressed_bytes', total)
        peak('archive_body_compressed_bytes', hr.size)
        self.sealed_archives[ai] = stored_h
        return stored_h

    # ---- post-confirm snapshot synchronization ----
    def _sync_after_confirm(self, op, payload, out):
        l = self.l; t = l.state()
        require((not t['locked']) or out.get('status') == 'CONFLICT', 'locked')
        if t['u'] > self.snap_u:
            require(t['u'] == self.snap_u + 1, 'snapshot unit step')
            i = t['u']
            p = l.s / name(i)
            require(p.is_file() and not p.is_symlink(), 'missing confirmed spool')
            b = p.read_bytes()
            self._add('commit_unit_reads'); self._add('commit_unit_bytes', len(b))
            require(len(b) <= LIMIT, 'range')
            h = H(b); x = json.loads(b)
            require(x['index'] == i and x['prev'] == self.snap_digest and x['before'] == self.snap_after, 'commit chain')
            require(l.unit(i) == (h, x['before'], x['after']), 'commit unit row')
            pin = l.one('select unit from issued where i=?', i)
            require(pin is not None and pin[0] == h, 'issued unit')
            self.snap_prev_state = self.l.root if self.snap_u == 0 else self.snap_state
            self.snap_state = x['state']
            self.snap_units[i] = h
            self.snap_digest = h; self.snap_after = x['after']; self.snap_row = b; self.snap_u = i
            l.checked[i] = h
        if t['a'] > self.snap_a:
            require(t['a'] <= self.snap_u, 'archive ahead')
            for (ai,) in l.sql('select i from archives where i>? and i<=? order by i', (self.snap_a, t['a'])).fetchall():
                self._seal_archive(ai)
            self.snap_a = t['a']
            self.snap_manifest = t['archive']
        require(self.snap_u == t['u'] and self.snap_a == t['a'], 'snapshot sync')
        require(self.snap_digest == t['unit'], 'unit snapshot')
        if t['a'] == 0:
            require(t['archive'] == self.root and self.snap_manifest == t['archive'], 'archive snapshot')
        else:
            require(t['archive'] == self.sealed_archives.get(t['a']) and self.snap_manifest == t['archive'], 'archive snapshot')
        if op == 'obs' and out.get('status') == 'OK':
            i = payload['i']
            r = l.one('select h,unit from obs where i=?', i)
            require(r is not None, 'obs row')
            h, unit = r
            require(unit == self.snap_units.get(i), 'obs unit')
            self._seal_obs(i, h)
            self.snap_obs[i] = h
            self.obs_sealed.add(i)
        if self.tail_verified is not None and self.tail_verified.get('i', 0) <= self.snap_u:
            self.tail_verified = None

    def _w_confirm(self, op, rid, expected, payload, cut=None):
        self._add('confirm_calls')
        t0 = now()
        try:
            out = self._orig['confirm'](op, rid, expected, payload, cut)
        finally:
            self._add('confirm_ns', now() - t0)
        self._add('confirm_returns')
        try:
            self._sync_after_confirm(op, payload, out)
        except Exception:
            self.verified = False
            self.tail_verified = None
            raise
        return out

    def _w_history(self):
        self._add('history_calls')
        t0 = now()
        try:
            out = self._orig['history']()
        finally:
            self._add('history_ns', now() - t0)
        self._add('history_result_rows', len(out))
        self._add('history_result_bytes', sum(len(b) for b in out))
        return out

    def _w_observation(self, i):
        self._add('observation_calls')
        t0 = now()
        try:
            out = self._orig['observation'](i)
        finally:
            self._add('observation_ns', now() - t0)
        if out is not None:
            p = self.l.o / name(i)
            try: size = p.stat().st_size
            except OSError: size = 0
            self._add('observation_method_reads')
            self._add('observation_method_hashes')
            self._add('observation_method_rows')
            self._add('observation_method_bytes', size)
        return out

    def _w_original(self, i):
        self._add('original_calls')
        t0 = now()
        try:
            out = self._orig['original'](i)
        finally:
            self._add('original_ns', now() - t0)
        self._add('original_rows')
        self._add('original_bytes', len(out))
        return out

    def _w_segment(self, m):
        self._add('segment_calls')
        t0 = now()
        try:
            out = self._orig['segment'](m)
        finally:
            self._add('segment_ns', now() - t0)
        self._add('segment_rows', m['last'] - m['first'] + 1)
        try: size = paths(self.l.a, m)[0].stat().st_size
        except OSError: size = 0
        self._add('segment_compressed_bytes', size)
        return out

    # ---- main guarded inspect / advance ----
    def inspect(self, go=False):
        t0 = now()
        self._add('inspect_calls')
        l = self.l
        try:
            self.root_bytes()
            t = l.state(); u = t['u']
            require(0 <= t['a'] <= u <= BUDGET, 'watermarks')
            if t['locked']: return 'CONFLICT'
            self._ensure_verified(root_checked=True)
            if not self._db_version_check():
                self._full_auth('db_version')
            t = l.state(); u = t['u']; a = t['a']
            require(0 <= a <= u <= BUDGET, 'watermarks')
            require(u - a <= WIDTH, 'active segment window')
            if t['locked']: return 'CONFLICT'
            require(self.verified, 'not verified')
            require(self.snap_u == u and self.snap_a == a and self.snap_digest == t['unit'] and self.snap_manifest == t['archive'], 'snapshot')
            expected = {name(i) for i in range(1, u + 2)}
            spool_names = {p.name for p in l.s.glob('*.unit')}
            require(spool_names <= expected, 'gap')
            require({name(i) for i in range(a + 1, u + 1)} <= spool_names, 'missing spool unit')
            has_tail = False
            tailb = None; tail_after = None
            spool_files = []
            spool_bytes = 0
            for p in sorted(l.s.glob('*.unit')):
                b = p.read_bytes()
                self._add('spool_reads'); self._add('spool_read_bytes', len(b))
                require(len(b) <= LIMIT, 'range')
                spool_files.append(p.name); spool_bytes += len(b)
                idx = int(p.name[:-5])
                require(p.name == name(idx), 'spool name')
                x = json.loads(b)
                require(x.get('index') == idx, 'spool index')
                if idx <= u:
                    require(idx in self.snap_units and H(b) == self.snap_units[idx], 'spool identity')
                else:
                    require(idx == u + 1 and not has_tail and u < BUDGET, 'range')
                    require(x['prev'] == self.snap_digest and x['before'] == self.snap_after, 'tail chain')
                    has_tail = True; tailb = b; tail_after = x['after']
            require(len(spool_files) <= ACTIVE_SPOOL_FILES, 'active spool files')
            require(spool_bytes <= ACTIVE_SPOOL_BYTES, 'active spool bytes')
            peak('active_spool_files', len(spool_files))
            peak('active_spool_bytes', spool_bytes)
            self._add('spool_samples')
            d = u + (1 if has_tail else 0)
            require(d <= BUDGET, 'range')
            require(d - a <= WIDTH, 'active segment window')
            if has_tail:
                self._add('tail_checks')
                self.l.checked[u + 1] = H(tailb)
            if self.stage.exists(): return 'PRESERVED_STAGE'
            require(l.one('select count(*) from issued')[0] == d, 'lost issued unit')
            if u > 0:
                require(l.one('select count(*) from issued i join units un on i.i=un.i and i.unit=un.h where i.i between 1 and ?', u)[0] == u, 'issued unit')
            if has_tail:
                pin = l.one('select unit from issued where i=?', u + 1)
                require(pin is not None and pin[0] == H(tailb), 'issued unit')
            free = os.statvfs(self.w)
            if free.f_bavail * free.f_frsize < 2 * MAX_SIDE + (BUDGET + 2) * LIMIT or free.f_favail < BUDGET + 16:
                return 'RESOURCE_LIMIT'
            complete = self._obs_complete()
            status = ('PENDING_CONFIRM' if d > u else 'OBSERVATION_INCOMPLETE' if not complete
                      else 'BUDGET_END' if u == BUDGET else 'READY')
            driver_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            require(driver_rss <= ACTIVE_MEM_BOUND_KIB, 'driver memory bound')
            require(self.worker_rss <= ACTIVE_MEM_BOUND_KIB, 'worker memory bound')
            if go:
                require(status == 'READY', 'stopped ' + status)
                require(not (l.o / name(u + 1)).exists(), 'orphan observation')
                require(self.proc is not None and self.proc.poll() is None, 'worker alive')
                require(self.worker_head == {'index': u, 'digest': self.snap_digest, 'state': self.snap_after}, 'worker head')
                self.stage.mkdir(); sync(self.w)
                try:
                    self._sample_temp('pre_advance')
                    i = u + 1
                    res = self.send_worker({'cmd': 'advance', 'u': u, 'unitPath': str(self.stage / name(i))}, 'advance', rows=0)
                    token = res.get('token')
                    require(token is not None, 'advance token')
                    require(token.get('index') == i and token.get('file') == f'{self.run}-{i}.gz', 'advance token')
                    self._sample_temp('post_advance')
                    src = self.active / token['file']
                    require(src.is_file() and not src.is_symlink(), 'active side')
                    os.replace(src, self.stage / token['file'])
                    self._sample_temp('post_move')
                    b = (self.stage / name(i)).read_bytes()
                    require(len(b) <= LIMIT, 'range')
                    require(H(b) == token['unit'], 'publish unit')
                    x = json.loads(b)
                    require(x['index'] == i and x['prev'] == self.snap_digest and x['before'] == self.snap_after, 'publish chain')
                    with gzip.open(self.stage / token['file'], 'rb') as f:
                        raw = f.read(MAX_SIDE + 1)
                    require(len(raw) <= MAX_SIDE and H(raw) == token['sha256'], 'publish observation')
                    l.sql('insert into issued values(?,?,?)', (i, H(b), H(raw)))
                    put(l.o / name(i), raw)
                    self.authenticate(b)
                    put(l.s / name(i), b)
                    self._sample_temp('post_publish')
                    exp_head = {'index': i, 'digest': H(b), 'state': x['after']}
                    self.timing = (res.get('ns', 0), res.get('rss', 0))
                    require(res.get('head') == exp_head, 'head')
                    self.worker_head = res['head']
                    l.checked[i] = H(b)
                    self._add('normal_advances')
                    status = 'PENDING_CONFIRM'
                except Exception:
                    self.stop_worker()
                    raise
                shutil.rmtree(self.stage); sync(self.w)
                self._sample_temp('post_cleanup')
            return status
        finally:
            self._add('inspect_ns', now() - t0)

    # ---- published tail recovery ----
    def recover_published_tail(self):
        l = self.l; t = l.state(); u = t['u']; i = u + 1
        require(not t['locked'] and 0 <= t['a'] <= u < BUDGET, 'watermarks or lock')
        require(i - t['a'] <= WIDTH, 'active segment window')
        self.root_bytes()
        require(self.verified, 'not verified')
        require(self.snap_u == u and self.snap_a == t['a'], 'snapshot')
        require(l.state() == t, 'authority changed')
        require(self.stage.is_dir() and not self.stage.is_symlink(), 'stage type')
        unit = name(i); side = f'{self.run}-{i}.gz'
        kept = self.w / f'recovered-stage-{i:012d}'
        require(not os.path.lexists(kept), 'retained stage exists')
        require({p.name for p in self.stage.iterdir()} == {unit, side}, 'stage inventory')
        p, q = self.stage / unit, self.stage / side
        tail, obs = l.s / unit, l.o / unit
        require(all(x.is_file() and not x.is_symlink() for x in (p, q, tail, obs)), 'incomplete publication')
        require({x.name for x in l.s.glob('*.unit')} <= {name(j) for j in range(1, i + 1)}, 'spool gap')
        require(len(self.snap_units) == u, 'prefix count')
        b = tail.read_bytes(); raw = obs.read_bytes()
        self._add('tail_recovery_reads')
        self._add('tail_recovery_bytes', len(b) + len(raw))
        require(len(b) <= LIMIT and len(raw) <= MAX_SIDE, 'size')
        require(p.read_bytes() == b, 'stage unit mismatch')
        with gzip.open(q, 'rb') as f:
            require(f.read(MAX_SIDE + 1) == raw, 'stage observation mismatch')
        x = json.loads(b)
        require(x['index'] == i and x['prev'] == self.snap_digest and x['before'] == self.snap_after, 'tail chain')
        require(l.one('select count(*) from issued')[0] == i, 'issued count')
        if u > 0:
            require(l.one('select count(*) from issued i join units un on i.i=un.i and i.unit=un.h where i.i between 1 and ?', u)[0] == u, 'issued unit')
        for j in range(1, u + 1):
            pin = l.one('select unit from issued where i=?', j)
            require(pin is not None and pin[0] == self.snap_units[j], 'issued unit')
        require(l.one('select unit,side from issued where i=?', i) == (H(b), H(raw)), 'issued observation')
        require(self._obs_complete(), 'missing prior observation')
        free = os.statvfs(self.w)
        require(free.f_bavail * free.f_frsize >= 2 * MAX_SIDE + (BUDGET + 2) * LIMIT and free.f_favail >= BUDGET + 16, 'resource')
        exp_head = {'index': i, 'digest': H(b), 'state': x['after']}
        require(self.worker_head == exp_head, 'tail head')
        tv = self.tail_verified
        if tv and tv.get('i') == i and tv.get('unit') == H(b) and tv.get('side') == H(raw) and tv.get('state') == x['after']:
            self._add('tail_replay_reused')
        else:
            require(self.authenticate(b) == raw, 'observation authentication')
            self.tail_verified = dict(i=i, unit=H(b), side=H(raw), state=x['after'])
        require(l.state() == t, 'authority changed')
        os.rename(self.stage, kept); sync(self.w)
        self._add('tail_recoveries')
        return kept

    def act(self, op, i=0, cut=None):
        if op in ('packSegment', 'confirmArchive') and i > 0:
            require(i - self.l.state()['a'] <= WIDTH, 'segment limit')
        if op == 'recover' and i == 0 and self.stage.exists() and not self.l.state()['locked']:
            t = self.l.state(); u = t['u']
            if self.stage.is_dir() and not self.stage.is_symlink():
                names = {p.name for p in self.stage.iterdir()}
                if (names == {name(u + 1), f'{self.run}-{u + 1}.gz'}
                        and (self.l.s / name(u + 1)).is_file()
                        and (self.l.o / name(u + 1)).is_file()
                        and self.l.one('select count(*) from issued')[0] == u + 1):
                    self._ensure_verified()
                    self.recover_published_tail()
        return super().act(op, i, cut)

    # ---- boundary accounting (real 17/34/51/68 points) ----
    def _record_boundary(self, source):
        l = self.l; t = l.state(); u = t['u']
        require(self.verified and u == t['a'] and u in BOUNDARY_POINTS, 'boundary state')
        require(self.snap_u == u and self.snap_a == t['a'] and len(self.snap_units) == u, 'boundary snapshot')
        require(self.snap_digest == t['unit'], 'boundary unit')
        require(self.snap_after == l.unit(u)[2], 'boundary state')
        require(len(self.obs_sealed) == u and len(self.snap_obs) == u, 'boundary obs')
        require(len(self.sealed_archives) <= max(1, u // WIDTH), 'boundary archives')
        require(self.worker_head == {'index': u, 'digest': self.snap_digest, 'state': self.snap_after}, 'boundary worker head')
        require(self.snap_row is not None and len(self.snap_row) <= LIMIT, 'boundary checkpoint')
        stage_files, stage_bytes, active_files, active_bytes = self._temp_inventory()
        require(len(stage_files) <= 2 and len(active_files) <= 1, 'boundary temp files')
        require(stage_bytes <= STAGE_BOUND and active_bytes <= SIDE_GZ_BOUND, 'boundary temp bound')
        spool = sorted(l.s.glob('*.unit'))
        spool_bytes = sum(p.stat().st_size for p in spool)
        require(len(spool) <= ACTIVE_SPOOL_FILES and spool_bytes <= ACTIVE_SPOOL_BYTES, 'boundary spool bound')
        archive_rows = l.sql('select i,m,h from archives where i>0 order by i').fetchall()
        require(len(archive_rows) == u // WIDTH, 'boundary archive count')
        archive_raw_bytes = 0
        archive_compressed_bytes = 0
        for ai, mb, stored_h in archive_rows:
            require(H(mb) == stored_h, 'boundary archive manifest')
            m = json.loads(mb)
            require(m['last'] - m['first'] + 1 <= WIDTH, 'boundary segment limit')
            archive_raw_bytes += m['bytes']
            archive_compressed_bytes += paths(l.a, m)[0].stat().st_size
        db_bytes = (self.home / 'ledger.db').stat().st_size
        obs_files = sorted(l.o.glob('*.unit'))
        obs_bytes = sum(p.stat().st_size for p in obs_files)
        retained_files = 0; retained_bytes = 0
        for p in sorted(self.w.iterdir()):
            if p.is_dir() and p.name.startswith('recovered-stage-'):
                for q in p.rglob('*'):
                    if q.is_file():
                        retained_files += 1; retained_bytes += q.stat().st_size
        sealed = self.seals.counts()
        require(sealed['files'] == len(self.obs_sealed) + 2 * len(self.sealed_archives), 'boundary seal count')
        snap_index = len(J(dict(units=self.snap_units, obs=self.snap_obs, archives=self.sealed_archives)))
        driver_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        require(driver_rss <= ACTIVE_MEM_BOUND_KIB, 'driver memory bound')
        require(self.worker_rss <= ACTIVE_MEM_BOUND_KIB, 'worker memory bound')
        require(PEAKS.get('worker_batch_rows', 0) <= STREAM_BATCH, 'worker batch bound')
        require(self._obs_complete(), 'boundary observation completeness')
        obs_rows = l.sql('select i,unit,h from obs where i<=? order by i', (u,)).fetchall()
        require(len(obs_rows) == u and all(r == (i, self.snap_units[i], self.snap_obs[i]) for i, r in enumerate(obs_rows, 1)), 'boundary observation rows')
        entry = dict(source=source, iid=self.iid, boundary=u, u=u, a=t['a'], v=t['v'],
            spool_files=len(spool), spool_bytes=spool_bytes,
            stage_files=len(stage_files), stage_bytes=stage_bytes,
            active_files=len(active_files), active_bytes=active_bytes,
            archive_segments=len(archive_rows), archive_raw_bytes=archive_raw_bytes,
            archive_compressed_bytes=archive_compressed_bytes, db_bytes=db_bytes,
            observation_files=len(obs_files), observation_bytes=obs_bytes,
            retained_fault_original_files=retained_files, retained_fault_original_bytes=retained_bytes,
            sealed_files=sealed['files'], sealed_bytes=sealed['bytes'],
            checkpoint_row_bytes=len(self.snap_row), snapshot_index_bytes=snap_index,
            snapshot_units=len(self.snap_units), snapshot_observations=len(self.snap_obs),
            sealed_metadata_index_bytes=len(J([len(self.seals.files), self.seals.breaks, self.seals.checks,
                sorted(self.seals.files.keys())])),
            worker_checkpoint_bytes=self.worker_cache.get('checkpointBytes', 0),
            worker_tail_bytes=self.worker_cache.get('tailBytes', 0),
            driver_rss_kib=driver_rss, worker_rss_kib=self.worker_rss,
            peaks=dict(PEAKS),
            bounds=dict(STREAM_BATCH=STREAM_BATCH, SIDE_GZ_BOUND=SIDE_GZ_BOUND,
                        STAGE_BOUND=STAGE_BOUND, ACTIVE_SPOOL_FILES=ACTIVE_SPOOL_FILES,
                        ACTIVE_SPOOL_BYTES=ACTIVE_SPOOL_BYTES, ACTIVE_MEM_BOUND_KIB=ACTIVE_MEM_BOUND_KIB))
        BOUNDARIES.append(entry)
        self._add('boundary_records')
        return entry
