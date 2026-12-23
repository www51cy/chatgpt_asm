# Q-GAP13-2a · 固定归档端点上的 12 探针一步完整观察分区（A 实算）

- 角色：A；基线 HEAD：`f2496af8c1c856c0c7b0111e5ad6311425f50bff`。
- 预注册：[A_Q_GAP13_2_PARTITION_PREREG.md](../../decisions/A_Q_GAP13_2_PARTITION_PREREG.md)（含 AUD-01—AUD-05 修订）。
- 脚本：[verify_partition.py](verify_partition.py)；结果：[partition_result.json](partition_result.json)；校验：[SHA256SUMS](SHA256SUMS)。
- 边界：固定 G1/formation 归档端点、12 个固定探针、一步完整原生观察、各自原生加工律；不是长期/自然验证。

## 实际结果

- 固定窗口重放：120 窗口、920 条事件 `after` 摘要逐条匹配；状态出现 1040（120 根 + 920 后态），按规范键去重后 1040，分 law：
  - G1：360 状态；12 探针 × 360 = 4,320 次一步观察；
  - formation：680 状态；12 探针 × 680 = 8,160 次一步观察；
  - 合计 12,480 次观察。
- 分区结果（`~1`，独立 law 不混合）：
  - G1：360 个等价类，全部 size=1；
  - formation：668 个等价类，其中 size=1 有 656 个，size=2 有 12 个；
  - 合计 1,028 类；没有任何类包含不同 `(profile,rows)` 材料状态（`material_different_classes=0`）；
  - 12 个 size=2 类均为 formation 中相同材料、非材料状态键不同的一步观察等价对：6 对 `ACTIVE_PRODUCTION`，6 对 `ACTIVE_NO_PRODUCTION`；相应 state_id 见证见结果 JSON `class_details`。
- 状态分类（12 探针一步观察，按端点前态活动槽 S∈{2,3}）：
  - G1：`ACTIVE_PRODUCTION=115`、`ACTIVE_NO_PRODUCTION=245`、`INACTIVE=0`；
  - formation：`ACTIVE_PRODUCTION=236`、`ACTIVE_NO_PRODUCTION=444`、`INACTIVE=0`。
- 负控：两份输入 gzip SHA256 强制匹配；非法材料格 `rows[0][M]=9` 被拒绝；非法 token -1、孤立代理 0xD800 被拒绝；ABSENT=1114112 合法；`11,040` 探针状态计算全部完成。

## 结论与边界

- 固定 12 探针的一步完整原生观察下，没有发现“材料不同但一步观察完全等价”的见证；发现 12 对相同材料、非材料状态不同的 formation 状态观测等价。
- 这不证明任意输入/多步/后继可达性不存在功能等价，也不证明 92 格组合合理；`h~1h'` 不保证 `T(h,u)~1T(h',u)`，不是未来闭包或递归积累。
- 仅形成有限边界结果；无新机器能力、无自然运行、无公开物理/入口/GRANT/冻结基座修改。结果须待独立 D 复核后才可作为正式科研证据。
