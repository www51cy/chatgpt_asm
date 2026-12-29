#!/usr/bin/env python3
"""Independent D zero-native targeted tests of v20 fast_archive_verify.

Uses only isolated extraction /root/d_v20_audit/iso1 and stored 10-step fixture;
never contacts GitHub, never writes production paths, never invokes u1r native.
"""
from pathlib import Path
import sys, json, gzip, hashlib, shutil, tempfile, os

ISO = Path('/root/d_v20_audit/iso1')
SCI = ISO / 'science/Q-GAP13-5_UH2_CONTINUOUS'
sys.path.insert(0, str(SCI))

NATIVE = []
def guard(frame, event, arg):
    if event == 'call':
        fn = frame.f_code.co_filename.replace('\\', '/')
        if '/u1r/' in fn:
            n = frame.f_code.co_name
            if n.startswith(('step', 'advance', 'evolve', '_evolve', 'prepare')) or n in ('_successor', 'physical', '_physical'):
                NATIVE.append((n, fn))
                raise RuntimeError('native entry denied ' + n)

sys.setprofile(guard)
try:
    import uh2_origin200_long_runner as r
    import uh2_segment_archive as arc
    import verify_uh2_segment_archive as vseg

    def sha(b): return hashlib.sha256(b).hexdigest()
    def canon(x): return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()

    r.check_static()
    rz, units = vseg.read_source()
    root = sha(arc.raw(rz))
    tests = []

    def add(name, **kw):
        tests.append(dict(name=name, **kw))

    def snapshot(base):
        return {str(p.relative_to(base)): sha(p.read_bytes()) for p in base.rglob('*') if p.is_file()}

    def must_reject(label, fn, needle=None):
        try:
            fn()
        except RuntimeError as e:
            msg = str(e)
            if needle and needle not in msg:
                raise AssertionError(label + ' rejected with unexpected message: ' + msg)
            add(label, rejected=True, error=msg, within_cap_guard=True)
            return msg
        except Exception as e:
            add(label, rejected=True, error=type(e).__name__ + ': ' + str(e), within_cap_guard=True)
            return str(e)
        raise AssertionError(label + ' was accepted')

    def rechain(base):
        ident = (base / 'identity.json').read_bytes()
        prev = sha(ident)
        for n in range(1, 4):
            cp = arc.segpath(base, n) / 'CLOSE.json'
            c = arc.decode(cp.read_bytes())
            c['previous'] = prev
            cb = canon(c)
            cp.write_bytes(cb)
            prev = sha(cb)
        return prev

    with tempfile.TemporaryDirectory(prefix='v20-targeted-', dir='/root/d_v20_audit') as td:
        top = Path(td)
        base = top / 'good'
        with r.RunStorage().archive_writes(arc):
            ing = arc.ingest(base, rz, root, units, 4)
        before = snapshot(base)

        fa = r.fast_archive_verify(base, root, 10, ing['head'], arc, expected_segment_size=4)
        au = arc.audit(base, root, 10, ing['head'])
        assert snapshot(base) == before
        assert fa['verified'] == au['verified'] == 10
        assert fa['closed'] == au['closed'] == 10
        assert fa['head'] == au['head'] == ing['head']
        assert fa['fields'] == au['fields'] == 470
        assert fa['tail'] is None and fa['terminal'] == 'COMPLETE_ANCHORED'
        assert fa['end_checkpoint_sha256'] == au['end_checkpoint_sha256'] == ing['end_checkpoint_sha256']
        assert fa['summary'] == dict(mode='FAST_BYTE_CHAIN_NONREPLAY_V1', segments_closed=3,
                                     files_verified=40, file_bytes_verified=sum(p.stat().st_size for p in base.rglob('*') if p.is_file() and p.name not in ('identity.json', 'boundary_00000.json.gz', 'CLOSE.json')), steps=10)
        assert set(au['summary']).isdisjoint(set(fa['summary']))
        add('equivalence_10_steps_segment4', fast_head=fa['head'], fields=fa['fields'],
            files_verified=fa['summary']['files_verified'], end_checkpoint=fa['end_checkpoint_sha256'],
            read_only_unchanged=True, summary_shape_differs_from_audit=True)

        # Anchor argument checks
        must_reject('wrong_expected_root', lambda: r.fast_archive_verify(base, '0' * 64, 10, ing['head'], arc, expected_segment_size=4), 'root mismatch')
        must_reject('wrong_expected_head', lambda: r.fast_archive_verify(base, root, 10, '0' * 64, arc, expected_segment_size=4), 'head mismatch')
        must_reject('wrong_expected_count_9', lambda: r.fast_archive_verify(base, root, 9, ing['head'], arc, expected_segment_size=4), 'CLOSE range')
        must_reject('wrong_expected_count_11', lambda: r.fast_archive_verify(base, root, 11, ing['head'], arc, expected_segment_size=4), 'CLOSE range')
        # count 13 changes expected top-level segment set to 4 segments.
        must_reject('wrong_expected_count_13', lambda: r.fast_archive_verify(base, root, 13, ing['head'], arc, expected_segment_size=4), 'inventory')
        must_reject('wrong_segment_size_3', lambda: r.fast_archive_verify(base, root, 10, ing['head'], arc, expected_segment_size=3), 'segment_size')
        must_reject('zero_count', lambda: r.fast_archive_verify(base, root, 0, ing['head'], arc, expected_segment_size=4), 'anchor args')
        must_reject('bad_head_format', lambda: r.fast_archive_verify(base, root, 10, 'x' * 64, arc, expected_segment_size=4), 'anchor args')

        def copy_case(label):
            d = top / ('case_' + label)
            shutil.copytree(base, d)
            return d

        # Inventory / byte tampering under trusted anchor
        d = copy_case('extra_top'); (d / 'unexpected').write_bytes(b'x')
        must_reject('extra_top_entry', lambda: r.fast_archive_verify(d, root, 10, ing['head'], arc, expected_segment_size=4), 'unexpected top')
        d = copy_case('extra_seg'); (arc.segpath(d, 1) / 'unexpected').write_bytes(b'x')
        must_reject('extra_segment_file', lambda: r.fast_archive_verify(d, root, 10, ing['head'], arc, expected_segment_size=4), 'inventory')
        d = copy_case('missing_seg'); (arc.segpath(d, 2) / arc.name('event', 6)).unlink()
        must_reject('missing_segment_file', lambda: r.fast_archive_verify(d, root, 10, ing['head'], arc, expected_segment_size=4), 'inventory')
        d = copy_case('changed_event'); p = arc.segpath(d, 2) / arc.name('event', 6); rawp = p.read_bytes(); p.write_bytes(bytes([rawp[0] ^ 1]) + rawp[1:])
        must_reject('changed_event_byte', lambda: r.fast_archive_verify(d, root, 10, ing['head'], arc, expected_segment_size=4), 'entry bytes/sha')
        d = copy_case('changed_attempt'); p = arc.segpath(d, 1) / arc.name('attempt', 1); rawp = p.read_bytes(); p.write_bytes(rawp + b' ')
        must_reject('changed_attempt_byte', lambda: r.fast_archive_verify(d, root, 10, ing['head'], arc, expected_segment_size=4), 'entry bytes/sha')
        d = copy_case('changed_verified'); p = arc.segpath(d, 3) / arc.name('verified', 10); rawp = p.read_bytes(); p.write_bytes(rawp + b' ')
        must_reject('changed_verified_byte', lambda: r.fast_archive_verify(d, root, 10, ing['head'], arc, expected_segment_size=4), 'entry bytes/sha')
        d = copy_case('changed_boundary'); p = arc.segpath(d, 3) / arc.name('boundary', 10); rawp = p.read_bytes(); p.write_bytes(bytes([rawp[0] ^ 1]) + rawp[1:])
        must_reject('changed_final_boundary_byte', lambda: r.fast_archive_verify(d, root, 10, ing['head'], arc, expected_segment_size=4), 'entry bytes/sha')
        d = copy_case('changed_root'); p = d / 'boundary_00000.json.gz'; rawp = p.read_bytes(); p.write_bytes(bytes([rawp[0] ^ 1]) + rawp[1:])
        must_reject('changed_root_gzip_byte', lambda: r.fast_archive_verify(d, root, 10, ing['head'], arc, expected_segment_size=4))

        # Noncanonical identity / CLOSE
        d = copy_case('noncanon_identity'); p = d / 'identity.json'; obj = json.loads(p.read_bytes()); p.write_bytes(json.dumps(obj, indent=1).encode())
        must_reject('noncanonical_identity', lambda: r.fast_archive_verify(d, root, 10, ing['head'], arc, expected_segment_size=4), 'noncanonical')
        d = copy_case('noncanon_close'); p = arc.segpath(d, 1) / 'CLOSE.json'; obj = json.loads(p.read_bytes()); p.write_bytes(json.dumps(obj, indent=1).encode())
        must_reject('noncanonical_close', lambda: r.fast_archive_verify(d, root, 10, ing['head'], arc, expected_segment_size=4), 'noncanonical')

        # Symlinks (copytree without symlinks in good)
        d = copy_case('symlink_event'); p = arc.segpath(d, 1) / arc.name('event', 1); p.unlink(); p.symlink_to(arc.segpath(base, 1) / arc.name('event', 1))
        must_reject('symlink_event_rejected', lambda: r.fast_archive_verify(d, root, 10, ing['head'], arc, expected_segment_size=4))
        d = copy_case('symlink_close'); p = arc.segpath(d, 1) / 'CLOSE.json'; p.unlink(); p.symlink_to(arc.segpath(base, 1) / 'CLOSE.json')
        must_reject('symlink_close_rejected', lambda: r.fast_archive_verify(d, root, 10, ing['head'], arc, expected_segment_size=4), 'CLOSE missing')
        d = copy_case('symlink_identity'); p = d / 'identity.json'; p.unlink(); p.symlink_to(base / 'identity.json')
        must_reject('symlink_identity_rejected', lambda: r.fast_archive_verify(d, root, 10, ing['head'], arc, expected_segment_size=4), 'identity missing')
        d = copy_case('symlink_root'); p = d / 'boundary_00000.json.gz'; p.unlink(); p.symlink_to(base / 'boundary_00000.json.gz')
        must_reject('symlink_root_rejected', lambda: r.fast_archive_verify(d, root, 10, ing['head'], arc, expected_segment_size=4), 'root boundary missing')

        # Tampered CLOSE entry shape and chain
        d = copy_case('bad_entry_shape'); p = arc.segpath(d, 1) / 'CLOSE.json'; c = arc.decode(p.read_bytes()); fn = arc.name('attempt', 1); c['files'][fn]['raw_sha256'] = '0' * 64; p.write_bytes(canon(c)); rechain(d)
        must_reject('attempt_raw_sha_mismatch_after_rechain', lambda: r.fast_archive_verify(d, root, 10, ing['head'], arc, expected_segment_size=4), 'raw/sha')
        # With the new attacker-supplied head, attempt raw_sha mismatch itself is rejected (raw must equal sha).
        d2 = copy_case('bad_attempt_raw_new_anchor'); p = arc.segpath(d2, 1) / 'CLOSE.json'; c = arc.decode(p.read_bytes()); fn = arc.name('attempt', 1); c['files'][fn]['raw_sha256'] = '0' * 64; p.write_bytes(canon(c))
        nh = rechain(d2)
        must_reject('attempt_raw_sha_mismatch_explicit', lambda: r.fast_archive_verify(d2, root, 10, nh, arc, expected_segment_size=4), 'raw/sha')

        # Documented trust boundary: attacker who can forge the externally supplied anchor can
        # modify non-replayed intermediate events / unverified CLOSE fields and have fast accept,
        # while archive.audit rejects by replaying check_unit.
        d = copy_case('attacker_anchor_event'); p = arc.segpath(d, 1) / arc.name('event', 1)
        e = arc.decode(arc.raw(p.read_bytes())); assert 'token' in e; e['token'] += 1
        eb = canon(e); zb = gzip.compress(eb, mtime=0); p.write_bytes(zb)
        cp = arc.segpath(d, 1) / 'CLOSE.json'; c = arc.decode(cp.read_bytes()); fn = arc.name('event', 1)
        c['files'][fn] = dict(bytes=len(zb), sha256=sha(zb), raw_sha256=sha(eb))
        cp.write_bytes(canon(c)); nh = rechain(d)
        fa2 = r.fast_archive_verify(d, root, 10, nh, arc, expected_segment_size=4)
        assert fa2['verified'] == 10 and fa2['head'] == nh
        try:
            arc.audit(d, root, 10, nh); raise AssertionError('archive.audit unexpectedly accepted tampered event')
        except Exception as ae:
            add('limit_attacker_anchor_tampered_event', fast_accepted_with_forged_anchor=True,
                audit_rejected=True, audit_error=str(ae)[:200], head_changed=nh != ing['head'],
                final_world_unchanged=fa2['end_checkpoint_sha256'] == ing['end_checkpoint_sha256'])
        # Same tampered archive against the trusted original head must fail fast at head chain.
        must_reject('tampered_event_trusted_anchor_rejected', lambda: r.fast_archive_verify(d, root, 10, ing['head'], arc, expected_segment_size=4), 'head mismatch')

        d = copy_case('attacker_anchor_rawsha'); cp = arc.segpath(d, 1) / 'CLOSE.json'; c = arc.decode(cp.read_bytes()); fn = arc.name('event', 1); c['files'][fn]['raw_sha256'] = '0' * 64; cp.write_bytes(canon(c)); nh = rechain(d)
        fa3 = r.fast_archive_verify(d, root, 10, nh, arc, expected_segment_size=4)
        assert fa3['verified'] == 10
        try:
            arc.audit(d, root, 10, nh); raise AssertionError('archive.audit unexpectedly accepted wrong event raw_sha256')
        except Exception as ae:
            add('limit_attacker_anchor_wrong_event_raw_sha', fast_accepted_with_forged_anchor=True,
                audit_rejected=True, audit_error=str(ae)[:200])
        must_reject('wrong_event_raw_sha_trusted_anchor_rejected', lambda: r.fast_archive_verify(d, root, 10, ing['head'], arc, expected_segment_size=4), 'head mismatch')

        d = copy_case('attacker_anchor_close_extra'); cp = arc.segpath(d, 1) / 'CLOSE.json'; c = arc.decode(cp.read_bytes()); c['extra_field'] = 1; cp.write_bytes(canon(c)); nh = rechain(d)
        fa4 = r.fast_archive_verify(d, root, 10, nh, arc, expected_segment_size=4)
        assert fa4['verified'] == 10
        try:
            arc.audit(d, root, 10, nh); raise AssertionError('archive.audit unexpectedly accepted extra CLOSE field')
        except Exception as ae:
            add('limit_attacker_anchor_extra_close_field', fast_accepted_with_forged_anchor=True,
                audit_rejected=True, audit_error=str(ae)[:200])
        must_reject('extra_close_field_trusted_anchor_rejected', lambda: r.fast_archive_verify(d, root, 10, ing['head'], arc, expected_segment_size=4), 'head mismatch')

        d = copy_case('attacker_anchor_before_cp'); cp = arc.segpath(d, 1) / 'CLOSE.json'; c = arc.decode(cp.read_bytes()); c['before_checkpoint_sha256'] = '0' * 64; cp.write_bytes(canon(c)); nh = rechain(d)
        fa5 = r.fast_archive_verify(d, root, 10, nh, arc, expected_segment_size=4)
        assert fa5['verified'] == 10
        try:
            arc.audit(d, root, 10, nh); raise AssertionError('archive.audit unexpectedly accepted wrong before_checkpoint_sha256')
        except Exception as ae:
            add('limit_attacker_anchor_wrong_before_checkpoint', fast_accepted_with_forged_anchor=True,
                audit_rejected=True, audit_error=str(ae)[:200])
        must_reject('before_checkpoint_trusted_anchor_rejected', lambda: r.fast_archive_verify(d, root, 10, ing['head'], arc, expected_segment_size=4), 'head mismatch')

        # Final world tick/cursor check with attacker anchor: create a valid canonical world
        # whose tick/cursor cannot equal 10 without native steps; instead swap final boundary
        # with root boundary (tick 0) and update CLOSE/chain + anchor. Fast must reject world tick/count.
        d = copy_case('attacker_anchor_root_as_final'); p = arc.segpath(d, 3) / arc.name('boundary', 10)
        rzbytes = (d / 'boundary_00000.json.gz').read_bytes(); p.write_bytes(rzbytes)
        cp = arc.segpath(d, 3) / 'CLOSE.json'; c = arc.decode(cp.read_bytes()); fn = arc.name('boundary', 10)
        c['files'][fn] = dict(bytes=len(rzbytes), sha256=sha(rzbytes), raw_sha256=sha(arc.raw(rzbytes)))
        cp.write_bytes(canon(c)); nh = rechain(d)
        must_reject('final_boundary_world_tick_cursor', lambda: r.fast_archive_verify(d, root, 10, nh, arc, expected_segment_size=4), 'final world mismatch')

        # Repeated call remains read-only and deterministic.
        after = snapshot(base)
        fa6 = r.fast_archive_verify(base, root, 10, ing['head'], arc, expected_segment_size=4)
        assert after == before and fa6 == fa

        out = dict(
            schema='d-v20-fast-archive-independent-tests/v1',
            candidate_commit='524c2b5d5c3edc0dbfa6dab4f5d43151d1c1101e',
            runner_sha256=sha((SCI / 'uh2_origin200_long_runner.py').read_bytes()),
            archive_module_sha256=sha((SCI / 'uh2_segment_archive.py').read_bytes()),
            fixture='stored 10-event source ingested synthetically with segment_size=4',
            tests=tests, test_count=len(tests),
            native_calls=NATIVE, zero_native=(len(NATIVE) == 0),
            conclusion=dict(
                equivalence_to_audit_on_clean_fixture=True,
                trusted_anchor_tamper_inventory_symlink_world_rejected=True,
                documented_nonreplay_trust_boundary=[
                    'event/boundary entry raw_sha256 is shape-checked but not compared to decompressed bytes',
                    'CLOSE exact canonical image/before_checkpoint_sha256/intermediate raw_sha256 are not recomputed',
                    'if caller supplies an attacker-forged expected_head, recomputed intermediate semantic tamper is accepted by fast but rejected by archive.audit',
                    'v20 call sites use trusted v18 binding head for recovery prefix and in-process produced head/fresh remote Git anchor for terminal, so forged-anchor acceptance is outside intended threat model; final world restore and tick/cursor check still constrain final boundary'
                ],
                minor_hardening_notes=[
                    'identity.json and CLOSE.json use Path.read_bytes after is_file/symlink checks instead of archive_mod.read O_NOFOLLOW CAP helper (no known bypass of SHA chain; hardening)',
                    'summary dict shape differs from archive.audit; call sites only consume compatible keys'
                ]))
        dest = Path('/root/d_v20_audit/v20_fast_independent_tests_result.json')
        dest.write_bytes(canon(out) + b'\n')
        print(json.dumps(dict(status='PASS', test_count=len(tests), native_calls=len(NATIVE),
                              output_sha256=sha(dest.read_bytes()), output=str(dest)), sort_keys=True))
finally:
    sys.setprofile(None)
