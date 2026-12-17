# External host preflight (2026-12-17): synthetic 180-second fixture

Non-ASM host acceptance evidence executed under `../EXTERNAL_HOST_PREFLIGHT_AUTHORIZATION.md`.
No machine advances, reference generation, authority transactions, or approvals are included.

## Contents

- `raw/fixture180/*.gz`: single-file lossless gzip of the actual fixture outputs
  (`fixture.db`, `heartbeat.jsonl`, `result.json`). `RAW_SHA256SUMS` lists original
  names with SHA256 of the decompressed original bytes.
- `run_observation.json`: exact commands, exit codes, UTC wall bounds, external wall
  elapsed time, stdout/stderr hashes.
- `logs/run.stdout`, `logs/run.stderr`, `logs/verify.stdout`, `logs/verify.stderr`:
  original small logs preserved as-is.
- `environment.json`: actual host identity, CPU/memory/disk/FD/cgroup, tool versions,
  DNS and Git network checks, no credentials or keys.
- `verify_fixture.py`: self-contained replay of all saved raw files (gzip decompress,
  RAW_SHA256SUMS check, deterministic 180-step digest chain, SQLite rows/integrity,
  result.json equality). `verified.json` is its actual output.
- `SHA256SUMS`: SHA256 of every stored file in this directory except `SHA256SUMS` itself
  (storage bytes: gzip files are hashed as stored; see `RAW_SHA256SUMS` for plaintext hashes).

## Verify

    python3 -B verify_fixture.py . > checked.json
    cmp checked.json verified.json
    sha256sum -c SHA256SUMS

The fixture is synthetic and low-load. Passing it is host transport evidence only:
it is not ASM evidence, not a full-load or power-loss host qualification, and does not
authorize any ASM advance or positive slice run.
