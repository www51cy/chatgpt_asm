# §217 reproducibility

From the package root:

```
sha256sum -c SHA256SUMS
PYTHONPATH="$PWD/engineering/interfaces" python artifacts/U1_FUTURE_STATE_CLOSURE/causal_production_synthesis/synthesis217.py
sha256sum -c SHA256SUMS
```

No new machine step or checkpoint restore/ISA execution. The script checks seven prior run logical manifests (compressed files decompressed for logical hashes), §205 six CSV hashes, checkpoint payload SHA for decoded endpoint state, and directly joins original ledgers. It consumes §214 four-arm gate CSV. Output CSVs and JSON are deterministic. For §203 natural endpoint it reads the archived §200 node row; withdrawal endpoint is full checkpoint. It does not re-audit the full previous slot-level protocols or reconstruct every old checkpoint; previous acceptance remains bounded. Source grouping uses exact native trace identity, not a statistical correlation. Distinguish last-change assignment (fixed subsequent same-value writes) and last-write assignment. Source ranks and feasible material deltas are not physical degrees of freedom.

Bridge scoped read of §203/209 original archived arms: requested scientific HEAD d0f13e4ba07f1b9614513955fd5d2bbbba5b35e1; first transport request b568087dd86d07642290b95fa61e57c6a551f53d failed (noncanonical trailing slash in directory prefixes), corrected request 9dc46ef789ac644d3adadafac106ad738b20edec, Actions transfer run 49244263164, artifact 16730611902, ZIP SHA256 0003e38ae9f86f27831b780dd3060154d295a981d7627a6f83bf4cf131f190e4. No scientific CI run. Direct Git DNS failed; previous raw mirror gaps remain. Prior logical manifests are original, not altered. Local initial script required restoring missing direct §215/§205 inputs and normalizing tuple vs list in decoded birth vectors; corrected without machine dynamics.
