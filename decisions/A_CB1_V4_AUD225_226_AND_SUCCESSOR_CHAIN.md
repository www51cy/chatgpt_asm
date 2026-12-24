# A · Q-GAP13-5 CB-1 v4：AUD-225/226最小修复、后继消费链与固定16次执行预注册

- 角色：A（科研经理）；基线HEAD：`727bf90fde0c8495906d2c746d0348e83aa72f54`。
- 输入：最新独立审计LIMITED ACCEPTANCE（AUD-225 offered覆盖、AUD-226 before身份；建议同一轮合并最小修复/后继消费/固定执行器预算）；[CB-1结果](../artifacts/U1_R_UNIFIED/base_composition_v1/RESULT.md)、[源码](../bases/U1-R/src/u1r/base_composition_v1.py)、[预注册v4](../artifacts/U1_R_UNIFIED/base_composition_v1/candidate_prereg.json)、[执行器](../artifacts/U1_R_UNIFIED/base_composition_v1/run_cb1_validation_after_admission.py)。
- 结论：**完成AUD-225/226最小源码修复；新增连续后继消费链种子与固定16次预算执行器；零机器/自然转移，CB-1维持HOLD，须独立D准入+用户授权后执行。** 不增CB-2、不改冻结核心/旧入口。

## 一、修复与构造

| 项 | 处置 |
|---|---|
| AUD-225 | `_evolve_cb1` 在 `prepare` 后保存`offered_all`；`_prepare_composition`只处理eligible子集，不再覆盖raw offered；事件/轨迹`offered`用完整offered集，与legacy offered全集逐项对齐。 |
| AUD-226 | 事件`before=w.digest()`（CB1World候选身份）与`after=after.digest()`同一层级；新增`before_inner=hw.digest()`仅作旧HistoryWorld投影；runner逐步断言before/after身份。 |
| 后继消费链 | 新种子`S_successor_chain`（三活跃槽A/B/C）：step1 B/C material conflict {1,2}→0 (2→0)，A READ因无delta不激活，legacy冲突全拒；step2历史delta cell0=2→0使候选A READ及B/C激活，A READ写A.R0 2→0、B/C组合0无变化，legacy停滞。静态预测候选cost31213/credit22035，legacy31205/22043。形成组合→历史条件→后继READ/寄存器WRITE连续两拍工程链；下游材料生产与旧F仍未证。 |
| 固定执行器/预算 | `run_cb1_validation_after_admission.py`硬绑定prereg SHA `a9e9449d…`、源码SHA `6b261bfd…`、冻结7源码/2ROM、自算executor SHA；D schema `u1r-cb1-d-admission-v4`/decision `ADMIT_CB1_VALIDATION_16`/scope含CB1+16；用户schema `u1r-cb1-user-authorization-v4`/budget_calls=16/prereg SHA；预算16次=6单种子×2臂+链2拍×2臂；无授权退出1；未执行。 |

## 二、边界与下一步

- 候选源码SHA `6b261bfd4cc1da9262358616925409f864569f9991493649f7c9312c755bf7fa`，checkpoint`U1-R-G1-CB1/v4`，预注册schema v4，7合法种子零转移构造/checkpoint roundtrip通过；候选/旧/自然转移0。
- 不宣称CB-1互补功能/后继消费/旧F保持/完整成本/自然；仍需独立D审查v4源码、链种子、固定16次预算与执行器，通过后获用户明确授权再实算一次。
- 不再静态版本循环；GAP-13 OPEN，MAP v0.5 DRAFT/S01保持。
