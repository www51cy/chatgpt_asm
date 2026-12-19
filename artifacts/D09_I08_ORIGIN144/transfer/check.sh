#!/bin/bash
set -euo pipefail
d=$(cd "$(dirname "$0")" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cd "$tmp"
python3 -B "$d/timing.py" >result.json
for f in *.csv result.json SHA256SUMS; do cmp "$f" "$d/$f"; done
for f in . "$d"; do gzip -dc "$f/timing.csv.gz" | sha256sum -c <(awk '{print $1," -"}' "$d/SHA256SUMS"); done
