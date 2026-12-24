# A · Q-GAP13-5 UB-1 审计处置（AUD-249—253）：范围边界与AUD-252零转移可达性核验

- 角色：A（科研经理）；基线 HEAD `8c80625c3abfd75bffe57fcaa7cfac80f518e80f`。
- 输入：用户提供的最新独立审计“U1-R-UB-1基础组合候选构造与执行准入”（AUD-249—253，LIMITED ACCEPTANCE）；[UB-1源码](../bases/U1-R/src/u1r/unified_basis_v1.py)、[预注册](../artifacts/U1_R_UNIFIED/unified_basis_v1/candidate_prereg.json)、[执行器](../artifacts/U1_R_UNIFIED/unified_basis_v1/run_ub1_validation_after_admission.py)、[AUD-252核验脚本](../artifacts/U1_R_UNIFIED/unified_basis_v1/audit_aud252_reachability.py)、[核验结果](../artifacts/U1_R_UNIFIED/unified_basis_v1/aud252_reachability_result.json)。
- 结论：**接受LIMITED ACCEPTANCE，不启动UB-1版本升级循环；保留精确源码/预注册/执行器身份不变；明确固定16次实验的声明边界；完成AUD-252零转移可达性核验；仍无独立D事前准入与用户授权，不执行任何转移。**

## 一、逐条处置

| 编号 | A 裁决与处置 |
|---|---|
| AUD-249 | **接受为明确边界**：UB-1激活仍用冻结 `reads∩delta`，组合表读取在激活之后，不在关系原生依赖中。`S_table_update_chain` step2激活同时依赖step1改变的目标材料 `A.cell1`（A/B原生读键），不是仅表变化独立触发。固定16次实验不得宣称已证“组合表变化可独立激活后继加工”；该命题仍OPEN。 |
| AUD-250 | **接受范围限定**：`S_table_new_value` 与 `S_table_control_slot1` 初始窗口同时不同cell0与目标cell1（表槽与目标旧值），不是严格单变量因果隔离。它们只能作为不同材料条件下取值响应验证；A不将其称为单字段表独立因果证明。 |
| AUD-251 | **接受历史压缩边界**：仍使用 `values=defaultdict(set)`，`(0,1)/(1,0)/(0,0,1)` 均压缩为 `{0,1}`，重复、顺序、关系来源不进入该表槽选择。原始事件/账本保留raw relations，但未成为后继机器原生可加工历史；该问题未解决，不宣称递归/多来源累积。 |
| AUD-252 | **接受并完成零转移核验**：新增 `audit_aud252_reachability.py`，结果 `STATUS=AUD252_NATIVE_LEGAL_PATH_UNREACHABLE`。在冻结合法状态/原生derive域内，任何可组合的三元材料冲突目标必为live槽（S=2/3），其对齐窗口全为0/1/2，因此拒绝筛选后重查表结果仍恒三元，`_compose_ub1`非三元异常路径在本域不可达。边界：这不是机器执行，也不覆盖人工注入非原生状态/未来接口改动；保留防御分支为开放条件性风险。未修改候选源码以避免版本漂移。 |
| AUD-253 | **接受治理边界**：执行器只校验40hex commit与JSON字段，不验证独立D审计实际内容/来源；仍必须由独立D在运行前提交绑定精确版本的准入，再经用户明确授权。本轮D未签发准入，用户执行授权未取得，因此不执行。 |

## 二、AUD-252 零转移核验摘要

- 全部256个4-trit窗口字分类：175个含HOLE不产生关系；三元81字按op划分（WRITE_SELF 4、WRITE_CHILD 5、ALLOC 9、HALT 9、READ/LOAD/NEXT/SEAL各9、unsupported 18）。
- 合法live行92个材料格逐格置HOLE全部非法（0/92合法）；对7个预注册种子只读 `prepare` 后X均legal且live行无HOLE。
- 三元材料写者仅WRITE_SELF（目标自身live S=2）与WRITE_CHILD（目标live S=2/3或pending S=1且精确PARENT归属同一actor；同actor快照R0同值，异actor不能匹配pending PARENT）；ALLOC只写free S0且材料全HOLE=3，HALT只写self live材料全HOLE=3；非三元冲突在任何表组合前整条拒绝。
- 全部81个live三元表字×4索引结果均∈{0,1,2}，故拒绝缩减集合后重查表仍为三元。
- 核验零转移，不改源码/预注册/执行器；结果与边界已归档。

## 三、固定16次实验声明范围（写入结果说明与后续裁决）

**允许声明**：仅固定种子上的材料定义窗口组合取值、非材料拒绝/单写兼容、unified内容窗口形成冻结关系，以及“已激活冲突关系的后续组合结果可受普通材料表写入影响”的有限链路。

**不允许声明**：组合表变化独立激活后继关系（AUD-249）、严格单变量表因果隔离（AUD-250）、顺序/重复/来源历史进入组合选择（AUD-251）、旧F完整保持、完整下游生产、D04成本、自然形成、递归积累或统一基础组合律。CB-1的既有实测能力不自动算作UB-1已继承能力。

## 四、下一步

1. 保持UB-1精确版本：源码 `6d29d53d905734f4f379a0689808b459194c6fc67f24e670eddce5088fb8d63c`、预注册 `4842dbab02a4c911b57972fd34cb324fbbd2a3a02ca3b64a5c01fb26a3c18f7e`、执行器 `9de7d4a1a49094334d6393e64f0fd4e53fe8c552a6cecf9cc054eceea6078a98`。
2. 由独立D对该精确版本作运行前准入；A不自转D凭证。准入后由用户明确授权，才执行固定16次一次。
3. 不因本轮发现启动UB-2/分项升级或重跑CB-1/T8；不修改冻结U1-R/旧入口/GRANT/旧证据；MAP保持DRAFT无节点边变化，S01 IN_PROGRESS、GAP-13/U10 OPEN，阶段9b/10未通过。
