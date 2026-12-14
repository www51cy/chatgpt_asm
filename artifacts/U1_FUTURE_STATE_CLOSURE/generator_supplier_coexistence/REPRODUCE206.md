# §206复算（Python 3.10+）
本轮候选和实算程序SHA256固定在事前提交2ffddd21b80ef54fbef120ff14f4b9005d6d51f8的PREREG206.json；完整protocol206.json在本轮包内。以下复算命令为零新增机器拍，不自动重启已完成运行。

```sh
sha256sum -c SHA256SUMS
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
export ASM_PROJECTION_ARCHIVE="$PWD/artifacts/U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition/run200"
# git工作树需从已归档的§203原件复制直接依赖到runner的固定根路径；离线包已有。
# cp artifacts/U1_FUTURE_STATE_CLOSURE/native_generator_inheritance/run203/common.json.gz common203.json.gz
python artifacts/U1_FUTURE_STATE_CLOSURE/generator_supplier_coexistence/verify206.py
python -m unittest -v test_state_matrix test_checkpoint test_incremental_checkpoint test_production_projection
```
verify206.py会确定性重写三份派生证据；应与封存版本逐字节一致。正式运行仅按事前预算在独立新目录执行，已有run206拒绝覆盖，不提供自动重跑入口。run206.py prepare、0、1为已执行的研究程序；其共同检查点与候选class绑定，不能把完整终点转换为自然原始开局证据。run206各段SHA256SUMS列原始文件名并以解压内容哈希核验，整体run206/SHA256SUMS列分段逻辑原件与各段状态及清单；根SHA256SUMS则列实际归档字节。冻结基座完整镜像、§200直接对照、§203共同checkpoint、§205六表与适配器是必要复算依赖，不含§204运行或其他历史实验包。
