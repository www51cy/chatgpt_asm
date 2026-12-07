"""Self-contained verification of the mirrored, frozen G14-J/T3 engineering path."""
from __future__ import annotations
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'bases/U1/G14J'
BASE_MANIFEST = ROOT / 'bases/U1/G14J_mirror.sha256'
EXPECTED_MIRROR = '4c1cdab79e213d7331be7784c9a98a5106ba4f49d90767918524dcb4aa4e5de3'
EXPECTED_SOURCE = '830efee83826ff4c863e059dc9b9f17825054ea45bb47bb34dc5ba80c2494cd6'
TESTS = [
    'engineering.interfaces.test_state_matrix',
    'engineering.interfaces.test_checkpoint',
    'engineering.interfaces.test_streaming_transitions',
    'engineering.interfaces.test_incremental_checkpoint',
    'engineering.observation.test_phase_observer',
    'engineering.observation.test_g14j_phase_integration',
    'engineering.observation.test_g14j_phase_long',
    'engineering.observation.test_g14j_transition_stream',
    'engineering.observation.test_g14j_incremental_checkpoint',
    'mathematics.test_matrix_ops',
    'engineering.adapters.test_u1_g14j',
    'engineering.adapters.test_u1_checkpoint',
    'engineering.profiles.test_registry',
]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_base():
    if digest(BASE_MANIFEST) != EXPECTED_MIRROR:
        raise RuntimeError('Frozen mirror inventory hash mismatch')
    entries = {}
    for line in BASE_MANIFEST.read_text(encoding='utf-8').splitlines():
        h, name = line.split('  ', 1)
        if name in entries or Path(name).is_absolute() or '..' in Path(name).parts:
            raise RuntimeError(f'Invalid manifest path: {name}')
        entries[name] = h
    actual = {p.relative_to(BASE).as_posix() for p in BASE.rglob('*') if p.is_file()
              and '__pycache__' not in p.parts}
    if len(entries) != 119 or actual != set(entries):
        raise RuntimeError('Frozen mirror file inventory mismatch')
    for name, h in entries.items():
        if digest(BASE / name) != h:
            raise RuntimeError(f'Frozen source hash mismatch: {name}')
    py = sorted(name for name in entries if name.endswith('.py'))
    h = hashlib.sha256()
    for name in py:
        h.update(f'{name}:{entries[name]}\n'.encode())
    if len(py) != 91 or h.hexdigest() != EXPECTED_SOURCE:
        raise RuntimeError('Frozen Python source aggregate mismatch')
    print('Frozen base: 119/119 raw files, 91 Python files, SHA256 PASS', flush=True)


def main():
    if tuple(sys.version_info[:3]) != (3, 13, 5):
        raise RuntimeError('Use Python 3.13.5 for this exact-version checkpoint verification')
    verify_base()
    env = os.environ.copy()
    env['ASM_G14J_SOURCE_ROOT'] = str(BASE)
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    env['PYTHONNOUSERSITE'] = '1'
    env['PYTHONPATH'] = os.pathsep.join(str(p) for p in [
        ROOT/'engineering/observation', ROOT/'engineering/interfaces', ROOT/'mathematics', BASE, BASE/'source'])
    subprocess.run([sys.executable, '-m', 'unittest', '-v', *TESTS], cwd=ROOT, env=env, check=True)
    env['PYTHONPATH'] = os.pathsep.join(str(p) for p in [ROOT/'engineering/interfaces', BASE, BASE/'source'])
    with tempfile.TemporaryDirectory(prefix='g14j-e4i-') as tmp:
        subprocess.run([sys.executable, str(ROOT/'engineering/checkpoints/g14j/test_checkpoint.py')],
                       cwd=tmp, env=env, check=True)
        result = json.loads((Path(tmp)/'results/verification.json').read_text())
        summary = json.loads((Path(tmp)/'results/summary.json').read_text())
        if result['source_sha256'] != EXPECTED_SOURCE or result['baseline_ticks'] != 41001 or result['continuation_ticks'] != 2112 or not result['tamper_rejected']:
            raise RuntimeError('CSV replay result mismatch')
        if [r['cut'] for r in summary] != [0, 1, 24260, 24271, 40001] or not all(r['full_state_equal'] for r in summary):
            raise RuntimeError('CSV five-cut equality mismatch')
    verify_base()
    print('E4-I G14-J/T3 exact-version replay: PASS (47 tests + five CSV cuts)', flush=True)


if __name__ == '__main__':
    main()
