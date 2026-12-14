# §215 reproduction (zero new machine ticks)

Extract the complete CORE ZIP. From its root:

```sh
sha256sum -c SHA256SUMS
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
export ASM_PROJECTION_ARCHIVE="$PWD/artifacts/U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition/run200"
python artifacts/U1_FUTURE_STATE_CLOSURE/production_product_selfwrite/verify215.py
```

Compare regenerated CSV and JSON files to the package manifest. The verifier restores and checks sealed segments, not a new dynamics run. `run215/SHA256SUMS` hashes decompressed logical names when stored with `.gz`; segment manifests retain the native logical names. `archive215.json` records exact stored file hashes and Git blob identities. For historical common cut only the actually required §203 common checkpoint, protocol, summary and manifest are included, not its unrelated run203 objects. Do not invoke run215 for reproduction: original one-run budget closed.
