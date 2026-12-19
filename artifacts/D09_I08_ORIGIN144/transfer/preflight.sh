#!/bin/bash
# Run on the intended execution volume. Use a fresh output folder.
set -euo pipefail
d=$(cd "$(dirname "$0")" && pwd)
p="$d/../../D09_I08_ORIGIN144_NATURAL_PREREG"
f="$d/../../D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE"
test -z "${D09_NATURAL_AUTHORIZATION-}"
out=${1:?new output directory required}
mkdir "$out"
(cd "$p"; sha256sum -c SHA256SUMS)
(cd "$f"; sha256sum -c SHA256SUMS)
python3 -B "$p/startup_verify.py" > "$out/start.json"
cmp "$out/start.json" "$p/startup_verified.json"
python3 -B "$f/verify_freeze.py" > "$out/freeze.json"
python3 -B - "$out/freeze.json" "$f/verified.json" <<'PY'
import json,sys
r,v=[json.load(open(p)) for p in sys.argv[1:]]
assert r['all_cross_checks_pass'] and v['all_cross_checks_pass']
for key in ['gate::frozen_bridge_wait_d','gate::derived_bridge_requires_token']:
 for data in (r,v):
  assert data['checks'][key]['pass']
  data['checks'][key].pop('detail')
assert r==v
PY
python3 -B "$d/host.py" > "$out/host.json"
echo 'No natural execution. Review elapsed time, available window and capacity on this host.'
