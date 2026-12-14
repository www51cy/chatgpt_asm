# Reproduce §221 (Python 3 standard library only)

Extract the CORE ZIP into a new directory. From package root:

```
sha256sum -c SHA256SUMS
python analysis/coexpression221.py .
sha256sum -c SHA256SUMS
```

This re-extracts six §220 CSV projections by calling the inherited `analysis/lineage220.py` in a temporary directory, validates the §200/201/202 original logical manifests (gzip decompressed when original names are listed), verifies exact checkpoint payload hashes, compares 49 original event classes, and writes 14 deterministic derived files in `outputs/`. No machine instantiation, checkpoint restore, fetch or step occurs. Source parsing for the finite control relation uses the original frozen Pool/LocalFlow definitions; whole-machine equivalence is not inferred. Full package contains frozen U1 source, actual §200 candidate dependency closure, the three raw archived inputs, two protocols and selected necessary §220 outputs/source. New Git paths contain only §221 analysis and results; reconstruct package input layout with fixed input HEAD `0553849d233c0eb544e55a6cf9af7f07dfeb014f`: `artifacts/U1_FUTURE_STATE_CLOSURE/{coexisting_branch_condition/run200,native_recursive_rule_chain/run201,native_rule_coexistence/run202}` → inputs/{run200,run201,run202}; protocol201.json and protocol202.json from their corresponding parent directories → inputs; `rule_ancestry_dynamics/lineage220.py` → analysis; roots220, self_fetches220, self_products220, formation220, transfers220, birth_versions220 CSVs → inputs/derived220 (decompress gzip if present). The package's original file hashes and derived output logical hashes are independently checked. Old original files remain at their prior Git locations, not repeated in this commit. No scientific CI.

Initial local analysis failed on encoded checkpoint non-list state and on a real reclaim tick with a native HALT trace but no posttick node. Fixed by decoding only relevant event lists and explicitly checking RECLAIM before permitting the last slot. These were analysis errors, not machine runs. Actual scope: archive byte/payload/receipt and selected state/event verification, not new independent dynamics or D audit.
