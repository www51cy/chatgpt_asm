#!/bin/bash
set -euo pipefail
repo=$(pwd)
core=$(realpath "$1")
echo "e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766  $core" | sha256sum -c -
p=$repo/artifacts/D09_M7_TAIL_ADMISSION_PREREG
d=$repo/artifacts/D09_M7_DYNAMIC_PUBLICATION
l=$repo/artifacts/D09_I08_ORIGIN144/suffix/live_integration
src=$l/lease_prefix
once=$l/once_aa06b534
tmp=$(mktemp -d "${TMPDIR:-/tmp}/lease-test.XXXXXXXX")
echo "$tmp"
cd "$tmp"
mkdir -p deps/{m7tc,m7tail,m7recovery,m7integration,m7,m6a}
unzip -oq "$core" -d deps/m5
cp "$src"/*.py .
cp "$l/../integration/active_obs/live_obs_batch.py" .
cp "$p/m7tc/closure.py" deps/m7tc/
cp "$p"/m7tail/{stream_worker.js,tail.py} deps/m7tail/
cp "$d/m7recovery/recover.py" deps/m7recovery/
cp "$d/m7integration/integrate.py" deps/m7integration/
cp "$d/m7/dynamic_publish.py" deps/m7/
cp "$repo/engineering/d09/m6/pack16.py" deps/m6a/
sha256sum -c "$src/PINS"
python3 -B restore.py deps "$p/live132_stopped/inventory.json" "$p/live132_stopped/delta/integrated/authority/ledger.db.gz" "$once/delta/integrated/packs/group-08.pack.gz" source
python3 -B controls.py source "$p/live132_tf2/state/work132_inventory.json.gz" "$p/live132_tf2/delta/integrated/authority/ledger.db.gz" "$once"
for file in V2 prefix; do python3 -B measure.py deps source "$file" >"$file.json"; done
python3 -B test_controls.py >controls.json
for file in prefix V2; do python3 -B measure.py deps source "$file" >"$file-2.json"; done
python3 -B verify.py "$once" >result.json
cat result.json
