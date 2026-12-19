"""Invoke the read-only M7-T-G qualification once with GNU time and external wall measurement."""
import json, subprocess, sys, time
from pathlib import Path

candidate, source, evidence, logdir = [Path(x).resolve() for x in sys.argv[1:5]]
log = logdir
timef = log / 'qualify.time'
outf = log / 'qualify.stdout'
errf = log / 'qualify.stderr'
cmd = ['/usr/bin/time', '-v', '-o', str(timef), sys.executable, '-B',
       str(candidate), 'qualify', str(source), str(evidence)]
start = time.time_ns()
with outf.open('xb') as out, errf.open('xb') as err:
    rc = subprocess.run(cmd, stdout=out, stderr=err).returncode
end = time.time_ns()
(log / 'qualify.external.json').write_text(json.dumps(dict(
    exit_code=rc, start_wall_ns=start, end_wall_ns=end,
    wall_elapsed_s=(end - start) / 1e9,
    candidate=str(candidate), source=str(source), evidence=str(evidence),
), sort_keys=True) + '\n')
sys.exit(rc)
