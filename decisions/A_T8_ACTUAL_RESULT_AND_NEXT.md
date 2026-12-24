# A · Q-GAP13-5 T8 固定25,880次实际执行结果与下一科研问题

- 角色：A（科研经理）；基线 HEAD：`aae98f0b4b42176dd2b7695e5b39b589e36a0153`（已含 D_ADMISSION_T8、USER_AUTHORIZATION_T8 及先前阻塞状态）。
- 输入：远端归档的 T8 准入/授权与外部阻塞报告；本地实际恢复固定归档后执行结果 [t8_old_f_result.json](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/t8_old_f_result.json)、[最终状态](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/T8_EXECUTION_FINAL_STATUS.json)。
- 结论：**T8 授权继承有效；本地固定依赖存在且经 runner 身份核验；唯一一次 25,880 次固定旧域筛查已实际执行完成。** 本轮无新自然运行，无冻结物理/预注册/执行器修改；一次性额度已消费，禁止重复执行。

## 一、实际执行核验

- 已 fast-forward 继承远端 `2b9b5468`（D准入）、`4ba87600`（用户授权）、`aae98f0b`（阻塞状态）提交，确认本地固定原始归档：
  - `artifacts/U1_R_G1/world.jsonl.gz`
  - `artifacts/U1_R_UNIFIED/formation_integration_world.jsonl.gz`
  与 runner 身份/哈希核验一致。
- 执行器 SHA `f167d51b…`，预注册 SHA `6e1d0850…`，候选 SHA `6b4306a8…`；D 准入和用户授权绑定均通过；总预算 25,880。
- 实际执行：`planned=25880`, `attempted=25880`, `completed=25880`（重放920 + candidate 12480 + legacy 12480）；无异常、无 CREDIT_REJECT。
- 结果 JSON SHA256：`4dbc369390ccf721aba20bbdb53d8d8c44d1ec563b5198603d9ac272d0424f65`，状态 `STRICT_DIFFERENCES_FOUND_IN_FIXED_DOMAIN`。

## 二、实际结果（固定1040状态×12探针）

| 类别 | G1 | formation | 合计 |
|---|---:|---:|---:|
| 探针 pairs | 4,320 | 8,160 | 12,480 |
| `strict_event_or_row_diff_total` | **0** | **593** | **593** |
| `rows_different_count` | 0 | 469 | 469 |
| `accepted_different_count` | 0 | 593 | 593 |
| `history_only_diff_count` | 3,905 | 6,835 | 10,740 |
| legacy/candidate activity proxy present | 4,003 / 4,003 | 7,573 / 7,573 | 11,576 / 11,576 |
| strict diff with both activity | 0 | 593 | 593 |
| strict diff only candidate / only legacy / neither | 0/0/0 | 0/0/0 | 0/0/0 |
| CREDIT_REJECT legacy / candidate | 0/0 | 0/0 | 0/0 |

- 成本差：10,573 对为声明 `+276`；1,907 对（均在 formation 侧）出现负差，范围至 `-4,460` 等，来自 formation_trial 的额外许可与128预留与 CLR-1 正则费用口径不同。
- 保存了20个严格差异样例（含 `old_domain_state_digest`、完整 old ports 与原事件），完整全量计数在结果中；所有结果可用于定位具体 state/token。
- `old_f_functional_preservation_verdict = NOT_DETERMINED_BY_THIS_FIXED_SCREENING`；活动代理不是功能身份，formation 比较不能单独归因于 CLR-1。

## 三、科学解释边界

1. **G1 固定旧域**：4,320对中严格 K/Y/行/status 差异为0；3,905对仅有 history/潜伏基线差异。支持“在固定 G1端点×12探针范围内，CLR-1 与 legacy 未出现旧端口严格可观察差异”的有限筛查结论；不证明任意未来/全部状态等价，也不证明完整旧 F 保持。
2. **formation 固定域**：8,160对中593对严格差异、469对行差、593 accepted差；但该对照是 formation_trial（额外许可/128费用）与 CLR-1 的比较，差异可能来自规律差异而非仅潜伏历史，不能直接判定 CLR-1 造成旧能力损失或新增能力。
3. T8 只是固定旧域严格差异筛查：无 G1 差异不关闭完整旧F；formation差异不等于自然演化/递归；未产生自然/阶段9b/10证据，不替换U1-R。

## 四、下一步

- 结项 T8 一次性执行：`one_shot_consumed=true`，保留结果、最终状态、20样本与基准；不重跑、不改预注册/执行器、不改 GRANT/冻结物理。
- 不对 T8 结果做超出筛查的宣称；后续若需旧F完整验收，须另行设计可区分 formation 规律与 CLR-1 历史律的独立固定命题/D准入。
- 下一真正科学综合：用 §159/§178/§180、R5B、CLR-1 延迟写入阳性、T5直接续算阴性、T8 G1有限保持/formation严格差异，提出新的基础组合构造与生命周期内传递/复用命题；任何执行仍需独立D准入与用户明确授权。
