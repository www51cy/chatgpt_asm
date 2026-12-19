#!/bin/bash
set -euo pipefail
d="$(cd "$(dirname "$0")" && pwd)"
tmp=$(mktemp -d)
echo "$tmp"
python3 -B "$d/capture.py" "$tmp"
node "$d/journal.js" "$tmp" > "$tmp/journal.json"
python3 -B "$d/history.py" "$tmp"
python3 -B "$d/history.py" "$tmp" --roles
python3 -B "$d/blind.py" "$tmp" --roles > "$tmp/blind.json"
for file in contrast history roles; do
  diff "$d/$file.json" "$tmp/$file.json"
  cmp <(gzip -dc "$d/$file.csv.gz") <(gzip -dc "$tmp/$file.csv.gz")
done
for f in root.json journal.json blind.json; do cmp "$d/$f" "$tmp/$f"; done
python3 -B "$d/verify.py"
