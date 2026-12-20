#!/bin/bash
set -euo pipefail
d=$(cd "$(dirname "$0")" && pwd)
test -z "${D09_NATURAL_AUTHORIZATION+x}"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cd "$tmp"
python3 -B "$d/reconcile.py" | diff - "$d/reconciled.json"
python3 -B "$d/verify.py" > verified.json
python3 -B - "$d" <<'PY'
import json,sys
from pathlib import Path
d=Path(sys.argv[1])
def read(p):return json.loads(Path(p).read_bytes())
a,b=read('verified.json'),read(d/'verified.json')
for k in ['verifiedUnits','rawSHA','rejections','code','naturalUnits']:assert a[k]==b[k]
for x,y in zip(read('seals.json'),read(d/'seals.json'),strict=True):
 assert x['prefix']==y['prefix']
 for k in ['state','status','ports','first','requested','mode','auth','code']:assert x['seal'][k]==y['seal'][k]
print('Reproduced fixture prefixes, authority heads, observations and checkpoints.')
PY
