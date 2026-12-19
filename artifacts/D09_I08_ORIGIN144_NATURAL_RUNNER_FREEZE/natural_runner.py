"""Frozen derived natural runner for the D09 I08 natural protocol.

This module is frozen for independent D audit and is NOT authorized to execute
natural units. Any natural transition requires an A execution-authorization
document validated here, after D audit and A host resource preflight. Without a
valid authorization document and A token, only read-only checks and synthetic
fixture exercises are possible; zero natural units and zero origin advancement.
"""
import base64
import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PKG = Path(__file__).resolve().parent
FROZEN = ROOT / 'artifacts' / 'D09_I08_ORIGIN144'
LONG = FROZEN / 'long'
PREREG = ROOT / 'artifacts' / 'D09_I08_ORIGIN144_NATURAL_PREREG'
DESIGN = ROOT / 'design'
CONTRACT = FROZEN / 'unified' / 'candidate' / 'D04_ARCHITECTURE_CONTRACT.json'

ENGINE = '10c503609a61ca57a58d0f824d6472551289b343586d01a0bea3e8bd755459e0'
MACHINE = 'c21372a96d111d01d169c5c4db7f62de46b9aa43527e1508687fcf2e996815f7'
JOURNAL = '2cf7519b616f237f00b17b1f22b85324e070682676d48990fa2ebdbd698dfc35'
TAPE = '85d4f67ddd1a48f326b8fd38b3c4855cac41b8ca210f4bd9966347f3cf13cc11'
ROOT_DIGEST = '86926d72c434fb5a4b561583eb585027e05554fc067ef7c5e22a61cfcb5a1d13'
STATE_DIGEST = '5e1961e024929161750233df570891f879dd711ba21df3724894bf3b723b4304'
RUN = 'I08-origin-v1'
IDENTITY = {'engine': ENGINE, 'journal': JOURNAL, 'run': RUN, 'tape': TAPE}

TICKS = 68488
UNITS_PER_FULL_TICK = 17
NORMAL_UNITS = TICKS * UNITS_PER_FULL_TICK
EOF_INDEX = NORMAL_UNITS + 1
PHYSICAL_UNITS = EOF_INDEX
SEGMENT_UNITS = 272
FULL_SEGMENTS = 4280
TAIL_NORMAL = 136
TAIL_WITH_EOF = 137

FROZEN_BRIDGE_SHA = JOURNAL
FROZEN_LEDGER_SHA = '0ce70ae2686b7432e338c7814d3f00d633abb75d33476f5b6259d4c58169b18b'
DERIVED_BRIDGE_SHA = '30571af8429e9e798f50e8bae52bf6499a22e091ccfc9ab9664963d2ba4c8cd5'
DERIVED_LEDGER_SHA = '55c0c93e797a97dca916513b92613678a53153306bfa1fb4934a5b5072be9de3'
PROTOCOL_SHA = '312b07ffcb4a16e266652acbb7f862edccd3d7142298b23d45968965cd432f75'
STARTUP_VERIFIED_SHA = '193d81cdb620124f4e44b5fab04a721baa32d34aecc505cb9c1add00b1297b34'
OBSERVER_SPEC = 'I08-required-events-slots-receipt-v1'
OBSERVER_WORKER_SHA = 'e07edb3fb79ccd43112fa20e82d4c82a2c3779d2e93cc6c67d742c4776aa7a53'

AUTH_FORMAT = 'd09-i08-natural-execution-authorization-v1'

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

DESIGN_PINS = {
    'd04_resume.js': 'adb07df2200fd324073da9f4cc47614aae04ad75e3d935977ad4d352ee9eda7c',
    'd04_word.js': 'c618a8dac42a8499528f3dd562579797b20efe62eb17f93349175560cf2af9a2',
    'd04_isa_rom.js': '7e979e2e46bce0216c4a757d3c177eada8497349d5efddaa830447e527dcf38e',
    'd04_composition.js': '2e2a3a28e2357d8c579a6a0683c255c8a86b3570ca084011600861bcef382ff9',
    'd04_stream_archive.py': 'c3b5ebbbf4ae0ac0f5f8c2577a1a66b124d7812815f633d870e7bb1c673f4586',
}


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    return sha256_bytes(Path(path).read_bytes())


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def apply_patches(source, patches, label):
    out = source
    for index, (old, new) in enumerate(patches, 1):
        count = out.count(old)
        require(count == 1, f'{label} patch {index}: occurrences={count}')
        out = out.replace(old, new)
    return out


def check_derived_sources():
    require(sha256_file(LONG / 'bridge.js') == FROZEN_BRIDGE_SHA,
            'frozen bridge hash mismatch')
    require(sha256_file(LONG / 'ledger.py') == FROZEN_LEDGER_SHA,
            'frozen ledger hash mismatch')
    bridge_text = (LONG / 'bridge.js').read_text()
    ledger_text = (LONG / 'ledger.py').read_text()
    derived_bridge = apply_patches(bridge_text, BRIDGE_PATCHES, 'bridge')
    derived_ledger = apply_patches(ledger_text, LEDGER_PATCHES, 'ledger')
    require(sha256_bytes(derived_bridge.encode()) == DERIVED_BRIDGE_SHA,
            'derived bridge hash mismatch')
    require(sha256_bytes(derived_ledger.encode()) == DERIVED_LEDGER_SHA,
            'derived ledger hash mismatch')
    require((PKG / 'derived_bridge.source.js').read_text() == derived_bridge,
            'stored derived bridge differs from frozen+patches')
    require((PKG / 'derived_ledger.source.py').read_text() == derived_ledger,
            'stored derived ledger differs from frozen+patches')
    return {
        'bridgePatches': len(BRIDGE_PATCHES),
        'ledgerPatches': len(LEDGER_PATCHES),
        'derivedBridgeSha256': DERIVED_BRIDGE_SHA,
        'derivedLedgerSha256': DERIVED_LEDGER_SHA,
    }


def check_freeze_manifest():
    manifest_path = PKG / 'freeze.json'
    require(manifest_path.is_file(), 'freeze.json missing')
    manifest = json.loads(manifest_path.read_text())
    require(manifest.get('format') == 'd09-i08-natural-runner-freeze-v1',
            'freeze manifest format')
    require(manifest.get('naturalUnits') == 0 and manifest.get('originRootAdvancement') == 0,
            'freeze manifest zero natural state')
    require(manifest.get('execution') == 'NOT_AUTHORIZED', 'freeze manifest execution gate')
    files = manifest.get('derivedFiles')
    require(isinstance(files, dict) and files, 'freeze manifest derivedFiles')
    for rel, expected in files.items():
        path = (PKG / rel).resolve()
        require(path.parent == PKG.resolve(), f'freeze manifest path outside package: {rel}')
        require(path.is_file(), f'freeze manifest file missing: {rel}')
        require(sha256_file(path) == expected, f'freeze manifest hash mismatch: {rel}')
    return manifest, sha256_file(manifest_path)


def configure_environment():
    require(DESIGN.is_dir(), f'design directory missing: {DESIGN}')
    for name, expected in DESIGN_PINS.items():
        require(sha256_file(DESIGN / name) == expected,
                f'design pin mismatch: {name}')
    require(sha256_file(ROOT / 'engineering/d09/authority.py') ==
            'b7a63ddef61466e1ef6979e5598d7509da853783434f72f4fa3509043cba10a0',
            'authority.py pin mismatch')
    require(sha256_file(FROZEN / 'metered/worker.js') == OBSERVER_WORKER_SHA,
            'observer worker pin mismatch')
    require(sha256_file(FROZEN / 'resident_history/machine.js') == MACHINE,
            'machine pin mismatch')
    require(sha256_file(FROZEN / 'metered/admission.json') ==
            'b2b832d0a7bdc0f9c1b43b729c5e28715fea7c595edfe7b789135ffc0acbccbb',
            'admission pin mismatch')
    require(sha256_file(PREREG / 'protocol.json') == PROTOCOL_SHA,
            'protocol pin mismatch')
    require(sha256_file(PREREG / 'startup_verified.json') == STARTUP_VERIFIED_SHA,
            'startup verified pin mismatch')
    os.environ['M5_DESIGN'] = str(DESIGN)
    os.environ['D09_DERIVED_BRIDGE_ENTRY'] = str(PKG / 'derived_bridge_entry.js')
    return {'M5_DESIGN': str(DESIGN), 'D09_DERIVED_BRIDGE_ENTRY': str(PKG / 'derived_bridge_entry.js')}


def _field_offsets():
    contract = json.loads(CONTRACT.read_text())

    def offsets(fields):
        out = {}
        position = 0
        for field in fields:
            out[field['name']] = (position, field['bits'])
            position += field['bits']
        return out, position

    fields, slot_bits = offsets(contract['fields'])
    globals_, global_bits = offsets(contract['global_fields'])
    require(slot_bits == 387 and global_bits == 2665, 'unexpected D04 layout')
    return fields, slot_bits, globals_, global_bits


_FIELDS, _SLOT_BITS, _GLOBALS, _GLOBAL_BITS = _field_offsets()
_RUNTIME_GLOBALS = ('phase', 'tick_cursor', 'input_scalar', 'slot_cursor',
                    'work_remaining', 'terminal', 'occupied_at_start_mask')


def decode_globals(image_b64):
    img = base64.b64decode(image_b64)
    require(len(img) == 2079, f'state image length {len(img)} != 2079')
    value = int.from_bytes(img[64:64 + 479], 'little')

    def bits(name):
        offset, width = _GLOBALS[name]
        return (value >> offset) & ((1 << width) - 1)

    out = {name: bits(name) for name in _RUNTIME_GLOBALS}
    out['active_mask'] = bits('active_mask')
    out['scratch_zero'] = bits('scratch') == 0
    return out


def decode_state(image_b64):
    out = decode_globals(image_b64)
    img = base64.b64decode(image_b64)
    value = int.from_bytes(img[64:64 + 479], 'little')
    slots = []
    for j in range(3):
        base = _GLOBAL_BITS + j * _SLOT_BITS
        entry = {}
        for name in ('slot_epoch', 'status', 'pc', 'p0', 'p1', 'r0', 'r1',
                     'parent', 'child', 'fault', 'born_tick'):
            offset, width = _FIELDS[name]
            entry[name] = (value >> (base + offset)) & ((1 << width) - 1)
        payload_offset = base + _FIELDS['payload'][0]
        entry['nonempty_cells'] = sum(
            1 for k in range(92)
            if ((value >> (payload_offset + 2 * k)) & 3) != 3
        )
        slots.append(entry)
    out['slots'] = slots
    return out


def load_derived_ledger():
    configure_environment()
    checked = check_derived_sources()
    ledger_source = apply_patches(
        (LONG / 'ledger.py').read_text(), LEDGER_PATCHES, 'ledger')
    require(sha256_bytes(ledger_source.encode()) == DERIVED_LEDGER_SHA,
            'derived ledger hash mismatch')
    namespace = {'__name__': 'd09_i08_derived_ledger', '__file__': str(LONG / 'ledger.py')}
    exec(compile(ledger_source, str(LONG / 'ledger.py'), 'exec'), namespace)
    require(Path(namespace['here']).resolve() == LONG.resolve(), 'ledger here binding')
    require(namespace['N'] == NORMAL_UNITS and namespace['B'] == SEGMENT_UNITS,
            'ledger N/B binding')
    return namespace, checked


def validate_unit_output(index, output):
    require(output.get('index') == index, f'unit index mismatch: {index}')
    require(output.get('engine') == ENGINE and output.get('format') == JOURNAL and
            output.get('run') == RUN, f'unit {index} identity fields')
    state = output.get('state')
    require(isinstance(state, dict), f'unit {index} state packet')
    require(state.get('identity') == IDENTITY, f'unit {index} state identity')
    image_b64 = state.get('image')
    img = base64.b64decode(image_b64)
    require(len(img) == 2079, f'unit {index} checkpoint length')
    require(sha256_bytes(img) == state.get('digest'), f'unit {index} checkpoint digest')
    require(img[:64].hex() == MACHINE + TAPE, f'unit {index} checkpoint header')
    return decode_globals(image_b64), state


def tally_port_markers(events):
    triggers = []
    by_op = {}
    for event in events or []:
        if event.get('op') == 'FETCH' and event.get('extended') is True:
            word = event.get('word') or []
            op = 3 * int(word[0]) + int(word[1]) if len(word) >= 2 else None
            triggers.append({
                'slot': event.get('slot'), 'pc': event.get('pc'), 'op': op,
                'arg': event.get('arg'), 'result': event.get('result'),
            })
            if op is not None:
                key = str(op)
                by_op[key] = by_op.get(key, 0) + 1
    return triggers, by_op


def classify_terminal(index, globals_):
    term = globals_['terminal']
    phase = globals_['phase']
    if term == 0:
        if index == EOF_INDEX:
            return 'MISSING_EOF_TERMINAL'
        return 'CONTINUE'
    if index == EOF_INDEX and term == 1 and phase == 7:
        return 'COMPLETED_EOF'
    if index < EOF_INDEX:
        return 'STOPPED_TERMINAL_BEFORE_EOF'
    return 'STOPPED_EOF_ADMISSION_NON_EOF_TERMINAL'


def _hex64(value):
    return isinstance(value, str) and len(value) == 64 and all(
        c in '0123456789abcdef' for c in value)


def validate_authorization(path):
    auth_path = Path(path).resolve()
    require(auth_path.is_file(), f'authorization file missing: {auth_path}')
    raw = auth_path.read_bytes()
    try:
        doc = json.loads(raw.decode('utf-8'))
    except Exception as exc:
        raise RuntimeError(f'authorization JSON invalid: {exc}') from exc
    require(isinstance(doc, dict), 'authorization must be an object')
    require(doc.get('format') == AUTH_FORMAT, 'authorization format')
    require(doc.get('issuer') == 'A', 'authorization issuer must be A')
    require(doc.get('decision') == 'EXECUTION_AUTHORIZED', 'authorization decision')
    require(isinstance(doc.get('issuedAt'), str) and doc['issuedAt'].strip(),
            'authorization issuedAt required')
    bindings = doc.get('bindings')
    require(isinstance(bindings, dict), 'authorization bindings required')
    expected_bindings = {
        'protocolSha256': PROTOCOL_SHA,
        'startupVerifiedSha256': STARTUP_VERIFIED_SHA,
        'freezeJsonSha256': sha256_file(PKG / 'freeze.json'),
        'derivedBridgeSourceSha256': DERIVED_BRIDGE_SHA,
        'derivedBridgeEntrySha256': sha256_file(PKG / 'derived_bridge_entry.js'),
        'derivedLedgerSourceSha256': DERIVED_LEDGER_SHA,
        'naturalRunnerSha256': sha256_file(Path(__file__)),
    }
    for key, value in expected_bindings.items():
        require(bindings.get(key) == value, f'authorization binding mismatch: {key}')
    require(bindings.get('identity') == IDENTITY, 'authorization identity mismatch')
    scope = doc.get('scope')
    require(isinstance(scope, dict), 'authorization scope required')
    expected_scope = {
        'normalUnits': NORMAL_UNITS,
        'eofAdmissionIndex': EOF_INDEX,
        'physicalWindowUnits': PHYSICAL_UNITS,
        'segmentUnits': SEGMENT_UNITS,
    }
    for key, value in expected_scope.items():
        require(scope.get(key) == value, f'authorization scope mismatch: {key}')
    host = doc.get('hostPreflight')
    require(isinstance(host, dict), 'authorization hostPreflight required')
    require(host.get('checkedBy') == 'A' and host.get('passed') is True,
            'authorization hostPreflight must be checkedBy A and passed true')
    require(isinstance(host.get('reportPath'), str) and host['reportPath'],
            'authorization hostPreflight reportPath required')
    require(_hex64(host.get('reportSha256')), 'authorization hostPreflight reportSha256')
    report_path = Path(host['reportPath'])
    if not report_path.is_absolute():
        report_path = ROOT / report_path
    report_path = report_path.resolve()
    try:
        report_path.relative_to(ROOT.resolve())
    except ValueError as exc:
        raise RuntimeError('hostPreflight report outside repository') from exc
    require(report_path.is_file(), 'hostPreflight report file missing')
    require(sha256_file(report_path) == host['reportSha256'],
            'hostPreflight report digest mismatch')
    return {
        'path': str(auth_path),
        'sha256': sha256_bytes(raw),
        'document': doc,
        'hostPreflightReport': str(report_path),
    }


def _write_summary(directory, summary):
    target = directory / 'runner_summary.json'
    temp = directory / '.tmp-runner_summary.json'
    with open(temp, 'w', encoding='utf-8') as handle:
        handle.write(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temp, target)


def _abort_run(run):
    if run is None:
        return
    process = getattr(run, 'p', None)
    if process is not None and process.poll() is None:
        try:
            process.stdin.close()
        except Exception:
            pass
        try:
            process.wait(timeout=5)
        except Exception:
            try:
                process.terminate()
                process.wait(timeout=5)
            except Exception:
                pass
    try:
        run.l.db.close()
    except Exception:
        pass
    try:
        run.l.lock.close()
    except Exception:
        pass


def run_natural(auth_path, data_dir):
    """Execute the frozen natural run only with a valid A authorization document."""
    auth = validate_authorization(auth_path)
    check_freeze_manifest()
    check_derived_sources()
    directory = Path(data_dir).resolve()
    require(not directory.exists(), f'data directory must not exist: {directory}')
    try:
        directory.relative_to(FROZEN.resolve())
    except ValueError:
        pass
    else:
        raise RuntimeError('data directory must not be inside frozen primary artifacts')
    try:
        directory.relative_to(PKG.resolve())
    except ValueError:
        pass
    else:
        raise RuntimeError('data directory must not be inside freeze package')
    configure_environment()
    os.environ['D09_NATURAL_AUTHORIZATION'] = 'AUTHORIZED'
    summary = {
        'format': 'd09-i08-natural-runner-summary-v1',
        'identity': IDENTITY,
        'root': ROOT_DIGEST,
        'authorizationPath': auth['path'],
        'authorizationSha256': auth['sha256'],
        'hostPreflightReport': auth['hostPreflightReport'],
        'normalUnits': NORMAL_UNITS,
        'eofAdmissionIndex': EOF_INDEX,
        'physicalWindowUnits': PHYSICAL_UNITS,
        'segmentUnits': SEGMENT_UNITS,
        'observerSpec': OBSERVER_SPEC,
        'observerSourceSha256': OBSERVER_WORKER_SHA,
        'accountingSeparation': 'material fill, same-value historical contribution, delivery and downstream actual consumption are reported separately per generation; runner preserves originals/events and does not merge them',
        'portMarkerReporting': 'FETCH events with extended=true are tallied per unit and by ISA op in port_markers.jsonl; trigger-dependent scientific effects must be reported separately, no equivalence claim',
        'naturalUnits': 0,
    }
    run = None
    marker_file = None
    total_events = 0
    trigger_units = 0
    by_op = {}
    final_globals = None
    status = None
    try:
        directory.mkdir(parents=True)
        marker_file = open(directory / 'port_markers.jsonl', 'a', encoding='utf-8')
        namespace, _ = load_derived_ledger()
        run = namespace['Run'](directory, 'origin', True)
        require(run.limit == PHYSICAL_UNITS, 'derived ledger origin limit')
        require(run.index == 0 and run.root == json.loads((LONG / 'origin.json').read_text()),
                'origin startup root binding')
        for index in range(1, PHYSICAL_UNITS + 1):
            raw = run.advance()
            output = json.loads(raw)
            globals_, _state = validate_unit_output(index, output)
            triggers, trigger_ops = tally_port_markers(output.get('events'))
            if triggers:
                trigger_units += 1
                total_events += len(triggers)
                for key, value in trigger_ops.items():
                    by_op[key] = by_op.get(key, 0) + value
                marker_file.write(json.dumps({
                    'index': index,
                    'tick': globals_['tick_cursor'],
                    'phase': globals_['phase'],
                    'slot_cursor': globals_['slot_cursor'],
                    'triggers': triggers,
                }, ensure_ascii=False, separators=(',', ':')) + '\n')
                marker_file.flush()
            verdict = classify_terminal(index, globals_)
            if verdict == 'CONTINUE':
                continue
            status = verdict
            final_globals = globals_
            break
        require(status is not None, 'natural runner loop produced no status')
        summary.update({
            'status': status,
            'unitsAdvanced': run.index,
            'naturalUnits': run.index,
            'terminal': final_globals['terminal'],
            'finalPhase': final_globals['phase'],
            'finalTick': final_globals['tick_cursor'],
            'portMarkerTriggerEvents': total_events,
            'portMarkerTriggerUnits': trigger_units,
            'portMarkerByOp': by_op,
            'ledgerState': run.l.state(),
        })
        if status == 'COMPLETED_EOF':
            require(run.index == PHYSICAL_UNITS and final_globals['terminal'] == 1 and
                    final_globals['phase'] == 7, 'completed EOF final state')
        if marker_file is not None:
            marker_file.flush()
            os.fsync(marker_file.fileno())
        # Close the bridge/ledger normally; any close failure is a stop error.
        run.close()
        run = None
        summary['bridgeClosedCleanly'] = True
        _write_summary(directory, summary)
        return summary
    except Exception as exc:
        summary['status'] = 'STOPPED_ERROR'
        summary['error'] = f'{type(exc).__name__}: {exc}'
        summary['unitsAdvanced'] = run.index if run is not None else 0
        summary['naturalUnits'] = summary['unitsAdvanced']
        summary['portMarkerTriggerEvents'] = total_events
        summary['portMarkerTriggerUnits'] = trigger_units
        summary['portMarkerByOp'] = by_op
        if final_globals is not None:
            summary['terminal'] = final_globals['terminal']
            summary['finalPhase'] = final_globals['phase']
            summary['finalTick'] = final_globals['tick_cursor']
        if marker_file is not None:
            try:
                marker_file.flush()
                os.fsync(marker_file.fileno())
            except Exception:
                pass
        if directory.exists():
            try:
                _write_summary(directory, summary)
            except Exception:
                pass
        _abort_run(run)
        raise
    finally:
        os.environ.pop('D09_NATURAL_AUTHORIZATION', None)
        if marker_file is not None:
            marker_file.close()


def check():
    checked = check_derived_sources()
    manifest, manifest_sha = check_freeze_manifest()
    env = configure_environment()
    return {
        'format': 'd09-i08-natural-runner-check-v1',
        'status': 'DERIVED_RUNNER_PATCHES_OK',
        'naturalUnits': 0,
        'originRootAdvancement': 0,
        'execution': 'NOT_AUTHORIZED',
        'freezeJsonSha256': manifest_sha,
        'derived': checked,
        'environment': env,
    }


def main(argv):
    if len(argv) < 2:
        print('usage: natural_runner.py check | authorize-check <auth.json> | run <auth.json> <new-data-dir>',
              file=sys.stderr)
        return 2
    command = argv[1]
    try:
        if command == 'check':
            print(json.dumps(check(), ensure_ascii=False, indent=2))
            return 0
        if command == 'authorize-check':
            require(len(argv) == 3, 'authorize-check requires auth path')
            check_derived_sources()
            check_freeze_manifest()
            configure_environment()
            auth = validate_authorization(argv[2])
            print(json.dumps({
                'format': 'd09-i08-natural-authorization-check-v1',
                'naturalUnits': 0,
                'execution': 'NOT_AUTHORIZED_BY_THIS_CHECK',
                'authorizationPath': auth['path'],
                'authorizationSha256': auth['sha256'],
                'identity': IDENTITY,
                'hostPreflightReport': auth['hostPreflightReport'],
            }, ensure_ascii=False, indent=2))
            return 0
        if command == 'run':
            require(len(argv) == 4, 'run requires auth path and new data dir')
            summary = run_natural(argv[2], argv[3])
            print(json.dumps(summary, ensure_ascii=False, indent=2))
            return 0 if summary.get('status') == 'COMPLETED_EOF' else 1
        print(f'unknown command: {command}', file=sys.stderr)
        return 2
    except Exception as exc:
        print(f'{type(exc).__name__}: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
