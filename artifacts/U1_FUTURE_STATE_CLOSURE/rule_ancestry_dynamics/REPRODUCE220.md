# Reproduce §220 (read-only)
From extracted package root, using Python 3 standard library only:

```
sha256sum -c SHA256SUMS
python analysis/lineage220.py inputs/run200 outputs
python analysis/causal220.py inputs/run200 inputs/run182 inputs/run203 outputs
sha256sum -c SHA256SUMS
```
All inputs use original logical manifests (gzip decompressed before hashing); no machine steps, checkpoints only decoded and compared, no machine restore/execution. Files in outputs regenerated deterministically. Remote derived large CSVs individually gzip; DERIVED_SHA256SUMS lists the uncompressed original name and logical SHA. Original archives referenced in RESULT220.md, no duplicate old originals committed. Frozen U1 and candidate MRO source included as context; analysis reads only raw archived files. Original full archive and protocol identity bound by pinned Git HEAD and original manifests. Independent D pending.
