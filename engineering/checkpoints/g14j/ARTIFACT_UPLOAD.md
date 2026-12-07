# E3/E4 raw-file synchronization status

ZIP upload is not required. The former four ZIPs were local packaging containers only. GitHub stores the experiment as original, uncompressed CSV/JSON/source files.

## Mirrored
See `artifacts/E3E4/raw/README.md` for the eight raw CSV files committed individually.

## Still required
See `artifacts/E3E4/RAW_ARTIFACTS.sha256` for exact local byte lengths and SHA256 values. Remaining files include the full 4.37 MB input.csv, all five global_history.csv files (three are large), five checkpoint manifests, the missing memory/execution snapshots, and the extracted G14-J runtime source tree.

Do not substitute summaries for state-bearing CSVs. Do not regenerate histories from output.csv.

## Acceptance
E4-I closes only when every required raw file is present at its exact path, byte lengths and SHA256 values match, and a clean Git clone can restore the frozen runtime and rerun all five checkpoint tests. Until then E4-I is partial. Main remains unchanged and the PR stays open.
