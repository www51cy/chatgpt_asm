# §75 EVO natural run — actual machine result (engineering fact record)

One authorized §75 natural candidate run (`MANAGER_75.md`, prereg `natural75.json`),
executed to completion in a single invocation. **Machine facts only**; science
interpretation is for D (independent review) → A. Boundary at end.

## Run identity
- candidate: `engineering.candidates.u1_evo_collision:EvoCollisionPool` (collision-v1)
- executed runner: `run_natural75.py` sha256 `aec57528…6e18f7ee` (unchanged since `7aa8392`)
- prereg: `natural75.json` sha256 `85926c0f…d5b47598`
- input tape: `12d8a919…21b59b93` (68488 Unicode chars / 174323 utf8 bytes)
- frozen base manifest: `4c1cdab7…a4e5de3` (119 lines), all preflight asserts passed
- baseline: sealed §68 `result_relay/runs68/base_u1`, reused, 0 new base attempts
  (states `86803a42…3a5654d4`, events `4aa0007c…441052ce6`, births 7)
- shared: seed `0212…1102`, capacity 3, ttl 40000, widened, reference=False, blank44
- single invocation, wall ≈ 234 min; no restore/retry/extension/parameter search.

## Outcome
- **status: `NO_LIVE`** (all nodes dead) — ran to natural death, not budget.
- **issued = done = 43166** (≤ 68488 budget; stopped when no live node remained).
- **births: 1** — `BIRTH` tick 3165, parent uid0 → child uid1 (gen 1),
  program `[0,1,0,1,0,0,0,0,0,2,…]`; followed by `ALLOC` tick 3167, then
  `RESEAL_IGNORED` ×3 (3584/3774/3821), `RECLAIM` 4462.
- **native gate fired naturally 3× — candidate redirect activated on real input (not synthetic):**

  | tick | uid | native block (rejected, program region) | redirect content addr | GF3 delta | content |
  |---|---|---|---|---|---|
  | 1621 | 0 | addr70 old0→new1 | 27 | 1+1−0=2 | old1→new2 |
  | 1630 | 0 | addr77 old1→new2 | 24 | 0+2−1=1 | old0→new1 |
  | 1648 | 0 | addr72 old0→new1 | 25 | 2+1−0=0 (mod3) | old2→new0 |

  `ledger_sizes.blocks=3`, `collision_events=3` (consistent).
- divergence vs baseline fact (no interpretation): baseline births 7 vs candidate births 1;
  candidate terminates NO_LIVE at t=43166; baseline states `86803a42…` vs candidate states
  `3ad0f0b1…` (different trajectories).

## Integrity verification (all passed)
- `SHA256SUMS`: 9/9 files OK.
- `states_hash` recomputed from `states.jsonl.gz` = `3ad0f0b191e8b7141a9de8ab795d1ffd8b726a5514e6f8788564825b24ee406c` = recorded. MATCH.
- `events_hash` recomputed from `events.json.gz` = `e90dc154d216fd38a2f1eb16074584c94e9683d7679da6d2d46d7570920929d4` = recorded. MATCH.
- `attempts.jsonl`: 43166 attempt / 43166 done pairs, 0 mismatch; `arm_end` status NO_LIVE.
- `identity.json`: profile `U1/G14-J/evo-collision-v1`; baseline/input/source pins match prereg.
- `ledger_sizes`: blocks 3, collision_events 3, events 7, branches 1280, copy_checks 413,
  flow_events 4260, generic_writes 1608, provenance 413, revivals 351, seal_band 1,
  selfwrites_all 321, soft_events 1023, trace 5808, removed 1, wraps 0.

## Files (committed under runs75/, SHA256SUMS-pinned)
`identity.json`, `result.json`, `attempts.jsonl`, `states.jsonl.gz`, `events.json.gz`,
`initial.json`, `cp_4096.json`, `cp_16384.json`, `end.json`, `SHA256SUMS`.

## Boundary
Engineering fact record only. No phase-attribution proof, no natural functional identity,
no selection/open-ended-evolution claim, no T1–T6 / production-retention / 9b/10 claim.
The 3 natural collision events establish that the candidate mechanism fired on real input;
they do **not** by themselves establish a retained/productive function. Frozen U1 physics
unchanged; candidate remains a separate class. For D independent review of the actual run → A.
