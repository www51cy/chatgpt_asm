# §211 零拍复算
在离线包根运行（Python 3.10+）：
```sh
sha256sum -c SHA256SUMS
D=artifacts/U1_FUTURE_STATE_CLOSURE/native_generator_channel
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces:$PWD/$D"
export ASM_PROJECTION_ARCHIVE="$PWD/artifacts/U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition/run200"
python "$D/construct211.py" /tmp/reproduce211
python "$D/verify211.py" /tmp/reproduce211/first_slot211.csv
for f in "$D"/derived/*; do cmp "$f" "/tmp/reproduce211/${f##*/}" || exit 1; done
python -m unittest -q test_construct211 test_state_matrix test_checkpoint test_streaming_transitions test_incremental_checkpoint test_production_projection
```
固定历史和冻结源码只读；无新机器step。§200完整原件及§205投影是本构造族扫描的直接依赖；§210的三份CSV及keep/start检查点是精确因果约束/非干扰复核依赖。不携带旧§209/210全部实验臂。
