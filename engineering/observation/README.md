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
