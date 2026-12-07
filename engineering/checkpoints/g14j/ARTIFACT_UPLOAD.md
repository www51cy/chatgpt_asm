# E3/E4 archive upload checklist

The code and report are committed on the E1–E4 review branch. To close E4-I, the exact four experiment volumes must also be available from GitHub.

Upload each file without renaming to the repository path shown:

| Exact filename | Target path | Bytes | SHA256 |
|---|---|---:|---|
| `ASM_E3E4_CSV_checkpoint_CORE_v1.zip` | `artifacts/E3E4/ASM_E3E4_CSV_checkpoint_CORE_v1.zip` | 716064 | `81a043e6e3241176e25656239d264dbc8e29a60b97e04e47bc231d439c4595da` |
| `ASM_E3E4_CSV_checkpoint_DATA01_v1.zip` | `artifacts/E3E4/ASM_E3E4_CSV_checkpoint_DATA01_v1.zip` | 460435 | `97cee62fcdeeae6e83132ee564d8dc48b813a9686c411d38d0361e10bbd5f400` |
| `ASM_E3E4_CSV_checkpoint_DATA02_v1.zip` | `artifacts/E3E4/ASM_E3E4_CSV_checkpoint_DATA02_v1.zip` | 447989 | `d20895688abb97c3879bb2cb1825c07c7b70e50f548da8d7200fcdc4eea75d96` |
| `ASM_E3E4_CSV_checkpoint_DATA03_v1.zip` | `artifacts/E3E4/ASM_E3E4_CSV_checkpoint_DATA03_v1.zip` | 1169102 | `602321c6d8106e16453b99dfe7e20df54a75b46a15530ff528987cf841d927ef` |

The CORE volume contains `G14J_FROZEN_CORE_v1.zip`, the exact frozen runtime dependency used by the checkpoint test. DATA01–DATA03 contain the saved CSV checkpoint sets. Total archive size is 2,793,590 bytes.

After upload, verify every byte count and SHA256 against this table and `ARTIFACTS.sha256`. Do not close/merge the draft PR until:
1. all four exact files are present at the target paths;
2. their byte counts and SHA256 values match;
3. a clean clone can extract CORE, restore the frozen dependency, and run the five-cut test;
4. the resulting test record is added to the PR.

These binary uploads are the only user-side action currently blocking remote artifact closure; the implementation, test harness, report and hashes are already committed to the PR branch.
