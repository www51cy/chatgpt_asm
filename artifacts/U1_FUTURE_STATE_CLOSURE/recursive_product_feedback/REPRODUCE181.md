# §181 bounded recovery reproduction

Use Python 3.13.5 or compatible Python, package root. The frozen base and direct imported candidate sources, checkpoint/matrix adapters, §180 complete direct-control raw, 8-row CSV and 276-cell matrix, and §179 sealed cut plus manifest are included. No §178 raw is required for this bounded trial; §180's original full cross-version audit is not being re-executed. The initial incomplete full trial is archived separately and must not be rerun under this protocol.

Original run181.py and recover181.py are preserved byte-for-byte; their protocols give source and runner hashes. For zero-step audit copy run181/recovered to recovered181 in the section folder, then:

```sh
export PYTHONPATH=.:engineering/interfaces:bases/U1/G14J/source
python -m unittest discover -s engineering/interfaces -p 'test_checkpoint.py'
python artifacts/U1_FUTURE_STATE_CLOSURE/recursive_product_feedback/audit181.py
python artifacts/U1_FUTURE_STATE_CLOSURE/recursive_product_feedback/recurrence181.py
```

Compare regenerated evidence181.json, matrix181.json, feedback181.csv and recurrence181.json against packaged versions. For reconstructing the exact common checkpoint without steps, copy run181/interrupted to interrupted181 and rename the two `.gz.partial` files to original `.gz` names; preserve archived copies. Run `recover181.py prepare` only in a clean work copy with no recovered181 directory. It verifies the real §179 cut and §180 prefix, freezes the two common states and records failed bytes. Dynamic reruns require a distinct explicit manager authorization; neither arm may be rerun in the original run folder. `recover181.py keep` then `recover181.py recursive` are original commands; keep must match the archived §180 end and ledger before the second arm runs. Interrupted compressed files are deliberately invalid gzip and are hashed as compressed partial bytes, not complete logical ledgers.
