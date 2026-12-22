# U1-R · 单一整机工程

当前唯一实现：[src/u1r/](src/u1r/__init__.py)，**同一工程持续继承迭代，不另起 R2/G2 等并行机器**。未冻结、未获自然运行授权。冻结 U1/L567/I08 原件不动。

- [整体架构](ARCHITECTURE.md) · [物理](PHYSICS.md) · [数学](MATHEMATICS.md) · [继承](INHERITANCE.md) · [验收](ACCEPTANCE.md)。
- 当前公开入口 `u1r.World`、`u1r.step`、`u1r.advance_state`；`u1r.BaseWorld` 是完整世界中的基础状态，不是另一台当前机器。检查点保持 U1-R-G1/v1。
- [本轮单一工程实算](../../artifacts/U1_R_UNIFIED/SINGLE_ENGINE_RESULT.md) · [结果JSON](../../artifacts/U1_R_UNIFIED/single_engine_result.json) · [验收器](tests/verify_single_engine.py) · [唯一交接](../../artifacts/U1_R_UNIFIED/HANDOFF.md)。

## 单一源码与历史追溯

R0、R1、G0、G0A、G1 的现行独立目录、兼容导入和旧专用测试已移除。不再维护旧机器入口，仅使用 `src/u1r/`。

|继承能力|唯一现行实现|
|---|---|
|关系推导、竞争与组合|[relations.py](src/u1r/relations.py)|
|宽字符、AGE、GATE|[physics.py](src/u1r/physics.py)|
|完整状态与历史激活|[state.py](src/u1r/state.py)、[transition.py](src/u1r/transition.py)|
|有限资源、无干扰观察与接续|[resources.py](src/u1r/resources.py)、[observe.py](src/u1r/observe.py)、[continuity.py](src/u1r/continuity.py)|

历史源码和旧专用测试统一从[删除前固定提交 38577b24](https://github.com/www51cy/chatgpt_asm/tree/38577b24f293277aa5e8b9b217251dde58411b5c/bases/U1-R)恢复，不在当前目录复制；原始科学数据、账本与反证在 [evidence/README.md](evidence/README.md) 索引中保留。历史G0基础状态与G1完整状态checkpoint schema不改，历史基础投影仅在现行共享内核中供验收使用，不能作为另一个公开整机。

## 运行及验收

从仓库根执行：

```sh
python -I bases/U1-R/tests/verify_single_engine.py
python -I bases/U1-R/tests/verify_repair.py
python -I bases/U1-R/tests/verify_closure.py
python -I bases/U1-R/tests/verify_boundary_audit.py
python -I bases/U1-R/tests/verify_remaining.py
python -I bases/U1-R/tests/verify_q_stream.py
python -I bases/U1-R/tests/verify_anchor_events.py
python -I bases/U1-R/tests/verify_journal_review.py
```

当前包在不存在旧源码的独立临时根实际恢复并回归320/320拍；原G0/G1各320拍、历史重置320及合法回置46复现，原统一归档回归结果逐字节一致。历史统一窗口20个终点仍无LIVE，不能把整合当科学突破。

## 迭代约束

D01—D09 为现有设计约束，遵从仓库[CURRENT](../../CURRENT.md)与[AGENTS](../../AGENTS.md)。新能力直接在当前src/u1r构造并保持已验证能力；每个自然试验必须事先冻结实际版本、输入、状态及资源，不跨版本拼历史。下一构造是实际绑定身份与激活/消费闭合；不以指定UID/HALT/地址保护、改TTL、扩大资源或预装组织代替。9a有界，9b/10未通过，独立D待审。

## 当前源码审查

[缺陷修复与待裁决清单](../../artifacts/U1_R_UNIFIED/REPAIR_REVIEW.md) · [实际修复验收](../../artifacts/U1_R_UNIFIED/repair_result.json)。修复不改变合法态固定物理，未闭合问题明确OPEN；原始历史清单按其登记提交复核。

[清理后源码边界复审与保留问题](../../artifacts/U1_R_UNIFIED/BOUNDARY_AUDIT.md)：v2收据按确切源身份复算，不跨版本直接确认；v1状态与事件保持。

[B01—B09 实际构造与验收](../../artifacts/U1_R_UNIFIED/REMAINING_RESULT.md)：真实GATE执行D04 SHA48既有算术ROM；continuity.iter_generate为逐条未确认收据流；journal.py仅外部本地独立确认/存储协调器，不是物理机器，未获自然运行授权。

[可信动态锚与原紧凑事件](../../artifacts/U1_R_UNIFIED/ANCHOR_RESULT.md)：当前 journal 默认基于独立本地权威 U/A 验证全收据/事件前缀并恢复合法动态锚；`recover(verify_physics=True)` 可从根独立全重演。当前 journal 源身份不同，不自动打开旧 DB；上一版本从 76e8ff73 回查，不影响物理收据兼容。成功的 recover() 同步当前写入器；回收全段源预检后删除。工程验收：`python -I bases/U1-R/tests/verify_anchor_events.py`。

[最新源码复审与保留问题](../../artifacts/U1_R_UNIFIED/JOURNAL_REVIEW.md)：仅外部工程纠偏，不替换现行物理。

[材料表达/竞争/真实GATE形成候选](../../artifacts/U1_R_UNIFIED/FORMATION_RESULT.md)：私有 `transition.evolve_history(..., formation_trial=True)` 在同一共享内核实际工程验收600拍，保37旧首填、增2、两组统一LIVE 0→2并有匹配因果证据；独立 D 已对该形成候选工程与证据给出限定 PASS（[FORMATION_AUDIT](../../science/U1_R_UNIFIED/FORMATION_AUDIT.md)，受审提交 `6aba104a`），D04 完整物理成本/Q/独立谱系前像仍 OPEN。公开step默认律未替换，无自然授权。核心源身份变化，旧v2收据按旧源复算。
