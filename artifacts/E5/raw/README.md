# E5 raw phase snapshots

These are original, uncompressed CSV files captured from the real G14-J T3 run at the tick 24,269/24,270 boundary. They are compared row-for-row (multiset comparison) by `engineering/observation/test_g14j_phase_integration.py`.

| File | Bytes | SHA256 |
|---|---:|---|
| phase_delta.csv | 932 | 75e7b311ee1b052cd90681d00029640ccdc77d367ef4105c0a49daf0aeebdd61 |
| phase_events.csv | 197 | 580454389fe46432dfe7a6722fd506e8320a28516f0c8a5ab5646283a17da6de |
| phase_execution.csv | 763 | f425b04a6695e4fd9eabd5797673d174b7c8d73f303f6746a92a317cad94f994 |
| phase_memory.csv | 3,004 | ab791ab425d666cfc8799164e7198cbe8f8faf4237e3c61522e657fe79a76ebc |

All four are committed individually as CSV, not packed into an archive.
