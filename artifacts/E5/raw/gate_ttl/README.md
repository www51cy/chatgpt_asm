# G14-J full-run gate and TTL phase snapshots

Original, uncompressed CSVs captured during the unchanged G14-J T3 160,000-tick run. No ZIP archive is used.

## Captured boundaries

- First changed distributed-gate write: tick 106, UID 0, address 76, value 0 → 1.
- The parent is faulted at post_ttl (PC 11, FAULT=1), then after the gate at post_gate it is revived (PC 0, FAULT=0); after ISA it reaches PC 1.
- First TTL removal: tick 64,270, UID 1. The UID is absent in the post_ttl snapshot, before gate/ISA.
- The T3 run has births at 24,270, 31,720, 38,387 and TTL removals at 64,270, 78,387, 80,715.
- The full run emitted 800,000 phase callbacks (five per tick).

The long integration test regenerates these snapshots and compares every CSV row with the committed file:
`engineering/observation/test_g14j_phase_long.py`.

## Integrity

18 CSV files, 9,348 bytes total. Exact byte lengths and SHA256 values are in `SHA256SUMS`.
