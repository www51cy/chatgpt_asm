# A · UH2-MCL1 固定夹具审计裁决：历史消费反证、成本缺口与后继验证入口

- 日期：2026-12-30
- 角色：A（科研经理；接受 D MCL1 固定夹具审计，完成 A 侧真实 GET/H 复核，更新 R8 与下一关构造输入）
- 远端同步：`main` 更新至 `793c5318cc33d081a9c0600f07a32e9ed33b660d`；受审 B/C 提交 `53e7442c65fb9c126f23e2cf76a39dba8fe0133c`；生产原件固定 `430d3dad4ca6251c861843ed886789826e62d8ec`。
- D 独立审计交付：
  - `science/Q-GAP13-5_UH2_CONTINUOUS/D_UH2_MINIMAL_COMPOSITION_LAW_V1_AUDIT.md`（SHA256 `8df10933cd177ed996b421a47eac723ffd7c1004fdfc039b30dde0a8ebfdb7d7`）
  - `science/Q-GAP13-5_UH2_CONTINUOUS/d_uh2_mcl1_independent_verify.py`（SHA256 `ab2cb2f4977100d450268fbba15ae512974c2dcf7f47263be6a8c3a36dd565a6`）
  - `science/Q-GAP13-5_UH2_CONTINUOUS/d_uh2_mcl1_independent_result.json.gz`（SHA256 `c8c930cb796df7de0124ca156e2bc5b17e4b089f470b341ca7df2bc9b08e062c`；解压 SHA256 `3e329c3ed4fd4d972bc16fcb64ed1266d4ea8f9a0f466005a7f8eeea6bbc9b09`）
- A 侧独立复核（仅固定快照/冻结模块；native=0）：
  - `science/Q-GAP13-5_UH2_CONTINUOUS/analyze_uh2_mcl1_get_check.py`（SHA256 `7888572c6374f83db544f2a62231ef160611b2b78b479a9c652c0998dab4d8cd`）
  - `science/Q-GAP13-5_UH2_CONTINUOUS/a_uh2_mcl1_get_check_result.json`（SHA256 `7e6004a1a06e0398aa00e21f083b290b1ba3b17a0f7c6bc43427b406610bcc4b`）
- 更新后的构造/验证输入：`science/Q-GAP13-5_UH2_CONTINUOUS/UH2_ORIGIN200_MINIMAL_COMPOSITION_REQUIREMENTS_V1.json`（新 SHA256 `2d93decd632e09609e8a88ad5b194ab5180319009478220ce427f0c6646e00c4`）。

## 1. 接受 D 固定夹具限定审计

D 裁决：`LIMITED_ACCEPTANCE_MCL1_FIXED_FIXTURE_ONLY`。独立复算确认 B/C UH2-MCL1 固定夹具成果：270/270 冻结复现、79/79 非冲突保持、191/191 冲突选择、83 并列最小解、383 最小移除关系、两种消融对照、材料表组合保持、3/3 fallback 夹具、抽象成本算术闭合；未发现局部数学或本次固定夹具实算错误。未签发 READY_TO_RUN，不批准新自然运行，Stage 9/10 仍未通过。

A 侧在固定 191 个冲突选择上独立重取原始事件、使用冻结 `relations.derive(..., audit=...)` 的实际 consumed GET 重算清除与 `history_after`，与 D sidecar 逐项比对 191/191 一致（mismatch 0）：新增接受关系 **636**；新增清除键次 **1,133**；1,133/1,133 均为真实 GET；仅 **71** 个清除键次实际改变对照 `history_after`（71/71 有真实 GET），**1,062** 个虽清除但未改变对照历史状态；有效读代理专属虚假消费为 0。

## 2. 关键科学纠偏：真实 GET 与持久历史/功能区分

1. **1,133 是新增真实 GET 的清除键次，不是 1,133 项持久 H 改变，更不是功能积累**：实际改变 `history_after` 的只有 71 个清除键次；其余 1,062 个在冻结历史规则下（例如槽位重置/已同值）不表现为持久 H 差异。候选确实让原被控制竞争拒绝的关系获得实际参与机会并发生真实材料读取/历史消费，但不得将其升级为持续生产能力提升。
2. **规则局部优势有限**：MCL1 相对 `support_only_low_value` 在 38 个事件选择不同，保持 383 最小移除，比仅最大支持多清除 90 个键次（1,133 vs 1,043）；但按相对冻结 H 的字段距离，34 个事件距离相同、4 个距离更大、0 个更小。`history_first` 清除 1,203 但 28 个事件非最小移除（433 移除），不采用。MCL1 尚未证明后继生产优势或普遍功能最优性。
3. **材料夹具边界**：C 的合法三态材料表夹具是低层原语级：两个合成材料写者不是该快照真实 offered 关系，其中 actor 1 非 live；证明了冻结材料表与控制仲裁机制兼容，不证明自然合法 derive/eligible 可达性，也不证明整机自然获得该联合生产能力。
4. **规则来源边界**：最大支持、历史消费优先、字典序破同均为科研人员预注册的元法则候选；未发现利用未来孔位/目标格预选，但不能因此宣称机器内生形成组织。

## 3. 成本与接口未过关

- 当前 `control_arbitration_cost` 合计 3,631 是定义的抽象记账值；D 工作量模型得到 5,330 次接受关系遍历、55,288 次有效读键访问。现有公式对每个值组合只计 1 个元组比较单位，未给出完整工作量精化/最坏情况界；30,909 ≤ 53,248 仅证明现设抽象成本在 270 快照上的算术闭合，**不是 D04 完整成本证明**。
- `compose_candidate` 直接接受调用方传入的 `eligible`，未验证来源合法性，也没有完整信用拒绝/回滚与整机状态接口；`main` 只对超 GRANT 报错。该函数不得直接作为未来自然运行入口。
- 后续要么精化新抽象单位到实际工作量与最坏界并实现预算拒绝条件，要么修订仲裁算法/成本公式；不得以 5,950 假设差值或当前 3,631 抽象成本声称实际性能提升。

## 4. A 裁决与下一关任务（R8 零原生存入）

在 `UH2_ORIGIN200_MINIMAL_COMPOSITION_REQUIREMENTS_V1.json` 新增 `mcl1_fixed_fixture_audit`、`R8_MCL1_SUCCESSOR_FIXED_FIXTURE_COST_AND_INTERFACE` 及 `validation_protocol.next_stage_mcl1_fixed_fixture`。允许进入**后继功能验证阶段**，仅限 B/C 零原生固定夹具：

1. **配对后继固定夹具**：显式区分冻结基线与候选，构造可证伪的后继加工/生产能力目标；验证完整 `X`、`H`、清除/保留、实际 GET/WRITE、资源成本与后继生产对应，不得把候选重写写入原档案下一拍前像拼接成连续自然历史，也不得把合成夹具当自然可达证据。
2. **既有能力与反证**：验证已有合法材料三态表组合、真实材料读取/历史消费及既有生产功能是否保持；若不能提供可检验后继功能增量或破坏材料/历史/既有能力，应记录反证并拒绝/修正候选，不得将局部状态变化当生产能力提升。
3. **成本与接口**：完成工作量精化（覆盖 570 值组合、5,330 关系访问、55,288 键访问及集合分配/排序/组合派生等实际开销）或修订算法和成本公式到可复算上界；实现来源校验、预算拒绝/回滚边界并给出接口测试；未完成前不签 D04。
4. **治理和边界**：本裁决不批准 `READY_TO_RUN` 或新自然运行，旧 68,488 步预算已耗尽且不可重用；候选后继验证结果经独立 D 审计后由 A 再裁决；不得修改冻结 `bases/U1-R`、原始证据或生产原件。
