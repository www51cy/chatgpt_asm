# A · Q-GAP13-5 UH-2 连续内生实验固定新8次实际结果（PASS_UH2_CONTINUOUS_8）

- 角色：A；执行基线 HEAD `3b2a12cdfc090e6971c7234df8d060ba296eb4b8`（含独立D准入 `UH2_CONTINUOUS_D_ADMISSION.json` 与用户明确授权 `USER_AUTHORIZATION_UH2_CONTINUOUS_V1.json`）。
- 准入/授权：D最终准入 commit `c7806c9217b221c26a68770376b3dc80f951a248`（admission文件commit `1bb644f6`）；用户明确授权由用户指令“UH-2 连续实验固定新8次机器转移，”归档于commit `3b2a12cd`。
- 一次性保护：执行器在首次机器转移前以O_EXCL创建并fsync `UH2_CONTINUOUS_ONE_SHOT_CLAIM.json`（SHA256 `516f399f45f98ce143a90d505363321253b3313c73112539bcbec27b08ec2687`，state DURABLY_CLAIMED_BEFORE_FIRST_CALL，one_shot_consumed=true，no_retry_after_interruption=true）；核对源码`1802885a…`、预注册`8af5928e…`、执行器`f8b9e648…`、helper`5d1ffe4d…`一致后**恰执行一次**。
- 结果：[continuous_validation_8_result.json](../artifacts/U1_R_UNIFIED/unified_history_v2/continuous_validation_8_result.json) SHA256 `a77fab973f0756eb2f4dac41fb09b7d18a5e9d69260bf55f11c7f939148ac4e9`：`PASS_UH2_CONTINUOUS_8`，executed=true，total_calls=8，calls_attempted=8；8/8事件COMMIT、8不同after身份、全部逐字段匹配预注册。最终状态 [UH2_CONTINUOUS_EXECUTION_FINAL_STATUS.json](../artifacts/U1_R_UNIFIED/unified_history_v2/UH2_CONTINUOUS_EXECUTION_FINAL_STATUS.json)。

## 一、实际观测

- 主种子 `S_endogenous_cond_chain` 候选：
  - step1：仅C由C.P0历史差 `(2,2):1→2` 激活，普通WRITE把表窗口 `A.cell2`（索引2）从0写到2；cost 40709 / credit 12539，cleared `[[2,2]]`。
  - step2：第1拍机器写产生的历史delta `(0,11):0→2` 触发A/B（以及C）激活；A/B冲突值 `{1,2}` 经表字 `[2,1,2,0]` 索引2读取新的 `A.cell2=2`，输出组合2，写 `A.cell3 0→2`；committed3，cost40717/credit12531，cleared `[[0,11]]`。这是**机器自身第1拍普通加工形成的差异激活第2拍冲突组合**的实际事件。
  - legacy冻结对照：step1同样由C历史差写 `cell2 0→2`（cost40421/12827）；step2不将表窗口delta纳入A/B激活，仅C由目标cell2自身delta激活且写同值，无材料变化（committed1，changes[]，cost40421）。
- 单逻辑变量对照 `S_endogenous_no_table_write`（C.R0=0，rows与history同步）：
  - 候选/legacy step1仅C激活但写同值0，无材料变化；step2无有效delta，候选/legacy均0关系提交、无变化；cost候选40709×2，legacy40421×2。
- 总实际费用：候选162,844，legacy161,684，增量1,160，与预注册静态账一致；全部事件费用+剩余信用=53,248。

## 二、证据边界与结论

- 有限实测支持：固定内部最小单元格两拍构造中，**机器第1拍加工产生的表条件材料差异，可成为第2拍真实激活与组合加工的有效历史条件**；单逻辑变量对照无此效果。较前8次UH-2预置历史差进一步。
- 保留边界：两枚种子初始程序/规则/表/启动历史由实验人员构造；实验无宽字符输入（tape=ABSENT），不是“固定元规则+最小单元格+宽字符”统一基础物理验收；不证共同Φ、自然形成、机制保持/重组/递归积累、完整旧F或D04完整成本；有效读取清除不证明所有被清历史均具有严格功能性贡献。
- 固定新8次一次性预算已消耗，禁止重跑/扩预算；前8次已结项不重跑；不建UH-3/US-2/UB-2/CB-2，不改冻结U1-R/旧入口/GRANT/旧证据；独立事后D审计待；MAP保持v0.5 DRAFT无节点边变化，S01 IN_PROGRESS、GAP-13/U10 OPEN，9b/10未通过。
