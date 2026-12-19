# Reproduce §191

At extracted root:

```sh
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
D=artifacts/U1_FUTURE_STATE_CLOSURE/environment_certificate_causal
sha256sum -c PACKAGE_SHA256SUMS
python "$D/audit191.py"
python -m unittest discover -s engineering/interfaces -p test_checkpoint.py
```

Zero-step audit, not independent D. The package includes §190 exact start and complete suffix raw comparator, frozen base and direct code dependencies. For separately authorized replay, preserve the original run191 directory and execute `python "$D/run191.py" prepare`, then `python "$D/run191.py" 0` and `python "$D/run191.py" 1` separately. No retry or extension without authorization. The manifest uses original logical filenames for start/end/attempts (decompressed bytes); states/events retain original gzip bytes.
