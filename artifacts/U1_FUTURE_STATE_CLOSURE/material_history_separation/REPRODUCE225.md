# §225 reproduce (zero new machine steps)
From extracted core root:

```
sha256sum -c SHA256SUMS
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
T=artifacts/U1_FUTURE_STATE_CLOSURE/material_history_separation
python "$T/verify225.py"
sha256sum -c SHA256SUMS
```

Verifies immutable runner/candidate, §200 archive, §224 sealed starts/ends and exact matched material interventions, all six new raw segments and prior keep segments, restoration and matrix noninterference, true births, ordered suffix event projections and checkpoint differences. Regenerates eight derived tables/JSON without steps. `run225.py prepare` and each arm/segment specify original preregistered dynamics, not authorization to repeat. Existing directories refuse restart. Logical raw hashes refer to uncompressed original names. Complete original input controls retained only as direct comparison dependencies.
