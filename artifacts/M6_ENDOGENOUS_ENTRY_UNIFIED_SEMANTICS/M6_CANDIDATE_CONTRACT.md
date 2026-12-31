# M6-C 候选合同：无预授权标签的内生材料入口、统一主体版本语义与内部递归规则形成

- 日期：2026-12-31
- 角色：Codex/C 候选实现/接口/测试；B 数学见 [M6_ENDOGENOUS_ENTRY_UNIFIED_SUBJECT_VERSION_AND_INTERNAL_RULE_FORMATION.md](../../mathematics/M6_ENDOGENOUS_ENTRY_UNIFIED_SUBJECT_VERSION_AND_INTERNAL_RULE_FORMATION.md)；科学报告见 [M6_ENDOGENOUS_ENTRY_UNIFIED_SEMANTICS_REPORT.md](../../science/Q-GAP13-5_UH2_CONTINUOUS/M6_ENDOGENOUS_ENTRY_UNIFIED_SEMANTICS_REPORT.md)
- 输入提交：`53f6aa31918ff082554783fbc70b42d1c4128bdf`
- 状态：M6 第一版零新自然运行工程候选；待独立 D 审计/A 裁决；不授权自然运行/READY/Stage9/10
- 实现：`artifacts/M6_ENDOGENOUS_ENTRY_UNIFIED_SEMANTICS/m6_candidate.py` SHA256 `3e9ec639c59330de936b99e874825163aad40a113b81acbc13b98cf657c202f0`
- 评估：`evaluate_m6_candidate.py` SHA256 `0beddbe12e57dec71460ae9cb04894849a0a88be06894f834cd19cf8be27e824`
- 测试：`test_m6_candidate.py` SHA256 `cece7c29d14dbb150b95bd27cd8545dc3e6020e1dc9d97981c908b6e169d9ec9`（`python3 -I` 输出 `M6_TESTS_PASS`）
- 结果：`m6_capability_result.json` SHA256 `b0081db7d22a13304e886bd48528ef257b9381be7c4ceb6ee84951cd8840b04e`

## 1. 完整状态与严格版本域

- 完整状态 `M6World(state: HistoryWorld, prov: tuple[92])`，每格固定 5 元组：
  `(tick:int, seq:int, kind:int, writers:tuple[8]int, value:int)`。
  `writers` 为固定8槽：有效写者码升序唯一，其余以 `-1` 填充；INIT 为 `(0,-1,...)`。无变长字符串/无界序号/外部侧表。
- 严格 schema（`__post_init__`/restore/checkpoint）：
  - `type` 精确 int/tuple，拒绝 bool/字符串；
  - `0<=tick<=state.base.tick`（负 tick/未来 tick 拒绝）；
  - `0<=seq<=MAX_SEQ=4096`，非 INIT 需 `seq>=1`（负/越界拒绝）；
  - `kind∈{INIT,OLD_ACCEPTED_WRITE,OLD_ACCEPTED_FILL,OLD_STATE_CHANGE,M6_FORM,M6_PRODUCE,M6_FEEDBACK,SINGLE_KEY}`（未知拒绝）；
  - `value∈{0,1,2,3}` 且必须等于当前材料格值（越界/材料值不一致拒绝）；
  - 非 INIT 至少一个正写者码 `1..MAX_WRITER_CODE=999999999`，正码升序唯一后接 `-1`；空/非法/重复/溢出拒绝；INIT 必须 tick0/seq0/writer0/其余填充-1；
  - `SINGLE_KEY` 允许 tick>=0/seq>=1/正单写者码，但组织核心资格排除 SINGLE_KEY；
  - 生成时写者超过固定8槽则 fail-closed `ValueError('writer set exceeds fixed bound')`。
- 完整状态 digest 和 checkpoint 包含 inner U1-R-G1 + 92 provenance；外层 hash/结构/候选源码/冻结7源+ROM pins 校验；篡改拒绝。

## 2. 无预授权标签的普通材料内生入口

- 初态 `make_endogenous_fixture` 为合法普通状态：所有 92 provenance 条均为 `INIT tick0 seq0 writer0`，**无 GENESIS/SINGLE/专用种子标签**；row1 材料是普通部分 P/F（P 完整，F0/F1/F3 普通值，F2 为 HOLE），产品区空白。
- 冻结旧物理同拍真实执行：row0 active parent 的合法程序指令对 row1 目标格（F2）发出真实 accepted WRITE，将 HOLE 填为三态 `sig_a`；旧步观察返回该 accepted 关系。
- 统一当前快照：候选**只在冻结旧步完成后**读取 post-old 当前材料与 provenance；旧写填充产生 `OLD_ACCEPTED_FILL` 版本（tick=1, seq=1, 正旧写者码）。单元资格条件：
  - `b` 在 21 个对齐位置扫描，非重叠 span11；P/F 完整且 F 为 P 内容签名；
  - 核心六格 `(b+1,b+2,b+3,b+4,b+6,b+7)` 无 `SINGLE_KEY`，且至少一格 provenance kind为 `OLD_ACCEPTED_FILL` 或 `M6_FORM`。
- 故普通全 INIT 部分材料在实际旧写填充前 `recognized_units=0`；同拍旧写完成后组织 base52 被识别并生产/形成/反馈。对照：若初始材料已是完整签名但全 INIT，旧物理同值写仅产生 `OLD_ACCEPTED_WRITE`（非 FILL），候选 trigger=false、无事件。无任何标签预授权。

## 3. 统一主体/版本/生命周期/读取提交语义

- 每步先执行冻结 `u1r.step`（record False 也为同实际足迹内部调用；仅返回API不含观察/事件）。
- **旧写足迹与版本**：从 `legacy_observation.accepted` 逐字段收集真实 accepted WRITE（含同值/多写者）；row1 材料写入进入 protected 集合并生成新 provenance：
  - `HOLE→三态` accepted 写为 `OLD_ACCEPTED_FILL`；
  - 同值重写已具 `OLD_ACCEPTED_FILL/OLD_FORM` 核心格保持既有核心谱系 kind；
  - 其他 accepted 写为 `OLD_ACCEPTED_WRITE`；多写者同拍聚合所有正写者码到固定 writers 元组（D 双写者2码保留）；旧材料状态变化为 `OLD_STATE_CHANGE`。
- **主体作用域**：冻结旧步后 `row1 S!=1`（如旧 SEAL 将 S1→S2 出生）立即整步跳过候选，返回旧后继+旧版本更新，零候选事件/零候选写，旧内部 digest 精确保持、材料不变。**不再使用旧前像 units0**。
- **当前资格**：旧核心写改变系数1/2 使 F 签名失效，post-old 不识别 source52，候选不生产/形成 source52，只记录 `M6_INVALID_SIGNATURE_REJECT`；同值0 当前材料/签名不变则 source52 合法按当前值运行；由既有核心 fill谱系保持资格，非陈旧前像。
- **形成/反馈来源证书**：仅当本转移实际 accepted production 对该 base 存在（`accepted_production` 当拍记录）且产品三格 provenance kind=`M6_PRODUCE`、tick=current、seq>0、writers 元组=实际 producer code、value/材料=实际当拍输出时，形成才纳入 effective products、反馈才恢复 token。旧版本/库存/被阻断/未生产时即使材料值完整或 tag 看似匹配，也记录 `M6_FEEDBACK_SOURCE_INVALID`/raw inventory，不归因、不恢复 token。恢复检查点中的未来版本被拒绝；合法状态中旧产品版本无当拍生产不能复活 token。

## 4. 状态/历史派生组织与内部递归形成

- 无固定角色 bases/固定通道/专用操作名；21 个对齐位置扫描、产品目标为单元后三格、空位形成取首个与单元span不重叠的全HOLE span。分离不同合法初态、源位置与规则由内容与版本历史派生。
- 统一规则：`P=(p0,a,b,c)`；`eval_rule(P,R)` 为模3系数多项式作用于 `R=(token mod3, 材料三态和+provenance历史项和 mod3, tick mod3)`。
- 统一形成：所有当拍有效生产按 base 排序；`ysum=Σ(i+1)Y_i mod3`、有效源 P 系数和、源 producer writer code mix、R 共同生成 `P_new` 与签名 `F_new`；形成 provenance writers 集合记录实际贡献源 code 元组（而非单个来源标签）；新单元下一拍实际进入 accepted 生产/反馈并成为再形成有效输入。
- 实测三拍链：步1旧填→source52生产+形成B@0+反馈；步2 B@0/source52生产反馈+形成C@12；步3 B@0/C@12/source52生产反馈+形成D@24。第2拍单独阻断B或source改变新规则P；第3拍阻断C改变下一形成P，形成机制真实进入下一轮形成条件（有限固定元法则）。

## 5. 工程、成本与边界

- 成本项显式：scan每对齐基1(21)、producer4、formation4、feedback2/评估、arbitration组1、version_update格1、old_version_update格1（触发拍）、conflict拒绝组1、commit2。实测触发三拍成本 51/65/78，credit 差额逐拍等于总成本；默认archive最小credit14610远大于单拍；`_charge_credit`边界/合成压力对称拒绝；非触发旧档案成本0。
- 观察非干扰：record True/False inner/complete digest、prov、credit、H、checkpoint一致；record False无事件/obs。单键 `with_material_cell` 只改1材料格+1 prov条目，kind SINGLE、H/credit不变；核心资格排除 SINGLE。
- **明确边界/未闭合**：
  - 内生入口 fixture 由研究者配置普通部分P/F与真实旧writer程序；entry不是从全空白/任意自然开局自发产生，而是“普通部分材料+实际旧accepted加工填充核心”的有限路径；不外推任意全INIT状态或一般开放演化。旧档案320前像仍触发0/320。
  - 资格仅需核心至少一格为 `OLD_ACCEPTED_FILL`/`M6_FORM` 且无 SINGLE；其余核心可为INIT普通材料，是较弱入口条件，非全部材料经加工形成。
  - 固定对齐网格/span/系数解码/形成公式仍为研究者固定元法则；形成递归是贡献依赖与规则参数变化，不是任意可学习元律/自主语义；独立D可作代数化简反证。
  - 写者集固定8槽，超过8写者fail-closed，非完整联合贡献域；source code为整数编码，可读语义只在事件账本。
  - 冻结旧步先执行、候选在post-old当前快照上进行分组预提交仲裁；保留旧中间observe.after与最终digest分开；不是把冻结关系组合器改写为单一事务的形式化证明；旧+新冲突组整组拒绝。
  - 非触发旧档案旧provenance更新不收费以保持旧credit精确；成本抽象，D04未过；无自然运行/READY/Stage9/10。
