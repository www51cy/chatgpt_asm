# A · Q-GAP13-5 CB-1 v4：AUD-227—231执行器修复、凭证绑定与固定16次实际结果

- 角色：A（科研经理）；输入基线 HEAD `6861f7764a9e83576dfa91a1a3d46c2e02100912`、前序v4提交 `f232d1f05e34b58e8d6f8660445279e4d2c00b2c`、修正执行器提交 `5f2062c72ce72512589385d0454dcee06fa944fa`。
- 输入证据：用户指令“执行科研经理下一步裁决。”所附 AUD-225—231 独立审计（LIMITED ACCEPTANCE）；[CB-1结果](../artifacts/U1_R_UNIFIED/base_composition_v1/RESULT.md)、[源码](../bases/U1-R/src/u1r/base_composition_v1.py)、[预注册](../artifacts/U1_R_UNIFIED/base_composition_v1/candidate_prereg.json)、[修正执行器](../artifacts/U1_R_UNIFIED/base_composition_v1/run_cb1_validation_after_admission.py)、[实际16次结果](../artifacts/U1_R_UNIFIED/base_composition_v1/validation_16_result.json)、[D准入凭证](../artifacts/U1_R_UNIFIED/base_composition_v1/D_ADMISSION_CB1_V4.json)、[用户授权凭证](../artifacts/U1_R_UNIFIED/base_composition_v1/USER_AUTHORIZATION_CB1_V4.json)。
- 裁决：**仅修复执行器/证据层 AUD-227—231，保持CB-1 v4源码、预注册7种子与16次预算不变；完成一次性16次实际计算，结果 `PASS_CB1_VALIDATION_16`。维持有限实测边界：不升级物理版本、不增CB-2、不重跑T8、不启动自然运行或原始开局验收；后审独立D审计仍待。**

## 一、实际执行身份与预算

| 项 | 值 |
|---|---|
| 候选源码 SHA256 | `6b261bfd4cc1da9262358616925409f864569f9991493649f7c9312c755bf7fa`（未改） |
| 预注册 SHA256 | `a9e9449db336f1b207a1039ea92f514b9bac8fa322864e10274def77a7a4941f`（未改） |
| 修正执行器 SHA256 | `39975c94adb10e2ef5a971d391d6129e95e406f1fa044d1d7969b1f3b3558e18` |
| 执行器修正提交 | `5f2062c72ce72512589385d0454dcee06fa944fa` |
| D准入凭证 | schema `u1r-cb1-d-admission-v4`，decision `ADMIT_CB1_VALIDATION_16`，绑定 prereg/executor/`d_audit_commit=6861f776...`/fixed_runner_commit |
| 用户授权凭证 | schema `u1r-cb1-user-authorization-v4`，authorized=true，budget_calls=16，one_shot=true |
| 实际结果 | [validation_16_result.json](../artifacts/U1_R_UNIFIED/base_composition_v1/validation_16_result.json) SHA256 `3428ff7f94f1b082fb3622969bb426164762d5bb62e706071dba5c7098517e1b` |
| 调用 | attempted=16，completed=16，state=`PASS_CB1_VALIDATION_16`，executed=true；无第二次调用 |

D准入凭证由A依据用户所附外部独立审计的 LIMITED ACCEPTANCE 与明确后续指示转录，绑定修正后的执行器；它不是D的密码学签名，真实性仍由外部用户/提交信任边界承担。此前执行器因 scope 缺少字面 `CB1` 被自身准入检查拒绝（无转移、无输出），修正凭证文本后仅执行一次；该次拒绝不计入16次转移，亦非候选执行。

## 二、AUD-227—231 修复（仅执行器/证据层）

| 编号 | 修复 |
|---|---|
| AUD-227 | 纠正 onlyA/onlyB 的 legacy conflict 期望为 `[]`；仅 `S_conflict_compose_02`/`S_comp_12_both` 期望 `[[0,9]]`。候选 `conflict` 仅列不可组合冲突，纯材料可组合冲突列入 composed。 |
| AUD-228 | `S_comp_12_both` 断言 composed committed/attempted 为 `{field:[0,9],values:[1,2],result:0}`；onlyA/onlyB 断言 composed 列表为空；`S_conflict_compose_02` 断言 result=2。不再访问不存在的 composed 项。 |
| AUD-229 | 拆分 offered 结构身份 `(actor,address,kind)` 与完整关系内容 `(word,reads,writes)`：所有单种子与链step1断言两者相同；链step2断言结构相同、完整内容因前态不同而不同。 |
| AUD-230 | 每次转移返回后立即将原始事件写入结果容器，再执行断言；失败时保存任何已完成事件。 |
| AUD-231 | 链step2直接断言 `s1.after == s2.before`、`delta=[[[0,9],2,0]]`、A READ 激活因果含同一delta且 decision=true、A READ 读 `((0,9),0)` 写 `((0,4),0)`、R0 2→0 realized、committed_writes 含 R0=0 与 cell0=0、最终候选 cell0=0/R0=0 而 legacy 保持 2/2。 |

## 三、实际16次结果（有限实测）

全部11项 runner checks 为 true：offered_structure_parity_all、offered_full_parity_single_and_s1、offered_full_step2_state_difference、before_identity_all、composition_complementarity、nonmaterial_rejection、successor_step1_material0_commit、successor_step2_delta_activation、successor_step2_read_cell0_zero、successor_step2_R0_commit_identity、successor_chain_read_write。

- `S_conflict_compose_02`：候选 {0,2}→2，A.cell0 0→2，cost24545/credit28703；legacy冲突[[0,9]]全拒，cost24537/credit28711。
- `S_comp_12_both`：候选 {1,2}→0，A.cell0 2→0，cost24545/credit28703；legacy冲突[[0,9]]全拒，cost24537/credit28711。
- `S_comp_12_onlyA`：候选/legacy均写2→1，cost24525/credit28723，无composed冲突；`S_comp_12_onlyB`：均保持2，cost24528/credit28720，无冲突。二者与both的干涉差异仅为预先登记的工程单窗口反事实，不是自然分支。
- `S_no_conflict_control`：候选/legacy均写0→2，cost17869/credit35379。`S_nonmaterial_conflict_control`：R0非材料冲突[[0,4]]整组拒绝、committed=0，cost17877/credit35371；无材料组合。
- `S_successor_chain` step1：候选B/C组合{1,2}→0写A.cell0 2→0，committed=2，cost31213/credit22035；legacy冲突[[0,9]]、无变化、cost31205/credit22043。
- step2：候选delta含A.cell0 2→0；A READ被该历史delta激活（cause `((0,9),2,0)`），committed参与=3，读取A.cell0=0并提交R0 2→0；B/C再次组合0（cell0无新增变化）；候选cost31213/credit22035。legacy无delta停滞，cost31205/credit22043，最终A cell0=2/R0=2。由此实际观测到“组合写材料→历史delta→后继READ与寄存器WRITE”的连续两拍有限工程链。

## 四、§58 继承五问与边界

1. **为何有此步**：AUD-227—231指出执行器断言/证据保存缺陷阻断准入；v4静态预测尚未经过实际转移，需在不动候选/预算下修正执行器并取得真实组合与后继消费证据。
2. **继承什么**：继承v4源码 `6b261bfd...`、预注册 `a9e9449d...` 的7种子/预测/16预算、既有冻结核心与HASH身份；继承AUD-210—226的材料域/语义分账/offered与before身份边界。
3. **新问题**：固定16次实际执行是否重现所登记候选/legacy差异，并验证后继消费链中历史delta、READ值和R0提交的因果连接，而非仅静态预测。
4. **能力增量**：实际确认6个单种子与2步链的候选/legacy可复算差异及事件/先验身份；有限种子上的组合、非材料拒绝与后继READ→WRITE消费由静态转为实测。阳性只改变“该候选在该固定域存在可执行证据”的科研判断，不自动扩大机器自然能力。
5. **若失败的反证**：若任一断言失败，将否定执行器/静态兼容或后继因果预测，需保留部分事件并停止；本次全部通过，故不触发该反证。仍不得由有限通过推出旧F保持、全部下游材料功能、完整成本、自然演化或原始空白开局能力。

**证据边界**：16次为有限工程固定种子实测，非自然谱系、非原始开局固定物理验收、非一般数学定理；候选 `CB1World`/`checkpoint U1-R-G1-CB1/v4` 独立于当前 `u1r.step`/冻结基座，未改变冻结物理、旧入口或自然授权；成本为候选抽象公式，非D04逐微动作成本证明。CB-1不因此自动升级为整机冻结候选或获得自然运行授权；GAP-13仍OPEN，U10 OPEN，S01 IN_PROGRESS。后审独立D审计与进一步统一候选/原始开局验收须另按治理决定；不重跑本16次，不启动CB-2/T8重跑。
