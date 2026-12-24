# U1-R-UH-2 · 固定unified有效条件读取与潜伏历史候选（零转移）

- 源码：`bases/U1-R/src/u1r/unified_history_v2.py` SHA256 `1802885ae7852492173330d3d039b6ac8072274417b3a0c2356510bd50d5f9e3`；checkpoint `U1-R-G1-UH2/v1`，入口 `step_uh2`；要求固定 `profile='unified'`；旧 `u1r.step`/冻结核心未改。
- 与UH1关键差别：固定所有实验为unified；关系**有效读取**=`r.reads ∪ {actor E} ∪ 每个材料写入目标的对齐四格窗口单元`；激活/compare成本/潜伏历史清除均使用有效读取，故表条件材料的历史变化可原生触发相关关系并消费该历史差异；无历史栈/四项截断，保持冻结单步历史基线；无宿主F；rule=content沿用冻结derive/unified材料窗。
- 预注册：`candidate_prereg.json` SHA256 `627e1945f7d5de29b082bab41321c261ee56055621f51a7c419ada015266608e`；固定8次=3种子（table_history_trigger1+rule_chain2+latent_retain1）×候选/冻结unified对照2臂。
- 零转移纯预检（未调用step_uh2）：
  - `S_uh2_table_history_trigger`：仅表窗口A.cell0历史差(0,9):1→2；候选有效读取触发B/C冲突，表字`[2,1,0,0]`解`{0,1}→2`，A.cell1 `1→2`，cleared`[[0,9]]`，cost40704/credit12544；冻结unified legacy不触发（committed0无变化，cost40412/12836）。
  - `S_uh2_latent_retain`：无关系提交，历史差保留`latent_retained=[[0,9]]`，候选cost27352/credit25896；legacy H'=X清空history差异，cost27076/26172。
  - `S_uh2_rule_chain`：候选/legacy均step1两写造新window0规则，step2三关系写cell6 `0→2`；候选因有效读取成本40696/12552→40709/12539，legacy40412/12836→40421/12827。
- 边界：固定四格/92格/control/抽象成本仍候选实现；unified表条件读取依赖仅针对当前材料写入目标窗口，不声称所有条件依赖通用；未建门控执行器、未生成D/user凭证、零执行；下一步须独立D审查并决定补执行器/准入；不建US2/US3/UB2/CB2、不改冻结/旧入口/GRANT/旧证据。

## 5. 门控执行器与实验解释限定（AUD-357—364）

- 已交付 `run_uh2_validation_after_admission.py`，SHA256 `5d1ffe4dd76c40730e11492d767f3524697fb34425b44e6a0294cec76a53e84a`；绑定源码`1802885a…`、预注册`627e1945…`与自身SHA；固定8次、D schema `u1r-uh2-d-admission-v1`/decision `ADMIT_UH2_VALIDATION_8`、用户 schema `u1r-uh2-user-authorization-v1`/budget8；usage refusal exit1已测，未生成凭证、未执行。
- 解释限定：这组实验检验“扩大有效激活读取范围（含材料表窗口）的候选物理 + 潜伏历史”在固定unified下的行为；AUD360/361说明有效读取不等于所有被读取/激活历史都产生功能性贡献，故不将其表述为已证严格功能性历史消费。规则链是保持US-1能力的对照，潜伏保持只验证保留；总费用静态149,461 vs148,321（+1,140）一致但非D04。
- 须独立D绑定新runner `5d1ffe4d…` 后准入及用户授权，才执行固定8次一次；A不自转D凭证。

## 6. 固定8次实际计算结果（PASS_UH2_VALIDATION_8）

- 首次调用前写入并fsync一次性消耗声明 [UH2_ONE_SHOT_CLAIM.json](UH2_ONE_SHOT_CLAIM.json)（SHA `bfa35a81…`），独立D准入（`955f7cc`）与用户授权（`b06d14b`）绑定源码`1802885a`/预注册`627e1945`/runner`5d1ffe4d`一致后，执行器**恰运行一次**：结果 [validation_8_result.json](validation_8_result.json) SHA256 `837a4ef760865cd6a9385e01a1e8b3efc3dbbf5cfd6e586fa0457758e0e58381`，`PASS_UH2_VALIDATION_8`、8/8 COMMIT、8 distinct after、6 checks全true。最终状态 [UH2_EXECUTION_FINAL_STATUS.json](UH2_EXECUTION_FINAL_STATUS.json)，历史0/8阻塞文件保留。
- 实测：`table_history_trigger`仅表窗口(0,9):1→2触发B/C两WRITE，表字[2,1,0,0]解{0,1}→2写A.cell1 1→2并cleared[[0,9]]（cost40704/12544）；冻结unified legacy不激活无变化（40412/12836）。`latent_retain`候选保留[[0,9]]（27352/25896）、legacy无保留（27076/26172）。`rule_chain`两臂均形成新规则并写cell6 0→2，候选40696/12552→40709/12539、legacy40412/12836→40421/12827。实际总成本候选149,461/对照148,321（+1,140）与预测一致。
- 边界：证明固定构造种子下表条件历史差可触发组合并清除，不证明所有清除历史均产生严格功能性贡献（AUD360/361），历史差仍为种子预置非内生；非共同基础Φ、旧F/递归/自然/D04未证。one-shot已消耗、不重跑，详见[A裁决](../../../decisions/A_UH2_8_ACTUAL_RESULT.md)。

## 7. 连续新8次实际计算结果（PASS_UH2_CONTINUOUS_8）

- 独立D准入 `UH2_CONTINUOUS_D_ADMISSION.json`（commit `c7806c92`/文件commit`1bb644f6`）与用户明确授权 `USER_AUTHORIZATION_UH2_CONTINUOUS_V1.json`（commit`3b2a12cd`）入库；执行器首调前自建并fsync `UH2_CONTINUOUS_ONE_SHOT_CLAIM.json` SHA `516f399f…`（one_shot_consumed=true，no_retry=true），核对源码`1802885a`/预注册`8af5928e`/执行器`f8b9e648`/helper`5d1ffe4d`后恰执行一次。
- 结果 [continuous_validation_8_result.json](continuous_validation_8_result.json) SHA256 `a77fab973f0756eb2f4dac41fb09b7d18a5e9d69260bf55f11c7f939148ac4e9`：PASS_UH2_CONTINUOUS_8，8/8事件COMMIT、8 distinct after、全部与预注册一致；最终状态 [UH2_CONTINUOUS_EXECUTION_FINAL_STATUS.json](UH2_CONTINUOUS_EXECUTION_FINAL_STATUS.json)。实际总费用候选162,844/对照161,684（+1,160）。
- 实际主链：step1 C由C.P0历史差(2,2):1→2激活，普通WRITE写表窗A.cell2 0→2（cost40709/12539,cleared[[2,2]]）；step2机器产生的cell2历史差(0,11):0→2激活A/B冲突{1,2}，表字[2,1,2,0]索引2→2写A.cell3 0→2（committed3,cost40717/12531,cleared[[0,11]]）。legacy step2无A/B激活、cell3不变。单逻辑变量C.R0=0对照两拍无变化。
- 边界：固定内部最小单元格局部内生因果实测；无宽字符参与，不证共同Φ/自然/递归/全旧F/D04；新8次已消耗禁重跑。详见[A裁决](../../../decisions/A_UH2_CONTINUOUS_8_ACTUAL_RESULT.md)。

## 8. 宽字符新6次实际计算结果（PASS_UH2_WIDECHAR_6）

- 独立D准入 `UH2_WIDECHAR_D_ADMISSION.json`（audit bb7fdb1b, admission ed9aaaed）与用户授权 `USER_AUTHORIZATION_UH2_WIDECHAR_V1.json`（8d9946da）；runner首调前自建fsync claim SHA1497873d…后恰运行一次。
- 结果 [widechar_validation_6_result.json](widechar_validation_6_result.json) SHA c60295eb9dca0259b551db91afb7aca5d3cd33e71159835cd3f0f0092956c831：PASS_UH2_WIDECHAR_6，6/6事件COMMIT、6 distinct、逐字段匹配预注册；最终状态 [UH2_WIDECHAR_EXECUTION_FINAL_STATUS.json](UH2_WIDECHAR_EXECUTION_FINAL_STATUS.json)。
- 实际：ABSENT两臂offered0无变化（cand27352/credit25896, leg27076/26172）；'A'两臂三关系ALLOC/LOAD/LOAD、accepted3并改R0/CHILD/slot字段（cand29529/23719, leg29251/23997）；'明'两臂两关系ALLOC/WRITE、accepted2并改CHILD/cell1 1→2/slot字段（cand29523/23725, leg29243/24005）。总费用86404/85570(+834)。
- 边界：固定内部配置宽字符内容改变关系组织与加工的实际实测；ABSENT vs非ABSENT非单变量；不证新关系处理能力/下游消费/共同Φ/自然/9b10；新6次与旧预算均禁重跑。详见[A裁决](../../../decisions/A_UH2_WIDECHAR_6_ACTUAL_RESULT.md)。
