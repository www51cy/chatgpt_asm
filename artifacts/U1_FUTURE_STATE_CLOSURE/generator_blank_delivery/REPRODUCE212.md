# §212 复算
在离线完整包根（Python 3.10+）进行零新增机器拍的完整证据验收：
```sh
sha256sum -c SHA256SUMS
D=artifacts/U1_FUTURE_STATE_CLOSURE/generator_blank_delivery
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces:$PWD/$D"
export ASM_PROJECTION_ARCHIVE="$PWD/artifacts/U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition/run200"
python "$D/verify212.py" /tmp/reproduce212
for f in "$D"/derived/*; do cmp "$f" "/tmp/reproduce212/${f##*/}" || exit 1; done
python -m unittest -q test_construct212 test_state_matrix test_checkpoint test_streaming_transitions test_incremental_checkpoint test_production_projection
```
`run212.py` 是已关闭预算的原始runner。当前包的run212目录已存在，拒绝重启；不自动删除原件或补跑。独立动力学再现如需进行，须另行授权、使用独立副本而非修改已封存证据。复算程序使用§200原档与§205投影、§209的16384检查点、§210 keep完整末段及两CSV；不携带旧实验所有臂。
