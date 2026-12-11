# Offline reproduce §120 (Python 3.13.5)
From extracted archive root:

```sh
sha256sum -c SHA256SUMS
p=artifacts/U1_FUTURE_STATE_CLOSURE/relation_causality
python -B "$p/run120.py" --verify > /tmp/verify120.json
cmp /tmp/verify120.json "$p/evidence120.json"
python -B "$p/successor_ports120.py" > /tmp/ports120.json
cmp /tmp/ports120.json "$p/successor_ports120.json"
PYTHONPATH=.:engineering/interfaces:bases/U1/G14J/source python -B -m unittest -v engineering.candidates.test_joint_relation_contract
```

This checks saved raw output and test contracts, not a fresh 22894-tick replay. For a fresh replay, first copy the archive tree and rename the existing `run120` directory (the runner refuses to overwrite), then invoke `python -B "$p/run120.py"` once in that separate copy. Scientific reproduction does not grant authorization for additional production runs. The full remote CI YAML is retained for identity/evidence; this scoped archive does not contain unrelated L567, NL54, and other repo-wide CI inputs. Run only the dedicated local command above. §119 and its direct §117/112 reference data are included only because the current runner and verifier use their actual state/ledger/hash contracts; no older ZIP archives included.
