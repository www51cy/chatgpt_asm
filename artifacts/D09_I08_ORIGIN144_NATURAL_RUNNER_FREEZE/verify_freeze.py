"""Read-only + synthetic-only verification for the frozen derived natural runner.

Zero natural units; the origin root is never advanced; no repository file is
modified. Synthetic fixture exercises run only in temporary directories.
Run: python3 -B artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE/verify_freeze.py
"""
import base64
import contextlib
import gzip
import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

PKG = Path(__file__).resolve().parent
ROOT = PKG.parents[1]
P = ROOT / 'artifacts' / 'D09_I08_ORIGIN144'
PREREG = ROOT / 'artifacts' / 'D09_I08_ORIGIN144_NATURAL_PREREG'
DESIGN = ROOT / 'design'
sys.path.insert(0, str(PKG))
import natural_runner as nr  # noqa: E402

ENGINE = nr.ENGINE
MACHINE = nr.MACHINE
JOURNAL = nr.JOURNAL
TAPE = nr.TAPE
ROOT_DIGEST = nr.ROOT_DIGEST
STATE_DIGEST = nr.STATE_DIGEST
RUN = nr.RUN

HASHES = {
    'artifacts/D09_I08_ORIGIN144/long/bridge.js': JOURNAL,
    'artifacts/D09_I08_ORIGIN144/long/ledger.py': nr.FROZEN_LEDGER_SHA,
    'artifacts/D09_I08_ORIGIN144/long/origin.json': '1b2d796ad71c8c41c853bf10517dc5960c9cf271fea2dfa8612af8b56dd043a0',
    'artifacts/D09_I08_ORIGIN144/long/fixture.json': '591586ca88f731899a7fed4f35db47bfa38eac364f0d3c4d3917270e38e7ac9b',
    'artifacts/D09_I08_ORIGIN144/long/schedule.json': '509659e4554ef03931ce650a60ac9cd9f15d9776bf970538ab72cd9e2b83953f',
    'artifacts/D09_I08_ORIGIN144/long/result.json': '444c50e29f639620f5228202aec50bcbb332f4009437a982533c19828d2452e7',
    'artifacts/D09_I08_ORIGIN144/metered/admission.json': 'b2b832d0a7bdc0f9c1b43b729c5e28715fea7c595edfe7b789135ffc0acbccbb',
    'artifacts/D09_I08_ORIGIN144/metered/worker.js': nr.OBSERVER_WORKER_SHA,
    'artifacts/D09_I08_ORIGIN144/metered/engine.js': '2117660720847ded02588eeabd4074445cc4d94dfc791c90fc459fc04e77b5e6',
    'artifacts/D09_I08_ORIGIN144/metered/rom.js': 'ca5731490d8b80469c89797914ec15d58048a80f0bcad088abec27da7ea42802',
    'artifacts/D09_I08_ORIGIN144/resident_history/machine.js': MACHINE,
    'artifacts/D09_I08_ORIGIN144/resident_history/origin.json': '54a1d595517b0f22a398d2a4ccf96b6030f1427a019361a8df50d05e611a817f',
    'artifacts/D09_I08_ORIGIN144/unified/candidate/d04_origin_tape.le21.gz': 'cdee7601150cea51c5c996023358e69bcc61d29b44c791420303b0a86c24a5cd',
    'artifacts/D09_I08_ORIGIN144/unified/candidate/d04_origin_root.json': 'a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636',
    'artifacts/D09_I08_ORIGIN144_NATURAL_PREREG/protocol.json': nr.PROTOCOL_SHA,
    'artifacts/D09_I08_ORIGIN144_NATURAL_PREREG/startup_verified.json': nr.STARTUP_VERIFIED_SHA,
    'engineering/d09/authority.py': 'b7a63ddef61466e1ef6979e5598d7509da853783434f72f4fa3509043cba10a0',
}
for name, sha in nr.DESIGN_PINS.items():
    HASHES[f'design/{name}'] = sha

CHECKS = {}


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    return sha256_bytes(Path(path).read_bytes())


def check(name, condition, detail=''):
    if not condition:
        raise AssertionError(f'{name} failed: {detail}')
    CHECKS[name] = {'pass': True, 'detail': str(detail)}


def node_env():
    env = os.environ.copy()
    env['M5_DESIGN'] = str(DESIGN)
    env.pop('D09_NATURAL_AUTHORIZATION', None)
    return env


SYNTHETIC_EOF_JS = r"""
'use strict'
const fs=require('fs'),path=require('path'),Module=require('module')
const ROOT=process.env.D09_SYNTH_ROOT
const FROZEN=path.join(ROOT,'artifacts/D09_I08_ORIGIN144')
const req=Module.createRequire(path.join(FROZEN,'long/bridge.js'))
;(function(require){
const A=require('node:assert/strict')
const {M,step,hash}=require('../metered/engine'),{D,H,R,restore,checkpoint}=M
const src=fs.readFileSync(FROZEN+'/metered/worker.js','utf8')
const start=src.indexOf(' let bus'),end=src.indexOf(' console.log(JSON.stringify({index')
const origin=JSON.parse(fs.readFileSync(FROZEN+'/long/origin.json','utf8'))
const img=Buffer.from(origin.image,'base64')
const a=R.unpack(img.subarray(64,543).toString('base64'),3)
const h=[0,1,2].map(i=>Buffer.from(img.subarray(543+512*i,543+512*(i+1))))
const c={C:3,t:R.tape([65])}
const packet=cp=>({identity:{engine:hash,journal:'synthetic',run:'synthetic',tape:c.t.sha},image:cp.bytes.toString('base64'),digest:cp.digest})
const observe=eval('(a,t,phase,slot)=>{\n'+src.slice(start,end)+'return {state,events,y}}')
let st={a,h}
const outs=[]
for(let k=0;k<18;k++){
  const t=Number(D.gf(st.a,'tick_cursor')),phase=Number(D.gf(st.a,'phase')),slot=Number(D.gf(st.a,'slot_cursor'))
  const {y}=observe(st,t,phase,slot)
  st=y
  checkpoint(st,c)
  outs.push({k:k+1,tick:Number(D.gf(st.a,'tick_cursor')),phase:Number(D.gf(st.a,'phase')),slot:Number(D.gf(st.a,'slot_cursor')),terminal:Number(D.gf(st.a,'terminal'))})
}
console.log(JSON.stringify({tapeSha:c.t.sha,length:String(c.t.length),units:outs}))
})(req)
"""


def probe_bridge(cmd, env):
    process = subprocess.Popen(
        cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True, env=env)
    first = process.stdout.readline()
    root = json.loads(first)
    request = json.dumps(
        {'index': 1, 'prior': root, 'prev': '0' * 64},
        separators=(',', ':')) + '\n'
    stdout, stderr = process.communicate(request, timeout=120)
    return root, first, process.returncode, stdout, stderr


def main():
    # 1. pinned file hashes (frozen primary artifacts, prereg, design pins)
    for rel, expected in HASHES.items():
        actual = sha256_file(ROOT / rel)
        check(f'file_sha256::{rel}', actual == expected, actual)

    # 2. freeze manifest and all derived file hashes
    manifest, manifest_sha = nr.check_freeze_manifest()
    check('freeze::format',
          manifest.get('format') == 'd09-i08-natural-runner-freeze-v1',
          manifest.get('format'))
    check('freeze::status',
          manifest.get('status') == 'FROZEN_PENDING_INDEPENDENT_D_AUDIT' and
          manifest.get('auditStatus') == 'UNAUDITED_PENDING_INDEPENDENT_D_AUDIT',
          manifest.get('status'))
    check('freeze::zero_natural',
          manifest.get('naturalUnits') == 0 and
          manifest.get('originRootAdvancement') == 0,
          'naturalUnits=0 originRootAdvancement=0')
    check('freeze::execution_gate',
          manifest.get('execution') == 'NOT_AUTHORIZED',
          manifest.get('execution'))
    check('freeze::identity', manifest.get('identity') == nr.IDENTITY,
          'freeze identity matches frozen protocol')
    check('freeze::root', manifest.get('root') == ROOT_DIGEST,
          manifest.get('root'))
    check('freeze::derived_files',
          sorted(manifest['derivedFiles'].keys()) == sorted([
              'FREEZE.md', 'RESULT.md', 'derived_bridge.source.js',
              'derived_bridge_entry.js', 'derived_ledger.source.py',
              'natural_runner.py', 'verify_freeze.py']),
          sorted(manifest['derivedFiles'].keys()))

    # 3. derived sources: frozen + exact 3+3 patches, frozen gates untouched
    derived = nr.check_derived_sources()
    check('derived::patch_counts',
          derived['bridgePatches'] == 3 and derived['ledgerPatches'] == 3,
          derived)
    check('derived::hashes',
          derived['derivedBridgeSha256'] == nr.DERIVED_BRIDGE_SHA and
          derived['derivedLedgerSha256'] == nr.DERIVED_LEDGER_SHA,
          derived)
    derived_bridge = (PKG / 'derived_bridge.source.js').read_text()
    derived_ledger = (PKG / 'derived_ledger.source.py').read_text()
    entry = (PKG / 'derived_bridge_entry.js').read_text()
    frozen_bridge = (P / 'long/bridge.js').read_text()
    frozen_ledger = (P / 'long/ledger.py').read_text()
    check('derived::bridge_eof_limit',
          'const limit=natural?1164297:4352' in derived_bridge and
          'A.equal(indexOf(68488,0,0),limit)' in derived_bridge,
          'derived bridge natural limit 1164297')
    check('derived::ledger_eof_limit',
          "self.limit=N+1 if mode=='origin' else 4352" in derived_ledger,
          'derived ledger origin limit N+1')
    check('derived::bridge_auth_token',
          "A(!natural||process.env.D09_NATURAL_AUTHORIZATION==='AUTHORIZED','NATURAL_AUTHORIZATION_REQUIRED')"
          in derived_bridge,
          'derived bridge requires A token for natural mode')
    check('derived::ledger_auth_token',
          "self.mode=='fixture' or (self.mode=='origin' and os.environ.get('D09_NATURAL_AUTHORIZATION')=='AUTHORIZED')"
          in derived_ledger,
          'derived ledger requires A token for natural origin advance')
    check('derived::entry_bindings',
          "FROZEN_SHA='2cf7519b616f237f00b17b1f22b85324e070682676d48990fa2ebdbd698dfc35'" in entry and
          "DERIVED_SHA='30571af8429e9e798f50e8bae52bf6499a22e091ccfc9ab9664963d2ba4c8cd5'" in entry and
          'm._compile(src,FROZEN)' in entry,
          'derived bridge entry compiles derived source under frozen path')
    check('frozen::bridge_wait_d',
          "A(!natural,'WAIT_D')" in frozen_bridge and
          'const limit=natural?1164296:4352' in frozen_bridge,
          'frozen bridge remains natural-blocked at 1164296')
    check('frozen::ledger_fixture_only',
          "assert self.mode=='fixture' and self.index<self.limit" in frozen_ledger and
          "self.limit=N if mode=='origin' else 4352" in frozen_ledger,
          'frozen ledger origin advance remains fixture-only')
    check('frozen::worker_4352',
          'A(index<=4352)' in (P / 'metered/worker.js').read_text(),
          'frozen worker synthetic limit unchanged')

    # 4. identity composition and origin root / initial state
    eng_parts = MACHINE.encode() + (P / 'metered/engine.js').read_bytes() + \
        (P / 'metered/rom.js').read_bytes()
    check('identity::engine_composition', sha256_bytes(eng_parts) == ENGINE,
          sha256_bytes(eng_parts))
    check('identity::journal', sha256_file(P / 'long/bridge.js') == JOURNAL, JOURNAL)
    origin = json.loads((P / 'long/origin.json').read_text())
    check('origin::identity', origin['identity'] == nr.IDENTITY, origin['identity'])
    check('origin::digest', origin['digest'] == ROOT_DIGEST, origin['digest'])
    img = base64.b64decode(origin['image'])
    check('origin::image_length', len(img) == 2079, len(img))
    check('origin::image_sha', sha256_bytes(img) == ROOT_DIGEST, sha256_bytes(img))
    check('origin::header', img[:64].hex() == MACHINE + TAPE, img[:64].hex())
    check('origin::state_sha', sha256_bytes(img[64:543]) == STATE_DIGEST,
          sha256_bytes(img[64:543]))
    history = img[543:]
    check('origin::history_slot0',
          len(history) == 1536 and history[:512][0] == 1 and
          all(b == 0 for b in history[1:]),
          'slot0 byte0=1; slots1/2 zero')
    decoded = nr.decode_state(origin['image'])
    global_names = ('phase', 'tick_cursor', 'input_scalar', 'slot_cursor',
                    'work_remaining', 'terminal', 'occupied_at_start_mask',
                    'active_mask')
    check('origin::globals_zero',
          all(decoded[k] == 0 for k in global_names) and decoded['scratch_zero'],
          {k: decoded[k] for k in global_names})
    s0 = decoded['slots'][0]
    check('origin::slot0',
          s0['slot_epoch'] == 1 and s0['status'] == 2 and
          s0['nonempty_cells'] == 92 and
          all(s0[k] == 0 for k in
              ('pc', 'p0', 'p1', 'r0', 'r1', 'parent', 'child', 'fault', 'born_tick')),
          s0)
    for j in (1, 2):
        sj = decoded['slots'][j]
        check(f'origin::slot{j}',
              sj['slot_epoch'] == 0 and sj['status'] == 0 and
              sj['nonempty_cells'] == 0,
              sj)

    # 5. original tape identity (unchanged natural input)
    tape_raw = gzip.decompress(
        (P / 'unified/candidate/d04_origin_tape.le21.gz').read_bytes())
    check('tape::raw_length', len(tape_raw) == 205464, len(tape_raw))
    check('tape::raw_sha', sha256_bytes(tape_raw) == TAPE, sha256_bytes(tape_raw))
    vals = [int.from_bytes(tape_raw[i:i + 3], 'little')
            for i in range(0, len(tape_raw), 3)]
    check('tape::scalars', len(vals) == 68488, len(vals))
    check('tape::valid_unicode',
          all(v <= 0x10FFFF and not (0xD800 <= v <= 0xDFFF) for v in vals),
          'all scalars legal Unicode')
    check('tape::no_absent', 0x110000 not in vals, 0)
    check('tape::distinct', len(set(vals)) == 25, len(set(vals)))
    check('tape::range', (min(vals), max(vals)) == (65, 128512),
          (min(vals), max(vals)))

    # 6. synthetic fixture remains distinct from natural origin
    fixture = json.loads((P / 'long/fixture.json').read_text())
    check('fixture::identity',
          fixture['identity'] == {
              'engine': ENGINE, 'journal': JOURNAL, 'run': 'I08-fixture-v1',
              'tape': 'e5d5a5a0d538c5ffdcf668f99cf9e2dc8dcc1528df110f5814abd7c7f25ff4fa'},
          fixture['identity'])
    check('fixture::distinct',
          fixture['digest'] != ROOT_DIGEST and
          fixture['digest'] == 'e823e277bcec547d8e177e049deecdf7c890c60d5af18478f136ae43a3f7f2ae' and
          fixture['identity']['tape'] != TAPE and fixture['identity']['run'] != RUN,
          fixture['digest'])

    # 7. protocol consistency and schedule arithmetic
    protocol = json.loads((PREREG / 'protocol.json').read_text())
    check('protocol::natural_zero',
          protocol['naturalUnits'] == 0 and
          protocol['executionGate']['state'] == 'NOT_AUTHORIZED',
          'protocol naturalUnits=0, executionGate NOT_AUTHORIZED')
    check('protocol::identity',
          protocol['identity']['engine'] == ENGINE and
          protocol['identity']['checkpointHeaderEngineSha256'] == MACHINE and
          protocol['identity']['journal'] == JOURNAL and
          protocol['identity']['run'] == RUN and
          protocol['identity']['tape'] == TAPE and
          protocol['identity']['root'] == ROOT_DIGEST,
          'protocol identity matches')
    check('protocol::schedule',
          protocol['schedule']['normalUnits'] == 1164296 and
          protocol['schedule']['totalPhysicalWindowUnits'] == 1164297 and
          protocol['schedule']['eofAdmission']['index'] == 1164297,
          'protocol schedule 1164296 + EOF at 1164297')
    n = 0
    for t in range(68488):
        for p in range(7):
            slots = 1 if p in (0, 6) else 3
            for s in range(slots):
                idx = 17 * t + (1 if p == 0 else 17 if p == 6
                                else 2 + 3 * (p - 1) + s)
                if idx != n + 1:
                    raise AssertionError(
                        f'schedule discontinuity t={t} p={p} s={s}: {idx} != {n + 1}')
                n += 1
    check('schedule::index_enumeration', n == 1164296, n)
    check('schedule::eof_index', n + 1 == nr.EOF_INDEX == 1164297, n + 1)
    check('schedule::segments',
          nr.SEGMENT_UNITS == 272 and 272 * 4280 + 136 == 1164296 and
          272 * 4280 + 137 == 1164297 and
          nr.FULL_SEGMENTS == 4280 and nr.TAIL_NORMAL == 136 and
          nr.TAIL_WITH_EOF == 137,
          'B=272; 4280 full segments; tail 136 normal / 137 with EOF')

    # 8. derived bridge entry: origin schedule through frozen path
    env = node_env()
    r = subprocess.run(
        ['node', str(PKG / 'derived_bridge_entry.js'), 'origin', 'schedule'],
        capture_output=True, text=True, env=env, timeout=120)
    check('derived_entry::schedule_rc', r.returncode == 0, r.stderr[-300:])
    sched = json.loads(r.stdout)
    check('derived_entry::schedule_fields',
          sched.get('n') == 1164296 and sched.get('eofAdmission') == 1164297 and
          sched.get('identity') == nr.IDENTITY and sched.get('root') == ROOT_DIGEST,
          sched)

    # 9. unauthorized natural gates: frozen and derived bridges refuse
    origin_obj = json.loads((P / 'long/origin.json').read_text())
    root, first, rc, out, err = probe_bridge(
        ['node', str(P / 'long/bridge.js'), 'origin'], env)
    check('gate::frozen_bridge_root', root == origin_obj, first.strip()[:120])
    check('gate::frozen_bridge_wait_d',
          rc != 0 and 'WAIT_D' in err,
          {'returncode': rc, 'stderr_tail': err[-200:]})
    root, first, rc, out, err = probe_bridge(
        ['node', str(PKG / 'derived_bridge_entry.js'), 'origin'], env)
    check('gate::derived_bridge_root', root == origin_obj, first.strip()[:120])
    check('gate::derived_bridge_requires_token',
          rc != 0 and 'NATURAL_AUTHORIZATION_REQUIRED' in err,
          {'returncode': rc, 'stderr_tail': err[-200:]})

    # 10. derived ledger origin startup in temp: limit 1164297, zero state, advance refused
    ns, _ = nr.load_derived_ledger()
    with tempfile.TemporaryDirectory() as td:
        origin_run = ns['Run'](Path(td), 'origin', True)
        try:
            check('ledger_origin::limit', origin_run.limit == 1164297,
                  origin_run.limit)
            check('ledger_origin::root', origin_run.root == origin_obj,
                  'root line equals long/origin.json')
            st = origin_run.l.state()
            check('ledger_origin::zero_state',
                  st == {'u': 0, 'a': 0, 'v': 0,
                         'unit': '0574eb1c510e2a7a169b1b860564ce9f74674bb74d5841918e9fb9aceafbecbb',
                         'archive': '0574eb1c510e2a7a169b1b860564ce9f74674bb74d5841918e9fb9aceafbecbb',
                         'locked': False},
                  st)
            refused = False
            try:
                origin_run.advance()
            except AssertionError:
                refused = True
            check('ledger_origin::advance_refused_without_token',
                  refused and origin_run.index == 0,
                  {'refused': refused, 'index': origin_run.index})
        finally:
            origin_run.close()

    # 11. natural_runner check CLI and authorization negative gates
    r = subprocess.run(
        [sys.executable, '-B', str(PKG / 'natural_runner.py'), 'check'],
        capture_output=True, text=True, timeout=120)
    check('runner_cli::check_rc', r.returncode == 0, r.stderr[-300:])
    check_out = json.loads(r.stdout)
    check('runner_cli::check_fields',
          check_out.get('format') == 'd09-i08-natural-runner-check-v1' and
          check_out.get('status') == 'DERIVED_RUNNER_PATCHES_OK' and
          check_out.get('naturalUnits') == 0 and
          check_out.get('originRootAdvancement') == 0 and
          check_out.get('execution') == 'NOT_AUTHORIZED' and
          check_out.get('freezeJsonSha256') == manifest_sha,
          {k: check_out.get(k) for k in (
              'status', 'naturalUnits', 'originRootAdvancement',
              'execution', 'freezeJsonSha256')})
    r = subprocess.run(
        [sys.executable, '-B', str(PKG / 'natural_runner.py'),
         'authorize-check', '/nonexistent/D09_AUTH.json'],
        capture_output=True, text=True, timeout=120)
    check('runner_cli::missing_authorization_refused',
          r.returncode == 1 and 'authorization file missing' in r.stderr,
          {'returncode': r.returncode, 'stderr': r.stderr.strip()[:160]})
    with tempfile.TemporaryDirectory() as td:
        forged = Path(td) / 'forged.json'
        forged.write_text(json.dumps({
            'format': nr.AUTH_FORMAT, 'issuer': 'A',
            'decision': 'EXECUTION_AUTHORIZED', 'issuedAt': 'not-issued',
            'bindings': {}, 'scope': {}}))
        refused = False
        try:
            nr.validate_authorization(forged)
        except RuntimeError:
            refused = True
        check('authorization::incomplete_forgery_refused', refused,
              'missing bindings rejected')

    # 12. synthetic fixture self-test through derived ledger (4352 synthetic units)
    cwd = os.getcwd()
    captured = io.StringIO()
    with tempfile.TemporaryDirectory() as td:
        os.chdir(td)
        try:
            with contextlib.redirect_stdout(captured):
                ns['test']()
        finally:
            os.chdir(cwd)
    fixture_test = json.loads(captured.getvalue())
    check('synthetic_ledger::arithmetic',
          fixture_test['segments'] == 4280 and fixture_test['tail'] == 136 and
          fixture_test['units'] == 1164296 and fixture_test['naturalUnits'] == 0,
          {k: fixture_test[k] for k in (
              'segments', 'tail', 'units', 'naturalUnits')})
    check('synthetic_ledger::interruptions',
          fixture_test['interruptions'] == [
              [48, 'pending'], [272, 'archive'], [3536, 'archive'],
              [3585, 'observation'], [4352, 'archive']],
          fixture_test['interruptions'])
    check('synthetic_ledger::origin_zero',
          fixture_test['origin'] == {
              'u': 0, 'a': 0, 'v': 0,
              'unit': '0574eb1c510e2a7a169b1b860564ce9f74674bb74d5841918e9fb9aceafbecbb',
              'archive': '0574eb1c510e2a7a169b1b860564ce9f74674bb74d5841918e9fb9aceafbecbb',
              'locked': False},
          fixture_test['origin'])
    check('synthetic_ledger::fixture_final',
          fixture_test['fixture'] == {
              'u': 4352, 'a': 4352, 'v': 8720,
              'unit': '9bc43238c9f34e07f04d603911527327a331270c90a6ef5aee444551457572e2',
              'archive': '6829ad90790017c385d59615cb53f788d5b88a4b07008a1e2772cbc348908ee4',
              'locked': False} and
          fixture_test['last'] ==
          'e6b88b1ba1791dd1759eeb29f4100eb8570d5237dab4a74354672ea564ec9ea1' and
          fixture_test['truncated'] == 'EOFError',
          {'fixture': fixture_test['fixture'],
           'last': fixture_test['last'],
           'truncated': fixture_test['truncated']})

    # 13. synthetic port-marker tally semantics and d05 zero extended events
    events = [
        {'ordinal': 0, 'op': 'FETCH', 'slot': 0, 'pc': 1, 'word': [0, 1, 0, 0],
         'extended': True, 'arg': 1, 'result': 'advance'},
        {'ordinal': 1, 'op': 'FETCH', 'slot': 0, 'pc': 2, 'word': [0, 2, 0, 0],
         'extended': False, 'arg': 0, 'result': 'advance'},
        {'ordinal': 2, 'op': 'WRITE', 'slot': 0, 'j': 1, 'k': 2, 'old': 0, 'value': 1},
    ]
    triggers, by_op = nr.tally_port_markers(events)
    check('port_marker::tally_synthetic',
          len(triggers) == 1 and by_op == {'1': 1} and
          triggers[0]['op'] == 1 and triggers[0]['pc'] == 1 and
          triggers[0]['slot'] == 0,
          {'triggers': triggers, 'by_op': by_op})
    with gzip.open(P / 'metered/d05.jsonl.gz', 'rt') as handle:
        d05_lines = 0
        d05_fetch = 0
        d05_extended = 0
        for line in handle:
            d05_lines += 1
            payload = json.loads(line)
            for event in payload.get('events', []):
                if event.get('op') == 'FETCH':
                    d05_fetch += 1
                    if event.get('extended') is True:
                        d05_extended += 1
    check('port_marker::d05_synthetic_zero_extended',
          d05_lines == 4352 and d05_fetch == 302 and d05_extended == 0,
          {'lines': d05_lines, 'fetch': d05_fetch, 'extendedTrue': d05_extended})

    # 14. synthetic one-word tape EOF progression (frozen machine/observer, temp-free)
    synth_env = node_env()
    synth_env['D09_SYNTH_ROOT'] = str(ROOT)
    r = subprocess.run(
        ['node', '-'], input=SYNTHETIC_EOF_JS,
        capture_output=True, text=True, env=synth_env, timeout=120)
    check('synthetic_eof::rc', r.returncode == 0, r.stderr[-300:])
    eof = json.loads(r.stdout)
    units = eof['units']
    check('synthetic_eof::tape',
          eof['tapeSha'] ==
          '0f0f06e9528be639e4e6d55981aa56e2d0f9950acf1fe74295f735a39c0a3674' and
          eof['length'] == '1' and len(units) == 18,
          {'tapeSha': eof['tapeSha'], 'length': eof['length'],
           'units': len(units)})
    expected = [
        (0, 1, 0), (0, 1, 1), (0, 1, 2),
        (0, 2, 0), (0, 2, 1), (0, 2, 2),
        (0, 3, 0), (0, 3, 1), (0, 3, 2),
        (0, 4, 0), (0, 4, 1), (0, 4, 2),
        (0, 5, 0), (0, 5, 1), (0, 5, 2),
        (0, 6, 0),
        (1, 0, 0),
        (1, 7, 0),
    ]
    observed = [(u['tick'], u['phase'], u['slot']) for u in units]
    check('synthetic_eof::progression', observed == expected, observed)
    check('synthetic_eof::terminals',
          all(u['terminal'] == 0 for u in units[:17]) and
          units[17]['terminal'] == 1,
          [u['terminal'] for u in units])

    out = {
        'format': 'd09-i08-natural-runner-freeze-verification-v1',
        'scope': 'read-only + synthetic-only verification of the frozen derived '
                 'natural runner; zero natural units; origin root not advanced; '
                 'no repository file modified',
        'naturalUnits': 0,
        'originRootAdvancement': 0,
        'syntheticFixtureUnits': 4352,
        'execution': 'NOT_AUTHORIZED',
        'checks': CHECKS,
        'verified': {
            'identity': nr.IDENTITY,
            'root': ROOT_DIGEST,
            'rootBytes': 2079,
            'stateSha256': STATE_DIGEST,
            'originInitial': decoded,
            'schedule': {
                'normalUnits': 1164296,
                'eofAdmissionIndex': 1164297,
                'physicalWindowUnits': 1164297,
                'segmentUnits': 272,
                'fullSegments': 4280,
                'tailNormal': 136,
                'tailWithEof': 137,
            },
            'freezeJsonSha256': manifest_sha,
            'derived': derived,
            'unauthorizedGates': {
                'frozenBridge': 'WAIT_D',
                'derivedBridge': 'NATURAL_AUTHORIZATION_REQUIRED',
                'derivedLedgerOriginAdvance': 'fixture-only unless A token',
                'runnerCheckExecution': 'NOT_AUTHORIZED',
            },
            'synthetic': {
                'fixtureUnits': 4352,
                'fixtureSegments': 4280,
                'fixtureTailNormal': 136,
                'originZeroState': fixture_test['origin'],
                'fixtureFinalState': fixture_test['fixture'],
                'eofTapeUnits': 18,
                'eofFinal': units[-1],
                'portMarkerD05': {
                    'lines': d05_lines, 'fetch': d05_fetch,
                    'extendedTrue': d05_extended},
            },
        },
        'all_cross_checks_pass': True,
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
