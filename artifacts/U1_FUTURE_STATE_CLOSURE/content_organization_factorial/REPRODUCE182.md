# Reproduce §182

From the extracted package root, run:

```
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
python artifacts/U1_FUTURE_STATE_CLOSURE/content_organization_factorial/audit182.py
```

This is zero-step verification. For a fresh independent 4046-step replay, first move the archived run182 directory to a separate location (do not overwrite originals), then run run182.py from the same directory with the same PYTHONPATH. protocol182.json was fixed locally before dynamic execution; output run182 holds attempts, states, starts/ends, events and status. Original files are listed in run182/SHA256SUMS (decompressed bytes for gzip entries). The §179 prefix_24576.json.gz is the direct legal prefix input; its original logical SHA256 is checked in run182.py. The §180 archived raw and §181 exact checkpoint helper are direct dependencies; the rest of §181 raw and unrelated histories are excluded. §181 recurrence summary is context only. D independent review pending.
