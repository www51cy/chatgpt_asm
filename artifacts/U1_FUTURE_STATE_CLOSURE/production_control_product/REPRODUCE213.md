# §213 本地零新增机器拍复算
在独立解压的离线完整包根运行：
```sh
sha256sum -c SHA256SUMS
D=artifacts/U1_FUTURE_STATE_CLOSURE/production_control_product
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces:$PWD/artifacts/U1_FUTURE_STATE_CLOSURE/generator_blank_delivery"
export ASM_PROJECTION_ARCHIVE="$PWD/artifacts/U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition/run200"
python "$D/run213.py" verify
python "$D/audit213.py"
sha256sum -c SHA256SUMS
python -m unittest -q test_construct212 test_state_matrix test_checkpoint test_streaming_transitions test_incremental_checkpoint test_production_projection
```
verify/audit重新导出四个派生文件；第二次清单核验验证字节一致。原始runner的3152拍授权已经关闭，现有run213目录拒绝再次执行；独立动力学再现需另行授权且使用新副本。冻结基座与所列旧直接依赖仅用于复算，不重跑旧节。`run213/SHA256SUMS` 列的是原始逻辑文件名，压缩文件需先解压再核验。
