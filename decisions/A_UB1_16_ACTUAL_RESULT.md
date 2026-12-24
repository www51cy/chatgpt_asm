# A · Q-GAP13-5 U1-R-UB-1 固定16次实际计算结果（PASS_UB1_VALIDATION_16）

- 角色：A（科研经理）；执行基线 HEAD `a98c2372dcdd166d60c5229edab22bde4982c62d`（含历史环境阻塞状态，0/16）。
- 输入：独立D审计提交 `c619d669c5799d3544a49a2588c23bc788919b09`、正式D准入凭证提交 `0040db9106e3b43bcad8c6bd17fc7c673264785b`（[D_ADMISSION_UB1_V1.json](../artifacts/U1_R_UNIFIED/unified_basis_v1/D_ADMISSION_UB1_V1.json)）、用户授权凭证提交 `b6c140b31148c755b4615cd3d27827758e878328`（[USER_AUTHORIZATION_UB1_V1.json](../artifacts/U1_R_UNIFIED/unified_basis_v1/USER_AUTHORIZATION_UB1_V1.json)）、精确候选源码 `6d29d53d…`/预注册 `4842dbab…`/执行器 `9de7d4a1…`。
- 结果：本地依赖完整后核对全部绑定哈希一致，按一次性授权执行执行器**恰一次**。结果 [validation_16_result.json](../artifacts/U1_R_UNIFIED/unified_basis_v1/validation_16_result.json) SHA256 `c1ddb0a4e77f6b2051efbbb5745e46f6e1866759280ed35042416923a30359bf`：`state=PASS_UB1_VALIDATION_16`、`executed=true`、`total_calls=16`、`calls_attempted=16`，11项checks全true，16事件全部COMMIT、16不同after身份。无重跑；最终状态见 [UB1_EXECUTION_FINAL_STATUS.json](../artifacts/U1_R_UNIFIED/unified_basis_v1/UB1_EXECUTION_FINAL_STATUS.json)，历史0/16阻塞文件保持原样。

## 一、实际结果

- `S_table_new_value`：候选表字`[2,0,0,0]`解`{0,1}`→2，A.cell1 `0→2`，cost24545/credit28703；legacy冲突`[[0,10]]`全拒，cost24537/credit28711。
- `S_table_control_slot1`：候选表字`[1,2,0,0]`解为1，A.cell1 `2→1`，24545/28703；legacy全拒24537/28711。
- `S_table_set02_index1`：窗口基址4表字`[0,1,0,0]`索引1→1，A.cell4 `0→1`，24545/28703；legacy冲突`[[0,13]]`全拒。
- `S_no_conflict_control`：候选/legacy均写A.cell1 `0→2`，cost17869/credit35379，无table lookup。
- `S_nonmaterial_conflict_control`：R0冲突`[[0,4]]`整组拒绝、committed0，cost17877/credit35371，与legacy一致。
- `S_unified_content_rule`：unified内容窗口0形成唯一WRITE关系写A.cell6 `0→2`，cost27085/credit26163，候选/legacy一致（旧能力兼容对照）。
- `S_table_update_chain`：step1候选C写表单元A.cell0 `1→2`同时解A.cell1 `{0,1}`→1（表字`[1,0,0,0]`），changes含`[0,9]:1→2`与`[0,10]:0→1`，cost31213/credit22035；step2表字变`[2,1,0,0]`，同冲突结果变2，A.cell1 `1→2`，cost31213/22035；legacy step1仅C写cell0，step2停滞A.cell1=0，cost31205/credit22043。实际事件确认普通材料表写入改变已激活冲突的后续组合结果。

## 二、证据边界

- 本轮仅固定16次有限工程实测（8候选+8 legacy），非自然谱系、原始开局或一般定理；不替换冻结基座/旧入口，不改指针/物理/GRANT/旧证据。
- 接受审计已有范围限制：不证组合表变化独立激活后继关系（AUD-249；链step2激活仍依赖A.cell1历史delta）、不证严格单变量表因果隔离（AUD-250；两表种子同时变cell0与目标cell1）、不解决顺序/重复/来源被set压缩（AUD-251）、不证完整旧F保持、完整下游材料生产、D04完整成本或递归积累。
- `S_unified_content_rule` 与legacy一致，是内容窗口兼容对照，不是UB-1新增能力；CB-1既有实测能力不自动算作UB-1继承证明。
- 独立事后D审计待办；任务固定16次已消耗结项，不重跑/不扩预算/不建UB-2或CB-2/不重跑T8。`PROJECT_MAP`保持v0.5 DRAFT无节点边变化，S01 IN_PROGRESS、GAP-13/U10 OPEN，阶段9b/10未通过。
