# A · R8 入口审计裁决：历史重置归因与预算拒绝语义澄清

- 日期：2026-12-30
- 角色：A（科研经理；接受 D 的 `ACCEPT_R8_ENTRY_ONLY`，完成 A 侧重置归因复核，更新 R8/下一关输入）
- 远端同步：`main` 更新至 `a923865bb9ea1478781b5909c7d3834ce3abdf77`；受审 A 提交 `5f1ef063354a7fe86c600dce366956e3a3f0a49f`；生产原件固定 `430d3dad4ca6251c861843ed886789826e62d8ec`。
- D 独立审计交付：
  - `science/Q-GAP13-5_UH2_CONTINUOUS/D_UH2_MCL1_R8_ENTRY_AUDIT.md`（SHA256 `e79eae088ce22f4c9b0a87ccb9e81112703a85a02e95a749004e37ae04d54faf`）
  - `science/Q-GAP13-5_UH2_CONTINUOUS/d_uh2_mcl1_r8_entry_verify.py`（SHA256 `d47407b7b17a7ef7ea58fde7bce9fcbe271d49497e451554e26bda12adaf815c`）
  - `science/Q-GAP13-5_UH2_CONTINUOUS/d_uh2_mcl1_r8_entry_result.json`（SHA256 `9507e472e05a3724f3bd4ad851cb872028837ece4fbe4ffd18ad1b24b0e0b7f6`）
- A 侧重置归因复核：
  - `science/Q-GAP13-5_UH2_CONTINUOUS/analyze_uh2_mcl1_reset_check.py`（SHA256 `0c9d254cf2ab53b0c989b81ac16c27d0653d0f817364b5f98b234d8b794bca95`）
  - `science/Q-GAP13-5_UH2_CONTINUOUS/a_uh2_mcl1_reset_check_result.json`（SHA256 `aca042a56437d39aea8ac69f4e715c1f02a64f3d23f807fd925e6247ea1ac234`）
- 更新后的构造/验证输入：`science/Q-GAP13-5_UH2_CONTINUOUS/UH2_ORIGIN200_MINIMAL_COMPOSITION_REQUIREMENTS_V1.json`（新 SHA256 `029bad1972ff6f9fe28f9f21accd631eb568f949fc829c751ff63449067073c0`）。

## 1. 接受 R8 入口

D 裁决 `ACCEPT_R8_ENTRY_ONLY`：确认 A 对上一轮 MCL1 固定夹具审计的继承、R1–R7 原条款保持、R8 后继验证入口符合要求；独立重放受审 A 程序输出逐字节一致；191/191 冲突选择、636 新增接受、1,133/1,133 实际 GET 清除、71 持久 H 改变复核通过；未签发 `READY_TO_RUN`，不批准新自然运行。

A 侧独立复核 D 的逐事件重置归因，191 个事件逐项匹配、无其他重置原因：

| 新增真实 GET 清除归因 | 键次 | 事件数 |
|---|---:|---:|
| 改变持久历史（material_retention_changed） | 71 | 18 |
| HALT→LIVE 状态边界整行历史重置（H[S]=3 → X[S]=2） | 1,062 | 167 |
| 其他重置原因 | 0 | 0 |

精确含义：1,062 个清除键次有真实 GET 和真实 H/X 差异，但因冻结 `_latent_history` 在 `HALT→LIVE` 状态变化边界直接采用当前 `X` 重置整行，最终 `history_after` 不再体现该旧 H 差异；它们不是虚假 GET，也不是持久历史积累。只有 71 个键次实际改变持久 H，且全部有真实 GET。1133 不可统一计为持久历史贡献，也不可把 1062 判为无功能或无效读取。

## 2. 预算拒绝语义澄清（不得写成整拍回滚）

依据冻结 `unified_history_v2._evolve_uh2`：

- 信用预算拒绝（`raw_total>GRANT` 或全请求 `>GRANT`）时，**保留 pre_rel 的 INPUT/AGE/GATE 等已完成阶段变化**；
- 关系组合写入拒绝提交，关系消费的清除集为空；
- 历史仍按冻结 `_latent_history(H, X, delta, empty)` 更新，生命周期/状态变化引起的整行重置仍可发生；
- 比较与组合不收费；`charged=base_cost+history_fixed_cost+latent_retention_cost`，credit 按拒绝分支重新结算；
- `_successor` 保留 tape，tick 与 cursor 各推进 1。

因此后续接口必须区分：**关系提交的原子拒绝 ≠ 整个机器退回拍前状态**。若候选修改这一语义，须独立标为候选物理变化并另行论证/授权，不得宣称已继承冻结规则。接口测试需覆盖 raw 超预算、仲裁/组合超预算及预算边界，验证状态、清除、成本、tick/cursor/tape 和 credit。

## 3. 已更新 R8 与下一步任务

Manifest 已新增 `r8_entry_audit`，并扩展 R8 与 `validation_protocol.next_stage_mcl1_fixed_fixture`：

1. **历史消费分层**：区分真实 GET、清除键次、状态重置原因、持久 H 改变和后继功能贡献；不得重复 191/270 固定账本统计代替后继验证，也不得因 1062 状态重置不改变 H 就擅改选择规则。
2. **B/C 下一执行任务（零原生）**：
   - 配对冻结/候选的固定夹具后继功能验证：使用合法实际输入、明确对照起点、有限目标与失败条件，报告完整 `X/H/清除保留/真实 GET/WRITE/资源成本` 及后继加工/生产对应；
   - 保留既有材料表组合与真实历史消费，不把合成材料夹具当自然可达，不把候选写拼接进原档案下一拍前像当作连续自然历史；
   - 完成全成本/工作量精化或修订算法与公式，覆盖值组合枚举、接受关系访问、有效读键访问、集合分配/排序/派生等实际开销与最坏界；
   - 实现来源校验（来自认证完整前像而非调用方自报 eligible）、冻结预算拒绝分支及完整状态接口；
   - 若没有可测后继生产增益或破坏旧功能，应明确反证并修正/淘汰候选。

## 4. 边界

本裁决仅接受 R8 零原生研究入口，不签发 `READY_TO_RUN`，不批准新自然运行；旧 68,488 步预算已耗尽且不重用；冻结 `bases/U1-R`、生产原件与历史证据不修改；Stage 9/10 未通过。B/C 成果需经独立 D 审计后由 A 再裁决。
