# P1 单一合法生产边的有界证据缺口与一次预注册边界

- 任务：`P1_SINGLE_LEGAL_EDGE_JOINT_W_CONSUMER_QUALIFICATION_AND_FOOTPRINT_ARBITRATION`
- 角色：B（数学/有限证据证明）；输入基线 `23aa8764965ffea932ca44283777cccad5038ecd`
- 工件：`artifacts/P1_SINGLE_LEGAL_EDGE_JOINT_W_CONSUMER/`（`p1_edge_checker.py` SHA256 `d7100531319587db6844bfcbc0dd9694809f57b4761192ac707fabeda27cdba8`、`p1_candidate_edge.py` SHA256 `ada526d99499a129735de1ec73815b16b17e3e11dd6aaefe6f91a9c0b12f19f7`、`p1_prestate_checkpoint.json` SHA256 `7bc61ec7a4ba94d20bdde912fe49592ea53d2b296061c64cc939e62bf8c7179a`、`p1_result.json`、`test_p1_edge.py`）；73 pins由checker核对。
- 证据等级：有限 FACT/严格有界证据缺口；非一般不可能/非原生运行。

## 1. 现有固定证据中无合法完整边承载 W 消费者（有界缺口）

O1 联合消费者关系 `W=P+2Q` 要在一条合法生产边上成立，至少需要：

1. 一个完整合法前态 `HistoryWorld`（base rows、H、cursor/tick、tape/token、credit）；
2. 当前合法阶段实际 accepted production 的旧 P/新 q 生产单元，且规则/产品/读取窗口绑定状态而非外部 material；
3. 旧 accepted material footprint 保护/仲裁，候选写入不得覆盖其受保护格；
4. 固定历史/上下文无重定向补偿，实际 R 从该状态对公式计算；
5. 后继完整合法状态/checkpoint、产品材料实际写入与反馈。

P1 零原生审计固定证据：

- **320 U1-R 归档**：280 条 window 内记录的 prestate 可由前一记录 image+当前 history 重建为合法 `HistoryWorld`（280/280）；320 条 after 状态中只有1条（index238）识别到 M8 signed unit；对应 prestate index239 同样仅1条状态有 unit；**没有任何记录/前态具有≥2个 ready 且 complete-product 的 signed rule units**（`after_states_with_ge2_ready_complete_units=0`, `prestates_with_ge2_ready_complete_units=0`）。因此无一条现有归档合法边可直接承载 O1 联合 W 消费者。
- **D M8 九步链**：条目仅有 `events/step/units_before/units_after`，`entries_with_complete_state_fields=0`；缺 base/H/tape/cursor/credit 完整状态，只能作旧 P 输出基准，不能作为完整合法边。
- **D O1 合成局部关系**：已由 D 独立反证固定 H 重定向（18/27 R/输出改变）、全 HOLE 产品/替代材料未绑定、受保护 markers84..89 被改；不能作为合法生产边。
- 结论：在现有固定证据与零新原生 step 约束下，无法构造/认证合格单一合法边；这不是对全机器状态空间的不可能定理，而是**固定证据不足**。修复必须通过单独授权的单边有界原生测试或新的固定完整前像/归档。

## 2. 一次预注册包的数学/工程约束

为把问题从纯合成排列推进到可判定的一步原生测试，P1 固定一个合成合法前态 checkpoint（明确非自然历史）：

- 前态：units base0 oldP=`(TOKEN_READY=1,0,2,2)`、base12 newQ=`(TOKEN_READY=1,1,1,0)`，products三格全 HOLE；tick=2、cursor=0、credit=53248、row1 material其余HOLE、3行与H合法；strict `HistoryWorld.restore`/checkpoint往返通过；SHA256 `7bc61ec7...`。
- 候选单边（仅带授权令牌执行一次 `u1r.step`）：
  1. 冻结 legacy step 后计算真实 `protected` old footprint 与内部实际 R；
  2. 要求 post-legacy 恰识别 units `[0,12]`、规则仍为 P/Q 且 ready；不满足则 STOP；
  3. 规划旧 P/Q 当前边 accepted production+feedback、consumer `W=P+2Q` signed unit、全部6 markers、consumer production 共 **28 个唯一材料写入格**；
  4. **原子冲突检查**：若这28格任何一格在真实 legacy accepted footprint `protected` 中，返回结构化 STOP，不写任何受保护格；否则一次性写入并验证材料产品/feedback/合法状态/checkpoint；
  5. 计算 q-removed 对照 `eval_rule(P,R)`，若与 `eval_rule(W,R)` 相同则记录无因果敏感并 STOP/不作能力声称；
  6. 仅一次 legacy step、无重试、无第二边、不重置前态、不复用旧68488预算、不声称自然历史。

受保护的底界/停止条件将 O1 的资格与旧足迹缺陷直接变成可证伪的单边预测：若真实 legacy 写入保护了 markers 或任何计划格，候选必须 STOP 而非像 O1 合成夹具那样覆盖；若实际 R/上下文改变造成函数输出变化，候选记录实际 R 与新上下文输出，不重建 H/tick 补偿。

## 3. 预注册验收与边界

- 若获 A/用户单独一次授权并运行：
  - 完成：实际 legacy accepted writes/protected 记录齐全，候选写入全部未受保护，旧P/Q当前边生产产品非HOLE且 feedback接受，W consumer材料/产品写入，`eval_rule`输出关系与归档R匹配条件满足（若实际 R∈{211,222,210} 则旧P=102/202/202、q=001/121/022），完整状态合法/checkpoint可恢复，旧格保护/无H补偿。
  - 停止/阴性：任何受保护冲突、资格/规则不符、无空span、q去除无输出差异、非法/feedback失败、异常等；不重试，记录否定边界。
- 该预注册包不等于 READY_TO_RUN/自然运行授权；`native_step_calls=0`，候选未授权调用在 step 前被 PermissionError 拦截。若 A/用户不授权或运行触发 STOP，该路线停止/按严格边界保留，不再合成排列/扩格/标签/自然。
- 与旧功能等价类关系：验收仅声明旧 P 在声明上下文/实际 R 的 `eval_rule` 功能保持与 q 的 W 独立因果，不要求全历史身份/每条旧轨迹同拍；旧 footprint 保护作为真实旧写入优先约束。D04/credit仍未闭合；预注册声明 run 后实际 legacy cost/credit 记录，不将28格当D04成本证明。

## 4. 范围

上述证据缺口与停止条件只针对 P1 固定 320归档/D M8链/P1 固定前态与单边候选域；不推出所有可能机器状态/历史不可实现，也不把局部 W 关系或预注册包当作机器能力/Stage9/10验收。D 独立审计与 A 最终裁决决定是否批准单边有界原生测试；未经批准不执行。
