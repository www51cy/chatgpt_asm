# A · 结构反演候选 SR-01：直接规则继承（限定反证）

- **状态**：`REJECTED_OLD_CAPABILITY_LOSS`（结构候选未达到旧能力保持）
- **日期**：2026-12-22
- **版本**：`SR-01-direct-rule-inheritance`
- **实现**：[structural_trial.py](../../bases/U1-R/src/u1r/structural_trial.py)（SHA256 `e0994146…94793`）；[验证脚本](../../bases/U1-R/tests/verify_structural_trial.py)
- **结果**：`artifacts/U1_R_UNIFIED/structural_trial_result.json`
- **边界**：只在唯一 `u1r` 私有模块中运行，不改公开 `u1r.step`、冻结 U1/L567/I08、旧证据、GRANT=53248 或自然授权；零自然运行。

## 五问（§58）

1. **为何产生本次结构反演？** U10 暴露固定 `128/offer` 在合法 69-offer 边界仍 `CREDIT_REJECT`；统一 packed/shared 候选只等价无新能力，已被停止。T/rule 冻结和 layout-seam 反证说明 T/rule/跨角色窗口是承重结构，不能靠删窗/删位取得进展，故提出一个独立的、可证伪的结构候选，检验“规则位继承受限”是否是可改进瓶颈，而不改任何冻结物理。
2. **继承什么？** 继承当前 U1-R 92 格/48 内容 law 的精确基线：`law.local` 三段 7+7 窗口、3 个 T 选择位、3 个 rule 位、原 inputs/AGE/GATE/关系派生/组合/Q守卫；继承 G1 40×8 归档 320 事件、formation 600 事件及其 SHA、所有既有 U1/L567/I08 冻结对照。基线 law 在同一批随机状态/字符上与公开 `physics.widened` 逐值相等；SR-01 候选 law 在同一批样本中有 113/256 例不同。
3. **新问题？** 当前输入律只有在 donor 存在且 `snap[i][0]==0` 时才复制 donor 的 rule；若改为“只要存在 donor 就复制 donor rule”（SR-01），是否能在固定 920 归档窗口保留旧首填/旧能力，并产生可验证的新生产差异？这是对 T/rule 结构角色的单变量有界反演，不是把格数改成 128/256。
4. **若成功增加什么？** 若 SR-01 保持旧首填并产生新的可复算生产/活性增量，才可作为新版本化工程候选进入后续 D 审计；若丢失旧能力，则记录代价并拒绝此方向，不能把新增事件当作进步。实际结果是否定：按窗口累计的旧首填签名实例总 58 保留 13、丢失 45（default 19→kept1/lost18；formation 参考流 39→kept12/lost27；920 拍去重并集 baseline 24→candidate 11，kept 10/lost 14/gained 1），各窗口终态 LIVE 合计未提高（default 10→10，formation 23→23）；因此不能进入下一候选门槛。
5. **失败如何改变认识？** 直接放宽 rule 继承虽改变大部分轨迹（default 285/320 ticks、formation 520/600 ticks 与基线不同），却换来旧首填能力大丢失，说明“增加规则复制”不是无代价修复；任何真正结构反演必须以旧能力保持/代价明示为首要门槛。停止 SR-01，不改公开入口或冻结物理；后继需找能保留旧功能且同时改善实际控制/消费的候选，而不是仅改变 law 的复制度。

## 实际计算

- `python3 -B -I bases/U1-R/tests/verify_structural_trial.py artifacts/U1_R_UNIFIED/structural_trial_result.json`：exit 0；结果 JSON schema `u1r-structural-trial-v3`。
- 基线 law 与公开 `physics.widened` 随机 256 例逐值一致；候选 law 在同一批样本中有 113/256 例与基线不同（显示 law 变体确实生效）。
- 固定 G1 40×8 默认窗口：baseline 首填签名 19、candidate 3、kept 1、lost 18、gained 2；不同事件窗口步 285/320；各窗口终态 LIVE 合计 10→10。
- 固定 formation 窗口（screen+holdout，600 事件）：归档事件为 `formation_trial=True` 参考流（含 128/offer 信用预留与 formation permit），该参考 baseline 首填签名 39、candidate 14、kept 12、lost 27、gained 2；不同事件窗口步 520/600；各窗口终态 LIVE 合计 23→23。同一批根另以公开普通 `u1r.step` 计算公布口径基线为 37，对应 candidate 14 的 kept 11/lost 26/gained 3；两种口径不能混称同一个基线。
- 总（按窗口累计的窗口内唯一签名实例）：旧首填签名实例 58，kept 13，lost 45，gained 4；920 拍去重并集为 baseline 24、candidate 11、kept 10、lost 14、gained 1（default 去重 11→2，kept1/lost10/gained1；formation 去重 24→11，kept10/lost14/gained1）。窗口累计数含 compat/unified 等共享的同一物理签名，不表示 58 个不同物理签名。
- 事件差异合计 805/920 个**窗口步**（default 285 + formation 520），不是单条连续 920 拍轨迹；按 `(label,tick)` 去重为 405 个，仅按 tick 编号去重为 261 个。
- 主验证器逐窗口步断言：基线事件字段与归档记录一致 320/320 + 600/600；候选正逆完整 `World` 状态相等 920/920；候选正向及逆向 checkpoint restore 各 920/920（候选自身确定性与可恢复性成立，不是旧能力保持）。JSON `checks` 记录 `baseline_archive_exact=920`、`candidate_reverse_state_equal=920`、`candidate_restore=920`、`candidate_reverse_restore=920`。
- 公开内核源码未改：`physics.py=2814b5ae…`、`transition.py=fde052e5…`、`relations.py=431f3f6e…`；冻结原件未改。
- 独立 D 审计绑定 `3c9d5873` 给出 CONDITIONAL PASS（限定）；[增量复核](../../science/U1_R_UNIFIED/STRUCTURAL_TRIAL_REAUDIT.md)绑定 `807bfa4c` 为 PASS（限定），确认三项统计口径闭合。本次 v3 仅补强验证器断言与报告口径，不改候选 law、物理或归档；A 裁决见 [下一步裁决](../../decisions/A_SR01_REVIEW_AND_NEXT_QUESTION.md)。

## 裁决

**拒绝 SR-01 作为下一步机器候选**：它只完成 law 变动与有限重演，按窗口累计旧首填签名实例丧失 45/58（920 拍去重为 14/24），且没有证明新的整机能力/成本/Q/谱系增量。保留源码、脚本与原始结果作为结构反演反证。后继若继续结构反演，必须先设计能保留旧能力的变体；不以删除/固定 T/rule、删窗、改地址或调 GRANT 制造阳性。U10、9a有界、9b/10未过保持；零自然运行。
