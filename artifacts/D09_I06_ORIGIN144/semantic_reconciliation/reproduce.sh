#!/bin/bash
set -euo pipefail
# From repository root. Argument 1 is the original M5 CORE.
m5=$(realpath "$1")
pkg="$PWD/artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tg_2448"
src="$PWD/artifacts/D09_I06_ORIGIN144"
ref="$src/semantic_reconciliation"
work=$(mktemp -d)
echo "$work"
cp "$src/semantic/dependency_adapter.py" "$ref/normalize.py" "$ref/extract.py" "$work/"
cd "$work"
sha256sum "$m5" "$pkg"/delta/integrated/{authority/ledger.db.gz,packs/group-08.pack.gz} > before
unzip -q "$m5" design/d04_version_edges.py design/d04_word_rom.js design/d04_origin_tape.le21.gz engineering/d09/observe.js run/integrated/writer/root -d m5
python3 -B "$src/observe_history.py" "$m5" "$pkg" m5/design mat > material.log
python3 -B extract.py "$m5" "$pkg"
python3 -B normalize.py > result.json
cmp result.json "$ref/result.json"
gzip -dc receipt_rows.jsonl.gz > receipt_rows.jsonl
sha256sum -c "$ref/SHA256SUMS"
cmp receipt_rows.jsonl <(gzip -dc "$ref/receipt_rows.jsonl.gz")
sha256sum -c before
