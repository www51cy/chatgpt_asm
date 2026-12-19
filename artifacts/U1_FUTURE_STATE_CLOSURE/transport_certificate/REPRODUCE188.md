# Reproduce §188

At extracted root:

```sh
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
D=artifacts/U1_FUTURE_STATE_CLOSURE/transport_certificate
sha256sum -c PACKAGE_SHA256SUMS
python "$D/audit188.py"
python -m unittest discover -s engineering/interfaces -p test_checkpoint.py
```

Zero-step checks, preserving original evidence. run188/SHA256SUMS follows original logical filename convention: start/end/attempts decompressed; states/events original gzip bytes. For a separately authorized replay, preserve the original run188 directory and copy only the two exact archived start.json.gz files to new keep/withdraw directories, then execute run188.py keep and run188.py withdraw separately. The prepare entry point additionally checks the full direct §180/187 raw manifests and recreates both starts; supplied starts make that unnecessary for replay. If an incomplete run occurs, retain it and stop; do not retry without authorization. The direct raw reference is included to preserve the input identities and comparator, not unrelated old experiments. A audit, not independent D.
