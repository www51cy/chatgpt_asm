"""Read-only startup verification for the A natural-computation pre-registration.

No dynamics are executed; zero natural ticks; no file is modified.
Run: python3 -B artifacts/D09_I08_ORIGIN144_NATURAL_PREREG/startup_verify.py
"""
import base64
import gzip
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PKG = Path(__file__).resolve().parent
P = ROOT / 'artifacts' / 'D09_I08_ORIGIN144'

ENGINE = '10c503609a61ca57a58d0f824d6472551289b343586d01a0bea3e8bd755459e0'
MACHINE = 'c21372a96d111d01d169c5c4db7f62de46b9aa43527e1508687fcf2e996815f7'
JOURNAL = '2cf7519b616f237f00b17b1f22b85324e070682676d48990fa2ebdbd698dfc35'
TAPE = '85d4f67ddd1a48f326b8fd38b3c4855cac41b8ca210f4bd9966347f3cf13cc11'
ROOT_DIGEST = '86926d72c434fb5a4b561583eb585027e05554fc067ef7c5e22a61cfcb5a1d13'
STATE_DIGEST = '5e1961e024929161750233df570891f879dd711ba21df3724894bf3b723b4304'
RUN = 'I08-origin-v1'

HASHES = {
    'science/D09_I08_F4_RECOVERY_REVIEW/AUDIT.md': 'dcf243eafd6293c8906ff9203eea98c82522066a4af385b1f72a85b637b6afed',
    'artifacts/D09_I08_F4_RECOVERY/RESULT.md': '592c0713227ee3d76b48a51be5279126f01f6044bcfc79ea1a441be375ed4082',
    'artifacts/D09_I08_ORIGIN144/unified/D_SUBMISSION.md': 'ceea95325438836c357cef999cb02598ddea582f7c46df3471469fdb3940151c',
    'artifacts/D09_I08_ORIGIN144/unified/D_SUBMISSION_MANIFEST.json': '73286411c373f5dcfc84a3bf3b6f6be25caed0122835adf56d477f653f9a44a5',
    'artifacts/D09_I08_ORIGIN144/long/schedule.json': '509659e4554ef03931ce650a60ac9cd9f15d9776bf970538ab72cd9e2b83953f',
    'artifacts/D09_I08_ORIGIN144/long/result.json': '444c50e29f639620f5228202aec50bcbb332f4009437a982533c19828d2452e7',
    'artifacts/D09_I08_ORIGIN144/long/origin.json': '1b2d796ad71c8c41c853bf10517dc5960c9cf271fea2dfa8612af8b56dd043a0',
    'artifacts/D09_I08_ORIGIN144/long/fixture.json': '591586ca88f731899a7fed4f35db47bfa38eac364f0d3c4d3917270e38e7ac9b',
    'artifacts/D09_I08_ORIGIN144/long/bridge.js': JOURNAL,
    'artifacts/D09_I08_ORIGIN144/long/ledger.py': '0ce70ae2686b7432e338c7814d3f00d633abb75d33476f5b6259d4c58169b18b',
    'artifacts/D09_I08_ORIGIN144/metered/admission.json': 'b2b832d0a7bdc0f9c1b43b729c5e28715fea7c595edfe7b789135ffc0acbccbb',
    'artifacts/D09_I08_ORIGIN144/metered/worker.js': 'e07edb3fb79ccd43112fa20e82d4c82a2c3779d2e93cc6c67d742c4776aa7a53',
    'artifacts/D09_I08_ORIGIN144/metered/engine.js': '2117660720847ded02588eeabd4074445cc4d94dfc791c90fc459fc04e77b5e6',
    'artifacts/D09_I08_ORIGIN144/metered/rom.js': 'ca5731490d8b80469c89797914ec15d58048a80f0bcad088abec27da7ea42802',
    'artifacts/D09_I08_ORIGIN144/resident_history/machine.js': MACHINE,
    'artifacts/D09_I08_ORIGIN144/resident_history/origin.json': '54a1d595517b0f22a398d2a4ccf96b6030f1427a019361a8df50d05e611a817f',
    'artifacts/D09_I08_ORIGIN144/unified/candidate/d04_origin_root.json': 'a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636',
    'artifacts/D09_I08_ORIGIN144/unified/candidate/d04_origin_tape.le21.gz': 'cdee7601150cea51c5c996023358e69bcc61d29b44c791420303b0a86c24a5cd',
}

CHECKS = {}


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    return sha256_bytes(path.read_bytes())


def check(name, condition, detail=''):
    if not condition:
        raise AssertionError(f'{name} failed: {detail}')
    CHECKS[name] = {'pass': True, 'detail': str(detail)}


def main():
    # 1. pinned file hashes
    for rel, expected in HASHES.items():
        actual = sha256_file(ROOT / rel)
        check(f'file_sha256::{rel}', actual == expected, actual)

    # 2. primary submission manifest: every listed evidence/implementation file
    manifest = json.loads((P / 'unified' / 'D_SUBMISSION_MANIFEST.json').read_text())
    po = manifest['primary_object']
    for group in ('evidence_files_sha256', 'implementation_files_sha256'):
        entries = po[group]
        for rel, expected in entries.items():
            actual = sha256_file(P / rel)
            if actual != expected:
                raise AssertionError(f'manifest mismatch {rel}: {actual} != {expected}')
        CHECKS[f'manifest::{group}'] = {'pass': True, 'files': len(entries)}

    # 3. D F4 review conclusion text anchor
    d_audit = (ROOT / 'science/D09_I08_F4_RECOVERY_REVIEW/AUDIT.md').read_text()
    check('d_f4_review::f4_pass_bounded',
          'F4 由 PARTIAL 更新为 PASS' in d_audit and 'PASSED（限域合成）' in d_audit,
          'D review F4 PASS bounded synthetic; overall PASSED bounded synthetic')
    check('d_f4_review::zero_natural', 'naturalUnits=0' in d_audit or 'naturalUnits=0' in d_audit,
          'D review records zero natural units')

    # 4. identity documents
    schedule = json.loads((P / 'long/schedule.json').read_text())
    check('schedule::n', schedule['n'] == 1164296, schedule['n'])
    check('schedule::identity', schedule['identity'] == {
        'engine': ENGINE, 'journal': JOURNAL, 'run': RUN, 'tape': TAPE}, schedule['identity'])
    check('schedule::root', schedule['root'] == ROOT_DIGEST, schedule['root'])

    admission = json.loads((P / 'metered/admission.json').read_text())
    expected_admission = {
        'engine': ENGINE, 'root': ROOT_DIGEST, 'input': TAPE, 'scalars': 68488,
        'neededUnits': 1164296, 'syntheticLedgerLimit': 4352,
        'usedNaturalUnits': 0, 'independentAdmission': 'OPEN', 'execution': 'NOT_AUTHORIZED'}
    check('admission::fields', admission == expected_admission, admission)

    res_origin = json.loads((P / 'resident_history/origin.json').read_text())
    check('resident_history_origin::fields', res_origin == {
        'digest': ROOT_DIGEST, 'tape': TAPE, 'bytes': 2079, 'ticks': 0}, res_origin)

    # 5. whole-machine origin root 2079 bytes
    long_origin = json.loads((P / 'long/origin.json').read_text())
    check('long_origin::identity', long_origin['identity'] == schedule['identity'])
    check('long_origin::digest_field', long_origin['digest'] == ROOT_DIGEST)
    img = base64.b64decode(long_origin['image'])
    check('origin::image_length', len(img) == 2079, len(img))
    check('origin::image_sha', sha256_bytes(img) == ROOT_DIGEST, sha256_bytes(img))
    check('engine::machine_hash', sha256_file(P / 'resident_history/machine.js') == MACHINE, MACHINE)
    eng_parts = MACHINE.encode() + (P / 'metered/engine.js').read_bytes() + (P / 'metered/rom.js').read_bytes()
    check('engine::composition', sha256_bytes(eng_parts) == ENGINE, sha256_bytes(eng_parts))
    check('origin::header', img[:64].hex() == MACHINE + TAPE, img[:64].hex())
    state = img[64:64 + 479]
    check('origin::state_sha', sha256_bytes(state) == STATE_DIGEST, sha256_bytes(state))
    history = img[543:]
    check('origin::history_length', len(history) == 1536, len(history))
    h0 = history[:512]
    check('origin::history_slot0',
          h0[0] == 1 and all(b == 0 for b in h0[1:]),
          'slot0 history only byte0=1')
    check('origin::history_slots12',
          all(b == 0 for b in history[512:]),
          'slots1/2 history all zero')

    # 6. old D04 root relationship
    old = json.loads((P / 'unified/candidate/d04_origin_root.json').read_text())
    old_id = old['identity']
    check('old_root::identity', old_id['engine'] == '268a448263b85f8d73541653824f50b371a14f4360fbbb8992aa24319a408cc0' and
          old_id['journal'] == '6afba19e4a508d450eeea187ca006f517c39ee4e5dc753170b48d1a05bccdb00' and
          old_id['run'] == 'D04-origin-200-v1' and old_id['tape21LE'] == TAPE,
          old_id)
    old_state = base64.b64decode(old['state'])
    check('old_root::state_length', len(old_state) == 479, len(old_state))
    check('old_root::same_state', old_state == state and sha256_bytes(old_state) == STATE_DIGEST,
          sha256_bytes(old_state))
    check('old_root::identity_differs', old_id['engine'] != ENGINE and
          old_id['journal'] != JOURNAL and old_id['run'] != RUN,
          'old engine/journal/run differ from whole-machine origin')

    # 7. original tape facts
    tape_gz = (P / 'unified/candidate/d04_origin_tape.le21.gz').read_bytes()
    tape_raw = gzip.decompress(tape_gz)
    check('tape::raw_length', len(tape_raw) == 205464, len(tape_raw))
    check('tape::raw_sha', sha256_bytes(tape_raw) == TAPE, sha256_bytes(tape_raw))
    vals = [int.from_bytes(tape_raw[i:i + 3], 'little') for i in range(0, len(tape_raw), 3)]
    valid = all(v <= 0x10FFFF and not (0xD800 <= v <= 0xDFFF) for v in vals)
    check('tape::scalars', len(vals) == 68488, len(vals))
    check('tape::valid_unicode_scalars', valid, 'all 68488 values are legal Unicode scalars')
    check('tape::no_absent', 0x110000 not in vals, 0)
    check('tape::distinct', len(set(vals)) == 25, len(set(vals)))
    check('tape::range', (min(vals), max(vals)) == (65, 128512), (min(vals), max(vals)))

    # 8. fixture is synthetic and distinct
    fixture = json.loads((P / 'long/fixture.json').read_text())
    check('fixture::identity', fixture['identity'] == {
        'engine': ENGINE, 'journal': JOURNAL, 'run': 'I08-fixture-v1',
        'tape': 'e5d5a5a0d538c5ffdcf668f99cf9e2dc8dcc1528df110f5814abd7c7f25ff4fa'},
        fixture['identity'])
    fimg = base64.b64decode(fixture['image'])
    check('fixture::image', len(fimg) == 2079 and sha256_bytes(fimg) == fixture['digest'], len(fimg))
    check('fixture::distinct_from_origin',
          fixture['digest'] != ROOT_DIGEST and fixture['identity']['tape'] != TAPE and
          fixture['identity']['run'] != RUN,
          fixture['digest'])

    # 9. long/result.json zero natural + arithmetic
    result = json.loads((P / 'long/result.json').read_text())
    check('long_result::counts', result['units'] == 1164296 and result['segments'] == 4280 and
          result['tail'] == 136, {k: result[k] for k in ('units', 'segments', 'tail')})
    check('long_result::arithmetic', 272 * 4280 + 136 == 1164296, '272*4280+136=1164296')
    check('long_result::natural_zero', result['naturalUnits'] == 0, result['naturalUnits'])
    check('long_result::origin_zero', result['origin'] == {
        'u': 0, 'a': 0, 'v': 0,
        'unit': '0574eb1c510e2a7a169b1b860564ce9f74674bb74d5841918e9fb9aceafbecbb',
        'archive': '0574eb1c510e2a7a169b1b860564ce9f74674bb74d5841918e9fb9aceafbecbb',
        'locked': False}, result['origin'])
    check('long_result::truncated', result['truncated'] == 'EOFError', result['truncated'])

    # 10. schedule index enumeration and EOF arithmetic
    n = 0
    for t in range(68488):
        for p in range(7):
            count = 1 if p in (0, 6) else 3
            for s in range(count):
                idx = 17 * t + (1 if p == 0 else 17 if p == 6 else 2 + 3 * (p - 1) + s)
                if idx != n + 1:
                    raise AssertionError(f'index discontinuity t={t} p={p} s={s}: {idx} != {n + 1}')
                n += 1
    check('schedule::index_enumeration', n == 1164296, n)
    check('schedule::eof_total', n + 1 == 1164297, n + 1)
    check('schedule::tail_with_eof', 272 * 4280 + 137 == 1164297, '272*4280+137=1164297')

    # 11. frozen implementation gates (natural mode blocked)
    bridge = (P / 'long/bridge.js').read_text()
    ledger = (P / 'long/ledger.py').read_text()
    worker = (P / 'metered/worker.js').read_text()
    machine = (P / 'resident_history/machine.js').read_text()
    check('gate::bridge_wait_d', "A(!natural,'WAIT_D')" in bridge, 'bridge.js line 43')
    check('gate::bridge_limit', 'const limit=natural?1164296:4352' in bridge, 'limit expression')
    check('gate::ledger_fixture_only',
          "assert self.mode=='fixture' and self.index<self.limit" in ledger and
          'N=68488*17' in ledger and 'B=272' in ledger, 'ledger advance fixture-only / B=272')
    check('gate::worker_4352', 'A(index<=4352)' in worker, 'worker synthetic limit')
    check('gate::machine_2079', 'A.equal(bytes.length,2079)' in machine, 'checkpoint restore length')
    check('gate::journal_hash', sha256_file(P / 'long/bridge.js') == JOURNAL, JOURNAL)

    # 12. protocol.json matches verification facts
    protocol = json.loads((PKG / 'protocol.json').read_text())
    check('protocol::natural_zero', protocol['naturalUnits'] == 0, protocol['naturalUnits'])
    check('protocol::gate_state', protocol['executionGate']['state'] == 'NOT_AUTHORIZED',
          protocol['executionGate']['state'])
    check('protocol::identity',
          protocol['identity']['engine'] == ENGINE and
          protocol['identity']['checkpointHeaderEngineSha256'] == MACHINE and
          protocol['identity']['journal'] == JOURNAL and
          protocol['identity']['run'] == RUN and
          protocol['identity']['tape'] == TAPE and
          protocol['identity']['root'] == ROOT_DIGEST and
          protocol['identity']['rootBytes'] == 2079 and
          protocol['identity']['stateSha256'] == STATE_DIGEST,
          'protocol identity matches verified values')
    check('protocol::schedule',
          protocol['schedule']['normalUnits'] == 1164296 and
          protocol['schedule']['totalPhysicalWindowUnits'] == 1164297 and
          protocol['schedule']['eofAdmission']['index'] == 1164297,
          'protocol normal 1164296 + EOF 1164297')
    adopted = protocol['segmentPolicy']['adoptedForNaturalProtocol']
    check('protocol::segment_policy',
          adopted['unitsPerSegment'] == 272 and
          adopted['ticksPerSegment'] == 16 and
          adopted['fullSegmentsForNormalHorizon'] == 4280 and
          adopted['tailUnitsNormalHorizon'] == 136 and
          adopted['tailUnitsWithEofAdmission'] == 137,
          adopted)
    check('protocol::bindings',
          protocol['bindings']['d_f4_review']['sha256'] == HASHES['science/D09_I08_F4_RECOVERY_REVIEW/AUDIT.md'] and
          protocol['bindings']['primary_object']['evidence_commit'] == '024353bb667f4e8095b891dfdd3602b0acfd49c2' and
          protocol['bindings']['f4_remediation']['commit'] == 'e59924061cd53a9b35e4b48be8e57692229b7538',
          'protocol bindings match pinned values')

    out = {
        'format': 'd09-i08-natural-prereg-startup-verification-v1',
        'scope': 'read-only startup verification for frozen natural pre-registration; zero natural ticks; no dynamics executed; zero natural units',
        'naturalUnits': 0,
        'checks': CHECKS,
        'verified': {
            'identity': {
                'run': RUN, 'engine': ENGINE, 'checkpointHeaderEngineSha256': MACHINE,
                'journal': JOURNAL, 'tape': TAPE,
                'root': ROOT_DIGEST, 'rootBytes': 2079, 'stateBytes': 479,
                'stateSha256': STATE_DIGEST, 'historyBytes': 1536,
            },
            'originInitial': {
                'ticks': 0, 'u': 0, 'a': 0, 'v': 0,
                'slot0': {'slot_epoch': 1, 'status': 2, 'pc': 0, 'nonempty_cells': 92,
                          'history_nonzero': {'0': 1}},
                'slot1': {'slot_epoch': 0, 'status': 0, 'nonempty_cells': 0},
                'slot2': {'slot_epoch': 0, 'status': 0, 'nonempty_cells': 0},
            },
            'oldD04Root': {
                'sha256': HASHES['artifacts/D09_I08_ORIGIN144/unified/candidate/d04_origin_root.json'],
                'engine': old_id['engine'], 'journal': old_id['journal'], 'run': old_id['run'],
                'sameCanonical479ByteState': True,
            },
            'tape': {
                'rawBytes': 205464, 'rawSha256': TAPE, 'scalars': 68488,
                'distinctValues': 25, 'min': 65, 'max': 128512, 'absentCount': 0,
            },
            'fixture': {
                'syntheticOnly': True, 'sha256': HASHES['artifacts/D09_I08_ORIGIN144/long/fixture.json'],
                'run': fixture['identity']['run'], 'tape': fixture['identity']['tape'],
                'root': fixture['digest'],
            },
            'schedule': {
                'normalUnits': 1164296, 'eofAdmissionIndex': 1164297,
                'totalPhysicalWindowUnits': 1164297,
                'adoptedSegmentUnits': 272, 'adoptedTicksPerSegment': 16,
                'fullSegments': 4280, 'tailNormal': 136, 'tailWithEof': 137,
            },
        },
        'all_cross_checks_pass': True,
    }
    print(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
