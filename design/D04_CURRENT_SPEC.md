# D04｜现行整机详细规格（整合稿）


> **2026-12-22 A 状态说明** 本文为现行整机详细设计规格；D 增量复审限定 PASS 及后续验收状态见 [REVIEW_SYSTEM_INCREMENT](../science/D04_ARCHITECTURE/REVIEW_SYSTEM_INCREMENT.md) 和 [CURRENT](../CURRENT.md)。历史段落中的 `CI暂停`、`待D` 等为形成时状态。
A，2026-12-15，固定输入 2bed889449e03cf1b8b5e0ce0e91312947de9ac3。此稿从已形成的规范和实现细化提取同一候选的装配规格，不改变元法则、成本、状态表示、运行授权或旧科学结论。机器可读字段、操作和守卫仍以 [D04_ARCHITECTURE_CONTRACT.json](D04_ARCHITECTURE_CONTRACT.json)、[生命周期合同](D04_GENERATION_LIFECYCLE_CONTRACT.json)、[环境控制合同](D04_ENVIRONMENT_CONTROL_CONTRACT.json)及明确的后继细化为准。若有未被版本修订明确解决的冲突，A应作显式设计决定并同步合同，而非按报告日期猜测。

## 1. 整机选择与组成

候选 D04-SHARED-TRIT-PORTS-v0.4，现行送审字引擎 SHA256 268a448263b85f8d73541653824f50b371a14f4360fbbb8992aa24319a408cc0；外部日志 SHA256 6afba19e4a508d450eeea187ca006f517c39ee4e5dc753170b48d1a05bccdb00。三态共享材料、内容规则、通用双指针与寄存器、驻留槽、固定输入与资源供给、阶段控制器及固定ROM。选择依据为D01—D03、[结构设计v0.4](D04_ARCHITECTURE.md)及D08选择追溯；不把候选参数当作项目根本需求。

|部件|责任及接口|设计/参考实现|
|---|---|---|
|材料及驻留|共享92格、槽身份、控制、生命周期；规范字段读写|[结构合同](D04_ARCHITECTURE_CONTRACT.json)、[d04_composition.js](d04_composition.js)、[d04_aligned.js](d04_aligned.js)|
|环境|不可变21位词带/长度；独立W供给；无反馈和RNG|[环境合同](D04_ENVIRONMENT_CONTROL_CONTRACT.json)、[d04_resume.js](d04_resume.js)的tape/codec|
|固定相互作用|INPUT widened、AGE、SHA GATE、ISA九类及通用控制|[输入微程序](D04_MICROPROGRAM_CONTRACT.json)、[SHA微程序](D04_SHA48_MICROPROGRAM.json)、[ISA ROM](d04_isa_rom.js)|
|阶段控制及原子提交|按ROM执行、扣费、保护工作区、发布后态|[字控制细化](D04_WORD.md)、[d04_word_rom.js](d04_word_rom.js)、[d04_word.js](d04_word.js)、[合法域筛查](d04_word_guard.js)|
|开局装配|真实历史材料及原词序的零拍投影|[开局设计](D04_ORIGIN.md)、[d04_origin.js](d04_origin.js)|
|外部工程边界|运行身份、持久化、观察、接续；不得反馈加工|[D05_INTERFACE.md](D05_INTERFACE.md)、[字日志](D04_WORD_JOURNAL.md)、[d04_word_journal.js](d04_word_journal.js)|

## 2. 规范数据结构

C整数1—243，比较C=3，TTL=40000；在一次运行中不扩容。每槽387位，48内容格+44程序格，共92个2-bit单元，0/1/2/HOLE。11条4-trit指令。全局2665位含2048位工作区，规范总位数2665+387C；C=3为3826位（479字节，尾部零填充）。规范紧凑编码与对齐执行表示不同，通过已有codec转换；对齐宿主内存、私有事务副本及外部记录不是额外可由物理消费的材料。

槽内位偏移及读写责任（从合同原字段逐项提取）：

|字段|位偏移|位宽|写者|读者|
|---|---:|---:|---|---|
|slot_epoch|0|32|INIT; ALLOC only; CLEAR preserves|ALLOC; handle resolution|
|status|32|2|ALLOC/SEAL/HALT/RELEASE; fault; INIT; CLEAR (HALT/RELEASE/AGE); REVIVE on actual program change|scheduler, access, resource|
|payload|34|184|ALLOC/INPUT/WRITE/RELEASE; INIT; CLEAR (HALT/RELEASE/AGE); GATE|INPUT, fetch, READ, LOAD, address decode, SEAL; GATE (X first48 and old target); WRITE old target|
|pc|218|4|ALLOC/ISA/RELEASE; INIT; CLEAR (HALT/RELEASE/AGE); REVIVE on actual program change|fetch, dispatch|
|p0|222|7|ALLOC/op3/RELEASE; INIT; CLEAR (HALT/RELEASE/AGE)|READ/WRITE/LOAD p0、NEXT0、COPY01、SWAP及op3保留|
|p1|229|7|ALLOC/op3/RELEASE; INIT; CLEAR (HALT/RELEASE/AGE)|READ/WRITE、NEXT1、COPY10、SWAP及op3保留|
|r0|236|2|ALLOC/READ/LOAD/RELEASE; INIT; CLEAR (HALT/RELEASE/AGE)|WRITE/BRANCH/MIX|
|r1|238|2|ALLOC/READ/MIX/RELEASE; INIT; CLEAR (HALT/RELEASE/AGE)|WRITE/MIX|
|parent|240|41|ALLOC/RELEASE; INIT; CLEAR (HALT/RELEASE/AGE)|pending owner guard、AGE级联验证|
|child|281|41|ALLOC/RELEASE; INIT; CLEAR (HALT/RELEASE/AGE)|child WRITE/SEAL/HALT/ALLOC/RELEASE、AGE|
|fault|322|1|ALLOC/failed ISA/RELEASE; INIT; CLEAR (HALT/RELEASE/AGE); REVIVE on actual program change|故障证据、Q+；不参与调度|
|born_tick|323|64|INIT; ALLOC; first SEAL; CLEAR (HALT/RELEASE/AGE)|AGE; checkpoint|

全局位偏移（规范编码）：

|字段|位偏移|位宽|写者|读者|
|---|---:|---:|---|---|
|phase|0|3|phase sequencer|input/slot scheduler|
|tick_cursor|3|64|finish|准入/EOF、AGE、ALLOC、首封、FINISH|
|input_scalar|67|21|ADMIT validated scalar or ABSENT token; FINISH/terminal clear|INPUT phase dispatch: scalar→unchanged widened kernel; ABSENT→metered skip|
|active_mask|88|243|start tick snapshot|INPUT; GATE; ISA; original active mask|
|slot_cursor|331|8|scheduler|scheduler|
|work_remaining|339|32|admit/charge|all physical operations|
|terminal|371|3|ADMIT终止|终止检查；ISA故障不写全局终止|
|occupied_at_start_mask|374|243|start tick snapshot|AGE; allocation guard|
|scratch|617|2048|phase-exclusive bounded scratch layout; clear at unit boundaries|current bounded transaction; cleared at boundary|

FREE除epoch外元数据归零，材料全HOLE；PENDING允许未填且唯一互指所有者；LIVE/STOPPED材料全填。句柄41位为有效位、8位槽、32位epoch；只在身份匹配且非FREE时解析，不因槽复用重新绑定旧句柄。PC=0..10、p0/p1=0..91；寄存器可为HOLE。旧哨兵11/92不得静默归一化。生命周期、互指关系、出生时间与清理采用现有合同，不另设角色身份表。

## 3. 运行流程与资源规格

正常拍 ADMIT → SNAPSHOT(C) → INPUT(C) → AGE(C) → GATE(C) → ISA(C) → FINISH，共5C+2个提交单元。每单元按槽顺序推进，拒绝/跳过/故障不获得额外槽机会；原占用槽不能本拍重新分配，原活跃且仍合法者才获得相应加工。SNAPSHOT冻结资格掩码；AGE先于GATE/ISA，所有者到期可原子级联释放其互指待封存体。GATE消费实际内容、写合法材料；实际程序改变才按合同复活。ISA使用槽前真实端口，actor/target别名合并后一次发布。FINISH清掩码、输入占位、工作区、剩余信用并推进时钟。终止ADMIT不进入后续阶段。具体守卫、旧值与新值关系见机器可读合同和ROM。

|阶段|控制入口|单元信用合同上限|
|---|---:|---:|
|ADMIT|0|1024|
|SNAPSHOT|25|32|
|INPUT|39|2048|
|AGE|1464|512|
|GATE|1645|6144|
|ISA|5626|1024+16C|
|FINISH|7328|1024|

每次准入W=4096+16384C；合同整拍包络2048+C(9760+16C)。信用单位为有界逻辑微指令，不是宿主CPU周期。字控制采用数据字0—29（1920位）、IP字30、阈值/基址字31；工作区按阶段互斥复用，提交边界归零。实际成本及控制字规则见D04_WORD；此前323位槽、旧哨兵、旧GATE命名成本包络仅作历史证据，不能再用于此候选。7,375位置及32逻辑字动作上界为现有模型的设计与验证义务，非完整硬件/宿主性能证明。

## 4. ISA及材料控制

81个编码按9类和9参数解码（合同原表）：

|类|0|1|2|3|4|5|6|7|8|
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

普通内容与程序均为同一物质可写区，程序字由实际FETCH消费；自/peer/child路由由实际端点及守卫解析，不设目标功能专用通道。通用NEXT、SET、COPY、SWAP、BRANCH/JUMP遵循v0.4循环控制。ALLOC/SEAL与清理独立，出生不能代替生产性贡献。具体参数、拒绝、故障及读写次序采用[结构合同 instruction_semantics](D04_ARCHITECTURE_CONTRACT.json)和[ISA ROM](d04_isa_rom.js)，不从指令名称推断实际语义。

## 5. 环境、开局及外部接口

合法Unicode标量及ABSENT=0x110000；NUL是真实内容；ABSENT按原物理计费跳过INPUT材料加工，其余正常接续；EOF、非法词、时钟上限分别为物理终止1/2/3。宿主错误、身份错误、非法初态不是物理终止。相同C供给相同W，不要求实际消耗相等。词带固定、21位以3字节LE编码，长度、摘要固定；无随机、目标反馈及自适应外部救援。比较根按D04_ORIGIN：§200单创始体原48格+44实零、C3、TTL40000、68488个原序标量，不移植原机隐含历史。D05持久化的是完整规范状态加不可变上下文身份，观察记录和确认设施外置。

## 6. 合法性设计与尚需验证的实现义务

|合同|规范要求|
|---|---|
|Q1|FREE canonical all HOLE with zero metadata except epoch. PENDING may have holes and no child. LIVE/STOPPED full. Only legal material WRITE can fill a hole or modify a trit; input results 48 trits; seal checks all 92 before commit; release canonicalizes. AGE uses CLEAR on all expired slots and any still-owned pending.|
|Q2|Every present handle nonfuture: 1<=h.epoch<=slot[h.slot].epoch, h.slot<C. Epoch increments only on ALLOC, never wraps. Resolve iff nonFREE and equal epoch. PENDING unique owner LIVE/STOPPED, reciprocal owner.child, no child of its own; any resolving child handle to PENDING is its owner. ALLOC refuses existing pending; release refuses pending ownership; seal removes pending obligation. Stale handles remain stale after future reuse. Fault changes only actor status/fault. PC 0..10 and both pointers0..91; no sentinels. Absent handle has all bits zero. Pending status has absent child; all resolving child handles to pending must be reciprocal. No future handle fabrication, including initial/migrated checkpoint. Occupied born_tick<=tick_cursor; CLEAR can delete pending only or owner and reciprocal pending atomically; no future handle, no epoch wrap. REVIVE only STOPPED->LIVE and pc unchanged/fault0, ownership unchanged.|
|Q3|No role table or cached resolved pointer; pre-slot content/handle resolve actual endpoint. A peer slot number is a position selector, deliberately not a persistent identity; self/peer alias uses one staged record and coalesces pc and material updates. If actor==target, never publish two stale copies. All reads pre-slot, merged writes committed once. All success/failure guards read canonical prestate; no event-based query. Resolve before staging; merge all actor-target aliases. GATE uses actual post-INPUT/AGE content, fixed digest mapping, writes canonical trit; actual program changed triggers same-transaction revival.|
|Q4|Reserved slot count fixed; U derived, one ALLOC increases by1, ordinary release decreases by1, AGE cascade decreases by2, guards ensure nonnegative. Scratch bounded and cleared at boundaries; work capped and counted; physical bit model excludes observer-only streams. ADMIT grants work before checks, FINISH expires only after all charged actions; no unaffordable legal admission. No state claiming a physical cost violation from a failed host implementation. New slot bitwidth387, phase-exclusive scratch; cost caps redistributed, W unchanged; no dynamic capacity change. Content absence does not affect fixed W or grant free work; material and energy/compute remain separate.|
|Q5|All physical read sources canonical fields, fixed table or immutable external validated word array/length, no logs/score/UID labels. Full boundary state and fixed residual word tape determine next transition conditional on actual implementation. ABSENT is typed no-content, not scalar; original tape raw identity retained, token serializer D05/D09. No hidden external search or free history.|
|Q6|ADMIT valid scalar or ABSENT -> SNAPSHOT -> INPUT -> AGE -> GATE -> ISA -> FINISH -> ADMIT or terminal admission. INPUT absent branch preserves first48 and charges check/skip; no other phase skipped by absence. Both original masks unchanged until FINISH; original occupied cannot be reused same tick; original active still occupied for gate/ISA checked before processing. Revival does not grant extra slots. Slot cursor advances once for every phase unit incl skip/refusal/fault. All commits scratch zero; expired owner+pending atomic; terminal admission no subsequent phase; input cursor unchanged on terminal.|

设计审查应判断上述结构、接口、参数、读写及失败语义是否足够明确、相互一致，能否分配到D09部件和验收项。已有[信用归纳](D04_CREDIT_CLOSURE.md)、[位定义存活](D04_SCRATCH_FLOW.md)、[开放边界验证](D04_ENVIRONMENT_BOUNDARY_RECHECK.md)支持设计选择，但都有明确前提。地址域、值级精化、临时存活、成本和完整读者闭包的未证部分保留G3；设计规格缺失/矛盾须设计解决，具体实现符合性及实际全路径行为须在实施验证承担，不能在本稿声称已经通过或单方面免除独立审查。科学可达、完整自主生产、63/68联合保持、递归均不是提前制造的功能。

待审结论：已形成现行整机装配规格整合稿，D04最终接受/冻结未批准；不存在新的机器运行授权。D09以本稿及其源合同为接口输入，不另造物理。


## 7. 系统装配接口（A，2026-12-15，输入 dade19aab1d4b0fefdd0a1eb4208c59211308b7c）

D04负责完整规范状态、固定context下的实际单unit加工、资源扣费及阶段后继；原子提交结果由D05持久化。D05的READY/PENDING_CONFIRM等外部控制状态、U/A、观察证书不进入2665+387C物理位空间。新单元须以前一已认证状态为接续起点，外部首版限制一个未确认在途unit，不能由此改变机器合法转移或调度。原规范位序、ROM、字引擎、词带及成本保持。D04 phase=FINISH的入口仍携带本拍已准入词，FINISH执行完成才清input_scalar为规范占位0；不能把FINISH入口与拍末ADMIT边界混同。外部接口详见[D05](D05_INTERFACE.md)，装配及验收责任见[D09](D09_INTEGRATION_DESIGN.md)。实际地址、值级转移与完整Q的未证精化仍由G3独立复审及I2实际符合性验证承担。本节为规格澄清，无新引擎或自然计算。


## 8. D01—D03到现行物理的装配规定（A，2026-12-15，输入 17c2745cb46989293e0a5691bbc2458d3056da60）

本节为实施规格澄清，不改变已固定引擎或底层合同。完整跨层分配见[D08系统分配表](D08_SYSTEM_ALLOCATION.csv)。

**完整状态。** 规范X的M/C/G/B/H/I是重叠逻辑视图，不是六份独立存储：M=payload及实际材料寄存器；C=状态、PC、指针、寄存器、资格掩码、阶段游标、工作区；G=实际材料编码、指针及parent/child关系；B=固定C、驻留状态导出的占用/空闲、工作余额；H=仍被实际消费的材料/控制/关系及年龄身份，不设独立历史查询表；I=时间、输入游标、当前词、阶段及固定上下文身份。固定ROM、词带、容量及供给律作为同一profile上下文；历史审计标签不属于物理。相同规范状态的未来充分性只在同一固定上下文、合法Q和共同剩余输入域及实际实现满足全部读取闭包条件下使用T1，不声称跨候选或旧U1等价，不援用闭环T1-F（当前无反馈）。规范编码头617位、scratch2048位、槽387位；对齐执行表示把scratch移到0..2047，头字段平移2048，槽地址不变（d04_aligned.js），边界序列化仍按原规范位序。

**实际材料及关系通道。** PENDING初始全HOLE、仅互指owner的child WRITE可填一格；INPUT/GATE/peer READ或WRITE不得触及PENDING。满92格后独立SEAL，首封重置born_tick，重封不重置。LIVE/STOPPED均可被合法peer/child访问，GATE作用于原活跃且仍LIVE/STOPPED的实际内容；STOPPED仅在实际程序改值时复活，PC保持，不增加本拍资格；父体在出生后继续合法写入子体的普通通道仍在，不人为截断。普通同值WRITE是实际提交；GATE同值仅尝试，不生成实际材料改写或复活。关系潜在表示、实际表达、有效作用和生产贡献须分别由D06/D07验收，不能把handle直接当组织或角色。

**时间、资源及边界。** 固定容量内U_occ+F=C，ALLOC增加1，CLEAR减少1，AGE owner及互指pending可原子减少2；驻留释放不退还已耗工作信用。资格由原掩码与当前状态共同决定，不以外部统计重授槽。D04_SYSTEM_ACCEPTANCE原必要界（空分配后至少183拍，双指针同址至少184，实际资源/控制可能推迟）只作生产可行性观察，不写入运行守卫。FINISH入口仍有准入词，执行后清零；历史环境合同中“FINISH占位0”仅解释为完成边界，而非入口状态。

**固定生成与开放边界。** SHA48是固定元法则内的实际内容变换（48字节trit、固定触发/地址/值），不是机器新生规则，不是外部宽字符，也未证明它在启动后可以退出。保留它及普通内生写通道，不新增关闭开关。R02的全域输入能力包含共同全零合法代数前像的真实widened输出分离，不止编码；D03 M02的逆式适用完整48-trit全零前像，不推广到任意状态或自然可达。现行C≤243、32位epoch、有限时钟及固定有限词带意味着本候选是有界研究机；D01 R14不是本机已经达到的性质。未来若有内生资源/组织空间发展证据，另按固定法则设计可扩展候选，不自动扩容，不预装开放性机制。

独立G3仍须审查实际微动作、地址/值、控制字和Q精化；I2承担实现符合性，S1—S3承担真实自然与因果结果。本节不证明任意自然可达路径。

## 9. D-SYS-02 现行域及字段勘误

本节与[精化推导](D04_REFINEMENT_PROOF.md)为受审候选的外部合同增补，在准入和读写关系方面优先于历史JSON中的简表。保留已签源字节。历史结构JSON独用不足以实施本版，D08增量清单绑定增补及原件。旧引擎、裸invariant、旧journal均不单独代表新准入。

定义 Q+ = word_guard.invariant ∧ (fault ⇒ STOPPED) ∧ (PENDING ⇒ pc=p0=p1=r0=r1=0 且 owner.born_tick≤born_tick)。[可执行谓词](d04_strict_domain.js)用于自然根、配对臂及每一待认证边界。外部须另验完整身份、不可变词带、来源、物理前驱、时钟及合法干预域。只有自然根的连续后继可称自然史。匹配臂不得改调度、身份、资源、时钟或补造待封存控制材料。合成旧版证据仍可只读复核，不能按本版新臂准入。

§2中写者按逻辑作用理解。ALLOC利用FREE已规范化的零控制及空材料，未重新写每一位。REVIVE保留PC。故障标志由故障置位，复活及CLEAR清零，非资格判断。以下关系覆盖语义读、拒绝及保留，补充§2。

|单元|实际决定及读取|写入或拒绝|
|---|---|---|
|共同|phase、C、slot_cursor、ROM、工作余额、控制字、局部暂存及当前字段的保留位|阶段/槽后继、信用、暂存清理；保留位无独立因果消费|
|ADMIT|时间、词带长度、合法位置原词|授额、当前词或终止码；时钟上限优先|
|SNAPSHOT|状态及槽号|对应原占用、活跃位|
|INPUT|原活跃位、当前词、原48格及暂存|仅该槽前48格，缺席或无资格跳过|
|AGE|占用快照、状态、时间、出生、child、两端epoch及子parent|到期单清或互指双清，保留epoch|
|GATE|原活跃、现状态、内容、目标旧值、摘要余数|改变才写；程序改值且停止时复活|
|ISA|原活跃、现LIVE、PC和四格、§4端口、对端状态、owner/child及epoch、原占用、时间|拒绝含分配无位、已有pending、持有pending时RELEASE；非法操作停驻；按下文合并|
|FINISH|时钟、余额及控制状态|清理掩码、词和余额，推进时间|

ISA的SET读0—4或7—11，peer选址读14—18。NEXT自增，COPY10读p1，COPY01读p0，SWAP同时读二者，ZERO覆盖一侧；op3实现总装入两指针，保留另一侧不等于新贡献。READ/WRITE按§4指针及寄存器，LOAD立即地址或p0，MIX双寄存器，BRANCH读r0。旧值比较还用于WRITE复活。SEAL读全部材料直至发现孔，ALLOC扫描读占用、状态和epoch。句柄解析先验有效位、槽域、epoch、状态，pending还验互指。HALT检查当前子状态。跨代普通写持续至关系失效。除上述及显式固定环境，无历史账本读口。
