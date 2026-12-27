# D 独立科学审计 · AUD-1057—1062：第二轮形成条件、瞬态产品及语义替代反证

- 受审 main **b4c04d7f9eaa75ce16d72d844412e7c2a0ebecf8**，基准 18fd4a5080740ddc77953dbafb686b59c8f26822；新增 48781d4e2009f21237dde12300215f20abd86488 与 b4c04d7f，共8变更。核对README/CHARTER/AGENTS/GOVERNANCE/PROJECT_MAP/CURRENT与artifacts/U1_R_UNIFIED/HANDOFF受审blob。
- **LIMITED ACCEPTANCE / READY（仅零原生科学接续，非 READY_TO_RUN）**。主候选真实形成条件重定位与有限材料反馈正证保留；第二轮field55瞬态及late WRITE44的独立净功能严格阴性；parity变体旧必要贡献替代反证成立，拒绝作联合保持候选。无其他代理，冻结物理不改，0原生，既有一次性授权CONSUMED_NO_RETRY。S01不变，GAP13/U10/Φ OPEN，9b/10未通过。

## AUD-1057 原件与确定性

18冻结依赖、45归档对象、44解压manifest逐项SHA核对通过。新两程序在 PYTHONHASHSEED=17/314 下由已归档的全程外部guard监控重跑，两个结果逐字节一致。每seed主候选input/age/gate各1560、derive36639；parity各450、derive11109，原生入口均0。作者主候选内置guard未包全部因果驱动，全程外部监控补足。上一轮文字勘误已接受且未覆盖旧审计原件。

独立程序严格锁定前序D纯函数、上轮审计与本轮证据，不执行作者驱动，用独立phase helper组合及潜伏H计算：原归档10完整后态checkpoint逐字节相同；主候选10 checkpoint SHA/image、offers/eligible/commits、actual GET/support、材料/控制、gate与cost相等，共20/20；parity未提供完整checkpoint，10阶段记录匹配，独立生成其10完整checkpoint SHA，不称作者完整检查点比对。原始23旧map逐一复算、两候选各18旧map出现及21个nonexact-old提交逐一诊断、全部9作者主候选切控与3 parity组切复算。额外同步与结构负控，合计1370纯模型阶段；input/age/gate各4110、derive95289；双seed独立JSON逐字节一致，0 native，所有投影合法≤GRANT。所有切除、状态替换均外部诊断而非机器行为。

## AUD-1058 第一轮净材料贡献与第二轮形成条件正证

主候选12处改动=11材料+1外构child517；parity 13处=12材料+1控制，额外row2.field55=1。二者初始H/X差异不新增，两原归档控制差异保留。实际固定F=[2,0,2,0,2]，RAW/主/parity旧map出现23/18/18；原始11必要旧map均出现，候选内逐切必要11/11/10，缺5个旧map在RAW一同切除也保F，不能外推全状态或所有旧功能。

净材料对照（列出与原归档相关而非所有原始位置）：
| 坐标 | RAW初→终 | 主候选初→终 | parity初→终 |
|---|---|---|---|
| row0.f54 |1→1|0→2|0→2|
| row0.f55 |0→0|0→2→0|0→2→1|
| row2.f9 |2→2|1→2|1→2|
| row2.f15/f16 |0→0各|0→2各|0→2各|
| row2.f17 |2→2|0→2|0→2|
| row2.f55 |0→0|0→0|1→1（外构）|

主候选净新增终态材料三坐标：row0.f54=2、row2.f15/f16=2；row2.f9/f17属于预置变化后恢复但其生产事件可被后继真实消费；SHA48 gate stage4 row0.f52=2不计作关系产物。切stage1 f54生产使后链消失而F保持；切stage5 WRITE44 row2.f9产物，F保持但row2.f9终1、P0终45而非46，field55无新事件；切stage6 SET0同样P0停45及R0=2，field55无事件。这是第一轮材料改变真正加工条件的独立因果正证，不仅是地址接力。stage6 SET0 actual GET (2,9)=2，support包含同一坐标。

## AUD-1059 关键纠偏：两行field55不是同一个产物；第二轮瞬态与净生产必须分账

**真实GET身份**：stage7 LOAD4B读取(2,55)=0（parity为1），绝不是同拍新生产的(0,55)=2；它与actor2的stage7 WRITE都由新P0=46激活、同前像读取，LOAD4B改变R0是读静态row2数据，不是消费刚生产的row0新材料。主结果limits.second_round_material_consumed_by_changed_LOAD4_target=true若解释为row0.f55由LOAD实际消费即错误，须改成“P0重定位使LOAD读取row2既有目标，并控制row0.f55后续写值”。真正消费(0,55)=2的是stage8 WRITE44的word w2 GET；字从0200变0220，输出依然row2.f9=2同值写，操作类别和目标均不变。

新增独立反证：
- 单切stage7 actor2写f55=2→f55全0，stage7 LOAD仍改变row2.R0=0，终点完整X/H同、成本轨迹同。并非先产f55再由LOAD消费它。
- 同切stage7/8 f55 writer，乃至全程切所有写(0,55)的actor2 map：主候选f55全过程0，第二轮瞬态不出现；旧F、row2 P0/R0和终点X/H完全相同，逐阶段成本相同。被新P0触发的控制结果是真实的，但该瞬态产品**不是末态形成或旧功能的必要贡献**。
- 同切stage8/9全部WRITE44（主候选、parity两臂）：两臂各自10/10后态X/H完全相同，10/10成本相同（tick/tape/cursor亦固定，故完整后态checkpoint等价）。晚期新字的提交、actual GET及活动不是独立功能；阶段8变化的w2单独没有生产性后继。此组切比作者单切严格。
- 切stage7 LOAD4B确实使主候选f55终2而非0、row2 R0终2而非0；切stage8 f55 correction同样终2。故控制到后写因果成立，但这是**撤掉纠正令瞬态留存**，不能据此认定本来瞬态具有独立净生产。LOAD7与f55 stage7 writer同切只留下row2 R0差，f55仍0；从上轮LOAD4B相位延迟恢复不能直接继承到本轮，本轮单切stage7 LOAD至终点未恢复。limits.feedback_group_delayed_but_repeatable=true如指本轮该边，证据不足，应限定为前轮的历史发现。

## AUD-1060 真语义切换与旧贡献替代结构反证

parity额外静态row2.f55=1，P0重定位后LOAD读它为1，actor2 stage8写row0.f55=1，stage9 WRITE44字0210奇arg转为SELF；与旧addr0 WRITE0201共享row0 P0/R0，同写(0,9)=2。

| 阶段9切除 | F | X/H与成本 |
|---|---|---|
| 旧writer |[2,0,2,0,2]|完整终态同|
| 新writer |[2,0,2,0,2]|完整终态同|
| 两者 |[2,0,2,0,0]|field9丢2，成本有差|

独立证实基线11必要在parity仍11出现但仅10必要，唯一丧失旧stage9 actor0 WRITE。新语义替代不等于增加旧功能。进一步先切parity stage8 f55=1生产（或stage7 LOAD），f55停2，self-write不出现；此反事实中再切旧stage9 writer则F失最后2，旧因果必要性恢复。即**语义切换实际造成旧贡献丢失，而不是偶然旧map缺席**。主候选不受撤销；parity的field55终1是净新增材料值但受外构数据与功能替代限制；不能以新材料数增加替代旧功能保持判据。结构反证只限同地址/同相位/同共享P0/R0及同值条件，非所有目标切换不可能。

## AUD-1061 固定输入启动及外构连接负控

作为D额外诊断，同步H=X两候选各测已有ABSENT、A=65、明=26126首拍+9ABSENT；未搜新token。六臂F分别[2,2,2,2,2]、[1,1,1,1,1]、[0,0,0,0,0]（两个候选相同）；旧11必要map出现0/2/2；目标field54始终0，row2 f9不发生1→2，第二轮生成链缺失。A/明首拍分别73/69输入变化；row0.f55虽为1/2，来自输入不是目标链。不得说整个系统无材料变化。仅撤预置child517而不改其余初始化及H/X，两候选旧F仍保、f54仍2，但row2 f9停1、f55全0，跨行材料重定位链失。故外构连接与历史起点均未解决；原同步分支不能并入自然轨迹。有限反证不推广到所有Unicode或构造。

## AUD-1062 全局科学裁决及下一步

阶段3/6/7获得更明确的构造性历史条件与加工目标改变证据，阶段8已有第一轮材料净生产及其控制消费的局部证据；第二轮独立生产性复用/闭合仍未实现。9b/10未通过。S01不变，GAP13/U10/Φ保持OPEN，不以模型阶段计为机器实算自然拍数。相对北极星，不能继续以增加静态构造格或迫使新字引发同值替代来称能力积累。

建议A优先从固定宽字符加工真实后像出发，明确恢复旧功能与形成新功能是否可同时实现，并把“新产品消失是否使后续独立加工与完整未来状态失去”作为新机制判据；先解决自主形成合法关系而非预置child，或诚实隔离外构连接工程账。归档历史分支应保留三净材料与P0重定位正证，在不同实际目标/非竞争相位研究新功能，但不得引入外部调度、搜优token、扩格/延拍或以两个同值冗余writer冒充递归积累。禁止越权启动原生。D仅增审计资产，不修订CURRENT/HANDOFF/MAP、冻结源码及原始证据。

证据：[独立程序](verify_jcc1b_second_round_parity_independent.py)、[完整复算结果](jcc1b_second_round_parity_independent_result.json)。受审头及旧原件SHA已锁定。
