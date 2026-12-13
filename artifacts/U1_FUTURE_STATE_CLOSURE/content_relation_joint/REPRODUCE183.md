# §183 reproduction

At package root set:

```
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
D=artifacts/U1_FUTURE_STATE_CLOSURE/content_relation_joint
python "$D/audit183_split.py" 10 00
python "$D/audit183_split.py" 11 01
python "$D/finalize183.py"
python -m unittest discover -s engineering/interfaces -p test_checkpoint.py
```

All commands above are zero-machine-step checks; use the split invocations to avoid host timeout. Verify top-level SHA256SUMS before regenerating derived files. run183/SHA256SUMS follows decisions/U1_RAW_ARCHIVE_FORMAT.md: attempts/start/end name the plaintext and hash decompressed content; events/states name and hash their unchanged gzip bytes. Attempts were losslessly normalized to gzip -9 -n at closeout; no plaintext changed. Original protocol/runner are unchanged. For an independently authorized dynamic replay, preserve the original run183 directory separately, then invoke run183.py with the same PYTHONPATH; if the host times out at an arm boundary, resume183.py can execute only a not-yet-executed arm from the recorded common checkpoint (reject an existing partial arm other than matching start alone). Never overwrite originals or interpret partial attempts as completed runs. The package includes §179 prefix57344 and §180 raw reference as direct dependencies, plus §181 exact helper (no §181 trajectory). A audit, not independent D.
