# §210 复算（零新增机器拍）
Python 3.10+，离线包根：
```sh
sha256sum -c SHA256SUMS
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
export ASM_PROJECTION_ARCHIVE="$PWD/artifacts/U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition/run200"
D=artifacts/U1_FUTURE_STATE_CLOSURE/productive_relation_reception
python "$D/verify210.py" /tmp/reproduce210
for f in verified210.json matrix210.csv products210.csv production210.csv consumption210.csv carry210.csv; do cmp "$D/$f" "/tmp/reproduce210/$f" || exit 1; done
python -m unittest -q test_state_matrix test_checkpoint test_streaming_transitions test_incremental_checkpoint test_production_projection
```
已关闭实算预算；独立重现需另行授权且在独立副本中移除该副本run210，执行prepare、keep（先核原档控制）、restore54、restore61、restore_both。不覆盖原件。§200六原件、§205六投影和适配器、§206/209复用接口、§209直接共同产物及both/seg01是直接复算依赖，非历史全包。
