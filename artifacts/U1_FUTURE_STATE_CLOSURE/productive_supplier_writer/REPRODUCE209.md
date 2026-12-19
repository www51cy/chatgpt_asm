# §209 独立复算（零新增机器拍）
Python 3.10+，离线包根目录：
```sh
sha256sum -c SHA256SUMS
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
export ASM_PROJECTION_ARCHIVE="$PWD/artifacts/U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition/run200"
D=artifacts/U1_FUTURE_STATE_CLOSURE/productive_supplier_writer
python "$D/verify209.py" /tmp/verify209_reproduction
cmp "$D/verified209.json" /tmp/verify209_reproduction/verified209.json
cmp "$D/chains209.csv" /tmp/verify209_reproduction/chains209.csv
cmp "$D/matrix209.csv" /tmp/verify209_reproduction/matrix209.csv
python -m unittest -v test_state_matrix test_checkpoint test_streaming_transitions test_incremental_checkpoint test_production_projection
```
`run209.py`是已完成的预注册实算程序，原始目录不可覆盖。独立动力学重现只能在另一个完整副本中移除该副本的run209目录后，按事前预算依次运行prepare、四臂各0、1；本科研授权已关闭，不再自动重跑。归档中的§207仅保留直接依赖seg01，§200原始控制及§205六表不可缺；没有历史包全量堆叠。
