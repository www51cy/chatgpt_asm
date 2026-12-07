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

## Remaining archival files
The 25-file source inventory is recorded in `artifacts/E3E4/RAW_ARTIFACTS.sha256`; only eight E3/E4 files are currently mirrored. The 4,368,935-byte input CSV, five full `global_history.csv` files, five per-cut manifests, remaining memory/execution snapshots, and extracted frozen source tree remain local-only.

The five-cut test regenerates its T3 input and checkpoint histories from the frozen source plus the committed test program, so pre-uploading the old checkpoint histories is not a prerequisite for rerunning the test. They remain required for a complete raw archival mirror. The exact frozen runtime source is required for a clean-clone reproduction.

The hash inventory is not proof that a local-only file is remote. E4-I remains open until the frozen runtime dependency is available from the remote checkout and the five-cut test passes there.
