# A · Q-GAP13-5 U1-R-US-1 固定14次实际计算结果（PASS_US1_VALIDATION_14）

- 角色：A（科研经理）；执行基线 HEAD `f22140b9d17cfbae379e01e56096d247aaf1962e`（含历史环境阻塞0/14）。
- 输入：独立D审计 `0e6012c48fdf970ed67192cd1027f5bb5fb071ed`、准入凭证提交 `a5c6501e6a408c68272b8d2407e3615edb16c66e`（[D_ADMISSION_US1_V1.json](../artifacts/U1_R_UNIFIED/unified_substrate_v1/D_ADMISSION_US1_V1.json)）、用户授权提交 `4f595e4f7439b558d121110543204fd1bc76f50a`（[USER_AUTHORIZATION_US1_V1.json](../artifacts/U1_R_UNIFIED/unified_substrate_v1/USER_AUTHORIZATION_US1_V1.json)）、精确源码`01d88beb…`/预注册`050314e4…`/执行器`f517abab…`。
- 结果：本地完整依赖恢复并核对全部绑定哈希后，按一次性授权执行执行器**恰一次**。结果 [validation_14_result.json](../artifacts/U1_R_UNIFIED/unified_substrate_v1/validation_14_result.json) SHA256 `cec11080eb1fb34018c5c7f411a934ccafefe26e0e7927e4c80e51ab15775d94`：`state=PASS_US1_VALIDATION_14`、`executed=true`、`total_calls=14`、`calls_attempted=14`，10项checks全true，实际事件14/14 COMMIT且14 distinct after。无重跑；最终状态 [US1_EXECUTION_FINAL_STATUS.json](../artifacts/U1_R_UNIFIED/unified_substrate_v1/US1_EXECUTION_FINAL_STATUS.json)，历史0/14阻塞状态保持原样。

## 一、实际结果

- `S_recombine_both` 候选（unified）：
  - step1 B/C两个关系实际`kind=WRITE`，写A.cell0 `2→0`、A.cell3 `0→1`，accepted2，cost40412/credit12836；
  - step2 A内容window0由`[2,2,0,0]`形成WRITE规则`[0,2,0,1]`，实际offered3（A addr0、B/C addr48，均WRITE）、accepted3；A新规则原生read_keys含`(0,1),(0,2),(0,4),(0,9..12),(0,15)`，trigger_causes为`(0,9):2→0`与`(0,12):0→1`，output_writes `(0,15)=2`，实际写A.cell6 `0→2`，cost40421/credit12827。
  - legacy compat step1同两变化（accepted2，cost31196/credit22052）；step2不扫描内容规则，offered/accepted仅2个WRITE关系，无材料变化，A.cell6保持0。
- `S_recombine_onlyB` / `S_recombine_onlyC`：候选与legacy两臂step1分别仅写cell0或cell3；step2均无新有效规则、无cell6变化；cost维护40400/12848（candidate）与31184/22064（legacy）。
- `S_no_conflict_control`：候选与legacy均写A.cell2 `0→2`；候选cost27085/credit26163，legacy cost17869/credit35379；offered full一致。
- 所有14事件逐字段与预注册静态预测一致，包括关系kind均WRITE、offered/accepted、conflict、relation_changes、activation、成本分量、credit、rows_out、history_next及candidate依赖视图。

## 二、证据边界

- 实际验证的是**既有冻结unified物理的联合规则形成/重组能力**及compat对照：两个普通材料写入共同使原本不支持的word形成新有效WRITE关系，单贡献负控不能，形成规则下一拍真实读取、激活并写cell6。不是新基础组合物理；US-1与冻结unified投影等价。
- 不继承或证明CLR-1/CB-1/UB-1已证能力；不证旧F完整域、D04完整成本、长期保持/重组、递归积累、原始开局或自然谱系；负控种子非严格单变量隔离边界保持；unified全窗扫描额外成本（+9216/拍）明示。
- `S_recombine_both`为工程构造种子；完成US-1验证支线任务，不重跑/不扩预算/不建US-2/US-3/UB-2/CB-2、不重跑UB-1/T8、不改冻结基座/旧入口/GRANT/旧证据。独立事后D审计待；之后将联合规则形成证据用于基础组合结构综合，而不是继续开发US外围候选。
- `PROJECT_MAP`保持v0.5 DRAFT无节点/边变化，S01 IN_PROGRESS、GAP-13/U10 OPEN，阶段9b/10未通过。
