# D 独立审计 · U1-R 关系表达、竞争资格与真实 GATE 形成候选

- 角色：D（独立审计，非 A）
- 受审提交：`6aba104a24d3d329bc41c96b2a1c88a09ff9a1fe`（候选形成提交）
- 审计绑定 HEAD：`d33c8bf28e660f266978ca5e5dac912d2c087fde`（分支 `engineering/e1-e2-u1-matrix-contract`；`f2cf14fb` D 的 I08 EOF 审计与 HEAD A 对 CURRENT 的记录未改动 U1-R 源码、U1_R_UNIFIED 形成证据或冻结基座）
- 受审范围：仅 U1-R 形成候选工程路径与已提交证据复审；不包含自然运行、自然准入、科学阶段 9b/10 或冻结原件变更。

## 结论

**PASS（限定：仅 U1-R 形成候选工程与证据复审）。**

允许进入下一步 A 侧 D04 完整控制/资源成本精化；不需因本审计回退候选。本 PASS 不签：自然运行/自然开局授权、公开默认法则替换、9b/10、改变 U1/L567/I08 冻结基座或原件；也不等于 D04 完整物理成本/Q/独立谱系前像已经验收。

## 1. 已核验事实与命令

### 1.1 提交、改动范围与哈希绑定（FACT）

- `git rev-parse HEAD` → `d33c8bf28e660f266978ca5e5dac912d2c087fde`；`git status --short` 审计开始时为空。
- `git diff --stat a353bdef..6aba104a`：仅新增形成候选源码/测试/证据，修改 `CURRENT.md`、`artifacts/U1_R_UNIFIED/HANDOFF.md`、`bases/U1-R/README.md`、`bases/U1-R/src/u1r/{relations.py,transition.py}`；未改动任何旧 `artifacts/` 原件。
- `git diff --stat a353bdef..HEAD -- bases/U1 bases/L567 bases/I08` 为空；冻结 U1/L567/I08 未被本轮触碰。HEAD 相对 `6aba104a` 仅改 `CURRENT.md` 与 `science/D09_I08_ORIGIN144_EOF/*`，未改 `bases/U1-R` 或形成证据。
- `git diff --stat 6aba104a..HEAD` 与 `git ls-tree HEAD bases/U1-R/src` 确认：唯一 U1-R 当前源码为 `bases/U1-R/src/u1r/`；legacy `R0/R1/g0a/g1` 不在受版本控制树中。
- `sha256sum -c artifacts/U1_R_UNIFIED/FORMATION_SHA256SUMS`：17 个普通文件全部 `OK`；6 条 raw `.jsonl` 项按 AGENTS 第10条解压同名 `.jsonl.gz` 后逐条 SHA256 核对，**23/23 OK**（manifest 中 raw 列原名，repo 中为无损单文件 gzip；解压内容哈希一致）。

### 1.2 源码是否仅私有形成路径，公开默认 `u1r.step` 是否保持（FACT）

- `u1r/relations.py`：`_compose_derived(rows,rels,t,*,permit=None)` 仅新增默认 `None` 的可选提交资格过滤器；`permit is None` 时与原逻辑一致。
- `u1r/transition.py`：
  - 新增常量 `FORMATION_PER_OFFER=128`（注释明确 “Candidate-only abstract credit reservation. Not a D04 word-level cost proof.”）；
  - 新增 `_decoded_expression`、`_formation_permit`；
  - `evolve_history` 仅新增默认 `formation_trial=False` 的 keyword 参数；该参数为真时（a）`compare_cost += 128*len(rels)`；（b）调用 `_compose_derived(..., permit=...)`。`consumed_trial and formation_trial` 互斥拒绝；默认分支调用 `_compose_derived(X,eligible,t)` 不变。
- `u1r/__init__.py` 的公开 `step(w,reverse=False)` 仍调用 `evolve_history(w,reverse)`，未传 `formation_trial=True`；`advance_state` 亦未传。`state.py/physics.py/resources.py/observe.py/continuity.py/journal.py` 未在本提交修改。
- 默认回归：`python3 -I bases/U1-R/tests/verify_unified.py` 输出与 `artifacts/U1_R_UNIFIED/result.json` **逐字节一致**（SHA256 `a9bd6e81eed4c19dd36a82c2cfb1418f8abc5e3505bd0f3b22eb25f9b2af823d`）：G0/G1 各 320 拍事件/状态/恢复/逆序/观察非干扰全等，46 原历史回置干预、320 history-reset + 46 = 366 因果回归保持，EOF/非法历史负控保持。
- 身份边界：`component_ids()` 对当前候选源码给出 `transition_sources=58f5a88b28eb1c8327822b64907aa77f531b57b0e1cdbdb5ffe88cc327ad5592`、`v2_implementation=3e4a096961fdeb6c7a500380c85117a505d90235a890ee0485b3dd430e7a69cf`；较输入 `a353bdef` 的 `e22b38e9…/101bc013…` 改变。`FORMATION_RESULT.md` 已明确声明核心实施 ID 变化、v1 事件/格式不变、旧收据/数据库按原精确源复算、不跨版本确认；私有试验不作默认 continuity 收据签发路径。此点与默认“事件语义不变”不冲突，但 HANDOFF 中“候选身份独立于默认收据”措辞易生歧义，建议后续写清“v2 实施身份随源码固定而改变”。

### 1.3 本地复算：40×8 筛选、留出、600 拍集成、因果、旧回归（FACT）

所有命令均无联网、无自然根/自然词带、无新自然运行、无修改原件/源码。

1. `python3 -I bases/U1-R/tests/verify_expression_formation.py`
   - 与已提交 `expression_formation_result.json` 比较：`archive_sha256`、`boundary`、`checks`、`decoder_words/classes`、`prior_loss_sources`、`arms`、`windows` **全部一致**；仅 `component_ids` 由输入提交 `a353bdef` 源码身份 `e22b38e9…` 变为当前候选源码 `58f5a88b…`（输出语义未变）。
   - `checks`：默认基线事件精确 320、候选逆枚举 1280、检查点恢复 1280、旧 literal 事件精确 320。
   - 40×8 结果与报告表格一致（旧首填 19，旧统一 LIVE 0）：literal 保 16/增 3/LIVE 10；decoded 保 16/增 6/LIVE 1；gate 保 17/增 2/LIVE 10；both 保 17/增 5/LIVE 1，全部 `REJECT`。

2. `python3 -I bases/U1-R/tests/verify_expression_reservation.py`（三 reserve 臂）与 `... --revival /tmp/revival_recheck_world.gz`
   - 三臂输出除 `component_ids` 外全字段吻合原 `expression_reservation_result.json`：literal_reserve 保 16/增 2/LIVE 10；gate_reserve 保 17/增 1/LIVE 10；both_reserve 保 18/增 1/LIVE 2，均 `REJECT`。
   - revival 输出除 `component_ids` 外全字段吻合 `expression_revival_result.json`：`both_reserve_revival` 保 **19/19**、增 1、统一 LIVE **0→2**，`status=LIMITED_SCREEN_PASS`；`matched_prior_causality={interventions:46, old_effect_lost_retained:46, old_firstfill_lost_retained:46}`。生成 raw gzip 解压后 SHA256=`fb4ece2a…27fa37` 与 `FORMATION_SHA256SUMS` 列值一致。

3. 留出验证：从固定数据提交 `493d6e8015536c65fffbd2505391e71cd0be3d91` 的本地 Git 对象按 `artifacts/U1_R_R0/source_pins.json` 的 `object_prefix` 取出 20 个对象到 `/tmp/u1r_source_pins`（逐对象 `size` 与 `sha256` 核对通过，未写入仓库），执行 `python3 -I bases/U1-R/tests/verify_expression_holdout.py /tmp/u1r_source_pins /tmp/holdout_world.gz`。
   - 输出除 `component_ids` 外与 `expression_holdout_result.json` 全部一致：`data_commit`、`source_pins`、`checks`（5440 原生记录认证、40 旧根身份、280 候选逆序+恢复）、`status=LIMITED_HOLDOUT_PASS`、`total`（旧 18/新 19/lost 0/gained 1/unified_live 0→2）、40 窗口明细均一致。
   - raw gzip 解压 SHA256=`15fa03eaff52ea8225d9fd9f45ae76c754ce413e85e67a0f564d164089945eda` 与清单一致。
   - 从 raw 独立重算 per-window 首填签名：旧 18、新 19、lost 0、gained 1、unified LIVE 0→2，与提交结果一致；新增签名为 `(362,1,1,0,0)`。

4. 同内核 `formation_trial` 600 拍集成：`python3 -I bases/U1-R/tests/verify_formation_integration.py /tmp/u1r_source_pins /tmp/integration_world.gz`
   - 输出**含 `component_ids` 在内全部字段**与 `formation_integration_result.json` 一致：
     - `actual_trial_ticks=600`、`screen_semantics_exact=600`、`credit_reject=0`、`conditional_grant_rejected=1`；
     - `formation_credit_reserved=330240`（= 128 × 每拍 offered 数总和），`max_fee=4480`（screen）/`4352`（holdout）；
     - screen：base 19→cand 20、lost 0、gained 1、unified LIVE 0→2；holdout：base 18→cand 19、lost 0、gained 1、unified LIVE 0→2；合计保旧 37、增 2；
     - `matched_interventions=46`、`positive_effect_interventions=24`、`old_effects_lost=33`、`positive_firstfill_interventions=1`。
   - raw gzip 解压 SHA256=`6e9cd98b0cdb761d6b71c3f2de7a488bf2da12944652054351d5c890e99bb0e0` 与清单一致；600 行（screen 320 + holdout 280）逐拍事件与关闭筛选语义字段一致；另用 `/tmp` 独立脚本重跑 screen 320 拍 `real()`，逐拍事件与已提交 raw 全等。
   - 从 `artifacts/U1_R_G1/world.jsonl.gz` 独立统计历史回置：46 项中非空 `effect_lost` 24 项、合计 33 条；非空 `firstfill_lost` 1 项、1 条；空 `effect_lost` 22 项、空 `firstfill_lost` 45 项，与报告“非空明确计数”一致。

5. 新增首填因果：`python3 -I bases/U1-R/tests/verify_formation_new_causality.py /tmp/u1r_source_pins /tmp/causality_world.gz`
   - 输出**含 `component_ids` 在内全部字段**与 `formation_causality_result.json` 一致：2 例，每例 `gains_verified/source_loss/supply_loss/restoration=1`，总计 2；raw 解压 SHA256=`6a964868cc4f3e6899a54d536ee618efb1fa1d6cf72cb482fd6a9c619c0930e1` 与清单一致。
   - 另在 `/tmp` 独立重演 screen 例 355：唯一生产者 `(actor=0, address=56, WRITE word=(0,2,0,0))`，写入 `((1,M+0),2)`；真实 GATE 为 `(0,57,0,2)`；撤除该门写后首填消失；R0 供值 2→0 后签名消失/变 `[[1,0,0]]`；原前界恢复首填 `[[1,0,2]]` 且检查点/重演未变；与已提交 `formation_causality_world.jsonl.gz` screen 行吻合。
   - holdout 例 362 提交记录为 `source_withdrawal=earlier_word_restoration`（恢复到 screen 切点实际观察的门写前字 `0000`），不是同一前界即时门写撤除；报告第5节已如实如此表述，未伪称即时门写撤除。

6. 继承回归：
   - `python3 -I bases/U1-R/tests/verify_remaining.py`：与 `formation_prior_regression.json` 的 `checks`、`trial`、`boundary`、`input_commit`、`component_ids` 全部一致。
   - `python3 -I bases/U1-R/tests/verify_anchor_events.py`：与 `formation_anchor_regression.json` 的 `checks`（`event_exact=320`、`fast_recovered=80`、`full_recomputed=640` 等）、`journal_source`、`max_event_bytes`、`max_anchor_bytes` 一致；仅墙钟耗时字段不同（属实测计时，不作物理量）。
   - `python3 -I bases/U1-R/tests/verify_single_engine.py`：冷启动 canonical replay 320 拍/恢复 320、隔离源码子进程检查均先通过；随后因本工作树存在**未跟踪且被忽略**的遗留 `bases/U1-R/src/{g0a,g1,g2}/__pycache__/` 目录，触发脚本第74行 `removed_paths` 存在性断言失败。受版本控制树中无 `g0a/g1/g2` 源文件（`git ls-tree HEAD bases/U1-R/src` 仅 `u1r`）；该失败是本地运行环境遗留，不是受审提交源码违规。干净 checkout 下该清理断言应通过（历史 `formation_regression.json` 记录 `legacy_paths_absent`）。

### 1.4 声明与报告逐项对照（FACT）

- 报告表格、`FORMATION_RESULT.md` 文字、HANDOFF 第59—66段与上述本地复算一致：7 个负臂、最终候选、留出、600 拍、信用预留、46 回置、2 新增首填、三相因果、默认回归保持均可本地复算。
- 新增首填来源核实：screen 签名 `(355,1,1,0,2)` 与 holdout `(362,1,1,0,0)` 来自同一原生段 `store/writer/segments/000000005985-000000006256.jsonl.gz` 的不同边界 `6001` 与 `6137`，同一生产者 `(0,56)`、同一源字 `(0,2,0,0)`；报告明确声明“不是独立谱系/广泛提升”，未将其拼成连续自然历史。
- 无指定保护核实：`_formation_permit` 仅包含四类结构条件（同 epoch 下字保持于 H/B；按实际 `derive` 分支的有效解码选择相同；真实 GATE 改变本拍字且 INPUT 字等于 B 字；真实 GATE 改程序格使 actor STOPPED→LIVE 后该 actor 全部已激活无竞争关系）；不含特定操作码/地址/UID/HALT 保护或回放特判。`_decoded_expression` 的忽略参数字段与 `relations.derive` 实际分支一致（READ/ALLOC/SEAL/HALT 不用 arg；WRITE 用奇偶；控制用 arg%3；LOAD 用完整 arg）。竞争仍在提交资格之前对全部已激活请求计算（`_compose_derived` 先求 conflict 再 permit）。
- 未声明资源结论核实：`resources.py` 自述 “NOT full physical cost/stock refinement”；`transition.py` 注释明确 128 为候选抽象预留；`FORMATION_RESULT.md` 明确“不是完整 D04 最坏微动作/工作区证明”，并将 P1/R1、BRANCH/JUMP、完整实际消费微读端、D04 非算术费用/物理 scratch、不同谱系前像列为 OPEN。未越界。

## 2. 残余、限制与需补强事项（不改变上述限定 PASS，但必须保留）

1. **D04 完整控制/资源成本尚未闭合（OPEN）**。现有 `128 × offered` 只是候选工程预留，不是固定 D04 控制微程序/字级成本推导。完整精化至少需要：
   - 固定并绑定实际控制算法/微程序版本的源码身份，逐项计量关系推导、`_decoded_expression` 归一化、GATE 形成判定、提交资格/恢复判定、冲突集合、排序、原子合成、`legal()`/Q 守卫的实际非算术控制操作与读写/工作区（scratch）占用；
   - 给出对所有合法输入/关系数的最坏上界及与固定 `GRANT=53248` 的一致性证明或经授权的新包络裁决；不得静默改常数或把抽象预留当作已证物理成本；
   - 明确拒绝/未提交/冲突关系是否仍消耗控制成本及如何计费（当前试验对每个 offered 关系统一收费，需由真实控制路径证明保守或修正）；
   - 与 SHA48 算术 3889 条已计费用分账、共同满足固定预算；现有低 GRANT 负控仅证明会在 `base+fixed` 以下拒绝，因该阈值本身低于含 compare 成本的任意拍，**并未单独隔离 128 费用边界**，后续应补边界负控。
2. **完整 Q 与消费闭合仍 OPEN**：报告未宣称完整 Q、完整实际消费微读端、P1/R1、BRANCH/JUMP 已完成；维持 OPEN 正确。
3. **不同历史谱系前像未验证**：全部证据来自固定 20 原生段的固定切点（训练前窗口与同段第9 FINISH 后时空切点）；两个新增首填同一原生段，不可外推独立谱系/普遍活性/功能积累。后续正式法则前需要独立历史谱系或前像检验，当前报告边界诚实。
4. **证据来源绑定注记**：`expression_formation_result.json`、`expression_reservation_result.json`、`expression_revival_result.json`、`expression_holdout_result.json` 内 `component_ids.transition_sources` 仍绑定输入提交 `a353bdef`（`e22b38e9…`）；在候选源码上复算除该字段外全部吻合，且 `formation_integration_result.json` / `formation_causality_result.json` 的 600/2 拍已验证候选私有路径 `formation_trial` 与关闭筛选语义逐字段等价并绑定 `58f5a88b…`。建议后续在证据索引注明“筛选 JSON 绑定输入源码，候选复现以集成/因果结果和本审计为准”。
5. **时序预注册不可由 Git 独立证明**：记录预处理/“第三且最后”筛选及 holdout 协议的 HANDOFF 文本是在结果提交 `6aba104a` 中与结果一并新增，输入提交 `a353bdef` 中尚不存在。所有负臂、固定数据和结果可复算，且未见按切点调参；但审计只能标 REPORTED/事后记录，不能把它当作事前已提交预注册的时间证明。后续若要求严格时序预注册，应单独先提交协议再运行。
6. **因果 holdout 反事实类型较弱**：holdout 例的 source withdrawal 是恢复到先前切点观察的门写前字，不是同一前界即时门写撤除；报告已如实标注 `earlier_word_restoration`。作为匹配反事实可接受，但不能等同于即时 GATE 撤除。
7. **本地环境残留**：审计时工作树存在未跟踪 ignored `bases/U1-R/src/{g0a,g1,g2}/__pycache__/`，导致 `verify_single_engine.py` 清理断言在本地失败；受版本控制源码清单无 legacy 目录，建议后续清理本地缓存或让脚本只检查受控路径（这是审计环境注记，不是候选缺陷）。

## 3. 下一步裁决与不签范围

- **允许进入下一步 A 侧 D04 完整控制/资源成本精化**：候选固定不再按窗口手调；将本 600 拍/留出/因果证据作为工程候选基线，补 D04 成本/Q/谱系前像验证。
- **本 D 报告明确不签**：
  - 不签自然运行/自然开局授权，不签任何新自然 step/fetch/恢复或把本工程切点拼接为自然历史；
  - 不签公开默认 `u1r.step` 法则替换、不签将 `formation_trial` 提升为公开物理；
  - 不签科学阶段 9b/10 或跨代功能积累结论；
  - 不签修改 U1/L567/I08 冻结基座或任何历史原件；
  - 不签 D04 完整物理成本/资源/完整 Q 已验收。
- 本审计结论仅绑定受审提交 `6aba104a24d3d329bc41c96b2a1c88a09ff9a1fe`（HEAD `d33c8bf28e660f266978ca5e5dac912d2c087fde` 下源码/证据哈希已核对未变）；后续若修改源码、测试或形成证据，需重新核验相关差异。
