# Recomputable example: §103 checkpoints through the UID-aligned matrix interface

Codex evidence artifact. A self-contained, re-runnable example of the fixed
matrix-interface workflow: **CSV aligns real events → matrix compares
UID-aligned 92-cell states → full checkpoint restores the preimage for matching
counterfactuals**. Analysis only; zero new machine ticks; no physics or
authorization change.

## What this demonstrates

Reading three sealed §103 checkpoints through `state_matrix.py` turns the coarse
"87/92" progress figure into concrete, testable construction constraints —
which exact content/program cells are still empty in the pending child.

## Inputs (raw data is archive-only, per archive rule)

- Archive `ASM_U1_FULL_COVERAGE_CURSOR_103_complete_v1.zip`,
  sha256 `b46da0c001950312cd1a54331c8af774c00892628267501a21cc37d2929f07ea`
  (see `archive103.sha256`). Extract its contents into `run103/` so that
  `start.json`, `control-end.json`, `full-end.json` sit next to
  `run103/SHA256SUMS`. The three checkpoint files are then pinned by those
  `SHA256SUMS` entries.
- Protocol `artifacts/U1_FUTURE_STATE_CLOSURE/address_composition/protocol90.json`
  (supplies seed/shared config and the original input tape path).
- Candidates `engineering/candidates/u1_verified_rule_carry.py`,
  `u1_verified_coverage_cursor.py`, `u1_full_coverage_cursor.py` — the three
  classes whose restore is exercised.

## Command (from repository root, after extracting the archive into `run103/`)

```
export PYTHONPATH="$PWD/engineering/interfaces:$PWD/bases/U1/G14J/source:$PWD"
python artifacts/U1_FUTURE_STATE_CLOSURE/full_coverage_cursor/verify_matrix103.py \
    "$PWD" matrix103.csv
```

`verify_matrix103.py` restores each checkpoint into a fresh pool of the matching
class, re-captures it, and asserts `capture_checkpoint(pool) == checkpoint`
(so a mismatch of even one byte aborts). It then reads the node through
`capture_node_tables` / `memory_rows_to_matrix` and emits one CSV row per
checkpoint. The assertion is what guarantees **zero new ticks / no state drift**:
the matrix is a pure read of the restored preimage.

## Expected output (equals `matrix103.csv`)

| checkpoint | tick | uid | parent | content filled | program filled |
|---|---:|---:|---:|---:|---:|
| start | 33811 | 4 | 2 | 0/48 | 1/44 |
| control-end | 43339 | 4 | 2 | 1/48 | 44/44 |
| full-end | 43339 | 5 | 4 | 47/48 | 40/44 |

For the `full-end` UID5 row the matrix reports `missing_content=[5]` and
`missing_program=[51,63,73,87]` — i.e. **87/92 means exactly one content cell
and four program cells remain empty**, not an undifferentiated progress number.

## Reading (constructive, not a verdict on production)

The five missing cells are the computable construction constraints. The next
question the matrix supports is falsifiable: do these addresses still have a
legal WRITE opportunity, can the candidate route an already-verified path to
reach them, and are the 87 filled cells preserved? Whether the rule actually
participates in recursive production is still decided by the original execution
and matching counterfactuals, not by the matrix alone.

## Re-run record (FACT, 2026-12-10)

Re-executed against the extracted archive checkpoints in this repository's
environment: exit code 0, output **byte-identical** to the committed
`matrix103.csv`, `capture_checkpoint == checkpoint` assertion passed for all
three checkpoints. Zero new machine ticks.

## Boundary

The three checkpoints are read-only preimages; this example adds no run and does
not upgrade §103/§104 or 9b/10. Raw checkpoint payloads stay offline (archive
hash above); the repo keeps the result, verifier and this recipe. D audit of
§103/§104 remains pending.
