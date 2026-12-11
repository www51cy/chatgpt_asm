# Reproduce §128
From extracted root:

```sh
sha256sum -c SHA256SUMS
p=artifacts/U1_FUTURE_STATE_CLOSURE/source_return
python -B "$p/verify128.py" > /tmp/verify128.json
cmp /tmp/verify128.json "$p/evidence128.json"
PYTHONPATH=.:engineering/interfaces:bases/U1/G14J/source:artifacts/U1_FUTURE_STATE_CLOSURE/pair_protection:artifacts/U1_FUTURE_STATE_CLOSURE/active_content_reentry:artifacts/U1_FUTURE_STATE_CLOSURE/transaction_control_lease:$p python -B -m unittest -v engineering.candidates.test_joint_relation_contract engineering.candidates.test_source_continuation engineering.candidates.test_source_port_contract engineering.candidates.test_content_relation_bootstrap test_pair124 test_reentry125 test_control127 test_return128
```

Zero-step offline comparison; to reproduce the fixed22894-step run, move sealed run128 outside a separate working copy, execute `python -B "$p/run128.py"` once and compare decoded ledgers (gzip metadata may differ). Do not alter sealed originals. Scope: current experiment, frozen source, actual §127 comparator and necessary transitive start/hash/test dependencies (including §126 checked by inherited prepare); no prior staged raw trajectories or archive chain. CI suspended.
