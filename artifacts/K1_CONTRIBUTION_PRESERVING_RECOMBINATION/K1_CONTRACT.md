# K1 贡献保持组合关系与真实消费者因果：分析契约

- 任务：`K1_CONTRIBUTION_PRESERVING_RECOMBINATION_REALIZABILITY_AND_CONSUMER_CAUSALITY`
- 角色：B 数学 + C 机器/实验分析 + Codex 工件（`artifacts/K1_CONTRIBUTION_PRESERVING_RECOMBINATION/`）
- 输入基线：`main` `6ca60bec75580ab9e79df766dadbb76e2e24ae08`（A K1 授权绑定提交；A 开启决议 `e8ae39d63f0c71a49c8b354910a66900903caf6d`）
- 冻结输入：`bases/U1-R/src/u1r/`、D M1–M8/F1/F2/G1/H1/J1 审计与结果文件、`artifacts/U1_R_G1/world.jsonl.gz`、M8 源码 `artifacts/M8_MINIMAL_UNIT_WHOLE_COMPOSITION/m8_candidate.py`（SHA256 `7fe42daf6385034915a2b37033641b5f487115edcd0f8c4078ace8e9e6445282`，git blob `65b4558367ee412b437b9eff155e55bcaafaf2e1`）
- 交付类型：固定证据零新步可达性判别 + 有界 `P`-only 消费者严格条件反证 + 形式侧信息必要性 + 内嵌工程门禁；**不是**新机器候选，不改冻结基座，不写 `CURRENT/HANDOFF/manifest/PROJECT_MAP`。
- 运行边界：`native_step_calls=0`、`fixed_archive_replay_steps=0`、`natural_run=false`、`ready_to_run=false`、`new_machine_candidate=false`。仅读取归档纯数据与做 F₃ 代数枚举；不调用 `u1r.step`/`advance`，不启动自然计算，不复用旧预算，不建立 M9/H2/Stage9/10/D04。

## 交付文件

- `k1_contribution_checker.py`：固定输入门禁、严格 JSON/状态控制、纯数据归档 R 复算、M8 条件代数、消费者观测性、D J1 交叉核对。
- `test_k1_contribution.py`：断言与负控测试。
- `k1_result.json`：完整机器可读结果（严格 JSON，无 NaN/Infinity）。
- 数学文档：`mathematics/K1_CONTRIBUTION_PRESERVING_RECOMBINATION_AND_CONSUMER_CAUSALITY.md`。
- 任务报告：`science/Q-GAP13-5_UH2_CONTINUOUS/K1_CONTRIBUTION_PRESERVING_RECOMBINATION_REPORT.md`。

## 契约要求与验收

1. **可达性判别（已有原件、零新 step）**：以归档 `history`、归档后态材料与 tick、token，按 M8 `runtime_operand` 公式计算 320 条归档 legacy 转移的 `R`；核对 `R=(2,0,0)/(1,0,0)` 是否出现；核对 M8 九步链现有双源形成事件及链内 `runtime_operand` 是否包含抵消 R。区分「运行时条件出现」和「合法 M8 双源形成/真实消费者可达」；缺证记录缺口，不自行运行。
2. **完整形成公式与核**：以 D M8 源码固定公式 `x=A_R a+d(R), y=A_R b+d(R), P=x+2y+a+b+c(R)=(A_R+I)a+(2A_R+I)b+c'(R)` 复算 27 R × 729 系数对 = 19,683 组，核对 D J1 条件域分组、两个完全抵消条件及 8748/8748 产品单项敏感 / 给定 P+x 恢复 y 729/729（限定为固定系数的产品单项映射）。同时给出源系数核 `A_R+I`/`2A_R+I` 的秩分类。
3. **贡献保持形式定义与具体严格结论**：区分产品单项敏感、源系数敏感、联合保留、完整功能贡献；在精确有界域内证明 `P`-only 下游消费者在 R=(2,0,0)/(1,0,0) 对抵消源的系数/产品贡献为零；列出必须改变的具体关系/载体/消费者语义（C1–C4）。不外推一般开放演化不可能；不把形式侧信息当成已安装/免费/已有真实消费者。
4. **内嵌工程门禁（不另开门禁轮）**：M1–M8 每一阶段均绑定实际审计文件+结果文件存在、非空与精确 SHA256；无关文本替换/空目录/缺失均 FAIL；归档缺失/空/无关内容返回结构化 FAIL 而非未捕获异常；严格 JSON 拒绝重复键/NaN/Infinity；F₃ 状态 11 项 D H1 非法变异+额外类型变异+冻结恢复合法全控。固定证据 pins 见 `k1_result.json` 的 `evidence_gate`。
5. **继承与停止**：不改旧证据/冻结基座；旧有效功能/贡献由只读分析保持未改；未来真实贡献保持扩展须在扩展继承域保持旧有效功能/贡献，允许新轨迹/观测，不要求全旧轨迹相等；不调权重/加长规则词/扩 92 格/加槽/标签/缓存/免费侧信息。若需补根前像/形成事件或安装真实消费者关系，回 A 单独授权，不以本分析冒充 M9/H2/READY。

## 状态

通过固定证据零新步分析/反证/工程门禁后状态为
`K1_CONDITIONAL_REFUTATION_AND_REACHABILITY_GAP_DELIVERED`；
该状态只表示 K1 有界分析交付，不表示自然可达性已判定、未安装机器候选、不是 D 独立审计或 A 最终裁决。
