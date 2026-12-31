# L1 报告：现有 92 格材料承载 `(P,Z,R)` 的精确容量界与合成独立消费者-下游生产原型

- 任务：`L1_AGGREGATE_SIDE_OBSERVATION_CONSUMER_CONSTRUCTION_AND_DOWNSTREAM_FUNCTION`
- 角色：C 机器/实验分析（B 数学文档同轮；Codex 工件）
- 输入提交：`main` `4045cb95b51b28655a33de72daf6415d9983aadc`（A 开启 `918eed6f8c46ef751992cb4b922423469d674a0e`）
- 交付目录：`artifacts/L1_AGGREGATE_SIDE_OBSERVATION_CONSUMER_CONSTRUCTION/`
  - `l1_consumer_checker.py` SHA256 `97b146ea666fc6f612c4c7e26177fed6478d4226539aba92c4a0eb91e9d1d177`
  - `l1_result.json` SHA256 `d38a29c9472530fa1d56bafc2f204f588a9c7de6e2fc37ff3ad8ae291801bf4a`
  - `test_l1_consumer.py` SHA256 `20c56b07882d176777210a03511e2ecac188c98c87ef5bc25b7c7c1e4866ac3c`
  - `K1_CONTRACT.md` SHA256 `3226d713ee0203dee4b6cf0ae5070ae93d4c5d6cabbdd68672561a26b2678bc5`
- 数学文档：`mathematics/L1_AGGREGATE_SIDE_OBSERVATION_MATERIAL_CONSUMER_AND_CAPACITY_BOUND.md`
- 状态：`L1_MATERIAL_CONSUMER_PROTOTYPE_AND_CAPACITY_BOUND_DELIVERED`（仅表示零原生合成原型与有界资源/工程分析交付；非自然运行、非整机科学验收、非 D 独立审计/A 裁决）。

## 1. 执行边界与实际动作

实际执行仅：
1. `python3 -I artifacts/L1_AGGREGATE_SIDE_OBSERVATION_CONSUMER_CONSTRUCTION/test_l1_consumer.py` → `L1_TESTS_PASS`；
2. `python3 -I artifacts/L1_AGGREGATE_SIDE_OBSERVATION_CONSUMER_CONSTRUCTION/l1_consumer_checker.py` 生成 `l1_result.json`；
3. 仓库契约检查通过。

`natural_run=false`、`ready_to_run=false`、`new_whole_machine_candidate=false`、`native_step_calls=0`、`fixed_archive_replay_steps=0`；使用 54 个合成合法冻结夹具叠加（2 个抵消 R × 27 源系数变化），全部显式标为 **synthetic / non-natural**。未调用 `u1r.step`/M8 candidate step；未改冻结基座/旧证据/A 专属 `CURRENT.md`、`HANDOFF.md`、manifest、`PROJECT_MAP.md`；未触碰未跟踪目录 `uh2_i08_v8_target_fixture_g8zr8pk8/`。

## 2. 证据门禁（延续 K1 内嵌修复）

`l1_result.json:evidence_gate`：
- 37 项文件 pins 全部精确 SHA256 通过（D K1 审计/校验/结果/SUMS、K1 checker/result/test/contract、M1–M8 16 个审计+结果文件、D F1/F2/G1/H1/J1 等及固定 M8 源码）。
- 空证据根拒绝、无关文本同路径替换审计文件拒绝；缺失归档返回结构化 `archive_missing` FAIL 而非异常；继承 K1 严格 JSON/重复键/NaN/Inf、D H1 11 非法状态变异/额外类型变异/冻结 `HistoryWorld.restore` 合法全控通过。
- 合成原型 checkpoint 严格往返一致；54/54 夹具合法；侧块缺失、R 改值、P 改值三组负控均被消费者校验拒绝。

## 3. 现有 M8 as-is 材料事实与精确资源界

### 3.1 as-is 事实
- **P**：形成阶段写入 signed unit p1..3，实际可读材料。
- **Z=x+2y**：仅形成阶段临时量 `ysum` 及事件 `payload_ysum`；M8 formation fields 不写 Z 到材料（固定源码 SHA `7fe42daf…`；D K1 一致），不是已安装可持续保持材料。
- **R**：`runtime_operand` 从 token、after row1 材料 92 格、history row1 92 格、after tick 重算，是运行时/事件量；重算需 **184** 次材料/历史格扫描（另 token/tick）；M8 `cost_items` 未单独计价。
- source products 写在 unit product 格，下一拍 production 覆写；当前 M8 无读取 `P,Z,R` 并改变下游生产的独立消费者。

### 3.2 有限布局/容量结论（非一般 92 格扩张结论）
- 7 个非重叠 signed units（对齐 base ∈ {0,4,…,80}，span12）共 **36** 种布局；仅 **1** 种不与 org markers 84..89 重叠：canonical `[0,12,24,36,48,60,72]`，其外仅剩 `[90,91]` 两格（2 trits=9 状态 < Z 所需 27 状态/3 trits，也不足以同时容纳 Z+R）。
- 其余 **35** 种 7-unit 布局均与 markers 84..89 重叠，且全部覆盖某 unit 的 product 格；形成阶段 production 后写 markers 会覆写输出，不能一般保持旧 production/feedback 功能。
- 在现有布局中显式放 9 格侧块 `72..80`（或最小 6 格 Z/R 块 `72..77`）后，功能性 unit 最大容量从 7 降到 **6**（最大可用 bases `[0,12,24,36,48,60]`）。若要在保留满 7-unit 旧容量的同时持久存 Z/R，必须改 unit span/对齐/markers/布局/优先级至少一项；现有2空闲格不够。这是当前固定布局/规则下的精确资源代价，不是“必须扩 92 格”的唯一结论，也不外推所有重设计不可能。

## 4. 合成合法夹具上的具体材料消费者-下游生产原型

原型（`l1_consumer_checker.py`，`prototype` 字段）使用现有 92 格材料中的显式侧块：
- `P=72..74`，`Z=75..77`，`R=78..80`（共9格；侧块不是事件/隐藏变量，消费者与写者都显式按该候选区读写）。
- 在用 M8 冻结行拓扑构造的合成合法 `HistoryWorld`（tick2→3、token/history/材料 sum 使 M8 纯 `runtime_operand` 实际得到 `R=(2,0,0)` 或 `(1,0,0)`）中，写两个 source signed units（base0,12）与 formed signed unit（base24 P，product 保持 HOLE），更新 org markers；形成侧写实际 P,Z,R 到侧块。
- 独立消费者读侧块 P,Z,R，用 D K1 公式 `s=P-Z-c(R)`、`q=A_R s+2d(R)=x+y`、`y=Z-q`、`x=q-y` 恢复两源产品；校验 P 匹配某 recognized unit 规则系数，且恢复无序产品对匹配材料完整 source product 格；失败即拒绝。校验通过后用 M8 既有 `find_blank_span` 结构找空白对齐 unit span（夹具为 base36），以 `q=x+y` 写入 signed downstream unit（p/f/check），更新 org markers；下游用冻结 M8 `eval_rule((1,q),R)` 产生产品。

54 个夹具结果（R=(2,0,0) 固定 b=(1,1,1) 遍历 a；R=(1,0,0) 固定 a=(1,1,1) 遍历 b）：
- 每 R 27/27 夹具 `all_ok=true`；`distinct_P=1`（完全抵消）；`distinct_Z=27`；`distinct_q=x+y=27`；`distinct_downstream_product=27`；P-only 对照 `eval_rule((1,P),R)` 下游输出 `distinct=1`。
- 54/54：`state_legal=true`、`checkpoint_roundtrip=true`、旧 units 0,12,24 的 p/f/check/product 格不变（仅 org markers 4 格更新）、旧 units 仍识别、下游 base36 识别（识别集 `[0,12,24,36]`）。
- 负控：缺 Z 置 HOLE→`side_block_incomplete_HOLE`；R 改一值或 P 改一值→`side_block_validation_failed`；均不写下游。

**成本（抽象材料操作，非 D04）**：每夹具 9 侧块写 + 9 消费者侧块读 + 6 source product 校验读 + 9 downstream unit 写 + 4 marker 更新 = **37** 次显式材料读/写（不含结构扫描）；若 R 不存而重算另需 184 次扫描；M8 D04 word-level/信用闭合未完成，不能把37当已闭合成本。

## 5. 旧功能、容量与边界

- **旧 units 局部保持**：合成夹具中既有 units 的 p/f/check/product 材料未变，仍被识别，production 公式 `eval_rule` 不变；新增 downstream unit 是正常 signed M8 unit，可进入既有 production/feedback 规则。
- **明确未完成/代价**：
  1. 侧块占用 `72..80` 使满 7-unit 容量降为 6；满旧容量与新侧观测未同时保持。
  2. 侧块在一般合法状态可能被旧 accepted material write 覆写；M8 旧足迹优先下尚无持久化/版本/仲裁/恢复保证，本合成夹具 protected 为空只验证局部材料关系。
  3. 合成夹具非自然历史、非合法自然前像可达性；未运行 M8/native step；只验证单步消费者写下游 signed unit 及冻结 `eval_rule` 下游 product，未证明多拍递归/任意状态/推理继承。
  4. 未通过 D04 成本/信用闭合；R 重算扫描未在 M8 计价；侧块写入/读取/校验/开发者成本需在真实候选显式计入。
  5. 不把 P-only 反证/合成原型外推自然动力学或 Stage9/10；不声称 92 格必须扩。

## 6. 结论与后续

- L1 交付了：(a) current M8 as-is 的 P/Z/R 材料事实与无独立消费者事实；(b) 现有 92 格布局的精确容量界（canonical7仅2空闲格，非canonical7产品被markers覆盖，侧块使容量7→6，R重算184扫描）；(c) 现有92格内显式侧块 `72..80` 的合成合法夹具原型：真实材料 P,Z,R、独立消费者校验/恢复、signed downstream unit 与 27/27 源贡献保持，且 P-only 对照常数；(d) 旧 units 局部保持与明确未解决代价。
- 这是**有界合成原型 + 资源界**，不是整机自然候选；无 `READY_TO_RUN`、无 M9/H2/Stage9/10/D04。若 A 决定将侧块原型升级为真实候选或要求满7-unit容量同时保持，须另行授权精确候选提交、完整合法前像、固定预算/停止条件及仲裁/版本/成本设计；否则候选路线在当前 layout/cost 限制下停止于已记录的有界资源边界。
- 待 D 独立审计、A 最终裁决；本报告不代替审计或验收。
