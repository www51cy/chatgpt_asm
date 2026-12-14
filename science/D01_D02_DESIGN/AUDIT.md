# D01/D02 independent design audit
Date 2026-12-14; role D; audited HEAD d7a425694f10a8d97f33602b95f8ba1f3d7efdb7; branch engineering/e1-e2-u1-matrix-contract; draft PR #1. Status: CONDITIONAL / REVISIONS_REQUIRED; not machine acceptance. Zero Pool steps, zero restore. No CURRENT/HANDOFF or physical source changes.

## Actual checks
- Remote branch and draft PR head equal audited SHA. Read AGENTS, README, CHARTER, current CURRENT entry, active artifacts/U1_FUTURE_STATE_CLOSURE/HANDOFF entry, design README, D01 v1.1, D02 v1.0, JSON contract, both trace CSVs, verify_d02.py and verified_d02.json; root START_HERE.md returned 404.
- Recursive tree of input commit 2e587c51bfd414086002107dd3a1a3f88c957523: 4850 entries, not truncated; all 46 D02 source path/blob pairs match. This is Git identity, not independent historical dynamics.
- JSON 12 P rules cover all 17 R IDs; 106 CSV P/source pairs equal JSON pairs; 98 D01 trace rows. Five of eight R02 rows retain old acceptance/reject wording. 24 P/R links lack reverse D02 downstream declaration.
- Read frozen asm_core/input_domain.py, law.py, state.py. Independent Python scalar enumeration (not original verifier): 1112064 unique UTF8 integers, max 4103061439, 5876 historical (n mod 2187, bit length) classes; all 3-window reconstructions exact. 3^20=3486784401, 3^21=10460353203. At zero algebraic prestate each neighborhood digit equals its input digit; mixing only changes coordinate 6 and T/r, so the 21 neighborhood digits recover n. Common-prestate separating proof passes; natural reachability and long-term functional separation OPEN.
- Original verifier only evaluates six zero-state witnesses; general statement follows from source algebra, not six tests. Checkpoint profile and counts, 204 identities, 7 logical originals, 31 restored raw identities are reported by A; not independently decompressed/recomputed by D. No whole verifier run. Historical causal claims remain prior evidence levels.

## Findings / acceptance obligations
AUD-01: synchronize R02 acceptance/rejection across all 8 trace rows.
AUD-02: reconcile bidirectional mappings or explicitly distinguish direct downstream obligations from contextual cross-reference. 24 missing reverse links: P02/R15; P03/R05,R12; P04/R05,R09,R15; P05/R15,R16; P06/R05,R12; P07/R11; P08/R05,R11,R12; P09/R09,R11,R12,R13; P10/R16; P11/R12,R13,R16; P12/R15,R16.
AUD-03: define legal state subset with consistency constraints for overlapping M,C,G,B,H,I representations; distinguish internal protocol state from exogenous u_t; use (X',E)=Phi(X,u).
AUD-04: finite work semantics must exclude unbounded host computation hidden in a unit-cost query, guard or wrapper; define access and representation accounting, bounded primitive execution and failed attempts.
AUD-05: do not preinstall target organization generator; distinguish latent relation carriers from expressed and effective relations; ordinary legal processing must produce instances. No requirement for every carrier to already have a consumer.
AUD-06: explicit environment feedback information boundary and supply law; frozen target-aware external feedback still violates endogenous evidence.
AUD-07: stage 9b strict retention over predeclared finite role set is appropriate, not a universal monotone functional cardinality requirement for open evolution. Distinguish equivalent replacement, loss and strict accumulation.
D01 principles consistent with charter; separate physical invariants, engineering affordances, scientific acceptance and long-term research goals. D02 P01/P02 and reference P05/P06 acceptable as scoped; P04/P07/P08/P10 need refinements above, P11 conditional, others principle-level only.
## Disposition
D03 may proceed conditionally on corrected formal premises; no final D01/D02 acceptance or D04 implementation authorization from D. A owns final decisions. Preserve U1/L567, section 200 comparator, section 230 failure and old OPEN findings. Scientific coordinate unchanged 9a bounded, 9b/10 not passed. No new dynamics authorized. Independent raw archive checks remain pending.
