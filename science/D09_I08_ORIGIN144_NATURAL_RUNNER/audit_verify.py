#!/usr/bin/env python3
"""D independent read-only verifier for the frozen derived natural runner
(artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE, frozen at commit
b6c1a8655e5db2e71bbb599edabd6fe9d42e2477, submitted to D at ee63e3b7).

Reads repository files only. Zero natural units; never sets
D09_NATURAL_AUTHORIZATION; never runs natural_runner.py run; never writes any
repository file. Synthetic exercises run only in temporary directories.
"""
import base64
import gzip
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

if not __debug__:
    raise RuntimeError('assertions required')

H = lambda b: hashlib.sha256(b).hexdigest()


def sha_file(p):
    return H(Path(p).read_bytes())


def load(p):
    return json.loads(Path(p).read_text())


def git(repo, *args, check=True):
    p = subprocess.run(['git', '-C', str(repo), *args], capture_output=True, text=True)
    if check and p.returncode != 0:
        raise AssertionError('git failed: ' + ' '.join(args) + ' :: ' + p.stderr)
    return p.stdout


CHECKS = {}


def check(name, condition, detail=''):
    if not condition:
        raise AssertionError(f'{name} failed: {detail}')
    CHECKS[name] = {'pass': True, 'detail': str(detail)}


ENGINE = '10c503609a61ca57a58d0f824d6472551289b343586d01a0bea3e8bd755459e0'
MACHINE = 'c21372a96d111d01d169c5c4db7f62de46b9aa43527e1508687fcf2e996815f7'
JOURNAL = '2cf7519b616f237f00b17b1f22b85324e070682676d48990fa2ebdbd698dfc35'
TAPE = '85d4f67ddd1a48f326b8fd38b3c4855cac41b8ca210f4bd9966347f3cf13cc11'
ROOT_DIGEST = '86926d72c434fb5a4b561583eb585027e05554fc067ef7c5e22a61cfcb5a1d13'
STATE_DIGEST = '5e1961e024929161750233df570891f879dd711ba21df3724894bf3b723b4304'
RUN = 'I08-origin-v1'
IDENTITY = {'engine': ENGINE, 'journal': JOURNAL, 'run': RUN, 'tape': TAPE}
FROZEN_LEDGER = '0ce70ae2686b7432e338c7814d3f00d633abb75d33476f5b6259d4c58169b18b'
DERIVED_BRIDGE = '30571af8429e9e798f50e8bae52bf6499a22e091ccfc9ab9664963d2ba4c8cd5'
DERIVED_LEDGER = '55c0c93e797a97dca916513b92613678a53153306bfa1fb4934a5b5072be9de3'
DERIVED_ENTRY = '834700dff95837cb9a1a1c762cb62b444f16c601f7e6ea760604dcadb1d4fe0e'
RUNNER_SHA = 'a78315563d93bdd6fd46137eb61915753fa833b0fad68da57eb9cc336b630b90'
VERIFY_FREEZE_SHA = '36d58d6b931d23526b792fa6f1cf2a415fac8f97f4a83b1002053368580371d5'
PROTOCOL_SHA = '312b07ffcb4a16e266652acbb7f862edccd3d7142298b23d45968965cd432f75'
STARTUP_VERIFIED_SHA = '193d81cdb620124f4e44b5fab04a721baa32d34aecc505cb9c1add00b1297b34'
OBSERVER_WORKER_SHA = 'e07edb3fb79ccd43112fa20e82d4c82a2c3779d2e93cc6c67d742c4776aa7a53'
OBSERVER_SPEC = 'I08-required-events-slots-receipt-v1'
FREEZE_JSON_SHA = '4426664071a0baaed7fcedbe8563b574886057812c305e1c48750a53e4742cf3'
VERIFIED_JSON_SHA = '117d90f67dfb5c1cbbdcd4ce3874970a705b4b7fd7bdb484817d8185a2d1b067'
SHA256SUMS_SHA = '3d971c8468ab7612930e630739b12775f65bda7b9ae21fca36bd971cb8e4681d'
FREEZE_MD_SHA = '28c89e5455688121afbb7ead03ca05edda7734ac4e00dc25d0b6104cdf7a7f36'
RESULT_MD_SHA = '9e40ab9432a560988b4a39ef13c2f720e82dbb6771345c42946b2839da0907f1'
FREEZE_COMMIT = 'b6c1a8655e5db2e71bbb599edabd6fe9d42e2477'
SUBMISSION_COMMIT = 'ee63e3b7c3a76f0690de341b639c665a292e10f0'

FROZEN_PINS = {
    'artifacts/D09_I08_ORIGIN144/long/bridge.js': JOURNAL,
    'artifacts/D09_I08_ORIGIN144/long/ledger.py': FROZEN_LEDGER,
    'artifacts/D09_I08_ORIGIN144/long/origin.json': '1b2d796ad71c8c41c853bf10517dc5960c9cf271fea2dfa8612af8b56dd043a0',
    'artifacts/D09_I08_ORIGIN144/long/fixture.json': '591586ca88f731899a7fed4f35db47bfa38eac364f0d3c4d3917270e38e7ac9b',
    'artifacts/D09_I08_ORIGIN144/long/schedule.json': '509659e4554ef03931ce650a60ac9cd9f15d9776bf970538ab72cd9e2b83953f',
    'artifacts/D09_I08_ORIGIN144/long/result.json': '444c50e29f639620f5228202aec50bcbb332f4009437a982533c19828d2452e7',
    'artifacts/D09_I08_ORIGIN144/metered/admission.json': 'b2b832d0a7bdc0f9c1b43b729c5e28715fea7c595edfe7b789135ffc0acbccbb',
    'artifacts/D09_I08_ORIGIN144/metered/worker.js': OBSERVER_WORKER_SHA,
    'artifacts/D09_I08_ORIGIN144/metered/engine.js': '2117660720847ded02588eeabd4074445cc4d94dfc791c90fc459fc04e77b5e6',
    'artifacts/D09_I08_ORIGIN144/metered/rom.js': 'ca5731490d8b80469c89797914ec15d58048a80f0bcad088abec27da7ea42802',
    'artifacts/D09_I08_ORIGIN144/resident_history/machine.js': MACHINE,
    'artifacts/D09_I08_ORIGIN144/resident_history/origin.json': '54a1d595517b0f22a398d2a4ccf96b6030f1427a019361a8df50d05e611a817f',
    'artifacts/D09_I08_ORIGIN144/unified/candidate/d04_origin_tape.le21.gz': 'cdee7601150cea51c5c996023358e69bcc61d29b44c791420303b0a86c24a5cd',
    'artifacts/D09_I08_ORIGIN144/unified/candidate/d04_origin_root.json': 'a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636',
    'artifacts/D09_I08_ORIGIN144_NATURAL_PREREG/protocol.json': PROTOCOL_SHA,
    'artifacts/D09_I08_ORIGIN144_NATURAL_PREREG/startup_verified.json': STARTUP_VERIFIED_SHA,
    'engineering/d09/authority.py': 'b7a63ddef61466e1ef6979e5598d7509da853783434f72f4fa3509043cba10a0',
    'design/d04_resume.js': 'adb07df2200fd324073da9f4cc47614aae04ad75e3d935977ad4d352ee9eda7c',
    'design/d04_word.js': 'c618a8dac42a8499528f3dd562579797b20efe62eb17f93349175560cf2af9a2',
    'design/d04_isa_rom.js': '7e979e2e46bce0216c4a757d3c177eada8497349d5efddaa830447e527dcf38e',
    'design/d04_composition.js': '2e2a3a28e2357d8c579a6a0683c255c8a86b3570ca084011600861bcef382ff9',
    'design/d04_stream_archive.py': 'c3b5ebbbf4ae0ac0f5f8c2577a1a66b124d7812815f633d870e7bb1c673f4586',
}

BRIDGE_PATCHES = [
    ('const limit=natural?1164296:4352',
     'const limit=natural?1164297:4352'),
    (' A.equal(n,limit);console.log(JSON.stringify({n,identity,root:root.digest}));process.exit(0)',
     ' A.equal(n,1164296);A.equal(indexOf(68488,0,0),limit);console.log(JSON.stringify({n,identity,root:root.digest,eofAdmission:limit}));process.exit(0)'),
    (' // Origin is connected for restore only. No natural transition before separate admission.\n'
     " A(!natural,'WAIT_D')",
     ' // Origin is connected for restore only. Natural transition requires explicit A authorization token.\n'
     " A(!natural||process.env.D09_NATURAL_AUTHORIZATION==='AUTHORIZED','NATURAL_AUTHORIZATION_REQUIRED')"),
]

LEDGER_PATCHES = [
    ("self.limit=N if mode=='origin' else 4352",
     "self.limit=N+1 if mode=='origin' else 4352"),
    ("self.p=subprocess.Popen(['node',here/'bridge.js',mode],stdin=subprocess.PIPE,stdout=subprocess.PIPE)",
     "self.p=subprocess.Popen(['node',os.environ['D09_DERIVED_BRIDGE_ENTRY'],mode],stdin=subprocess.PIPE,stdout=subprocess.PIPE)"),
    ("assert self.mode=='fixture' and self.index<self.limit",
     "assert (self.mode=='fixture' or (self.mode=='origin' and os.environ.get('D09_NATURAL_AUTHORIZATION')=='AUTHORIZED')) and self.index<self.limit"),
]


def probe_bridge(cmd, env):
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True, env=env)
    first = p.stdout.readline()
    root = json.loads(first)
    request = json.dumps({'index': 1, 'prior': root, 'prev': '0' * 64},
                         separators=(',', ':')) + '\n'
    out, err = p.communicate(request, timeout=120)
    return root, first, p.returncode, out, err


def main(repo):
    repo = Path(repo).resolve()
    PKG = repo / 'artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE'
    SUB = repo / 'artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_D_SUBMISSION'
    P = repo / 'artifacts/D09_I08_ORIGIN144'
    PREREG = repo / 'artifacts/D09_I08_ORIGIN144_NATURAL_PREREG'
    DESIGN = repo / 'design'
    out = {}

    # ---- commit binding --------------------------------------------------
    head = git(repo, 'rev-parse', 'HEAD').strip()
    for c in (FREEZE_COMMIT, SUBMISSION_COMMIT):
        git(repo, 'cat-file', '-e', c + '^{commit}')
        git(repo, 'merge-base', '--is-ancestor', c, 'HEAD')
    changed_pkg = git(repo, 'diff', '--name-only', FREEZE_COMMIT, 'HEAD', '--',
                      'artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE').splitlines()
    check('commit::freeze_package_unchanged_since_freeze',
          changed_pkg == [], changed_pkg)
    changed_prereg = git(repo, 'diff', '--name-only', FREEZE_COMMIT, 'HEAD', '--',
                         'artifacts/D09_I08_ORIGIN144_NATURAL_PREREG').splitlines()
    check('commit::prereg_unchanged_since_freeze', changed_prereg == [], changed_prereg)
    status_lines = [l for l in git(repo, 'show', '--name-status', '--format=',
                                   SUBMISSION_COMMIT).splitlines() if l.strip()]
    added = sorted(l.split('\t', 1)[1] for l in status_lines if l.startswith('A\t'))
    modified = sorted(l.split('\t', 1)[1] for l in status_lines if l.startswith('M\t'))
    check('commit::submission_added_files',
          added == ['artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_D_SUBMISSION/D_SUBMISSION.md',
                    'artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_D_SUBMISSION/submission.json'],
          added)
    check('commit::submission_modified_files',
          modified == ['CURRENT.md', 'artifacts/D09_I08_ORIGIN144/HANDOFF.md'],
          modified)
    check('commit::submission_commit_binding',
          SUBMISSION_COMMIT in git(repo, 'log', '--format=%H', '--',
                                   'artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_D_SUBMISSION'),
          SUBMISSION_COMMIT)
    out['commit_binding'] = {
        'head': head,
        'freeze_commit': FREEZE_COMMIT,
        'submission_commit': SUBMISSION_COMMIT,
        'submission_added_files': added,
        'submission_modified_files': modified,
        'freeze_package_unchanged_since_freeze': True,
    }

    # ---- submission & package integrity ---------------------------------
    sub = load(SUB / 'submission.json')
    sub_doc_sha = sha_file(SUB / 'D_SUBMISSION.md')
    check('submission::doc_sha', sub['submissionDocument']['sha256'] == sub_doc_sha,
          sub_doc_sha)
    check('submission::target_commit', sub['auditObject']['freezeCommit'] == FREEZE_COMMIT,
          sub['auditObject']['freezeCommit'])
    check('submission::zero_state',
          sub['state_at_submission'] == {
              'naturalUnits': 0, 'originRootAdvancement': 0,
              'execution': 'NOT_AUTHORIZED',
              'auditStatus': 'UNAUDITED_PENDING_INDEPENDENT_D_AUDIT'},
          sub['state_at_submission'])
    pkg_hashes = sub['auditObject']['packageFilesSha256']
    for name, expected in pkg_hashes.items():
        check(f'submission::package_hash::{name}',
              sha_file(PKG / name) == expected, expected)
    sums = {}
    for line in (PKG / 'SHA256SUMS').read_text().splitlines():
        if not line.strip():
            continue
        digest, name = line.split(None, 1)
        sums[name.strip()] = digest
    actual_files = sorted(p.name for p in PKG.iterdir() if p.is_file())
    check('package::file_set',
          sorted(list(sums) + ['SHA256SUMS']) == actual_files,
          actual_files)
    for name, expected in sums.items():
        check(f'package::sha256sums::{name}',
              sha_file(PKG / name) == expected, expected)
    check('package::fixed_doc_hashes',
          sha_file(PKG / 'freeze.json') == FREEZE_JSON_SHA and
          sha_file(PKG / 'verified.json') == VERIFIED_JSON_SHA and
          sha_file(PKG / 'SHA256SUMS') == SHA256SUMS_SHA and
          sha_file(PKG / 'FREEZE.md') == FREEZE_MD_SHA and
          sha_file(PKG / 'RESULT.md') == RESULT_MD_SHA and
          sha_file(PKG / 'verify_freeze.py') == VERIFY_FREEZE_SHA and
          sha_file(PKG / 'natural_runner.py') == RUNNER_SHA and
          sha_file(PKG / 'derived_bridge.source.js') == DERIVED_BRIDGE and
          sha_file(PKG / 'derived_ledger.source.py') == DERIVED_LEDGER and
          sha_file(PKG / 'derived_bridge_entry.js') == DERIVED_ENTRY,
          'fixed package hashes match submission')
    freeze = load(PKG / 'freeze.json')
    check('freeze::status',
          freeze['format'] == 'd09-i08-natural-runner-freeze-v1' and
          freeze['status'] == 'FROZEN_PENDING_INDEPENDENT_D_AUDIT' and
          freeze['auditStatus'] == 'UNAUDITED_PENDING_INDEPENDENT_D_AUDIT' and
          freeze['naturalUnits'] == 0 and freeze['originRootAdvancement'] == 0 and
          freeze['execution'] == 'NOT_AUTHORIZED',
          {k: freeze[k] for k in ('status', 'auditStatus', 'naturalUnits',
                                  'originRootAdvancement', 'execution')})
    check('freeze::identity_root',
          freeze['identity'] == IDENTITY and freeze['root'] == ROOT_DIGEST and
          freeze['rootBytes'] == 2079 and freeze['stateSha256'] == STATE_DIGEST,
          {'root': freeze['root'], 'rootBytes': freeze['rootBytes']})
    derived_files = freeze['derivedFiles']
    check('freeze::derived_files_set',
          sorted(derived_files) == sorted([
              'FREEZE.md', 'RESULT.md', 'derived_bridge.source.js',
              'derived_bridge_entry.js', 'derived_ledger.source.py',
              'natural_runner.py', 'verify_freeze.py']),
          sorted(derived_files))
    for name, expected in derived_files.items():
        check(f'freeze::derived_file_hash::{name}',
              sha_file(PKG / name) == expected, expected)
    dh = freeze['derivedHashes']
    check('freeze::derived_hashes',
          dh == {
              'frozenBridgeSha256': JOURNAL,
              'frozenLedgerSha256': FROZEN_LEDGER,
              'derivedBridgeSourceSha256': DERIVED_BRIDGE,
              'derivedLedgerSourceSha256': DERIVED_LEDGER,
              'derivedBridgeEntrySha256': DERIVED_ENTRY,
              'naturalRunnerSha256': RUNNER_SHA,
              'verifyFreezeSha256': VERIFY_FREEZE_SHA,
              'protocolJsonSha256': PROTOCOL_SHA,
              'startupVerifiedJsonSha256': STARTUP_VERIFIED_SHA},
          dh)
    check('freeze::declarative_gates',
          freeze['portMarkerFallback']['id'] == 'F4-PORT-FALLBACK-BOUNDED-ACCEPTANCE' and
          freeze['authorizationGate']['issuer'] == 'A' and
          freeze['authorizationGate']['decision'] == 'EXECUTION_AUTHORIZED' and
          len(freeze['prohibitions']) == 5 and
          len(freeze['nextGates']) == 4,
          'prohibitions/nextGates/portMarkerFallback/authorizationGate present')
    out['package_integrity'] = {
        'submission_doc_sha256': sub_doc_sha,
        'freeze_json_sha256': FREEZE_JSON_SHA,
        'verified_json_sha256': VERIFIED_JSON_SHA,
        'sha256sums_sha256': SHA256SUMS_SHA,
        'package_files_checked': len(pkg_hashes),
        'derived_files_checked': len(derived_files),
    }

    # ---- frozen pins & blockers intact ----------------------------------
    for rel, expected in FROZEN_PINS.items():
        check(f'frozen_pin::{rel}', sha_file(repo / rel) == expected, expected)
    frozen_bridge = (P / 'long/bridge.js').read_text()
    frozen_ledger = (P / 'long/ledger.py').read_text()
    frozen_worker = (P / 'metered/worker.js').read_text()
    check('frozen::bridge_blockers',
          "const limit=natural?1164296:4352" in frozen_bridge and
          "A(!natural,'WAIT_D')" in frozen_bridge,
          'frozen bridge still natural-blocked at 1164296 / WAIT_D')
    check('frozen::ledger_blocker',
          "self.limit=N if mode=='origin' else 4352" in frozen_ledger and
          "assert self.mode=='fixture' and self.index<self.limit" in frozen_ledger,
          'frozen ledger origin is fixture-only')
    check('frozen::worker_4352', 'A(index<=4352)' in frozen_worker,
          'frozen worker synthetic limit unchanged')
    out['frozen_pins'] = {'pins_checked': len(FROZEN_PINS),
                          'frozen_blockers_intact': True}

    # ---- derived patch minimality ---------------------------------------
    bridge_out = frozen_bridge
    for i, (old, new) in enumerate(BRIDGE_PATCHES, 1):
        check(f'patch::bridge_old_once_{i}', frozen_bridge.count(old) == 1,
              frozen_bridge.count(old))
        bridge_out = bridge_out.replace(old, new)
    ledger_out = frozen_ledger
    for i, (old, new) in enumerate(LEDGER_PATCHES, 1):
        check(f'patch::ledger_old_once_{i}', frozen_ledger.count(old) == 1,
              frozen_ledger.count(old))
        ledger_out = ledger_out.replace(old, new)
    check('patch::derived_bridge_equals_frozen_plus_3',
          bridge_out.encode() == (PKG / 'derived_bridge.source.js').read_bytes() and
          H(bridge_out.encode()) == DERIVED_BRIDGE,
          DERIVED_BRIDGE)
    check('patch::derived_ledger_equals_frozen_plus_3',
          ledger_out.encode() == (PKG / 'derived_ledger.source.py').read_bytes() and
          H(ledger_out.encode()) == DERIVED_LEDGER,
          DERIVED_LEDGER)
    check('patch::manifest_patch_lists',
          freeze['derivedPatches']['bridge'] == [
              {'from': o, 'to': n} for o, n in BRIDGE_PATCHES] and
          freeze['derivedPatches']['ledger'] == [
              {'from': o, 'to': n} for o, n in LEDGER_PATCHES],
          'freeze.json derivedPatches equals 3+3 exact pairs')
    derived_bridge = (PKG / 'derived_bridge.source.js').read_text()
    derived_ledger = (PKG / 'derived_ledger.source.py').read_text()
    entry = (PKG / 'derived_bridge_entry.js').read_text()
    check('patch::derived_bridge_semantics',
          'const limit=natural?1164297:4352' in derived_bridge and
          'A.equal(indexOf(68488,0,0),limit)' in derived_bridge and
          "A(!natural||process.env.D09_NATURAL_AUTHORIZATION==='AUTHORIZED','NATURAL_AUTHORIZATION_REQUIRED')"
          in derived_bridge,
          'derived bridge natural limit/EOF check/token gate')
    check('patch::derived_ledger_semantics',
          "self.limit=N+1 if mode=='origin' else 4352" in derived_ledger and
          "os.environ['D09_DERIVED_BRIDGE_ENTRY']" in derived_ledger and
          "self.mode=='origin' and os.environ.get('D09_NATURAL_AUTHORIZATION')=='AUTHORIZED'"
          in derived_ledger,
          'derived ledger N+1/entry/token gate')
    check('patch::entry_binds_frozen_path',
          f"FROZEN_SHA='{JOURNAL}'" in entry and
          f"DERIVED_SHA='{DERIVED_BRIDGE}'" in entry and
          'm.filename=FROZEN' in entry and
          'm._compile(src,FROZEN)' in entry,
          'derived entry compiles derived source under frozen bridge filename')
    out['derived_patches'] = {
        'bridge_patches': len(BRIDGE_PATCHES),
        'ledger_patches': len(LEDGER_PATCHES),
        'derived_bridge_sha256': DERIVED_BRIDGE,
        'derived_ledger_sha256': DERIVED_LEDGER,
        'derived_entry_sha256': DERIVED_ENTRY,
        'frozen_bridge_sha256': JOURNAL,
        'frozen_ledger_sha256': FROZEN_LEDGER,
    }

    # ---- identity / origin root / tape / fixture ------------------------
    check('identity::machine_pin', sha_file(P / 'resident_history/machine.js') == MACHINE,
          MACHINE)
    eng_parts = (MACHINE.encode() + (P / 'metered/engine.js').read_bytes() +
                 (P / 'metered/rom.js').read_bytes())
    check('identity::engine_composition', H(eng_parts) == ENGINE, H(eng_parts))
    check('identity::journal', sha_file(P / 'long/bridge.js') == JOURNAL, JOURNAL)
    origin = load(P / 'long/origin.json')
    check('origin::identity', origin['identity'] == IDENTITY, origin['identity'])
    check('origin::digest', origin['digest'] == ROOT_DIGEST, origin['digest'])
    img = base64.b64decode(origin['image'])
    check('origin::length', len(img) == 2079, len(img))
    check('origin::digest_matches_image', H(img) == ROOT_DIGEST, H(img))
    check('origin::header', img[:64].hex() == MACHINE + TAPE, img[:64].hex())
    check('origin::state_sha', H(img[64:543]) == STATE_DIGEST, H(img[64:543]))
    hist = img[543:]
    check('origin::history', len(hist) == 1536 and hist[0] == 1 and
          all(b == 0 for b in hist[1:]), 'slot0 byte0=1; rest zero')

    contract = load(P / 'unified/candidate/D04_ARCHITECTURE_CONTRACT.json')

    def offsets(fields):
        out_ = {}
        pos = 0
        for f in fields:
            out_[f['name']] = (pos, f['bits'])
            pos += f['bits']
        return out_, pos

    f_off, slot_bits = offsets(contract['fields'])
    g_off, global_bits = offsets(contract['global_fields'])
    check('origin::layout', slot_bits == 387 and global_bits == 2665,
          {'slot_bits': slot_bits, 'global_bits': global_bits})
    val = int.from_bytes(img[64:543], 'little')
    check('origin::globals_zero', val & ((1 << global_bits) - 1) == 0,
          'all 2665 global bits zero')

    def sfield(base, name):
        off, width = f_off[name]
        return (val >> (base + off)) & ((1 << width) - 1)

    def nonempty(base):
        off, _ = f_off['payload']
        return sum(1 for k in range(92)
                   if ((val >> (base + off + 2 * k)) & 3) != 3)

    base0 = global_bits
    s0_rest = {k: sfield(base0, k) for k in
               ('pc', 'p0', 'p1', 'r0', 'r1', 'parent', 'child', 'fault', 'born_tick')}
    check('origin::slot0',
          sfield(base0, 'slot_epoch') == 1 and sfield(base0, 'status') == 2 and
          nonempty(base0) == 92 and all(v == 0 for v in s0_rest.values()),
          {'epoch': sfield(base0, 'slot_epoch'), 'status': sfield(base0, 'status'),
           'nonempty': nonempty(base0), 'rest': s0_rest})
    for j in (1, 2):
        base = global_bits + j * slot_bits
        check(f'origin::slot{j}',
              sfield(base, 'slot_epoch') == 0 and sfield(base, 'status') == 0 and
              nonempty(base) == 0,
              {'epoch': sfield(base, 'slot_epoch'),
               'status': sfield(base, 'status'), 'nonempty': nonempty(base)})

    tape_raw = gzip.decompress(
        (P / 'unified/candidate/d04_origin_tape.le21.gz').read_bytes())
    check('tape::length_hash', len(tape_raw) == 205464 and H(tape_raw) == TAPE,
          H(tape_raw))
    vals = [int.from_bytes(tape_raw[i:i + 3], 'little')
            for i in range(0, len(tape_raw), 3)]
    check('tape::scalars_valid',
          len(vals) == 68488 and
          all(0 <= v <= 0x10FFFF and not (0xD800 <= v <= 0xDFFF) for v in vals) and
          0x110000 not in vals,
          {'count': len(vals), 'distinct': len(set(vals)),
           'min': min(vals), 'max': max(vals)})
    check('tape::distinct_range', len(set(vals)) == 25 and min(vals) == 65 and
          max(vals) == 128512, (len(set(vals)), min(vals), max(vals)))

    fixture = load(P / 'long/fixture.json')
    check('fixture::distinct_from_origin',
          fixture['identity'] == {
              'engine': ENGINE, 'journal': JOURNAL, 'run': 'I08-fixture-v1',
              'tape': 'e5d5a5a0d538c5ffdcf668f99cf9e2dc8dcc1528df110f5814abd7c7f25ff4fa'} and
          fixture['digest'] == 'e823e277bcec547d8e177e049deecdf7c890c60d5af18478f136ae43a3f7f2ae' and
          fixture['digest'] != ROOT_DIGEST and fixture['identity']['tape'] != TAPE,
          fixture['digest'])
    out['identity_origin_tape'] = {
        'identity': IDENTITY,
        'root': ROOT_DIGEST,
        'root_bytes': 2079,
        'state_sha256': STATE_DIGEST,
        'origin_slot0': {'epoch': 1, 'status': 2, 'nonempty_cells': 92},
        'tape_scalars': 68488,
        'tape_raw_bytes': 205464,
        'tape_distinct': 25,
        'tape_min_max': [65, 128512],
        'fixture_distinct': True,
    }

    # ---- schedule --------------------------------------------------------
    n = 0
    for t in range(68488):
        for p in range(7):
            slots = 1 if p in (0, 6) else 3
            for s in range(slots):
                idx = 17 * t + (1 if p == 0 else 17 if p == 6 else 2 + 3 * (p - 1) + s)
                assert idx == n + 1, (t, p, s, idx, n + 1)
                n += 1
    check('schedule::enumeration', n == 1164296, n)
    check('schedule::eof_index',
          17 * 68488 + 1 == 1164297 == n + 1,
          {'eof_index': 17 * 68488 + 1})
    check('schedule::segments',
          272 * 4280 + 136 == 1164296 and 272 * 4280 + 137 == 1164297,
          {'B': 272, 'fullSegments': 4280, 'tailNormal': 136, 'tailWithEof': 137})
    out['schedule'] = {
        'normal_units': 1164296,
        'eof_admission_index': 1164297,
        'physical_window_units': 1164297,
        'segment_units': 272,
        'full_segments': 4280,
        'tail_normal': 136,
        'tail_with_eof': 137,
    }

    # ---- derived bridge entry schedule (zero natural units) -------------
    env = os.environ.copy()
    env.pop('D09_NATURAL_AUTHORIZATION', None)
    env['M5_DESIGN'] = str(DESIGN)
    r = subprocess.run(['node', str(PKG / 'derived_bridge_entry.js'), 'origin', 'schedule'],
                       capture_output=True, text=True, env=env, timeout=180)
    check('derived_entry::schedule_rc', r.returncode == 0, r.stderr[-300:])
    sched = json.loads(r.stdout)
    check('derived_entry::schedule_fields',
          sched.get('n') == 1164296 and sched.get('eofAdmission') == 1164297 and
          sched.get('identity') == IDENTITY and sched.get('root') == ROOT_DIGEST,
          sched)

    # ---- unauthorized gates (frozen bridge, derived bridge) -------------
    root_f, first_f, rc_f, _out_f, err_f = probe_bridge(
        ['node', str(P / 'long/bridge.js'), 'origin'], env)
    check('gate::frozen_bridge_root', root_f == origin, first_f.strip()[:120])
    check('gate::frozen_bridge_wait_d',
          rc_f != 0 and 'WAIT_D' in err_f,
          {'rc': rc_f, 'stderr_tail': err_f[-160:]})
    root_d, first_d, rc_d, _out_d, err_d = probe_bridge(
        ['node', str(PKG / 'derived_bridge_entry.js'), 'origin'], env)
    check('gate::derived_bridge_root', root_d == origin, first_d.strip()[:120])
    check('gate::derived_bridge_token_required',
          rc_d != 0 and 'NATURAL_AUTHORIZATION_REQUIRED' in err_d,
          {'rc': rc_d, 'stderr_tail': err_d[-160:]})
    check('gate::origin_file_unchanged_after_probes',
          sha_file(P / 'long/origin.json') == FROZEN_PINS[
              'artifacts/D09_I08_ORIGIN144/long/origin.json'],
          'origin.json unchanged')
    out['unauthorized_gates'] = {
        'frozen_bridge': {'returncode': rc_f, 'marker': 'WAIT_D'},
        'derived_bridge_no_token': {'returncode': rc_d,
                                    'marker': 'NATURAL_AUTHORIZATION_REQUIRED'},
        'origin_root_unchanged': True,
    }

    # ---- derived ledger origin startup & refusal in temp dir ------------
    os.environ['M5_DESIGN'] = str(DESIGN)
    os.environ['D09_DERIVED_BRIDGE_ENTRY'] = str(PKG / 'derived_bridge_entry.js')
    os.environ.pop('D09_NATURAL_AUTHORIZATION', None)
    ns = {'__name__': 'd09_i08_d_derived_ledger', '__file__': str(P / 'long/ledger.py')}
    exec(compile((PKG / 'derived_ledger.source.py').read_text(),
                 str(P / 'long/ledger.py'), 'exec'), ns)
    zero_state = {'u': 0, 'a': 0, 'v': 0,
                  'unit': '0574eb1c510e2a7a169b1b860564ce9f74674bb74d5841918e9fb9aceafbecbb',
                  'archive': '0574eb1c510e2a7a169b1b860564ce9f74674bb74d5841918e9fb9aceafbecbb',
                  'locked': False}
    with tempfile.TemporaryDirectory() as td:
        run = ns['Run'](Path(td), 'origin', True)
        try:
            check('ledger_origin::limit', run.limit == 1164297, run.limit)
            check('ledger_origin::root_and_index',
                  run.root == origin and run.index == 0,
                  {'index': run.index, 'root_matches': run.root == origin})
            check('ledger_origin::zero_state', run.l.state() == zero_state,
                  run.l.state())
            refused = False
            try:
                run.advance()
            except AssertionError:
                refused = True
            check('ledger_origin::advance_refused_without_token',
                  refused and run.index == 0,
                  {'refused': refused, 'index': run.index})
        finally:
            run.close()
    out['derived_ledger_origin'] = {
        'limit': 1164297,
        'zero_state': zero_state,
        'advance_refused_without_token': True,
        'origin_root_unchanged': True,
    }

    # ---- natural_runner CLI & authorization negatives --------------------
    r = subprocess.run([sys.executable, '-B', str(PKG / 'natural_runner.py'), 'check'],
                       capture_output=True, text=True, timeout=180)
    check('runner_cli::check_rc', r.returncode == 0, r.stderr[-300:])
    chk = json.loads(r.stdout)
    check('runner_cli::check_fields',
          chk.get('format') == 'd09-i08-natural-runner-check-v1' and
          chk.get('status') == 'DERIVED_RUNNER_PATCHES_OK' and
          chk.get('naturalUnits') == 0 and chk.get('originRootAdvancement') == 0 and
          chk.get('execution') == 'NOT_AUTHORIZED' and
          chk.get('freezeJsonSha256') == FREEZE_JSON_SHA and
          chk.get('derived') == {
              'bridgePatches': 3, 'ledgerPatches': 3,
              'derivedBridgeSha256': DERIVED_BRIDGE,
              'derivedLedgerSha256': DERIVED_LEDGER},
          chk)
    negatives = {}
    auth_cmd = [sys.executable, '-B', str(PKG / 'natural_runner.py'),
                'authorize-check']
    r = subprocess.run(auth_cmd + ['/nonexistent/D09_AUTH.json'],
                       capture_output=True, text=True, timeout=180)
    check('auth::missing_file_refused',
          r.returncode == 1 and 'authorization file missing' in r.stderr,
          {'rc': r.returncode, 'stderr': r.stderr.strip()[:160]})
    negatives['missing_file'] = r.stderr.strip()[:160]
    base_doc = {'format': 'd09-i08-natural-execution-authorization-v1',
                'issuer': 'A', 'decision': 'EXECUTION_AUTHORIZED',
                'issuedAt': 'not-issued', 'bindings': {}, 'scope': {},
                'hostPreflight': {}}
    variants = {
        'wrong_issuer': (dict(base_doc, issuer='B'), 'issuer must be A'),
        'wrong_decision': (dict(base_doc, decision='NOT_AUTHORIZED'),
                           'authorization decision'),
        'missing_issuedAt': ({k: v for k, v in base_doc.items() if k != 'issuedAt'},
                             'issuedAt required'),
        'empty_bindings': (base_doc, 'authorization binding mismatch'),
    }
    with tempfile.TemporaryDirectory() as td:
        for name, (doc, needle) in variants.items():
            path = Path(td) / (name + '.json')
            path.write_text(json.dumps(doc))
            r = subprocess.run(auth_cmd + [str(path)], capture_output=True,
                               text=True, timeout=180)
            check(f'auth::{name}_refused',
                  r.returncode == 1 and needle in r.stderr,
                  {'rc': r.returncode, 'stderr': r.stderr.strip()[:160]})
            negatives[name] = r.stderr.strip()[:160]

    runner_src = (PKG / 'natural_runner.py').read_text()
    check('runner_source::token_after_validation',
          runner_src.index('validate_authorization(auth_path)') <
          runner_src.index("os.environ['D09_NATURAL_AUTHORIZATION'] = 'AUTHORIZED'"),
          'token set only after validate_authorization')
    check('runner_source::token_cleared_in_finally',
          "os.environ.pop('D09_NATURAL_AUTHORIZATION', None)" in runner_src,
          'token popped in finally')
    check('runner_source::data_dir_guards',
          'data directory must not exist' in runner_src and
          'data directory must not be inside frozen primary artifacts' in runner_src and
          'data directory must not be inside freeze package' in runner_src,
          'fresh data dir outside frozen package and freeze package')
    check('runner_source::stopped_error',
          "summary['status'] = 'STOPPED_ERROR'" in runner_src and
          '_abort_run(run)' in runner_src,
          'failure preserved as STOPPED_ERROR; run aborted')
    check('runner_source::terminal_classification',
          all(k in runner_src for k in (
              'COMPLETED_EOF', 'STOPPED_TERMINAL_BEFORE_EOF',
              'MISSING_EOF_TERMINAL', 'STOPPED_EOF_ADMISSION_NON_EOF_TERMINAL')),
          'terminal classification branches present')
    check('runner_source::observer_binding',
          OBSERVER_WORKER_SHA in runner_src and OBSERVER_SPEC in runner_src and
          'I08-required-events-slots-receipt-v1' in runner_src,
          {'observerWorkerSha256': OBSERVER_WORKER_SHA, 'observerSpec': OBSERVER_SPEC})
    check('runner_source::authorization_fields',
          all(s in runner_src for s in (
              "'issuer'", "'decision'", 'EXECUTION_AUTHORIZED',
              'protocolSha256', 'startupVerifiedSha256', 'freezeJsonSha256',
              'derivedBridgeSourceSha256', 'derivedBridgeEntrySha256',
              'derivedLedgerSourceSha256', 'naturalRunnerSha256',
              "host.get('checkedBy') == 'A'", 'passed', 'reportSha256',
              'hostPreflight report outside repository')),
          'authorization document field validation present')
    out['runner_cli_and_auth'] = {
        'check_status': chk['status'],
        'check_naturalUnits': chk['naturalUnits'],
        'check_execution': chk['execution'],
        'negative_authorizations': negatives,
        'static_source_checks': {
            'token_set_after_validation': True,
            'token_cleared_in_finally': True,
            'data_dir_outside_frozen_and_package': True,
            'stopped_error_and_abort': True,
            'terminal_require_machine_ledger': True,
            'observer_worker_pin': OBSERVER_WORKER_SHA,
        },
    }

    # ---- port marker tally & d05 synthetic counts ------------------------
    events = [
        {'ordinal': 0, 'op': 'FETCH', 'slot': 0, 'pc': 1,
         'word': [0, 1, 0, 0], 'extended': True, 'arg': 1, 'result': 'advance'},
        {'ordinal': 1, 'op': 'FETCH', 'slot': 0, 'pc': 2,
         'word': [0, 2, 0, 0], 'extended': False, 'arg': 0, 'result': 'advance'},
        {'ordinal': 2, 'op': 'WRITE', 'slot': 0, 'j': 1, 'k': 2, 'old': 0, 'value': 1},
    ]
    triggers = [e for e in events
                if e.get('op') == 'FETCH' and e.get('extended') is True]
    by_op = {}
    for e in triggers:
        op = 3 * int(e['word'][0]) + int(e['word'][1])
        by_op[str(op)] = by_op.get(str(op), 0) + 1
    check('port_marker::synthetic_tally',
          len(triggers) == 1 and by_op == {'1': 1} and
          triggers[0]['pc'] == 1 and triggers[0]['slot'] == 0,
          {'triggers': len(triggers), 'by_op': by_op})
    d05_lines = d05_fetch = d05_ext = 0
    with gzip.open(P / 'metered/d05.jsonl.gz', 'rt') as handle:
        for line in handle:
            d05_lines += 1
            payload = json.loads(line)
            for ev in payload.get('events', []):
                if ev.get('op') == 'FETCH':
                    d05_fetch += 1
                    if ev.get('extended') is True:
                        d05_ext += 1
    check('port_marker::d05_zero_extended',
          d05_lines == 4352 and d05_fetch == 302 and d05_ext == 0,
          {'lines': d05_lines, 'fetch': d05_fetch, 'extendedTrue': d05_ext})
    out['port_markers'] = {
        'synthetic_tally': {'triggers': 1, 'by_op': by_op},
        'd05_synthetic': {'lines': d05_lines, 'fetch': d05_fetch,
                          'extendedTrue': d05_ext},
        'fallback_acceptance_id': 'F4-PORT-FALLBACK-BOUNDED-ACCEPTANCE',
    }

    # ---- synthetic 1-word tape EOF re-execution --------------------------
    vf_spec = importlib.util.spec_from_file_location(
        'd_audit_verify_freeze_snippet', PKG / 'verify_freeze.py')
    vf = importlib.util.module_from_spec(vf_spec)
    vf_spec.loader.exec_module(vf)
    synth_env = os.environ.copy()
    synth_env['M5_DESIGN'] = str(DESIGN)
    synth_env['D09_SYNTH_ROOT'] = str(repo)
    synth_env.pop('D09_NATURAL_AUTHORIZATION', None)
    r = subprocess.run(['node', '-'], input=vf.SYNTHETIC_EOF_JS,
                       capture_output=True, text=True, env=synth_env, timeout=180)
    check('synthetic_eof::rc', r.returncode == 0, r.stderr[-300:])
    eof = json.loads(r.stdout)
    units = eof['units']
    expected = [(0, 1, 0), (0, 1, 1), (0, 1, 2), (0, 2, 0), (0, 2, 1),
                (0, 2, 2), (0, 3, 0), (0, 3, 1), (0, 3, 2), (0, 4, 0),
                (0, 4, 1), (0, 4, 2), (0, 5, 0), (0, 5, 1), (0, 5, 2),
                (0, 6, 0), (1, 0, 0), (1, 7, 0)]
    check('synthetic_eof::progression',
          eof['tapeSha'] == '0f0f06e9528be639e4e6d55981aa56e2d0f9950acf1fe74295f735a39c0a3674' and
          eof['length'] == '1' and
          [(u['tick'], u['phase'], u['slot']) for u in units] == expected and
          all(u['terminal'] == 0 for u in units[:17]) and
          units[17]['terminal'] == 1,
          {'units': len(units), 'last': units[-1]})
    out['synthetic_eof'] = {
        'tape_sha256': eof['tapeSha'],
        'units': len(units),
        'final': units[-1],
        'scope': 'synthetic one-word tape only; not the natural tape',
    }

    # ---- verify_freeze.py recomputation ---------------------------------
    r = subprocess.run([sys.executable, '-B', str(PKG / 'verify_freeze.py')],
                       capture_output=True, timeout=600)
    check('verify_freeze::rc', r.returncode == 0, r.stderr[-300:].decode(errors='replace'))
    stored = (PKG / 'verified.json').read_bytes()
    check('verify_freeze::stdout_equals_verified_json',
          r.stdout == stored, H(r.stdout))
    fresh = json.loads(r.stdout)
    check('verify_freeze::91_checks',
          len(fresh['checks']) == 91 and all(v.get('pass') for v in fresh['checks'].values()) and
          fresh['all_cross_checks_pass'] is True,
          {'checks': len(fresh['checks'])})
    check('verify_freeze::zero_natural',
          fresh['naturalUnits'] == 0 and fresh['originRootAdvancement'] == 0 and
          fresh['execution'] == 'NOT_AUTHORIZED' and
          fresh['syntheticFixtureUnits'] == 4352,
          {k: fresh[k] for k in ('naturalUnits', 'originRootAdvancement',
                                 'execution', 'syntheticFixtureUnits')})
    clean = git(repo, 'status', '--porcelain', '--',
                'artifacts', 'design', 'engineering')
    check('readonly::no_repo_changes_from_verification', clean.strip() == '', clean)
    out['verify_freeze_recompute'] = {
        'checks': len(fresh['checks']),
        'all_cross_checks_pass': True,
        'stdout_sha256_equals_verified_json': True,
        'naturalUnits': 0,
        'originRootAdvancement': 0,
        'syntheticFixtureUnits': 4352,
        'repo_files_unchanged': True,
    }

    out['execution_gate_judgment'] = {
        'program_level_gate_verified': True,
        'in_program_bypass_found': False,
        'shell_operator_bypass_note': (
            'D09_NATURAL_AUTHORIZATION is a program/process-level switch. An operator '
            'with shell and repository write access can set the token directly or forge '
            'an authorization document (no cryptographic signature). This is explicitly '
            'declared in the submission; the gate is enforced at program level plus '
            'role/process discipline, not cryptographically against a shell-capable '
            'operator. D judges this satisfies the protocol execution gate within that '
            'explicit bounded scope; it is not a cryptographic enforcement claim.'),
        'natural_runner_run_not_executed': True,
        'natural_units': 0,
    }
    out['scope'] = ('D independent read-only audit verification of the frozen '
                    'derived natural runner; zero natural units; origin root not '
                    'advanced; synthetic fixtures only in temp directories; no '
                    'repository file modified by the verification.')
    out['checks'] = CHECKS
    out['all_cross_checks_pass'] = True
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]))
