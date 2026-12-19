# E5 phase-aware observation — G14-J real-path integration

## Scope

This is an engineering observation test on the unchanged G14-J `historical-bootstrap-path-b` `DriftProbe`, T3 input, and the exact source/MRO in the local frozen dependency. No base source file or machine rule was modified. The observer is an external mixin subclass; callbacks are held in a `WeakKeyDictionary`, not in pool state.

## Real hook locations verified from source

The inspected MRO is:

`DriftProbe → FollowProbe → Probe → BootstrapPool → DataflowLeasePool → LocalFlowPool → ExplorationEntryPool → CompletionEntryPool → CyclicConstructionPool → ValidatedCopyLeases → TraceCombined → CombinedPool → MutationRevivalPool → DistributedGatePool → GatedPool → FairPool → Pool`.

- `post_state_law`: after `_update_states` returns.
- `post_ttl`: at entry to `instruction_order`; `FairPool._step` calls it only after the TTL-removal loop.
- `post_gate`: after `MutationRevivalPool.instruction_order` returns; that method runs the distributed gate before returning runnable UIDs.
- `post_ISA`: after the complete `_instr_loop` returns.
- `post_tick`: after the full `_step` returns.

The source-level execution order is confirmed by the actual `FairPool._step` implementation: state update → TTL removal → instruction-order/gate → ISA loop. The observer only adds callbacks at those method boundaries.

## Actual G14-J run

Two independent instances (control and observed) ran the same T3 tape for 24,271 ticks, through the natural birth at tick 24,270.

- 121,355 callbacks were emitted: five per tick, in the declared order for every tick.
- After every tick, all Node slots and the selected dynamic state (`parent_map`, `leases`, `validated`, `reg_source`, `nextid`, `events`, `removed`, `_next_tick`) matched.
- At the terminal boundary, all 73 pool instance fields, every Node slot, RNG state, and step-function identity matched.
- The observer introduced no new pool instance attributes.
- Both runs recorded the same single BIRTH event at tick 24,270.

## Snapshot replay

At tick 24,269 the test records `post_tick`; at tick 24,270 it records all five actual phases. The generated rows were compared as multisets against the four archived raw CSVs:

| File | Rows | Result |
|---|---:|---|
| `phase_memory.csv` | 12 | exact row match |
| `phase_execution.csv` | 12 | exact row match |
| `phase_events.csv` | 1 | exact row match |
| `phase_delta.csv` | 27 | exact row match |

The 27 material changes from tick 24,269 `post_tick` to tick 24,270 `post_state_law` occur in the parent's 48-cell state region. At tick 24,270 the memory matrices remain unchanged across the five within-tick phases; the execution snapshot changes between `post_gate` and `post_ISA`, where the child becomes live and the BIRTH event is recorded.

## Test results

- State-matrix/runtime unit tests: 15/15 PASS.
- JSON checkpoint unit tests: 4/4 PASS.
- Fake-boundary observer unit tests: 2/2 PASS.
- Real G14-J paired 24,271-tick phase integration: 1/1 PASS.
- Real G14-J full 160,000-tick gate/TTL integration: 1/1 PASS.
- GF(3)/matrix math unit tests: 5/5 PASS.
- CSV checkpoint five-cut continuation: 5/5 PASS, 2,112 suffix ticks (separately rerun from a clean local directory).

The 28 unit/integration tests above were rerun together on Python 3.13.5; the five-cut CSV checkpoint test was rerun separately in a fresh directory. The five-cut CSV checkpoint run was also independently rerun against the exact local G14-J source.

## Evidence limits

This establishes a real-path observer integration for this exact G14-J class, MRO, T3 input, and 24,271-tick window. It does not establish all U1/L567 variants, all possible MROs, every TTL-removal boundary, all gate-trigger cases, zero runtime overhead, or a new scientific stage-9 result. The observer is not yet a generic plugin for arbitrary pools. The source tree is not yet fully mirrored into GitHub, so clean-clone remote reproduction remains blocked by that dependency.

## Decision

E5 phase-observer prototype: PASS within the stated scope. E5 as a whole remains open: stream output, phase-delta normalization, bounded incremental checkpoints, and clean-clone source integration remain. U1 and L567 remain frozen and separate; NL54 remains paused pending engineering integration.


## Full 160,000-tick gate/TTL boundary coverage

A second integration test now runs the exact G14-J T3 tape for the full 160,000 ticks. It emits and validates 800,000 phase callbacks (five per tick), with the first changed gate write and first TTL removal captured as raw CSV snapshots.

- First changed gate write: tick 106, UID 0, address 76, 0 → 1.
- Parent state transitions from PC=11/fault=1 at post_ttl to PC=0/fault=0 at post_gate, then PC=1 after ISA.
- First TTL removal: tick 64,270, UID 1 absent from the post_ttl execution matrix.
- Three births: 24,270; 31,720; 38,387. Three TTL removals: 64,270; 78,387; 80,715.
- events, copy_writes and removed SHA256 fingerprints match the archived 160k T3 baseline; generic_writes count is 3,767.
- Eighteen gate/TTL phase CSV files are committed individually under `artifacts/E5/raw/gate_ttl/`; remote SHA256 verification is 18/18.

See `E5_GATE_TTL_REPORT.md` for exact fingerprints, scope and limits.
