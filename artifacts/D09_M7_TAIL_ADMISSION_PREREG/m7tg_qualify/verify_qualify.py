"""Verify the archived read-only M7-T-G source qualification evidence."""
import hashlib, json, re, sys
from pathlib import Path


def H(b):
    return hashlib.sha256(b).hexdigest()


def verify(root):
    root = Path(root).resolve()
    repo_candidate = root.parent / 'm7tg' / 'continue2244.py'
    repo_protocol = root.parent / 'm7tg' / 'PROTOCOL.md'
    assert H(repo_candidate.read_bytes()) == '0b934ead5778346df56a04d1acda54917b28b3609c02ad0f01f86db6a0d1634b'
    assert H(repo_protocol.read_bytes()) == 'd5317b1e4e67e29791e7e99a5c3962598c0edfb915522bbb50b83d0b088d55cf'
    ext = json.loads((root / 'logs/qualify.external.json').read_text())
    assert ext['exit_code'] == 0 and ext['wall_elapsed_s'] > 0 and ext['end_wall_ns'] > ext['start_wall_ns']
    assert (root / 'logs/qualify.stderr').read_bytes() == b''
    tm = (root / 'logs/qualify.time').read_text()
    assert 'Exit status: 0' in tm
    assert re.search(r'Maximum resident set size \(kbytes\): \d+', tm)
    out = json.loads((root / 'logs/qualify.stdout').read_text())
    assert out['status'] == 'READY_2244_ZERO_ADVANCE_WAIT_D'
    assert out['token'] == {
        'u': 2244, 'a': 2244, 'v': 4620, 'locked': False,
        'unit': '6f36b002d8c1b2bc9ab95f73e89c9fb2c840842461ae02354036da1a19c87d44',
        'archive': '6968f45d48d3ea5a41939a4fa1b098838646e8067e1bdde90a181fda9c999e79',
    }
    assert out['head'] == {
        'index': 2244,
        'digest': '6f36b002d8c1b2bc9ab95f73e89c9fb2c840842461ae02354036da1a19c87d44',
        'state': 'fd632d960a7a57e0393f355051e03533d47b3d7963cfcb1d27630f02e8b3ea70',
    }
    assert out['history_rows'] == 2244 and out['requests'] == 4620 and out['leases'] == 84
    assert out['negative'] == {
        'advance': 'NO_ADVANCE_AUTHORIZATION',
        'confirmUnit': 'NO_ADVANCE_AUTHORIZATION',
        'observe': 'NO_ADVANCE_AUTHORIZATION',
        'packSegment': 'NO_ADVANCE_AUTHORIZATION',
        'publish': 'NO_PUBLICATION_AUTHORIZATION',
    }
    assert out['new_advances'] == 0 and out['new_authority_transactions'] == 0
    assert out['source_and_copy_files'] == 2360
    check = json.loads((root / 'state/source_check.json').read_text())
    assert check['host'] == 'd282-run'
    assert check['machine_id'] == 'e801c4db80a644fda3962a0280812f08'
    assert check['boot_id'] == '9afa5472-9280-40fc-a5e6-5f1911aebac8'
    assert check['candidate_sha256'] == check['candidate_repo_sha256'] == '0b934ead5778346df56a04d1acda54917b28b3609c02ad0f01f86db6a0d1634b'
    assert check['protocol_sha256'] == check['protocol_repo_sha256'] == 'd5317b1e4e67e29791e7e99a5c3962598c0edfb915522bbb50b83d0b088d55cf'
    assert check['closure_sha256'] == 'c8893a78a6044180bfe99d5807dee1a8743cc501aa6d0f6fdaebf5588ec7f9cd'
    assert check['resume_sha256'] == '340c996a63374746d5b73559d69c5382dadf18e0c1afb86dc7ea2d036a6c2628'
    assert check['source_inventory_raw_sha256'] == '9c6bc8b719b01aba21cf75e83d4fdc04cdcbbf0200fdeb10019831f86c5daeb2'
    assert check['source_files'] == 2360 and check['source_dirs'] == 11
    assert check['source_db_sha256'] == '81aa9e4ecf69121fc76828f884d5ee9b41fbc0ab5f8d9ec504526c75c70356e0'
    assert check['source_cut5_sha256'] == 'b086ff19a00683a165cf6e160cc8022d82dd7998ff290502f8571db15f7ea286'
    assert check['evidence_terminal_check_sha256'] == 'cc3b31bfb317a13a936ae15a2784339c5abebb71667ea2a689f8fd0efe008b52'
    return {
        'status': out['status'],
        'qualify_exit_code': ext['exit_code'],
        'external_wall_elapsed_s': ext['wall_elapsed_s'],
        'max_rss_kib': int(re.search(r'Maximum resident set size \(kbytes\): (\d+)', tm).group(1)),
        'token': out['token'],
        'history_rows': out['history_rows'],
        'requests': out['requests'],
        'leases': out['leases'],
        'negative': out['negative'],
        'new_advances': 0,
        'new_authority_transactions': 0,
        'candidate_sha256': check['candidate_sha256'],
        'protocol_sha256': check['protocol_sha256'],
        'source_inventory_raw_sha256': check['source_inventory_raw_sha256'],
        'source_files': check['source_files'],
    }


if __name__ == '__main__':
    print(json.dumps(verify(sys.argv[1]), sort_keys=True, indent=2))
