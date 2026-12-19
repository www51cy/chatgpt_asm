"""M3 same-domain fixed 68-unit benchmark, original 227-op driver and verifier.

Usage: python3 benchmark_m3.py <workdir> [--m2-reference]
Runs one M3 StreamingResident arm; optional one same-host M2 Resident reference
arm for fair relative timing only (not repeated M2 science).
"""
import hashlib, json, os, platform, resource, shutil, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
M2 = HERE.parent / 'm2'
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(M2))
sys.path.insert(0, str(HERE.parent / 'multi'))
import m3, benchmark, verify
import run as runner

EXPECTED_VERIFIED = '91b0f45f651bbe0a1e6473805e93cb404a9a617968eee9236f69132f9f53e899'

def node_version():
    return subprocess.check_output(['node', '-v']).decode().strip()

def run_m3(base):
    assert not base.exists()
    base.parent.mkdir(parents=True, exist_ok=True)
    m3.reset()
    benchmark.prepare(base)
    runner.System = m3.StreamingResident
    t0 = time.monotonic()
    runner.main(base)
    wall = time.monotonic() - t0
    measured = json.loads((base / 'measured.json').read_bytes())
    res = verify.verify(base)
    verified_sha = hashlib.sha256((base / 'verified.json').read_bytes()).hexdigest()
    assert verified_sha == EXPECTED_VERIFIED, verified_sha
    profile = dict(
        mode='m3_streaming', python=platform.python_version(), node=node_version(),
        platform=platform.platform(), host=platform.node(), cpu_count=os.cpu_count(),
        rlimit_nofile=list(resource.getrlimit(resource.RLIMIT_NOFILE)),
        constants=dict(WIDTH=m3.WIDTH, BUDGET=m3.BUDGET, MAX_SIDE=m3.MAX_SIDE,
            STREAM_BATCH=m3.STREAM_BATCH, SIDE_GZ_BOUND=m3.SIDE_GZ_BOUND,
            STAGE_BOUND=m3.STAGE_BOUND, ACTIVE_SPOOL_FILES=m3.ACTIVE_SPOOL_FILES,
            ACTIVE_SPOOL_BYTES=m3.ACTIVE_SPOOL_BYTES,
            ACTIVE_MEM_BOUND_KIB=m3.ACTIVE_MEM_BOUND_KIB,
            BOUNDARY_POINTS=list(m3.BOUNDARY_POINTS)),
        stats=dict(normal=dict(m3.STATS['normal']), restart=dict(m3.STATS['restart'])),
        worker_calls=m3.WORKER_CALLS,
        full_auths=m3.FULL_AUTHS,
        boundaries=m3.BOUNDARIES,
        peaks=dict(m3.PEAKS),
        measured_seconds=measured['seconds'], measured_wall_seconds=wall,
        measured_driver_kib=measured['driverKiB'],
        observed_advances=measured['observed'],
        operations=len(measured['log']),
        verified_sha256=verified_sha,
    )
    (base / 'profile.json').write_text(json.dumps(profile, indent=2) + '\n')
    return profile, res

def run_m2_ref(base):
    assert not base.exists()
    base.parent.mkdir(parents=True, exist_ok=True)
    subprocess.check_output([sys.executable, str(M2 / 'benchmark.py'), 'resident', str(base)])
    vout = subprocess.check_output([sys.executable, str(M2 / 'verify.py'), str(base)])
    verified_sha = hashlib.sha256((base / 'verified.json').read_bytes()).hexdigest()
    assert verified_sha == EXPECTED_VERIFIED, verified_sha
    measured = json.loads((base / 'measured.json').read_bytes())
    prof = json.loads((base / 'profile.json').read_bytes())
    summary = dict(mode='m2_resident_reference', python=prof['python'], node=prof['node'],
        measured_seconds=measured['seconds'], counts=prof['counts'],
        times_ns=prof['times_ns'], worker_calls=len(prof['workers']),
        worker_starts=sum(w.get('starts', 0) for w in prof['workers']),
        worker_rows=sum(w.get('rows', 0) for w in prof['workers']),
        worker_tails=sum(w.get('tails', 0) for w in prof['workers']),
        operations=len(measured['log']), verified_sha256=verified_sha)
    (base / 'profile.json').write_text(json.dumps(prof, indent=2) + '\n')
    return summary, prof

def main(workdir, m2ref=False):
    workdir = Path(workdir).resolve()
    workdir.mkdir(parents=True, exist_ok=True)
    p3, res = run_m3(workdir / 'm3_arm')
    out = dict(m3=dict(verified=res), m3_profile_path=str(workdir / 'm3_arm/profile.json'))
    if m2ref:
        s2, _ = run_m2_ref(workdir / 'm2_reference')
        out['m2_reference'] = s2
    (workdir / 'benchmark_summary.json').write_text(json.dumps(out, indent=2) + '\n')
    print(json.dumps({k: v for k, v in out.items() if k != 'm3'}, indent=2))
    print('M3 seconds', p3['measured_seconds'], 'driverKiB', p3['measured_driver_kib'],
          'verified', p3['verified_sha256'])
    print('M3 normal', json.dumps(p3['stats']['normal'], sort_keys=True))
    print('M3 restart', json.dumps(p3['stats']['restart'], sort_keys=True))
    print('M3 peaks', json.dumps(p3['peaks'], sort_keys=True))
    print('M3 boundaries', json.dumps(p3['boundaries'], sort_keys=True))

if __name__ == '__main__':
    main(sys.argv[1], '--m2-reference' in sys.argv[2:])
