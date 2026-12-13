# Reproduce §189

At extracted root:

```sh
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
D=artifacts/U1_FUTURE_STATE_CLOSURE/transport_original_opening
sha256sum -c PACKAGE_SHA256SUMS
python "$D/audit189.py"
python -m unittest discover -s engineering/interfaces -p test_checkpoint.py
```

Zero-step verification. The supplied original raw manifest hashes events/states gzip bytes and decompressed start/end/attempts according to original logical filename. Nine start/end restores and matrix noninterference were verified during execution; this audit verifies checkpoint digests, node/ledger parity and certificate source without new machine steps. For a separately authorized replay, preserve the original run189 directory, run `python "$D/run189.py" prepare`, then each segment index 0 through 8 separately. Do not restart or retry an uncertain incomplete segment without new authorization. The package includes §180 raw reference and necessary frozen source/helper, not unrelated old runs. A audit, not independent D.
