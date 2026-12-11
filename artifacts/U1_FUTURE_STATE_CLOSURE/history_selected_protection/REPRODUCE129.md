# Reproduce §129
From extracted root:

```sh
sha256sum -c SHA256SUMS
p=artifacts/U1_FUTURE_STATE_CLOSURE/history_selected_protection
python -B "$p/verify129.py" > /tmp/verify129.json
cmp /tmp/verify129.json "$p/evidence129.json"
PYTHONPATH=.:engineering/interfaces:bases/U1/G14J/source:artifacts/U1_FUTURE_STATE_CLOSURE/pair_protection:artifacts/U1_FUTURE_STATE_CLOSURE/active_content_reentry:$p python -B -m unittest -v engineering.candidates.test_joint_relation_contract engineering.candidates.test_source_continuation engineering.candidates.test_source_port_contract engineering.candidates.test_content_relation_bootstrap test_pair124 test_reentry125 test_history129
```

Zero new machine steps for verification. To independently reproduce both fixed arms, move sealed run129 outside a separate working copy, execute `python -B "$p/run129.py"` once and compare decoded ledgers (gzip metadata may differ). Do not alter sealed originals. CI suspended. Archive includes current run, frozen source, and necessary direct/transitive comparison, restoration and regression files. Staged §123/124/125 raw is needed for exact whole-history comparison; older raw hash dependencies are required by the inherited runner. No old ZIP chain, no §126–128 raw trajectories.
