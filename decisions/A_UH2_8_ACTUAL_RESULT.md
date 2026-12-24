# A · Q-GAP13-5 U1-R-UH-2 固定8次实际计算结果（PASS_UH2_VALIDATION_8）

- 角色：A；执行基线 HEAD `2a3d67a0746c5474f92cb946608ee1217c603fa4`（含历史0/8环境阻塞状态）。
- 准入/授权：独立D审计提交 `7392796fe192ede9fe1303efaab1a567b852560c`、正式D准入提交 `955f7cc240f3ebd3a1f77e09658aae84da5663c7`、用户授权提交 `b06d14bfba71b583b374704cc962fb53153440a0`，均已在远端入库并回读；绑定源码 `1802885a…`、预注册 `627e1945…`、执行器 `5d1ffe4d…`。
- 持久一次性声明：首次机器调用前写入并 `fsync` 了 [UH2_ONE_SHOT_CLAIM.json](../artifacts/U1_R_UNIFIED/unified_history_v2/UH2_ONE_SHOT_CLAIM.json)（SHA `bfa35a81…`，state `DURABLY_CLAIMED_BEFORE_FIRST_CALL`、one_shot_consumed=true、禁止异常重跑），同时fsync目录；随后执行器**恰调用一次**。未重跑，未生成新凭证。
- 结果：[validation_8_result.json](../artifacts/U1_R_UNIFIED/unified_history_v2/validation_8_result.json) SHA256 `837a4ef760865cd6a9385e01a1e8b3efc3dbbf5cfd6e586fa0457758e0e58381`：`state=PASS_UH2_VALIDATION_8`，`executed=true`，`total_calls=8`，`calls_attempted=8`，6项checks全true；实际事件8/8 COMMIT、8个不同after身份，全部事件逐字段符合预注册（offered、activation、cost分量、history、rows、组合表、latent字段）。最终状态 [UH2_EXECUTION_FINAL_STATUS.json](../artifacts/U1_R_UNIFIED/unified_history_v2/UH2_EXECUTION_FINAL_STATUS.json)，历史0/8阻塞文件保持原样。

## 一、实际观测

| 实验 | 候选实际 | 冻结unified对照实际 | 费用（候选/对照） |
|---|---|---|---|
| `S_uh2_table_history_trigger` | 仅表窗口A.cell0历史差 `(0,9):1→2` 使B/C被激活（committed2），表字`[2,1,0,0]`解`{0,1}`→2，A.cell1 `1→2`；`latent_cleared=[[0,9]]` | 同offered 2但不激活，committed0、无变化 | 40704/12544 vs 40412/12836 |
| `S_uh2_latent_retain` | 无关系提交，`latent_retained=[[0,9]]`保留历史差异 | committed0，history按X重置无保留 | 27352/25896 vs 27076/26172 |
| `S_uh2_rule_chain`（2拍） | step1两写cell0/cell3，step2内容window0新WRITE规则形成并被激活写cell6 `0→2`，committed3 | 同样形成规则并写cell6 `0→2`，committed3 | step1 40696/12552 vs 40412/12836；step2 40709/12539 vs 40421/12827 |

实际总费用：候选 `149,461`、对照 `148,321`，增量 `1,140`（与预注册静态总费用一致）。

## 二、科学解释与边界

- 本轮在固定 `unified` 同一配置下实际验证：扩大有效读取（包含材料写入目标的四格窗口）后，**只有材料表窗口条件材料的历史差异**可以原生激活冲突关系并改变后继组合结果，且对应delta被从保留历史清除。这比UB-1仅改变组合输出结果向前推进一步。
- 保留严格边界：被纳入有效读取并被清除的历史差异，不都证明已产生**功能性贡献**（AUD-360/361）；本实验说明表窗口差在该构造种子中触发实际组合与清除，不证明所有被清历史均完成有效消费，也不证明预置历史由机器内生形成（历史差在种子中由实验人员构造）。
- 潜伏保持种子仅验证保留；规则形成链是US-1能力在新候选中的保持对照。UH-2与既有unified物理的差异来自显式有效读取范围、潜伏历史保持与表组合规则的集成；仍非从最小单元推导出的共同基础组合规律Φ。
- 不证明旧F完整保持、D04完整成本（仍有拒绝/先计算成本边界）、自然形成或递归积累；候选checkpoint独立`UH2/v1`，不替换冻结基座/旧入口/GRANT/旧证据。
- 固定8次一次性预算已消耗，禁止重跑、扩预算、建US-2/US-3/UB-2/CB-2；独立事后D审计待；`PROJECT_MAP`保持v0.5 DRAFT无节点/边变化，S01 IN_PROGRESS、GAP-13/U10 OPEN，阶段9b/10未通过。
