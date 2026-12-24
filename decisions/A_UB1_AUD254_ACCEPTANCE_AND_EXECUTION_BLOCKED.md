# A · Q-GAP13-5 UB-1：AUD-252独立复核接受、AUD-254证明边界与执行准入阻塞

- 角色：A（科研经理）；基线 HEAD `b631e4bd88e68176d710b7cf5cc6209670a67de8`。
- 输入：用户提供的最新独立审计“UB-1可达性核验与运行前准入”（AUD-252独立复核、AUD-254、LIMITED ACCEPTANCE科学准入意见）；[UB-1源码](../bases/U1-R/src/u1r/unified_basis_v1.py)、[预注册](../artifacts/U1_R_UNIFIED/unified_basis_v1/candidate_prereg.json)、[执行器](../artifacts/U1_R_UNIFIED/unified_basis_v1/run_ub1_validation_after_admission.py)、[可达性结果](../artifacts/U1_R_UNIFIED/unified_basis_v1/aud252_reachability_result.json)。
- 结论：**接受AUD-252限定复核PASS、AUD-254证明边界及固定16次有限实验的科学准入意见；但本轮不执行，因仓库尚无独立D运行前提交的精确准入凭证，且无用户本人明确执行授权。保持UB-1精确版本不变、零机器转移、零新D/user凭证。**

## 一、裁定

| 事项 | A 裁定 |
|---|---|
| AUD-252独立复核 | 接受限定PASS。独立复核256字分类、冻结state/relations/transition语义与live/FORMING/FREE/HALT状态排除，与仓库 [audit_aud252_reachability.py](../artifacts/U1_R_UNIFIED/unified_basis_v1/audit_aud252_reachability.py)/[aud252_reachability_result.json](../artifacts/U1_R_UNIFIED/unified_basis_v1/aud252_reachability_result.json) 结论一致：在冻结原生关系与合法准备快照限定域内，组合表窗口恒为三元{0,1,2}^4，拒绝重查表异常路径不可达。 |
| AUD-254证明边界 | 接受。该可达性结论是“分类推导+合法性不变量”的限定数学排除，不是全状态空间穷举；不扩大为全部异常路径/成本或整机安全证明。源码中的 `nonternary_native_reachable = False` 是推导赋值而非实验结果；不构成16次实验阻断。 |
| 精确版本保持 | 确认源码 `6d29d53d905734f4f379a0689808b459194c6fc67f24e670eddce5088fb8d63c`、预注册 `4842dbab02a4c911b57972fd34cb324fbbd2a3a02ca3b64a5c01fb26a3c18f7e`、执行器 `9de7d4a1a49094334d6393e64f0fd4e53fe8c552a6cecf9cc054eceea6078a98` 自8c80625c至b631e4bd及本轮均未改。 |
| 固定16次科学准入 | 记录本轮独立审计的LIMITED ACCEPTANCE科学准入意见：8候选+8legacy固定预算，仅一次、不扩展、不启动自然运行；UB-1保留待实际计算，不替换基座，9b/10未通过。 |
| 实际执行状态 | **BLOCKED（治理前置条件未满足）**：独立审计文本明确“远端尚未写入正式D准入凭证”“实际执行待远端独立D凭证及用户授权”。按AUD-235治理纠正，A不得自行转录D准入凭证满足门禁；粘贴审计中的“用户执行授权可使用”是建议模板，不等于用户本人在仓库中给出的明确授权。因而未生成 `D_ADMISSION`/`USER_AUTHORIZATION` 文件、未调用执行器、零机器转移、无结果事件文件。 |

## 二、解除阻塞所需材料

1. **独立D运行前准入凭证**：由独立D身份在仓库中提交（非A转录），绑定：
   - schema `u1r-ub1-d-admission-v1`；candidate_id `U1-R-UB-1`；decision `ADMIT_UB1_VALIDATION_16`；
   - prereg_sha256 `4842dbab02a4c911b57972fd34cb324fbbd2a3a02ca3b64a5c01fb26a3c18f7e`；
   - executor_sha256 `9de7d4a1a49094334d6393e64f0fd4e53fe8c552a6cecf9cc054eceea6078a98`；
   - 40位 `d_audit_commit` 与含`UB1`/`16`的scope；由独立D来源可核验。
2. **用户本人明确执行授权**：schema `u1r-ub1-user-authorization-v1`，authorized=true，budget_calls=16，绑定同一prereg SHA与含`UB1`/`16`的scope，one-shot；须由用户明确指示形成，不由A把审计建议模板当作授权。
3. 两者齐备后，按固定16次执行器一次执行，保留全部事件与失败部分证据；不重跑、不扩预算、不重跑CB-1/T8、不建CB-2、不改冻结基座/旧入口/GRANT/旧证据。

## 三、边界

- 本轮不改源码/预注册/执行器，不启动UB-2或任何候选升级；不把AUD-252限定数学证明外推为UB-1全部性质；不把科学准入意见等同于执行凭证或实际能力增量。
- `PROJECT_MAP`保持v0.5 DRAFT，无节点/边变化；S01 IN_PROGRESS，GAP-13/U10 OPEN；阶段9b/10未通过。
