# Reproduce §123 (Python 3.13.5)
From extracted archive root:

```sh
sha256sum -c SHA256SUMS
p=artifacts/U1_FUTURE_STATE_CLOSURE/content_relation_bootstrap
python -B "$p/verify123.py" > /tmp/verify123.json
cmp /tmp/verify123.json "$p/evidence123.json"
PYTHONPATH=.:engineering/interfaces:bases/U1/G14J/source python -B -m unittest -v engineering.candidates.test_joint_relation_contract engineering.candidates.test_source_continuation engineering.candidates.test_source_port_contract engineering.candidates.test_content_relation_bootstrap
```

This is offline verification, zero new machine steps. The fixed runner refuses an existing output directory. To reproduce the 22894-step experiment, use a separate extracted working copy, move the sealed run123 directory out of it, then execute `python -B "$p/run123.py"` once and compare decoded ledgers (gzip metadata and run-file digests can differ). Do not alter the original archive. CI temporarily suspended at user's direction; local tests retain their scope, not remote CI acceptance. No historical archive chain.
