# E3/E4 engineering verification — G14-J CSV checkpoint

## Scope

Engineering-first verification using unchanged G14-J `historical-bootstrap-path-b` `DriftProbe`, T3 input, capacity 3, TTL 40,000, and Python 3.13.5. No U1/L567 physical rule was changed. This is not NL54 and is not a new scientific-stage-9 result.

## Reproduction result

A clean working directory was created, the nested frozen source archive extracted, and `test_checkpoint.py` rerun on 2026-12-07.

| Completed-tick cut | Continuation | Instance fields | Node slots | Result |
|---:|---:|---:|---:|---|
| 0 | 1 | 73 | 12 | PASS |
| 1 | 100 | 73 | 12 | PASS |
| 24,260 | 11 | 73 | 12 | PASS |
| 24,271 | 1,000 | 73 | 12 | PASS |
| 40,001 | 1,000 | 73 | 12 | PASS |
| **Total** | **2,112** | | | **5/5 PASS** |

Each cut restores from CSV into a freshly constructed known class. The test compares all instance fields, all Node slots, typed history values, RNG state and callable identity at cut and terminal states. Every continuation tick compares Node slots plus `parent_map`, `leases`, `validated`, `reg_source`, `nextid`, and `_next_tick`.

The cut at 24,260 crosses the first birth at tick 24,270 and reproduces it after restore. The final cut crosses reclaim/allocation at tick 40,715. The run contains three births at ticks 24,270, 31,720 and 38,387. It has no TTL removal, so TTL-expiry recovery remains untested. An altered checkpoint CSV is rejected by the manifest hash check. The 160,000-scalar T3 input CSV roundtrip passes.

## Checkpoint representation

- `memory.csv`: UID-indexed 92-trit memory matrix, preserving null as `\\N`.
- `execution.csv`: 12 Node slots separate from memory.
- `global_history.csv`: typed scalar/list/set/dict/Counter instance fields and ordered entries.
- `manifest.json`: schema, completed-tick cursor, phase, frozen-source digest, Python version, class/law identity, RNG state, node order, input hashes, and CSV hashes.

The `initial` boundary is distinct from `post_tick`. Uninstrumented mid-tick phases remain rejected.

## Exact limits

This is one class/config/input path in the same Python runtime and exact source version. It does not establish arbitrary scheduler/input coverage, cross-version compatibility, mid-tick restore, TTL-expiry recovery, or arbitrary shared mutable-object alias identity. It is not a minimal sufficient-state proof. The frozen source digest does not cover the checkpoint converter code; Git commit identity pins that code in this repository revision. CSV hashes are integrity checks, not signatures against malicious manifest replacement.

The nested frozen archive's original manifest has four referenced data files absent (`C.json`, `W.json`, `ref11.json`, `trace.json`); they were not dependencies of this T3 run. Do not describe the historical archive as fully complete.

## Decision

E3/E4 pass **within the scope above**. E4-I remote integration is still partial until the frozen dependency archive and the four experiment volumes are available from the repository or an explicitly versioned artifact location, and a clean clone can reproduce the test without manually sourcing missing files. E5 remains the next engineering task only after that integration gap is closed. Scientific stage 9 is unchanged.
