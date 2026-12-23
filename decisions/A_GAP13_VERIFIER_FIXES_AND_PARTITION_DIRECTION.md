# A · GAP-13 验证器缺陷修正与“分区—关系—后继可达性”方向裁决

- 角色：A（科研经理）；基线 HEAD：`627652871626f61918ee76c29b22545dbb9d957a`。
- 依据：外部审计指出的 AUD-05/06/07、当前 `relations.py::_compose_derived` 源码、20d9b345 的固定归档四条件扫描与 62765287 的路线关闭裁决。
- 边界：零新机器/自然运行，不改公开入口、GRANT=53248、128/offer、冻结 U1/L567/I08 或旧归档。

## 源码与缺陷确认

1. `_compose_derived` 只收集各关系已提出的 `writes`，检测同值/异值冲突、过滤 accepted 并 patch；最后做 `legal(result,t)`，不合成新写入值。因此其单次合成不会产生任何单一关系都未提出的新值；但 `legal` 与冲突筛选意味着不能把归档零见证直接推广为所有合法前态的普遍不可能性定理。
2. AUD-05 确认：原脚本在完整移除必要性成立后直接增加 `witnesses`，未执行 AUD-03 后继功能消费测试。已改为 `verified_witnesses` 与 `full_removal_necessary_effects` 分离；没有通过后续功能消费检验的候选不计为见证。
3. AUD-06 确认：原脚本只记录输入 SHA256 而未与预定值强制比较。已内置 G1/formation gzip 预定哈希并要求逐次断言匹配，结果记录 `expected_pins_matched=true`。
4. AUD-07 确认：原 `pair_only_events` 按关系对出现次数累加。已改为按 `(window_key,tick)` 集合去重统计。
5. 结果标签已按状态区分：无 pair-only 效果、仅有 pair-only 效果但非完整移除必要、有候选待后继消费验证三种状态，不再以 `witnesses==0` 混判。

## 重新执行结果

重新运行 `artifacts/U1_R_UNIFIED/gap13_joint_production/verify_gap13_fixed_archives.py`：

- 输入哈希断言通过（G1 `4b938e58…`；formation `8c4f34af…`）；
- 120 窗口、920 事件、239 条有 activated 事件、11,257 关系对；
- `pair_only_events=0`，`pair_only_effects=0`，`full_removal_necessary_effects=0`；
- `verified_witnesses=0`；
- `outcome=NO_PAIR_ONLY_CELL_EFFECT`。

原有全部零计数不变；脚本不被接受作为未来阳性见证工具——若未来出现候选，AUD-03 的后续功能消费必须另行实现和预注册后才能形成见证。

## 研究方向裁决

1. **关闭单格联合独占扫描方向**：不再重复 Q-GAP13-1，不在现有归档上改效果定义追阳性，也不立即改合成律或扩为 3/4 关系。
2. **采纳“整体状态分区—加工关系—后继可达性”的下一数学方向**：把 BR-W 的 B1/B3 整体分区能力、538/676 结构转换证据、U1-R 真实状态转移/生产因果、SR-01 旧能力损失反证、Q-GAP13-1 阴性结果和 U10 资源/Q 约束共同作为下一基础组合构造的约束。
3. **执行门槛**：下一步优先提出一个具体、可计算、可反驳的数学/工程命题，写明状态分区、关系作用与后继可达/实际消费之间的对应关系及反证条件；在预注册、证据入口和独立 D 准入前，不启动新的机器/自然运行或大范围扫描。
4. 该方向不得把 BR-W 的 Formation 能力当作 U1-R 内生组合证据，也不得把 92 格的当前实现当作合理性已证；冻结基座、旧能力和开放边界保持。
