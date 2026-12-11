# Reproduce §127
From extracted root:

```sh
sha256sum -c SHA256SUMS
p=artifacts/U1_FUTURE_STATE_CLOSURE/transaction_control_lease
python -B "$p/verify127.py" > /tmp/verify127.json
cmp /tmp/verify127.json "$p/evidence127.json"
PYTHONPATH=.:engineering/interfaces:bases/U1/G14J/source:artifacts/U1_FUTURE_STATE_CLOSURE/pair_protection:artifacts/U1_FUTURE_STATE_CLOSURE/active_content_reentry:$p python -B -m unittest -v engineering.candidates.test_joint_relation_contract engineering.candidates.test_source_continuation engineering.candidates.test_source_port_contract engineering.candidates.test_content_relation_bootstrap test_pair124 test_reentry125 test_control127
```

Zero-step offline comparison; to reproduce the fixed22894-step run, move sealed run127 outside a separate working copy, execute `python -B "$p/run127.py"` once and compare decoded ledgers (gzip metadata may differ). Do not alter sealed originals. Scope: current experiment, frozen source, actual §126 comparator and transitive start/hash/test dependencies. Prior §124/125 raw and §123 raw except start omitted; inherited standalone verification scripts that require those omitted trajectories are not covered by this archive. CI suspended.
