# M7-T-G actual read-only qualification at real 2244 (2026-12-17)

Ran the exact A candidate `/tmp/d09_m7te_audit/m7tg/continue2244.py` (SHA256 `0b934ead5778346df56a04d1acda54917b28b3609c02ad0f01f86db6a0d1634b`, matching `../m7tg/continue2244.py`) once with `qualify` against the real 2360-file terminal source `/tmp/asm_ext_host_tf2_20261217/work132` and the committed evidence `../live132_tf2`. Host `d282-run` identity verified before the call (`logs/host_identity.txt`).

Actual result: exit 0, external wall `14.742541348` s, GNU time `0:14.74`, max RSS `96080` KiB, stderr empty. Status `READY_2244_ZERO_ADVANCE_WAIT_D`; token `{u:2244, a:2244, v:4620, locked:false}`; head `{index:2244, digest:6f36b002…, state:fd632d96…}`; `history_rows=2244`, `requests=4620`, `leases=84`; all five unauthorized negative actions rejected (`NO_ADVANCE_AUTHORIZATION` / `NO_PUBLICATION_AUTHORIZATION`); `new_advances=0`, `new_authority_transactions=0`; source and temp copy both 2360 files and unchanged; source DB SHA `81aa9e4e…` unchanged.

## Contents

- `logs/host_identity.txt`: actual host, machine-id, boot-id, Python/Node versions, disk/FD/memory snapshot.
- `logs/qualify.{stdout,stderr,time,external.json}`: actual command output, GNU time/RSS and nanosecond external wall measurement.
- `state/source_check.json`: source/evidence/dependency identity bound before qualification (inventory raw SHA `9c6bc8b7…`, candidate/protocol/closure/resume/M5 hashes, terminal check `cc3b31bf…`).
- `run_qualify.py`: single invocation wrapper (`/usr/bin/time -v`, exclusive output files, external wall JSON).
- `result.json`: condensed actual output with source/candidate bindings.
- `verify_qualify.py` + `verified.json`: self-contained verification of the saved raw files and their constants.
- `SHA256SUMS`: SHA256 of every file in this directory except itself.

## Verify

    python3 -B verify_qualify.py . > checked.json
    cmp checked.json verified.json
    sha256sum -c SHA256SUMS

## Boundaries

This package records only the read-only `qualify` step authorized conditionally by `../m7tg/AUTHORIZATION.md`. It is not D admission, not an approval, and creates zero advances, zero authority transactions and zero references. No source file was modified. M5 remains the sole formal authority; 9a bounded, 9b/10 and I1/I2 not passed; frozen physics unchanged; CI/deployment paused.
