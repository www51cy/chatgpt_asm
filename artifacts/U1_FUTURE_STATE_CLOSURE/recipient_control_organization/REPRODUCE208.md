# §208 独立复算
从离线包根目录，Python 3.10+。
```sh
sha256sum -c SHA256SUMS
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
export ASM_PROJECTION_ARCHIVE="$PWD/artifacts/U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition/run200"
D=artifacts/U1_FUTURE_STATE_CLOSURE/recipient_control_organization
python "$D/test_placement208.py" -v
python -m unittest -v test_state_matrix test_checkpoint test_streaming_transitions test_incremental_checkpoint test_production_projection
python "$D/verify208.py" /tmp/u1_verify208_new
```
最后一步为零新增机器拍的完整段与事件复核，可能超过45秒工具调用时限；比较六份CSV/JSON与原结果。原始段已封存，不允许在现有run208内重跑；若独立复现实验须复制到全新目录并按事前协议逐段运行，先prepare，再0..6，禁止覆盖原件。归档包只保留本轮、基座和直接复算依赖（§203共同切点、§200对照、§205六投影及分段适配器、§206恢复函数）。既有§207证据仍在原远端目录，不重复入库。
