# U1-family E1–E4 execution audit — 2026-12-07

## Decision scope

This audit records E1 (recover the actual computation path), E2 (matrix/CSV contract), E3 (complete runtime/relation/ledger export) and E4 (checkpoint/resume equivalence) for the inspected G14-J path. It does **not** modify a frozen physical rule or promote a candidate base.

## Exact materials inspected

- `ASM_NorthStar_Recovery_Pack_v4(3).zip`
- `ASM_M6c16A_relative_state_partial_v1(1).zip`
- `ASM_G14H_tbl1_local_reconstruction_v1(1).zip`
- `ASM_G14H5_relative_state_audit_v1(1).zip`
- `ASM_G14H6_algebra_generation_v1(1).zip`
- `ASM_G14H7_history_relation_audit_v1(1).zip`
- `ASM_G14V2_R_cross_history_complete_v1(1).zip`
- Nested dependency: `G14J_FROZEN_CORE_v1.zip`

All seven uploaded outer ZIP files passed `ZipFile.testzip()`. The NorthStar custom SHA256 manifest passed 21/21 file-and-size checks. The internal manifests passed: M6c16-A 107/107; G14-H local reconstruction 5/5; G14-H5 5/5; G14-H6 7/7; G14-H7 8/8; G14-V2-R manifests 24/24, 9/9 and 12/12.

The nested G14-J source manifest `G14J_source.sha` contains 96 source files. G14-V2-R's `verify_R.py` passed and verified all 96 hashes against the nested frozen source ZIP. The same 96 source files are byte-identical in the M6c16-A archive. The G14-J source-manifest file SHA256 is `165a5758e946be06dc3b6ff86df6f4d496a8bc566260c0d9d3888087a05b2e61`.

The nested G14-J `SHA256SUMS` lists four generated files absent from the nested ZIP (`C.json`, `W.json`, `ref11.json`, `trace.json`). Consequently, its standalone `replay.py` cannot run as packaged because `ref11.json` is missing. This is a package-completeness boundary, not a source-hash failure. The G14-V2-R package supplies a separate T3 baseline replay check; that check was independently rerun below.

## Source identity and scope

M6c16-A identifies its engine profile as `historical-bootstrap-path-b`, source pin `510d1520f`. Its `PROTOCOL.md` and `MATHEMATICAL_MODEL_AND_PROOFS.md` explicitly limit the relative-state experiment to the 48-trit content sub-law: it excludes full ISA execution, gate submission, TTL and protection. It must not be treated by itself as a complete 92-trit machine replay.

G14-J is the frozen NL19/U1-origin execution path used by G14-V2-R. Its report describes the T3 run as a natural-input history on the same frozen natural U1 origin, not a different founder seed. The G14-J source tree is the common 96-file tree verified above.

The tested G14-J T3 profile record is:

- profile: `historical-bootstrap-path-b`
- source pin: `510d1520f`
- input law: `widened`
- reference implementation: false
- initial state: `021200211200222202210201111101000121220222101102`
- initial program: 44 zero trits
- capacity: 3
- budget: 160,000 ticks
- TTL: 40,000
- scheduler: UID order; seed 960096
- mode: `repair`
- `gate_isa`: `simultaneous`
- `release_on_full`, `completion_entry`, `local_next`, `relative_flow`, `normalize_operands`, `soft_failures`, `persistent`, `protection`: true
- `wrap_missing`, `exploration_entry`, `boundary_flag`, `pair_only`: false
- T3 input SHA256: `f11e5d7bfdc9a4b1f38419e68f322347df997530c2adc1bb036f0cdf4d806bf3`

The top-level widened law and `_bootstrap/law.py` historical law are different implementations/input semantics. The `input_law` must therefore be recorded per run; it cannot be inferred from the label “U1”.

## Actual runtime structure

### Cell memory

- `mem[0:48]`: 48 trits of state.
- `mem[48:92]`: 44 trits of program.
- Program band: 11 instruction words × 4 trits.
- Decode: `op = 3*a + b`, `arg = 3*c + d`.
- 48-state layout: three 14-trit sections, then three selector trits `T`, then three rule trits.

### Per-node execution state

The `Node` object also carries `uid`, `parent`, `gen`, `born`, `live`, `pc`, `ptr`, `reg`, `child`, `halt`, and `fault`. `mem` may contain `None` in an allocated-but-unfilled pending child. `None` is not trit zero.

### Global and dynamic state

The inspected path also carries capacity, budget, TTL, scheduler and scheduler RNG, input tape and tick cursor, `nextid`, parent/founder metadata, event/provenance ledgers, counters, and dynamic history used by execution/protection, including `validated`, `leases`, and `reg_source`. A complete restart checkpoint must account for all future-relevant dynamic fields and the input position; a memory matrix alone is not a checkpoint.

### Exact MRO for the G14-J `DriftProbe` run

`DriftProbe → FollowProbe → Probe → BootstrapPool → DataflowLeasePool → LocalFlowPool → ExplorationEntryPool → CompletionEntryPool → CyclicConstructionPool → ValidatedCopyLeases → TraceCombined → CombinedPool → MutationRevivalPool → DistributedGatePool → GatedPool → FairPool → Pool`.

The experiment-specific `Probe`, `FollowProbe`, and `DriftProbe` wrappers add observation/ledger logic around execution. They are not a license to infer the active physics from a configuration label alone.

### Effective tick sequence

For this profile, the source path is:

1. Advance each live node's 48-trit state under the configured input law and current input scalar.
2. Apply TTL removal (`t - born >= ttl`).
3. Obtain UID-ordered execution order. The `MutationRevivalPool` layer invokes the gate path before the node's ISA slot.
4. The active gate implementation resolves through `DistributedGatePool._gate_node`, not the lower `GatedPool._gate_node` arm policy. It hashes all 48 state trits; a digest trigger occurs when the first 8-byte integer modulo 27 is zero; the next 8-byte integer modulo 92 selects the address; the next 8-byte integer modulo 3 selects the value.
5. With `gate_isa="simultaneous"`, a fired gate write does not suppress that node's same-tick ISA execution.
6. The instruction wrappers apply local NEXT and relative branch/jump semantics, validated-copy lease/protection, pending-child persistence, completion-entry behavior and soft-failure handling before/around the base ISA.
7. The cyclic-construction wrapper records full-child snapshots after the inner tick.

A key audit finding: `MutationRevivalPool.instruction_order` uses `arm != "baseline"` as the gate-enable check, so `arm="default3"` enables gate evaluation in this run. However, the active `_gate_node` is overridden by `DistributedGatePool`; the `default3` label is not the effective trigger rule. The actual trigger is the SHA256 rule above. The implementation/MRO and actual write ledger must be part of run provenance.

## Executed checks

| Check | Result | Scope |
|---|---|---|
| M6c16-A `audit.py` | PASS (exit 0) | Relative-state audit only |
| M6c16-A `verify.py` | PASS | Mathematical verifier |
| G14-H local reconstruction `test.py` | PASS | M61-B local reconstruction, not full U1 |
| G14-H5 `audit.py` | PASS | Copy-only local reconstruction |
| G14-H6 `run.py` | PASS | Copy/add/sub diagnostic candidates |
| G14-H7 `audit.py` | PASS | History/selector diagnostic audit |
| G14-V2-R `verify_R.py` | PASS | Archived result and 96 source hashes |
| G14-J T3 baseline replay | PASS, 160,000 ticks | Exact events, copy-write ledger, removals; 4.196 s |
| Active gate ledger | PASS, 881/881 rows | SHA trigger/address/value recomputed |
| Matrix/CSV unit tests | PASS, 14/14 | Shape, UID ordering, nulls, schema, Unicode, events, runtime, relations and ledgers |
| Observer noninterference | PASS, 24,271 ticks | Paired G14-J T3 instances; per-tick physical/dynamic comparison and final ledger comparison |
| Checkpoint unit tests | PASS, 4/4 | JSON integrity, profile mismatch, mid-tick rejection, Counter/defaultdict preservation |
| Checkpoint/resume integration | PASS, 160,000 ticks | Checkpoint after tick 24,270; restore and continue through tick 159,999 with per-tick state and final export equality |

The 160,000-tick T3 replay is a verification of an archived baseline, not a new scientific result. The 24,271-tick paired run is not a new natural-history experiment. It confirmed the archived first birth at tick 24,270 in this T3 path.

## Related historical math packages

G14-H's own reports state that its 81-site copy/add/sub reconstructions are local diagnostic physics derived from M61-B design, not the original TBL1 environment or U1. Their passing audits are useful mathematical/engineering evidence, but they do not replace U1 source replay or establish natural organization in U1.

## Base governance boundary

The NorthStar recovery package's latest recorded manager decision keeps L567 as the prioritized frozen natural-research base. This E1 work uses the U1-origin G14-J/M6c16 source path to recover the computation and its mathematical provenance. It does not replace L567 as the natural-research priority, merge evidence across bases, or alter either base. A later user decision may revise that priority; this audit does not.

## E1–E3 conclusion

E1–E3 are complete for the inspected G14-J `historical-bootstrap-path-b` execution profile. In addition to the recovered 92-trit cell and tick order, the read-only exporter captures node memory/execution state, global runtime/profile/RNG/input cursor, typed dynamic relations and generic list/dict/set ledgers. At the 24,270 boundary this produced 48 runtime rows, 41 relation rows and 61,643 ledger rows (9,550,225 bytes); non-null JSON parsed, all instance attributes were classified with no unknown fields, paired-run exports matched, and repeated capture did not mutate the pool. This is not a universal specification of every U1/L567 historical variant.

## E4 checkpoint/resume result

`engineering/interfaces/checkpoint.py` provides a versioned JSON checkpoint with SHA256, exact pool class/MRO, step-function identity, profile record, Node class/fields, complete instance state, input tape/cursor and scheduler RNG state. It preserves tuples, sets, bytes, `Counter` and supported `defaultdict` factories; unknown values fail closed. Restore requires a fresh pool with the exact same class, MRO, step function, profile, Node class and RNG class.

A checkpoint was captured after tick 24,270 (the first BIRTH boundary) with nonempty ancestry/validation/lease/register-source state. The JSON file was 31,760,176 bytes and had SHA256 `b50610d99e28327c0c0c80f73622e457ce5f35a435a832fb53b2fe70580df5cd`. It was restored into a fresh identical G14-J T3 pool. The restored run continued from tick 24,271 through tick 159,999. Per-tick state signatures matched the continuously continued source pool; terminal memory/execution, runtime, relation and ledger exports also matched (48 runtime rows, 165 relation rows, 299,230 ledger rows). This proves checkpoint equivalence for this exact G14-J path-b profile, not all historical U1/L567 variants.

## Remaining boundary before E5

- Define and instrument actual intermediate tick phases. Current adapter captures `post_tick`; it must not fabricate `post_state_law`, `post_gate`, or `post_ISA` snapshots.
- Keep observation/export code outside the frozen physical core and verify noninterference.
- Resume NL54 only after the required observation and restart interfaces are accepted.
