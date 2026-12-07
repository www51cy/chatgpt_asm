# U1-family input/output and matrix/CSV contract v0.1

## Purpose

Provide a read-only, lossless, reproducible representation of actual machine input, per-node memory matrices, execution state and event output. The runtime continues to compute in memory; CSV is the exchange/audit/research format, not a per-tick disk I/O requirement and not a new physical rule.

## Matrix semantics

At tick `t` and explicitly named observation phase `φ`, define the memory matrix

\[
M_{t,\phi}\in(\{\bot,0,1,2\})^{n_t\times92},\qquad n_t=|\text{nodes}_t|\leq\text{capacity}.
\]

- One row per currently allocated node, including pending/unfilled children.
- Rows are sorted by UID; UID is the row identity and is stored explicitly.
- Do not equate UID with a physical slot index.
- Columns `m00`…`m91` are zero-based memory addresses.
- Values are `0`, `1`, `2`, or `\N` (`\N` means unfilled/None, never zero).
- The 48-state projection is `m00`…`m47`; the program projection is `m48`…`m91`.
- The 48-state layout is three 14-trit sections, three selector trits and three rule trits. The 44-trit program is eleven 4-trit instruction words.

A fixed `capacity × 92` display may be derived only with a separate row-to-UID map and explicit empty rows. It is not the primary storage identity.

The execution matrix is a separate per-UID table because its fields have mixed types and semantics; it is not folded into the trit memory matrix.

## Canonical CSV tables

### `runs.csv` — immutable run identity/configuration

One row per run. Required information: `run_id`, `base_id`, exact source pin/tree hash, profile, input-law identifier, input-tape SHA256, initial-state/program hashes, capacity, TTL, scheduler and seed, mode, gate coupling, active mechanism flags, budget and software version. Record both configuration labels and effective implementations resolved from the source/MRO.

### `inputs.csv` — external input

One row per consumed Unicode scalar per tick:
`run_id,tick,character,codepoint,utf8_hex`.
The run manifest names the input law. Single-scalar validation follows the source input contract; reject surrogate code points and multi-scalar-per-tick records. Preserve the exact tape hash and tick coverage.

### `memory.csv` — matrix snapshots

One row per `(run_id,tick,phase,uid)`, followed by `m00`…`m91`. `phase` must be an actually instrumented phase. The first prototype supports `post_tick` snapshots only.

### `execution.csv` — node execution state

One row per `(run_id,tick,phase,uid)` with:
`parent_uid,generation,born_tick,live,pc,ptr,reg,child_uid,halt,fault`.
`reg` can be `\N`; parent/child sentinels retain their exact engine meaning. Age may be derived from `tick - born_tick` only when the selected phase and TTL semantics make that interpretation valid.

### `events.csv` — machine event output

Append-only event ledger with:
`run_id,tick,ordinal,event_type,uid,related_uid,payload_json`.
The raw event tuple payload is preserved. Known event mappings (`ALLOC`, `BIRTH`, `RECLAIM`, `RESEAL_IGNORED`) are normalized without dropping their original payload.

### `relations.csv` — sparse dynamic relationships (next implementation)

Typed edge rows for parent/child, founder/depth, validated-copy pairs, per-address leases and register-source provenance. Do not densify sparse relationships unless a specific mathematical analysis requires an adjacency matrix. This table is specified but not yet implemented in the prototype.

### `results.csv` — run-level derived output (future)

Summary counts and terminal observations derived from raw ledgers. Never substitute summaries for the event or state records from which they were computed.

## Serialization rules

- UTF-8 with BOM (`utf-8-sig`) to match the existing `asm_core.csv_export` writer.
- Fixed header order, stable row ordering, decimal integer trits and explicit `\N` null sentinel.
- One run identity across every table; each record carries `run_id`.
- Tick values are zero-based and refer to the source engine's input/execution tick.
- Preserve the exact source input tape hash and all unconsumed suffixes needed for replay.
- Large input/event tables should be streamed; do not materialize a whole long run's CSV rows in memory unnecessarily.

## Checkpoint is not the same as CSV observation

`memory.csv` plus `execution.csv` is not a complete restart checkpoint. Exact continuation also requires all future-relevant global and dynamic state: `nextid`, tick/input cursor and remaining tape identity, capacity/TTL/configuration, scheduler RNG state where applicable, validated pairs, lease sets, register-source state, parent/founder metadata as required by the path, and any output-ledger offsets/state needed for exact resumed output. This full checkpoint format is not yet implemented or accepted.

## Observation noninterference

The adapter may only read state. It must not call `step`, mutate nodes, change registers, consume RNG, alter counters, or change scheduler order. The G14-J T3 test compared an unobserved run with a run captured through the adapter for 24,271 ticks; physical/dynamic state was compared every tick and event/provenance ledgers at the end. They matched, including the birth at tick 24,270.

## Existing implementation and extension boundary

The archived `asm_core.csv_export` already writes structured run/input/collection tables and 48-trit state-transition fields (`pre_input`, `input_state`, `post_input`, selector and rule projections). It does not by itself export the full 92-trit cell memory, all per-node execution registers, all dynamic history or a complete restart checkpoint.

The new `state_matrix.py` prototype adds read-only 92-trit memory snapshots, execution rows, Unicode-scalar input rows, and normalized event rows. It does not modify or import into the frozen core. `relations.csv`, full runtime/global-state export, phase-level hooks and exact checkpoint restore remain E3/E4 work.
