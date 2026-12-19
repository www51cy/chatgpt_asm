#!/bin/bash
# One preflight only; never create an authorization or invoke natural execution.
set -euo pipefail
d=$(cd "$(dirname "$0")" && pwd)
cd "$d/../../.."
if [[ -n ${D09_NATURAL_AUTHORIZATION+x} ]]; then echo 'Unset D09_NATURAL_AUTHORIZATION before preflight.' >&2; exit 2; fi
ref=$(git rev-parse --verify HEAD)
out=artifacts/D09_I08_ORIGIN144/host_handoff/measurement
if [[ -e "$out" ]]; then echo "Preserving existing $out; do not overwrite." >&2; exit 2; fi
if [[ $# -eq 1 ]]; then hours=$1
elif [[ $# -eq 0 ]]; then
  read -rp '请填实际可为单次作业连续保留的小时数（从授权启动时算，不确定填 0） ' hours
else exit 2; fi
python3 -B - "$hours" <<'PY'
import math,sys
h=float(sys.argv[1])
if not math.isfinite(h) or h<0:raise ValueError("invalid hours")
PY
bash "$d/../transfer/preflight.sh" "$out"
test "$(git rev-parse --verify HEAD)" = "$ref"
python3 -B "$d/receipt.py" "$out" "$ref" "$hours"
