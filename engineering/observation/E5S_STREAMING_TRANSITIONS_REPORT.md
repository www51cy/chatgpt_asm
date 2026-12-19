# E5-S: streaming, unified transitions and incremental checkpoint report

## Scope and frozen-base boundary

- Runtime: Python 3.13.5.
- Machine: exact G14-J / M6c16-A `historical-bootstrap-path-b` source and T3 tape.
- No frozen machine source, ISA, scheduler, state law, TTL or gate rule was changed.
- This is an engineering observation/restart result, not a natural-evolution positive result.

## Interface consistency repair

The remote `state_matrix.py` phase whitelist was stale: it accepted only `initial/post_tick` while the actual observer emits five method-boundary phases. It now accepts exactly:
`post_state_law`, `post_ttl`, `post_gate`, `post_ISA`, `post_tick`.
The matrix test now verifies all five accepted phases and rejects an uninstrumented label. This aligns the actual observer, state matrix, tests and CSV contract.

## E5-S1: streaming output

`engineering/interfaces/streaming.py` adds `CsvStreamWriter`:
- one row at a time; iterable is not materialized;
- exact schema enforcement and nested-object rejection;
- no implicit overwrite of an existing nonempty file;
- append mode validates the existing header before writing;
- UTF-8-SIG header and CRLF records; configurable flush cadence.

Unit tests cover generator streaming, append/readback, header mismatch and row-shape rejection. The real tick-106 transition integration writes the captured transition rows through this writer and verifies the CSV readback.

## E5-S2: canonical transition matrix

`engineering/interfaces/transitions.py` builds one frame from the actual 92-trit memory matrix, per-node execution rows, global runtime rows and sparse typed relations. It emits a deterministic typed transition stream. Machine event rows are separately streamed by absolute event ordinal, using only the newly appended suffix.

The transition schema is:
`run_id,sequence,tick_before,phase_before,tick_after,phase_after,entity_type,entity_id,attribute,change_kind,before_json,after_json,delta_mod3`.

Structural and numeric changes remain distinct:
- node birth/death is one complete node-record change;
- memory `None → trit` and `trit → None` are `filled/cleared`;
- trit-to-trit memory/register changes use `changed` and carry `delta_mod3`;
- PC, pointer, runtime and relation changes do not receive GF(3) arithmetic.

### Real gate-write witness

The actual G14-J T3 run captured tick 106 at `post_ttl` and `post_gate`:
- memory address 76: 0 → 1;
- UID0 fault: 1 → 0;
- UID0 PC: 11 → 0.

The transition CSV reproduced these typed values and row sequence exactly. This is a direct phase-level observation of the previously audited gate-before-ISA path; it is not a new causal intervention.

## E5-S3: bounded incremental checkpoints

`engineering/interfaces/incremental_checkpoint.py` stores:
- an exact full checkpoint at the starting boundary;
- subsequent full checkpoints at boundaries no more than `checkpoint_every` ticks apart;
- a streamed JSON-pointer delta CSV segment between checkpoints;
- a manifest with checkpoint/segment boundaries, row counts and SHA256.

List suffix growth is encoded as an append operation (avoiding repeated full copies of append-only histories); same-length lists are diffed by index; other list-length changes are represented as a whole-list replacement. Operations are yielded and written one at a time. Replay applies rows incrementally, validates each before-value, run ID, ordinal and tick boundary, verifies segment/checkpoint file hashes, and checks the reconstructed checkpoint SHA256.

The writer pins one pool instance, rejects checkpoint intervals above the configured bound, and refuses to close successfully if the pool has advanced beyond the last recorded boundary. It is currently a fresh-run writer; it does not resume appending to an interrupted open segment.

### Real G14-J checkpoint/replay witness

- 80 T3 ticks, with a maximum checkpoint interval of 25 ticks.
- Full checkpoints at next-tick boundaries 0, 25, 50 and 75; a final 75→80 delta segment.
- Replay from the initial checkpoint and from a middle checkpoint reconstructs the same verified checkpoint payload.
- Restore into a fresh identical G14-J observer pool succeeds.
- The restored and continuous pools match state-for-state for the following 40 ticks (80–119), including Node slots, all Pool instance fields, RNG and step-function identity.

This validates exact restoration/continuation for the inspected path over this test window. It does not yet establish 160,000-tick incremental-log stress performance.

## Final test results

Combined suite: **39/39 PASS**, Python 3.13.5, 11.4 seconds.

| Suite | Passed |
|---|---:|
| State matrix/runtime | 15/15 |
| Existing JSON checkpoint | 4/4 |
| Streaming/transition unit tests | 6/6 |
| Incremental checkpoint unit tests | 3/3 |
| Fake observer tests | 2/2 |
| Paired 24,271-tick phase test | 1/1 |
| Full 160,000-tick phase/gate/TTL test | 1/1 |
| Real gate transition streaming | 1/1 |
| Real incremental checkpoint/replay | 1/1 |
| GF(3)/matrix math | 5/5 |
| **Total** | **39/39** |

## Evidence limits and remaining work

1. All real-machine evidence is restricted to the exact G14-J `historical-bootstrap-path-b` MRO/configuration and T3 input; it does not automatically generalize to other U1 variants or L567.
2. Incremental checkpoint/replay was run for 80 ticks plus a 40-tick continuation, not the full 160,000-tick horizon. Large-ledger CPU/RAM/disk pressure measurements remain.
3. The delta writer is fresh-run only. Recovery from a process interruption during an open segment and safe continuation of the same writer log remain unimplemented.
4. E4-I clean-clone reproduction remains open because the exact frozen G14-J runtime source tree is not fully mirrored in this repository. The raw E3/E4 archival mirror is also incomplete.
5. No NL54 run was performed; no new Stage-9 or Stage-10 scientific claim is made.

## Decision

E5-S1, E5-S2 and E5-S3 prototypes pass their present unit and exact-path integration gates. Continue with long-window pressure/recovery-boundary testing and connect the unified transition stream to the existing GF(3)/relation analysis. Keep the PR Draft and main unchanged until the exact frozen source dependency and clean-clone reproduction are resolved.
