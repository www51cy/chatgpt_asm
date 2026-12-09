# C §60 REGISTER-RELATIVE-JUMP — 自然比较与加工组织解释
状态 READY_FOR_D（结果解释已交付，候选科学目标未达；非独立总验收）。2026-12-09；开工与提交前HEAD d6d44d772ecf51776daf46d2c9a448dad4ca72fa；AGENTS 1c77472008298cc72f96b9fccbcb0389c4feb8ec、README 91255d1f7f8a846d7e3a26d82f29f816fed52f72、CHARTER 99af80da50f397b1b65bce400564691a71fdf0a3、CURRENT 295a47a5e2bfdefc507f5ed0c5258a824a076fe0、HANDOFF d8eeb9eab56c336f73ec9b8d2a647ec245ac80a5 已读取。D准入 science/U1_REGISTER_RELATIVE_JUMP_PREFLIGHT.md blob4d6b0c5eec598a24b191ec68332ed994ac6f145c；Codex比较 COMPARISON_RESULT.md blobf21236aa321d12025e080491770e9ca94d5070fa；facts 1e5019a372e9b620413e11bc0254ad2427f9df0c；runner 3719f0d575af61aab4067115f4341bbcfefb2598；候选 aa7bb061790ad6ae332a6aff5c67a81d4fb65e03。零新增机器step/fetch/恢复、零反事实、零输入搜索。
## FACT（C本轮直接静态提取）
通过GitHub精确ref取得两臂events.json.gz的base64，实际解码gzip/DEFLATE并解析完整JSON：base blob235f388e4c1b59fba046e0eb5171bc98bbcf1992、candidate 4ac15406a2086a3461c7013146f7c4029fe16f0e。按writer/recipient分组copy_checks、actual_read且writer!=recipient，统计不同ptr；按uid统计trace+flow的op与blocks；按原生events取ALLOC/BIRTH/RECLAIM。未重算压缩原字节SHA/CRC，未独立解析两全量逐拍状态文件。实际读取两臂cp_16384.json（base d0f5c5251f808fef0b012a7755a24380d572fa32，candidate 857438127346511417664721043b8fb89784aaf4），解码typed pool_state及nodes；两者next_tick16385，未恢复或重算checkpoint SHA。
|pair|base程序子写检查/actual_read/不同有效ptr|candidate同口径|
|---|---|---|
|0→1|88/88/44|88/88/44|
|1→2|44/44/44|44/44/44|
|1→3|571/410/44|4/2/1（78）|
|3→4|140/115/44|无此pair|
|4→5|175/175/44|无此pair|
|5→6|191/191/44|无此pair|
|6→7|205/205/44|无此pair|
|7→8|10/10/9|无此pair|
上述是原生记录谓词，不是全部物理源版本认证；provenance/copy_checks仅程序区，不由缺行推出状态区无写。0→1首1462末1941、1→2首2779末3252，两臂相同；原1→3首11572末16970，候选首37831末37998；候选两次有效同址均地址78。注意base 3→4及6→7全窗统计含出生后对子代写入，不能全称出生前建造；不能用总数充当跨代独立功能。
UID1全窗op0..8计数 base [2054,1640,1978,2363,210,60,272,354,2455]，candidate [3099,632,687,272,54,218,167,139,8321]。UID0/1/2候选JUMP分别4/8321/1127，目标位移3/8293/1064；合计9452 JUMP，9360目标改变，92无位移。10695为全部flow，1243缺jump_reg字段为非JUMP，不应称1243次JUMP reg=None。base trace35193、flow12801；candidate trace28500、flow10695。trace不是实际_fetch_code调用次数。候选总blocks60（UID0=4、UID1=56），base各UID0..7=4/17/0/17/26/19/24/0；不能由blocks更多推断功能更好或新pair得到全部保护。
## 实际首处分歧与第三事务
4371 UID0 PC3 LOAD arg7 ptr0；4372同PC4 arg1 JUMP，base next6、candidate reg2 next2；4373 base READ而candidate WRITE child1，4374 candidate LOAD7，4375 candidate reg0 JUMP回6；base 4377、candidate4380 RESEAL_IGNORED。此为直接控制路径差异与候选新增寄存器消费者；出生后写入候选不能无完整守卫/材料前像直接认定异值改变。Codex报告首次全节点状态差仅PC（C核原生flow，未独立全状态逐拍核验）。原生events直接核：candidate 5175 RECLAIM0并同拍ALLOC1→3，base 5269发生同类事件，候选资源获得早94拍。5179候选UID1 PC5 arg3 reg1 JUMP→7（原公式9）；5177/5178连续READ，5178 READ ptr8后寄存器1进入JUMP，5179新控制消费者实际出现，5180 PC7 self WRITE；base最早第三事务JUMP5273 PC5 arg3→9。非同拍匹配背景，不把5179对照5273当单次因果反事实。候选控制消费不是内生形成独立新生产机制的证据：该直接端口为外部定义的固定候选元法则，实际程序执行为自然，二者必须分账。
s16385原UID3 pending92格已填，candidate UID3 pending0格已填；base validated含(1,3)，该pair leases 68..83共16格历史记录（满填释放下不能称当前活性），candidate仅旧(0,1),(1,2)。窗口[5175,16384] UID1 base READ919/WRITE1224/NEXT1903/JUMP1970，candidate READ58/WRITE7/NEXT16/JUMP495；base在5269才ALLOC所以窗口不是同事务起点严格匹配，差94拍不能解释为单独因果；base copy_checks 1→3已有483，candidate0；base UID1 blocks11、candidate0；UID1程序门写187/205，不证明门为根因。候选最后仅UID3 pending，3个非空格（Codex终点节点摘要，未独立逐拍重建），无live。候选后来确有两条有效检查，不称验证永久不可能。
## 科学解释与决定建议
继承RM1：K4/K5/K6、§47组织生成条件与§59 NOT_IDENTIFIABLE，不重开旧单地址追踪；两臂共同前两次生产及程序复制覆盖支持原有能力在前缀继承，但第三次生产时旧加工组织未完整保持。继承RM2：实际消费者区分功能，新增JUMP直接消费reg已经实际表达（4372、5179），但无独立新生产性角色B、无与旧A共同完成的生产、无下一递归周期；不是因为候选没触发。0个达到严格共同生产准入的已识别候选，不是全历史穷尽证明。继承RM3：此次唯一结构变量真实比较已给反证，候选扩大局部目标域却在固定环境下破坏继续生产表现；拒绝“目标可达域扩大即可改善生产组织”的充分性推断。寄存器同时承载数据与新控制选择，旧复制环依赖时序，增加直接控制消费会改变其执行语言；是可追踪的物理解释，不证明该冲突是全部退化的唯一必要机制。无匹配局部反事实，不归因某单门写、保护或资源。候选没有通过继承性发展要求，建议A结束该比较、保留独立负证据、不升级主U1、不调公式/扫输入/补跑。不提出第二候选；暂无新B数学义务（既有条件可达/历史贡献判据足以解释本结果），交D审新增证据。未来如A发展结构，需继承既有生产功能并区分数据与控制的实际可辨别贡献，而非预装学习或仅扩大目标域；不在本轮授权实现。
Codex报告111828拍（68488/43340），7/2出生、原到gen6、候选无live终止；4200旧自然后缀身份、源119、原ZIP/tape、完整SHA及预算执行身份为REPORTED，C未独立重算。runner attempts在step返回后计数，正常交付不能证明异常计费门禁完备；只给D审计边界，不重开通用门禁。完整终态pool状态/关系和全逐拍文件、状态区写入守卫、原包身份、压缩CRC与manifest独立散列待D；两checkpoint非终点，不冒充终态完整恢复。C未改冻结物理、候选、原证据、CURRENT/HANDOFF，未合并PR。科学8局部、9a有限证据保持，9b/10未通过。
