# Reproduce §190

At extracted root:

```sh
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
D=artifacts/U1_FUTURE_STATE_CLOSURE/environment_order
sha256sum -c PACKAGE_SHA256SUMS
python "$D/audit190.py"
python -m unittest discover -s engineering/interfaces -p test_checkpoint.py
```

Zero-step verification. The supplied exact start and reference suffix are sufficient for audit and separately authorized replay; preserve original run190, then create a fresh run190 containing only archived start.json.gz and run `python "$D/run190.py" 0` then `python "$D/run190.py" 1` separately. The prepare entry checks the full previous §189 manifest; only necessary comparator prefix checkpoint, two suffix state streams, terminal/events, reference manifest and original §180 start (helper import) are included. For prepare use complete §189 archive. No retry without authorization. Original logical filenames in raw manifest: start/end/attempts decompressed; existing states/events gzip bytes unchanged. A audit, not independent D.
