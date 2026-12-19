# §216 zero-new-step reproduction

Extract the CORE ZIP and run from its root:

```sh
sha256sum -c SHA256SUMS
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
python artifacts/U1_FUTURE_STATE_CLOSURE/product_selfwrite_opening/verify216.py
```

Compare regenerated CSV/JSON to the package manifest. The program restores all eight sealed segments and checks exact node and event evidence, compares §200 and the §215 suffix and entire final payload except run_id. The latter requires the three §215 state streams and the full final segment; no unrelated old historical experiment package is included. `run216/SHA256SUMS` records logical decompressed file hashes; `archive216.json` identifies stored Git blobs. Do not invoke the dynamics runner again: the fixed one-run authorization is closed. For the 47 inherited tests add the directory containing test215.py to PYTHONPATH, set ASM_PROJECTION_ARCHIVE to the run200 path and use `python -m unittest -v test215 test_state_matrix test_checkpoint test_streaming_transitions test_incremental_checkpoint test_production_projection`.
