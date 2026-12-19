#!/bin/bash
set -euo pipefail
d="$(cd "$(dirname "$0")" && pwd)"
cd "$d"
tmp=$(mktemp -d)
echo "$tmp"
zip="$d/../../../local-archive/ASM_M5_ORIGIN128_complete_CORE.zip"
echo "e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766  $zip" | sha256sum -c -
unzip -oq "$zip" 'design/*' -d "$tmp"
export M5_DESIGN="$tmp/design"
node restart.js | diff - restart.json
python3 -B verify.py | diff - verified.json
mkdir "$tmp/run"
(cd "$tmp/run"; node "$d/test.js" | diff - "$d/test.json"; node "$d/continuous.js" | diff - "$d/continuous.json")
python3 -B ../closure/capture.py "$tmp"
(cd "$tmp/run"; node "$d/replay.js" "$tmp/packets" | diff - "$d/replay.json")
while read -r digest file; do
  gzip -dc "$file.gz" | sha256sum -c <(echo "$digest  -")
  if [[ "$file" != origin.bin ]]; then cmp <(gzip -dc "$file.gz") <(gzip -dc "$tmp/run/$file.gz"); fi
done < SHA256SUMS
