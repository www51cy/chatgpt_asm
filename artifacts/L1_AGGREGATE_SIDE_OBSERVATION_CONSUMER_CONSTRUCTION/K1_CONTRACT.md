# L1 聚合侧观测材料与真实消费者-后继功能构造：契约与交付边界

- 任务：`L1_AGGREGATE_SIDE_OBSERVATION_CONSUMER_CONSTRUCTION_AND_DOWNSTREAM_FUNCTION`
- 角色：B 数学 + C 机器/实验分析 + Codex 工件（`artifacts/L1_AGGREGATE_SIDE_OBSERVATION_CONSUMER_CONSTRUCTION/`）
- 输入基线：`main` `4045cb95b51b28655a33de72daf6415d9983aadc`（A 授权绑定；开启 `918eed6f8c46ef751992cb4b922423469d674a0e`）
- 冻结输入：`bases/U1-R/src/u1r/`、固定 M8 源码（SHA256 `7fe42daf6385034915a2b37033641b5f487115edcd0f8c4078ace8e9e6445282`）、K1/D-K1/M1–M8/F1/F2/G1/H1/J1 原件与归档；37 项 pins 均按精确文件 SHA256 绑定，见 `l1_result.json:evidence_gate.pins`。
- 运行边界：`natural_run=false`、`ready_to_run=false`、`new_whole_machine_candidate=false`、`native_step_calls=0`、`fixed_archive_replay_steps=0`；使用 54 个**合成冻结合法夹具叠加**（27×2 个 R=(2,0,0)/(1,0,0) 来源系数变化）演示原型，非自然历史/非自然可达。未调用 `u1r.step`、M8 candidate step 或任何新机器原生转移；未改冻结基座/CURRENT/HANDOFF/manifest/PROJECT_MAP；未触碰未跟踪目录 `uh2_i08_v8_target_fixture_g8zr8pk8/`。

## 交付文件

- `l1_consumer_checker.py`：固定证据/状态门禁、现有 M8 材料与布局资源分析、合成合法夹具、P/Z/R 侧块写读与独立消费者原型、严格负控/测试。
- `test_l1_consumer.py`：断言测试；`python3 -I` 运行返回 `L1_TESTS_PASS`。
- `l1_result.json`：完整机器可读结果（严格 JSON，无 NaN/Infinity）。

## 核心契约结论

1. **现有 M8 as-is**：P 写入 signed unit 的 p 系数格，是材料；Z=x+2y 仅形成时临时变量/事件字段，未写入材料；R 为候选法则根据 token/材料/H/ tick 重算的运行时量，不是材料格；source product 格在每次 production 被覆写；当前 M8 无读取 P,Z,R 的真实独立下游消费者。
2. **精确有界资源结论**：当前 row1 每行 92 个材料格。7 个非重叠 M8 unit 布局共 36 种；仅 canonical `[0,12,24,36,48,60,72]` 不与 org markers `84..89` 重叠，其外仅剩 `90,91` 两格（2 trits=9 状态 < Z 所需 27 状态/3 trits）；其余 35 种 7-unit 布局均使 markers 覆盖某 unit 的 product 格，markers 在形成阶段写回会覆盖 production 输出，不能一般保持旧 production/feedback 功能。保留 9 格侧块（或最小 6 格 Z/R 侧块）会使功能性 unit 容量从 7 降到 6（可用 bases `0..60`）。这是当前布局/span/marker/优先级约束的有界资源结论，不是一般 92 格扩张结论，也不是所有重新设计关系的普遍不可能性。
3. **具体合成原型**：以现有 92 格中 `72..80` 九格作为显式侧块（P=`72..74`, Z=`75..77`, R=`78..80`），在合成合法冻结 `HistoryWorld` 夹具中写入 P,Z,R；独立消费者读取侧块，以 D K1 公式恢复 x,y，并对材料 source product 与 P 作完整性校验；通过后以 `q=x+y` 写 signed downstream unit（现有空白 unit span 36..47），更新 org markers；下游按冻结 M8 `eval_rule` 产生 product。对 R=(2,0,0) 固定第二源与 R=(1,0,0) 固定第一源各遍历 27 个系数：`distinct_P=1`、`distinct_Z=27`、`distinct_q=27`、`distinct_downstream_product=27`、`distinct_downstream_P_only=1`；54/54 夹具合法、旧 unit p/f/check/product 不变（仅 markers 更新）、旧 unit 保持识别、下游 unit 识别、checkpoint 往返一致、侧块缺失/损坏/校验失败均拒绝。
4. **成本/边界**：逆算显式材料访问 `9` 侧块写 + `9` 消费者侧块读 + `6` source product 校验读 + `9` downstream unit 写 + `4` marker 变更为 **37 次/夹具**（抽象材料操作计数，非 D04 word-level/credit 闭合）；若 R 不存材料而重算，需 `184` 次材料/H 单元扫描（另加 token/tick），且 M8 当前 `cost_items` 未对此单独计价。侧块在一般合法状态中可能被旧 accepted material write 覆写，M8 旧足迹优先下尚无持久化/版本/仲裁保证；容量 7→6 是明确代价；没有完整旧容量继承或自然可达性证明。若要把原型升级为真实候选/原生验证，须另交精确候选提交、完整状态/合法前像、固定预算/停止条件并单独请求授权。
5. **状态**：`L1_MATERIAL_CONSUMER_PROTOTYPE_AND_CAPACITY_BOUND_DELIVERED` 仅表示上述零原生合成原型与有界资源分析交付，不是整机科学验收、不是 READY_TO_RUN、不外推 Stage9/10/D04 或自然历史。
