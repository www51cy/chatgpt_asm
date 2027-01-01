# U1H10 V2 持续输入下功能保持/再生与分阶段旧新生产继承：实际执行报告

- 任务：`U1H10_CONTINUOUS_INPUT_FUNCTION_PERSISTENCE_REGENERATION_AND_STAGED_OLD_NEW_PRODUCTION_INHERITANCE_CONSTRUCTION`
- 角色：B 形式/结构 + C/Codex 独立候选与固定输入有界实际构造（待 D 独立审计、A 最终裁决）
- 输入基座：`4edd21c5b2fc5e5967e216f32bac41f20fd410c2`
- 预检错误证据（保留）：`ae422e0d`，`u1h10_error_result.json` SHA256 `5913eccb9a5de7161260dbbe94a7c4359dd0d9a9e2b81a55985b088767f8066e`（此前零转移停在 opening segment 笔误）
- A 纠偏授权：`decisions/A_U1H10_PREFLIGHT_ERROR_ADJUDICATION_AND_CORRECTED_V2_AUTHORIZATION.md`（commit `0fd36120`）；用户授权更正 segment 后新预注册单次执行
- V2 预注册先提交：`a6779994b8302ebc32fddf4488942f48125ec597`（仅更正 G1 idx44 segment 为实际 `store/writer/segments/000000696321-000000696592.jsonl.gz`；候选/判据/4臂3步矩阵/边界不变；旧预注册 `31255a75` 不改）
- V2 runner 原样状态：`U1H10_PREREGISTERED_MATRIX_NO_POSITIVE_CHAIN`；12 次调用（1×4×3，含3次 record=False 状态对照），`errors=[]`，`pins_ok=true`，baseline 三步逐字段匹配 G1 45/46/47，`positive_chain_count=0`
- 交付文件：
  - `artifacts/U1H10_.../U1H10_PREREGISTRATION_V2.md`（SHA256 `edec7b8e7d0103b43581c2876fcb48e57c7a23a8f1f9470fadd0985ccb8e672f`）
  - `.../u1h10_runner_v2.py`（SHA256 `13f8a13b56ac17d1d46fa558aa2e6407c1bb5f4d8cf89cb1600505a65bbebb4f`）
  - `.../u1h10_pins_v2.json`（SHA256 `4f411c660ceaa2faad1172c97c7417244b1c1471020f0f76ce1883834a4c384c`）
  - `.../u1h10_v2_result.json`（SHA256 `c802391003df2fcd30d8ee4bb2289e0cb0f902d03aabdefdd180ad1ec2ad2e90`）
  - `.../u1h10_v2_events.jsonl.gz`（SHA256 `b0539ed69e036e18cded76f7b0e9a9d53750404925eda9eab04505c9a8993749`）
  - `.../test_u1h10.py`（6/6 通过）
  - `mathematics/U1H10_CONTINUOUS_INPUT_FUNCTION_PERSISTENCE_REGENERATION_AND_STAGED_OLD_NEW_PRODUCTION_INHERITANCE_CONSTRUCTION.md`
  - 本报告

## 1. 实际执行结果

固定 G1 `idx=44`（record tick40965 unified image tick40966 cursor5 tape8，3步 ticks40966–40968），4臂 baseline_current / candidate_pci_actual / candidate_pci_oldword_control / candidate_pci_actual_record_false。候选 PCI-1：冻结首轮后，对 raw material word change 且同次 S2→3 的 active actor 仅恢复 S=2 作资格解码 basis，冻结 derive 读实际新词；全局验证所有 kept+new entries 的 read_sources（全声明生产者存活、值匹配、stage 顺序、无环、根可达、同值异源拒绝）；记录 staged old/new versions；冲突/非法/验证失败原子回退首轮；提案与提交严格分账；`record=False` 与 True 同状态；显式 scan/attempt/closure/staged/lifecycle 成本。

- **step0 tick40966**：baseline/candidate accepted 均为空；candidate `NO_RAW_WORD_CHANGE`，rows 与 baseline 相同；仅成本差异（29659 vs 29636）。
- **step1 tick40967**：
  - baseline accepted 7 条，含旧 `NEXT0@0` 写 `(1,2)=30`、WRITE@32 写 `[1,38]=0` 使 actor1 window28 四格词 `[1,1,0,0]`(1100) → `[1,0,0,0]`(1000)。
  - candidate 提案：raw word change actor1@28；资格解码成功，冻结 derive 得 `NEXT0@28`，writes `[[[1,2],31]]`；changed material read `[1,38]=0` 来源 `S1:1:32`；新 NEXT0 读旧状 P0 `(1,2)=30` 来源 `S1:1:0`。 `pci_global_validation.ok=true`：entries=4、根可达4（S1:1:0, S1:1:32, S1:1:76, S2:1:28）；staged_versions=5 字段，其中 old_new_value_conflict 2 字段：S `(1,1)` old HALT值3 → 生命周期2、P0 `(1,2)` old `S1:1:0`值30 → 新 `S2:1:28`值31；`(1,2)` 旧版本同时被新关系读取（`read_by_proposed_new`），`(1,38)` old版本也被新读，`[0,38]` old保留未参与。
  - 最终并集字段 `(1,2)` 多值冲突：保留旧 `NEXT0@0` 写30 与新 `NEXT0@28` 写31；按预注册规则 `FALLBACK_FINAL_UNION_WRITE_CONFLICT` 原子回退首轮：`pci_committed.applied=false`、committed qualifications/new/superseded/lifecycle 全空、最终 actor1 S=3；accepted/rows 与 baseline 逐字段相同（实际 inc accepted 7、rows 同基线）。旧写 `NEXT0@0` 同时是新关系的读取来源：删除旧写会破坏新关系来源条件，保留旧写则标量 P0 不能同时提交31；固定旧/新优先均禁止或不能以通用方式兼容。
  - 成本显式：candidate 29831 vs baseline 29755；scan/attempt/closure/staged/lifecycle 分项记入 ledger；提案路径确有成本但仍回退。
- **step2 tick40968**：candidate `NO_RAW_WORD_CHANGE`、accepted=[]；rows 与 baseline 相同。三拍末 candidate actual/control rows 与 baseline 完全相同（result `rows_diff_actual_vs_baseline_per_step` 全空），候选无任何实际状态改变/新能力。
- **oldword_control**：step1 raw change 记录1条，但旧词解码 `derive_none`，无提案/提交；三步 rows/accepted 与 baseline 全同（C5=true）。
- **record_false 对照**：三步 after digest/rows 与 record=True actual 完全相同（C4 record_false_equal=true）。
- **负控**：`validate_global_sources` 对循环互证、拒绝生产者悬空、同值异源三类构造负控全部拒绝（理由 cycle_dependency/generation_order/unrooted、dangling_producer/unrooted、same_value_source_substitution）；C4=true。
- **正式判据**：C1a 提案局部解码=true；C1 已提交新词生产=false；C2 功能保持/再生+后继=false；C3 staged 旧新继承成功=false；C4=true；C5=true；`pre_registered_positive_chain=false`，`positive_chain_count=0`。

## 2. 结论、结构反证与边界

- 本轮实际执行12调用无一错误，验证了 U1H9 修复项：全局 read_sources 检查、端到端三负控拒绝、提案/提交严格分离、`record=False` 状态一致、显式成本、旧词控制 rows/accepted=baseline；未出现实现/判据缺陷。
- 但固定输入实际结果无新能力：候选虽在 step1 提出新词 `1000`→`NEXT0@28` 写 P0=31（材料词读取来源真实、全局有根、staged 版本可追溯），但旧 `NEXT0@0` 既提供新关系输入 P0=30 又与新写 P0=31 在冻结标量字段冲突，原子回退后与 baseline 完全相同，连续三拍无功能保持/再生或后继生产。对具体候选类 PCI-1 在该固定 G1 idx44 域给出严格结构反证：限定于冻结 U1-R 标量单值字段、不隐藏固定优先级、不覆盖输入且无跨步持久版本层的同拍资格-回退规则无法同时保留旧写来源与新写；需要明确通用版本化/多值/时序组合扩展（必须另立具体候选、预注册、独立审计）而非固定优先级或删除冲突方。非一般不可能证明，不证明其他固定合法输入或扩展物理不可能。
- 旧预检元数据错误证据 `ae422e0d` 与原预注册 `31255a75` 完整保留；V2 仅更正 opening segment 并先单独提交预注册后执行一次；未改 V2 契约/判据/参数/扩窗/隐藏重跑；未改冻结 `bases/U1-R/`、旧证据、A文件；未重跑 U1H6/U1H7 旧矩阵、未把 U1H8 旧扫描/U1H5邻接/U1H9结果当新阳性、未扩旧样本、未重复 MAV-1/MLC-1 固定矩阵；未触碰 `uh2_i08_v8_target_fixture_g8zr8pk8/`。无自然/云/无界搜索/预算/READY/M9/H2/Stage9/10/D04；待 D 独立审计与 A 最终裁决。
- 测试：`python3 -I .../test_u1h10.py` 6/6 通过；只读验证执行结果/ledger/pins/旧错误保留/12调用/基线匹配/step1提案与冲突/判据官方真假/C4负控与record_false/成本公式；未执行新转移。
