# D · UH2 R17 independent matched-rescue audit and temporal-join correction

- Date 2026-12-30; D role. Reviewed main `6fd8490251309f2cd76ccc2673bd6e0a61368a20`, prior D `277deba3b569256c6c9002ccc0f182125ca576e5`; ahead 3, behind 0, 9 changed paths. A R16 adjudication, R17 B/C and A provisional managerial closure/R18 pivot. No frozen bases or production originals changed.
- **LIMITED_ACCEPTANCE_R17_MATERIAL_MEDIATION_WITH_TEMPORAL_JOIN_CORRECTION**. Reject incorrect continuation statistic; accept bounded rescue results and new D direct three-rule probes. No READY_TO_RUN or Stage9/10. No natural run; old budget not reused; D04/provenance admission unresolved.
- A has already made managerial closure explicitly pending D; this audit does not rewrite A's CURRENT/HANDOFF or requirements.

## Identity/reproduction

Exact C program SHA256 fd0ba393881d78278eab1515cec771be68091433def9a401559e08ad7428427a; result 13414dc2d4db0d56157e5abd2ae77780e34fde36f7f3056a606b10a332383fb6; B math 6401f9e6ecca387c477f35d82aa000d007aafc18389134cb7ac23497bd63bbc3; C report 6ef709b6389f7431e62103f20532402139a4a81ca249a0a7b0211188044e7159; current requirements 14bd1d1fe93eb868f5e8616d30541a3dc937597d994ae07eee8f84fef92ce3fa. Executed C exact program with D15/D16 verified compressed sidecars, exit 0, JSON byte-identical. Remote R15/R12/R9 core and D15/D16 sidecars match cached Git blobs 5/5. Reauthenticated nine production fixed starts using prior D trusted object/CLOSE chain; not full 40,001-event refetch. Independent zero-native program uses full actor/epoch/offset/word identity (C omits epoch), strict legal states, cached trajectories within existing H=4.

## Accepted: single material key mediates local child formation

23/23 parent and child baseline accepted. In each parent-offered-removal intervention, exact child missing in post material and not accepted next step, parent row delta precisely one material key equal to actual parent write target. Parent/child target keys distinct 23/23; no additional offered same-target token in actual parent prestate (not general alias impossibility). H differs on 5/23 (one key), same on 18/23. Input credit changes on all 23 (22 save 16 units, 1 saves 13); all other non-X/H/credit fields equal. Independently restore just the single material key, not whole arbitrary row, holding removal H and credit. Independently restore H alone; XH restores both while holding removal credit (C XH instead uses whole baseline including credit).

| Intervention | exact child accepted | child output equals baseline |
|---|---:|---:|
| baseline |23|23|
| parent removed |0|4|
| one-key X-only |23|23|
| H-only |0|4|
| XH with removed credit |23|23|

H-only output equals removal in all 23, hence 4 unchanged target outputs do not show H rescue. X-only full next rows equal baseline 23/23, full next H 22/23 (exception fixture 36592 C, child 36596, parent H difference [1,38,1,0]); XH full next rows and H 23/23. All intervention states validated, no native. Supports necessity of target material state in these matched local contexts and sufficiency of replacing one key for child formation/execution/output, not universal history irrelevance, functional equivalence or cross-generation inheritance. Removing offered relation changes credit and possibly activation; credit-matched intervention controls this in rescue. This is externally intervened rescue, not autonomous restoration.

## Material error: the claimed 31 continuations are invalid

C lines building `child_to_links`: key is `lk['accepted_version']` (the child of the *current* edge), not `par` (the causal parent of a later edge). It appends the current step once per parent; lookup returns the same child step, not a later step. All 31 reported successors are same-step self-counts; C's 23/23 and A's 31 claims rejected. Correct join binds fixture, branch, full epoch-aware rule identity as actual prior parent and explicit step+1. Result:

- 2/23 input edge occurrences (2/19 unique child occurrences) have a documented next child edge; exactly 2 temporal join edges. 19/23 input occurrences (15/19 unique children) are at final horizon step and right-censored; among four step-3 input edges, 2/4 have a documented continuation. The other two have no such documented link in this window; not a universal absence proof.
- Both real chains from the same fixture 28309, F/C paired branches, step 28311 parent (slot1 epoch1 offset0 word [0,1,0,2]), 28312 child (offset54 [2,2,2,2]), 28313 grandchild (offset42 [0,2,2,0]); grandchild target [1,75]. This is one chain structure witnessed in two input branches, not independent mechanisms.
- Executed full existing-window third-step counterfactual for both. Baseline grandchild accepted and output 2; drop first parent => grandchild not accepted, output 1; single-material-key X rescue at parent post => grandchild accepted, output 2; H-only => not accepted, output 1; credit-matched XH => accepted, output 2. Drop child directly on baseline => grandchild not accepted, output 1. 2/2 in each case. Stronger local material-mediated chain witness, not isolated exclusive path mediation, autonomous re-formation or independent composite mechanism proof.

## Alias control correction

C synthetic tests named OWN call `build_tokens_r15(...,'RWEL_ALL')`, no activation/composition step, code4 target14 is a hole, target None, token count0; not dynamic OWN alias evidence. Corrected independent legal isolated control with common H target offsets 10/11 set 1, old target 0 and fixed state skeleton: OWN code0 and code12 (word [0,1,1,0]) both actual accepted, target [1,19], output1; OWN code1 accepted target [1,20], output1. ALL code0 and code1 respectively accepted at those targets; ALL code12 targets hole and not accepted. All six COMMIT, strict legal states. This establishes bounded same-position same-address/action alias and replacement under this synthetic activation context, not full functional equivalence or natural reachability. No simultaneous competing alias in 23 actual parents; absence is not a substitution proof there.

## Scientific disposition

Accept local material rescue, correct successor statistic and alias control in R17 report/decision/manifest/CURRENT/HANDOFF under A ownership. R17 A closure remains scientifically reasonable: no proof of stable independent effective composite operation, autonomous re-formation, cross-generation transfer or recursively accumulated functionality. R18 pivot to different minimal combination structure is consistent with north star, but no universal impossibility of function composition from a fixed increment primitive is proven. A fixed primitive may in principle generate richer organization; do not require evolving the fixed meta-law or preinstalling semantic operation outcomes. Demand matched distinct rule roles, joint-vs-each-single comparison on multiple contexts, actual read/write output, preservation/replacement and re-formation under disturbance, with old function regression and resource/provenance closure before admission. Stop default RWEL window/flip/stock tuning; retain the corrected finite evidence. No natural run or READY_TO_RUN.

## Evidence

- `verify_r17_independent.py` SHA256 165312b10aef35144144385379590dcfaaebd7421d27050ad1e723d4f3163830
- `d_r17_independent_result.json.gz` gzip SHA256 2a617bb1debd86c743c4ed37d8af9e7c97dd7f16c398f6af8f3853b474f3c462; raw SHA256 0750175a4b273dc5d3cf584208730fa006c31fb1f26a849a4be44e3fcc490cd5
- 23 full exact-identity intervention records, two three-rule chain probes, six synthetic dynamic alias controls; native_calls=[].
- Reproduction depends on prior D audit workspace and cached production root/head and object chain, not standalone complete production mirror. No frozen changes, no raw changes, no CURRENT/HANDOFF changes.
