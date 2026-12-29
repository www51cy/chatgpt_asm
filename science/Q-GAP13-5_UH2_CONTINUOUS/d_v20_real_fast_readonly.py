#!/usr/bin/env python3
"""Independent v20 D read-only check of real v18 prefix evidence.

No native transition, no repository mutation, no real GitHub contact.
Writes only the requested output JSON path outside the repository.
"""
import sys, os, time, json, hashlib, re
from pathlib import Path
from types import SimpleNamespace

ISO = Path('/root/d_v20_audit/iso1/science/Q-GAP13-5_UH2_CONTINUOUS')
sys.path.insert(0, str(ISO))
import uh2_origin200_long_runner as r
import uh2_segment_archive as arc

ROOT = Path('/root/chatgpt_asm')
RUN = Path('/root/uh2_origin200_run_20261228_03')
LOCAL = RUN / 'archive'
COLD = RUN / 'cold_archive'
V19D = ROOT / 'science/Q-GAP13-5_UH2_CONTINUOUS/UH2_ORIGIN200_V19_D_ADMISSION.json'
V19U = ROOT / 'science/Q-GAP13-5_UH2_CONTINUOUS/UH2_ORIGIN200_V19_USER_AUTHORIZATION.json'
OUT = Path(sys.argv[1])

forbidden = []
u1r_calls = {}
def guard(frame, event, arg):
    if event != 'call':
        return
    fn = frame.f_code.co_filename.replace('\\', '/')
    if '/u1r/' not in fn:
        return
    name = frame.f_code.co_name
    u1r_calls[name] = u1r_calls.get(name, 0) + 1
    if name.startswith(('step', 'advance', 'evolve', '_evolve', 'prepare', '_prepare')) or name in (
        '_successor', 'physical', '_physical', 'step_law', 'shared_prepare'
    ):
        forbidden.append({'name': name, 'file': fn})
        raise RuntimeError('native entry forbidden: ' + name)

def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()

def main():
    d19 = json.loads(V19D.read_text())
    u19 = json.loads(V19U.read_text())
    rd = d19['recovery']
    # Scope agrees in D/user; scope validator itself is read-only.
    r.validate_recovery_scope(d19, u19)
    scope_equal = d19['recovery'] == u19['recovery']
    result_placeholder = RUN / 'result_v20.json'
    old = r.validate_recovery_runtime(rd, d19, SimpleNamespace(), result_placeholder, arc)
    count = rd['remote_state']['count']
    head = rd['remote_state']['head']
    t0 = time.monotonic()
    la = r.fast_archive_verify(LOCAL, r.ROOT_SHA, count, head, arc)
    t_local = time.monotonic() - t0
    t1 = time.monotonic()
    ra = r.fast_archive_verify(COLD, r.ROOT_SHA, count, head, arc)
    t_cold = time.monotonic() - t1
    # Directly restore final boundary again to independently expose world facts.
    final_b = LOCAL / 'segment_00251' / arc.name('boundary', count)
    final_raw = arc.raw(arc.read(final_b))
    w = arc.uh.restore_uh2(final_raw)
    close_raw = (LOCAL / 'segment_00251' / 'CLOSE.json').read_bytes()
    close_obj = arc.decode(close_raw)
    last_rcpt_raw = Path(rd['v18_receipts_dir'], 'segment_00250.json').read_bytes()
    last_rcpt = json.loads(last_rcpt_raw)
    old_files = []
    for root in (LOCAL, COLD, Path(rd['v18_receipts_dir'])):
        for p in root.rglob('*'):
            if p.is_file():
                old_files.append(p.stat().st_mtime)
    latest_old_mtime = max(old_files) if old_files else None
    v19_paths = [
        '/var/tmp/uh2_origin200_global_one_shot_claim_v19.json',
        str(RUN / 'result_v19.json'),
        str(RUN / 'claim_v19_local.json'),
        str(RUN / 'claim_v19_remote.json'),
        str(RUN / 'result_v19.json.SEGMENT_RECEIPTS'),
        str(RUN / 'result_v19.json.RECOVERY_JOURNAL.json'),
        str(RUN / 'result_v19.json.PUBLISH_SCRATCH'),
        str(RUN / 'result_v19.json.LOCAL_AUDIT.json'),
        str(RUN / 'result_v19.json.REMOTE_AUDIT.json'),
    ]
    v20_paths = [
        '/var/tmp/uh2_origin200_global_one_shot_claim_v20.json',
        str(RUN / 'result_v20.json'),
        str(RUN / 'claim_v20_local.json'),
        str(RUN / 'claim_v20_remote.json'),
        str(RUN / 'result_v20.json.SEGMENT_RECEIPTS'),
        str(RUN / 'result_v20.json.RECOVERY_JOURNAL.json'),
        str(RUN / 'result_v20.json.PUBLISH_SCRATCH'),
    ]
    out = dict(
        status='PASS',
        runner_sha256=sha_bytes(Path(r.__file__).read_bytes()),
        archive_module_sha256=sha_bytes(Path(arc.__file__).read_bytes()),
        count=count,
        expected_head=head,
        validate_recovery_scope_pass=True,
        scope_bindings_equal=scope_equal,
        validate_recovery_runtime_pass=True,
        v18_result_sha256=old['v18_result']['v18_result_sha256'] if 'v18_result_sha256' in old['v18_result'] else rd['v18_result_sha256'],
        last_receipt_sha256=sha_bytes(last_rcpt_raw),
        last_receipt_head=last_rcpt.get('head'),
        fast_local=la,
        fast_cold=ra,
        fast_equal=(la == ra),
        elapsed_local_sec=round(t_local, 3),
        elapsed_cold_sec=round(t_cold, 3),
        close_251_sha256=sha_bytes(close_raw),
        close_251_previous=close_obj.get('previous'),
        close_251_matches_last_receipt_head=(close_obj.get('previous') == last_rcpt.get('head')),
        close_251_segment=close_obj.get('segment'),
        close_251_start=close_obj.get('start'),
        close_251_end=close_obj.get('end'),
        close_251_after_checkpoint=close_obj.get('after_checkpoint_sha256'),
        boundary_32128_raw_sha256=sha_bytes(final_raw),
        boundary_matches_close=(close_obj.get('after_checkpoint_sha256') == sha_bytes(final_raw)),
        boundary_matches_fast=(la.get('end_checkpoint_sha256') == sha_bytes(final_raw)),
        world_tick=w.base.tick,
        world_cursor=w.base.cursor,
        world_canonical=(w.checkpoint() == final_raw),
        fields_47xcount=(la.get('fields') == 47 * count),
        latest_old_evidence_mtime=latest_old_mtime,
        v19_paths_absent={p: (not os.path.lexists(p)) for p in v19_paths},
        v20_paths_absent={p: (not os.path.lexists(p)) for p in v20_paths},
        existing_tmpfs_mounts=[line for line in Path('/proc/mounts').read_text().splitlines() if ' /root/uh2_origin200_run_20261228_0' in line],
        native_forbidden=forbidden,
        u1r_calls=dict(sorted(u1r_calls.items())),
    )
    assert out['runner_sha256'] == '9ecd04006a49a3672e5fd7746eeed2d6f9d72557e81ad01ad67d157f8abdb35e'
    assert la == ra and la['verified'] == count and la['closed'] == count and la['head'] == head
    assert la['fields'] == 47 * count and la['tail'] is None and la['terminal'] == 'COMPLETE_ANCHORED'
    assert sha_bytes(final_raw) == la['end_checkpoint_sha256']
    assert w.checkpoint() == final_raw and w.base.tick == count and w.base.cursor == count
    assert close_obj.get('previous') == last_rcpt.get('head')
    assert sha_bytes(close_raw) == head
    assert all(out['v19_paths_absent'].values()) and all(out['v20_paths_absent'].values())
    OUT.write_text(json.dumps(out, sort_keys=True, indent=2) + '\n')
    print(json.dumps({
        'status': 'PASS', 'fields': la['fields'], 'end_checkpoint': la['end_checkpoint_sha256'],
        'bytes_local': la['summary']['file_bytes_verified'], 'files_local': la['summary']['files_verified'],
        'elapsed_local_sec': out['elapsed_local_sec'], 'elapsed_cold_sec': out['elapsed_cold_sec'],
        'native_forbidden': len(forbidden), 'v19_paths_absent': all(out['v19_paths_absent'].values()),
        'v20_paths_absent': all(out['v20_paths_absent'].values()),
    }, sort_keys=True))

try:
    sys.setprofile(guard)
    main()
finally:
    sys.setprofile(None)
