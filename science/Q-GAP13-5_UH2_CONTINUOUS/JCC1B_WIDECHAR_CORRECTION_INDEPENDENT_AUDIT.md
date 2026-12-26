# D-method · AUD-1003–1006 宽字符归因纠偏复审及消费者必要性反证

- 受审 main HEAD `63b66cf239a8e535fbc3280d5d802cf5becfbd27`，继承 D-method `7c89b19f5c1d547980542bf34b1187cb3c39e8f5`（原 A `0ee99d0fcdd7998c7a1e078564a805b96a89465c`）。变更5项，仅 CURRENT/HANDOFF、新A决策及设计程序/结果；冻结物理、原生档案、已消耗claim、前轮D原件未变。
- **裁决：ACCEPT_FINITE_CORRECTION / BLOCK_GENERAL_CONSUMER_PREDICATE_REUSE / NO_NATIVE_ADMISSION。** 上轮主要科学纠正已落实，当前窗口严格消费链为0仍成立；但新实现的 reader necessity 谓词存在实际误判，不能直接用作下一阳性科学验收。
- 同一执行者独立方法复核，不冒充另一代理/第三方签批。不改原A/CURRENT/HANDOFF、冻结物理、原生证据，不执行新增原生转移、不授权或认领。

## AUD-1003 身份及实际复算：通过
新程序SHA256 `c7afa5c5c9459d482bbc0f6abde55cdde950184211d28612b45e1b33573cb8ef` (blob `7adf1378ff789615d17d127e6c46e1a5f7ea7e61`)，结果SHA256 `5e5011c5243305be34d11ce060b1efa071370a1389661ad880fb9f83462c7cf0` (blob `331f1456445e8997a0854aa30da389850905a1d9`)。两种 PYTHONHASHSEED=17/314 运行A，逐字节同远端。已读取根入口/章程/执行规范/治理、MAP、当前追踪和HANDOFF，后两者已记录撤回及不预注册。
沿用上一轮D独立实现，而非调用A程序：INPUT/AGE/GATE 各48，derive 1104次，独立资格、冲突、提交和H更新；两臂16阶段×25字段=400/400一致。新A基线9/9边界摘要与SHA相符；上一轮D两臂完整18/18边界重新构造、逐字节恢复并与原档案相同。再验冻结18/18、实际原件45/45、解压manifest44/44及PASS_JCC1B_NATIVE_10/CONSUMED_NO_RETRY。0新增原生转移、0 forbidden entry。起点/预测终点保持上轮身份，后者仍为数学投影。前一D程序在其绑定原始A版本隔离副本实际重跑，旧gzip/摘要SHA均保持。历史文件A路径被本次覆盖，历史复算须使用受审固定提交，不能把旧A决定中的SHA与main当前纠偏文件混用。

## AUD-1004 纠偏主要量值：接受
- 旧exact 4条、new 4条，逐关系完整记录相符；新4条对应3个阶段×材料坐标，其中s7两个提案同一产物。
- 阻塞19键-阶段记录、拒绝69关系-阶段记录，阶段数组分别[0,0,5,2,2,3,4,3]与[0,0,17,11,11,11,12,7]；两臂COMMIT/Q/预算通过，但不代表所有关系均接受。
- 同G/H旧exact切除材料差s0/2/3（s0 ABSENT，只有s2/3是宽字符输入后的有值贡献），s4仅H差，s1/5/6/7无差。持续切臂8/8状态差只说明历史影响。
- 4个新生产身份本窗首先出现，字在INPUT相改变，未证明机器历史内生生成；无regime/stable组织及自然谱系结论。全邻接边5条（包括s3→4同值无读者自身变值）；全窗候选5条GET值均不等于源产品，正确到GET为止的保留/读者产出条件0，完整必要输出链0。此处无新原生科研能力。

## AUD-1005 新的具体反证：必要性谓词有误
A程序201–216行 reader_cut_necessary 删除 reader 后，使用 reader_specific_realization_lost = bool(base_real and not cut_real)；被删除身份不再进入 committed maps，cut_real必空。该谓词只测试身份记录消失，而非目标产物消失。249–250、282–283行将之当作必要性。实际独立同前像切除复算：
- 5个全窗候选，A reader_single_cut_necessary=TRUE 共5；实际该读者所生成的至少一个材料结果值在单切后消失共3；2条误报。
- s1产物(1,9)=0，s7两读者actor1/addr20与actor1/addr36各GET=1，分别都提案(1,9)1→0。切任一时，另一个仍提交相同产物，材料差为空、A的 material_result_changed 本身也为False，但 reader_single_cut_necessary 却True。联合切两者则(1,9)由基线0变为1。该实际投影反证表明：单切非必要，组切必要；不能把冗余生产者标为单独必要。
- 正确的输出必要性集合为 L(r)={(c,v)∈实际G→Y产物(r): Y⁻ʳ[c]≠v}；单关系至少一个实际产值必要当且仅当L非空。组必要性必须记录具体被切组与产值变化。仅比较全局某处材料改变仍不足以归到指定读者目标。
- 这是实际有限窗口的反证，非静态代码猜测。当前5候选的产品值均未连续保持至GET，因此当前完整链0不被该误报改变；未来若值保持候选出现，则原谓词可能把冗余读者误升为必要。

## AUD-1006 新的边界：保留应截止到GET，且读取不等于产品的因果依赖
A 190–196、236–237、263–268行把 reader 本阶段 Y_post_relation 纳入到reader的连续保留。读取发生在G，提交Y在读之后；真正消费可以覆盖其输入材料。要求Y仍等于输入产品是额外“不销毁输入”的谓词，而不是一般消费的必要条件。独立程序用逻辑夹具（非合法机器状态/非运行）证明区别：输入值1跨相保持到GET，读之后Y变0；正确到GET条件True，额外要求Y保持条件False。当前五候选因GET本身值不等，无新增正例。
必须进一步区分：(a) 有时间顺序且相位可观测的材料值连续性；(b) 实际GET；(c) 对指定输出的单关系/组关系必要性；(d) 被读取的特定旧产物值对新产物的因果必要/贡献（仅切整个reader不能证明）；(e) 来源于机器历史而非外部供应。为(d)需要合法的、事前明确的同前像/匹配产品值或生产来源负控，并验证其他有效条件与真实读者语义；不能用非法状态或观察器修改物理。值连续到GET是可操作的有限相位判据，不自动证明不可见的微步版本身份或全部H因果。不要把同坐标、同值或阶段共现提升为递归积累。

## 科研裁决建议与全局边界
本轮实际修正已使A结果与上一D有限科学事实一致；新增科研贡献是对**必要性误报的两个实际反证及消费时序边界**， 不是新增机器计算能力。GAP13/U10/Φ OPEN；9b/10未过。停止原8拍确认计划的结论不变。下一研究直接把以上判据修复融入“机器产生→真实材料与机制保持→GET→特定产物因果贡献→再形成”的可反证科学设计，不开启单独通用门禁修补、无目标延长计算或增格。若未来有严格候选，先证产品值/产生来源干预与组切，才讨论独立预注册及明确新一次性授权。不签发任何新运行凭证。

## 可复算证据
执行 `PYTHONHASHSEED=17 python -B science/Q-GAP13-5_UH2_CONTINUOUS/verify_jcc1b_widechar_correction_independent.py`（314亦相同）。
- [独立复核程序](verify_jcc1b_widechar_correction_independent.py) SHA256 `dd469de07f47738f8479499c104db34bde441f5aa0fee88b49abf9f4cfac0697`。
- [本轮结果](jcc1b_widechar_correction_independent_result.json) SHA256 `a4bbdc820752c3223bf940fc8eeeeb547fbd11810e4336997dbae0cb2a00bc30`。
- 继承完整阶段及预测检查点档 [jcc1b_next_widechar_independent_details.json.gz](jcc1b_next_widechar_independent_details.json.gz) gzip SHA256 `45dcb2dc98032329c5713a9d15580c6e689353426ea094b90f2f10ed095b07b2`，解压 `65b605fcee45fb65ef7f29abc5a17582756528ff713d01cb6179baeb644aaf8d`。不重复归档旧原件；本轮输出两种hash seed逐字节一致。
