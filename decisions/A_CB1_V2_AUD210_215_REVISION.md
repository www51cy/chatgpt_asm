# A · Q-GAP13-5 CB-1 v2 材料域限定、语义分账与 AUD-210—215 修订

- 角色：A（科研经理）；基线 HEAD：`46cec1a3d139ddab29038bf5302d337393544bd5`。
- 输入：最新独立审计 HOLD（接受源码构造资产，暂不批准执行；AUD-210—215 阻断/边界）；[CB-1 v2 源码](../bases/U1-R/src/u1r/base_composition_v1.py)、[预注册 v2](../artifacts/U1_R_UNIFIED/base_composition_v1/candidate_prereg.json)、[结果](../artifacts/U1_R_UNIFIED/base_composition_v1/RESULT.md)。
- 结论：**接受 HOLD，不申请/执行 CB-1 机器转移；在当前同一候选源码中完成最小必要修订，不新增CB-2、不改冻结U1-R/入口。** 本轮零转移、零自然运行；仍需独立D重新审查。

## 一、AUD-210—215 修订处置

| 编号 | 处置 |
|---|---|
| AUD-210 | 接受数学边界。`C(V)` distinct 值集合上交换、幂等但**不结合**（(1⋆1)⋆2=0 vs 1⋆(1⋆2)=1）；仅同快照一步集合函数，不宣称任意分组/递归重组/信息无损。 |
| AUD-211 | 接受互补判据修正。原 `C({0,2})=2` 仅作为冲突处理改变测试，不作互补证明；新增 `C({1,2})=0` 种子及 onlyA/onlyB 负控：both→0（base cell0 2→0, necessary两值均True），onlyA→1，onlyB→2；任一单臂均不得0；仍须验证下游加工而非仅数值。 |
| AUD-212 | 接受并修复阻断。组合域严格限定 `M..BORN-1` 92个三态材料字段；控制/指针/寄存器/状态/所有权/时间字段保持冻结冲突拒绝，任何写入冲突非材料字段的关系整条被拒；新增非材料冲突种子（READ R0=2 vs LOAD R0=0 冲突[[0,4]]，两关系均拒、无组合、与legacy一致）。 |
| AUD-213 | 接受并修复语义。事件移除含混`accepted`语义，新增`participating`、原始writes、`composed_conflicts_attempted/committed`、`committed_writes`、`raw_write_realization`、`necessary_contributors`；Q_REJECT attempted保留/committed清空，区分参与、原始提议、实际提交与必要贡献。 |
| AUD-214 | 接受并细化成本/观察。`composition_cost=sum(4+2*|V|)`/材料冲突字段；事件显式分`requested_cost/charged_cost/compare_cost_charged/composition_cost_requested/charged/uncharged_requested_cost`；CREDIT_REJECT只扣base+fixed且不扣compare/compose；合成attempted与committed分栏。仍标抽象包络、非D04完整成本证明。 |
| AUD-215 | 接受。预注册扩为6枚合法种子与静态预期（{0,2}冲突、无冲突、{1,2}互补both/onlyA/onlyB、非材料冲突负控）；旧F保持/下游消费/预算执行器仍未验收，不宣称通过。 |

## 二、当前候选身份与边界

- 候选 `U1-R-CB-1` v2 源码 SHA `503220041493ab00390e8d87dbc369cb51f3b17a4d0874bcc5106d978d1253ba`；检查点 `U1-R-G1-CB1/v2`；六种子零转移构造/checkpoint roundtrip通过；候选/旧/自然转移0。
- 保留 3槽×102/92格/物理/derive/reads∩delta/H'=X/GRANT/观察不变；无新字段、格、opcode、目标D/K、模板；CB1仅基组合律源码候选，不替换当前 U1-R。
- 未证明：旧F保持、完整成本、跨后继复用/重组/递归、自然；不得因源码修订宣称能力增量。

## 三、下一步

- 停止继续扩展CB-1预注册版本与局部修补；独立D复核v2源码/材料域/语义/成本/互补负控与旧F测试计划；若准入，另行固定执行器、预算、完整旧F域对照和用户明确授权后再实机执行。
- 下一科学综合继续以最小单元基础组合结构为核心（BR-W/45→92历史/§159/178/180/R5B/MC–UC/CLR1/T5/T8），不从单一局部缺陷派生专用机制；地图v0.5仅同步CB-1构造身份与边界，无节点/边变化，GAP-13 OPEN。
