# E5 phase-aware observation prototype

This directory contains a read-only observer mixin and two tests:

- `phase_observer.py`: five hooks at actual method boundaries; callback state lives outside the machine in a weak-key map.
- `test_phase_observer.py`: fake-engine ordering and no-instance-state tests.
- `test_g14j_phase_integration.py`: 24,271-tick paired G14-J T3 integration, per-tick state comparisons, and exact replay of the four birth-window phase CSVs.
- `test_g14j_phase_long.py`: 160,000-tick real G14-J T3 run covering an actual changed gate write and TTL removal; validates 800,000 callbacks and exact baseline event/copy-write/removal fingerprints.

Set `ASM_G14J_SOURCE_ROOT` to the exact extracted G14-J frozen source root containing `prior.py`, `run.py`, and `source/asm_core/`. Run from repository root:

```bash
ASM_G14J_SOURCE_ROOT=/path/to/G14J_FROZEN_CORE PYTHONPATH=engineering/observation:engineering/interfaces python -m unittest -v engineering.observation.test_phase_observer engineering.observation.test_g14j_phase_integration engineering.observation.test_g14j_phase_long
```

The test imports the repository's state-matrix interface and the exact frozen engine source. The frozen source tree is currently locally available but not fully mirrored in this repository, so this test is not yet clean-clone reproducible from GitHub alone.

See `E5_PHASE_OBSERVER_REPORT.md`, `E5_GATE_TTL_REPORT.md`, `artifacts/E5/raw/`, and `artifacts/E5/raw/gate_ttl/` for the verified snapshots.


## E5-S real-machine integration tests

- `test_g14j_transition_stream.py`: captures the actual tick-106 `post_ttl` → `post_gate` transition on G14-J T3 and verifies address 76 (0→1), fault recovery and PC movement in streamed transition rows.
- `test_g14j_incremental_checkpoint.py`: runs the exact G14-J T3 path for 80 ticks, writes 25-tick-bounded checkpoint/delta segments, replays to an exact checkpoint, restores a fresh identical observer pool and verifies 40 subsequent ticks state-for-state.

Run with the exact frozen source root:

```bash
ASM_G14J_SOURCE_ROOT=/path/to/G14J_FROZEN_CORE PYTHONPATH=engineering/observation:engineering/interfaces python -m unittest -v engineering.observation.test_g14j_transition_stream engineering.observation.test_g14j_incremental_checkpoint
```


See `E5S_STREAMING_TRANSITIONS_REPORT.md` for the 39/39 combined test ledger, real G14-J transition witness, checkpoint/replay evidence and limits.
