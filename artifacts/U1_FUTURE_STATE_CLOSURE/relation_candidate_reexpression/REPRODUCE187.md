# §187 reproduction

From the extracted package root:

```
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
D=artifacts/U1_FUTURE_STATE_CLOSURE/relation_candidate_reexpression
sha256sum -c PACKAGE_SHA256SUMS
python "$D/replay187.py"
python "$D/audit187.py"
python -m unittest discover -s engineering/interfaces -p test_checkpoint.py
```

Zero-step audits. Input input_64435.json.gz is the already verified §183 keep-arm start; exact logical SHA is recorded in protocol187.json and gzip SHA is pinned there. §180 raw is the direct reference, §181 run helper is required for restoration; other old runs are excluded. For separately authorized reproduction of the fixed 7287-step trial, preserve the original run187 directory first, then execute run187.py common, run187.py keep, run187.py withdraw, in that order. Do not repeat completed arms or extend the window. Raw manifest uses original logical names for start/end/attempts (decompressed bytes), original gzip bytes for states/events. A audit is not independent D.
