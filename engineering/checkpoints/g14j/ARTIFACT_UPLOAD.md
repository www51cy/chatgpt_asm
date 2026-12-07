# E3/E4 raw-file synchronization status

ZIP upload is not required. The former four ZIPs were local packaging containers only. GitHub stores the experiment as original, uncompressed CSV/JSON/source files.

## Mirrored
See `artifacts/E3E4/raw/README.md` for the eight raw CSV files committed individually.

## Remaining archive files
See `artifacts/E3E4/RAW_ARTIFACTS.sha256` for exact local byte lengths and SHA256 values. The original 25-file E3/E4 raw inventory is only partially mirrored: eight files are present. The 4.37 MB input.csv, five global_history.csv files, five manifests, remaining memory/execution snapshots, and extracted G14-J runtime source remain local-only.

The five-cut test program deterministically regenerates input.csv and checkpoint histories from T3 plus the frozen source. Therefore these old snapshots are required for a complete raw archive mirror, but not for re-running the test. The exact frozen source tree is the essential clean-clone runtime dependency.

Do not substitute summaries for state-bearing CSVs. Do not claim a local-only hash as a remote file.

## Acceptance
E4-I closes when the exact frozen runtime dependency is available from the remote branch, a clean clone reproduces the five-cut test, and all code/source hashes match. Complete raw snapshot mirroring is tracked separately; if any files remain local-only, they must remain explicitly labelled as such. Main remains unchanged and the PR stays Draft.
