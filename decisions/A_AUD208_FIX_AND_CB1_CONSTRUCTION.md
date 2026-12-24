# A · AUD-208 摘要修复、AUD-209 基础组合实际构造（U1-R-CB-1）

- 角色：A（科研经理）；基线 HEAD：`ba2894922f57234cba80fba7ac1433c580205629`。
- 输入：最新独立审计 LIMITED ACCEPTANCE（T8 结项保持；AUD-208 状态优先摘要引用不一致；AUD-209 需从全部历史资产交付实际基础构造增量）；[T8状态优先](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/T8_STATUS_SUPERSESSION.json)。
- 结论：最小修复 AUD-208；按 AUD-209 新增同 U1-R 谱系版本化基础组合候选源码 `U1-R-CB-1` 与零转移预注册；**未执行任何候选/旧/自然转移**，不替换当前入口，不声称能力/旧F保持。

## 一、AUD-208 修复

- `T8_STATUS_SUPERSESSION.json` 原引用最终状态哈希 `a09f2780…`（加supersedes字段前），与当前最终状态文件 `a6c4c6fb…` 不一致；已重算当前文件 SHA 并更新 `final_authoritative_status`、`superseded_historical_status`、`result` 三项引用，随后更新 SHA256SUMS。T8结果/最终状态/历史阻塞文件字节均未改，未重跑机器。

## 二、AUD-209：实际基础组合构造 U1-R-CB-1

**规律（同U1-R谱系，只改变同目标异值关系组合）**
- 保留：3槽×102字段、92格、原物理/ROM、derive、reads∩delta激活、H'=X历史更新、GRANT/抽象资源、观察投影、完整状态行 schema；CLR-1潜伏历史律不纳入该候选（隔离基础组合律单一变量）。
- 修改：对同快照同目标字段的 distinct 写值集合 V：
  - |V|=1 保留该值（幂等，与旧律一致）；
  - |V|>1 写入 `sum(V) mod 3 ∈ Z3`（不再整组拒绝冲突写入者的所有写）；
  - 事件逐项记录 `composed_conflicts`（field/values/result）；每合成字段抽象成本 `+4`，计入成本/信用。
- 无新字段/格/opcode/目标D/K/模板；候选类型 `CB1World` + 独立检查点 `U1-R-G1-CB1/v1`，旧入口不替换。
- 来源约束：从 BR-W/MC/SC/CF/UC 的“组合结果进入材料并被后继消费”、§159/178/180 传递/联合/再消费、R5B功能贡献/保持、CLR1/T5生命周期阴性、T8 formation混淆边界抽取：不再针对生命周期专门加传递机制，而改变多关系写入的通用组合律，组合值留在既有材料格可被后续规则读取。

**实际构造产物**
- 源码 `bases/U1-R/src/u1r/base_composition_v1.py`，SHA256 `3b71bbc6adedd4a167bb707a475e3b24ffeafd78e9de6032064f2c997d5b75fd`。
- 构造/预注册目录 `artifacts/U1_R_UNIFIED/base_composition_v1/`：`construct_candidate.py`、`candidate_prereg.json`、`RESULT.md`、`SHA256SUMS`。
- 零转移构造验证两合法CB1World种子+checkpoint roundtrip；种子：
  - `S_conflict_compose`：A/B对A.cell0写0/2，history delta=1；静态预测候选合成2、accepted两个WRITE、base 0→2、cost24541/credit28707；legacy冲突全拒、A.cell0保持0、cost24537/credit28711。
  - `S_no_conflict_control`：单写2；候选/legacy均写0→2、cost17869/credit35379、composed为空。
- 候选/legacy/自然转移均为0；未宣称旧F保持、能力增量、D验收或自然；需独立D审查与固定有限种子执行预注册/用户授权。

## 三、边界与下一步

- AUD-208 已最小修复；T8保持一次性结项禁重跑，20逐项/573汇总边界不变。
- CB-1 是实际源码构造增量，不是新一轮文档方向描述；下一步由独立D审查其组合律/身份/成本/旧F测试计划，若准入则另行固定种子/预算/对照并获用户授权执行；不得因存在源码或静态预测宣称机器能力形成。
- 冻结 U1/L567/I08、公开入口、GRANT、旧证据不变；地图保持 v0.5 DRAFT/S01/GAP-13 OPEN（文档将在研究提交后同步引用CB1）。
