# U1H8 材料即规则、有根因果组合与旧新功能共同发展：执行报告

- 任务：`U1H8_MATERIAL_RULE_ROOTED_CAUSAL_COMPOSITION_AND_JOINT_FUNCTION_CONSTRUCTION`
- 角色：B 形式/结构 + C/Codex 独立候选源码与固定档案分析（待 D 独立审计、A 最终裁决）
- 输入基座：`1ab4513b883eb84ee168c51ff70b988bfff1f97e`（A 绑定 U1H8 提交后 HEAD）
- A 裁决：`decisions/A_U1H7_AUDIT_ADJUDICATION_CORRECTION_AND_U1H8_MATERIAL_RULE_ROOTED_CAUSAL_COMPOSITION_AND_JOINT_FUNCTION_CONSTRUCTION_TASK.md`
- 交付类型：**具体候选源码 + 固定 G1 档案穷举结构反证**（A 裁决允许的另一终点：候选源码+合法观测/反例严格结构反证）；**零 U1H8 机器转移**，无预注册执行矩阵（未执行任何 U1H8 机器转移）、无自然/预算/U1H6-U1H7 重跑/样本扩增作为阳性。
- 交付文件：
  - `artifacts/U1H8_MATERIAL_RULE_ROOTED_CAUSAL_COMPOSITION_AND_JOINT_FUNCTION_CONSTRUCTION/candidate/candidate_mrr1.py`（SHA256 `15453e6f24f219c1fd238fbb43b49ba6105c7e4b58d279f172cc11a653803d9a`）
  - `.../analyze_u1h8.py`（SHA256 `9667dbc88d1c0a5f88ca1652cbfe138362b954838db2a0425f9b15c752579945`）
  - `.../u1h8_analysis_result.json`（SHA256 `0bbd1e0dde589c6c4d41a8db8f79a310e6364592acdbfd414a16caa2219c8d15`）
  - `.../test_u1h8.py`（SHA256 `a53ba9dbfde3886de39dab6930a89e864d383b1b5541a43666e101f65b975834`；6/6 静态测试通过）
  - `mathematics/U1H8_MATERIAL_RULE_ROOTED_CAUSAL_COMPOSITION_AND_JOINT_FUNCTION_CONSTRUCTION.md`
- 固定输入哈希：G1 `4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c`；冻结 U1-R 7 源文件与 U1H6 pins 一致；U1H6 ledger `e4425b89...`；U1H7 result `3cdbf89c...`（结果 JSON `inputs` 列出）。
- 原始状态：`U1H8_STRUCTURAL_REFUTATION_MRR1_FIXED_G1_NO_NEW_EXECUTABLE_RELATION`；`machine_transitions=0`；`natural_run=false`；`ready_to_run=false`。

## 1. 实际构造的候选 `U1-R-MRR-1`

`candidate/candidate_mrr1.py` 实现具体通用候选类：冻结 U1-R 一阶；一阶 COMMIT 且有普通材料变化 `rows1≠X` 后，冻结 `derive` 直接在**真实 rows1 材料状态**上重新读取（无外部固定公式、无临时 `_mapped_view`、无源字段后补 reads）；仅接受读取至少一个一阶改变材料字段、未被一阶接受、writes 非空且来源可验证的二阶关系；读取字段若有一阶写者必须声明其 stage1 生产者版本（同值也不得以预像替代），否则必须等于合法前像；关系 stage1 根在 preimage、stage2 依赖 stage1、依赖图有根/无环；对称整写者冲突与迭代拒绝传播，非法并集整事务 `Q_REJECT`；显式二阶成本公式与 GRANT 检查。模块内置 `validate_rooted_provenance` 及三负控（循环互证、被拒生产者悬空、同值异源替代）实际拒绝逻辑。该候选源码为具体可审构造，未执行其 `evolve_mrr1` 转移（零转移以满足 A “先单独提交预注册” 约束；本轮采用结构反证终点，不启动有界矩阵）。

## 2. 固定 G1 档案穷举结果（FACT，280 合法 opening 事件）

只读取固定 `artifacts/U1_R_G1/world.jsonl.gz`（320 记录），对 opening image profile/tick 与下一事件匹配、前像/历史 `legal`、事件 `COMMIT` 的 **280** 个固定 opening→event 做冻结 `derive`/`patch` 静态重建（无 `u1r.step`、无新 World/tape/历史）：

- 旧 `X` derived 关系 745；新 `rows1` derived 关系 524；首轮 accepted 318。
- 一阶材料改变事件 34；其中 5 个事件有改变的材料字段落入某 active 窗口的语义字格。
- **词变化 0，kind 变化 0，旧 None→新有效关系 0，旧 None→新有效 writes 0**。
- 5 个触碰字格的事件中：1 个旧有效关系（opening76/tick41062 actor1@28 `HALT`）被一阶材料写破坏为 `None`；其余均为 None→None；从未出现 None→有效、词改变或新关系创建。
- MRR-1 二阶候选共 **8** 条，8/8 通过有根来源验证（`stage2_rooted_valid_total=8`，根可达计数均等于 relation 数），但仅 **2** 条产生状态改变，均既有 offered 词/kind 不变：
  1. opening258 / tick2244 / actor0@88 `SEAL`：word `[1,1,0,0]`、kind `SEAL`，读取改变材料 `[1,9]:2→0`，写 `(1,1)=2,(1,101)=2244`。该 opening258 位于 U1H5 opening257 三步窗口内部（U1H5 同 SEAL 链），属于禁止重复/扩样范围。
  2. opening261 / tick2247 / actor1@84 `LOAD`：word `[2,0,0,0]`、kind `LOAD`，读取改变材料 `[1,9]:2→1`，写 `R0:2→1`。该 opening261 位于 U1H5 opening257 三步窗口结束后的紧邻延续（U1H5 start opening257→end state opening260，opening261 为下一步），属于被禁止的 U1H5 样本邻域/延续；只改变既有 LOAD 的 R0 值，未形成新词/kind/程序组织。
- 其余 6 条候选无状态改变（包括 opening288/292 的 READ 写值等于 `rows1` 已值）。无任何固定 G1 opening 生成新的可执行词、kind、窗口关系或新程序组织。
- 候选自带负控实际拒绝：`cycle_mutual_support`、`rejected_producer_dangling`、`same_value_source_substitution` 均 `ok=false`（理由分别含 `cycle_dependency`、`dangling_producer`、`same_value_source_substitution`）。

## 3. 结构反证结论与边界

- 对**具体候选类 U1-R-MRR-1 在固定 G1 档案 280 合法 opening 事件域**的严格结构反证：该规则只能把原已 offered 关系的操作数在新材料值上重读（仅 2 个状态改变候选，均在被禁止/邻接的 U1H5 opening257 链与既有词/kind 内），不能在固定档案中创建或改写新的可执行关系词/kind/组织；因此不能作为 U1H8 的实际新机器能力增量。不是一般不可能定理；不排除其他固定合法输入（非本档案）或明确最小通用物理/关系生成扩展产生新组织；不将构造负控或不产生状态改变的候选冒充能力阳性。
- 结构缺口/最小改变方向：若要让机器材料形成**新的可执行加工组织**，最少需要改变当前 G1 档案中“写作材料不形成新有效关系词/新有效窗口”的边界：例如使普通材料写可形成新的合法可执行词/窗口并由冻结 derive 真实读取执行，或另立显式通用关系/映射生成机制（必须独立预注册并经 D/A；本轮未实现、未声称）。本次不添加固定公式/视图回退/MAV-1 重复；不修改冻结 `bases/U1-R/`、旧证据、A 文件；不触碰 `uh2_i08_v8_target_fixture_g8zr8pk8/`。
- 无 U1H8 机器转移、无自然/Stage9/10/M9/H2/D04；未重跑/扩 U1H5-U1H6 样本作为阳性；未将 U1H5 链邻接 SEAL/LOAD 候选当 U1H8 阳性。结果状态为结构反证/无新机器能力；交 D 独立审计与 A 最终裁决。
- 测试：`python3 -I .../test_u1h8.py` 6/6 通过（独立从固定 G1/冻结源码重算 280 opening、745/524 derived、0 词/kind 变化、0 None→新关系、5 字格触碰、8 候选/2 状态改变及 2 个被禁邻接候选、3 负控拒绝、输入哈希与零转移状态；未执行任何 U1H8 机器转移）。
