# Reproduce §126
From extracted root:

```sh
sha256sum -c SHA256SUMS
p=artifacts/U1_FUTURE_STATE_CLOSURE/integrated_reentry
python -B "$p/verify126.py" > /tmp/verify126.json
cmp /tmp/verify126.json "$p/evidence126.json"
PYTHONPATH=.:engineering/interfaces:bases/U1/G14J/source:artifacts/U1_FUTURE_STATE_CLOSURE/pair_protection:artifacts/U1_FUTURE_STATE_CLOSURE/active_content_reentry python -B -m unittest -v engineering.candidates.test_joint_relation_contract engineering.candidates.test_source_continuation engineering.candidates.test_source_port_contract engineering.candidates.test_content_relation_bootstrap test_pair124 test_reentry125
```
Zero new machine steps for offline verification. For fixed continuation reproduction, use a separate extracted working copy, move sealed run126 outside it, execute `python -B "$p/run126.py"` once and compare decoded ledgers (gzip metadata may differ). Do not alter original archive. Current run plus frozen source and necessary restore/hash/comparison/test dependencies only. CI suspended.
