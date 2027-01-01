# U1H10 持续输入下功能保持/再生与分阶段旧新生产继承：PCI-1 形式及固定 G1 实际执行结果

- 任务：`U1H10_CONTINUOUS_INPUT_FUNCTION_PERSISTENCE_REGENERATION_AND_STAGED_OLD_NEW_PRODUCTION_INHERITANCE_CONSTRUCTION`
- 角色：B 形式/结构 + C/Codex 独立候选与固定输入有界实际构造（待 D 独立审计、A 裁决）
- 输入基座：`4edd21c5b2fc5e5967e216f32bac41f20fd410c2`
- 预检错误证据（零转移、保留）：提交 `ae422e0d`，文件 `u1h10_error_result.json` SHA256 `5913eccb9a5de7161260dbbe94a7c4359dd0d9a9e2b81a55985b088767f8066e`
- A 纠偏授权：`decisions/A_U1H10_PREFLIGHT_ERROR_ADJUDICATION_AND_CORRECTED_V2_AUTHORIZATION.md`（commit `0fd36120`）
- V2 预注册先提交：`a6779994b8302ebc32fddf4488942f48125ec597`（仅更正 G1 idx44 segment；候选/判据/矩阵不变）
- 候选：`artifacts/U1H10_.../candidate/candidate_pci1.py`（SHA256 `bc94df27a6e6956c7fa225d4dce15f3c10ec9f61a25df77c75077607f38eacae`）
- V2 结果：`.../u1h10_v2_result.json` SHA256 `c802391003df2fcd30d8ee4bb2289e0cb0f902d03aabdefdd180ad1ec2ad2e90`
- V2 ledger：`.../u1h10_v2_events.jsonl.gz` SHA256 `b0539ed69e036e18cded76f7b0e9a9d53750404925eda9eab04505c9a8993749`
- 静态测试：`.../test_u1h10.py` 6/6 通过（只读执行结果/ledger/G1，不执行新转移）
- runner 原样状态：`U1H10_PREREGISTERED_MATRIX_NO_POSITIVE_CHAIN`；12 次调用（1 opening ×4 arms×3 steps；其中3次 record=False 状态对照）、`errors=[]`、baseline 与 G1 记录45/46/47逐字段一致；`positive_chain_count=0`。

## 1. 候选 PCI-1 定义（实际运行版本）

冻结 G1 首轮不变。第一轮 COMMIT 后扫描 active actor/profile全部窗口的 raw 四格词变化；仅对 `X[j,S]=2`、同次首轮 `rows1[j,S]=3` 且存在 raw word change 的 actor 通用构造资格解码 basis（仅恢复 `(j,S)=2`；控制臂另把改变词格还原为 X）并调用冻结 `derive`。有效新词关系须非 None、writes 非空且含非 S 写、派生词等于实际新词、reads 至少含一个来自 A1 写者的改变材料字段且全部读取来源匹配合法前像或 A1 值。

候选严格区分 `pci_proposed` 与 `pci_committed`：提案默认 supersede 改变窗口旧词关系与该 actor 所有写 S 的 A1 关系，构造 kept stage1+新 stage2 entries，并用 `validate_global_sources` 全局检查**所有** read_sources（声明 stage1 生产者全部必须在最终 entries 存活、值匹配、生成次序 stage1<stage2、图无环、全部节点从 preimage 根可达、stage>1 不得用 pre 同值替代 stage1 写字段）；生成 staged_versions（old/new values、old_new_value_conflict、read_by_proposed_new）。最终并集若字段多值冲突或 legal 失败或全局验证失败，则整笔原子回退冻结首轮（committed 字段为空、final_S 与实际一致）；通过才提交新关系与生命周期 S=2/FAULT=0。`record=False` 与 True 同一 `_compute` 逻辑；成本由 scan/attempt/closure/staged/lifecycle 五项显式组成。

## 2. 固定 G1 idx44 实际执行结果（FACT，12 调用）

固定起点 G1 idx44（record tick40965 unified image tick40966 cursor5 tape8；更正后 segment `store/writer/segments/000000696321-000000696592.jsonl.gz`）；3 步 ticks40966/40967/40968；baseline 匹配记录45/46/47。

- **step0 tick40966**：baseline/candidate 均 accepted=[]；candidate `NO_RAW_WORD_CHANGE`，无提案/提交；rows 与 baseline 相同（候选仅多 scan cost）。
- **step1 tick40967**：baseline accepted 7 条，其中旧 `NEXT0@0` 写 `(1,P0)=(1,2)=30`，另有 WRITE@32 写 `[1,38]=0` 使 actor1 window28 词 `[1,1,0,0]`(1100) 变为 `[1,0,0,0]`(1000)。
  - candidate 提案：actor1 window28 资格解码成功，冻结 derive 得 `NEXT0@28` 写 `(1,2)=31`；changed material read `[1,38]=0` 来源 A1 producer `S1:1:32`；同时新 NEXT0 读旧 P0 `(1,2)=30` 来源 A1 producer `S1:1:0`。`pci_global_validation.ok=true`（entries4、根可达4：S1:1:0/S1:1:32/S1:1:76/S2:1:28）；staged_versions 5字段，old_new_value_conflict 2字段：`(1,1)` old HALT 值3→生命周期2、`(1,2)` old `S1:1:0` 值30→新 `S2:1:28` 值31；`(1,2)` 旧版本同时被新关系读取（`read_by_proposed_new`）。
  - 最终并集字段 `(1,2)` 多值冲突（保留旧 NEXT0@0 写30 vs 新 NEXT0@28 写31），按预注册规则 `FALLBACK_FINAL_UNION_WRITE_CONFLICT`；`pci_committed.applied=false`、committed qualifications/new/superseded/lifecycle 全空、最终 actor1 S=3，accepted/rows 与 baseline 逐字段相同。旧写 `NEXT0@0` 既是新关系读取来源又是冲突写者：删除旧写会失去新关系输入来源并破坏旧生产，保留两者在当前标量字段 P0 不可能同时提交；固定旧/新优先均被禁止/不能解决标量冲突。
  - 成本显式：candidate 29831 vs baseline 29755；scan/attempt/closure/staged/lifecycle 分项记入 ledger。
- **step2 tick40968**：candidate `NO_RAW_WORD_CHANGE`，accepted=[]，rows 与 baseline 相同。全三步 candidate actual/control rows 与 baseline 相同（diffs[[],[],[]]）；候选仅产生提案与成本，无实际状态改变。
- **oldword_control**：step1 raw word change 记录1条但旧词解码 `derive_none`，无提案/提交；三步 rows/accepted 与 baseline 全同。
- **record_false 对照**：三步 after digest 与 rows 与 record=True actual 完全相同（C4 record_false_equal=true）。
- **负控**：候选全局验证器对循环互证（cycle_dependency/unrooted）、拒绝生产者悬空（dangling_producer/unrooted）、同值异源替代（same_value_source_substitution）三构造负控全部拒绝（C4=true）。
- **正式判据**：C1a 提案局部解码=true；C1 已提交新词生产=false；C2 功能保持/再生+后继=false；C3 staged 旧新继承成功=false；C4=true；C5=true；`pre_registered_positive_chain=false`，`positive_chain_count=0`。

## 3. 结构反证（限定候选类/固定输入，非一般不可能）

对 `U1-R-PCI-1` 在固定 G1 idx44 3步域的结构反证：候选能在 step1 用新材料词 1000 提议新 NEXT0@28 并完成全局来源验证（所有 read_sources 来源存活/有根、staged 记录区分新旧版本），但新写 `P0=31` 与保留旧 `NEXT0@0` 写 `P0=30` 在同一标量字段 P0 冲突，且旧写同时是新关系的读取来源；在冻结 U1-R 标量单值字段与不隐藏固定优先级的原子提交条件下无法同时保持旧写/来源与新写，按候选规则回退基线，因而无法进入功能保持/再生或后继生产。固定输入三拍 candidate 与 baseline 行/接受完全相同，无新机器能力。此反证仅限该候选类/固定输入，不推出其他固定合法输入或明确版本化/多值/时序组合扩展不可能。

## 4. 边界

仅固定1合法起点×4臂×3步调用（12，其中3次record=False状态对照）的有限工程执行；零自然/Stage9/10/M9/H2/D04；不重跑 U1H6/U1H7 旧矩阵、不把 U1H8 旧扫描/U1H5邻接/U1H9结果当新阳性、不扩旧样本、不重复 MAV-1/MLC-1 固定矩阵；未改冻结 `bases/U1-R/`、旧证据、A文件；未触碰 `uh2_i08_v8_target_fixture_g8zr8pk8/`。旧预检错误证据 `ae422e0d` 与旧预注册 `31255a75` 原样保留；V2仅更正 opening segment 后单独预注册并按授权执行一次。待 D 独立审计与 A 裁决。
