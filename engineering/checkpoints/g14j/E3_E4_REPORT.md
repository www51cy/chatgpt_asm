# E3/E4 engineering verification — G14-J CSV checkpoint

## Scope

Engineering-first verification using unchanged G14-J `historical-bootstrap-path-b` `DriftProbe`, T3 input, capacity 3, TTL 40,000, and Python 3.13.5. No U1/L567 physical rule was changed. This is not NL54 and is not a new scientific-stage-9 result.

## Reproduction result

The five-cut local continuation test passed on 2026-12-07. Cuts were 0, 1, 24,260, 24,271 and 40,001; total continuation 2,112 ticks; 5/5 PASS. The cut at 24,260 crosses the first birth at tick 24,270. The final cut crosses reclaim/allocation at tick 40,715. The run contains three births at ticks 24,270, 31,720 and 38,387. It has no TTL removal.

## Raw-file synchronization

ZIP upload is not required. Eight raw CSV files (summary, output, selected memory/execution snapshots) are committed individually under `artifacts/E3E4/raw/`. The raw file inventory distinguishes remote files from local-only files.

E4-I remains partial: the 4.37 MB input CSV, five global-history CSVs, five checkpoint manifests, remaining snapshots and extracted frozen runtime source tree are not yet mirrored. The remote repository is not yet independently reproducible from a clean clone.

## Exact limits

This is one class/config/input path in the same Python runtime and exact source version. It does not establish arbitrary scheduler/input coverage, cross-version compatibility, mid-tick restore, TTL-expiry recovery, arbitrary shared mutable-object alias identity, or minimal sufficient-state status.

## Decision

E3/E4 pass within the G14-J scope above. E4-I remote integration remains **partial** until all state-bearing raw files and frozen runtime source are available from a clean Git checkout and the five-cut test is rerun there. E5 remains next only after E4-I closure. Scientific stage 9 is unchanged.
