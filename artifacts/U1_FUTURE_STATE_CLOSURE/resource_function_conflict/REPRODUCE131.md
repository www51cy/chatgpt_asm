# Reproduce §131
From extracted root:

```sh
sha256sum -c SHA256SUMS
p=artifacts/U1_FUTURE_STATE_CLOSURE/resource_function_conflict
python -B "$p/verify131.py" > /tmp/verify131.json
cmp /tmp/verify131.json "$p/evidence131.json"
PYTHONPATH=.:engineering/interfaces:bases/U1/G14J/source:artifacts/U1_FUTURE_STATE_CLOSURE/pair_protection:artifacts/U1_FUTURE_STATE_CLOSURE/active_content_reentry:artifacts/U1_FUTURE_STATE_CLOSURE/history_selected_protection:artifacts/U1_FUTURE_STATE_CLOSURE/inherited_seal_continuity:$p python -B -m unittest -q engineering.candidates.test_joint_relation_contract engineering.candidates.test_source_continuation engineering.candidates.test_source_port_contract engineering.candidates.test_content_relation_bootstrap test_pair124 test_reentry125 test_history129 test_seal130 test131
```

Zero machine ticks in verification. To independently reproduce the fixed11380-step counterfactual, use a separate copy, move its sealed run131 directory outside, then execute `python -B "$p/run131.py"` once; compare decoded ledgers (gzip headers may differ). Older run130.py and verify130.py are included for import/Bridge identities, not to rerun §130; only directly consumed opening originals and inherited recovery dependencies retained. CI suspended. No independent audit claim.
