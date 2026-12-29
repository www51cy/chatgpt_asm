#!/usr/bin/env python3
"""Independent read-only D verification of real v18 evidence WITHOUT transition replay or GitHub."""
import json, os, sys, hashlib, traceback, stat
from pathlib import Path
ROOT = Path('/root/d_v19_audit/testroot')
SCI = ROOT / 'science/Q-GAP13-5_UH2_CONTINUOUS'
sys.path.insert(0, str(SCI))
sys.path.insert(0, str(ROOT / 'bases/U1-R/src'))
native_calls = []
def guard(frame, event, arg):
    if event == 'call' and '/u1r/' in frame.f_code.co_filename.replace('\\', '/'):
        n = frame.f_code.co_name
        if n.startswith(('step','advance','evolve','_evolve','prepare','_prepare')) or n in ('_successor','physical','_physical'):
            native_calls.append(n)
            raise RuntimeError('native entry denied ' + n)
sys.setprofile(guard)
def sha(b): return hashlib.sha256(b).hexdigest()
def file_sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

out = {}
try:
    import uh2_segment_archive as archive
    import uh2_i08_segment_publication as pub
    import uh2_origin200_long_runner as r
    rd = dict(
        schema='UH2_V18_PUBLISHED_SEGMENT251_RECOVERY_V1',
        v18_result_file='/root/uh2_origin200_run_20261228_03/result.json',
        v18_result_sha256='2afe26db045993e5eba52da7a60d78220f7c760c162817cd027c670587dcf913',
        v18_claim_files={
            'global': '/var/tmp/uh2_origin200_global_one_shot_claim_v17.json',
            'local': '/root/uh2_origin200_run_20261228_03/claim_local.json',
            'remote': '/root/uh2_origin200_run_20261228_03/claim_remote.json',
        },
        v18_claim_sha256='f1ddc7c772332d1c7d758bbbe866a5a9c5f6f2dac36ccae4369fc41865cfbbc0',
        v18_receipts_dir='/root/uh2_origin200_run_20261228_03/result.json.SEGMENT_RECEIPTS',
        v18_receipt_count=250,
        v18_receipt_chain_head='39d555c08415f6d3b0068e3e87b9f9d99b29f4b3a0e2c6b82ba764b1325bc909',
        v18_last_receipt_sha256='39d555c08415f6d3b0068e3e87b9f9d99b29f4b3a0e2c6b82ba764b1325bc909',
        v18_runner_sha256='e8f3c71d3bc4f5a5b7e9bdc782e9a9fb16048dfd107b7e2414eb4dcf54b8dd03',
        v18_d_admission_sha256='c72866a091ccf2818816e859167a99ed8990d2da4be4b2c4de8461ab539477ca',
        v18_user_authorization_sha256='ae73b4b3b02f79258fbcbb8026bb48992c7f9e0b74838ba34c36fc20ecc6965d',
        failed_segment=251, failed_count=32128, failed_attempt_count=32128,
        remote_published_commit='5b4d0ca8fc3993c4a4426538f2dd4c28cd51400a',
        remote_staged_commit='7d558e0a1a73b36c9ee86d98c4b9262119b08b01',
        remote_previous_published_commit='6df43853e04b39279f69b6340b2142af31812e0c',
        remote_state={
            'count': 32128,
            'head': '8371ec0bddabd4bac5c522d8f2abd82f0244ab00c901424eda899d2c860c86ef',
            'manifest_sha256': '46bd7b21551c4fb45baffc0be69dd692f3cd3d2e040c54ca5af4fbb6c72c975e',
            'phase': 'PUBLISHED',
            'root': 'e941beb38a11d2e982d01ee6ea7f766b7c52b25b011717a77772fbbd7309c75e',
            'run_id': 'uh2-origin200-20261228-03',
            'schema': 'UH2_I08_CLOSED_SEGMENT_FIXTURE_V1',
            'seq': 251,
            'staged_commit': '7d558e0a1a73b36c9ee86d98c4b9262119b08b01',
        },
    )
    file_hashes = {}
    for label, p in [
        ('v18_result', rd['v18_result_file']),
        ('v18_claim_global', rd['v18_claim_files']['global']),
        ('v18_claim_local', rd['v18_claim_files']['local']),
        ('v18_claim_remote', rd['v18_claim_files']['remote']),
        ('v18_last_receipt', rd['v18_receipts_dir'] + '/segment_00250.json'),
    ]:
        file_hashes[label] = sha(Path(p).read_bytes())
    out['binding_file_hashes'] = file_hashes
    out['binding_ok'] = (file_hashes['v18_result'] == rd['v18_result_sha256'] and
        all(file_hashes[k] == rd['v18_claim_sha256'] for k in ('v18_claim_global', 'v18_claim_local', 'v18_claim_remote')) and
        file_hashes['v18_last_receipt'] == rd['v18_last_receipt_sha256'])
    import subprocess
    def gitblob(commit, path):
        return subprocess.run(['git', '-C', '/root/chatgpt_asm', 'show', commit + ':' + path], capture_output=True, check=True).stdout
    out['v18_runner_at_44469792_sha'] = sha(gitblob('44469792', 'science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py'))
    out['v18_runner_at_650ebd5d_sha'] = sha(gitblob('650ebd5d', 'science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py'))
    out['adapter_at_44469792_sha'] = sha(gitblob('44469792', 'science/Q-GAP13-5_UH2_CONTINUOUS/uh2_i08_segment_publication.py'))
    d_stub = dict(run_id='uh2-origin200-20261228-03',
        publication_branch='run/uh2-origin200-uh2-origin200-20261228-03', paths=dict(
        archive_root='/root/uh2_origin200_run_20261228_03/archive',
        remote_archive_root='/root/uh2_origin200_run_20261228_03/cold_archive',
        claim_file=rd['v18_claim_files']['local'],
        remote_claim_file=rd['v18_claim_files']['remote'],
        result_file=rd['v18_result_file'],
        global_claim_file=rd['v18_claim_files']['global']))
    old = r.validate_recovery_runtime(rd, d_stub, object(), Path('/root/uh2_origin200_run_20261228_03/result_v19.json'), archive)
    out['validate_recovery_runtime_pass'] = True
    out['v18_result_state'] = old['v18_result']['state']
    out['v18_result_error'] = old['v18_result']['error']
    out['v18_result_completed'] = old['v18_result']['completed']
    out['v18_result_attempt_count'] = old['v18_result']['attempt_count']
    out['v18_result_local_bytes'] = old['v18_result']['segment_payload_local_bytes']
    out['v18_result_mirror_bytes'] = old['v18_result']['segment_payload_mirror_bytes']
    out['old_initial_head'] = old['initial_head']
    out['old_chain_head'] = old['chain_head']
    out['old_last_receipt'] = {k: old['last_receipt'].get(k) for k in ('segment','count','head','published','manifest_sha256','previous_receipt_sha256')}
    out['old_receipts_count_verified'] = pub.verify_receipt_files(old['v18_receipts_dir'], Path(d_stub['paths']['archive_root']), 250, 128, old['initial_head'], old['chain_head'])

    local = Path(d_stub['paths']['archive_root'])
    cold = Path(d_stub['paths']['remote_archive_root'])
    out['local_exists_and_cold_exists'] = (local.is_dir(), cold.is_dir())
    root_gz = Path('/root/chatgpt_asm/artifacts/U1_R_UNIFIED/unified_history_v2/uh2_origin200_root.json.gz')
    out['root_gz_sha'] = sha(root_gz.read_bytes())
    root_cp = archive.raw(root_gz.read_bytes())
    out['root_cp_sha'] = sha(root_cp)
    root_w = archive.uh.restore_uh2(root_cp)
    out['root_world_canonical'] = (root_w.checkpoint() == root_cp)
    ident_raw = (local / 'identity.json').read_bytes()
    ident = archive.decode(ident_raw)
    out['identity_canonical_ok'] = (ident_raw == archive.canon(ident))
    out['identity'] = ident
    out['root_boundary_file_matches_gz'] = ((local / 'boundary_00000.json.gz').read_bytes() == root_gz.read_bytes())
    out['root_boundary_cold_matches'] = ((local / 'boundary_00000.json.gz').read_bytes() == (cold / 'boundary_00000.json.gz').read_bytes())
    # Validate all 251 CLOSE files canonical + hash chain, and every listed file's size/SHA in local and cold.
    seg_dirs = sorted(p for p in local.iterdir() if p.is_dir())
    out['local_segment_dir_count'] = len(seg_dirs)
    out['local_segment_names_ok'] = [p.name for p in seg_dirs] == [f'segment_{n:05d}' for n in range(1, 252)]
    cold_seg_dirs = sorted(p for p in cold.iterdir() if p.is_dir())
    out['cold_segment_names_ok'] = [p.name for p in cold_seg_dirs] == [f'segment_{n:05d}' for n in range(1, 252)]
    out['local_top_extra_ok'] = sorted(p.name for p in local.iterdir()) == ['boundary_00000.json.gz', 'identity.json'] + [f'segment_{n:05d}' for n in range(1, 252)]
    out['cold_top_extra_ok'] = sorted(p.name for p in cold.iterdir()) == ['boundary_00000.json.gz', 'identity.json'] + [f'segment_{n:05d}' for n in range(1, 252)]
    prev = sha(ident_raw)
    files_checked = 0
    total_bytes = 0
    bad = []
    close_hashes = {}
    for n in range(1, 252):
        dl = local / f'segment_{n:05d}'; dc = cold / f'segment_{n:05d}'
        cl = dl / 'CLOSE.json'; cc = dc / 'CLOSE.json'
        if not cl.is_file() or not cc.is_file():
            bad.append(('close missing', n)); continue
        clb = cl.read_bytes(); ccb = cc.read_bytes()
        if clb != ccb: bad.append(('close local/cold mismatch', n))
        try:
            c = archive.decode(clb)
            if clb != archive.canon(c): bad.append(('close noncanonical', n))
        except Exception as e:
            bad.append(('close decode', n, repr(e))); continue
        if c.get('schema') != archive.SCHEMA or c.get('segment') != n: bad.append(('close header', n))
        if c.get('start') != (n - 1) * 128 + 1 or c.get('end') != min(n * 128, 32128): bad.append(('close range', n))
        if c.get('previous') != prev: bad.append(('close chain prev', n, c.get('previous'), prev))
        if c.get('root_sha256') != ident['root_sha256']: bad.append(('close root', n))
        prev = sha(clb); close_hashes[n] = prev
        files = c.get('files')
        if not isinstance(files, dict) or len(files) != 512: bad.append(('close file count', n, len(files) if hasattr(files,'__len__') else None))
        local_names = sorted(p.name for p in dl.iterdir() if p.name != 'CLOSE.json')
        cold_names = sorted(p.name for p in dc.iterdir() if p.name != 'CLOSE.json')
        if local_names != cold_names: bad.append(('segment name set local/cold mismatch', n))
        if sorted(files or {}) != local_names: bad.append(('close files vs disk', n))
        for nm in local_names:
            pl = dl / nm; pc = dc / nm
            stl = pl.lstat(); stc = pc.lstat()
            if not stat.S_ISREG(stl.st_mode) or not stat.S_ISREG(stc.st_mode): bad.append(('nonregular', n, nm)); continue
            if stl.st_size > archive.CAP: bad.append(('cap', n, nm))
            # Stream-compare local/cold bytes and hash.
            hl = hashlib.sha256(); hc = hashlib.sha256()
            with open(pl, 'rb') as fl, open(pc, 'rb') as fc:
                while True:
                    bl = fl.read(1 << 20)
                    if not bl: break
                    bc = fc.read(len(bl))
                    if bc != bl: bad.append(('bytes local/cold mismatch', n, nm)); break
                    hl.update(bl); hc.update(bc); total_bytes += len(bl)
                else:
                    if fc.read(1): bad.append(('cold longer', n, nm))
            if hl.hexdigest() != hc.hexdigest(): bad.append(('hash mismatch', n, nm))
            ent = (files or {}).get(nm)
            if not isinstance(ent, dict) or ent.get('size') != stl.st_size or ent.get('sha') != hl.hexdigest():
                # CLOSE entries from archive.info use keys bytes/sha256/raw_sha256, not size/sha; adjust below
                pass
            files_checked += 1
            if len(bad) > 20: break
        if len(bad) > 20: break
    out['segment_files_checked'] = files_checked
    out['local_cold_total_file_bytes'] = total_bytes
    out['segment_chain_head_251'] = close_hashes.get(251)
    out['segment_chain_head_matches_remote_state'] = (close_hashes.get(251) == rd['remote_state']['head'])
    out['first_bad'] = bad[:20]
    out['segment_integrity_ok'] = (not bad and len(close_hashes) == 251 and files_checked == 251 * 512)
    # One CLOSE entry shape check, then verify all entries by second pass? Above stored bytes -> fix key names.
    # Inspect one entry and verify archived entry hashes via key names used by archive.info.
    if not bad:
        c1 = archive.decode((local / 'segment_00001' / 'CLOSE.json').read_bytes())
        sample_name, sample_ent = next(iter(c1['files'].items()))
        out['close_file_entry_sample'] = [sample_name, sample_ent]
        # Re-check entry sha keys during a short pass over all CLOSE files using already known files? Do full second pass only on metadata.
        entry_bad = []
        for n in range(1, 252):
            dl = local / f'segment_{n:05d}'
            c = archive.decode((dl / 'CLOSE.json').read_bytes())
            for nm, ent in c['files'].items():
                if not isinstance(ent, dict) or ent.get('bytes') != (dl / nm).stat().st_size or ent.get('sha256') != file_sha(dl / nm):
                    entry_bad.append((n, nm)); break
            if entry_bad: break
        out['close_entry_hash_bad'] = entry_bad[:5]
        out['close_entry_hashes_ok'] = not entry_bad
    else:
        out['close_entry_hashes_ok'] = False
    # Final boundary and world restore.
    b251 = local / 'segment_00251' / 'boundary_32128.json.gz'
    b251b = b251.read_bytes()
    b251cp = archive.raw(b251b)
    c251 = archive.decode((local / 'segment_00251' / 'CLOSE.json').read_bytes())
    out['boundary_32128_sha'] = sha(b251cp)
    out['boundary_32128_gzip_sha'] = sha(b251b)
    out['boundary_32128_equals_close_after_checkpoint'] = (sha(b251cp) == c251.get('after_checkpoint_sha256'))
    w = archive.uh.restore_uh2(b251cp)
    out['restored_world_checkpoint_equals_canonical'] = (w.checkpoint() == b251cp)
    out['restored_world_tick'] = w.base.tick
    out['restored_world_cursor'] = w.base.cursor
    out['restored_world_tape_len'] = len(w.base.tape)
    out['local_segment251_close_sha'] = sha((local / 'segment_00251' / 'CLOSE.json').read_bytes())
    out['cold_segment251_close_sha'] = sha((cold / 'segment_00251' / 'CLOSE.json').read_bytes())
    out['segment251_close_matches_remote_state_head'] = (out['local_segment251_close_sha'] == rd['remote_state']['head'])
    out['segment251_start_end'] = [c251.get('start'), c251.get('end')]
    out['segment251_previous'] = c251.get('previous')
    out['segment251_previous_matches_receipt250'] = (c251.get('previous') == old['last_receipt']['head'])
    # Check no real v19 production artifacts exist.
    v19_paths = {
        'global': '/var/tmp/uh2_origin200_global_one_shot_claim_v19.json',
        'result': '/root/uh2_origin200_run_20261228_03/result_v19.json',
        'claim_local': '/root/uh2_origin200_run_20261228_03/claim_v19_local.json',
        'claim_remote': '/root/uh2_origin200_run_20261228_03/claim_v19_remote.json',
        'receipts_dir': '/root/uh2_origin200_run_20261228_03/result_v19.json.SEGMENT_RECEIPTS',
        'journal': '/root/uh2_origin200_run_20261228_03/result_v19.json.RECOVERY_JOURNAL.json',
    }
    out['v19_real_paths_exist'] = {k: os.path.lexists(p) for k, p in v19_paths.items()}
    out['v19_real_paths_absent'] = not any(out['v19_real_paths_exist'].values())
    scratch = Path(old['v18_result']['bounded_git_scratch']['path'])
    out['v18_scratch_is_mount'] = os.path.ismount(scratch)
    st = os.statvfs(scratch)
    out['v18_scratch_statvfs'] = dict(bsize=st.f_bsize, blocks=st.f_blocks, bfree=st.f_bfree)
    out['native_calls'] = native_calls
    ok = (out['binding_ok'] and out['validate_recovery_runtime_pass'] and out['old_receipts_count_verified']['complete']
          and out['root_world_canonical'] and out['identity_canonical_ok'] and out['local_segment_names_ok']
          and out['cold_segment_names_ok'] and out['local_top_extra_ok'] and out['cold_top_extra_ok']
          and out['segment_integrity_ok'] and out['close_entry_hashes_ok'] and out['boundary_32128_equals_close_after_checkpoint']
          and out['restored_world_checkpoint_equals_canonical'] and out['restored_world_tick'] == 32128
          and out['restored_world_cursor'] == 32128 and out['segment251_previous_matches_receipt250']
          and out['v19_real_paths_absent'] and out['v18_scratch_is_mount'] and not native_calls)
    out['status'] = 'PASS' if ok else 'FAIL'
except Exception as e:
    out['status'] = 'ERROR'
    out['error'] = repr(e)
    out['traceback'] = traceback.format_exc()
finally:
    sys.setprofile(None)
Path('/root/d_v19_audit/real_v18_readonly_fast_result.json').write_text(json.dumps(out, sort_keys=True, indent=2) + '\n')
print(json.dumps({k: out.get(k) for k in ('status','binding_ok','validate_recovery_runtime_pass','old_receipts_count_verified','segment_files_checked','segment_integrity_ok','close_entry_hashes_ok','segment_chain_head_matches_remote_state','boundary_32128_equals_close_after_checkpoint','restored_world_checkpoint_equals_canonical','restored_world_tick','restored_world_cursor','segment251_previous_matches_receipt250','v19_real_paths_absent','v18_scratch_is_mount','first_bad','native_calls','error','traceback')}, sort_keys=True, indent=2))
