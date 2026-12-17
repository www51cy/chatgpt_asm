"""Invoke one M7-T-G tick once with GNU time and external nanosecond wall measurement."""
import json, subprocess, sys, time
from pathlib import Path

candidate, source, evidence, work, approval, tick, logdir = sys.argv[1:8]
log = Path(logdir)
timef = log / f'tick-{tick}.time'
outf = log / f'tick-{tick}.stdout'
errf = log / f'tick-{tick}.stderr'
cmd = ['/usr/bin/time', '-v', '-o', str(timef), sys.executable, '-B',
       str(candidate), 'run', str(source), str(evidence), str(work), str(approval), str(tick)]
start = time.time_ns()
with outf.open('xb') as out, errf.open('xb') as err:
    rc = subprocess.run(cmd, stdout=out, stderr=err).returncode
end = time.time_ns()
(log / f'tick-{tick}.external.json').write_text(json.dumps(dict(
    tick=int(tick), exit_code=rc, start_wall_ns=start, end_wall_ns=end,
    wall_elapsed_s=(end - start) / 1e9,
    candidate=str(candidate), source=str(source), evidence=str(evidence),
    work=str(work), approval=str(approval),
), sort_keys=True) + '\n')
sys.exit(rc)
