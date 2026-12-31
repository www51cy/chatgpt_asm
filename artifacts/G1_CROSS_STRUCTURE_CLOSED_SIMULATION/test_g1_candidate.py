#!/usr/bin/env python3
"""Assertions for G1 cross-structure closed dynamic simulation and fail-closed
evidence gate (no new natural run; fixed archived states)."""
import json, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import g1_candidate as g1
import g1_checker as ck


def main():
    r = ck.main()
    assert r['status'] == 'G1_FORMAL_CHECKS_PASS', r.get('fail_reason', r.get('status'))
    assert r['natural_run'] is False and r['ready_to_run'] is False
    for k in ('d_m8', 'd_f1', 'd_f2'):
        assert r['pinned_evidence'][k]['ok'] is True, k
    assert r['negative_controls']['all_rejected'] is True
    assert len(r['negative_controls']['cases']) == 6
    assert all(x['executed'] and x['rejected'] for x in r['negative_controls']['cases'])
    assert r['malformed_input']['all_structured_fail'] is True
    s = r['closed_simulation']
    assert s['ok'] is True
    assert s['archived_preimages_checked'] == 320
    assert s['priorities_checked'] == 6
    assert s['mapped_transitions_checked'] == 1920
    assert s['digest_equal'] == s['obs_equal'] == s['checkpoint_restore_equal'] == s['record_false_equal'] == 1920
    assert s['chained_window_priority_arms'] == 12
    assert s['eof_rejection_parity'] == {'old_eof': True, 'new_eof': True}
    assert s['D_F2_02_single_step_only_witness'] == {
        'single_step_equality_holds': True,
        'closed_dynamic_simulation_rejects': True,
    }
    # Malformed gzip path must yield structured FAIL JSON (not crash), and
    # failing checker must exit nonzero when run as CLI.
    saved = ck.D8_GZ
    try:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'bad.json.gz'
            p.write_bytes(b'not gzip')
            ck.D8_GZ = p
            bad = ck.main()
            assert bad['status'] == 'G1_FORMAL_CHECKS_FAIL'
            assert 'fail_reason' in bad or bad.get('pinned_evidence')
    finally:
        ck.D8_GZ = saved
    # Direct strict gate on malformed logical bytes returns ok False without
    # uncaught exception.
    gate, _ = ck.strict_evidence_gate(b'garbage', b'garbage', None)
    assert gate['ok'] is False
    print('G1_TESTS_PASS')


if __name__ == '__main__':
    main()
