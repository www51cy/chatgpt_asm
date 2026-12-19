#!/bin/bash
set -euo pipefail
d=$(cd "$(dirname "$0")" && pwd)
tmp=$(mktemp -d "$d/../recheck.XXXXXXXX")
trap 'rm -rf "$tmp"' EXIT
cp "$d"/*.js "$d"/*.py "$tmp/"
cd "$tmp"
zip="$d/../../../local-archive/ASM_M5_ORIGIN128_complete_CORE.zip"
echo "e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766  $zip" | sha256sum -c -
unzip -oq "$zip" 'design/*' 'engineering/d09/authority.py' -d "$tmp"
export M5_DESIGN="$tmp/design"
node ../metered/admission.js | diff - ../metered/admission.json
node cause.js >cause.json
python3 -B join.py >join.json
node bridge.js origin schedule >schedule.json
node bridge.js origin </dev/null >origin.json
diff origin.json "$d/origin.json"
python3 -B ledger.py >result.json
python3 -B attribution.py verified.jsonl.gz >production.json
python3 -B tail.py >tail.json
for f in "$d"/*.json "$d"/*.csv; do diff -q "$f" "$(basename "$f")"; done
while read -r hash file; do
 for dir in . "$d"; do
  gzip -dc "$dir/$file.gz" | sha256sum -c <(echo "$hash  -")
 done
done < "$d/SHA256SUMS"
