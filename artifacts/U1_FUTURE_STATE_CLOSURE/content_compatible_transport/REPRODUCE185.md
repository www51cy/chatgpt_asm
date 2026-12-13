# Reproduce §185

From extracted root:

```
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
D=artifacts/U1_FUTURE_STATE_CLOSURE/content_compatible_transport
sha256sum -c PACKAGE_SHA256SUMS
python "$D/audit185.py"
python -m unittest discover -s engineering/interfaces -p test_checkpoint.py
```

Zero-step checks. Verify run185/SHA256SUMS using original logical filenames (start/end/attempts decompressed; states/events original gzip bytes). The package includes §180 reference and §184 original-opening prefix, terminal and event archive needed for audit, not the entire §184 raw run. Full §184 preflight originally passed; archived run185/start.json.gz and protocol are already frozen. For a separately authorized replay, preserve the original run185 directory, create a new run185 containing only the exact archived start.json.gz, then run `python "$D/run185.py" 0` and `python "$D/run185.py" 1` separately. The `prepare` command, which validates the full §184 reference raw manifest, requires the full §184 package and is not necessary to replay from the supplied start. Do not retry an uncertain incomplete segment without separate authorization. A audit, not independent D.
