# §186 reproduce
From extracted root:

```
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
D=artifacts/U1_FUTURE_STATE_CLOSURE/feedback_future_contribution
sha256sum -c PACKAGE_SHA256SUMS
python "$D/audit186.py"
python -m unittest discover -s engineering/interfaces -p test_checkpoint.py
```

Zero-step verification. For separately authorized exact replay, preserve the original run186 directory elsewhere, retain the frozen protocol and input checkpoint, then run `python "$D/run186.py" keep`, `python "$D/run186.py" 67824`, `python "$D/run186.py" 67978`, `python "$D/run186.py" 67985` separately. No overwriting originals. `run186/SHA256SUMS` names original plaintext for checkpoint/attempt files and hashes unchanged gzip bytes for states/events. Full original-opening §180 is a reference, not newly executed here. A audit, not D.
