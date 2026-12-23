# Q-GAP13-2a · 固定归档端点的 12 探针一步完整状态观察分区（A 实算，修正解释）

- 角色：A；基线 HEAD：`f2496af8c1c856c0c7b0111e5ad6311425f50bff`（结果提交 `9166f912` 后修正）。
- 预注册：[A_Q_GAP13_2_PARTITION_PREREG.md](../../decisions/A_Q_GAP13_2_PARTITION_PREREG.md)（含 AUD-01—05 修订）；解释修正：[A_Q_GAP13_2A_INTERPRETATION_CORRECTION.md](../../decisions/A_Q_GAP13_2A_INTERPRETATION_CORRECTION.md)。
- 脚本：[verify_partition.py](verify_partition.py)；结果：[partition_result.json](partition_result.json)；校验：[SHA256SUMS](SHA256SUMS)。
- 边界：固定 G1/formation 归档端点、12 个固定探针、一步完整原生 event 观察（含状态身份字段）、各自原生加工律；这只是**完整状态一步观察分区**，不是有效功能等价、未来闭包或自然验证。

## 实际结果

- 固定窗口重放：120 窗口、920 条事件 `after` 摘要逐条匹配；状态出现 1040（120 根 + 920 后态），按包含 `law_id` 的规范键 `(law,profile,rows,history,tick,credit)` 去重后为 1040：
  - G1：360 状态；360 × 12 = 4,320 次一步观察；
  - formation：680 状态；680 × 12 = 8,160 次一步观察；
  - 合计 12,480 次观察（本文旧稿 `11,040` 为笔误，已修正）。
- 完整状态一步观察分区（两律分别统计）：
  - G1：360 个类，全部 size=1；
  - formation：668 个类（656 个 size=1，12 个 size=2）；
  - 合计 1,028 个类；`rows_signature_different_classes=0`，`material_cells_different_classes=0`；
  - 12 个 size=2 类均为相同 profile、rows（含 92 材料格）、history、tick，只在 `credit` 字段不同的状态对；12 对均通过原始 canonical observation 字节逐对确认相等（`observation_raw_bytes_equal=true`），其中 6 对属于 `ACTIVE_PRODUCTION`，6 对属于 `ACTIVE_NO_PRODUCTION`；credit 值对为 6 对 `(0,32828)`、6 对 `(0,23612)`。
- 状态分类（12 探针；端点前态活动槽 S∈{2,3}）：
  - G1：`ACTIVE_PRODUCTION=115`，`ACTIVE_NO_PRODUCTION=245`，`INACTIVE=0`；
  - formation：`ACTIVE_PRODUCTION=236`，`ACTIVE_NO_PRODUCTION=444`，`INACTIVE=0`。
- 负控：两份输入 gzip SHA256 强制匹配；非法材料格 `rows[0][M]=9` 被拒绝；非法 token -1、0xD800 被拒绝；ABSENT=1114112 合法。

## 科学解释修正（AUD-06—11）

预注册的 `Φ1` 保留了 `history`、`tick`、`pre_rel`、`offered`、`after`、`image` 等完整状态/身份字段，因此两个状态观测相等首先会强制这些状态身份成分相同。结果只能说明：

- 在固定 12 探针的一步完整状态观察下，几乎未出现状态等价（G1 全单点；formation 仅 12 对、且只差 `credit`，不影响本步预算计算）；
- **不能据此断言材料不同的状态不存在有效功能等价**，也不能据此否定 BR-W 的组合能力或把完整状态观察当作功能判据。

本轮 `material_key` 的命名混淆了完整 rows 与材料格；v2 已拆分为 `rows_signature`（完整 102 字段×行）和 `material_cells`（仅 `M:BORN` 的 92 格）。AUD-09 记录：此前预注册要求独立 D 准入后再执行，实际 A 修订与执行进入同一提交，流程未闭合；本结果只作 A 实算记录，未经独立 D 验收，不作为正式科学结论。后续不扩大探针数或步数，先从真实生产/消费证据提取功能身份数学，再与 BR-W 分区数学统一；新阶段须另预注册并经独立 D 准入。无新自然运行/新机器能力，冻结基座、公开入口、GRANT 与旧证据不变。
