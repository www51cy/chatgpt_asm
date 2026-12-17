# M7-T-F2 successful six-slice tick132 run on d282-run (2026-12-17)

Executed the exact A candidate `../m7tf2/` after D independent READY `a0fcf339875d1254f4e3312c570c0d7e8c909ab5` and the conditional A authorization `8eb345e25706d78828e3e08f83faa823434befc0` (`STABLE_HOST_CORRECTION.md`). The single new approval (`logs/approval.json`, SHA256 `b19914e4ef63664b6e51a8c3ae1b41ad13e0c4bedbd91827ca10f3250c2d77f8`) was built from the `0dfdd6ef4787b0068c4c1250a7af7195e4529d66` template and binds failed-attempt commit `03ba1cb700823a6fe83dfa09ba3cf2a2e97fc119`, exact candidate commit `237c9ef36e1978da1ef29a8d5bc1b625b1f823bc`, D READY `a0fcf339875d1254f4e3312c570c0d7e8c909ab5`, A ruling `8eb345e25706d78828e3e08f83faa823434befc0`, host `d282-run` and candidate hashes (`slice132.py` `f7b55af7…`, `PROTOCOL.md` `6a0ad939…`). The old failed marker/work copy and old approval were not reused.

All six explicit slices 0..5 ran once each in order on one fresh 2359-file work copy, all exited 0. No 12-second or 20-second correctness deadline was applied; actual external wall measurements were 24.719904502, 23.903906878, 23.845690143, 24.295395705, 24.492985125 and 15.777165190 seconds. Slices 0..4 each exceeded 20 seconds and completed legally, confirming the stable-host correction.

Final machine result: `U=A2244 / v=4620`; `units=2245`, `issued=2244`, `obs=2244`, `archives=133`, `requests=4620`, `publication=1`, `conflicts=0`; 4 new advances, 5 new observations, 1 new archive, 10 new authority transactions, zero new references. Terminal DB SHA256 `81aa9e4ecf69121fc76828f884d5ee9b41fbc0ab5f8d9ec504526c75c70356e0`, integrity `ok`.

## Contents

- `logs/approval.json`: the single execution approval. `logs/slice-{0..5}.{stdout,stderr,time,external.json}`: actual slice invocations, external wall measurements, GNU time and RSS.
- `build_approval.py`, `run_slice.py`: the scripts that built the approval from the fixed template and invoked each slice once with `/usr/bin/time -v`.
- `delta/**/*.gz`: single-file lossless gzip of every actual new/changed state file in the terminal work copy: `TF_ORIGIN.json`, `TF_CUT-0..5.json`, `TF_OPERATIONS.jsonl`, final `integrated/authority/ledger.db`, new observations `integrated/writer/obs/000000002241..2244.unit`, and the new segment pair `integrated/writer/segments/000000002228-000000002244.{json,jsonl.gz}`. `RAW_SHA256SUMS` lists original relative names and SHA256 of the decompressed original bytes.
- `state/work132_inventory.json.gz`: final work inventory (2360 files, 11 directories).
- `state/work_diff_vs_source.json`: exact diff against the untouched 2359-file source copy (14 added, 13 removed units reclaimed by slice 5, one changed DB, and the slice-0 residue-directory rename).
- `state/terminal_check.json`: independently derived terminal counts, token, cut/log summaries, marker absence, source-identity and inventory checks.
- `verify_success.py`: self-contained replay of saved raw files (gzip decompression, `RAW_SHA256SUMS`, approval/cut/origin/operations checks, inventory chain for slice 5, SQLite counts/integrity/token). `verified.json` is its actual output.
- `SHA256SUMS`: SHA256 of every stored file in this directory except itself (gzip files hashed as stored; see `RAW_SHA256SUMS` for plaintext hashes).

## Verify

    python3 -B verify_success.py . > checked.json
    cmp checked.json verified.json
    sha256sum -c SHA256SUMS

The untouched 2359-file source was not modified; the failed old work copy was left untouched; the terminal successful work copy remains at `/tmp/asm_ext_host_tf2_20261217/work132`. Old files are referenced by SHA256 in `../live132_stopped/inventory.json` and the approved source inventory digest `0e953880…`; removed reclaimed units remain available there and were not duplicated here.

## Boundaries

This archive records executor results only. D independent post-audit and A's decision on the remaining 204 units/ninth group are separate and not claimed here. M5 remains the sole formal authority; 9a bounded, 9b/10 and I1/I2 not passed; no later units, ninth group, window expansion, reference recomputation, marker deletion, M5 replacement or physical/observer/authority/archival algorithm change; frozen physics unchanged; CI/deployment paused.
