# Reproduce §125
From extracted root:

```sh
sha256sum -c SHA256SUMS
p=artifacts/U1_FUTURE_STATE_CLOSURE/active_content_reentry
python -B "$p/verify125.py" > /tmp/verify125.json
cmp /tmp/verify125.json "$p/evidence125.json"
PYTHONPATH=.:engineering/interfaces:bases/U1/G14J/source:artifacts/U1_FUTURE_STATE_CLOSURE/pair_protection:$p python -B -m unittest -v engineering.candidates.test_joint_relation_contract engineering.candidates.test_source_continuation engineering.candidates.test_source_port_contract engineering.candidates.test_content_relation_bootstrap test_pair124 test_reentry125
```

Zero new machine steps for offline verification. For independent reproduction of the fixed12815-step continuation, use a separate extracted working copy, move the sealed run125 directory outside it, then execute `python -B "$p/run125.py"` once and compare decoded ledgers (gzip metadata may differ). Do not alter the original archive. CI temporarily suspended. Scope is current work plus frozen source and necessary direct transitive restore/hash/comparator/test dependencies, not all historical archives.
