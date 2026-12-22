# D05 统一计算接口详细设计：双确认水位与合法接续（A）

> **历史状态注记（2026-12-22）** 本页保留其形成时的设计/审查记录；文中出现的 `Draft PR #1`、`CI暂停`、`未冻结`、`待D`、`未授权自然运行` 等均为当时状态。当前状态与任务以 [CURRENT](../CURRENT.md) 和 [design/README](README.md) 为准。
2026-12-15；输入 76387552f28ae892402c723b3fa356585d745ce3；预注册 9030bc059742b082294c0ca9704a6912e73cb7c8 [协议](D05_INTERFACE_PROTOCOL.md)。继承 [整体矩阵](D04_SYSTEM_ACCEPTANCE_MATRIX.json)、D04_WORD_JOURNAL、D04_STREAM_ARCHIVE、D04_VERSION_EDGES、D06_D07_ACCEPTANCE_DESIGN。固定引擎268a448263b85f8d73541653824f50b371a14f4360fbbb8992aa24319a408cc0及原日志6afba19e4a508d450eeea187ca006f517c39ee4e5dc753170b48d1a05bccdb00；不改物理、旧源、开局、自然实验或CI。G4为本轮A设计交付，D独立审查尚OPEN；G1/G2/G3/G5/G6仍OPEN，I1/I2及S1—S3不因此验收。

## 1. 实际继承与反证
Bridge39 doctor PASS，status FILES_VERIFIED、固定旧f62ee4bb698e51177af943b6ddbf11b273d8d708；实际逐文件SHA256、长度及Git Blob重验532/532。旧至输入树23项改变均设计/入口、无删除，无原候选或原归档变化；复用已核验依赖，最新治理/矩阵读取远端，不自报最新整树FILES_VERIFIED。读取原journal的start/open/advance和resume的pack/restore以及已有stream程序。事实：open入口强制原ADMIT根、连续unit文件1..n、确认摘要验证后仅重演后缀。不能直接把段末中间态当新的原根，不能在删除前缀后仍调用旧open假装续算。旧流式publish先验传入expected manifest，非在线生成可信新段；旧reclaim_copies由测试控制端传入确认，不是独立持久服务。
本轮新增的关键构造是分离执行器持久回执、外部unit确认与外部归档确认；没有第三种所谓本地自证可信捷径。完整状态是规范状态+固定context/tape身份；材料版本、CSV、控制依赖、归档偏移均外部，不反馈动力学。

## 2. 规范接口合同（G4）
单写者、可信本地目录、不可变根、固定物理及词带；确认权威独立于可能被回滚的writer存储。权威需耐久原子CAS和单调读，持久记录自身身份、epoch/防回滚依据；若无此信任假设，不能保证已确认尾部不被删除。具体授权/存储系统、并发隔离、设备故障和跨系统持久性测试留I1；不得把本模型说成已部署服务。

|操作|输入与前置|输出/错误边界|
|---|---|---|
|configure|engine、journal、C、run、root完整规范bytes及可信摘要、原tape21LE bytes/长度/摘要、observer固定身份|不可变context；错误身份拒绝。ABSENT显式词，EOF和非法词终止，不自动填词|
|advance(i)|原unit序号、当前合法完整状态和固定词；仅i=末端+1实际执行，已存在i返回原确认|原JSON+LF、before/after、receipt、events及完整后态；原journal持久化后才提交U确认，不能将执行或宿主错误当物理EOF|
|confirmUnit|权威当前U token、紧邻unit及其原摘要、独立校验连续性/身份/持久来源|CAS推进U；相同当前token重试只返回已有结果；错前驱、不同内容、回退拒绝|
|packSegment|从A+1开始的连续且已获U确认的原unit字节，原前驱/状态摘要、行限/段限|按原manifest字段从真实字节生成候选；先gzip body fsync并原子发布、目录fsync，再manifest fsync/发布/同步并readback；非预知未来manifest|
|confirmArchive|当前A、候选段、持久body/manifest、unit权威的历史确认或至U的完整认证链|独立验证段首接A、末不超U、每条原unit/状态/identity/hash/完整段摘要；原子CAS推进A，确认后才能回收|
|reclaim|权威当前A及被回收段的认证历史，readback原段和源副本字节一致|仅删除<=A的已验证副本，目录同步；重复安全；无权威或错身份拒绝|
|recover|同run/root/context、权威A/U、归档前缀、源后缀和未确认尾部|检查已确认前缀无缺失，得到U完整状态；缺确认字节、错链、损坏、错词带、资源不足FAIL/STOP，不重启或降级|
|observe|原已确认unit及before/after、事件ordinal、版本边；固定观察配置|输出只读矩阵/CSV/版本和依赖收据及摘要，缺字段标OPEN；不得向物理反馈|
|finish|物理终止码或外部中断/失败、最后U/A、资源计量|区分物理终止、正常已确认、外部失败、待恢复；输出完整身份和账本，未确认不称完成|

U=(run/root/完整identity,index,digest,state)；A在同一身份增加manifest摘要。确认权威需支持历史token查询或证明，不能把低于最新U的段末摘要仅凭writer自报接受。生产环境U逐unit推进，A逐完整段推进；本轮有界模型将U/D聚合为完整段边界。原单元文件是执行收据与状态的同一持久原件。外部消费者的恰好一次交付另需幂等键(run/root/index/digest)，未证明任意外部副作用的exactly-once。最新确认不可被旧ACK替换；重复旧请求若其unit仍可认证，可返回历史原回执但不得降低U/A。

## 3. 安全关系与实际计算
令D为连续已持久化源高水位（逻辑产生边界，不因回收下降），U为外部单元确认，B为段body持久发布，M为manifest持久发布，A为外部段确认，R为已回收连续源前缀。段级抽象中
    0 <= R <= A <= M <= B <= U <= D <= N.
每次只推进一个变量，受上游变量约束；确认CAS检查完整身份/前驱/内容。初态全0，合法单步保持链式序；故已确认的1..U由归档1..A与未回收源A+1..U覆盖且不重叠。此为条件不变量：前提是持久性/认证/源保留及权威不可回退，非设备可靠性证明。崩溃抽象仅保留已持久变量，未持久临时文件视为可清理，真实落盘切点与失电仍是I1。D>U的尾部不得当已确认；若存在，必须从U精确验证/重演原bytes，匹配后才单调确认；不匹配保留证据并停止。确认前误删源得到R>A；已回收后回滚A也得到R>A；两类反例使恢复合同失效（第二类即使本地归档仍在，也失去可信授权链，不必然物理字节消失）。

[程序](verify_d05_interface.py)实际Python3.13.5运行。读取上轮实际31段落盘body/manifest，与原归档SHA、规范JSON行、unit/state/identity及6个原末端逐项核验；本轮不重新写段或重复强杀。固定5臂各6段、dense1段共2152条已有单元。对每一运行穷举抽象合法交错：各6段924状态/2772转换，1段7状态/6转换；合计4627状态、13866转换、4627抽象崩溃不变量检查、9254相同token重试、36188非法CAS拒绝（错根、摘要、前驱、回退及前置不足等，非36188种独立故障）。两类非法回收/回退反例在6运行各核一次（12检查）。[实际结果](verified_d05_interface.json)。没有创建新自然/设计机器单元，没有调用引擎或restore。模型使用原已核验fixture token作验证器oracle，不声称在线权威已实现、跨进程事务或真实崩溃通过。

## 4. 合法接续、观察与资源的实施边界
兼容旧journal路径：从原ADMIT可信根及固定context启动；由已认证的原段按序解压到新临时unit目录，加上可信源后缀，确认完整1..U无缺号和逐字节一致；旧open以U.index/digest为confirmed，原Q检查并对已存在未确认尾部逐条原物理重演；再推进新unit。禁止在调用前删除唯一原件。此兼容设计有线性读取/全前缀临时空间和ack内存成本，未在本轮实际调用。I1优化接口须证明从外部可信的合法中间态和单位链锚可续算、认证历史回执，并与原open在同一固定后缀逐字节等价；任何原journal源码变更都会改变其format身份，需独立实现版本、兼容/迁移协议及重新验收，不偷偷重封旧账本。
资源预算：机器信用、宿主实际运行时间、归档raw/gzip、spool/临时展开、确认服务存储、观察索引/RAM分账。保留三槽16KiB/单元、4352/段、71303168 raw bytes/段、全带1164297单元及19,075,842,048 raw字节接收政策；C243样本17699 bytes，独立64KiB/行、同段raw上限，不将政策当物理记录上界。预检实际可用空间与双份/重建峰值、超限停止保留原件；不能用样本压缩率保证全带，不批准运行预算。
观察输出合同：每条依赖收据绑定原unit/ordinal、类型化源与目标(handle,epoch,cell或寄存器/控制/资源字段)、前后值、源版本、合法读写守卫、阶段及资源扣费。FETCH包含实际word/pc和前后ptr/reg；WRITE/READ/LOAD材料及寄存器、INPUT词/48格、GATE实际读/尝试/store、ALLOC/AGE/RELEASE/SEAL/STATUS/所有权均须区分。指针选择、peer地址、控制分支、资源可用/拒绝、寄存器传播等当前材料图未全覆盖；I2须按实际ROM读写集合导出并逐字段对照，缺失标OPEN，不能从数值相同推断同源或因果。D06/D07功能签名、合法匹配反事实与T3-R角色证书以该输出为输入，角色定义不预装物理。单元观察无写回，完整因果充分性尚未验收。
本轮给出G4可审接口、错误语义和有界模型；不是I1实施验收。G4仍OPEN待D独立审查，G1/G2/G3独立复审优先，G5/G6依实际D结果与接口审查收敛；不重复小段或固定夹具，不擅自冻结或启动自然运行。科学9a有界、9b/10未通过。

## 5. 复算
原Bridge已验收根及上一轮实际segments目录：
    python design/verify_d05_interface.py /path/to/bridge_verified_repo /path/to/previous_stream_output > /tmp/d05-result.json
若无派生段，从已入库的d04_stream_archive.py按D04_STREAM_ARCHIVE复算至新目录（纯外部归档，不执行机器）；以该目录为第二参数。程序输出cache身份随核验仓库范围变化，模型计数及原摘要不变。实际程序SHA256 95b15cc37e36c96d162d0c3fb48a99d1163f1e2f3963942408b20b8f5b476c99，结果SHA256 10bc85957bb238e5406dd5ca95031a3c228a3e5532ea850e34f9ed8733a662a2。


## 6. 现行系统接口详细规格（A，2026-12-15，输入 dade19aab1d4b0fefdd0a1eb4208c59211308b7c）

本节是前述接口在首版整机中的具体设计分配，而非新实验或新物理。继承原 [word journal](d04_word_journal.js) 的 context/session/open/advance/head/checkpoint、[codec](d04_resume.js)、[分段器](d04_stream_archive.py) 及 [材料版本定义](D04_VERSION_EDGES.md)。原单元 JSON+LF 不改变。新增运行协调器、确认权威及观察适配器均属 D09 待实施外部部件，不可被机器读取。与第2—4节有歧义时，本节以更严格的首版提交/接续条件细化，不取消原可信链义务。

### 6.1 数据及接口边界

|类型|字段/约束|
|---|---|
|RunKey|完整不可变context.identity（format、engine、journal、profile、C、run、tape21LE、words、observerBytes、observerSHA）及独立可信root摘要；run名称不是唯一授权凭据|
|StatePacket|规范根或已提交单元的state原bytes及SHA256；包含完整状态和固定context身份，不能由92格矩阵重建代替|
|UnitRef|RunKey、index、digest（原JSON+LF）、before、after；index自1，0只用于根锚；原unit字段沿用原journal|
|UnitReceipt|UnitRef、原receipt.cost/actions/peak、原events；本地持久回执与权威确认状态分别返回，不把前者冒充后者|
|UnitToken|RunKey、index、digest、state（after）；权威身份、epoch和单调版本另附于外部记录；索引0对应可信根|
|SegmentManifest|沿用first,last,previous,firstBefore,lastDigest,lastState,bytes,sha256,previousSegment；manifest摘要取现有规范序列化，不改变原归档身份|
|ArchiveToken|UnitToken加manifest摘要；index为已确认完整段末；根处manifest为根摘要|
|RunResult|RunKey、物理终止码或外部状态、最后可信U/A、R、原件清单、观察覆盖状态、机器及宿主资源计量；不得将未确认末端称为已完成|

原journal使用JS安全整数及12位补零单元文件名，open按文件名排序。首版兼容实现的明确接收范围为 0<=index<=999999999999，不能让第13位破坏原字典序。预检按正常完整拍5C+2个单元、最多一额外终止准入，核对预注册上界；用整数安全运算，超过该范围、宿主词带可分配容量或资源预算时在configure拒绝，不改物理64位时钟，也不制造EOF。后续若需扩大工程范围，须单独版本化序号/目录格式，不能静默变更原journal。

### 6.2 系统事务和控制状态

设计选择：首版采用一个外部协调器串行推进每个run，固定单写者；每次仅允许一个新未确认单元。令D为持久产生边界，U为权威单元确认边界，A为权威归档末端，R为源回收前缀。除原不变量0<=R<=A<=M<=B<=U<=D外，正常在线协调器强制 D-U<=1。旧离线多单元尾部仅走明确的兼容恢复、逐条认证流程，不作为新在线模式。该选择限制外部在途事务，不改变机器允许状态、资源或输入。

|状态|进入条件|允许的下一操作|
|---|---|---|
|UNCONFIGURED|无已认证运行|configure；若为已有run则recover，不能覆盖原根|
|READY|D=U且可信完整前缀已认证，满足§9观察守卫；机器尚非物理终止|advance(U+1)，或对已确认历史单元重试、观察、归档、正常外部暂停|
|PENDING_CONFIRM|新unit已持久发布而U尚未推进，或提交结果不确定|查询权威和持久原件，重试同一单元的确认/恢复；禁止advance(U+2)|
|PAUSED|外部主动暂停且完整确认边界保留|recover后按§9重判|
|RECOVERY_REQUIRED|中断、响应丢失、持久性不明、权威不可用|仅恢复和只读诊断；不接受新计算；确认可核验后按§9重判|
|TERMINATED|已确认后态phase=TERMINAL且物理码1/2/3|禁止新计算；允许历史查询、观察、归档及finish|
|FAILED|可信前缀缺失、身份冲突、非法状态或真实不可解除外部失败|保留原件和最后可证边界；不自动回退或重启；人工裁决后仅按合法recover|

这些是工程控制状态，不添加到D04规范机器字段。首版不允许并发执行、归档回收与恢复修改同一run；归档可在READY/TERMINATED/PAUSED串行执行，只读观察只消费已认证单元；归档失败不改变已确认物理状态，保留源并在资源策略要求时暂停。协调器进程状态不是可信证明，重启按持久根、U/A和原件重建。若已发布但未确认的单元是物理终止，仍先进入PENDING_CONFIRM，确认后才可报告TERMINATED。

### 6.3 实施方法签名与责任分配

以下为语言无关方法合同，JS/Python适配器的实际签名须保持字段含义、原字节与错误边界；不是已运行的API。

|操作|输入→结果|首版实现约束|
|---|---|---|
|configure|RunKey、可信根、词带原bytes、资源策略→RunKey+根U/A+READY|I-01验证独立可信根与实际source identity；I-04权威仅在新run不存在时原子登记，已存在只允许完整身份匹配后recover|
|advance|RunKey、index、expectedU→本地UnitReceipt及PENDING_CONFIRM或已认证历史回执|I-02/I-03仅在READY且index=U+1时调用旧journal.advance；已存在同序号从原件校验返回，不重复提交；本地checkpoint/head不是权威确认|
|confirmUnit|RunKey、expectedU、UnitRef及持久来源→新UnitToken|I-04从可信旧U独立认证连续性、before/after、原bytes及合法边界；原子CAS记录token与历史索引，持久成功后按§9重判，缺观察时禁止推进；响应丢失按原键查询，禁止重新执行|
|packSegment|RunKey、expectedA、last<=U、策略→候选原manifest/body|I-04从A+1逐字节封存，先原body后manifest持久发布，核对独立U历史；不要求未来manifest预知|
|confirmArchive|RunKey、expectedA、候选manifest及原body→ArchiveToken|I-04验证完整段、连续链、末端不超U、认证历史及持久来源，CAS推进A；保留原段历史token供回收|
|reclaim|RunKey、已确认段token、源范围→回收结果|I-04从权威核验真实段历史并readback；仅移除对应源副本、目录同步；部分删除后重新核对剩余副本，R只表示连续已回收前缀|
|recover|RunKey、独立最新U/A、可信根及原件→完整确认状态及协调器状态|I-05优先使用原open兼容路径；认证前缀和实际可重演尾部见6.4|
|observe|RunKey、确认区间、observer配置/版本→证据包+覆盖状态|I-06只读已确认原件，按6.5输出；不可修改物理、输入或调度；缺失证据明确OPEN|
|finish|RunKey、停止请求或已确认终止、资源/证据清单→RunResult|I-08区分暂停、外部失败、物理终止与全部工程交付；物理结束仍可有未归档源，但必须如实列出A/U/R和保全义务|

错误返回为外部结构（operation、RunKey或可解析身份、error类别、lastTrustedU/A、是否可恢复、原件位置）。至少区分 BAD_IDENTITY、BAD_SEQUENCE、STALE_TOKEN、UNCONFIRMED、MISSING_PREFIX、INVALID_STATE、RESOURCE_LIMIT、AUTHORITY_UNAVAILABLE、IO_FAILURE、PHYSICAL_TERMINATED、OBSERVATION_INCOMPLETE。仅PHYSICAL_TERMINATED引用已确认后态的真实终止码，不写入新物理字段。旧原件身份不变；新协调器/权威协议及观察格式单独版本化。

### 6.4 恢复与部署选择

首版部署为单计算writer及独立持久确认权威；权威有自己的可信持久域、身份及epoch，按run串行原子CAS写入当前token和历史确认记录。需要明确该权威不随writer快照共同回退；若部署无法提供这个条件，拒绝正式运行准入。具体数据库/设备可选，但须在D09实施前以独立持久事务与防回退依据确定，不把同目录JSON当独立权威。非恶意单写、可信本地目录是既有假设，不能扩张为任意拜占庭容错或跨设备掉电已证。

恢复首先读取权威最新U/A，验证root与identity，按A历史从可信原段重建连续1..A，连接保留的A+1..U源，校验每个原unit及末端状态。U=0时旧open不传confirmed（原接口仅接受正index）；U>0时只传旧接口所需的index/digest并额外比对外层state。若存在D>U且原件齐全，复制到独立恢复目录，调用旧open核对前缀并逐字节重演尾部；不能直接把旧open最终head视为U。尾部每条独立确认至新U后才允许新计算；不匹配或缺已确认原件立即FAILED。恢复目录须预检全前缀空间及ack内存，若需重新回收其副本，按同一归档确认规则执行。原段/可信源保留到接续验收；不得将段末当新ADMIT根。首版不优化中间态接续，不构建另一内核。

### 6.5 统一观察与D06/D07的交付数据结构

现有材料版本记录保持write/change区别及原事件序号。为覆盖控制、资源和真实组织生成，I-06必须交付以下外部数据，而不是由科学验收器猜测缺失的因果父节点：

|记录|必需字段及意义|
|---|---|
|Boundary|RunKey、unit index、before/after摘要、tick/phase/slot、完整规范状态引用、实际成本及前后资源|
|EventRef|RunKey、unit index/digest、原ordinal、subindex；subindex必须对应原事件内确定的真实子项，不得任意增加计数|
|Endpoint|GLOBAL(field)/MATERIAL(slot,epoch,cell)/CONTROL(slot,epoch,field)/RESOURCE(field或驻留身份)/ENV(tape摘要,index)/FIXED(engine,ROM位置)，按类型编码；HOLE/无端点/缺证据分开|
|VersionRef|Endpoint、生成EventRef或可信root/ALLOC初始锚、最后write与最后change；非材料字段也须按真实写入、守卫及消费定义，不以数值相同代替同源|
|Dependency|真实读取/守卫/控制选择/资源可用或拒绝/实际写入的源VersionRef、目标EventRef/Endpoint、前后类型值、实际ROM或原事件位置、守卫结果、证据来源和覆盖状态|
|Lifecycle|ALLOC/SEAL/AGE/RELEASE/STATUS原事件、handle、owner/child链接、前后状态及实际引用版本，槽复用隔离旧身份|
|Coverage|固定观察器版本、声明的原端口/字段域、已认证/缺失/冲突的记录范围、原始证据摘要；缺失不得由标签补全|

实际写入与尝试（含同值GATE尝试）、实际读取与可推测依赖分别标记。旧unit未直接记录的真实控制/寄存器/资源依赖不得假造：首版I-06应从原只读微程序visit与完整前后态提取实际证据，验证观察非干扰；若原日志及允许观察入口不足，需独立版本的外部观察原件、明确绑定原unit及实际执行，不能改写旧unit，也不能声称仅靠后像补齐。对旧账本只能导出已有证据支持的字段，缺失标OPEN。D06/D07消费认证EventRef及Coverage，不以派生图路径单独证明因果。证书内多源真实消费的唯一键采用结构化(RunKey,index,digest,ordinal,subindex)；角色/版本/载体证明键单独存储，重复原事件不得冒充新事实。

D05实现验收仍属I1/I2，G4为本节接口/信任/故障和数据结构的设计审查。以上为设计决策，未部署权威、未执行新机器或复算。具体依赖/成本精化和科学因果义务继续保留。


## 7. 真实尝试、微动作证据与完整状态接口（A，2026-12-15，输入 17c2745cb46989293e0a5691bbc2458d3056da60）

D03 M01/M03/M04/M09与D06/D07连续保持验收要求，不能用旧journal原events中没有的ordinal伪造新事实。按实际d04_word.js中visit(ip,count)和d04_word_journal.js的原事件生成位置，采用两类**互不混用的原始证据命名空间**：

|原件|真实唯一坐标|边界|
|---|---|---|
|原单元事件|RunKey、unit index、unit digest、ordinal、subindex|ordinal必须在已认证原events内，subindex为实际源子项|
|外部微动作观察原件|RunKey、unit index、unit digest、observer schema/version、sidecar digest、step ordinal、access ordinal|step ordinal为该次实际执行的顺序（非ROM位置；循环可重复IP），access ordinal为该步实际读取/守卫/写入/扣费次序；不得冒充原events的ordinal|

首版实现设计：保持原unit JSON+LF及摘要不变。I-06需要的完整实际访问证据若不能由现有visit及原记录无损确定，使用独立版本的只读观察适配器获取真实执行事件，形成绑定before/after、原unit摘要、实际执行/观察身份的不可变sidecar；逐步保存实际字段/地址、类型值、读写/尝试/拒绝、分支结果和实际成本。sidecar按本次运行的固定观察策略独立持久化、认证与覆盖标记；任何必须依赖其内容的科学证书必须验证其原字节和可信身份，不因U确认原unit而自动确认sidecar。原unit已确认但sidecar不全时，可保全物理事实，相关观察/科学义务OPEN，不能倒填虚构记录。若增加访问观察需要改变引擎源或原journal，必须按D09显式新版本、原字节对照及非干扰测试，不声称原身份保持。当前visit仅在完成微指令后回调IP与count，不能由该签名推导全部访问次序。

观察层区分：实际写提交（含普通同值WRITE）、同值GATE尝试、guard拒绝、阶段skip、真实读及内部暂存；已完成单元内的暂存写不等于规范物理状态发布。未提交单元的异常尝试独立记录外部失败，不赋予自然提交序号或生产贡献。每条Dependency引用可认证的原证据键及类型；跨原件的重复描述必须有对应关系，不能把同一次消费计成两次。若无法证明实际来源或去重，Coverage=OPEN。

**CSV、矩阵与恢复交付。** I-06使用同一RunKey和确认边界导出按(slot,epoch)对齐的92格矩阵（空缺、未驻留分列），实际事件CSV保留原证据坐标及前后值；三态共存格差分按mod3，控制/资源按同类单位，身份及分类差异单列。完整StatePacket及context是恢复唯一输入，矩阵不能反推完整状态。增量差分仅可在两已认证规范边界间作为外部派生件，需重建原bytes并核对摘要。实际尝试、输入、状态、源版本、资源与控制数据应按固定策略归档，缺覆盖即明确OPEN，不增加隐藏历史读者。该接口承担R15/P12的实物交付，而非新的机器物理。

本节细化第6.5节EventRef：新增独立微动作证据坐标，不放宽原事件唯一性。D03证书对同一真实事实的唯一键需通过认证的对应关系去重；D06/D07按预注册的边界域消费。I2待实现及非干扰验收，G4/G5待独立审查。


## 8. 首版运行装配的持久协议与失败处理（A，2026-12-15，输入 df4668c9e393e0f35f9bd6097f55836cfbc156c6）

A整体设计审查发现：原journal.advance实际返回{index,digest}而非完整事件；open仅接受可信ADMIT根及完整连续文件目录；原Segment.add/finish能生成manifest，但publish要求已给expected；旧reclaim只核验外部给定的段末，并不产生独立权威。以上是源接口限制，不是原引擎故障。以下直接规定兼容实现，不改变原unit和引擎身份。

### 8.1 外部权威的具体实现设计

首版选择一个独立于计算writer快照回退域的权威服务，单服务写者，SQLite本地持久数据库、事务同步提交（journal_mode=DELETE、synchronous=EXTRA，数据库所在文件系统和设备持久语义须I1实测）；不在writer目录复制数据库作为权威。采用经认证的请求/响应传输，权限按注册run隔离；部署须验证双方身份、独立存储及权威不会随计算端回退。SQLite本身不证明防回退、设备断电可靠或拜占庭容错。没有满足此条件的部署即拒绝正式运行。当前仅为实施选择，未创建数据库或服务。

|持久表（外部）|主键及最小内容|
|---|---|
|runs|run_id；原identity规范bytes、root摘要、不可变观察策略摘要和必需分片函数、authority_id/epoch、U/A当前token、单调revision；首次登记不得覆盖|
|unit_history|run_id,index；digest,before,after、持久认证来源、确认revision；索引0为根锚；原事件及后态仍存原unit|
|archive_history|run_id,last；first,previous,firstBefore,lastDigest,lastState,manifest摘要、previousSegment、持久原段定位、确认revision；索引0为根锚|
|observation_history|run_id,index,observer_spec,part；唯一绑定sidecar_digest、unit digest、覆盖域、持久来源及认证结果；不替代unit_history|
|request_history|run_id,operation,request_id；规范请求摘要、原结果token/revision；重试时同键异内容拒绝|

上述表内所有摘要使用32字节原SHA256或64位十六进制表示，接口约定固定；序号为0..999999999999的非负整数，64位机器时钟及epoch相关字段按原规范字符串/位编码，不转JS浮点。新run_id采用ASCII字母数字开头、其后字母数字/点/下划线/连字符，1—64字符；只作首版外部路径及传输约束，不改变旧历史身份，不将run名称单独当授权。注册时保留原context identity的原序列化字段及独立root摘要；外部observer_spec单独绑定，不重解释旧observerBytes/observerSHA。旧原件的JSON+LF及manifest固定字段次序保持，绝不通过通用排序JSON重算旧身份。

confirmUnit与confirmArchive：首先以当前可信锚读取候选不可变原件、核验完整前驱、实际状态及身份，核对可信writer持久发布依据及现行合法域；随后单个数据库事务内再次比较expected token和revision，插入历史记录并更新对应水位，同时登记请求结果，提交后才回复。若已提交响应丢失，查询请求历史或已认证原序号，返回原确认，绝不降低水位或执行第二次物理转移；同序号异内容拒绝。归档确认须核对段内每个unit的历史摘要（包括前/后态）及持久readback。独立权威认证的是非恶意可信writer产生的原件和持久连续性，不单凭摘要链证明实际物理转移；I2仍须对照实际引擎执行和Q。若威胁模型要求抵御恶意writer，需要另外的独立转移验证协议，本设计不声称提供。

### 8.2 兼容旧源的实际装配次序

新自然run从经独立批准的D04原根/context调用word_journal.open；其advance(i)仅返回本地{index,digest}。I-03在持久发布后读取该原.unit字节，核验摘要，再解析完整UnitReceipt/StatePacket，不由head猜造事件。对已确认历史序号，I-04按unit_history定位：若源存在，验证原bytes；若已回收，读取已认证段内对应行，校验同一digest并返回原回执；两处同时存在时必须一致。查询不调用advance重新执行，不要求旧open的内存ack永久在场。

在线packSegment先按已确认历史选择连续源，以原Segment.add/finish生成候选manifest及末锚，再调用原publish(...,expected,source)保持既有body/manifest持久化及readback；这里expected是本次候选而非未来先验可信确认。confirmArchive独立查unit_history才建立可信A；reclaim_copies仅在原段token经权威历史验证后调用。源与已归档段允许物理重叠，恢复时逻辑选择归档1..A及源A+1..U；重叠原件有差异即停止，不能任意择一。R只表示连续确认已删源副本前缀；不把暂存文件、重建副本的清理误作物理状态推进。旧open只接受完整1..n目录，因此I-05在独立工作目录恢复原根、完整前缀及待确认尾；不得将archive末状态直接设为新自然根。

若原journal在调用后持久产生超行限或无法确认的unit，则保留该原件，进入RECOVERY_REQUIRED/RESOURCE_LIMIT，最后可信U不推进，禁止新计算；不能截断、修改原记录或把资源失败当物理EOF。源与段容量、全前缀临时目录、ack内存、权威数据库及观察原件资源都在预检分账。实际耗时/磁盘/内存/掉电测试仍属I1。

### 8.3 观察策略与证据完成边界

运行前固定observer_spec、声明域及其REQUIRED/OPTIONAL策略。对需要完整实际微动作证据的科学窗口，首版选择REQUIRED：原unit与对应sidecar分别不可变发布和认证；U可独立认证原物理事实，但必须同时具有该unit的必需观察确认才允许协调器启动下一unit。任何缺失或冲突停止新的计算、保留U和原始字节，标观察未完成/相关科学OPEN。此处是外部证据准入，不改变物理转移或信用；不能根据观察结果选择性暂停或补输入。OPTIONAL域仅可作预声明不依赖完整观察的工程测试/有限科学事实；不以事后改策略补证。确定性后缀复算生成的派生观察必须标REPLAY_DERIVED、绑定原输入/前态及实际字节比较，不能冒充原自然运行中实时保存的原件；是否足够支持特定主张由D06/D07预注册及D审查决定。

本节不授权实施或自然运行。上述具体适配选择提交G4/G6审查，真实权威、断电、并发拒绝、全前缀和观察资源/非干扰留I1/I2。原有可信链、合法域及科学义务不减。

## 9. D-SYS-03 观察确认与统一恢复判据

本节优先于§6、§8的简写。configure把不可变策略、版本、所需覆盖及每一序号预定的必需分片集合 Req(i) 绑定到受认证run。不得按运行结果改选分片。首版可用单分片all。运行控制以Q+为入口和已提交状态的附加准入条件，适用D04 §9。原件先持久发布及回读，U仍可单独确认物理事实。

新增 confirmObservation(RunKey,index,unitDigest,spec,part,bodyDigest,location,request_id,expectedRevision) 和只读 getObservation(RunKey,index,spec,part)。认证端核原件字节、版本、覆盖、来源及已确认unit_history；拒绝派生重演顶替原件。独立权威在同一写事务内复查策略、身份、序号、revision和请求历史，按§8.1的唯一逻辑位置保存绑定及原回执、推进revision并登记请求，持久提交后回复。旧请求同内容查原回执，不降低水位；同位置同摘要幂等，异摘要拒绝覆盖，在独立冲突表保存两摘要及来源并持久锁停，旧回执不能清除冲突。不同分片只有预注册时才可分列。错误请求身份不取得写权限。无权威时仅保全。禁止回收唯一必需观察原件。

每次确认、重启、恢复、暂停返回及advance前用同一判据。先验权威、防回退及完整物理链，非法前缀或冲突停机。令 O(U) 表示对每个 1≤i≤U 的每个 Req(i) 均有唯一有效绑定、原件可读且摘要一致、实际覆盖符合声明。只有非终止、D=U、O(U)、资源可用且无其他停止条件才READY。U=0时观察条件为空真。D>U保留原尾、仅按§6.4恢复确认，禁止计算新单元。O(U)失败进入OBSERVATION_INCOMPLETE，只许核对原始留存、补交已存在原件、恢复或结束。终止码单独保留，缺证终止返回TERMINATED_INCOMPLETE，覆盖OPEN，不可推进。冲突时即使查询到历史成功也禁止继续。观察结果内容不能选择物理路径。

[有限事务模型](verify_d05_observation.py)和[结果](verified_d05_observation.json)只验证一个受信运行、两个单元和单分片的绑定、重开、幂等、冲突及前缀条件。测试用摘要及对象代表已经认证的上游，未实现网络服务、请求历史、独立持久域或真实断电。I1必须实测这些义务，I2须验证观察非干扰。
