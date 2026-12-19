# U1-family input/output, matrix/CSV and checkpoint contract v0.3

## Purpose

Provide a read-only, lossless, reproducible representation of actual machine input, per-node memory matrices, execution state, global runtime state, dynamic relationships and event/observation ledgers. The runtime continues to compute in memory; CSV is the exchange/audit/research format, not a per-tick disk I/O requirement and not a new physical rule.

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

A fixed `capacity × 92` display may be derived only with a separate row-to-UID map and explicit empty rows. It is not the primary storage identity. The execution matrix is a separate per-UID table because its fields have mixed types and semantics; it is not folded into the trit memory matrix.

## Canonical CSV tables

### `inputs.csv` — external input

One row per consumed Unicode scalar per tick:
`run_id,tick,character,codepoint,utf8_hex`.
The run manifest names the input law. Reject surrogate code points and multi-scalar-per-tick records. Preserve the exact tape hash, tick coverage and unconsumed suffix identity.

### `memory.csv` — 92-trit matrix snapshots

One row per `(run_id,tick,phase,uid)`, followed by `m00`…`m91`. Includes pending nodes. Allowed phases are exactly `post_state_law`, `post_ttl`, `post_gate`, `post_ISA`, and `post_tick`; the code rejects labels not emitted by the real G14-J observer hooks.

### `execution.csv` — node execution state

One row per `(run_id,tick,phase,uid)` with:
`parent_uid,generation,born_tick,live,pc,ptr,reg,child_uid,halt,fault`.
`reg` can be `\N`; parent/child sentinels retain their exact engine meaning.

### `runtime.csv` — global runtime/configuration state

Key/value rows:
`run_id,tick,field,value_json`.
Includes the effective profile record, MRO, source/input identity, input cursor and remaining-tape hash, scheduler/RNG state, next UID, capacity, TTL, mode, gate coupling, mechanism flags and scalar counters. Callable identity is recorded by module/qualified name; source hashes pin the implementation.

### `relations.csv` — sparse dynamic relationships

Typed edge rows:
`run_id,tick,relation_type,source_uid,target_uid,attribute,value_json`.
The current exporter captures ancestry/founder-depth, current child pointers, validated-copy pairs, per-address leases and register-source provenance. Keep sparse relations as edges; only derive adjacency matrices when a specific mathematical analysis requires them.

### `events.csv` — normalized machine event output

Append-only event rows:
`run_id,tick,ordinal,event_type,uid,related_uid,payload_json`.
The original event tuple tail is preserved in `payload_json`; common UID fields are additionally indexed into columns.

### `ledger.csv` — dynamic observation and provenance ledgers

Generic rows:
`run_id,tick,ledger_name,ordinal,key_json,value_json`.
The exporter streams list, dictionary and set attributes not already represented as core node state, runtime scalars or typed relations. Dictionary keys and values are retained as JSON; set members are retained in `key_json`. This captures experiment ledgers such as writes, provenance, copy checks, traces, snapshots and per-tick UID observations. Unclassified instance attributes and unsupported ledger values fail closed rather than being silently omitted or stringified.

### `runs.csv` and `results.csv` — future normalized views

A one-row-per-run registry and derived run summaries may be added later. They must remain projections of the raw input/state/runtime/relation/event/ledger records, never replacements for them.

## Serialization rules

- UTF-8 with BOM (`utf-8-sig`) to match the existing `asm_core.csv_export` writer.
- Fixed header order, stable row ordering, decimal integer trits and explicit `\N` null sentinel.
- One run identity across every table; each record carries `run_id`.
- Tick values are zero-based and refer to the source engine's input/execution tick.
- Large input/event/ledger tables are streamed; do not materialize a whole long run's rows in memory unnecessarily.
- Record the exact source pin, MRO and effective method implementations; a configuration label alone is not enough.

## E3 export validation

On the G14-J T3 path at the 24,270 tick boundary, the prototype exported 48 runtime rows, 41 sparse relation rows and 61,643 generic ledger rows (9,550,225 bytes). All non-null JSON cells parsed. Exports from paired identical runs matched, and taking the exports did not change the pool's state.

## Checkpoint is not the same as CSV observation

CSV tables are for analysis, exchange and audit. `checkpoint.py` provides a separate versioned JSON restart envelope with SHA256. It preserves the full pool instance state, Node slots, input tape/cursor, RNG state and Python container semantics used by the inspected path (`Counter` and supported `defaultdict` factories). Restore rejects a different pool class/MRO, step function, profile, Node class or RNG class; unsupported values fail closed.

E4 passed for the inspected G14-J `historical-bootstrap-path-b` T3 profile: checkpoint after tick 24,270, restore into a fresh identical pool, continue through tick 159,999, and compare every tick plus terminal memory/execution/runtime/relation/ledger tables. This is not a cross-version migration format and does not yet establish checkpoint compatibility for other U1 or L567 variants.

## Observation noninterference

The adapter may only read state. It must not call `step`, mutate nodes, change registers, consume RNG, alter counters, or change scheduler order. The G14-J T3 paired-run test compared selected physical/dynamic state every tick for 24,271 ticks and all exported runtime/relation/ledger records at the boundary; they matched, including the birth at tick 24,270.

## Existing implementation and scope

The archived `asm_core.csv_export` already writes structured run/input/collection tables and 48-trit state-transition fields (`pre_input`, `input_state`, `post_input`, selector and rule projections). It does not by itself export the full 92-trit cell memory, all per-node execution registers, all dynamic history or a complete restart checkpoint.

The `state_matrix.py` prototype adds read-only 92-trit memory snapshots, execution rows, Unicode-scalar input rows and normalized event rows. The separate `state_runtime.py` prototype adds global runtime rows, sparse relationship rows and generic ledger rows. They do not modify or import into the frozen core. The G14-J phase observer emits all five declared method-boundary phases. `streaming.py` provides append-only CSV output, `transitions.py` provides typed cross-phase state changes, and `incremental_checkpoint.py` provides exact-version full checkpoints plus bounded delta segments. These tools remain engineering adapters and do not modify the frozen core.


## E5-S1: append-only streaming writer

`streaming.py` provides `CsvStreamWriter`: it writes one validated row at a time, never materializes a source iterable, never silently replaces an existing file, and checks the exact header before append. Structured values must be explicitly JSON-encoded by the caller; `None` is represented by the existing `\\N` sentinel. Long-running streams can flush at a configured row interval.

## E5-S2: canonical transition matrix

`transitions.py` normalizes a real observation boundary into one state frame: per-UID 92-trit memory, per-UID execution fields, global runtime fields and sparse typed relations. `iter_transitions(before, after)` emits deterministic rows using `TRANSITION_FIELDS`:
`run_id,sequence,tick_before,phase_before,tick_after,phase_after,entity_type,entity_id,attribute,change_kind,before_json,after_json,delta_mod3`.

Change kinds distinguish node creation/deletion, memory fill/clear/value change, ordinary execution/runtime change, and relation creation/deletion/change. `delta_mod3` is populated only for a trit-to-trit change (including a trit register); it is blank for fill/clear, PC movement, node lifecycle and relation changes. Birth/death records carry the complete node record. Append-only machine events are streamed separately with `iter_new_event_rows` and the existing `EVENT_FIELDS`.

## E5-S3: bounded incremental checkpoint segments

`incremental_checkpoint.py` stores an exact full checkpoint at the initial boundary and subsequent boundaries no more than `checkpoint_every` ticks apart. Between full checkpoints it streams typed JSON-pointer delta operations into a bounded CSV segment. List suffix growth (including append-only histories) is encoded as an append operation; same-length lists are diffed by index; non-suffix length changes are replaced as a whole. No pickle/eval is used.

The writer retains the previous serialized checkpoint payload and current payload; delta operations are generated and written incrementally rather than accumulated. Each completed segment and checkpoint has SHA256 in `manifest.json`. Replay validates file hashes, run identity, boundary continuity, operation ordinals and before-values, then verifies the reconstructed checkpoint SHA256. The writer is fresh-run only; replay produces a normal exact-version checkpoint that can be restored into a fresh matching pool and continued. It does not claim cross-version migration, cross-MRO portability, or crash-resume of an open writer segment.
