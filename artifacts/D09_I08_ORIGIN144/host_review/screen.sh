#!/bin/bash
# Only synthetic data; no token, no natural units and no remote side effects.
set -euo pipefail
d=$(cd "$(dirname "$0")" && pwd)
cd "$d/../../.."
[[ -z ${D09_NATURAL_AUTHORIZATION+x} ]] || { echo 'Do not set a token.' >&2; exit 2; }
ref=$(git rev-parse --verify HEAD)
git diff --quiet HEAD -- artifacts/D09_I08_ORIGIN144 artifacts/D09_I08_ORIGIN144_NATURAL_PREREG artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE design engineering/d09/authority.py
hours=${1:-0}
mode=${2:-short}
[[ $# -le 2 && ( "$mode" == short || "$mode" == full-if-fit ) ]] || exit 2
python3 -B - "$hours" <<'PY'
import math,sys
h=float(sys.argv[1])
if not math.isfinite(h) or h<0:raise ValueError('invalid hours')
PY
out=$(mktemp -d "artifacts/D09_I08_ORIGIN144/host_handoff/probe_XXXXXXXX")
echo "Output $out"
python3 -B "$d/probe.py" 68 > "$out/sample.json"
test "$ref" = "$(git rev-parse HEAD)"
python3 -B "$d/estimate.py" "$out" "$ref" "$hours"
if [[ "$mode" == full-if-fit && -f "$out/eligible.json" ]]; then
  bash "$d/../transfer/preflight.sh" "$out/full"
  test "$ref" = "$(git rev-parse HEAD)"
  python3 -B "$d/../host_handoff/receipt.py" "$out/full" "$ref" "$hours"
fi
echo "Return directory $out only. No authorization."
