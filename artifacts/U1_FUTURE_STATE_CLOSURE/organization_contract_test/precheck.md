# §51 零拍预检（precheck）

- head: `115b0a9b875754ce59527787afd673ab43b60dd8`
- fixture_sha256: `669acd269b28bf516b361294cf5cceb4a54eb0a3034f2664f9745c032abf8318`

- mirror: entries=119 present=119 absent=[] mismatch=[]
- MRO match: True | step_fn: `asm_core._bootstrap.state.candidate_step` match=True
- tape: sha=a4ee9d159a0cb83e match=True
- profile.configuration_matches_defaults: True

| arm | capture sha | restore+recapture equal | start nodes | validated | leases |
|---|---|---|---|---|---|
| P (P_positive_C_literal) | 24657eb3b45134e1 | True | ['0', '1'] | [[0, 1]] | {'0,1': [52, 53, 54, 55]} |
| N1 (N1_control_word_to_read) | 1c27be7264f8f7e1 | True | ['0', '1'] | [[0, 1]] | {'0,1': [52, 53, 54, 55]} |
| N2 (N2_read_word_to_load) | d818eb9c800ef9f4 | True | ['0', '1'] | [[0, 1]] | {'0,1': [52, 53, 54, 55]} |
| N3 (N3_child_full_activity) | f359fc5a51d76b10 | True | ['0', '1'] | [[0, 1]] | {'0,1': [52, 53, 54, 55]} |

- **all_ok = True** (zero step executed)
