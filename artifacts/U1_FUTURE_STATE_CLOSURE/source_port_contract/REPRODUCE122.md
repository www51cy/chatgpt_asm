# Reproduce §122 (Python 3.13.5)
From extracted archive root:

```sh
sha256sum -c SHA256SUMS
p=artifacts/U1_FUTURE_STATE_CLOSURE/source_port_contract
python -B "$p/analyze122.py" > /tmp/verify122.json
cmp /tmp/verify122.json "$p/evidence122.json"
PYTHONPATH=.:engineering/interfaces:bases/U1/G14J/source python -B -m unittest -v engineering.candidates.test_joint_relation_contract engineering.candidates.test_source_continuation engineering.candidates.test_source_port_contract
```

This reconstructs historical records, not a new whole-machine run. Only current analysis, frozen source, actual §121 raw data and the direct transitive restore/verification dependencies of inherited run121.prepare are included. No §120 raw ledger or whole historical ZIP chain. Remote CI is a separate engineering gate and remains unconfirmed; the scoped archive is not the full repository checkout needed by CI.
