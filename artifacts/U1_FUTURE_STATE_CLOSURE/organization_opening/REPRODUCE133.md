# Reproduce §133
From extracted root:

```sh
sha256sum -c SHA256SUMS
p=artifacts/U1_FUTURE_STATE_CLOSURE/organization_opening
python -B "$p/verify133.py" > /tmp/verify133.json
cmp /tmp/verify133.json "$p/evidence133.json"
PYTHONPATH=.:engineering/interfaces:bases/U1/G14J/source:$(find artifacts/U1_FUTURE_STATE_CLOSURE -name 'test*.py' -printf '%h\n'|sort -u|paste -sd:) python -B -m unittest -q engineering.candidates.test_joint_relation_contract engineering.candidates.test_source_continuation engineering.candidates.test_source_port_contract engineering.candidates.test_content_relation_bootstrap test_pair124 test_reentry125 test_history129 test_seal130 test131 test132
```

Verification uses zero machine steps. For reproduction, in a separate extracted copy move run133 outside the tree and execute `python -B "$p/run133.py"` once; compare decoded ledgers. Prior §131 raw arms are not required by §133 and omitted; prior verifiers retained for identity/import context are not necessarily separately runnable. CI suspended.
