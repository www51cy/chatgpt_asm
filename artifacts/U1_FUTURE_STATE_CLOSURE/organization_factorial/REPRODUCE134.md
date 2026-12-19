# Reproduce §134
From extracted root:

```sh
sha256sum -c SHA256SUMS
p=artifacts/U1_FUTURE_STATE_CLOSURE/organization_factorial
python -B "$p/verify134.py" > /tmp/verify134.json
cmp /tmp/verify134.json "$p/evidence134.json"
PYTHONPATH=.:engineering/interfaces:bases/U1/G14J/source:$(find artifacts/U1_FUTURE_STATE_CLOSURE -name 'test*.py' -printf '%h\n'|sort -u|paste -sd:) python -B -m unittest -q engineering.candidates.test_joint_relation_contract engineering.candidates.test_source_continuation engineering.candidates.test_source_port_contract engineering.candidates.test_content_relation_bootstrap test_pair124 test_reentry125 test_history129 test_seal130 test131 test132 test134
```

Zero new machine ticks in verification. In a separate extracted working copy move sealed run134 outside it and run `python -B "$p/run134.py"` once to reproduce all four arms; compare decoded ledgers (gzip headers may differ). No new run authorization. §133 and §130 are direct factual/old-law comparators; §132 originals and other earlier checkpoint/hash/test dependencies are needed by inherited prepare functions. No older whole archives included. CI suspended, D pending.
