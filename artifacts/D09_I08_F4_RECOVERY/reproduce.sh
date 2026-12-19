#!/bin/bash
set -euo pipefail
d="$(cd "$(dirname "$0")" && pwd)"
F4_ROOT="${F4_ROOT:-$(cd "$d/../.." && pwd)}"
export F4_ROOT
export M5_DESIGN="${M5_DESIGN:-$F4_ROOT/design}"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp "$d"/*.py "$d"/*.js "$tmp/"
cd "$tmp"
python3 -B authority_matrix.py "$tmp"
python3 -B crash_matrix.py "$tmp"
python3 -B storage_matrix.py "$tmp"
node checkpoint_contract.js > checkpoint.json
node port_semantics.js > port.json
for f in authority.json crash.json storage.json checkpoint.json port.json; do
  diff -q "$d/$f" "$tmp/$f"
done
(cd "$d" && sha256sum -c SHA256SUMS)
