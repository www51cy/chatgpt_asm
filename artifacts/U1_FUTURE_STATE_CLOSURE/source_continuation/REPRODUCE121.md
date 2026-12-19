# Reproduce §121 (Python 3.13.5)
From extracted archive root:

```sh
sha256sum -c SHA256SUMS
p=artifacts/U1_FUTURE_STATE_CLOSURE/source_continuation
python -B "$p/run121.py" --verify > /tmp/verify121.json
cmp /tmp/verify121.json "$p/evidence121.json"
python -B "$p/verify_chain121.py" > /tmp/chain121.json
cmp /tmp/chain121.json "$p/chain121.json"
PYTHONPATH=.:engineering/interfaces:bases/U1/G14J/source python -B -m unittest -v engineering.candidates.test_joint_relation_contract engineering.candidates.test_source_continuation
```

This is offline verification, not a new whole-machine calculation. A separate copy with run121 directory renamed can replay the fixed authorized candidate for scientific reproduction; the runner refuses overwrites. No extra research run authorization. Prior §119 and direct §117/112 data are retained because run119.prepare and raw comparison require them; §120 raw runs are not included. Native frozen files unchanged. CI failure recorded separately; scoped archive not full repository CI input.
