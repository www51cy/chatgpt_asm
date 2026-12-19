# §222 reproduction
Python 3 standard library. Extract CORE ZIP into a new directory, then from its root run:

```
sha256sum -c SHA256SUMS
python analysis/feedback222.py .
sha256sum -c SHA256SUMS
```

The script reads selected existing checkpoint envelopes and full event ledgers from §186, §191, §192; reconstructs source admissibility, builder changes and actual grant/consumption; writes eight deterministic output files. No machine step or restore. Package includes frozen U1 and inherited candidate source closure for source inspection, not new physics. Original source identity pinned to input HEAD 59fa2b68005d09afdd9fe506e0df4c7eb42bd5fd. Git input mapping: `artifacts/U1_FUTURE_STATE_CLOSURE/{feedback_future_contribution,environment_certificate_causal,old_delivery_causal}` -> `inputs/` same relative names, select files listed in verified222.json (if logical filename absent, use same path plus .gz; original manifests remain unchanged). Fourteen original attempt/state files are not included because zero-step analysis uses full endpoint payloads and native receipts, not full dynamics replay. Source mapping `engineering/candidates` and `bases/U1` unchanged. New Git directory contains only this round's analysis, logical derived results, reproduction and report; original data referenced by fixed paths and hashes. For a gzipped derived CSV, decompress to original filename before checking DERIVED_SHA256SUMS. No independent D or scientific CI.
