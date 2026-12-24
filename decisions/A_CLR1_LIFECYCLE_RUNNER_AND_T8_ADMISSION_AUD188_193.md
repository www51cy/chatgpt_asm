# A · Q-GAP13-5 CLR-1 生命周期精确执行器与 T8 准入收口（AUD-188—193）

- 角色：A（科研经理）；基线 HEAD：`852507290043e81077f43e11bc84ea39008dd5fa`。
- 输入：最新独立审计 LIMITED ACCEPTANCE（SCI-AUD-187寿命边界、T8修订限定接受；允许进入最小必要准入收口但不授权实际运行）；[生命周期预注册 v2](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/successor_lifecycle_prereg.json)、[T8执行器](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/t8_old_f_runner.py)。
- 边界：**零机器/自然转移**；仅补齐精确执行定义/ runner 与准入字段；未签发 D 准入或用户授权，未运行生命周期2次或T8 25,880次；机器源码/冻结核心/PROJECT_MAP 不变。

## 一、AUD-188—193 处置

| 编号 | 处置 |
|---|---|
| AUD-188 | 接受并补齐。生命周期预注册升级 v2：legacy 对照明确为 `candidate_checkpoint.inner` 的完整 `HistoryWorld` 类型投影，保留全部 base/history rows、profile、tick、tape、cursor、credit；明确是相同完整状态下的不同物理规律对照，不是 legacy U1-R 自身自然连续演化。 |
| 同上 | 交付精确执行器 `run_successor_lifecycle_after_admission.py`：硬绑定预注册 SHA `c6f72530…`、T5检查点 SHA `a07d456a…`/digest `c2705c20…`、冻结7源码/候选SHA/2 ROM；强制 D JSON `u1r-clr1-lifecycle-d-admission-v1`（decision `ADMIT_LIFECYCLE_BOUNDARY_2`、精确 prereg SHA、40-hex commit、lifecycle scope）+ 用户授权 JSON `u1r-clr1-lifecycle-user-authorization-v1`（authorized、lifecycle scope、2次）；固定两次调用并逐项断言预期；异常写 FAILED 部分证据非零退出。**未执行**。 |
| AUD-189 | 接受并修正 T8：D 准入 schema 升为 `u1r-clr1-t8-d-admission-v1`，decision `ADMIT_T8_OLD_F_25880`，除 prereg SHA 外必须直接绑定修订后执行器 SHA `aa1d3138094b9a24e27dbaed9c8594b7d791214999832715a187aedbe28bf0e4`；不匹配拒绝。 |
| AUD-190 | 接受并修正：T8 用户授权 schema 为 `u1r-clr1-t8-user-authorization-v1`，必须显式 `authorized=true`、`budget_calls=25880`、精确 prereg SHA、scope 同时含 T8 与 25880，不再只查 CLR-1 泛范围。 |
| AUD-191 | 接受并修正：将 T8 描述摘要改名 `old_domain_state_digest`，明确它是 law/profile/rows/history/tick/credit 的旧域投影摘要，不是完整机器检查点摘要。 |
| AUD-192 | 接受并修正：重放调用一旦返回即增加 completed/replay_calls 计数，再进行摘要比对；attempted/completed 分列，摘要不符也计入已完成转移并保留失败证据。 |
| AUD-193 | 接受。T8 只作固定旧域严格差异筛查；结果显式输出 `old_f_functional_preservation_verdict = NOT_DETERMINED_BY_THIS_FIXED_SCREENING`，不把无严格差异或粗活动代理解释为完整旧 F 保持/能力等价。formation 对照自带额外许可/128费用边界继续单列。 |

## 二、状态与下一步

- 生命周期预注册 v2 SHA：`c6f725303cd8c275373a07fed74252806ce0fb06ba68f6a7107a86114af6669b`；执行器已编译但**未执行**，需要独立 D 准入和用户明确授权各绑定此 SHA/预算2。
- T8 执行器 SHA：`aa1d3138094b9a24e27dbaed9c8594b7d791214999832715a187aedbe28bf0e4`；25,880预算不变，未执行；需独立 D 准入与用户授权各绑定执行器/prereg/25880。
- 两条执行独立准入，互不替代；T8 仍不能直接判完整旧F保持。固定寿命边界2次测试只确认直接续算阴性；不证明所有CLR-1产物无法发展，不证明TTL阻碍开放进化。
- 停止继续扩大静态修订；下一实际结果须经正式执行凭证取得。冻结 U1/L567/I08、公开入口、GRANT、旧证据不变；地图 v0.4 DRAFT、坐标 S01 不变。
