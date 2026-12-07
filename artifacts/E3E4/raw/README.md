# E3/E4 raw experiment files

This directory stores original, uncompressed experiment files. No ZIP archive is stored here.

## Mirrored individually in this commit
- `results/summary.csv`
- `results/output.csv`
- `results/checkpoint_0/memory.csv`
- `results/checkpoint_0/execution.csv`
- `results/checkpoint_24260/execution.csv`
- `results/checkpoint_24271/execution.csv`
- `results/checkpoint_40001/memory.csv`
- `results/checkpoint_40001/execution.csv`

These CSVs preserve the source byte lengths listed in `artifacts/E3E4/RAW_ARTIFACTS.sha256`. The rest of the source inventory is local-only until its bytes are committed.

## Still required for a self-contained remote reproduction
- `results/input.csv` (4,368,935 bytes)
- `global_history.csv` at cuts 0, 1, 24260, 24271 and 40001
- Five per-cut `manifest.json` files
- Remaining memory/execution CSV snapshots not listed above
- The extracted G14-J frozen runtime source tree

The hash inventory is not proof that a local-only file is remote. E4-I remains open until every state-bearing file and the frozen runtime source are mirrored, then a clean Git clone reproduces the five-cut test.
