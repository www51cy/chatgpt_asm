#!/bin/bash
set -euo pipefail
d=$(cd "$(dirname "$0")" && pwd)
tmp=$(mktemp -d "$d/../repeat.XXXXXXXX")
trap 'rm -rf "$tmp"' EXIT
cp "$d"/*.js "$d"/*.py "$tmp/"
cd "$tmp"
zip="$d/../../../local-archive/ASM_M5_ORIGIN128_complete_CORE.zip"
echo "e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766  $zip" | sha256sum -c -
unzip -oq "$zip" 'design/*' 'engineering/d09/authority.py' -d "$tmp"
export M5_DESIGN="$tmp/design"
node static.js >static.json
node ports.js >ports.json
node admission.js >admission.json
node check.js >archived.json
(python3 -B authority_test.py >d05.json && node consumption.js >consumption.json) &
pid=$!
python3 -B ../closure/capture.py "$tmp"
node check.js "$tmp/packets" >replay.json
wait "$pid"
python3 -B audit.py >audit.json
for f in "$d"/*.json; do diff -q "$f" "$(basename "$f")"; done
while read -r hash file; do
 for dir in . "$d"; do
  gzip -dc "$dir/$file.gz" | sha256sum -c <(echo "$hash  -")
 done
done < "$d/SHA256SUMS"
