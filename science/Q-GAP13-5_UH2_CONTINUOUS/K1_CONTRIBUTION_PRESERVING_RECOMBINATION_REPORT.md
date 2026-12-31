# K1 报告：非零权抵消条件可达性判别、P-only 消费者严格条件反证与证据缺口

- 任务：`K1_CONTRIBUTION_PRESERVING_RECOMBINATION_REALIZABILITY_AND_CONSUMER_CAUSALITY`
- 角色：C 机器/实验分析（B 数学文档同轮；Codex 工件）
- 输入提交：`main` `6ca60bec75580ab9e79df766dadbb76e2e24ae08`（A 开启 `e8ae39d63f0c71a49c8b354910a66900903caf6d`）
- 交付目录：`artifacts/K1_CONTRIBUTION_PRESERVING_RECOMBINATION/`
  - `k1_contribution_checker.py` SHA256 `930a4adf2d31e98f29bad438a3310de6ff3e2b23a015d369d8106ca1435d4572`
  - `k1_result.json` SHA256 `fadc5f785760258933bd8d6873ac974f91249819422ffdadcfd7c67744d2901e`
  - `test_k1_contribution.py` SHA256 `a255701f82de413f2b69a2204dc327519a31603a70a3424f36b8425a3e5df7da`
  - `K1_CONTRACT.md`
- 数学推导：`mathematics/K1_CONTRIBUTION_PRESERVING_RECOMBINATION_AND_CONSUMER_CAUSALITY.md`
- 状态：`K1_CONDITIONAL_REFUTATION_AND_REACHABILITY_GAP_DELIVERED`（仅表示本 K1 固定证据分析/反证/工程门禁交付；**非**科学最终验收、非新机器候选、非 D 独立审计/A 裁决）。

## 1. 执行边界与实际动作

实际运行仅：
1. `python3 -I artifacts/K1_CONTRIBUTION_PRESERVING_RECOMBINATION/test_k1_contribution.py` → `K1_TESTS_PASS`；
2. `python3 -I artifacts/K1_CONTRIBUTION_PRESERVING_RECOMBINATION/k1_contribution_checker.py` 生成 `k1_result.json`。

`native_step_calls=0`、`fixed_archive_replay_steps=0`，未调用 `u1r.step`/`advance`，未启动自然运行，未使用 `READY_TO_RUN`，未复用旧 68,488 预算，未新增机器候选，未修改冻结基座/旧证据/`CURRENT.md`/`HANDOFF.md`/manifest/`PROJECT_MAP.md`。当前未跟踪目录 `uh2_i08_v8_target_fixture_g8zr8pk8/` 未触碰。

## 2. 内嵌工程门禁（不另开门禁轮）

`k1_result.json:evidence_gate` 与 `embedded_engineering_controls`：

- **M1–M8 真实审计/结果文件绑定**：16 个 D 阶段审计与结果文件（M1 audit/result … M8 audit/result）逐一核验存在、非空、精确 SHA256；全部通过（`m1_m8_binding.ok=true`）。不再以目录/文件数>0 代替。
- **固定证据 pins**：D M1–M8、F1/F2/G1/H1/J1 审计/结果/`D_J1_SHA256SUMS`、J1 独立校验脚本、M8 源码 SHA256 全部精确匹配（`evidence_gate.pins.ok=true`）。
- **工程负控**：临时缺归档返回结构化 `archive_missing` FAIL；空归档返回 `archive_empty` FAIL；无关文本归档返回哈希 FAIL；空证据根/无关文本同路径替换审计文件均 FAIL（无未捕获异常）。
- **严格 JSON/状态/冻结合法**：归档 gzip SHA `4b938e58…` 与逻辑 SHA `519b0ad2…` 均匹配 320 条、320 unique keys；D H1 11 项非法状态变异全部拒绝；额外 bool/float/list 类型变异 5 项全部拒绝；NaN/Infinity/-Infinity 与重复键拒绝；`freeze_deep` 隔离且冻结 `HistoryWorld.restore` 合法。严格解析 D J1/D H1/D M8 结果无重复键/非有限数。
- **schema 键非功能身份**：核对 D H1 精确 4,347 schema keys；未把键数/轨迹同一性当功能身份或贡献保持证明。

## 3. 可达性判别：抵消 R 在归档运行时条件出现，但实际 M8 双源形成/消费者未覆盖

零 step 纯数据读取 `artifacts/U1_R_G1/world.jsonl.gz` 的 `token/history/image`，按 M8 `runtime_operand` 精确公式复算 320 条归档 legacy 转移：

| 项目 | 结果 |
|---|---|
| 不同 R 数 | 26 / 27（缺 `R=(2,0,1)`） |
| `R=(2,0,0)` | 1 条（record_index 261, tick 2246, after S=2, scope_ok=true, units=0） |
| `R=(1,0,0)` | 28 条（其中 7 条 after S∈{1,2}；仅 record_index 238 tick 42023 有 1 个识别 unit，但其 S=3 且 token_ready=false；全部 320 条中 scope_ok 且识别 unit 为 0） |
| M8 九步链实际 runtime operands | 仅 `(2,1,0),(2,1,1),(2,2,0),(2,2,2)`，无抵消 R |
| M8 归档双源形成事件 | 仅 1 项 `/nine_step_chain/2/events/2`，`M8_FORM`，2 源，`new_p=[1,0,2,2]`，D J1 记 R=(2,2,0) |

**判别**：抵消 R 在**归档运行时条件层面**出现；但这是公式在归档 legacy 转移上求值，不是 M8 触发/形成/消费事件。既有 M8 真实双源形成归档仅 R=(2,2,0)，不含两个抵消 R。现有证据既不能证明合法 M8 双源形成/下游消费在抵消 R 下可达，也不能证明不可达——记为
`UNOBSERVED_EVIDENCE_GAP_NOT_PROVEN_UNREACHABLE`。

**所需补证（未执行，须 A 单独授权）**：固定合法状态含两个识别且 ready 的源、抵消 R、接受形成事件与实际下游消费者转移的证据包（含哈希）；或从现有固定归档证明不可达。不在本任务自行新增 step/自然运行。

## 4. 贡献保持代数与 P-only 消费者严格条件反证

独立穷举 27 R × 729 系数对 = 19,683 组，与 D J1 完全对齐：
- R 条件组：`R_count 1/2/6/18` 对应乘积对数 `1/9/81/729`、每 P 最大不同源乘积对数 `1/3/9/27`；仅 R=0 的条件乘积对唯一可恢复。
- 两个完全抵消见证：`R=(2,0,0)` 固定第二源 `(1,1,1)` 时第一源 27 系数/27 不同乘积 → `P=[2,1,0]` 恒一；`R=(1,0,0)` 固定第一源 `(1,1,1)` 时第二源 27 → `P=[1,1,0]` 恒一。
- 进一步核分类：源系数对 P 的线性依赖分别为 `A_R+I` 与 `2A_R+I`；两者秩分布均 `rank 0/1/2/3 = 1/2/6/18`，各源在 9 个 R 有核（1 个完全零映射 + 8 个部分核；核非零时 `A_R` 可逆），即抵消不仅是两个极端 R，还有部分核方向丢失。
- 产品单项敏感（固定系数/R）：8,748/8,748 单格产品扰动改变 P；27 输出各 27 原像；给定 P+x 恢复 y 729/729（限定为固定系数的产品单项映射）。

**严格条件反证 K1-P-ONLY-CONSUMER**：在固定 M8 当前公式下，若下游消费者唯一依赖两源组合结果的输入是 P（加固定上下文），则 `R=(2,0,0)` 时全部 27 个第一源系数/乘积变化不改变 P、`R=(1,0,0)` 时全部 27 个第二源系数/乘积变化不改变 P，故该消费者对被抵消源贡献为零。这是有界域条件反证，不是容量/位数问题，不外推所有可能关系/消费者不可能。

**侧信息边界（非免费）**：固定系数产品单项映射给 P+x 恢复 y 729/729；但在实际系数条件形成中，R=(2,0,0) 时 `(P,x)` 在 729 系数对上单射而 `(P,y)` 仅 27 值；R=(1,0,0) 时 `(P,y)` 单射而 `(P,x)` 仅 27 值；`(P,x,y)` 两者均单射。故不存在对两个抵消 R 通用的单一额外产品；须由真实消费者合法读取随被抵消源变化的保留观测，并有显式访问/存储/成本/版本追溯并用于后继生产。本分析**未安装**任何侧信息通道/真实消费者，也未声称现有材料自由可用。

**必须改变的具体项**（任一或组合，详见数学文档）：C1 真实保留侧信息+独立消费者读取并用于后继功能；C2 改变组合关系/载体语义消除源依赖核并在新域证明贡献保持（非调权/加长/扩格/标签/缓存）；C3 证明抵消 R 在合法两源形成中实际不可达（归档运行时条件不足）；C4 若有意阻断/仲裁/转向须显式可追溯并由消费者可见，不得静默抵消。

**旧功能/扩展继承**：本次只读分析不改机器/旧证据，旧有效功能与因果贡献未被改变；无真实贡献保持机器候选，因此不宣称完成新机器扩展继承验证。未来扩展仍须按 F1/F2/H1 在扩展继承域保持旧有效功能/贡献，允许新轨迹/新观测，不要求全轨迹逐拍相等。

## 5. 结论边界与后续

- 交付的是 **可达性判别（含明确证据缺口）+ 有界严格条件反证 + 形式侧信息必要性与内嵌工程门禁**，不是贡献保持整机候选；符合 A K1“具体构造或严格条件反证”的后一支路。
- 无自然运行、无 `READY_TO_RUN`、无 M9/H2/Stage9/10/D04；未调权重/扩 92 格/加槽/加长规则词/标签/缓存/免费侧信息/重复旧夹具；未重复 L3 容量证明。
- 若 A 要求实际双源形成/消费者在抵消 R 的可达性证据或安装贡献保持消费者关系，需单独授权固定前像/形成/消费证据任务或新候选工程任务；本结果不自动授权。
- 待 D 独立审计、A 最终裁决；本报告不代表科学验收。
