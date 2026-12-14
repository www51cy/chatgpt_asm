# §219 reproducibility (zero new machine steps)

From the unpacked package root, run:

```
sha256sum -c SHA256SUMS
python analysis/dynamics219.py inputs/events inputs/earlier outputs
python analysis/matched219.py inputs/matched inputs/earlier outputs
(cd outputs && sha256sum -c ../analysis/DERIVED_SHA256SUMS)
sha256sum -c SHA256SUMS
```

The scripts parse the original event subset and earlier audited derived tables. No machine module is imported; full checkpoints are decoded only for observed fields, and hashes plus prefix/offset/endpoint consistency are verified. No full-state restoration or independent re-audit of older dynamics. Source files remain verbatim; earlier manifests may reference original files not needed for this analysis, and only the named members are checked by the script. `SHA256SUMS` checks all files actually in this package. Frozen base is provided but not executed. `evolution218.py` is the directly reused helper. `write_transitions219.csv` is the original uncompressed logical derived table (compressed as a single file in remote git); its SHA is listed in DERIVED_SHA256SUMS. Original provenance and receipt index is preserved. No new raw machine ledger is generated.
