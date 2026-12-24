# A · Q-GAP13-5 UH-2：AUD-357—364接受边界与固定8次门控执行器

- 角色：A；基线 HEAD `a8758d4f3a02be39000de19a437730e5b038f790`。
- 结论：接受AUD357—364，不撤回UH-2、不新增代数/契约；已交付固定8次门控执行器，尚未取得独立D准入/用户授权，零执行、预算未消耗。
- 实际实现：`artifacts/U1_R_UNIFIED/unified_history_v2/run_uh2_validation_after_admission.py` SHA256 `5d1ffe4dd76c40730e11492d767f3524697fb34425b44e6a0294cec76a53e84a`。
- 绑定：prereg `627e1945…`、源码 `1802885a…`、UB-1依赖`6d29d53d…`、CLR-1依赖`6b4306a8…`、冻结7源码2ROM及runner自身SHA；D schema `u1r-uh2-d-admission-v1` / decision `ADMIT_UH2_VALIDATION_8` / 40hex d_audit_commit / scope含UH2与8；用户 schema `u1r-uh2-user-authorization-v1` / authorized=true / budget_calls=8。
- 判据：全部事件与预注册摘要逐字段对照（offered/activation/accepted/cost分量/history/rows等），每步后立即保存原始事件，连续身份与before/after身份核验；无凭证usage refusal exit1已测；预注册校验8预测与compare_summary一致性脚本零转移通过。
- 实验解释明确：本组只检验**扩大有效激活读取范围的候选物理**（含表窗口的有效读取）与潜伏历史在固定unified下的行为。AUD360/361提醒：有效读取包含表窗口不等于所有表窗口历史差异都被功能性消费；预注册不证明“严格功能性历史消费”。AUD359：潜伏保持只测保留、规则链保持US-1能力；AUD362费用静态一致149,461 vs148,321但非完整D04；AUD363属继承性工程整合非共同基础物理。
- 下一步：须独立D精确绑定source/prereg/new runner `5d1ffe4d…` 提交准入，再由用户明确授权，才执行固定8次一次；A不自转D凭证、不生成D/user文件；不重跑已结项实验/T8，不建US2/US3/UB2/CB2，不改冻结U1-R/旧入口/GRANT/旧证据；MAP保持DRAFT无节点边变化，阶段9b/10未通过。
