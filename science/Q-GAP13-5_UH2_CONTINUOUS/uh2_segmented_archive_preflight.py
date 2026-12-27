#!/usr/bin/env python3
"""Zero-native segmented archive / resume / one-shot preflight for UH2.

Uses only already archived actual JCC1b events/checkpoints and the archived
zero-patch origin root. It does not run any machine transition; all negative
controls and storage sizing are host-side engineering facts, not natural run
evidence or an execution budget authorization.
"""
from pathlib import Path
import collections, gzip, hashlib, json, os, shutil, sys, tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = ROOT / 'artifacts/U1_R_UNIFIED/unified_history_v2'
RAW = P / 'jcc1b_native10_run'
ORIGIN_ROOT = P / 'uh2_origin200_root.json.gz'
LOCKS = {
    HERE / 'uh2_lifecycle_observer.py': '4c5647f68bdf06acdac658c46fe32d6e919dd43b255083dd9c607b58bd506f9e',
    HERE / 'uh2_lifecycle_observer_validation_result.json': '8384974dbfe647d28e5df1a746ba9a48fa83325039be8f1ae38f491b48d0d4b6',
    ORIGIN_ROOT: 'fecfe43a156bd41a37630eea64c791fb15fcaf2c9a334ff90fb0e7f60a179a5f',
    P / 'jcc1b_native_acceptance_prereg_v2.json': None,
}

def sha(b): return hashlib.sha256(b).hexdigest()
def canon(x): return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
def read(p): return json.loads(p.read_bytes())

for p, h in LOCKS.items():
    if h is not None:
        assert sha(p.read_bytes()) == h, p
for path, h in read(HERE / 'jcc1b_native_acceptance_prereg_v2.json')['locked_files'].items():
    assert sha((ROOT / path).read_bytes()) == h, path
for r in read(HERE / 'jcc1b_native10_raw_readback_result.json')['files']:
    assert sha((RAW / r['filename']).read_bytes()) == r['sha256'], r['filename']

sys.path.insert(0, str(ROOT / 'bases/U1-R/src'))
from u1r import unified_history_v2 as uh, state as st

forbidden = []
def guard(frame, event, arg):
    if event != 'call' or '/u1r/' not in frame.f_code.co_filename.replace('\\', '/'):
        return
    n = frame.f_code.co_name
    if n.startswith(('step', 'advance', 'evolve', '_evolve', 'prepare')) or n in ('_successor', 'physical', '_physical'):
        forbidden.append(n)
        raise RuntimeError('native transition forbidden in preflight: ' + n)
sys.setprofile(guard)
try:
    # Load actual archived raw evidence; canonicalize payloads, preserve digest chain.
    events_raw = [gzip.decompress((RAW / f'event_{i:02}.json.gz').read_bytes()) for i in range(1, 11)]
    checkpoints_raw = [gzip.decompress((RAW / f'boundary_{i:02}.json.gz').read_bytes()) for i in range(11)]
    events = [json.loads(b) for b in events_raw]
    root_cp_raw = gzip.decompress(ORIGIN_ROOT.read_bytes())
    root_world = uh.restore_uh2(root_cp_raw)
    assert root_world.checkpoint() == root_cp_raw
    assert len(events) == 10 and len(checkpoints_raw) == 11

    def gz(payload):
        return gzip.compress(payload, compresslevel=9, mtime=0)

    def write_atomic(path, data):
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + '.tmp')
        with open(tmp, 'wb') as f:
            f.write(data); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, path)

    def verify_payload_file(path, expected_sha=None, expected_kind=None, expected_tick=None):
        raw = gzip.decompress(path.read_bytes())
        assert gzip.decompress(gz(raw)) == raw
        if expected_sha is not None:
            assert sha(raw) == expected_sha
        if expected_kind == 'event':
            ev = json.loads(raw)
            assert ev['tick'] == expected_tick
        elif expected_kind == 'checkpoint':
            w = uh.restore_uh2(raw)
            assert w.checkpoint() == raw
        return raw

    def archive_paths(base, seg_count=3, seg_ticks=4):
        segs = []
        for seg in range(seg_count):
            start = seg * seg_ticks
            end = min(start + seg_ticks, 10)
            segs.append((seg, start, end))
        return segs

    def write_archive(dest, stop_after_segments=None):
        dest = Path(dest); dest.mkdir(parents=True, exist_ok=True)
        claim = dest / 'CLAIM.json'
        fd = os.open(claim, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        try:
            claim_obj = dict(schema='uh2-archive-claim/v1', root_checkpoint_sha256=sha(root_cp_raw),
                             source='existing JCC1b actual events; zero native preflight')
            os.write(fd, canon(claim_obj) + b'\n'); os.fsync(fd)
        finally:
            os.close(fd)
        # boundary0 is the root checkpoint; later checkpoints are segment-local.
        write_atomic(dest / 'checkpoints' / 'boundary_000000.json.gz', gz(root_cp_raw))
        entries = []; raw_total = 0; gz_total = 0
        for seg, start, end in archive_paths(dest):
            if stop_after_segments is not None and seg >= stop_after_segments:
                break
            efiles = []; cfiles = []
            for t in range(start, end):
                eb = canon(events[t]); ep = dest / 'events' / f'event_{t:06d}.json.gz'
                eb_gz = gz(eb); write_atomic(ep, eb_gz)
                raw_total += len(eb); gz_total += len(eb_gz)
                efiles.append(dict(tick=t, file=str(ep.relative_to(dest)), raw_bytes=len(eb),
                                   gzip_bytes=len(eb_gz), sha256=sha(eb)))
                cb = checkpoints_raw[t + 1]; cp = dest / 'checkpoints' / f'boundary_{t+1:06d}.json.gz'
                cb_gz = gz(cb); write_atomic(cp, cb_gz)
                raw_total += len(cb); gz_total += len(cb_gz)
                cfiles.append(dict(tick=t+1, file=str(cp.relative_to(dest)), raw_bytes=len(cb),
                                   gzip_bytes=len(cb_gz), sha256=sha(cb)))
            entries.append(dict(index=seg, start_tick=start, end_tick=end,
                                before_checkpoint=sha(root_cp_raw) if seg == 0 else entries[-1]['after_checkpoint'],
                                after_checkpoint=cfiles[-1]['sha256'] if cfiles else sha(root_cp_raw),
                                events=efiles, checkpoints=cfiles))
        if stop_after_segments is not None and stop_after_segments < len(archive_paths(dest)):
            return None  # simulated crash before commit manifest
        manifest = dict(schema='uh2-segmented-archive/v1', root_checkpoint_sha256=sha(root_cp_raw),
                        segment_ticks=4, total_events=10, total_checkpoints=11,
                        events_raw_bytes=raw_total, events_gzip_bytes=gz_total,
                        segments=entries)
        mb = canon(manifest)
        write_atomic(dest / 'MANIFEST.json', mb)
        return manifest, sha(mb)

    def verify_archive(dest, manifest):
        dest = Path(dest)
        assert sha((dest / 'MANIFEST.json').read_bytes()) == sha(canon(manifest))
        prev_cp = manifest['root_checkpoint_sha256']
        tick = 0
        for seg in manifest['segments']:
            assert seg['before_checkpoint'] == prev_cp
            assert seg['start_tick'] == tick
            for e in seg['events']:
                raw = verify_payload_file(dest / e['file'], e['sha256'], 'event', e['tick'])
                assert len(raw) == e['raw_bytes'] and sha(raw) == e['sha256']
                assert e['tick'] == tick
                tick += 1
            for idx, c in enumerate(seg['checkpoints']):
                raw = verify_payload_file(dest / c['file'], c['sha256'], 'checkpoint', c['tick'])
                assert sha(raw) == c['sha256']
                assert c['tick'] == seg['start_tick'] + 1 + idx
            prev_cp = seg['after_checkpoint']
            assert sha(gzip.decompress((dest / seg['checkpoints'][-1]['file']).read_bytes())) == prev_cp
            assert gzip.decompress((dest / seg['checkpoints'][-1]['file']).read_bytes()) == checkpoints_raw[seg['end_tick']]
        assert tick == 10
        assert gzip.decompress((dest / 'checkpoints' / 'boundary_000000.json.gz').read_bytes()) == root_cp_raw
        return dict(verified_events=tick, verified_checkpoints=11, segments=len(manifest['segments']),
                    end_checkpoint_sha256=prev_cp)

    def resume_archive(dest):
        dest = Path(dest)
        assert (dest / 'CLAIM.json').exists()
        segs = archive_paths(dest)
        prior_entries = []
        for seg, start, end in segs:
            # Validate any already-written segment files against canonical source.
            ok = True
            for t in range(start, end):
                ep = dest / 'events' / f'event_{t:06d}.json.gz'
                cp = dest / 'checkpoints' / f'boundary_{t+1:06d}.json.gz'
                if not (ep.exists() and cp.exists()):
                    ok = False; break
                if gzip.decompress(ep.read_bytes()) != canon(events[t]) or gzip.decompress(cp.read_bytes()) != checkpoints_raw[t+1]:
                    ok = False; break
            if not ok:
                break
            cfiles = [dict(tick=t+1, file=f'checkpoints/boundary_{t+1:06d}.json.gz',
                           raw_bytes=len(checkpoints_raw[t+1]), gzip_bytes=len(gz(checkpoints_raw[t+1])),
                           sha256=sha(checkpoints_raw[t+1])) for t in range(start, end)]
            efiles = [dict(tick=t, file=f'events/event_{t:06d}.json.gz', raw_bytes=len(canon(events[t])),
                           gzip_bytes=len(gz(canon(events[t]))), sha256=sha(canon(events[t]))) for t in range(start, end)]
            prior_entries.append(dict(index=seg, start_tick=start, end_tick=end,
                                      before_checkpoint=sha(root_cp_raw) if seg == 0 else prior_entries[-1]['after_checkpoint'],
                                      after_checkpoint=cfiles[-1]['sha256'], events=efiles, checkpoints=cfiles))
        # Rewrite/complete from first absent segment; deterministic and idempotent.
        start_seg = len(prior_entries)
        entries = prior_entries
        for seg, start, end in segs[start_seg:]:
            efiles = []; cfiles = []
            for t in range(start, end):
                eb = canon(events[t]); ep = dest / 'events' / f'event_{t:06d}.json.gz'; eb_gz = gz(eb); write_atomic(ep, eb_gz)
                efiles.append(dict(tick=t, file=str(ep.relative_to(dest)), raw_bytes=len(eb),
                                   gzip_bytes=len(eb_gz), sha256=sha(eb)))
                cb = checkpoints_raw[t+1]; cp = dest / 'checkpoints' / f'boundary_{t+1:06d}.json.gz'; cb_gz = gz(cb); write_atomic(cp, cb_gz)
                cfiles.append(dict(tick=t+1, file=str(cp.relative_to(dest)), raw_bytes=len(cb),
                                   gzip_bytes=len(cb_gz), sha256=sha(cb)))
            entries.append(dict(index=seg, start_tick=start, end_tick=end,
                                before_checkpoint=sha(root_cp_raw) if seg == 0 else entries[-1]['after_checkpoint'],
                                after_checkpoint=cfiles[-1]['sha256'], events=efiles, checkpoints=cfiles))
        raw_total = sum(x['raw_bytes'] for s in entries for x in s['events'] + s['checkpoints'])
        gz_total = sum(x['gzip_bytes'] for s in entries for x in s['events'] + s['checkpoints'])
        manifest = dict(schema='uh2-segmented-archive/v1', root_checkpoint_sha256=sha(root_cp_raw),
                        segment_ticks=4, total_events=10, total_checkpoints=11,
                        events_raw_bytes=raw_total, events_gzip_bytes=gz_total, segments=entries)
        write_atomic(dest / 'MANIFEST.json', canon(manifest))
        return manifest, sha(canon(manifest))

    negatives = []
    with tempfile.TemporaryDirectory(prefix='uh2_archive_preflight_') as td:
        base = Path(td)
        good, manifest_sha = write_archive(base / 'good')
        good_verify = verify_archive(base / 'good', good)
        assert good_verify['verified_events'] == 10
        # Claim conflict: second one-shot claim must fail.
        try:
            os.open(base / 'good' / 'CLAIM.json', os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            raise AssertionError('claim conflict accepted')
        except FileExistsError as ex:
            negatives.append(dict(test='second_one_shot_claim', rejected=type(ex).__name__))
        # Tamper one event payload; manifest verification must reject.
        tamper = base / 'tamper'; shutil.copytree(base / 'good', tamper)
        p = tamper / 'events' / 'event_000003.json.gz'
        ev = json.loads(gzip.decompress(p.read_bytes())); ev['cost'] += 1
        write_atomic(p, gz(canon(ev)))
        try:
            verify_archive(tamper, good); raise AssertionError('tampered event accepted')
        except AssertionError as ex:
            negatives.append(dict(test='tampered_event_hash', rejected='AssertionError'))
        # Missing segment event file must reject.
        miss = base / 'missing'; shutil.copytree(base / 'good', miss)
        (miss / 'events' / 'event_000000.json.gz').unlink()
        try:
            verify_archive(miss, good); raise AssertionError('missing event accepted')
        except FileNotFoundError as ex:
            negatives.append(dict(test='missing_event_file', rejected=type(ex).__name__))
        # Out-of-order event: replace event_000001 by event_000002 canonical payload.
        swap = base / 'swap'; shutil.copytree(base / 'good', swap)
        write_atomic(swap / 'events' / 'event_000001.json.gz', gz(canon(events[2])))
        try:
            verify_archive(swap, good); raise AssertionError('out-of-order event accepted')
        except AssertionError:
            negatives.append(dict(test='event_order_mismatch', rejected='AssertionError'))
        # Crash before manifest: incomplete transaction refused; resume completes exactly.
        crash = base / 'crash'
        assert write_archive(crash, stop_after_segments=2) is None
        assert not (crash / 'MANIFEST.json').exists()
        try:
            verify_archive(crash, good); raise AssertionError('incomplete transaction accepted')
        except FileNotFoundError:
            negatives.append(dict(test='incomplete_transaction_no_manifest', rejected='FileNotFoundError'))
        resumed, resume_sha = resume_archive(crash)
        assert sha(canon(resumed)) == manifest_sha
        resumed_verify = verify_archive(crash, resumed)
        assert resumed_verify == good_verify

        # Resource preflight: exact volume lower bound for root tape; no run budget claim.
        root_bytes = gzip.decompress(ORIGIN_ROOT.read_bytes())
        root_tape = tuple(uh.restore_uh2(root_bytes).base.tape)
        N = len(root_tape)
        tape_len = len(canon(root_tape))
        lower = 2 * N * tape_len
        disk = shutil.disk_usage(ROOT)
        reserve = 1 << 30
        free_bucket = (disk.free // (100 << 30)) * (100 << 30)
        total_bucket = (disk.total // (100 << 30)) * (100 << 30)
        resource = dict(
            root_tape_tokens=N, root_tape_canonical_bytes=tape_len,
            uncompressed_duplicated_tape_lower_bound_bytes=lower,
            workspace_free_bucket_100GiB_bytes=free_bucket,
            workspace_total_bucket_100GiB_bytes=total_bucket,
            min_host_reserve_bytes=reserve,
            free_above_min_reserve=(disk.free >= reserve),
            raw_lower_bound_fits_workspace_bucket=(free_bucket >= lower),
            status='NOT_A_FULL_RUN_BUDGET; compression ratio and actual per-event sizes unknown; preflight is short real archive only',
        )
    result = dict(
        schema='Q-GAP13-5-UH2-segmented-archive-preflight/v1',
        scope='host-side zero-native archive/resume/claim preflight on 10 existing real JCC1b events + 11 archived checkpoints + archived origin root; no new native transition or natural evidence',
        locks={str(k.relative_to(ROOT)): sha(k.read_bytes()) for k in LOCKS if k.exists()},
        real_archive=dict(events=10, checkpoints=11, segments=3, segment_ticks=4,
                          manifest_sha256=manifest_sha,
                          manifest_canonical_bytes=len(canon(good)),
                          events_raw_bytes=good['events_raw_bytes'], events_gzip_bytes=good['events_gzip_bytes'],
                          verify=good_verify),
        resume=dict(manifest_sha256=resume_sha, verify=resumed_verify, matched_good=True,
                    incomplete_transaction_rejected=True),
        negatives=negatives,
        resource_preflight=resource,
        native_calls=len(forbidden),
        limits=dict(host_engineering_only=True, no_new_native_transitions=True,
                    no_full_68488_archive_constructed=True, no_execution_budget_approved=True,
                    no_natural_capability_claim=True),
    )
finally:
    sys.setprofile(None)
assert not forbidden
(HERE / 'uh2_segmented_archive_preflight_result.json').write_bytes(canon(result) + b'\n')
print('manifest', result['real_archive']['manifest_sha256'], 'verify', good_verify)
print('negatives', negatives)
print('resource lower', resource['uncompressed_duplicated_tape_lower_bound_bytes'], 'free bucket', resource['workspace_free_bucket_100GiB_bytes'], 'fits', resource['raw_lower_bound_fits_workspace_bucket'])
