# Reproduce §130
From extracted archive root:

```sh
sha256sum -c SHA256SUMS
p=artifacts/U1_FUTURE_STATE_CLOSURE/inherited_seal_continuity
python -B "$p/verify130.py" > /tmp/verify130.json
cmp /tmp/verify130.json "$p/evidence130.json"
awk -F, 'NR==1 || ($1=="opening" && ($2==2 || $2==3))' "$p/final_sources130.csv" > /tmp/new_birth_sources130.csv
cmp /tmp/new_birth_sources130.csv "$p/new_birth_sources130.csv"
PYTHONPATH=.:engineering/interfaces:bases/U1/G14J/source:artifacts/U1_FUTURE_STATE_CLOSURE/pair_protection:artifacts/U1_FUTURE_STATE_CLOSURE/active_content_reentry:artifacts/U1_FUTURE_STATE_CLOSURE/history_selected_protection:$p python -B -m unittest -v engineering.candidates.test_joint_relation_contract engineering.candidates.test_source_continuation engineering.candidates.test_source_port_contract engineering.candidates.test_content_relation_bootstrap test_pair124 test_reentry125 test_history129 test_seal130
```

The verifier runs zero new machine steps. For independent reproduction of the fixed49140-step experiment, use a separate extracted copy, move sealed run130 outside it, then execute `python -B "$p/run130.py"` once and compare decoded ledgers (gzip metadata may differ). No retries or horizon changes. The §129 verifier is retained for pinned Bridge identity but its own older staged comparator data is not included; §130 uses the actual sealed §129 comparator directly. CI suspended, no independent audit claim.
