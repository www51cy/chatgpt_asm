# §75 EVO natural run — remote verification record

Engineering-sync verification (Codex role). Confirms the runnable bundle is present on
remote with the exact bytes the prereg pins. Not a science result.

## Origin state at bundle verification
- repo: `www51cy/chatgpt_asm`
- branch: `engineering/e1-e2-u1-matrix-contract`
- origin commit verified: `7e2a983107b740d3bb72d83119b6891c67dd771f`
  (`docs(u1_evo): §75 runnable engineering bundle and execution protocol`)
- note: this verification file is committed as a direct descendant of that commit; the
  bundle content it certifies is fixed at `7e2a983`.

## Method
1. `git fetch origin`; `git rev-parse origin/engineering/e1-e2-u1-matrix-contract` = `7e2a983…`.
2. For each bundle file: compare the origin blob id (`git rev-parse <origin>:<path>`) to the
   local blob id (`git hash-object <path>`). Equal blob ⇒ remote bytes identical to the
   locally SHA256-verified file. Result: **12/12 blobs equal, 0 mismatch**.
3. For each file, the SHA256 below was computed over local bytes and matches the values
   pinned in `natural75.json` / `bases/U1/G14J_mirror.sha256`.

## Per-file SHA256 (at origin commit 7e2a983)
| path | sha256 |
|---|---|
| `engineering/candidates/evo_collision.py` | `7c2bb70ea355194288fee1903146d8a30a4c3c47f9525dd3d14e7084c30ca72e` |
| `engineering/candidates/u1_evo_collision.py` | `7a782f96054f55edefdad212b14edbb8a69021eae20b5eef98cf14507db743e1` |
| `engineering/interfaces/checkpoint.py` | `77ce112ce374f811ba956dbd8c1675406d17b04c6d719c83351ded0193cfc93c` |
| `engineering/interfaces/state_runtime.py` | `4668ea3f36d36d8fcff3a12757212518bf5b9a93670d6753509cfcbe0d11938d` |
| `engineering/interfaces/state_matrix.py` | `5383e76ae1b7b61293629bd7edde9f3bcd808053698aac0e7c9fa4e63eff94e2` |
| `bases/U1/G14J_mirror.sha256` (119 lines) | `4c1cdab79e213d7331be7784c9a98a5106ba4f49d90767918524dcb4aa4e5de3` |
| `artifacts/…/u1_evo/run_natural75.py` | `aec57528e3de8dbb3eacc5a347f32890fbdfe995260330d6d6910e4c6e18f7ee` |
| `artifacts/…/u1_evo/natural75.json` | `85926c0f37f0a6aac7fbf799d6358dd67384444fd60a6dcf9e53ae65d5b47598` |
| `artifacts/…/u1_evo/RUNNABLE_BUNDLE_75.md` | `206486c7fec688ab0ca44bf4428c251b18c6a8ec41721896828cb79c7d3be710` |
| `artifacts/…/register_relative_jump/input/u1_switch_shuffle51042_prefix68488.txt` | `12d8a9194bc40351f4f2e504613622b84c18d55c6af76be77887d4de21b59b93` |
| sealed baseline `base_u1_states.jsonl.gz` (decompressed stream sha) | `86803a427dd664d21e4a8ec60fd740258e26de7fc71572260f7ae2963a5654d4` |
| sealed baseline `base_u1_events.json.gz` (decompressed stream sha) | `4aa0007c4966d489a50eb2b0f8471cc5dd42f716e3abf80a3774385441052ce6` |

The sealed-baseline digests are SHA256 over the **decompressed** streams (the value the
runner checks); the compressed blob equality was independently confirmed by the blob step.

## Exclusions
- `runs75/` is intentionally **not** committed. The one authorized natural run is executing
  in a separate compute environment; its output is produced and owned there, not in this
  bundle. A live run must not be committed mid-write.
- No new base attempts, no restart, no second invocation are part of this record.

## Boundary
Packaging/verification only. No phase-attribution proof, no natural functional identity,
no T1–T6 / production-retention / 9b/10 claim. Frozen U1 physics unchanged.
