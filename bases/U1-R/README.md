# U1-R · 单一整机工程

当前唯一实现：[src/u1r/](src/u1r/__init__.py)，**同一工程持续继承迭代，不另起 R2/G2 等并行机器**。未冻结、未获自然运行授权。冻结 U1/L567/I08 原件不动。

- [整体架构](ARCHITECTURE.md) · [物理](PHYSICS.md) · [数学](MATHEMATICS.md) · [继承](INHERITANCE.md) · [验收](ACCEPTANCE.md)。
- 当前公开入口 `u1r.World`、`u1r.step`、`u1r.advance_state`；`u1r.BaseWorld` 是完整世界中的基础状态，不是另一台当前机器。检查点保持 U1-R-G1/v1。
- [本轮单一工程实算](../../artifacts/U1_R_UNIFIED/SINGLE_ENGINE_RESULT.md) · [结果JSON](../../artifacts/U1_R_UNIFIED/single_engine_result.json) · [验收器](tests/verify_single_engine.py) · [唯一交接](../../artifacts/U1_R_UNIFIED/HANDOFF.md)。

## 继承资产而非并行机器

|历史研究资产|已纳入当前实现|历史用途|
|---|---|---|
|R0|关系推导、真实读写足迹|[原局部原语](R0/relations.py)，仅历史参考|
|R1|同快照竞争、兼容并集|[原局部组合](R1/relations.py)，仅历史参考|
|G0|宽字符、AGE、GATE、资源、整机边界|[原整机](src/world.py)，仅历史精确参考|
|G0A|分层、共享执行与非干扰观察|[兼容入口](src/g0a/__init__.py)，模块别名，无独立实现|
|G1|动态历史H、关系激活、完整检查点|[兼容入口](src/g1/__init__.py)，调用当前U1-R，无独立实现|

旧法则及证据路径不删除、不混为同一自然轨迹。原上轮代码和设计描述 [固定提交 e2de1d6c](https://github.com/www51cy/chatgpt_asm/tree/e2de1d6ca7f308988f61663782810b0b135d5e3a/bases/U1-R) 可逐字节回查。

## 运行及验收

从仓库根执行：

```sh
python -I bases/U1-R/tests/verify_repair.py
```

当前包在不存在旧源码的独立临时根实际恢复并回归320/320拍；原G0/G1各320拍、历史重置320及合法回置46复现，上轮结果逐字节一致。历史统一窗口20个终点仍无LIVE，不能把整合当科学突破。

## 迭代约束

D01—D09 为现有设计约束，遵从仓库[CURRENT](../../CURRENT.md)与[AGENTS](../../AGENTS.md)。新能力直接在当前src/u1r构造并保持已验证能力；每个自然试验必须事先冻结实际版本、输入、状态及资源，不跨版本拼历史。下一构造是实际绑定身份与激活/消费闭合；不以指定UID/HALT/地址保护、改TTL、扩大资源或预装组织代替。9a有界，9b/10未通过，独立D待审。

## 当前源码审查

[缺陷修复与待裁决清单](../../artifacts/U1_R_UNIFIED/REPAIR_REVIEW.md) · [实际修复验收](../../artifacts/U1_R_UNIFIED/repair_result.json)。修复不改变合法态固定物理，未闭合问题明确OPEN；原始历史清单按其登记提交复核。
