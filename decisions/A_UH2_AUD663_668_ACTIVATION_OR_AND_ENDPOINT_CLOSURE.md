# A · Q-GAP13-5 AUD-663—668激活OR、有界约束与端点相位闭包（零转移）

- 角色：A；基线 HEAD `e96d31da`（D审计；受审提交 `65eabcea`）。
- 输入：[D普通内容约束审计](../science/Q-GAP13-5_UH2_CONTINUOUS/ORDINARY_CONTENT_CONSTRAINTS_AUDIT.md)、[产品使能v7](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `e8d5d3cf…`）、[有限闭包](../science/Q-GAP13-5_UH2_CONTINUOUS/bounded_finite_closure.py)（hook版SHA256 `961265b0…`；输出JSON保持`34465734…`）。
- 结论：**接受AUD-663—668 LIMITED ACCEPTANCE；纠正US1/UH2新读者激活必要性为D9 OR D12，分离US1与UH2不同转移律支持；将OCC改为有界见证/证据准则非五条普遍律；使用冻结相位纯闭包从实际端点15/12派生一步可达读取清除路径及模型边界阻塞；零机器转移；无新原生调用/预算/网格/候选/冻结修改；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、US1与UH2激活子集及必要性纠正（AUD-664/665）

- **US1原生规则**：US1文档化激活为声明reads∩delta，不使用UH2 effective target-window支持。
- **US1 both held-material history子集**：empty→0；`{9}`→actor0 addr0 + actor1 addr48（2）；`{12}`→actor0 addr0 + actor2 addr48（2）；both→3。新读者actor0 addr0在每个非空子集均offered target15=2，active关系写目标不冲突；条件关系阶段结果，非原生复放。
- **UH2固定链子集**：empty0；`{9}`3；`{12}`3；both3（有效目标窗口支持）。故US1 counts0,2,2,3与UH2 0,3,3,3不同；`us1_vs_uh2_identical_transition_law=false`。
- **旧错误**：上一版`fixed_NEW_reader_relation_requires_both_keys_for_activation`与`us1_...`用支持集包含冒充必要性，报告true；实际假。两者新读者在`{9}`与`{12}`单独子集均激活。
- **纠正字段**：
  - `fixed/us1_NEW_reader_relation_requires_both_keys_for_activation=false`。
  - `fixed/us1_NEW_reader_relation_requires_D9_or_D12_for_activation=true`。
  - 两者`new_reader_target15_supply_survives_each_nonempty_subset=true`。
  - 记录各自support keys per relation与子集结果；US1 actor1仅{9}、actor2仅{12}，fixed三关系均{9,12}。
- **分离谓词**：精确word形成需P9 AND P12（指定材料干预）；已成形的读者激活为D9 OR D12（US1与UH2皆然）；其他关系支持集独立，US1与UH2不是同一转移律；新target15供给在任一非空子集下存活（条件于固定材料/guards/信用）。

## 二、OCC约束修订：有界见证与证据准则（AUD-666）

- **不再声称五条普遍律**：输出改为`bounded_ordinary_content_constraints`，每条含`scope`与检查结果。
- **OCC-C1**：保留为bounded witness（材料内容编码关系word并同时作有效读/窗口内容；仅fixed/US1/continuous归档scope）。
- **OCC-C2**：修正为bounded witness：形成AND与激活OR，US1/UH2支持集不同且非同一律。
- **OCC-C3**：保留为bounded witness（连续上下文产出无需新读者locus/新offered目标）。
- **OCC-C4修订**：实际材料改变并非普遍必需（历史清除/保留/冗余贡献可有效）；观测因果效应与provenance需要，不能仅凭commit或新结构；记录条件纯阶段v2,d1 stage2 `changed_writes=[]`而清除history delta12的有界例子（非原生）。
- **OCC-C5**：改为evidence boundary非物理律：同事件无后续归档调用故端点产物15/12未来读者未观测，不能推断不可能；条件递推非原生/归档；不拼接归档。

## 三、端点产物15/12的冻结相位纯闭包（AUD-667）

- **模型复用**：`bounded_finite_closure.py`仅添加可选`hook`参数，在正常脚本路径返回前暴露既有`closure_step`/边界常量；不改变任何模型语义；正常运行输出JSON哈希仍为`34465734…`（逐字节未变），脚本哈希更新并记录新manifest。
- **显式固定输入/物理条件**：由归档fixed/continuous call1端点state（rows/history/tick2/cursor2/tape长度3全ABSENT=1114112/credit12539或12531/unified）直接进入冻结相位纯闭包；纯闭包执行input/age/gate/derive/compose/Q/credit；未调用原生step/advance；未探索其他输入token；不是新原生调用。
- **fixed端点产物15**：
  - 端点delta仅`[[0,15]]`；下一纯闭包step gates/releases空、status COMMIT、requested/charged40709、credit_out12539（每拍规则）。
  - 有效support：actor0 addr0 keys `(0,15)`决策true；actor1/2 addr48空。product15被既有actor0 addr0读者读取。
  - 写入field15=2为同值写（changed_material_writes=[]）；清除delta15；step后delta空；reader地址集合与端点offered相同；committed targets `{[0,15]}`为端点offered targets子集（无新供给目标）。
  - next state cursor3=tape长度、tick3=模型tick bound→EOF/tick有界阻塞。
- **continuous端点产物12**：
  - 端点delta仅`[[0,12]]`；下一纯闭包step gates/releases空、status COMMIT、requested/charged40717、credit_out12531。
  - 三关系actor0/1/2 addr48均读取delta12决策true；写入11=2,12=2同值（changed_material_writes=[]）；清除delta12；step后delta空；reader地址集合不变；committed targets为端点offered targets子集。
  - next state cursor3=tape长度、tick3=模型tick bound→EOF/tick有界阻塞。
- **分类与边界**：两UH2端点均有**一步可达的既有读者读取并清除端点产物路径**，无新材料改变/新读者地址/新供给目标；之后在固定模型边界（tape长度/tick bound）有界阻塞，不等同物理不可能；不证明其他输入/物理条件下路径，不预装递推。
- **分离对比**：US1端点product15属不同转移律（reads∩delta），未送入UH2纯闭包，仅归档联合控制；widechar外部token改变同拍offered（3/2 vs0）为外部物理源，不拼入；E5 gate/TTL独立D04 v0.3谱系README哈希绑定，不拼入。

## 四、边界与下一步

- 接受AUD-663—668；全部工作零机器转移/只读归档/纯函数与冻结相位闭包；未新建候选或UH-3、未改冻结/旧入口/GRANT/旧证据、未申请或消耗预算、未运行原生调用/自动网格；MAP无节点或边变化；GAP-13/U10/共同Φ OPEN；9b/10未通过。
- 下一步（零转移）：可在端点一步路径与有界阻塞约束上，对固定输入/物理条件之外的变化保持未探索边界；优复用已绑定纯闭包/归档与既有widechar/gate独立证据，不重复普查、不建重复通用转移平台、不预装递推；任何新候选/实验须新预注册+独立D准入+用户明确授权。


## 后续更正（AUD-669—674，2026-12-25）

- 端点step区分effective support与direct supply：fixed15为旧目标读+R0 field4值2，continuous12为目标窗口支持而选中值field11；均非直接供给/不证明新供给路径。完整reader loci/target-value映射与端点相等；changed writes改对pre_rel；EOF/tick为外部停止条件非结构阻塞；剩余1 token至多一步；空delta为不变物理阶段局部静止非全局吸收。新增81三元指令/冲突表角色与局部修改结构约束：op7 [2,1,2,2]指令不支持但表index2=2；81局部内容中36结构distinct reader+新target、13 reader既有target、14支持无distinct、18仅表；op7单cell 8个中2个形成distinct reader+新target。探针构造非内源可达。详见 [AUD-669—674](A_UH2_AUD669_674_SUPPORT_SUPPLY_AND_ORDINARY_CONTENT_ROLE.md)。
