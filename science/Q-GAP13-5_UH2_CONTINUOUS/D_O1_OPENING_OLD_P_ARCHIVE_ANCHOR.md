# D — O1 opening contract verification and archived old-P anchor

Verdict: **O1_OPENING_CONTRACT_VERIFIED_NO_DELIVERY**. This is a supplementary independent opening check, not O1 experimental acceptance.

Reviewed main 6e677d1c2f4957d132373541460a62a9b7061e84; previous D N1 b4ae1c9f98647b5f816baae3d465146fc8cc8872. Two A commits and five changed paths: CURRENT, PROJECT_MAP, HANDOFF, A N1 close/O1 opening decision and its manifest. Four N1 audit originals re-fetched and byte/SHA256 matched. The opening authorization commit bdb04e0b7914515773cc4a7c537f78106214e504 is bound by the follow-up manifest. No O1 construction/delivery or frozen core change in this delta. Zero-native O1 only; no natural run, READY, M9, H2, Stage9/10 admission. No repeated N1 experiment.

## Independent fixed historical anchor for O1

The existing D M8 archived nine-step engineering chain (not natural history) contains formed P=(0,2,2) at step 3, R=(2,2,0), products x=(2,2,1), y=(1,1,1), aggregate q=(1,1,0) matching payload_ysum. Source blob 65b4558367ee412b437b9eff155e55bcaafaf2e1 (SHA256 7fe42daf6385034915a2b37033641b5f487115edcd0f8c4078ace8e9e6445282); archive blob 654812b1a7514d434c7f26cab0d3c93259b09b59 (SHA256 ad6584ac2938c1ffdaa2b53129476f5fdf2551649cb8b4267bf3983b98557258). Both fetched at reviewed HEAD. The verifier extracts the pure eval_rule AST from source and checks recorded production/feedback occurrences, then evaluates q at the same recorded R, without native transitions.

| Archived steps | R | Recorded P output | Hypothetical q formula output |
|---|---|---|---|
| 4, 7 | 211 | 102 | 001 |
| 5, 8 | 222 | 202 | 121 |
| 6, 9 | 210 | 202 | 022 |

Six of six formula outputs differ across three distinct contexts; six linked occurrences, not six independent trials. No actual substituted trajectory run or proof of causal necessity. In every subsequent formation the base24 product is third in source ordering, with weighted product coefficient 3 mod 3 = 0. Actual production and feedback/formation listing alone therefore do not establish a nonzero causal contribution through that term. Other causal paths are not ruled out.

## Boundary and next gate

O1 should preserve old-function outputs on these archived contexts while proving genuinely new contribution through a real consumer and a discriminating causal control, with complete state, legality, cost and future-state closure. This fixed anchor supplements but does not replace the authorized O1 acceptance contract. Functional equivalence is not identity retention; no arbitrary cells or simulated continuity. No new machine capability, Stage9 proof, readiness, native replay or budget consumption here. No changes to CURRENT, HANDOFF, original records or frozen physics. Independent opening supplement only; B/C O1 delivery and independent audit remain outstanding.
