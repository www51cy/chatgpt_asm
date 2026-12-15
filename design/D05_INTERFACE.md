# D05 统一计算接口详细设计：双确认水位与合法接续（A）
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
