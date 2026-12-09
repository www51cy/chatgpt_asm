# Upstream inheritance record

Inherited source: `ASM_E3_D6_C2_B_CEG2_recurrent_recovery_complete_v1.zip`

SHA256: `59a96910eaa6ad9a8af25ce8dc5a05eff0425c83f31e4fb00a77f280d189a674`

All 12 files listed in `upstream/SHA256SUMS.txt` were checked successfully. CEG2-v1, CEG1-v1, EGC1 and the prior complete reachable graph are retained unchanged under `upstream/` and at the package root where needed.

Archival correction: the upstream `GRAPH.json` exporter wrote the compatibility-subgraph SCC arrays into `productive` and `terminal_productive`, so those two arrays are empty. The full graph's 25 terminal productive SCCs are nevertheless derivable from its complete states and supply-labelled edges. This round recomputes them with a full-graph SCC analysis and a separate Kosaraju audit, and exports the rebuilt memberships in `TERMINAL_PRODUCTIVE_SCCS.json`. No transition law or upstream state/edge record was altered.
