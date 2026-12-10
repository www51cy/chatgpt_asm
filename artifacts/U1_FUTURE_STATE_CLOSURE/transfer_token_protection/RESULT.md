# Transfer-token protection engineering fixture

Input GitHub commit `428511c7df78342520aa5d0c91a287a26fdc60fd`. Role A, candidate implementation and artificial verification. Inherits §90 address composition, §92 separated protection and address effects, and §94 conditional coexistence. Frozen U1 unchanged.

The native fetched-code lease is checked first. A changing gate proposal that reaches the existing veto hook is rejected if it targets the current verified-transfer token address of the active pair. The hook leaves the token available to the inherited NEXT consumer. No additional physical state or instruction is introduced.

Four direct artificial gate cases distinguish an active token veto from the existing lease veto and from no token. Three integrated artificial arms execute 18 total ISA slots. Actual validation captures address 89. Each arm restores a full checkpoint before the gate and compares the complete recaptured checkpoint after preparing the existing lazy tape digest. Baseline, candidate and token-removal results are respectively (2,91,2), (1,91,2) and (2,2,1) for parent address-89 value, final pointer and verification count. Both token arms log consumption of the original token by NEXT. The first capture attempt without materializing the lazy digest failed exact recapture and was corrected in the fixture.

From repository root:

```sh
PYTHONPATH=.:engineering/interfaces:bases/U1/G14J/source python3 -B artifacts/U1_FUTURE_STATE_CLOSURE/transfer_token_protection/verify_gate.py
```

Zero whole-machine steps. This is an artificial coexistence witness. Natural expression, successful joint production, recurrence, and stage 9b remain unverified. A separate bounded natural protocol and authorization are required.

Follow-up: §90 archive restored in staging, all nine baseline objects and 11 inherited source hashes checked. Twelve additional artificial ISA slots compared observed and unobserved execution, with exact terminal payload agreement excluding observer identity and its log. The runner defaults to zero-step preflight. The offline verifier passed a sealed synthetic no-witness case. Its positive matches are leads for pointer-continuity verification, not causal verdicts. No candidate natural computation or approval was issued.
