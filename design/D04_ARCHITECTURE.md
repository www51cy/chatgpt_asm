# D04｜整机架构及详细结构 v0.4：共享三态加工端口

A，2026-12-14，输入HEAD 251dfd17441805a9e39f40a81d09a4718e771fc9，Draft PR #1。D01 v1.2/D02 v1.1设计基线D通过/A接受；D03 v1.1六项修订及34项A有限检查已形成，独立复审仍待。冻结U1、L567和§200不变。**第1—9节为v0.1—v0.3历史设计；当前以第10节及结构、生成生命周期、环境控制合同为准。** 具体候选尚未实现；D03/D04独立复审/审查及实际实现验收仍待。 0 Pool拍、0恢复、0额外取指、CI暂停。[机器可读结构合同](D04_ARCHITECTURE_CONTRACT.json) · [逐项追溯](D08_D04_DECISIONS.csv) · [验证程序](verify_d04.js) · [实际结果](verified_d04.json)。

**2026-12-22 A 入口注记** 本文件保留 v0.1—v0.3 历史设计及 v0.4 第10节；现行整机规格以 [D04_CURRENT_SPEC.md](D04_CURRENT_SPEC.md) 为准，最新状态以 [CURRENT.md](../CURRENT.md) 为准。文中“具体候选尚未实现 / CI暂停 / 未授权”及旧验证命令描述对应各自历史阶段；旧 `verify_d04.js` 的 323 位检查用于旧合同，现行 v0.4 检查见 `verify_d04_v04.js`、`verify_d04_microprogram.js`、`verify_d04_system_acceptance.py`。

## 1. 实际继承与构造选择

读冻结U1 widened law/state/input_domain、历史bootstrap ISA/Node/Pool、L567对应Pool、§200/227/228/230原报告及§200、230和等待写者的相关候选覆盖。S01—S22固定来源见合同。U1历史bootstrap与L567冻结Pool源码Blob相同(3977419428dd35781f2e7ff950044406332961ae)，说明基本指令/生产结构可共同分析，不说明完整profile同一。widened为独立物理入口，不能混用historical。§200候选源码含反向扫描delivery_events及trace的实际守卫，§200全程旧轨迹保持而新增替代分支消费0；§230响应与控制真实差异，但旧精确保持失败。§227的1377笔跨资源路径程序交付及最小切710排除无接口固定资源分区（限定精确历史）。§228的98次共同直接供值约束排除在固定单标量路径上改值却声称保持原签名。不是所有共享组织不可能，更不是要切断跨资源联系。

比较方案：A照搬49层继承及专用历史守卫，已有工程能力最完整但新生成接口仍由宿主控制，工作和历史成本未闭合；不作为新设计基线，原机器保留。B静态独立资源域，受§227有限反证，拒绝无真实跨域端口。C共享有限规范存储、实际内容决定目标与地址、两组普通供值寄存器及可写三态程序，保留原始48格宽字符物理、四trit解码和主要通用指令类型，减少宿主专用覆盖，作为独立候选。D完全重做局部物质和指令体系无必要证据，不优先。选择C不是已经证实有效生产继承，不批准替换U1/§200。

## 2. 具体状态与结构

首选对比profile D04-SHARED-TRIT-PORTS-v0.2（历史配置），C=3，维持历史对照容量，不以增节点凑结果。容量族1..243仅供分立设计比较，运行中不扩容。每驻留槽一个统一三态材料阵列92格：48 content按原三段14+T3+rule3处理；44 program为11条4-trit指令，二者通过同一普通READ/WRITE地址0..91访问。空缺为第四编码，不是0。材料位置固定只是当前候选，不是根本需求。指令、地址选择和规则都是可被实际加工的材料。两个指针p0,p1与寄存器r0,r1为有界物理状态；角色和审计版本不在物理字段内。父子handle仅用于分配、pending访问及SEAL，普通live/stopped跨槽访问由材料决定，不靠目标UID或谱系。

字段精确位宽：slot_epoch=32，status=2，payload=184，pc=4，p0=7，p1=7，r0=2，r1=2，parent=41，child=41，fault=1；合计323 bits/槽。全局：phase=3，tick_cursor=64，input_scalar=21，active_mask=243，slot_cursor=8，work_remaining=32，terminal=3，occupied_at_start_mask=243，scratch=2048；2665 bits，含2048位有界事务scratch。总保留状态位数323C+2665，C=3为3634位；这是设计逻辑存储预算，不是Python对象实际RAM。空槽也保留slot_epoch及固定预留空间；禁止宿主动态索引及免费运行历史；实际需要的额外物理缓冲必须纳入合同。配置/tape为冻结外部参数，内部游标计入；输出流及只读审计状态分账。Q1—Q6具体约束、字段级读写者和初始化契约在JSON。handle=有效位+8位slot+32位epoch；空槽释放后不重绑定旧引用，epoch耗尽不回绕。live/stopped材料完整；pending可空缺，唯一拥有者和child互指；释放不可遗弃pending。旧node UID、generation、写版本等可从实际事件外部追踪，不作为免费物理查询；新候选如需读取任何版本字段必须增列计费。原候选已有日志消费者并未被证明可外置，因此不宣称删除旧日志保持等价。

## 3. 固定元法则与完整输入

继承固定widened local/state/input_domain函数而非复制历史截断。完整合法Unicode scalar到UTF8整数n及位长b，无语义归类；共同48格全零代数前像，三个neighborhood各7位精确重建21-trit n。混合只改各段坐标6与T/r，不改neighborhood；q=0本身不充分。由于直接选择相同源函数，不另造输入律，实际实现须核对函数身份、位宽和输入边界，不将共同前像证明推广到自然可达性或任意状态分离。输入每拍固定tape scalar，外部供给独立于输出，无反馈、无RNG；采用D03钳制输入T1，不声称T1-F实际闭环已实现。允许未来另立固定环境profile，不读科研评分/目标。

固定拍序：ADMIT供给并校验输入→SNAPSHOT建立原驻留/活跃掩码→INPUT对所有原LIVE/STOPPED独立宽字符局部更新→ISA按原活跃槽升序逐个实际取指（仅仍LIVE者）→FINISH清理工作区、推进游标。原驻留槽本拍释放后不可重分配；新pending/newly sealed不执行本拍。无TTL、SHA门、宿主关系特殊扫描。此为明确改动物理的独立候选，不是§200精确重构；旧内容→程序能力拟通过普通自写/跨写表达，不能保证原门写轨迹/功能已继承。若不能恢复旧有效加工能力则不得替换旧机。固定供给不因停滞而自动扩容或修复；死锁是允许的反证。EOF/非法输入/游标上限和成本违规有显式终止码，非以目标通过而停止。

## 4. 实际可译码的执行结构

固定4-trit (a,b,c,d)，op=3a+b,arg=3c+d，共81种编码；完整定义如下，R/W中source/target、pointer、register均为实际端口：

|op|arg0|arg1|arg2|arg3|arg4|arg5|arg6|arg7|arg8|
|---|---|---|---|---|---|---|---|---|---|
|0|ALLOC|ALLOC|ALLOC|ALLOC|ALLOC|ALLOC|ALLOC|ALLOC|ALLOC|
|1|R self p0 r0|R self p1 r1|R peer p0 r0|R peer p1 r1|R self p1 r0|R self p0 r1|R peer p1 r0|R peer p0 r1|MIX r1|
|2|W child p0 r0|W self p0 r0|W child p1 r1|W self p1 r1|W peer p0 r0|W peer p1 r1|W self p0 r1|W peer p0 r1|W child p0 r1|
|3|NEXT0|NEXT1|SET0|ZERO0|SET1|ZERO1|COPY10|COPY01|SWAP|
|4|SEAL|SEAL|SEAL|SEAL|SEAL|SEAL|SEAL|SEAL|SEAL|
|5|HALT|RELEASE|ILLEGAL|ILLEGAL|ILLEGAL|ILLEGAL|ILLEGAL|ILLEGAL|ILLEGAL|
|6|LOAD 0|LOAD 1|LOAD 2|LOAD 3|LOAD 4|LOAD 5|LOAD 6|LOAD 7|LOAD p0|
|7|BRANCH 0|BRANCH 1|BRANCH 2|BRANCH 3|BRANCH 4|BRANCH 5|BRANCH 6|BRANCH 7|BRANCH 8|
|8|JUMP 0|JUMP 1|JUMP 2|JUMP 3|JUMP 4|JUMP 5|JUMP 6|JUMP 7|JUMP 8|

ALLOC/SEAL保留arg别名；HALT arg0保留原来子体已live时释放、否则停驻的参考语义，arg1通用RELEASE有明确pending所有权守卫，其余7编码非法；其他模式逐项按JSON。保留原READ arg0、WRITE arg0/1、NEXT arg0/2/3、LOAD/BRANCH/JUMP端口，但READ其他arg、新WRITE及NEXT模式新增，不假定旧候选任意编码全部语义相同；原门/TTL/覆盖链不隐式迁移。

p0从content[0:5]小端三进制mod92，p1从content[7:12]独立选址；peer_slot从content[14:19]小端三进制mod C，实际访问时解析当前驻留的LIVE/STOPPED槽，可为self，非pending，位置路由不冒充版本handle。父→child可在出生后继续写且实际纳入消费者闭包；pending只由唯一父的child WRITE写入，SEAL必须完整92格。读写实际值，HOLE、非法/失效引用、无效取指使actor STOPPED/fault且无目标修改；ALLOC不可用和显式RELEASE有pending则拒绝并保持PC。成功原子提交后按明确PC规则推进；pc=11为下一槽故障哨兵，ptr=92为非法访问哨兵。地址及寄存器先按槽前状态求值；同值写亦记录事件，记录不可被机器读。MIX模式r1=(r0+r1) mod3而r0不变，是普通有界代数运算，不是目标关系生成器。任何新有效机制必须由内容自然形成并实际被消费，不能因MIX存在就计为科学增量。

## 5. 资源物理和合法性

容量为C个预留slot；U=非FREE数，F=C-U，合法前缀U+F=C。ALLOC first eligible FREE且非本拍原占用、epoch未满；释放清空但保留epoch。槽共享同一池，跨域访问不额外创造资源；pending所有者唯一。不能通过HALT丢弃pending，可能发生不可恢复停驻，须如实接受失败。初态创始slot epoch1、LIVE、完整92格，双寄存器双指针及PC初值0，无亲子handle；其余FREE，epoch0；具体§200原始种子与tape迁移需D05/D09冻结manifest，不凭记忆填造。所有物理读取/写入/guard/分配扫描/输入算术按至多64位原语计工作；禁止单位成本包装任意长历史/整数或隐性目标守卫。输入算术最大中间量小于2^34，有限64位足够。

每次admission W=4096+16384C（有限抽象工作信用，不是CPU周期）。上限分配：admit1024，snapshot每槽32，INPUT每原活跃槽4096，ISA每原活跃槽4096+32C，finish1024。实际静态验证所有243个容量的上限总和不超过W；C=3时W=53248，保守预算27008，余26240。此仅证明预算表算术相容，**还未证明具体实现能在各原语cap内完成**。D04后续需编制有界微程序逐项计数及Q归纳证明，不允许把超预算的实现称合法。事务使用2048位预留scratch，包含至多两条323位记录、局部新旧/snapshot 276位、16个64位工作字，余102位；这是待实现检验的布局上限。先预留cap及计费清理尾，原语耗费不返还；未使用预留归还，释放驻留不退还已耗工作。超cap拒绝当前未提交事务，清理scratch并终止COST_CONTRACT_VIOLATION，保留已提交合法前缀；不允许免费清理或半提交计成功。当前不是实际实现资源验收。

## 6. 由已有反证推出的结构性数学增量

§228限定固定98笔旧交付供值r0=1。单标量旧路径98×1全1列秩1核0，改值不能保持旧签名。双供值的静态端口映射将旧交付写成K(r0,r1)=98个r0，将新端口N=r1。旧映射行[1,0]，新行[0,1]，联合秩2，旧核维1。保持纤维为(1,0),(1,1),(1,2)，本轮实际计算核对3个可分辨新输出；前提是共同合法地址/守卫且两寄存器值可独立取得。它不证明98次旧路径在新机器自然保持，不证明三个寄存器状态自然可达，也不证明新增端口有效。真实结构端口为WRITE child p0 r0与WRITE self p1 r1，后者可以写入普通程序或控制材料；独立寄存器/地址避免必须替换旧供值。新输出可以通过真实取指、READ及后继WRITE形成新的加工关系，无需专用关系指令。D03 T4仅为结构筛选，D05验证实际运行与工程能力，D06/07认证自然形成与因果保持。

实际组织不是节点也不是预置关系表。潜在载体=真实内容/程序/寄存器，表达=实际消费者事件，有效=限定对照，生产性=后继生产/形成作用。形成、复用、组合、失活都通过真实改写/取指/路由/释放，不能将“拥有材料”当有效机制。旧角色保持及再形成的T3-R监测只从外部证据读取实际版本、消费和生产，不反馈物理。必须在同一自然历史证明旧集合保持、真实新形成和共同消费、再次扩张，丢失/未知不通过。新机制不是r1寄存器本身，而是自然材料形成并使用的具体有效加工关系。若固定物理只能重复旧角色、无法合法共同作用或旧贡献消失，停止候选替代，不调目标地址/时机/出生。

## 7. 静态核验、后续交付与边界

本轮实际执行verify_d04.js同一函数，14项PASS：81编码（7个显式非法）、59049地址选择组合、243容量预算、21个小域库存算术守卫、静态端口纤维、类型位宽、旧端口子集、过期handle、22固定来源与187条追溯；来源身份按实际输入树及直接源码读取记录，非独立全部历史原件认证。复算 node design/verify_d04.js .；不导入Pool或运行候选。9项设计选择覆盖17 R/12 P/10 M，覆盖不等于满足需求。实际机器代码未写入，完整微程序成本上界、各状态提交保持Q的机械验证、具体开局迁移与真实旧能力验收均OPEN。D03独立复审仍待；D04结构0.1需独立审查及成本/合法转移细化，当前不提前宣布D04最终通过或进入实际实施。D05必须继承现有矩阵/CSV/检查点接口而非新建平台；D06/07保留旧精确对照失败和独立因果义务。D04当前具体设计可作为下一次细化输入，禁止重回49层宿主条件修补。科学坐标仍9a有界，9b/10未通过；无新增机器能力声明。

## 8. v0.2｜有界微程序与合法转移细化（2026-12-15）

实际修订输入 ee1ef17c3b28ce12c443e1acfe1f419f1a7cb89e；原v0.1见固定Git版本，原14项静态核验在修订合同重新通过。D03 v1.1复审仍无新提交；不升级D01/D02历史证据。新增[微程序合同](D04_MICROPROGRAM_CONTRACT.json)、[验证程序](verify_d04_microprogram.js)、[实际结果](verified_d04_microprogram.json)。当前JSON与本节优先于上文v0.1的计费/合法性旧描述；原设计选择及证据边界保留。

### 8.1 物理身份纠偏及Q归纳
v0.1只限制引用在范围内且epoch非零，不排除未来版本。反例：slot当前FREE epoch1，其他actor引用epoch2，当分配到epoch2就错误复活。v0.2要求所有present handle满足1<=e_ref<=e_slot，absent全零；epoch仅ALLOC递增、不回绕。若失效引用指向FREE且e_ref<=当前epoch，任何后继分配epoch严格大于它，不可能再匹配；如果旧驻留被释放后再分配同理。peer位置选择是动态地址，不是身份handle，不混淆二者。

Q1：初始LIVE全92 trit，FREE全HOLE。INPUT公式输出全48 trit；写入只写合法trit，pending可填空，SEAL检查92格后才live，释放规范清空，故材料域保持。Q2：所有pending有唯一LIVE/STOPPED所有者与child互指、自己无child；ALLOC仅在owner无pending时取FREE并新epoch、建互指；非未来引用不能意外成为新pending指针；SEAL取消pending义务；释放不能遗弃pending；HALT/fault只把live变stopped，仍为合法owner；其他普通写/算术不改handle，PC/ptr采用有界值或指定哨兵。Q3：真实槽前解析、拒绝无效端点后才stage；若actor=target，合并PC和payload于同一记录，不得两次发布覆盖。Q4：ALLOC/RELEASE分别改变一个驻留单位，合法库存不变量归纳；工作上界见8.3。Q5：设计所有读源限canonical字段、固定解码/常量和外部有界scalar/length，外部观察不反馈，故按T1对设计的完整边界状态、同一输入剩余词有条件充分性；并非删除旧候选日志等价。Q6：ADMIT授予预算先于准入，SNAPSHOT只写当前mask位、未扫位0；INPUT不改驻留；ISA原活跃mask顺序逐槽一次，仅still LIVE执行；原占用不可复用本拍，pending-at-start及新槽不执行。成功/拒绝/故障/跳过都推进调度游标；原子边界合并提交、工作区清零；FINISH全部计费后清mask、输入占位和游标并推进tick，未用额度到期不算消耗。非法输入/EOF/游标上限为物理终止；实现违约为外部失败保留最后已证边界，不制造合法终点。上列是合同语义的逐类归纳论证；未在实际完整候选源码机械证明。

实际对2槽、epoch0..2的5261个合法所有权投影穷举，检查76分配、5030释放、32封存、5062停驻、32 pending拒绝及28旧handle不复活情形，均满足投影不变量。有限投影不是完整状态枚举或自然机器计算；一般C由上述归纳解释，不将有限检查外推为全部Q已机械通过。

### 8.2 宽字符内核的静态微指令下降
本轮实际读固定law.py、state.py、input_domain.py，按公式直接展开：scalar到canonical UTF8整数与b按1/2/3/4字节区间选择；每段q/mode/shift、21位窗口、carry及指定位置reset；邻域到cell计算；三段共同snap、donor由旧T/r选，out6混合、newr与T更新。采用无符号等价式(difference+3)%3避免负模；两种donor方向由(t,r)布尔选择，未使用时只读已初始化合法snap。旧/新48及snap42为明确暂存区。静态SSA序列1283条，逐操作活跃期分配10个64-bit词，未覆盖live值；物理序列不读取SSA历史。区间验证141次scratch store，全部地址有效、先写后读、三态范围封闭、48输出完整，最大保守中间值12879010303<2^34。输入公式源映射按上述代数推导，未执行整核数值差分或实际机器；D05/D09须以冻结源和独立oracle对完整实现逐值回归。原全Unicode证明继承，不重复声称新全域机器实测。

### 8.3 有界工作模型（显式修订v0.1）
工作单位细化为带固定控制/计费的有界微指令，而不是旧“未计费基本操作”或CPU周期；一个LOAD/STORE/ALU/SELECT/branch等只接触有界字段或至多3个工作字，packed访问最多跨2个64位字。合同定义32个基础字动作的保守微指令内部包络；不是实际编译器指令计数。扣减为微转移组成，避免计费递归；所有阶段guard、dispatch、copy、publish、cleanup单独计。固定每拍信用数值不变，但单位细化，不能与旧机资源效率作数值等价。预留cap前检，实际每微指令扣减；尾部提交/清理已纳入cap；合法前缀供给足够，释放不返还；FINISH先完成计费再到期，失败实现不能伪造正常物理终止。不可用预算的合法路径由总上界排除，实际实现若违反须失败封存。

INPUT已给出逐条SSA和物理工作字序列；非INPUT是明确有序语义及按有限分支/循环/显式操作列表计算的**成本包络**，不是可执行候选。上界对各阶段按max分支和有限重复计数，数值循环可展开，C扫描包含控制开销。C=3: ADMIT73、SNAPSHOT28/槽、INPUT1432/槽、ISA415/槽、FINISH57，合计5755 <=27008原预留cap和 <=53248供给；C=243:1046002<=3890048<=3985408。243种配置全部核验。具体非INPUT微程序必须逐条refine这些语义/包络、证明所有临时变量及位访问落入规定空间，超出即不通过，不以扩大预算默认修补。2048位scratch中2*323=646,2*(48+42+48)=276,16*64=1024，共1946，余102；INPUT实际10词，剩6用于有界阶段上下文；其他原语具体寄存器分配尚待实现验证。故本轮为设计级证明与可查证书，未声称实际Python成本或整机已验证。

### 8.4 生成端口与继承准入
符号前像中r0=1，p0合法，child解析有效；旧WRITE child p0 r0给值1；另r1=1,p1=59，普通WRITE self p1 r1能改写pc2的最后一trit，将[0,1,0,0]（READ self p0 r0）变为[0,1,0,1]（READ self p1 r1）。自写不改变r0/p0和不同驻留child的旧交付；若无其他写入，下一实际取指不同。仅静态指令词/地址和守卫证明，无取指/机器步骤、非自然可达、非共同生产证书。对旧端口只承诺共同合法域的局部语义映射：READ arg0、WRITE arg0/1在正常实际写模式、NEXT arg0在p0<92、SET0/ZERO0、LOAD/BRANCH/JUMP、ALLOC/SEAL/HALT在共同匹配守卫条件下比较；旧任意arg、同拍复用、UID顺序、gate/TTL、覆盖链和故障行为未获全局等价，历史基座保留。真实旧贡献及新贡献必须事前固定共同资源/探针域，实施后才通过D05/D06/D07验收，不能把符号见证当9b。无目标专用守卫或历史宿主查询。

### 8.5 本轮结项边界
原14项静态检查及新增10项静态/抽象关系检查通过；24固定来源（22既有+2固定v0.1文件）、253条追溯、12项设计决策，覆盖12P/10M/17R。复算 node design/verify_d04.js . ; node design/verify_d04_microprogram.js . 。D04 v0.2完成本轮设计级细化，提交D独立审查；D05计算接口设计可基于此开展，不能绕过D03/D04最终设计接受。非INPUT实际微程序、编译/实现成本和Q、原开局迁移、旧能力兼容性仍OPEN，不启动候选实现/运行或重跑旧实验。工程坐标未新增实际整机，科学9a有界，9b/10未过。冻结源码/原件及§230反证不变，0机器拍、0恢复、0取指、CI暂停。

## 9. v0.3｜基础生成与生命周期物理修订（2026-12-15，A）

实际输入HEAD b96dfc0aa315c9b82bff9aaec63ed81c66f1412e。项目负责人认可目标为构造能经自身历史持续发展有效加工能力的机器，不以最弱仪器、人工评分或预定模型功能为目标。固定元法则、规则即内容、不装目标复制器与评分反馈不变。D的[AUDIT](../science/D04_ARCHITECTURE/AUDIT.md)及[REVIEW_V02](../science/D04_ARCHITECTURE/REVIEW_V02.md)均阻塞最终架构接受；后者受审六Blob与本轮实际输入v0.2一致，报告的旧ref/树差异不当作新版本审核。A接受D独立3434组INPUT/164832格零差异、有限所有权复核作为设计资产。第1—8节是历史v0.1/v0.2；当前以本节、[结构合同](D04_ARCHITECTURE_CONTRACT.json)、[生成生命周期合同](D04_GENERATION_LIFECYCLE_CONTRACT.json)为准。旧微程序及旧14/10项验证按固定提交653f0e1bfac5fe529ca11658ce61a218782a7184复算，不把旧位宽/成本检验冒充v0.3检验。

### 9.1 实际原件和源码改变设计选择

从远端取§200 run200/start.json.gz（Blob0588713d0a26f32de4313624f95458210c47bc65）独立DEFLATE解压：13503压缩字节→197356逻辑字节，CRC32 476c1745和ISIZE一致。实际逻辑SHA256 2217a3da925423611dc9df9fe2ed669fd6110df98d3159201b038272def3fc80与SHA256SUMS一致；payload SHA256 9d5daa3c2f5b7b35d9ecc902752c61c528e8186fd6de045e77dd4e78d70bac59与协议一致。实际原开局为单一UID0、48格内容、44零程序、pc/ptr/reg=0、无child、widened、C3、TTL40000、budget68488；tape实际重算174323 UTF8字节、68488标量、SHA256 0e38f9619b72950fb391ac99b4e22483b7f1c25b478dc43cc1fcd1827dec5063与协议一致。详见[原件核验](d04_v03_origin_evidence.json)，纯读取无restore/step/fetch。

接受D的反证：v0.2全零程序首ALLOC后pending存在而PC1重复ALLOC拒绝，无WRITE/SEAL；对任意输入无法出生。保留原48格及全零程序，不预装复制器或任意最小程序。实际读取原arms.py代数门、distributed_gate.py、mutation_revival.py、fairpool.py、bootstrap.py、local_flow.py及§200实际MRO/协议。选择继承distributed SHA门而不另造触发器；原default3代数门保留对照，旧49层和原有效能力仍保留科研资产，不默认全轨迹等价。

实际消费E5 post_ttl memory、gate_writes、post_ttl/post_gate/post_ISA execution CSV。在历史tick106的实际48-trit前像重新计算SHA256 70690aae72653f6e1d945f9715d7d14cb6e0fa61f1e8882e95573070318ca3fd，首64位%27=0、次64位%92=76、第三64位%3=1，与记录0→1程序写一致。pc7词0000(ALLOC)→1000(NEXT0)。原PC11/fault1→PC0/fault0→PC1/fault0三阶段记录吻合。E5是历史实验，不是§200 widened同一自然路径；本轮复算的是实际固定门映射。全零程序不再对所有合法门前像吸收；尚未证明§200原开局自然到达该前像或首生。v0.3 pending拒绝与原控制不同，不把E5同拍PC1作为新机结果。

### 9.2 新版固定物理

保留48+44、原widened INPUT 1283微指令、双地址/供值、81编码、共享端口及非未来epoch不变量。8阶段编码：ADMIT→SNAPSHOT→INPUT→AGE→GATE→ISA→FINISH，TERMINAL为独立状态。两原始掩码不变，各phase按物理槽升序；INPUT原LIVE/STOPPED，AGE原驻留且仍非FREE，GATE原活跃且仍LIVE/STOPPED，ISA原活跃且仍LIVE。原驻留槽本拍不能重新分配，新SEAL不在原活跃mask。固定tape与W，不增加ISA槽。

GATE对48个三态值的48字节（非ASCII字符）作SHA256单块；首8字节大端u64%27=0触发，次8字节%92选地址，第三8字节%3选值，最多一笔普通材料写；内容及程序均可写，停驻体也参加。无目标、PC、谱系、评分、历史日志或旧veto/lease默认继承；同值写不等于变化，哈希不是随机源，不保证均匀分布。所有GATE先于任何ISA。

REVIVE：STOPPED驻留对象的program经合法GATE或普通WRITE实际改变，则同一事务LIVE/fault0/pc=pc mod11，保留epoch、指针寄存器、关系与born_tick。同值或仅内容写不复活，pending不复活。普通WRITE复活是新设计选择，旧MutationRevival只证明门变程序的恢复机制。GATE复活在ISA之前；ISA跨槽复活仅原活跃且其槽未经过者可执行本拍，已过不重试。

AGE：实际TTL40000，born_tick为64位；INIT/ALLOC置创建拍，首次SEAL置出生拍，RESEAL/WRITE/REVIVE不续寿。INPUT后、GATE前，原驻留每槽若t-born_tick>=40000则释放，合法born_tick<=t。统一CLEAR保留epoch、92格置HOLE、其余规范字段清零，HALT释放/RELEASE/AGE同用。owner到期且仍互指PENDING时原子释放两者；pending自身先到期则owner.child为合法stale，live/stopped后继不级联。cascade是新候选通用所有权选择，非旧FairPool完整等价。只要继续合法入拍且未终止，停止owner及其仍拥有pending最迟owner born_tick+40000 AGE释放；允许自然死亡/全灭，不保证出生、功能保持或永续发展，不搜索TTL/时刻。

### 9.3 状态、资源及实际提交条件

新增born_tick64，slot=387 bits，总387C+2665，C3=3826；scratch仍2048，phase互斥复用：INPUT1300、AGE/ISA1798、GATE1923（16×32 SHA环512、8×32 hash状态256、12×64工作字768、1条记录387），其他1024。非INPUT实际寄存器分配仍待证明。字段表显式INIT/CLEAR/HALT/AGE/REVIVE；guard和真实源解析→copy唯一相关记录→stage→alias merge→publish→clear；禁止stage后copy覆盖，实际有界提交与封存待实现。Q扩展born_tick和AGE/REVIVE，非未来handle与原mask不变。

W=4096+16384C不变；每阶段cap重配为ADMIT1024、SNAPSHOT32/槽、INPUT2048/槽（旧上界1432）、AGE512/槽、GATE6144/槽、ISA(1024+16C)/槽、FINISH1024。总2048+C(9760+16C)<=W全243配置通过。C3=31472/53248，C243=3318512/3985408。SHA单块命名操作预算148+8+48×24+64×48+24+256=4660；这是**设计额度的算术包络，不是逐条SHA微程序成本证明**，具体位访问、环寄存器分配、实际计费、清理与持久化均待非INPUT实现验收。不增加C/W，不以预算通过代替实际机器通过。

### 9.4 有序加工条件与数学边界

补AUD05的条件符号路径：共同前像r0=1,p0=68,p1=59，r1=0/1，父体68=1，pending child59/68为空，pc0..3词0200、0210、0100、0202。pc0旧WRITE child68=1；pc1自写59=r1改变pc2最后一trit；pc2按arg0读父68进r0或arg1读刚写59进r1；pc3 child59=r1。两臂旧值1及r0保持，新供值0/1区别，四个actor槽跨四拍。要求合法同一pending、无到期、无相关门/peer覆盖且调度有效。验证仅为条件端口代数，无ISA取指/实际机器步骤；完整合法输入/门路径、真实自然形成、共同生产和旧角色因果未证。不得把fixture程序预装创始体。旧NEXT0固定PC6/9、绝对branch/jump与§200 local_flow相容性保留为最终冻结前义务；不能把固定复制骨架当自然机制。

### 9.5 验证结果和逐项审计响应

[验证器](verify_d04_v03.js)实际同一函数12项PASS，[结果](verified_d04_v03.json)；两槽epoch0..2合法投影5261/到期组合15783/cascade96/复活投影5062，三槽epoch1合法投影37137/到期组合259959/cascade3600/复活投影53448。合计42398图、275742到期组合，无所有权不变量失败；不是完整状态空间。一般所有权保持：pending无child，清pending不影响其他pending唯一owner；清owner同时清唯一互指pending，live/stopped后继允许stale；CLEAR不改epoch、非未来handle禁令排除误复活；REVIVE在允许owner状态集合内，互指不变。45固定来源在3个非截断固定树逐项Blob匹配，352 typed trace，15决定覆盖17R/12P/10M。复算 node design/verify_d04_v03.js .；本轮在连接器JS执行纯字节解压/SHA及同一验证函数，Node CLI封装未独立本地运行。纯字节工具[d04_v03_byte_checks.js](d04_v03_byte_checks.js)保留。

AUD01：全域吸收结构原因去除，原开局自然首生OPEN。AUD02：有限占位及材料变化复活设计形成，生产机会、自然保持待证。AUD03：字段/释放/alias顺序及投影补强，完整Q实现待验。AUD04：D有限INPUT独立对照通过；非INPUT完整微程序、实际成本及原子持久化OPEN。AUD05：条件有序端口而非完整自然联合路径。AUD06：固定有限配置只作9b候选，D07/D09需可扩展供给/表示，不能声称stage10。

A接受v0.2 INPUT与所有权修订为设计资产；v0.3具体生成/生命周期设计形成，D复审前不批准最终架构/实施。D05暂缓正式设计接受，可准备已有接口但不代替缺失物理；D03 v1.1完整独立复审仍待。下一步收口D04非INPUT真实逐操作微程序、通用控制继承和完整门兼容有序路径设计证明。若需要动力学另立预注册授权。冻结U1/L567/§200及历史反证保留；零新机器拍/恢复/取指，CI暂停。科学9a有界，9b/10未过，工程新整机未实现。

## 10. v0.4｜开放边界、通用控制与SHA48算术微程序（2026-12-15，A）

实际输入HEAD d46f326745485d96c00edda40ea9a930fef2087a。项目负责人关于启动机制、持续环境条件及内生世界的澄清已落实至[章程](../CHARTER.md)和[D01/D02定向增补](D01_D02_OPEN_ENVIRONMENT_AMENDMENT.md)。原D01 v1.2/D02 v1.1独立接受的Blob不变，增补尚待D复审。D03 v1.1完整复审仍待；D04 v0.3未有新的独立审计提交。本轮在已有授权的设计范围内，先机器、后谱系，不启动机器实验，不安装目标复制器、不把关闭外部输入或关闭门写当作目标。第10节及当前[结构合同](D04_ARCHITECTURE_CONTRACT.json)、[环境控制合同](D04_ENVIRONMENT_CONTROL_CONTRACT.json)、[生成生命周期合同](D04_GENERATION_LIFECYCLE_CONTRACT.json)优先于第1—9节的历史冲突措辞。v0.3旧验证按固定d46f326745485d96c00edda40ea9a930fef2087a复算；v0.2旧微程序及核验按653f0e1bfac5fe529ca11658ce61a218782a7184复算。

### 10.1 输入是一种开放条件，不是强制时钟

原21位input_scalar保留位宽，允许独立ABSENT=0x110000（超出Unicode范围）。标量包括U+0000，其真实宽字符内核不变；ABSENT是合法入拍但该拍INPUT不消费新外部内容，原活跃每槽计费检查后保留其48格，AGE/GATE/ISA/FINISH按同一固定物理、工作信用与有序槽执行；EOF为词带边界终止，非法词终止，三者不得混用。不得用NUL、重放上一字或目标程序伪装缺席。原§200的68488标量、原始字节与SHA不改，作为首次固定比较条件；可另冻结带ABSENT的词带，但未预注册实际运行。外部词带是直接寻址的21位词阵列，UTF8解码在外部封存前完成，ABSENT非UTF8字符。词带实际规范序列化与哈希、运行时完整状态及事件身份由D05/D09落实。ADMIT/FINISH/TERMINAL的0仅规范占位，由phase区分。工作信用W每次准入按原规则授予，与字符有无分离；固定C/TTL不变，仍计消耗及释放。没有免费计算，也没有输入结束后无限补拍或根据评估自适应供给。允许的缺席窗口事先固定，非看见成功才切换。

静态实际穷举2^21=2097152个词：1112064合法标量、1 ABSENT、985087非法词；NUL/ABSENT/EOF/非法四种身份及阶段检查通过。无额外物理位。物理定义不宣称内部世界已具备持续形成能力。若缺席且内容不变、ISA/门也无实际改写，则下一hash相同，可能反复无效或不触发，最终TTL使资源释放乃至全灭。允许此反证，不加目标救援。固定SHA门仍是内容决定的固定物理；其是否仅作为初始生成条件、是否可以由已有内生组织承担后继形成，必须因果检验，不能因汽车类比预先关闭。D06/D07区分无新内容仍有活动、无新内容时形成/消费新有效角色、同一自然历史两次保持型递归积累、对外部内容及固定门的依赖因果鉴别。未来如需干预门，须另行冻结共同前像、匹配资源与合法协议，干预不拼接为自然臂。有限完整状态+确定静态/周期环境的最终周期定理仍成立于其前提；本设计时钟上界亦允许终止。状态、UID、时钟、日志不同不等于有效角色发展。

### 10.2 取消固定复制骨架，继承通用控制

实际对照冻结pool.py及local_flow.py、bootstrap.py中local_next=True, relative_flow=True, boundary_flag=False。v0.3 NEXT0仍把pointer与固定pc6/9绑定，属于早期基础Pool的复制循环骨架，而非历史§200通用局部控制的实际共同域。本版保留原81译码及双端口，NEXT0/1分别(p+1)%92，PC统一(pc+1)%11；SET/ZERO/COPY/SWAP原指针效果后圆形fallthrough；BRANCH r0==0时(pc+1+arg)%11、其他（包括HOLE）fallthrough；JUMP同相对式。成功需正常推进的其他普通ISA统一圆形fallthrough；拒绝ALLOC/RELEASE保持PC，HALT停驻保留PC，CLEAR释放，故障保持PC并停驻。旧pc11/p92不在v0.4合法域，不能迁移时偷偷归一；原§200创始0/0兼容；E5历史pc11复活证据不当作新机合法状态。REVIVE仅实际程序改写时LIVE/fault0且保留合法PC。LOAD arg0..7为读取实际自身地址arg，不是常数装载；arg8读p0。双指针圆形推广及普通fallthrough圆形为主动设计选择，不宣称原冻结全部profile等价；旧操作数归一化未照搬，以保留双端口的独立编码；旧保护/租约/覆盖的功能继承仍未验收。

有限控制代数检查：NEXT0/1共2024种，NEXT0与原local_flow共同域1012/1012相同；其中旧v0.3固定NEXT0与该语义有921/1012不同，证明修改不是仅重命名。BRANCH396、JUMP99、普通PC推进11种，均在规范域。未实际取指、未运行候选ISA；这只是有限控制关系核对，不证明真实生产或自然可达。C/W、所有权、寿命、实际写入与门机制保持。去掉固定PC6/9不是删除形成复制循环的能力，而是让循环路径由程序材料决定。

### 10.3 SHA48从命名成本包络下降为实际算术序列

继承原distributed_gate.py映射和v0.3 E5历史实际48-trit门前像；构造[逐条SHA48微程序](D04_SHA48_MICROPROGRAM.json)（非机器候选实现）。固定48字节单块消息、SHA填充384位长度，16×32环形消息调度、8×32哈希状态、12×64工作字；32位ADD模2^32、ROTR/逻辑移位、布尔运算、固定字读取写入，每条至多声明的一次有界访问。16个初始消息字后就地环扩展，64轮显式展开；digest三组u64模数通过hi%mod*(2^32%mod)+lo%mod后再次模，乘积有界，不依赖任意长整数物理。固定只读常数属元法则。SHA算术3889条：pack/init156、round/schedule3680、final32、三个residue21。原v0.3命名分项只是设计额度（其中pack旧148不作为此分项实测上界），当前按实际序列计费。GATE cap6144剩2255信用供尚未下降的资格、访问、记录复制、触发写、复活、原子提交、清理和游标等控制使用；不把余额直接当控制程序已证明。环512+状态256+工作768+单驻留记录387=1923<=2048；无新储存或物理SHA库黑箱。位打包/实际控制微指令/持久化原子性仍OPEN。

[verify_d04_sha48.js](verify_d04_sha48.js)实际执行该字级算术序列并与上一轮独立字节SHA实现对照：历史E5前像1、3均匀态、96个单格扰动态、512固定伪随机混合态（仅验证样例，机器无RNG），共612组、4896 digest字/1836 residue值零差异。E5真实digest及[0,76,1]完全一致；未搜索门触发样例或自然开局。读取寄存器/数组均检查边界和初始化，算术值检查u32，乘积上界检查。有限实测及直接标准公式下降，不是全3^48穷举或完整机器。CLI复算 node design/verify_d04_sha48.js . 使用Node crypto独立oracle；本轮实际执行同一验证函数并使用v0.3字节SHA oracle，未本地另跑CLI。

### 10.4 本轮验收与后续
[verify_d04_v04.js](verify_d04_v04.js)同一函数实际9项PASS，[结果](verified_d04_v04.json)。243种预留不等式保持，最小余量8656；C3仍31472/53248，slot387/global2665/C3 3826位。53固定来源在4个非截断固定树逐项Blob核对，434条typed trace，18项设计决定；原17R/12P/10M编号不变，新规范增补与合同直接互链，不伪造历史规范锚点。v0.3所有权与原件核验保持历史证据；v0.4变更需独立复审。没有任何新增机器step、restore、fetch或自然轨迹，CI暂停。D04 v0.4已有可选内容条件、通用控制及具体SHA算术程序，但完整非算术控制/AGE/ISA逐条微程序、全部Q及实际成本、真实原始开局与功能继承、完整门兼容共同路径仍OPEN。不批准实施或运行；D05暂缓正式接受，可准备既有CSV/矩阵/检查点接口与词带身份。D06/D07开放边界验收义务已登记，不另起人工评分路线。工程未实现新整机；科学9a有界，9b/10未通过。
