"""Invoke one explicit slice once with GNU time and external wall measurement."""
import json, subprocess, sys, time
from pathlib import Path
root, source, evidence, work, approval, logdir = sys.argv[1:7]
k = int(sys.argv[7])
log = Path(logdir)
timef = log / f'slice-{k}.time'
outf = log / f'slice-{k}.stdout'
errf = log / f'slice-{k}.stderr'
cmd = ['/usr/bin/time', '-v', '-o', str(timef), sys.executable, '-B',
       str(Path(__file__).resolve().parent.parent / 'm7tf2' / 'slice132.py'),
       'run', root, source, evidence, work, approval, str(k)]
start = time.time_ns()
with outf.open('xb') as out, errf.open('xb') as err:
    rc = subprocess.run(cmd, stdout=out, stderr=err).returncode
end = time.time_ns()
(log / f'slice-{k}.external.json').write_text(json.dumps(dict(
    slice=k, exit_code=rc, start_wall_ns=start, end_wall_ns=end,
    wall_elapsed_s=(end - start) / 1e9), sort_keys=True) + '\n')
sys.exit(rc)
