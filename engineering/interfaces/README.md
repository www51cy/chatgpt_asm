# 输入输出与状态矩阵接口

内存矩阵/输入事件接口在 `state_matrix.py`，全局运行状态与动态关系接口在 `state_runtime.py`，检查点接口在 `checkpoint.py`。矩阵/运行状态测试在 `test_state_matrix.py`，检查点测试在 `test_checkpoint.py`。

## 运行测试

```bash
python -m unittest -v test_state_matrix.py test_checkpoint.py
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
- `checkpoint.py`提供带SHA256的JSON检查点，严格绑定类/MRO/step函数/Node/RNG/profile；
- UTF-8-SIG、固定字段顺序、流式CSV写入。

## 明确限制

目前CSV快照只支持显式的 `post_tick` 边界。中间阶段（状态律后、TTL后、门写后、ISA后）必须在不改变执行顺序的前提下通过只读观察钩子实际采集；未接入的阶段会被拒绝。E4已在所检查G14-J路径通过断点恢复，但不自动推广到其他历史基座或不同MRO。
