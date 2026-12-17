# M7-T-G successful twelve-tick run 133..144 on d282-run (2026-12-17)

Executed the exact A candidate `../m7tg/` (`continue2244.py` SHA256 `0b934ead5778346df56a04d1acda54917b28b3609c02ad0f01f86db6a0d1634b`, `PROTOCOL.md` SHA256 `d5317b1e4e67e29791e7e99a5c3962598c0edfb915522bbb50b83d0b088d55cf`) after D independent READY `534a1cc1a6317d00e41cd7fc1b2b9ffbf51f7306` and A conditional authorization `0f7f47cf64c9e65cc8c10df92222b57da6099bed` (`../AUTHORIZATION.md`). The single approval (`logs/approval.json`, SHA256 `dce33c7d30b05996799be51976cb4c54899ab3c645f1a21d7b0e57f526729ac1`) binds the real 2360-file 2244 source inventory, source DB, root/prior, closure/resume hashes, host `d282-run`, and the fixed plan totals.

All twelve ticks 133..144 ran once each in order on one fresh work copy (`/tmp/asm_ext_host_tg_20261217/work2448`), all exited 0 with empty stdout/stderr. External wall measurements (nanosecond wrapper): 188.460006106, 206.295725886, 221.294517237, 240.158244041, 255.168796697, 273.050745897, 291.016290207, 308.079226187, 323.709155342, 340.273186603, 362.298774044, 384.403411542 seconds; GNU time max RSS 107116–150364 KiB.

Final machine result: `U=A2448 / v=5040`; `units=2449`, `issued=2448`, `obs=2448`, `archives=145`, `requests=5040`, `publication=2`, `conflicts=0`; 204 new actual advances, 204 new reference advances, 420 new authority transactions, 12 new archives, 1 new publication (dynamic group 8, observations/index 2177..2448, 16 segments, 272 packaged observations), zero new reference beyond plan, trusted pack leases final 9. Terminal DB SHA256 `b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69`, integrity `ok`. Terminal token: `{u:2448, a:2448, v:5040, locked:false, unit:9af729c8b918b137bceed1ba5e33d15e2a2f2d953a76bdbacf6a2a29d4f68331, archive:395b8d6c52ff70f8049408c43f177af81bc1ed9e37269f50c97ef5de0e27600d}`; head `{index:2448, digest:9af729c8…, state:758521de…}`.

## Contents

- `logs/approval.json`, `logs/host_identity.txt`: the single execution approval and host snapshot. `logs/tick-{133..144}.{stdout,stderr,time,external.json}`: actual tick invocations, GNU time/RSS, external wall clocks.
- `run_tick.py`: wrapper invoking the candidate once per tick with `/usr/bin/time -v` and recording external nanosecond wall bounds.
- `delta/**/*.gz` + `RAW_SHA256SUMS`: single-file lossless gzip of all 460 actual raw terminal files, with SHA256 of decompressed original bytes. Includes terminal `integrated/authority/ledger.db`, `TG_ORIGIN.json`, `tg-operations.jsonl`, 12 `tg-reference-*.json`, 12 `tg-tick-*.json`, 204 new `plain/` units, 204 new `integrated/writer/obs/` originals and 12 segment manifest+body pairs extracted from `integrated/packs/group-08.pack`, plus `integrated/packs/group-08.pack`.
- `state/work_inventory.json.gz`: terminal inventory, 2515 files / 11 directories. `state/work_diff_vs_source.json`: exact diff against untouched 2360-file 2244 source (231 added, 76 removed, 1 changed DB). `state/terminal_check.json`: independently derived terminal counts, token, publication records, diff and raw-file hashes.
- `verify_success.py` + `verified.json`: self-contained stdlib replay of the saved raw files (460 gzip/SHA checks, approval/terminal DB, full 16-segment 272-observation chain replay, 204 plain/obs bindings, per-tick records/references/logs/leases/operations, inventory/diff/markers/old packs).
- `accept_terminal.py` + `state/full_acceptance.json`: full terminal machine acceptance using the fixed dependency tree read-only: original scene inventory match, old work132 rows preserved in all tables, publication g7+g8 records, micro-action checker over all 204 new observations (529888 words, 26187 ports, 1200 links; two tampered negatives rejected), isolated copy reopen `recover → BUDGET_END` at 2448 with D=U, O(U), 2448 history rows, 5040 requests, five out-of-range/unauthorized commands rejected, zero advance worker calls, scene and copy unchanged.
- `SHA256SUMS`: SHA256 of every stored file in this directory except itself (gzip files hashed as stored; see `RAW_SHA256SUMS` for decompressed originals).

## Verify

    python3 -B verify_success.py . > checked.json
    cmp checked.json verified.json
    sha256sum -c SHA256SUMS

The untouched 2360-file source `/tmp/asm_ext_host_tf2_20261217/work132` was not modified; the terminal 2515-file work copy remains at `/tmp/asm_ext_host_tg_20261217/work2448` and matches `state/work_inventory.json.gz`.

## Boundaries

This archive records executor results only; D independent post-audit of the 2448 terminal/ninth group and A's ruling on delivery are separate and not claimed here. No window expansion, no reference recomputation, no marker deletion, no M5 replacement, no frozen physics/observer/authority/archival algorithm change; M5 remains sole formal authority; 9a bounded, 9b/10 and I1/I2 not passed; CI/deployment paused.
