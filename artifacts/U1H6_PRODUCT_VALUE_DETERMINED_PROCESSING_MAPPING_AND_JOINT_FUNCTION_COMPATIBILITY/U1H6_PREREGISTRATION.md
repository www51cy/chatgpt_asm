# U1H6 预注册契约（材料值决定加工映射与联合函数兼容）

- 任务 ID：`U1H6_PRODUCT_VALUE_DETERMINED_PROCESSING_MAPPING_AND_JOINT_FUNCTION_COMPATIBILITY`
- 角色：B/C/Codex（执行）；受 A 裁决 `decisions/A_U1H5_AUDIT_ADJUDICATION_CORRECTION_AND_U1H6_PRODUCT_VALUE_PROCESSING_MAPPING_TASK.md` 约束。
- 输入基座：`9c74e4cd052588cbb79ad747be29e139ccc33d51`（main，A 绑定提交）。
- 冻结机器：`bases/U1-R/` 只读；固定原档 `artifacts/U1_R_G1/world.jsonl.gz` 只读。
- 预注册文件（本文件、`candidate/candidate_mav1.py`、`u1h6_runner.py`、`u1h6_pins.json`）必须先单独提交并推送；在该提交存在且 `U1H6_PREREG_COMMIT` 指向它之前，禁止任何 U1H6 机器转移。执行后禁止改契约/判据/参数/扩窗/隐藏重跑；错误或负结果按原样提交并停回 A。

## 1. 固定有限矩阵

固定起点仅复用已提交 G1 记录 `idx=288`（`tick=4449`，profile `compat`，segment 含 `000000075617`，cursor=1，tape 剩余 7；固定合法状态与历史，非自然原始开局、非自然谱系）。不新增 U1H5 样本点，不扩窗。每个臂运行 4 步（tick 4450–4453，均在固定 tape 内）：

1. `baseline_current`：冻结 `u1r.step`（G1 行为）。
2. `candidate_mav_actual`：独立候选 `U1-R-MAV-1`，mode=`actual`。
3. `candidate_mav_variant0`：同一候选，mode=`variant`，材料源值反事实 `v_alt=(v_actual+1)%3`（若实际观测值=2，则变体=0）。

总工程转移数固定为 `1 opening × 3 arms × 4 steps = 12`。baseline 臂须逐字段回核 G1 紧随 4 条记录（tick/before/after/status/accepted/offered/relation_changes/pre_rel/activation/conflict/cost）。

## 2. 候选唯一通用规则 `U1-R-MAV-1`

只允许通过独立候选模块改变 U1-R 的合成规则；候选文件不改冻结包。

1. **一阶冻结**：第一遍完全使用冻结 `prepare(X)`、历史差分激活与 `_compose_derived`，得到一阶 `rows1`、`accepted1`、状态、成本（与 G1 相同，无旧代数重跑）。
2. **触发条件**：仅当一阶 `status=COMMIT` 且 `rows1` 相对 `X` 至少改变一个普通材料字段（绝对字段 `9 <= k < 101`，即 material offset `0..91`）。
3. **价值映射候选**：仅考虑一阶 `offered` 中未被一阶接受（`(actor,address)` 不在 `accepted1`）且 kind 为 `READ` 或 `WRITE` 的关系。取该关系 reads 中按排序首个“一阶改变了值的材料字段” `src=(j,k)`。令 `v=rows1[j][k]`：
   - `actual` 模式：`selected = v`；
   - `variant` 模式：`selected = (v + 1) % 3`。
   构造读视图 `view`：在 `rows1` 上同时把源材料字段 `src` 与该 actor 的 `P0` 地址置为 `selected`（即真实产物材料值既被保留/改写，又选择加工目标地址）。对同一 `(actor,address)` 用冻结 `rel.derive(view, actor, address, t, occ, active)` 重新派生。新关系要求 writes 非空；其 reads 保留冻结派生读集合，并显式加入源字段 `src` 的消费值 `selected`（源字段真实被读取以决定目标），writes/word/kind 来自重派生。若派生为 None 或 writes 为空，则该关系不作为候选。
4. **对称通用冲突与 Q 规则（无固定旧优先）**：对 `accepted1` 与全部二阶候选的并集，统计每个写入字段的全部提议值。若某字段有多于 1 个不同提议值，则该字段的**所有写入者（旧或新）全部拒绝**；不得保留旧关系优先。对未被冲突拒绝的并集构造 `result=patch(X,union)`；若 `legal(result)` 则 `status=COMMIT` 接受全部幸存者，否则整个事务 `Q_REJECT`：`rows=X`、`accepted=()`。若没有二阶候选则保持一阶结果。
5. **显式成本**：一阶成本与 G1 相同；二阶额外成本为所有映射候选关系的 `sum(1 + len(r.reads))`（使用加入源字段后的最终 reads），从授权 GRANT 扣除；若超界则按执行错误原样记录，不隐藏/不重跑。
6. `baseline_current` 不调用候选；仅作为 G1 行为与旧生产参照。

## 3. 判据（执行前固定）

对固定起点计算以下布尔合取，禁止事后改判据：

- **C1 真实消费材料值**：至少一个被最终 `accepted` 接受的二阶映射关系存在；其源字段是普通材料字段、已被一阶写入改变、原一阶 offered 确实读过它；其消费源值等于 `rows1` 实际值且等于 `selected`；其目标读字段为 `(source_actor, 92 + selected)`、writes 非空。
- **C2 值依赖的有效生产后果**：在映射步骤，`candidate_mav_actual` 与 `candidate_mav_variant0` 的最终机器 `rows` 至少一个字段不同（非 digest、非 cost、非仅 accepted 列表）；且对应映射关系的源值、所选地址、目标读、writes 均不同。仅同值写、仅 accepted 差异、仅成本/digest 差异不算。
- **C3 通用规则下旧有效关系保持并产出旧后果**：映射步骤两臂的 `first_pass_accepted` 等于 baseline 同 tick 接受集合；所有步骤最终 `accepted` 包含该臂全部一阶接受关系、一阶旧 writes 在最终 rows 保持且未被冲突拒绝；并对纯函数 `_symmetric_compose` 做自检：旧/新对同一字段写入不同值时两者都被拒绝（证明无固定旧优先）。
- **C4 材料值反事实 `v1 != v2`**：映射步骤 actual 与 variant 的 `pre_rel`、`history`、`delta`、`active`、`first_pass_accepted` 相同；源字段实际消费值不同（2 vs 0）、选择地址不同（2 vs 0）、目标读与 writes 不同、最终 rows 不同；两臂均保持旧一阶接受关系及其写值。
- **C5 同一连续合法历史的有限后继**：映射步骤之后至少一个步骤（tick）在同一历史中连续（`before` 链等于上一 `after`），actual/variant 均 `status=COMMIT` 且有非空 writes 的被接受生产，记录 relation_changes/firstfill。

`pre_registered_positive_chain = C1 ∧ C2 ∧ C3 ∧ C4 ∧ C5`。只有合取为真才标该固定起点阳性；否则按实记录阴性/错误，停回 A。即使判据阳性，也只证明该固定合法输入上的有限工程反事实，不证明自然原始开局、自然谱系、M9/H2、Stage9/10 或 D04，也不构成自然计算。

## 4. Fail-closed pins 与执行顺序

`u1h6_pins.json` 固定 G1 SHA、7 个冻结源文件 SHA、本契约/候选/runner SHA。runner 运行前必须：

1. `U1H6_PREREG_COMMIT` 为 40 位提交且存在于 git；
2. 预注册四文件相对该提交无差异（`git diff --quiet`）；
3. 重新计算并逐一等于 pins 中声明的 G1/source/contract/candidate/runner 期望哈希；
4. 以上任一失败立即退出，不执行任何转移。

执行一次后仅写入 `u1h6_result.json` 与 `u1h6_events.jsonl.gz`；结果、ledger、静态测试、数学与科学报告在预注册提交之后的独立提交中提交。执行后禁止改预注册文件、判据、参数、扩起点或隐藏重跑；若出现实现错误，按原样提交错误并停回 A。

## 5. 边界

仅固定已提交合法输入上的 12 次有限工程转移；无自然原始开局/自然谱系/云/无界搜索/新预算/READY/M9/H2/Stage9/10/D04；不调 RT-1 时序，不改 C2/C3 追阳性，不扩 U1H5 样本，不重复同 SEAL 链，不修执行器门禁，不使用抽象/旧代数/合成/自然运行。B/C/Codex 只写本任务 artifacts/mathematics/science 文件，不改 A 文件、冻结基座、旧证据、旧测试；未跟踪 `uh2_i08_v8_target_fixture_g8zr8pk8/` 不触碰不提交。
