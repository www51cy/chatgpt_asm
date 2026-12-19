# §224 reproduce (zero new machine steps)
From extracted core root:

```
sha256sum -c SHA256SUMS
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
T=artifacts/U1_FUTURE_STATE_CLOSURE/cross_source_generator_composition
python "$T/test224.py"
python -m unittest engineering.interfaces.test_checkpoint engineering.interfaces.test_state_matrix
python "$T/verify224.py"
sha256sum -c SHA256SUMS
```

This verifies immutable source, actual sealed §223 source segment and historical §200/223 control, §209 finite evidence CSV, exact candidate checkpoints and all native suffixes and attempts, then regenerates seven derived outputs. `run224.py prepare` and segment indices 0,1,2 describe the original frozen dynamic run; the packaged run already exists and refuses restart. No authorization to repeat dynamics. Logical raw hashes in run224/SHA256SUMS refer to the uncompressed original names; gzipped files decode to those bytes. The external package SHA256 is separate.
