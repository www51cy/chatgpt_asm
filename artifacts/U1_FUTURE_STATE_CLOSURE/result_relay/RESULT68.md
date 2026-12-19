# §68 RESULT-RELAY — Codex factual natural-comparison result

**Status: FACTS SEALED — routed to C (interpretation) → D (independent audit) → A (decision).**
Codex does not interpret capability, does not adjudicate, and makes no 9b/10 or causal
claim. Input HEAD `5f21cf3` (§68 A). Authorization:
[MANAGER_68.md](MANAGER_68.md) — one fixed natural comparison, A's separate one-time
manager risk decision (not D certification; D audit
[`science/RESULT_RELAY/AUDIT.md`](../../../science/RESULT_RELAY/AUDIT.md) is
LIMITED_ENGINEERING_PASS / CUMULATIVE_BUDGET_NOT_CERTIFIED and does not authorize this
run). Frozen prereg: [natural68.json](natural68.json). Runner:
[run_natural68.py](run_natural68.py). Evidence: [`runs68/`](runs68/).

## 1. Execution integrity (one invocation)
- One invocation, exclusive output directory `runs68/` created with `exist_ok=False`;
  the §60 runner was not imported or executed. No rerun, no restart, no intervention,
  no input/parameter search, no extra smoke, no historical restore.
- Zero-step preflight ran **before** any machine step and **PASSED**; `runs68/` was not
  created during the preflight-only invocation. Report:
  [`runs68/preflight.json`](runs68/preflight.json) (sha256 `6ffe2089…59ac33`).
  - frozen U1 base: `verify_base()` → 119/119 raw + 91 Python SHA PASS.
  - tape: exact §60 repository prefix, 68488 Unicode scalars / 174323 UTF-8 bytes,
    sha256 `12d8a9194bc40351f4f2e504613622b84c18d55c6af76be77887d4de21b59b93`.
  - candidate source 3/3 and interface 18/18 SHA match prereg; frozen manifest
    sha256 `4c1cdab79e213d7331be7784c9a98a5106ba4f49d90767918524dcb4aa4e5de3`.
  - actual binding checked for both arms: `base_u1` = `asm_core.bootstrap:BootstrapPool`,
    step_fn `asm_core.state:candidate_step`; `candidate_relay` =
    `engineering.candidates.u1_result_relay:ResultRelayPool`, step_fn
    `engineering.candidates.u1_result_relay:relay_step`; MRO = BootstrapPool MRO plus
    exactly the one candidate class. profile `historical-bootstrap-path-b` (base) /
    `U1/G14-J/result-relay-v1`, parent `historical-bootstrap-path-b` (candidate);
    `input_law=widened`, `reference=False`, budget 68488, cap 3, ttl 40000; opening
    state = prereg seed (48 trits), opening program = blank44, mem length 92,
    next-tick 0, tape sha equal for both arms.

## 2. Base arm = sealed §60 baseline (required pre-candidate gate) — MATCH
The base arm ran to the full budget: `BUDGET_COMPLETE`, attempts 68488/68488,
last completed tick 68487, 7 births (`trace` 35193, `flow_events` 12801).
Its serialized digest reproduces the sealed §60 `base_u1` **exactly** under identical
serialization (`enc=json sort_keys separators; states=[t, ns(pool)] lines; events =
list-attr diff; sha256`). All seven compared fields match
([`runs68/base_seal_comparison.json`](runs68/base_seal_comparison.json)):

| field | sealed §60 | actual | match |
|---|---|---|---|
| states_hash | `86803a427dd664d2…3a5654d4` | same | ✔ |
| events_hash | `4aa0007c4966d489…41052ce6` | same | ✔ |
| attempts | 68488 | 68488 | ✔ |
| last_completed_tick | 68487 | 68487 | ✔ |
| n_births | 7 | 7 | ✔ |
| input_cursor_end | 68488 | 68488 | ✔ |
| ledger_sizes | identical | identical | ✔ |

This gate passed, so the candidate arm was run once. No repair of generic gates was done.

## 3. Candidate arm — factual outcome (one run, stop by prereg rule)
- Status `NO_LIVE`: at attempt 43895 (before stepping tick 43895) the live-node count was
  already 0. Completed ticks 0..43894 → **attempts 43895**, last completed tick 43894.
  This is the prereg "no live → stop" rule, **not** an exception and **not** a retry.
- `n_births = 1` (single BIRTH event at tick 3894, recorded verbatim in
  [`runs68/candidate_relay/candidate_relay.json`](runs68/candidate_relay/candidate_relay.json));
  `trace` 24949, `flow_events` 3356; terminal has 2 nodes, 0 live.
- No exception, no observer mismatch, no checkpoint failure, no failure residue file.

## 4. Observation integrity (actual phase-law output vs formula)
The source was observed by pure delegation of the instance `_update_states` (exactly one
original call per tick). Per live UID per tick the observer recorded the actual pre-state
48 trits, input char, and actual post-state 48 trits, and independently derived native
`y`, mask `m_i=[old T_i=old r_i=2]`, and `delta_i=m_i·y[(i+1)%3]` from the **same**
pre-state (no extra fetch, no state mutation). Actual output was compared to the derived
expected output (base: native; candidate: native with `c6_i += delta_i`, `T_i += delta_i`).

| arm | observed ticks | live updates | mismatches | relay-active ticks | relay-active updates |
|---|---|---|---|---|---|
| base_u1 | 68488 | 114643 | **0** | 29660 | 33786 |
| candidate_relay | 43895 | 80001 | **0** | 20253 | 23449 |

Zero mismatches on both arms over all observed live paths: the executed widened law and
the candidate relay implementation agree with the independently derived formula wherever
they were observed. Observer streams are external evidence:
`{label}_observer.jsonl.gz` and `{label}_relay_active.jsonl.gz` (digests in each arm JSON).

## 5. Factual state divergence between the two sealed arms
From the two `*_states.jsonl.gz` streams ([`comparison_manifest.json`](runs68/comparison_manifest.json)):
43895 common completed ticks; **first divergence at tick 7**; 7 ticks equal; 43888 ticks
differ. This is the raw observed divergence only — which behaviours are retained, newly
formed, jointly produced, or causal is C's question, not asserted here.

## 6. Budget and evidence inventory
- attempts used: base 68488, candidate 43895, **total 112383**, cap 136976.
- per-arm cap 68488 respected; one invocation; no carryover.
- `runs68/` (exclusive): `preflight.json`, `base_seal_comparison.json`,
  `comparison_manifest.json` (sha256 `1d2f1454…8ebed38c`), and per-arm
  `{label}_attempts.jsonl` (attempt-before/done-after, flushed; attempt 43896 never
  issued on the candidate), `{label}_states.jsonl.gz`, `{label}_events.json.gz`,
  `{label}_observer.jsonl.gz`, `{label}_relay_active.jsonl.gz`, `{label}.json`, and
  `ckpt/cp_initial.json`, `cp_4096.json`, `cp_16384.json`, `cp_end.json`
  (recoverable boundaries; end checkpoint present because both pools remained valid
  boundaries).
- console transcript: [`runs68_console.log`](runs68_console.log).

## 7. Boundaries (unchanged)
No frozen U1 / base / candidate / prereg change. No CURRENT.md / HANDOFF.md edit.
No PR merge, no force push. No stage9b/10 promotion, no causal or capability claim, no
"new capability" conclusion from counts. The natural output is the only new evidence;
interpretation (relay use vs independent function, retention, formation, joint
production, second recursion) belongs to C, independent audit to D, final decision to A.
