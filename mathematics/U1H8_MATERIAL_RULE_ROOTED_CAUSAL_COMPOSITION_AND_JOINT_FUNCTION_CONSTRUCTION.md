# U1H8 材料即规则、有根因果组合与旧新功能共同发展：候选 MRR-1 形式与固定 G1 档案结构反证

- 任务：`U1H8_MATERIAL_RULE_ROOTED_CAUSAL_COMPOSITION_AND_JOINT_FUNCTION_CONSTRUCTION`
- 角色：B 形式/结构 + C/Codex 候选源码与固定证据分析（零 U1H8 机器转移；待 D 独立审计、A 裁决）
- 输入基座：`1ab4513b883eb84ee168c51ff70b988bfff1f97e`
- 候选源码：`artifacts/U1H8_MATERIAL_RULE_ROOTED_CAUSAL_COMPOSITION_AND_JOINT_FUNCTION_CONSTRUCTION/candidate/candidate_mrr1.py`（SHA256 `15453e6f24f219c1fd238fbb43b49ba6105c7e4b58d279f172cc11a653803d9a`）
- 固定档案分析结果：`.../u1h8_analysis_result.json`（SHA256 `0bbd1e0dde589c6c4d41a8db8f79a310e6364592acdbfd414a16caa2219c8d15`；`machine_transitions=0`）
- 分析器：`.../analyze_u1h8.py`（SHA256 `9667dbc88d1c0a5f88ca1652cbfe138362b954838db2a0425f9b15c752579945`）
- 静态测试：`.../test_u1h8.py`（SHA256 `a53ba9dbfde3886de39dab6930a89e864d383b1b5541a43666e101f65b975834`；6/6 通过）
- 结论状态：`U1H8_STRUCTURAL_REFUTATION_MRR1_FIXED_G1_NO_NEW_EXECUTABLE_RELATION`（对具体候选类 MRR-1 在固定 G1 档案域的结构反证；非一般不可能定理，零机器能力增量）。

## 1. 候选类 U1-R-MRR-1 的形式定义

冻结一阶：从固定合法 `HistoryWorld W_t` 经冻结 `prepare` 得 `X_t`、active/occupied、offered `O1`，按冻结历史差分激活与 `_compose_derived` 得 `A1, rows1, status1`，成本与冻结 G1 相同（`cost1`）。

候选二阶（仅当第一轮 `COMMIT` 且存在普通材料变化 `W1={(j,k):9≤k<101, X[j][k]≠rows1[j][k]}`）：

1. 在真实已提交材料 `rows1` 上（不是临时反转视图，不是外部公式）重新运行冻结材料读者 `rel.derive(rows1, j,k,t,occ,active)`，得 `O2`。
2. 仅取 `r∈O2` 满足 `(actor,address)∉keys(A1)`、`writes(r)≠∅`，且其 reads 含至少一个 `src∈W1` 且由 `A1` 写入者提供实际值（`src` 属于 `A1` 写入映射且读值等于 `rows1[src]`）。
3. 来源版本：对 `r` 每个读取 `(f,v)`：
   - 若 `f` 属于 `A1` 写入映射 `P1`（无论其写入值是否恰等于 `X[f]`），必须声明 `source="rel"` 且 `v=rows1[f]`，生产者版本为所有写 `f` 的 `A1` 关系 id；
   - 否则必须 `v=X[f]`，声明 `source="pre"`；
   - 否则拒绝该候选（`dangling_read_value`/`producer_value_mismatch`）。
4. 有根验证（`validate_rooted_provenance`）：最终接受集合的声明读取来源中：
   - `source=pre` 必须匹配合法前像值；且当关系 stage>1 时，若该字段属于 stage1 写入索引，即使值相等也不得用 pre 替代（`same_value_source_substitution`）；
   - `source=rel` 的所有声明生产者必须在最终 accepted 集合中、写入匹配值且 `producer.stage < consumer.stage`；
   - 依赖图无环，且每个关系可从全 pre 根递归到达；否则拒绝（cycle/dangling/unrooted）。
5. 对称整写者冲突/Q：对 `A1∪candidates2`，若某字段有多于一个提议值则删除全部写入者（旧/新皆然）；删除生产者后沿依赖边删除依赖它的 stage2 消费者；重复至固定点；若最终并集 `patch(X,U)` 不合法则整事务 `Q_REJECT`（`rows=X, accepted=∅`）；否则 `COMMIT`。
6. 成本：`extra_cost = Σ_{r∈O2}(1+|reads(r)|) + Σ_{c∈candidates2}(1+|reads(r_c)|)`，与一阶成本相加并检查 GRANT；显式分账。模块未执行实际转移；成本公式已在候选源码中定义。

该候选是**具体的通用材料分阶段规则**：无外部固定值映射公式、无 `_mapped_view` 临时视图、无源字段后补 reads；二阶关系词/操作数/读目标均由冻结 `derive` 从真实 `rows1` 材料状态直接解释。理论上它满足有根两阶段 DAG（stage1 只读前像、stage2 读前像或 stage1 已接受生产者）。

## 2. 固定 G1 档案穷举结构反证（FACT，零机器转移）

在固定 `artifacts/U1_R_G1/world.jsonl.gz`（320 条记录，SHA256 `4b938e...`）上，对满足 `opening record image profile/tick == next event record` 且前像/历史 `legal`、事件 `COMMIT` 的 **280** 个固定 opening→event 过渡逐一静态重建：

- 冻结 `derive` 在 `X` 上总计 `745` 条 offered/derived 关系；在 `rows1` 上总计 `524` 条；首轮 accepted 共 `318` 条关系。
- `events_with_material_changes=34`（一阶 accepted 改变普通材料字段）；其中 `accepted_material_writes_on_word_cells_count=5`（改变的材料字段落入某 active 窗口的语义字格）。
- **`word_changed_count=0`**：没有任何 active 已派生的冻结关系在 `rows1` 上词/可执行表达发生变化。
- **`kind_changed_count=0`**：没有任何关系 kind 变化。
- **`old_none_new_relation_count=0`、`old_none_new_writes_count=0`**：没有任何原本 `derive` 无效/None 的窗口在 `rows1` 上变成新的有效关系或有效写出关系。
- 对 5 条触碰窗口语义字格的过渡逐一检查：旧有效→新 None 1 次（opening76/tick41062 窗口 actor1@28 HALT 被材料写破坏为 None），其余为 None→None；从未出现 None→有效、词改变或关系新增（`word_cell_touch_details`）。
- 候选 `plan_stage2` 候选共 **8** 条，全部通过有根验证（`stage2_rooted_valid_total=8`），但其中 `6` 条无状态后果（包括 opening288/292 的 READ 写值仍等于 `rows1` 已值）；`stage2_state_changing_total=2`：
  1. opening258/tick2244 actor0@88 `SEAL`：word `[1,1,0,0]`、kind `SEAL` 与旧 offered 完全相同；读改变材料 `[1,9]:2→0`，写 `(1,1)=2,(1,101)=2244`；位于 U1H5 opening257 三步链内部（opening257 窗口/同 SEAL 链），不是新可执行组织。
  2. opening261/tick2247 actor1@84 `LOAD`：word `[2,0,0,0]`、kind `LOAD` 与旧 offered 相同；读改变材料 `[1,9]:2→1`，写 `R0:2→1`；位于 U1H5 opening257 三步窗口结束后的紧邻延续 opening（opening257 start tick2243→end tick2246 状态/opening260 endpoint，opening261 为再下一步）。
- 两个状态改变候选均不产生新的词、kind 或程序区变化，且都在/紧邻被禁止的 U1H5 opening257 链/样本边界；不能作为 U1H8 阳性或新能力。其他固定 G1 opening 无任何状态改变 stage2 候选。
- 候选自带负控：`cycle_mutual_support`、`rejected_producer_dangling`、`same_value_source_substitution` 三个纯验证器构造负控均被 `validate_rooted_provenance` 拒绝（结果 JSON 记录理由与根可达计数 0/0/1）。

## 3. 结构反证陈述（限定域）

**命题（固定 G1 档案 MRR-1 结构反证）**：在固定 G1 档案 280 个合法 opening→event 过渡上，按 U1-R-MRR-1 的冻结二阶材料重派生规则，不能产生任何新的有效可执行关系词/kind，也不能从原本无效窗口形成新有效关系；仅存在两个状态改变的二阶候选（SEAL@88 tick2244、LOAD@84 tick2247），均保持原 offered 词/kind 不变、位于/紧邻 U1H5 opening257 链/样本边界，且其一仍是 U1H5 同 SEAL 链、另一只改既有 LOAD 的 R0 值。因此 MRR-1 在该固定档案域不满足 U1H8 所要求的“实际形成新的可执行材料组织/加工规则”的机器能力增量；它至多是把已 offered 关系的材料操作数在新材料值上重新执行（且仅在旧样本邻域）。

**非声称**：此命题只覆盖固定 G1 档案与候选类 MRR-1；不证明任意新材料组织/最小通用扩展不可能，不证明其他合法域/新任务不可能；不宣称自然、强 L4、Stage9/10 或 D04。候选类要形成新可执行组织，最小需要改变现有契约之一：例如使机器写出的普通材料格能形成新的合法关系词/窗口并被冻结 derive 读取（当前 G1 档案中 0 次）、或允许真正新的通用关系生成/组合机制（须另立明确候选并预注册），不能靠固定外部公式/临时视图或重复 MAV-1。

## 4. 边界与交接

- 零 U1H8 机器转移、零自然/预算；无预注册执行矩阵（因未执行任何 U1H8 机器转移；若后续要执行必须按 A 裁决先单独提交预注册并 fail-closed pins）。
- 固定输入/冻结源码未改；旧证据/A 文件未改；未跟踪 `uh2_i08_v8_target_fixture_g8zr8pk8/` 未触碰；未重跑 U1H6/U1H7 矩阵、未扩 U1H5/U1H6 样本作为阳性。
- 交付具体候选源码 + 固定档案穷举结构反证 + 负控测试；状态为结构反证/无新机器能力，交 D 独立审计与 A 最终裁决。
