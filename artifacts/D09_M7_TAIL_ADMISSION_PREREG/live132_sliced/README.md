# M7-T-F six-slice attempt on d282-run: STOPPED at slice 0 (2026-12-17)

Executed under `../m7tf/AUTHORIZATION.md` (commit `0dfdd6ef4787b0068c4c1250a7af7195e4529d66`, parent `cd953fbae157170c2617b89c8e19a6ce57b96f97`) on the preflight host `d282-run`. The authorized slice 0 returned exit 1 before its mutating group, preserving `TF_IN_PROGRESS.json` and `TF_FAILURE.json`. Per authorization no retry was made and slices 1..5 were not launched. No machine advance, authority transaction, reference, or archive occurred.

## Contents

- `logs/approval.json`: the single approval generated from the fixed authorization commit plus `a_authorization_commit` (SHA256 `24f7b16e98c633bcdc335abfaee373cdf0d08745790d3a7d34c669a945f9e6a7`).
- `logs/slice-0.{stdout,stderr,time,external.json}`: the actual slice-0 invocation (exit 1, GNU time wall 0:15.19, max RSS 109196 KiB, external wall 15.19860664 s).
- `precondition_failure/slice-0.*`: first invocation attempt preserved verbatim; it failed at lock-file open because the new work parent directory had not yet been created (`FileNotFoundError: .../work132.tf.lock`). No work directory, lock, marker, or ASM state was created by that attempt; the parent directory was then created and the single actual slice-0 invocation was run.
- `delta/**/*.gz`: single-file lossless gzip of the actual terminal new/state files from the work copy: `TF_ORIGIN.json`, `TF_IN_PROGRESS.json`, `TF_FAILURE.json`, `integrated/authority/ledger.db`. `RAW_SHA256SUMS` lists original names and SHA256 of the decompressed original bytes.
- `state/work132_inventory.json.gz`: derived inventory (2362 files, 11 dirs) of the terminal work copy.
- `state/work_diff_vs_source.json`: exact diff against the untouched 2359-file source copy.
- `state/terminal_check.json`: terminal token/counts, marker presence, source identity check, and absence of cuts/new units/observations.
- `state/preverify_qualification.json`: byte-identical `verify_candidate.py` output on this host before execution (SHA256 `674b3d996df3fe462ecb6cda6f043b2b2927c5bbc7e81b2fcc47db9c55a04c75`, equal to `../m7tf/qualification.json`).
- `verify_failure.py`: self-contained replay of the saved raw files (gzip decompress, RAW_SHA256SUMS, failure JSONs, logs, SQLite rows/integrity/token). `verified.json` is its actual output.
- `SHA256SUMS`: SHA256 of every stored file in this directory except itself (gzip files hashed as stored; see `RAW_SHA256SUMS` for plaintext hashes).

## Verify

    python3 -B verify_failure.py . > checked.json
    cmp checked.json verified.json
    sha256sum -c SHA256SUMS

The original 2359-file source was not modified; the terminal work copy is left intact at `/tmp/asm_ext_host_sliced_20261217/work132`. Original files are referenced by SHA256 in `../live132_stopped/inventory.json`; no old files or ZIPs are duplicated here. Boundaries: no D/A signature, no READY; D independent post-audit and A decision remain separate. M5 remains the sole formal authority; 9a bounded, 9b/10 and I1/I2 not passed; frozen physics unchanged; CI/deployment paused.
