# §75 EVO natural run — runnable engineering bundle

Engineering-sync record (Codex role). Purpose: make the one A-authorized §75 natural
candidate run fully reproducible from remote. This document is a **bundle manifest +
protocol**, not a science result. The actual run output belongs under `runs75/` and is
produced by the compute environment; it is **not** part of this committed bundle.

Authority: `MANAGER_75.md` (A authorizes one invocation, ≤68488 candidate attempts,
reuse sealed §68 baseline, 0 new base attempts, no restore/retry/extension/search).
Prereg: `natural75.json`.

## Repository pin
- repo: `www51cy/chatgpt_asm`
- branch: `engineering/e1-e2-u1-matrix-contract`
- runner commit: HEAD that contains this file (see `git log -1`; supersedes `7aa8392`).

## Runtime / dependencies
- CPython 3.13 (verified on 3.13.5). No third-party packages; pure standard library.
  Import closure of `run_natural75.py` = `gzip, hashlib, json, sys, os, traceback,
  pathlib` plus in-repo `asm_core.{bootstrap,state,_bootstrap.node}`,
  `engineering.candidates.u1_evo_collision`, `engineering.interfaces.checkpoint`.
- Must run **without `-O`** (runner asserts `sys.flags.optimize == 0`).
- Single process, single invocation. Stdout is not the result; artifacts are files.

## Source / input inventory (paths relative to repo root)
| role | path | sha256 |
|---|---|---|
| candidate law | `engineering/candidates/evo_collision.py` | `7c2bb70e…30ca72e` |
| candidate pool | `engineering/candidates/u1_evo_collision.py` | `7a782f96…db743e1` |
| checkpoint iface | `engineering/interfaces/checkpoint.py` | `77ce112c…93cfc93c` |
| runtime iface | `engineering/interfaces/state_runtime.py` | (consumed by checkpoint) |
| matrix iface | `engineering/interfaces/state_matrix.py` | (consumed by state_runtime) |
| frozen base src | `bases/U1/G14J/source/asm_core/` | pinned by mirror manifest |
| frozen manifest | `bases/U1/G14J_mirror.sha256` | `4c1cdab7…a4e5de3` (119 lines) |
| runner | `artifacts/…/u1_evo/run_natural75.py` | `aec57528…6e18f7ee` |
| prereg | `artifacts/…/u1_evo/natural75.json` | `85926c0f…d5b47598` |
| input tape | `artifacts/…/register_relative_jump/input/u1_switch_shuffle51042_prefix68488.txt` | `12d8a919…21b59b93` (68488 chars / 174323 utf8 bytes) |
| sealed baseline | `artifacts/…/result_relay/runs68/base_u1/base_u1_{states.jsonl.gz,events.json.gz}` | states `86803a42…3a5654d4`, events `4aa0007c…441052ce6`, births 7 |

Full literal hashes are the ones recorded in `natural75.json.source_sha256`,
`natural75.json.frozen_manifest_sha256`, `natural75.json.input.sha256`, and
`natural75.json.baseline.{states_hash,events_hash}`. The runner re-verifies all of them
against on-disk bytes **before** the first `pool.step`; any mismatch aborts preflight.

## Shared physics (frozen)
seed `021200211200222202210201111101000121220222101102`, `capacity=3`, `ttl=40000`,
`input_law="widened"`, `reference=False`, blank44 (program region mem[48:92] all zero),
start from opening state (no restore / no continuation). Candidate class:
`engineering.candidates.u1_evo_collision:EvoCollisionPool` (native collision-v1 block
redirect). Baseline is the sealed §68 native raw run, reused — zero new base attempts.

## Execution (single, no restart)
```
git clone <repo> && cd chatgpt_asm
git checkout engineering/e1-e2-u1-matrix-contract
git checkout <runner commit>            # commit containing this file
python3 artifacts/U1_FUTURE_STATE_CLOSURE/u1_evo/run_natural75.py
```
Runner creates `artifacts/…/u1_evo/runs75/` with `exist_ok=False`; if that dir already
exists it aborts — do not pre-create it. Stop semantics: `BUDGET_COMPLETE` (ran 68488),
`NO_LIVE` (all nodes dead), or `EXCEPTION` (first failure recorded). No retry, no restore,
no second invocation.

## Outputs (under `runs75/`)
- `attempts.jsonl` — attempt-before-step + done/failure/arm_end ledger (fsync per line).
- `states.jsonl.gz` — `[t, ns(pool)]` per tick; sha256 field `states_hash` in result.json.
- `events.json.gz` — native/candidate ledgers incl `collision_events`; `events_hash`.
- `initial.json`, `cp_4096.json`, `cp_16384.json`, `end.json` — checkpoints.
- `identity.json`, `result.json`, `SHA256SUMS` — identity, summary (status/issued/done/
  births/ledger_sizes/terminal/failure), and per-file digests.

## Verification of this bundle on origin
Post-push remote verification (origin commit + per-file sha256 recomputed from the pushed
commit) is recorded in `REMOTE_VERIFY_75.md`. If that file is present, its commit equals
or is a direct descendant of the commit that introduced this document.

## Boundary
This is engineering packaging only. It asserts no scientific result: no phase-attribution
proof, no natural functional identity, no T1–T6 / production-retention / 9b/10 claim.
Frozen U1 physics is unchanged; the candidate remains a separate class.
