# Reproduce §124 (Python 3.13.5)
From extracted archive root:

```sh
sha256sum -c SHA256SUMS
p=artifacts/U1_FUTURE_STATE_CLOSURE/pair_protection
python -B "$p/verify124.py" > /tmp/verify124.json
cmp /tmp/verify124.json "$p/evidence124.json"
PYTHONPATH=.:engineering/interfaces:bases/U1/G14J/source:$p python -B -m unittest -v engineering.candidates.test_joint_relation_contract engineering.candidates.test_source_continuation engineering.candidates.test_source_port_contract engineering.candidates.test_content_relation_bootstrap test_pair124
```

This is offline verification, zero new machine steps. For independent reproduction of the fixed 12818-step continuation, use a separate extracted working copy, move the sealed run124 directory outside it, then execute `python -B "$p/run124.py"` once and compare decoded ledgers (gzip metadata may differ). Do not alter the original archive. CI temporarily suspended. Inherited source and required direct transitive restore, hash, comparator and test dependencies only.
