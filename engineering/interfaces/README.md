# 输入输出与状态矩阵接口

内存矩阵/输入事件接口在 `state_matrix.py`，全局运行状态与动态关系接口在 `state_runtime.py`，测试在 `test_state_matrix.py`。

## 运行测试

```bash
python -m unittest -v test_state_matrix.py
```

## 当前能力

- 只读捕获92格内存矩阵和Node执行状态；
- 按UID稳定排序，显式保留pending内存的 `\N`；
- Unicode单字符输入行，记录码点及UTF-8字节；
- 原始事件行，保留完整事件tuple尾部；
- `state_runtime.py`导出全局配置、有效MRO、输入游标/哈希、调度器RNG状态及实例字段完整性覆盖检查；
- 祖先、子代指针、validated、leases和reg_source稀疏关系；
- 自动流式导出其他list/dict/set观察及来源账本；
- 未识别的实例字段或不可无损序列化的账本值会直接报错，不静默丢弃；
- UTF-8-SIG、固定字段顺序、流式CSV写入。

## 明确限制

观察器支持 `initial` 与 `post_tick` 两种明确边界；中间阶段（状态律后、TTL后、门写后、ISA后）尚未接入，未接入阶段会被拒绝。G14-J限定checkpoint原型位于 `engineering/checkpoints/g14j/`，支持已知DriftProbe类在同源、同Python版本下保存/恢复；五个固定断点及2,112拍续算通过。它不是所有U1/L567配置的通用恢复接口。冻结依赖与实验卷尚未完整镜像到GitHub，故远端干净clone复现尚未闭环。
