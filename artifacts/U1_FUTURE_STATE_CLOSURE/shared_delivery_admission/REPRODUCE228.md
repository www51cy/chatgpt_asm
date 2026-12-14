# Reproduce §228 (zero machine steps)
From an extracted CORE root or pinned repository root:

```
python -B artifacts/U1_FUTURE_STATE_CLOSURE/shared_delivery_admission/shared228.py
```

The script uses §200/run200 and §226/run226/seg05/end.json.gz with the original logical manifests, plus the existing checkpoint/matrix interface. It does not import the machine runtime or restore a pool. `versions228.csv`, `deliveries228.csv`, `program_relays228.csv`, `scalar_alternatives228.csv`, and `result228.json` are deterministic outputs. If the git evidence CSVs are stored as individual gzip files, compare decompressed bytes with the regenerated CSVs. No previous machine run is authorized. All raw original identities are inherited, not rewritten.
