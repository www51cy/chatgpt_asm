# U1H6 材料值决定加工映射与联合函数兼容：有限数学说明

- 任务：`U1H6_PRODUCT_VALUE_DETERMINED_PROCESSING_MAPPING_AND_JOINT_FUNCTION_COMPATIBILITY`
- 角色：B/C/Codex（数学说明与执行证据，不代替 D 审计与 A 裁决）
- 输入基座：`9c74e4cd052588cbb79ad747be29e139ccc33d51`
- 预注册单独提交：`a53351fb1b7578cdd6ed35d7d3625b335392c50f`
- 固定原档：`artifacts/U1_R_G1/world.jsonl.gz`（SHA256 `4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c`，只读）
- 实际结果：`artifacts/U1H6_PRODUCT_VALUE_DETERMINED_PROCESSING_MAPPING_AND_JOINT_FUNCTION_COMPATIBILITY/u1h6_result.json`（SHA256 `c96ff40f05ccb9e2c40cfd1cb75f14adbc82ff1e5276b22b72651490092521e6`）
- 逐拍账本：`.../u1h6_events.jsonl.gz`（SHA256 `e4425b89bc796d44e944d4ce399b7fe651339bd8a4dd44bb27be42c896c841f8`）
- 静态独立检查：`.../test_u1h6.py`（10 项通过；不执行机器转移）

## 1. 数学对象与候选变换（FACT/设计）

冻结 U1-R 一步关系：
- 完整状态 `W_t=(base_t, H_t)`，`X_t=physical(base_t, H_t)`，历史差分 `Δ_t = {(j,k): H_t[j,k] ≠ X_t[j,k]}`。
- 候选关系 `r=(actor,address,word,kind,reads,writes)`；一阶 `eligible` 若 `writes≠∅` 且 `keys(reads ∪ {(actor,E)}) ∩ Δ_t ≠ ∅`；`_compose_derived` 对冲突字段全体写入者拒绝后作存在且合法检查，得 `accepted_1, rows_1`。
- 普通材料字段域为绝对下标 `M=9 ≤ k < BORN=101`（92 个材料偏移）；材料地址 `P0` 在 `0..91`。

`U1-R-MAV-1` 的附加映射，仅在 `first_status=COMMIT` 且 `W_t={f: X_t[f]≠rows_1[f], 9≤f_1<101}≠∅` 时启用：
1. 对一阶 `offered` 中满足 `(actor,address) ∉ keys(accepted_1)`、`kind∈{READ,WRITE}` 的关系 `r`，取 `S_r = {src∈keys(reads) : src∈W_t}` 按字典序最小者 `src=(j,k)`。
2. 令 `v=rows_1[src]`；actual 模式 `s=v`；variant 模式 `s=(v+1) mod 3`。
3. 读视图 `view = patch(rows_1, {src: s, (j,P0): s})`。冻结 `derive(view, actor, address, t, occ, active)` 得 `r'`，要求 `writes(r')≠∅`；新关系保留 `reads(r')` 并加入 `(src, s)`（因此消费源值 `s`）。
4. 在 `accepted_1 ∪ {r'}` 上使用对称全写入者冲突规则：若字段被提议多于 1 个不同值，该字段所有旧/新写入者全部剔除；对幸存者写并集 `U`，若 `patch(X,U)` 合法则接受全部幸存者且 `COMMIT`，否则整事务 `Q_REJECT`、`rows=X, accepted=∅`。不使用“旧关系优先”。
5. 显式成本 `cost = cost_1 + Σ_{r'∈mapping_candidates}(1+|reads(r')|)`；一阶成本与冻结 G1 相同。

这是**有限、固定输入上的构造性映射规则**，不是关于所有历史的一般定理，也不声称自然选择或原生机理。

## 2. 固定输入上的实际反事实（FACT，来自账本/静态检查）

固定起点 `G1 idx=288`（tick 4449，compat，合法固定状态与历史），四步 tick 4450–4453，三臂共 12 次转移。基线逐字段回核 G1 紧随四记录通过。

tick 4450（step 0）：
- 一阶 `accepted_1` 与 G1 baseline 完全相同，含 3 条 WRITE：`(0,52)`/`(0,56)` 写 `(2,9)=0`，`(1,56)` 写 `(1,27)=2`；`X_0[1,27]=0`，故 `rows_1[1,27]=2`，源字段 `[1,27]` 是真实被一阶改变的材料字段。
- 一阶未接受但已 offered 的 `READ@64/68/72` 原本读取 `[1,27]=0`。
- actual 模式：`s=2`，`P0=2`，源消费值 `[1,27]=2`，目标读绝对字段 `[1,11]`（材料偏移2）值 `0`，三关系写 `(1,R0)=(1,4)=0`；最终接受 `3 old + 3 new`，`R0_1: 2→0`，无对称冲突拒绝。
- variant 模式：`s=0`，`P0=0`，源消费值 `[1,27]=0`，目标读绝对字段 `[1,9]`（材料偏移0）值 `2`，三关系写 `(1,4)=2`；最终接受同样 `3 old + 3 new`，该步最终 rows 与 baseline 相同（`R0_1=2`），无冲突拒绝。
- 两臂 `pre_rel`、`history`、`delta`、`active`、`first_pass_accepted` 完全相同；源值 `2 vs 0`、目标地址 `2 vs 0`、目标读、写入值、最终 `rows[1][4]`（实际0，变体2）不同；旧一阶接受关系及其写值在两臂都保留。故在 step 0 上出现值依赖的目标选择/映射输出与有效状态差（非仅 accepted 名单、非仅成本/digest）。
- 成本：两臂 step 0 均 `29295 = 29265(baseline) + 30`；`30 = 3×(1+9)`（每条映射关系 reads 9 项）；无映射的 step 1/2 额外成本 0，step 3 再次 30。

后续有限连续（FACT）：
- actual 与 variant 各自 4 步 `before` 链连续、均 `COMMIT`；step 0 的 `R0` 差异在 step 1 延续（实际 `R0_1=0`，变体 `R0_1=1`），step 2/3 的 `relation_changes` 不同；step 1/2/3 两臂均有非空 writes 的被接受生产。
- step 3（tick4453）因两臂状态已分歧，出现第二个映射步骤：源 `[1,56]` 实际值2，actual 写 `(1,4)=2`，variant 写 `(1,4)=1`；该步骤的 `pre_rel/history/delta/first_pass_accepted` 已不相同。

## 3. 预注册判据的正式结果与缺陷（NEGATIVE / 实现错误）

runner 原样结果：`U1H6_PREREGISTERED_MATRIX_NO_POSITIVE_CHAIN`，`positive_chain_count=0`，`errors=[]`，无重跑或后改。逐项：
- C1 = **false（runner 实现错误）**：`c1_details` 中所有实质子项（源为材料、一阶改变、消费值=rows1值=selected、最终 accepted 存在、目标读使用选定地址、writes非空）为 true，但 `offered_relation_read_source=false`。原因：runner 在内存中把 `source_field` 列表 `[1,27]` 与原始 `offered` reads 中的元组 `(1,27)` 直接 `==` 比较；账本序列化后均为列表，静态检查已独立确认 offered 确实读取 `[1,27]=0`。该 false 是判据实现 bug，不是缺少真实源读取；按预注册规则不得执行后改 runner 或重跑，故正式结果仍保留 false。
- C2 = **true**（step0 与 step3 均有实际 rows 差、目标/写值差；step0 `[1,4]:2→0`）。
- C3 = **false（预注册过宽）**：step0/1/2 true，step3 false，因我把“映射步骤”要求为所有映射步骤的 `first_pass_accepted == baseline 同 tick`，而 step3 已处状态分歧后；旧关系保持、旧写值存在、无对称冲突拒绝子项在 step3 仍为 true。对称冲突纯函数自检 `both_writers_rejected=true, no_old_priority=true`。
- C4 = **false（预注册过宽）**：step0 true（同前像/历史/差分/一阶关系，源值2 vs0、写值0 vs2、状态差）；step3 false，因要求每个映射步骤两臂 `pre_rel/history/delta/first_pass_accepted` 相同，而 step3 是分歧后的后续步骤。
- C5 = **false（预注册过宽）**：step0 true（后续 step1/2/3 两臂均连续合法且有非空 writes）；step3 false，因为它是窗口最后一步，`later=[]` 被合取判 false。

因此：**固定一步 tick4450 上，除 C1 runner 类型比较错误外，C2/C3/C4/C5 的本地实质条件均成立，且值反事实确实造成不同有效状态与后续生产差异；但按预先注册的整体判据（含所有映射步骤）正式链为阴性。** 这是本轮预注册/实现的控制缺陷，不能事后修补或把 rosy 局部观察改名为预注册阳性；应原样停回 A 由 A 裁决是否需要更正后的新任务。

## 4. 边界

- 仅 12 次固定输入工程转移；非自然原始开局、非自然谱系、非自然选择；不证明 M9/H2、Stage9/10、D04。
- 不重复 U1H5 的 SEAL 链、不扩 U1H5 样本（固定复用 idx288 同一合法点，仅换候选/问题）；不调 RT-1 时序、不修执行器门禁。
- 结果与 runner 未在运行后修改；本数学说明只解释已提交账本与静态测试中的事实；正式审计与裁决属于 D/A。
