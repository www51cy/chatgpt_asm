# M5-C 候选合同：实际接受写足迹所有权、版本化材料来源与状态派生组织

- 日期：2026-12-31
- 角色：Codex/C 候选实现、接口、测试；B 数学见 [M5_ACCEPTED_WRITE_FOOTPRINT_AND_VERSIONED_ORGANIZATION.md](../../mathematics/M5_ACCEPTED_WRITE_FOOTPRINT_AND_VERSIONED_ORGANIZATION.md)；科学报告见 [M5_ACCEPTED_WRITE_VERSIONED_ORGANIZATION_REPORT.md](../../science/Q-GAP13-5_UH2_CONTINUOUS/M5_ACCEPTED_WRITE_VERSIONED_ORGANIZATION_REPORT.md)
- 输入提交：`ddbd36dc9bff8613e496807b47f23823327b107e`（A M4 裁决/M5 开启与授权绑定）
- 状态：M5 第一版零新自然运行工程候选；待独立 D 审计/A 裁决；不授权自然运行/READY/Stage 9/10

## 1. 身份、文件、完整状态

- 候选 ID `M5-AWV-v1`；法则 `M5-ACCEPTED-FOOTPRINT-VERSIONED-STATE-DERIVED-v1`
- 实现 `artifacts/M5_ACCEPTED_WRITE_VERSIONED_ORGANIZATION/m5_candidate.py` SHA256 `b201879ec211032a32fd37ebe9555c211e12b103ff0e19cefcd2b28524809843`
- 评估 `evaluate_m5_candidate.py` SHA256 `d2347804c98659e363c29d91ded09fe354e6a2ce6c6445e28deca1070597a74c`
- 测试 `test_m5_candidate.py` SHA256 `a88b0d682168cbd0d9aa4413078e6a7ee1327b73edf196fbe429e6e09d1b697f`（`python3 -I` 输出 `M5_TESTS_PASS`）
- 结果 `m5_capability_result.json` SHA256 `d8b5856d331f0bdb97e0454020a9c8feab88158c9c8daf56d5cc66754dc508d4`
- **完整状态**：`M5World(state: HistoryWorld, prov: tuple[92])`。`prov` 每格 5 元组 `(tick,seq,kind,source,value)`，绑定版本拍/序号/来源类型/来源身份/值；参与 `complete_digest()` 与 checkpoint。无外部侧表。
- 入口 `M5World.step(record=True)`，无兼容关闭开关。**每个 step 无论 record True/False 都调用冻结 `u1r.step`**获取同一冻结转移与真实 accepted 写入足迹；冻结观察为纯函数，record=False 仅抑制返回事件/观察，状态/信用/完整 provenance 与 record=True 完全相同。如实报告冻结调用，不称 native=0。

## 2. 实际 accepted 写入足迹与提交前仲裁

- 冻结旧转移返回完整 `legacy_observation`；从中取全部 `accepted` 关系的真实写入字段 `(row,col)->value`，**含同值写**与所有行，并取冻结 `firstfill`。
- `protected` 材料格集合 = 所有旧 accepted 写落到 row1 材料的格（无论值是否变化）∪ 冻结旧后继实际改变值的 row1 材料格。
- **旧版本更新**：即使旧写为同值，仍为目标格写入新 provenance `(tick_new,seq,'OLD_ACCEPTED_WRITE','old:actor:address:word:kind',value)`；旧 state change 写 `OLD_STATE_CHANGE`。旧写值/首填原样保留。
- **提交前分组仲裁**：候选先形成写提案组（生产组=产品三格+token；形成组=8格 P/F；反馈组=token+ack）；任何组只要有字段落入 `protected`，整组在提交前拒绝（`M5_ARBITRATION_REJECT`，reason `protected_old_accepted_footprint`），不消费 token、不清通道、不写任何字段。无冲突组进入 staged material/provenance，最终一次性合法提交。
- 旧 accepted footprint、protected 格、逐决策（accept/reject/fields/reason）、最终旧字段值、旧首填最终值、候选 applied writes 与 provenance 更新全部记录在 `commit`；旧中间 digest 与最终 `inner_digest`/`complete_digest` 分开。
- 对同值 9：9/9 旧真实 accepted 写最终值保持、9/9 产生新版本事件、9/9 冲突生产组被预提交拒绝、0 个候选写落到目标格；不再出现 M4 的 6/9 覆盖。
- 对首填 9（旧目标80..82，候选单元源在52产品60..62）：9/9 旧写/首填保持且候选同拍实际生产+形成（9/9）。
- **旧 provenance 更新成本**：触发拍对 protected 旧版本更新计 `old_version_update_per_cell`；非触发旧档案为保持旧 credit 精确不记候选成本（列边界）。

## 3. 版本化材料来源与有效贡献

- provenance `kind` 包括 `INIT/OLD_ACCEPTED_WRITE/OLD_STATE_CHANGE/M5_GENESIS_UNIT/M5_PRODUCE/M5_FORM/M5_FEEDBACK/SINGLE_KEY`；`source` 绑定旧写者（actor/address/word/kind）或单元内容源标签/形成源 bases/payload 等；`value` 绑定当次值。同值旧写、候选生产、形成、反馈均产生新 `(tick,seq)` 版本。
- **有效生产条件**：某单元产品三格被承认为本拍有效生产贡献，必须三格均为 `M5_PRODUCE`、`tick==tick_new`、`source==该单元当前 source_tag`、且材料值等于实际生产输出。形成只读取 `effective_products`；反馈也必须验证相同 provenance 条件再与期望输出比较。
- 库存/旧版本/被阻断/驻留材料即使三格完整也**不归因当前生产**：混合来源控制（源52产品格初值`(0,1,2)`，旧真实写格60=2）下生产组因 protected60 预提交拒绝，最终格60保持2；`M5_RAW_INVENTORY_NOT_EFFECTIVE_PRODUCT` 记录完整通道与 prov，`attributed_to_current_producer=false`；无 `M5_PRODUCE`、无 `M5_FORM`。
- **陈旧版本**：第2拍阻断 base0 生产时，A 的旧产品三格仍完整但 prov tick=1，不满足当前 tick=2；`effective_products` 仅含 base12，形成新 P 改变（正常 `[1,0,0,0]`@24 vs 阻断 `[1,1,1,2]`@24）。
- **反馈失效/单键恢复**：单键置 A token=0 后下一拍反馈读到旧 tick 产品 prov，记录 `M5_FEEDBACK_SOURCE_INVALID`、attributed=false、token保持0；单键恢复 token=1 只改1材料格+1 prov条目、H/credit不变，下一拍 A 生产获得当前 prov 并反馈恢复 token1。
- 单键 `with_material_cell` 更新该格材料与该格 provenance 版本（`SINGLE_KEY`），其他格/H/credit不变；测试显式记录 material delta=[off]、prov delta=[off]，并允许合法单键材料扰动保留组织位置识别用于因果测试。

## 4. 状态/历史派生组织（无固定角色 base/通道/运算符）

- **统一识别**：在 21 个对齐位置 `b∈{0,4,...,80}` 扫描；非重叠 span `b..b+10` 中若 `b..b+7` 为完整 P/F 且 F 为 P 内容签名（`sig_a/sig_b` 由 P 系数决定）、且核心系数/签名字段 (`b+1..b+4,b+6,b+7`) provenance 来源属于显式 genesis/formation/single-key 链（非 `INIT`、非旧写覆盖），则该位置成为识别单元。单元产品目标不是固定表，而是其内容位置之后三格 `b+8..b+10`。`M5_GENESIS_UNIT` 是合法初态中种子单元的完整状态 provenance 来源；旧档案初态全 `INIT` 因而触发0/320。
- **无角色名/固定公式**：没有 M3/M4 式固定 bases `(0,8,16)`、固定通道 `(60..70)`、`proc/propagate/combine` 三元公式。每单元规则由自身 P 系数 `(a,b,c)` 决定，统一解码：
  `eval_rule(P,R)=((a R0+b R1+c R2+R0+1),(b R0+c R1+a R2+R1+2),(c R0+a R1+b R2+R2+1)) mod3`；
  运行时操作数 `R=(token mod3, (材料三态和+provenance版本历史项和) mod3, tick mod3)`，由当前输入与完整状态/版本历史派生。
- **形成统一律**：本拍所有有效产品按 base 排序，计算加权 payload `ysum_j=Σ(i+1)*Y_i[j] mod3` 与有效源 P 系数和，结合 `R` 生成新规则词 `P_new=(1, ysum0+coeff0+R0+1, ysum1+coeff1+2R1+2, ysum2+coeff2+R2+1)`，在第一个与现有单元 span 不重叠且 11 格全 HOLE 的对齐位置形成新单元；无角色专用处理公式/无备用通道；位置由内容空位决定。
- **状态/历史派生证据**：
  - 两不同合法初态：源在 base0 的单元 span/products `[0,12]/[8..10],[20..22]`；源在 base52 的单元 span/products `[0,52]`（新单位形成在前方空位0，源在52，products `[8..10],[60..62]`），形成 P 与规则系数不同；位置与规则均由状态内容派生。
  - 单材料合法扰动：把 base0 初态空白区格12置0，形成位置从 base12 移到 base16；新单元位置因果改变。
  - 外部输入/历史扰动：token 0/1/2 产生3种不同 `R`、3种生产输出、3种形成 `P_new`。
  - 新组织进入后继实际提交/消费：普通三拍：步1源base0生产+形成base12+源反馈；步2 base0/base12同时生产/反馈+形成base24；步3 base0/base12/base24同时生产/反馈+形成base36；每个形成单元下一拍实际 accepted 生产/反馈，不是在测例中手工启用。
  - 因果阻断：第2拍单独阻断 base0 或 base12 生产，实际有效产品集合与形成 `P_new` 分别改变（正常 `[1,0,0,0]`@24；阻断A `[1,1,1,2]`@24；阻断B `[1,2,1,0]`@24）。
- 旧档案 active：320/320 inner digest/旧观察/H/credit 精确，触发0/320；旧 provenance 更新发生 306/320 状态（旧真实写/状态变化），record True/False 完整状态一致。旧 inner 保持；complete state 因 provenance 新字段而变化，非旧完整状态等同。

## 5. 成本、观察、检查点与边界

- 显式成本项：`scan_per_base=21`、`producer=4`、`formation=4`、`feedback=2/被评估`、`arbitration_per_group=1`、`version_update_per_cell=1`、`old_version_update_per_cell=1`（触发拍）、`conflict_per_rejected_group=1`、`commit=2`；普通步1/2/3总成本 50/64/78，credit 差额逐拍等于总成本。默认 archive 最小 legacy credit14610 远大于单拍成本，默认拒绝不可达；`_charge_credit` 边界和临时合成高成本 true/false 对称拒绝测试；非触发旧档案成本0。
- record True/False inner/complete digest、prov、credit、H、checkpoint 完全一致；record=False无返回事件/观察。checkpoint 绑定 candidate/law/结构/成本/候选源码 SHA/冻结核心+ROM pins/inner U1R checkpoint/92格 provenance；篡改 outer hash/structure/core pins/candidate source/provenance均拒绝。
- **边界/未闭合**：
  - 固定对齐网格(4)、span(11)、product offset(8)、统一规则解码/形成公式仍是研究者固定元法则；已去除 M3/M4 固定角色 bases/通道/专用公式，但非学习获得任意规则/运行时可重写元法则。普通27源回归仅作有限约束：27/27步1/2/3生产形成反馈计数通过，但形成 P_new 仅26/27不同于源 P（1例相同），不宣称普遍非复制/代数不可约。
  - `M5_GENESIS_UNIT` 是合法初态种子单元的 provenance 来源；旧档案不含此来源故不触发；若把普通初始材料直接当组织需经合法 genesis/单键演化，未证明无 preloaded seed 的完全自然出现。
  - 旧 provenance 更新在非触发档案不收费以保持旧 credit精确；触发拍才计版本成本；完整 D04 微动作成本/来源准入未过。
  - 旧 `legacy_observation.after` 仍为冻结层次中间 digest，`commit.inner_digest`为最终；统一 commit 通过预提交分组仲裁实现，不是在冻结关系组合器内部重写同一事务；旧同值写冲突组整组拒绝，不提供部分新贡献。
  - 无自然运行/READY/D04/Stage9/10；固定有限夹具结果不外推一般不可能。
