# Reproduce §132
From extracted root:

```sh
sha256sum -c SHA256SUMS
p=artifacts/U1_FUTURE_STATE_CLOSURE/organization_resource_arc
python -B "$p/verify132.py" > /tmp/verify132.json
cmp /tmp/verify132.json "$p/evidence132.json"
PYTHONPATH=.:engineering/interfaces:bases/U1/G14J/source:$(find artifacts/U1_FUTURE_STATE_CLOSURE -name 'test*.py' -printf '%h\n'|sort -u|paste -sd:) python -B -m unittest -q engineering.candidates.test_joint_relation_contract engineering.candidates.test_source_continuation engineering.candidates.test_source_port_contract engineering.candidates.test_content_relation_bootstrap test_pair124 test_reentry125 test_history129 test_seal130 test131 test132
```

Zero machine ticks in verification. In a separate extracted working copy, move sealed run132 outside it and execute `python -B "$p/run132.py"` once to reproduce the fixed suffix, then compare decoded ledgers (gzip headers may differ). No new run authorization, CI suspended. Prior §131 fact/veto and §130 opening raw are direct comparator/recovery dependencies. Older unnecessary full runs not included. Do not interpret source validation as independently proven complete hereditary functional identity.
