# M5 机器构造与零原生评估报告：实际接受写足迹、版本化材料来源与状态派生组织

- 日期：2026-12-31
- 角色：B/C/Codex 联合成果（候选/评估/测试/数学约束）；独立 D 审计与 A 最终裁决尚未进行
- 输入提交：`ddbd36dc9bff8613e496807b47f23823327b107e`
- 任务：`M5_ACCEPTED_WRITE_FOOTPRINT_VERSIONED_MATERIAL_AND_STATE_DERIVED_COMPOSITION`
- 状态：**候选工程评估完成（M5_ACCEPTED_WRITE_VERSIONED_STATE_DERIVED_PASS）；待独立 D 审计/A 裁决；零新自然运行，无 READY_TO_RUN，Stage 9/10 未过**
- 交付：
  - 合同 [M5_CANDIDATE_CONTRACT.md](../../artifacts/M5_ACCEPTED_WRITE_VERSIONED_ORGANIZATION/M5_CANDIDATE_CONTRACT.md)
  - 数学 [M5_ACCEPTED_WRITE_FOOTPRINT_AND_VERSIONED_ORGANIZATION.md](../../mathematics/M5_ACCEPTED_WRITE_FOOTPRINT_AND_VERSIONED_ORGANIZATION.md)
  - 候选源码 `artifacts/M5_ACCEPTED_WRITE_VERSIONED_ORGANIZATION/m5_candidate.py` SHA256 `b201879ec211032a32fd37ebe9555c211e12b103ff0e19cefcd2b28524809843`
  - 评估 `evaluate_m5_candidate.py` SHA256 `d2347804c98659e363c29d91ded09fe354e6a2ce6c6445e28deca1070597a74c`
  - 测试 `test_m5_candidate.py` SHA256 `a88b0d682168cbd0d9aa4413078e6a7ee1327b73edf196fbe429e6e09d1b697f`
  - 结果 `m5_capability_result.json` SHA256 `d8b5856d331f0bdb97e0454020a9c8feab88158c9c8daf56d5cc66754dc508d4`

## 1. §58 五问回复

1. **为何产生 M5**：D M4 审计确认有限固定通道共存/条件形成和变化值9首填保持，但反证：旧同值真实 accepted WRITE 6/9被值差保护覆盖；混合来源通道被旧写+驻留填满时 B 仍形成被误当 A 当前生产；普通 A→B→C 代数化简 `C=(c1+c2,c1+2c2+2,2m2+c2+2)`，27源固定上下文仅3种 C；固定三角色/三通道/固定 proc-propagate-combine 为研究者预设组织。A 关闭 M4-v1，开启 M5 解决实际接受写足迹、版本化来源、状态派生组织三缺口。
2. **继承什么**：冻结 U1-R 真实转移/accepted 写关系/首填/观察/历史/320 archive；D M4 同值9、首填9、混合来源、代数反证；M4/M3/M2/M1 有限正向与失败资产；D04/Stage/无自然边界。
3. **新问题**：如何用实际 accepted 写足迹（含同值）做预提交所有权/冲突仲裁而不覆盖旧写；如何在完整状态中版本化材料来源区分库存/旧版本/当前生产/阻断并约束形成反馈；如何让生产角色/位置/目标/规则由状态材料内容与版本历史派生而非固定角色通道公式。
4. **能力增量**：M5 固定域实测：同值旧真实 accepted 写9/9端到端保持且9/9产生新版本/预提交拒绝冲突组；首填9/9旧保持且候选同拍生产形成；混合库存不归因不形成；完整状态 provenance 使陈旧版本被忽略、反馈来源失效可单键恢复；状态内容派生不同组织位置/规则，单材料扰动改变形成位置，token变化使输出/形成P3种；新组织进入后继实际 accepted 生产/反馈。阳性支持独立审计，仍有限固定律/夹具，非自然/Stage9/10。
5. **失败如何修正**：若 D/A 仍证明冲突组整组拒绝不足、provenance 仅事后记录、组织仍固定网格/固定公式且无真正自组织、或代数仍退化/旧成本缺口，则按 NEGATIVE/边界关闭路线，不再加通道/角色/窗口/27重复，保留反证。

## 2. 实测结果（FACT，来自已提交评估 JSON）

命令 `python3 -I artifacts/M5_ACCEPTED_WRITE_VERSIONED_ORGANIZATION/evaluate_m5_candidate.py`；测试 `python3 -I artifacts/M5_ACCEPTED_WRITE_VERSIONED_ORGANIZATION/test_m5_candidate.py` 输出 `M5_TESTS_PASS`；**14/14 门通过**，`status=M5_ACCEPTED_WRITE_VERSIONED_STATE_DERIVED_PASS`。

### 2.1 实际 accepted 写足迹与统一提交仲裁
- 每个 step（含 record=False）调用冻结 `u1r.step` 获取同一真实 accepted 写足迹（旧观察仅 record=True 返回）；实际无 native=0 声明。
- **D 同值9控制**（源 base52产品60..62，目标材料初值=旧写值0/1/2；旧真实 WRITE 同值接受）：
  - 9/9 旧 accepted；9/9 最终材料值等于旧值（0/1/2保持）；9/9 旧 footprint 端到端保持；
  - 9/9 目标 provenance 从 INIT 更新为 `OLD_ACCEPTED_WRITE` 新版本 `(tick=1,seq=1,source=old:0:48:(0,2,0,0):WRITE,value)`，即使材料值未变；
  - 9/9 候选生产组因产品格包含 protected 目标被**提交前整组拒绝**（`M5_ARBITRATION_REJECT`, reason `protected_old_accepted_footprint`），0个候选写落到目标格；修复 M4 6/9 覆盖。
- **D 首填9控制**（源base52产品60..62，旧真实写80..82值0..2）：
  - 9/9 旧 accepted/首填/最终值保持，旧 footprint 9/9；旧新不冲突，候选同拍9/9生产+9/9形成。
- **混合来源**（源base52产品初值`(0,1,2)`，旧真实写格60=2）：旧写格60进入 protected；候选生产组整组预提交拒绝，最终通道`(2,1,2)`旧值保持，无 `M5_PRODUCE`、无 `M5_FORM`；记录 `M5_RAW_INVENTORY_NOT_EFFECTIVE_PRODUCT`，通道 provenance 显示旧写+INIT库存，`attributed_to_current_producer=false`。
- 旧 accepted footprint/首填最终对账覆盖所有行（修复 M4 row1特化字段）：commit 记录每个旧字段最终值与 preserved，旧中间 digest 与最终 inner/complete digest 分开。

### 2.2 版本化材料来源与有效贡献
- 完整状态 `M5World=(HistoryWorld,92格provenance)`；prov 参与 complete digest/checkpoint；无外部侧表。旧同值写/候选生产/形成/反馈都产生新 `(tick,seq,kind,source,value)` 版本。
- 有效产品条件要求三格当前拍 `M5_PRODUCE` provenance + source tag 与单元实际当前生产一致 + 值一致；陈旧/库存/旧写/阻断不满足。
- **陈旧版本**：步2阻断base0生产，A旧产品三格值仍完整（如`(1,0,2)`），但 prov tick=1；`effective_products` 仅 base12；正常形成 P `[1,0,0,0]`@24 vs 阻断后 `[1,1,1,2]`@24。
- **反馈来源失效/单键恢复**：步1后单键设A token=0，下一拍反馈读旧tick产品prov，记录 `M5_FEEDBACK_SOURCE_INVALID`/attributed=false，token保持0；单键恢复token=1仅改材料格0与prov条目0（各delta=[0]），H/credit不变；下一拍A重新生产（当前prov）并反馈恢复token1。
- 混合库存即使通道三态完整也不形成；raw inventory显式标非当前生产归因。

### 2.3 状态/历史派生组织（去除固定角色/通道/专用公式）
- 扫描所有21个对齐位置（0,4,...80）；非重叠内容签名+provenance来源识别单元；产品位置为单元后 `b+8..b+10`；空位形成取首个与现有单元span不重叠的全HOLE span；没有固定角色 bases/固定通道表/M3-M4专用proc-propagate-combine公式。
- 每单元统一规则由自身P系数和运行时操作数 `R=(token mod3, 材料三态和+provenance历史项和 mod3, tick mod3)` 解码；形成使用所有当前有效产品按base排序加权和+源系数和+R统一生成新P。
- **两不同合法初态**：
  - 源base0,P=(1,0,0,0)：起始单元`[0]`产品`[8..10]`，最终单元`[0,12]`，形成P`[1,2,1,1]@12`；
  - 源base52,P=(1,1,2,0)：起始单元`[52]`产品`[60..62]`，最终单元`[0,52]`（新单位形成在前方空位0而非固定下一槽），形成P不同；位置/目标/规则由状态内容派生。
- **单材料合法扰动**：把空白格12置0，形成位置由 base12 → base16；最终单元`[0,12]`→`[0,16]`。
- **输入/历史扰动**：token0/1/2 产生3种R、3种生产输出、3种形成P。
- **普通三拍增长**：步1源base0生产+形成base12+反馈；步2 base0/base12生产+反馈+形成base24；步3 base0/base12/base24生产+反馈+形成base36；形成单元下一拍实际 accepted生产/反馈，不是夹具手工启用。
- **因果阻断**：步2阻断base0或base12生产，有效产品集合分别为`[12]`/`[0]`，形成P分别变为`[1,1,1,2]`/`[1,2,1,0]`@24，正常为`[1,0,0,0]`@24；直接因果改变组合功能。
- 27源P回归仅作有限鲁棒性检查：27/27三拍生产形成反馈计数通过，形成新P仅26/27不同于源P（1例相等），不断言普遍非复制或代数不可约。

### 2.4 旧档案/工程/成本
- 认证320旧前像：触发0/320；inner digest/旧观察/H/credit 320/320精确，record=True/False完整状态一致；旧 provenance在306/320状态因旧写/状态变化更新（旧内态保持，complete state因新增prov字段变化）。
- 观察非干扰：record True/False inner/complete digest、prov、credit、H、checkpoint完全相等；record=False无事件/obs。
- checkpoint绑定候选源码/冻结7源+ROM pins/结构/成本/inner U1R/provenance；outer hash/structure/core marks/candidate source/provenance篡改均拒绝。
- 显式成本项：scan21、producer4、formation4、feedback2、arbitration/组1、version_update/格1、old_version_update/格1（触发拍）、conflict/拒绝组1、commit2；普通步1/2/3成本50/64/78，credit差额逐拍等于成本总和；默认archive最小credit14610远大于触发单拍成本，默认拒绝不可达；合成压力true/false对称拒绝。非触发旧档案成本0。
- 单键X-only只改1材料格+该格prov条目，H/credit保持不变；结构合法经冻结`st.legal`。

## 3. 边界、NEGATIVE 风险与待独立审计

- **固定元法则仍手设**：4对齐网格、span11、product offset8、统一规则解码/形成公式由研究者给定；虽然去除了M3/M4固定角色bases/通道/专用ops，并让位置/目标/规则随状态内容变化，仍未证明任意自生成元法则或无固定结构的自组织。
- **genesis provenance**：初始种子单元带完整状态 provenance `M5_GENESIS_UNIT`；旧档案全 INIT 故触发0；无预置种子如何自然形成未证；单键扰动可改核心 provenance 并保留识别，但不宣称任意材料自动成为组织。
- **冲突规则**：同值/重叠旧写采用整组预提交拒绝，旧保持但候选该组无同拍贡献；未做部分字段组合/重新路由；旧+新同拍贡献见于不冲突首填9及普通组织序列。
- **来源模型**：provenance 以字符串 source/seq 元组绑定当拍写者/形成源/旧写者，是候选状态一部分；验证有效生产依赖当拍追踪的 accepted 生产事件+prov；尚未证明跨重启/长历史任意版本合并/因果追溯的完整性。
- **代数风险**：统一规则/形成仍为模3固定多项式，普通历史可能可化简；27回归1/27形成P等于源P。独立 D 可给代数反证；本报告不宣称独立功能/开放进化。
- **旧账本/成本**：旧 `legacy_observation.after` 仍为冻结中间 digest，最终由commit记录；旧预提交仲裁在冻结层之后计算但阻止覆盖；非触发旧档案旧prov更新不收费以保持旧credit精确；D04完整微动作成本/来源准入未过。
- 无自然运行/READY/旧预算重用/冻结修改；Stage 9/10 未过；待独立 D 审计绑定提交后 A 最终裁决。
