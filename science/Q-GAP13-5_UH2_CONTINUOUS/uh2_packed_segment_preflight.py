#!/usr/bin/env python3
"""Zero-native packed-segment archive preflight for UH2.

Improves the prior per-event/per-checkpoint file preflight by packing each
segment's events and checkpoints into two canonical JSON-lines gzip streams
with immutable per-segment manifests and a late-bounded INDEX. Uses only
existing real JCC1b 10 events/11 checkpoints and the archived origin root.
No machine transition is called."""
from pathlib import Path
import gzip, hashlib, json, os, shutil, sys, tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = ROOT / 'artifacts/U1_R_UNIFIED/unified_history_v2'
RAW = P / 'jcc1b_native10_run'
ORIGIN = P / 'uh2_origin200_root.json.gz'
PREV_RESULT = HERE / 'uh2_segmented_archive_preflight_result.json'
LOCKS = {
    HERE / 'uh2_lifecycle_observer.py': '4c5647f68bdf06acdac658c46fe32d6e919dd43b255083dd9c607b58bd506f9e',
    HERE / 'uh2_lifecycle_observer_validation_result.json': '8384974dbfe647d28e5df1a746ba9a48fa83325039be8f1ae38f491b48d0d4b6',
    ORIGIN: 'fecfe43a156bd41a37630eea64c791fb15fcaf2c9a334ff90fb0e7f60a179a5f',
    PREV_RESULT: 'c14cd64cecad598ac4e9b65fcf76f52f3be5eaa2455345a040583151291b91d4',
}
def sha(b): return hashlib.sha256(b).hexdigest()
def canon(x): return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
def read(p): return json.loads(p.read_bytes())
for p, h in LOCKS.items(): assert sha(p.read_bytes()) == h, p
for path, h in read(HERE / 'jcc1b_native_acceptance_prereg_v2.json')['locked_files'].items():
    assert sha((ROOT / path).read_bytes()) == h, path
for r in read(HERE / 'jcc1b_native10_raw_readback_result.json')['files']:
    assert sha((RAW / r['filename']).read_bytes()) == r['sha256'], r['filename']

sys.path.insert(0, str(ROOT / 'bases/U1-R/src'))
from u1r import unified_history_v2 as uh

forbidden = []
def guard(frame, event, arg):
    if event != 'call' or '/u1r/' not in frame.f_code.co_filename.replace('\\', '/'):
        return
    n = frame.f_code.co_name
    if n.startswith(('step', 'advance', 'evolve', '_evolve', 'prepare')) or n in ('_successor', 'physical', '_physical'):
        forbidden.append(n); raise RuntimeError('native forbidden: ' + n)
sys.setprofile(guard)
try:
    raw_events = [gzip.decompress((RAW / f'event_{i:02}.json.gz').read_bytes()) for i in range(1, 11)]
    raw_cps = [gzip.decompress((RAW / f'boundary_{i:02}.json.gz').read_bytes()) for i in range(11)]
    events = [json.loads(b) for b in raw_events]
    root_cp = gzip.decompress(ORIGIN.read_bytes())
    rw = uh.restore_uh2(root_cp); assert rw.checkpoint() == root_cp
    def gz(b): return gzip.compress(b, compresslevel=9, mtime=0)
    def write_atomic(path, data):
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + '.tmp')
        with open(tmp, 'wb') as f:
            f.write(data); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, path)
    def segs(seg_ticks=4):
        return [(k, k*seg_ticks, min((k+1)*seg_ticks, 10)) for k in range((10 + seg_ticks - 1)//seg_ticks)]
    def write_packed(dest, stop_segments=None):
        dest = Path(dest); dest.mkdir(parents=True, exist_ok=True)
        claim = dest / 'CLAIM.json'; fd = os.open(claim, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        try:
            os.write(fd, canon(dict(schema='uh2-packed-claim/v1', root_checkpoint_sha256=sha(root_cp))) + b'\n'); os.fsync(fd)
        finally: os.close(fd)
        write_atomic(dest / 'root_checkpoint.json.gz', gz(root_cp))
        seg_list = segs()
        for k, start, end in seg_list:
            if stop_segments is not None and k >= stop_segments: break
            ev_lines = [canon(events[t]) + b'\n' for t in range(start, end)]
            cp_lines = [raw_cps[t+1] + b'\n' for t in range(start, end)]
            ev_pack = b''.join(ev_lines); cp_pack = b''.join(cp_lines)
            ev_gz = gz(ev_pack); cp_gz = gz(cp_pack)
            write_atomic(dest / f'seg_{k:04d}_events.jsonl.gz', ev_gz)
            write_atomic(dest / f'seg_{k:04d}_checkpoints.jsonl.gz', cp_gz)
            sm = dict(schema='uh2-packed-segment/v1', index=k, start_tick=start, end_tick=end,
                      event_count=end-start, checkpoint_count=end-start,
                      events_stream_sha256=sha(ev_gz), events_payload_sha256=sha(ev_pack),
                      events_payload_bytes=len(ev_pack), events_gzip_bytes=len(ev_gz),
                      checkpoints_stream_sha256=sha(cp_gz), checkpoints_payload_sha256=sha(cp_pack),
                      checkpoints_payload_bytes=len(cp_pack), checkpoints_gzip_bytes=len(cp_gz),
                      event_line_sha256=[sha(x[:-1]) for x in ev_lines],
                      checkpoint_line_sha256=[sha(x[:-1]) for x in cp_lines],
                      after_checkpoint_sha256=sha(raw_cps[end]),
                      before_checkpoint_sha256=sha(root_cp) if k == 0 else sha(raw_cps[start]))
            smb = canon(sm); write_atomic(dest / f'seg_{k:04d}.json', smb)
        if stop_segments is not None and stop_segments < len(seg_list):
            return None
        index = dict(schema='uh2-packed-index/v1', root_checkpoint_sha256=sha(root_cp), segment_ticks=4,
                     total_events=10, total_checkpoints=11, segment_count=len(seg_list),
                     segments=[dict(index=k, start_tick=st, end_tick=en,
                                    manifest_sha256=sha((dest / f'seg_{k:04d}.json').read_bytes()))
                               for k, st, en in seg_list])
        idxb = canon(index); write_atomic(dest / 'INDEX.json', idxb)
        return index, sha(idxb), len(idxb)
    def verify(dest, index):
        dest = Path(dest)
        assert sha((dest / 'INDEX.json').read_bytes()) == sha(canon(index))
        assert gzip.decompress((dest / 'root_checkpoint.json.gz').read_bytes()) == root_cp
        prev = sha(root_cp); verified_events = 0
        for e in index['segments']:
            k = e['index']; smb = (dest / f'seg_{k:04d}.json').read_bytes(); assert sha(smb) == e['manifest_sha256']
            sm = json.loads(smb)
            assert sm['before_checkpoint_sha256'] == prev
            ev_gz = (dest / f'seg_{k:04d}_events.jsonl.gz').read_bytes(); assert sha(ev_gz) == sm['events_stream_sha256']
            cp_gz = (dest / f'seg_{k:04d}_checkpoints.jsonl.gz').read_bytes(); assert sha(cp_gz) == sm['checkpoints_stream_sha256']
            ev_pack = gzip.decompress(ev_gz); cp_pack = gzip.decompress(cp_gz)
            assert sha(ev_pack) == sm['events_payload_sha256'] and sha(cp_pack) == sm['checkpoints_payload_sha256']
            ev_lines = ev_pack.split(b'\n'); cp_lines = cp_pack.split(b'\n')
            assert ev_lines[-1] == b'' and cp_lines[-1] == b''
            ev_lines = ev_lines[:-1]; cp_lines = cp_lines[:-1]
            assert len(ev_lines) == sm['event_count'] == len(sm['event_line_sha256'])
            assert len(cp_lines) == sm['checkpoint_count'] == len(sm['checkpoint_line_sha256'])
            for j, line in enumerate(ev_lines):
                assert sha(line) == sm['event_line_sha256'][j]
                obj = json.loads(line); assert obj['tick'] == sm['start_tick'] + j
                uh.restore_uh2(canon(dict(image=obj['image'], sha256=obj['after'])))  # event image authenticated
                verified_events += 1
            for j, line in enumerate(cp_lines):
                assert sha(line) == sm['checkpoint_line_sha256'][j]
                w = uh.restore_uh2(line); assert w.checkpoint() == line
            assert sha(cp_lines[-1]) == sm['after_checkpoint_sha256']
            prev = sm['after_checkpoint_sha256']
        assert verified_events == 10 and prev == sha(raw_cps[10])
        return dict(verified_events=verified_events, verified_checkpoints=10, segments=len(index['segments']),
                    end_checkpoint_sha256=prev)
    def resume(dest):
        dest = Path(dest); assert (dest / 'CLAIM.json').exists()
        seg_list = segs()
        existing = []
        for k, st, en in seg_list:
            paths = [dest / f'seg_{k:04d}.json', dest / f'seg_{k:04d}_events.jsonl.gz', dest / f'seg_{k:04d}_checkpoints.jsonl.gz']
            if all(p.exists() for p in paths):
                sm = read(paths[0])
                assert sm['start_tick'] == st and sm['end_tick'] == en
                assert sha(paths[1].read_bytes()) == sm['events_stream_sha256']
                assert sha(paths[2].read_bytes()) == sm['checkpoints_stream_sha256']
                existing.append(k)
            else:
                break
        # Complete from first missing segment using original data; idempotent.
        start_k = len(existing)
        for k, st, en in seg_list[start_k:]:
            ev_lines = [canon(events[t]) + b'\n' for t in range(st, en)]
            cp_lines = [raw_cps[t+1] + b'\n' for t in range(st, en)]
            ev_pack = b''.join(ev_lines); cp_pack = b''.join(cp_lines)
            ev_gz = gz(ev_pack); cp_gz = gz(cp_pack)
            write_atomic(dest / f'seg_{k:04d}_events.jsonl.gz', ev_gz)
            write_atomic(dest / f'seg_{k:04d}_checkpoints.jsonl.gz', cp_gz)
            sm = dict(schema='uh2-packed-segment/v1', index=k, start_tick=st, end_tick=en,
                      event_count=en-st, checkpoint_count=en-st,
                      events_stream_sha256=sha(ev_gz), events_payload_sha256=sha(ev_pack),
                      events_payload_bytes=len(ev_pack), events_gzip_bytes=len(ev_gz),
                      checkpoints_stream_sha256=sha(cp_gz), checkpoints_payload_sha256=sha(cp_pack),
                      checkpoints_payload_bytes=len(cp_pack), checkpoints_gzip_bytes=len(cp_gz),
                      event_line_sha256=[sha(x[:-1]) for x in ev_lines],
                      checkpoint_line_sha256=[sha(x[:-1]) for x in cp_lines],
                      after_checkpoint_sha256=sha(raw_cps[en]),
                      before_checkpoint_sha256=sha(root_cp) if k == 0 else sha(raw_cps[st]))
            write_atomic(dest / f'seg_{k:04d}.json', canon(sm))
        index = dict(schema='uh2-packed-index/v1', root_checkpoint_sha256=sha(root_cp), segment_ticks=4,
                     total_events=10, total_checkpoints=11, segment_count=len(seg_list),
                     segments=[dict(index=k, start_tick=st, end_tick=en,
                                    manifest_sha256=sha((dest / f'seg_{k:04d}.json').read_bytes()))
                               for k, st, en in seg_list])
        idxb = canon(index); write_atomic(dest / 'INDEX.json', idxb)
        return index, sha(idxb), len(idxb)
    negatives = []
    with tempfile.TemporaryDirectory(prefix='uh2_packed_preflight_') as td:
        base = Path(td)
        good, idx_sha, idx_bytes = write_packed(base / 'good')
        vgood = verify(base / 'good', good)
        try:
            os.open(base / 'good' / 'CLAIM.json', os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            raise AssertionError('claim conflict passed')
        except FileExistsError as ex: negatives.append(dict(test='second_one_shot_claim', rejected=type(ex).__name__))
        tamper = base / 'tamper'; shutil.copytree(base / 'good', tamper)
        p = tamper / 'seg_0001_events.jsonl.gz'
        lines = gzip.decompress(p.read_bytes()).splitlines(keepends=True)
        ev = json.loads(lines[1]); ev['cost'] += 1; lines[1] = canon(ev) + b'\n'
        write_atomic(p, gz(b''.join(lines)))
        try: verify(tamper, good); raise AssertionError('tampered packed accepted')
        except AssertionError: negatives.append(dict(test='tampered_segment_stream_hash', rejected='AssertionError'))
        miss = base / 'miss'; shutil.copytree(base / 'good', miss)
        (miss / 'seg_0002_checkpoints.jsonl.gz').unlink()
        try: verify(miss, good); raise AssertionError('missing packed accepted')
        except FileNotFoundError as ex: negatives.append(dict(test='missing_segment_stream', rejected=type(ex).__name__))
        crash = base / 'crash'; assert write_packed(crash, stop_segments=2) is None
        assert not (crash / 'INDEX.json').exists()
        try: verify(crash, good); raise AssertionError('incomplete packed accepted')
        except FileNotFoundError: negatives.append(dict(test='incomplete_packed_no_index', rejected='FileNotFoundError'))
        ridx, ridx_sha, ridx_bytes = resume(crash)
        assert ridx_sha == idx_sha and verify(crash, ridx) == vgood
        # Measure packed vs per-file gzip byte reduction on actual 10-event archive.
        prev = read(PREV_RESULT)
        packed_raw = sum(sm['events_payload_bytes'] + sm['checkpoints_payload_bytes']
                         for k in range(len(good['segments']))
                         for sm in [read(base / 'good' / f'seg_{k:04d}.json')])
        packed_gz = sum(sm['events_gzip_bytes'] + sm['checkpoints_gzip_bytes']
                        for k in range(len(good['segments']))
                        for sm in [read(base / 'good' / f'seg_{k:04d}.json')])
        # Full-run structural planning (counts only; no full archive constructed).
        N = len(rw.base.tape)
        tape_len = len(canon(rw.base.tape))
        plans = []
        for st in (4, 64, 256, 1024):
            nseg = (N + st - 1) // st
            plans.append(dict(segment_ticks=st, segments=nseg,
                              files=1 + 1 + 3*nseg,
                              per_event_manifest_entries=N,
                              raw_duplicate_tape_lower_bound=2*N*tape_len))
        resource = dict(root_tape_tokens=N, root_tape_canonical_bytes=tape_len,
                        raw_duplicate_tape_lower_bound=2*N*tape_len,
                        old_per_file_prototype_files=1 + 2*10 + 3,  # 10 events + 11 checkpoints + 3 segments
                        packed_short_files=1 + 1 + 3*len(good['segments']),
                        full_run_file_plans=plans,
                        status='short-real-file-count/compression evidence only; no full tape run, no execution budget')
    result = dict(
        schema='Q-GAP13-5-UH2-packed-segment-preflight/v1',
        scope='host-side zero-native packed JSONL-gzip segment preflight on only existing real 10 JCC1b events/checkpoints; no machine transition',
        locks={str(k.relative_to(ROOT)): sha(k.read_bytes()) for k in LOCKS},
        real_short=dict(events=10, checkpoints=11, segments=3,
                        index_sha256=idx_sha, index_bytes=idx_bytes, verify=vgood,
                        events_payload_bytes=packed_raw, events_gzip_bytes=packed_gz,
                        previous_per_file_gzip_bytes=prev['real_archive']['events_gzip_bytes'],
                        compressed_bytes_saved=prev['real_archive']['events_gzip_bytes'] - packed_gz),
        negatives=negatives,
        resume=dict(index_sha256=ridx_sha, verify_matches=True, incomplete_rejected=True),
        resource_preflight=resource,
        native_calls=len(forbidden),
        limits=dict(host_engineering_only=True, no_native=True, no_full_68488_archive=True,
                    no_actual_long_run_budget=True, no_natural_claim=True),
    )
finally:
    sys.setprofile(None)
assert not forbidden
(HERE / 'uh2_packed_segment_preflight_result.json').write_bytes(canon(result) + b'\n')
print('index', idx_sha, 'verify', vgood, 'saved', result['real_short']['compressed_bytes_saved'])
print('negatives', negatives)
print('plans', plans)
