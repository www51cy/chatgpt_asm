# U1-family input/output and matrix/CSV contract v0.2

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

One row per `(run_id,tick,phase,uid)`, followed by `m00`…`m91`. Includes pending nodes. The current prototype supports `post_tick` snapshots only; the code rejects uninstrumented phase labels.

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

The combined CSV tables now capture the inspected path's node state, scalar runtime/configuration, RNG state, input identity/cursor, typed dynamic relations and list/dict/set ledgers. They are still not an accepted restart checkpoint: restore code must reconstruct the correct classes/source version, input suffix, RNG, nodes, relations, ledgers and cursors, then prove uninterrupted and resumed runs are identical. This restore/equivalence work is E4 and has not yet passed.

## Observation noninterference

The adapter may only read state. It must not call `step`, mutate nodes, change registers, consume RNG, alter counters, or change scheduler order. The G14-J T3 paired-run test compared selected physical/dynamic state every tick for 24,271 ticks and all exported runtime/relation/ledger records at the boundary; they matched, including the birth at tick 24,270.

## Existing implementation and scope

The archived `asm_core.csv_export` already writes structured run/input/collection tables and 48-trit state-transition fields (`pre_input`, `input_state`, `post_input`, selector and rule projections). It does not by itself export the full 92-trit cell memory, all per-node execution registers, all dynamic history or a complete restart checkpoint.

The `state_matrix.py` prototype adds read-only 92-trit memory snapshots, execution rows, Unicode-scalar input rows and normalized event rows. The separate `state_runtime.py` prototype adds global runtime rows, sparse relationship rows and generic ledger rows. They do not modify or import into the frozen core. They currently capture `post_tick` only and have no checkpoint restore implementation.
