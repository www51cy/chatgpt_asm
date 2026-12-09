# Package manifest — ASM E3-D6-C2-C

This package contains this round's complete causal-reuse experiment and its necessary frozen dependencies.

## Current round
- `PROTOCOL.md`, `AUDIT_PROTOCOL.md`, `REPORT.md`: experiment, audit and scientific ruling.
- `run.py`: main candidate reconstruction, matched intervention and natural-continuation analysis.
- `audit.py`: independent Kosaraju/reference-only audit.
- `build_witness.py`, `WITNESS.json`: explicit actual/ablation/destination-placebo trajectory.
- `CANDIDATES.jsonl`: all 5,424 reconstructed candidate causal sequences.
- `CAUSAL_LEDGER.jsonl`: all 4,965 fully matched strict-positive sequences.
- `CAUSAL_RESULTS.json`, `AUDIT.json`: machine-readable results.
- `TERMINAL_PRODUCTIVE_SCCS.json`: full-graph SCC membership rebuilt for the 25 productive terminal classes.

## Frozen dependencies and inherited evidence
- `ceg2.py`, `ceg1.py`, `egc_original.py`: executable frozen CEG2/CEG1/EGC1 source dependencies.
- `GRAPH.json`, `RECOVERY.json`, `BASIN.json`, `RESULTS.json`: inherited complete reachable graph and prior analyses.
- `upstream/`: full extracted prior-round package, its 12-file SHA256 manifest, reports and exact upstream ZIP archive.

No base physics or instruction semantics were modified. The original upstream `GRAPH.json` is retained byte-for-byte; the missing full-graph SCC membership export is supplied separately as `TERMINAL_PRODUCTIVE_SCCS.json`.

## Reproduction
Run from this directory:

```bash
python run.py
python build_witness.py
python audit.py
```

Python dependencies: NetworkX. The frozen transition source is included locally. Verify `SHA256SUMS.txt` before execution.
