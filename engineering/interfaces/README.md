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

CSV快照阶段标签由 `engineering/observation/phase_observer.py` 在真实G14-J MRO的方法边界回调支持：`post_state_law`、`post_ttl`、`post_gate`、`post_ISA`、`post_tick`。真实T3 24,271拍配对运行及四份阶段CSV回放通过，见`engineering/observation/E5_PHASE_OBSERVER_REPORT.md`。标签不能脱离真实hook单独宣称阶段已采集。此观察器目前仅对该精确G14-J MRO验证，不是任意Pool的通用hook。E4 JSON与CSV检查点是两条独立实现路径，均不自动推广到其他历史基座或不同MRO。


## E5-S streaming, transitions and incremental checkpoints

- `streaming.py`: append-only schema-checked CSV writer.
- `transitions.py`: canonical state frames and typed transitions for node memory, execution fields, global runtime and sparse relations; append-only events remain a separate stream.
- `incremental_checkpoint.py`: initial/full interval checkpoints plus bounded delta CSV segments, SHA256 manifest and deterministic replay.
- Tests: `test_streaming_transitions.py` and `test_incremental_checkpoint.py`.

Run all interface tests from this directory:

```bash
python -m unittest -v test_state_matrix.py test_checkpoint.py test_streaming_transitions.py test_incremental_checkpoint.py
```

## §205 production projections (v1; archived §200 profile only)

- `production_projection.py` / `test_production_projection.py`: read-only functional projections from verified actual state/attempt/native event archives; reuse CsvStreamWriter, checkpoint verifier, ISA decoder. No change to canonical CSV/checkpoint/physical semantics.
- Six joined views: opportunity intervals, production transactions, 92-cell material endpoints, generator versions, boundary consumption, generator products. Preserve native list ordinals, raw/effective operands and prior READ/LOAD separately from the native source label. Counts are records, not automatically unique slots or causal mechanisms.
- [Contract, actual full-history evidence and reproduction](../../artifacts/U1_FUTURE_STATE_CLOSURE/production_opportunity_closure/interface_v1/README.md). 68,488 confirmed ticks; 28 live UID vacancy intervals; 15 allocations/14 births; 1,380 material rows; 30 origins; 1,406 boundary fetch-record matches; 49 child-write links. Four new tests and 27 existing regression tests passed. Only verified §200 archive profile; new candidates require matching schema/MRO and validation. No new machine steps.
