# 输入输出与状态矩阵接口

当前原型在 `state_matrix.py`，测试在 `test_state_matrix.py`。

## 运行测试

```bash
python -m unittest -v test_state_matrix.py
```

## 当前能力

- 从现存Pool节点只读捕获92格内存矩阵和Node执行字段；
- 按UID稳定排序，显式保留pending内存的 `\N`；
- CSV读写及矩阵往返；
- 单Unicode标量逐拍输入行（含码点与UTF-8字节）；
- 将原始事件流规范化为CSV行，并保留JSON payload；
- 输入和事件表支持迭代器流式写出。

## 明确限制

目前只支持显式的 `post_tick` 边界快照。中间阶段（状态律后、TTL后、门写后、ISA后）必须在不改变执行顺序的前提下通过只读观察钩子实际采集；不能从最终快照反推。该模块不是完整检查点格式，也不负责恢复机器。
