# U1整体未来有效状态闭包与可达性：数学定义、定理及反例
角色：B（数学研究）；日期：2026-12-08
输入HEAD：5743535b34e9a525f006b4e0a9d0e25a77592611
分支：engineering/e1-e2-u1-matrix-contract
冻结对象：G14-J BootstrapPool，source pin 510d1520f；不推广至其他MRO/profile。
直接依据：
- [整体未来依赖图](../science/U1_FUTURE_DEPENDENCY_MAP.md)，blob 36ae5346b5c500de7840a7e96f9444d9343003f4
- [源码复核补充](../science/U1_FUTURE_DEPENDENCY_REVIEW.md)，提交 5743535b34e9a525f006b4e0a9d0e25a77592611
- [R6生命周期数学](NL54_R6_EFFECTIVE_RELATION_LIFECYCLE.md)，提交 9a906d9e60845bdf4b74db7b07833ee78910474c
- [U1执行源码审计](../engineering/audits/U1_E1_SOURCE_AUDIT.md)
本轮只作数学定义、源码条件推导和已有材料复核；无新机器拍、无历史重放、无反事实、无冻结物理修改。源码复核报告指出的出生后父代WRITE(child)是结构允许边，不是自然历史事实。

## 1. 问题与基本区分

研究对象不是某个账本字段，而是给定完整运行状态、冻结物理及允许环境后，未来所有可发生的转移与指定输出。

必须区分四个集合：
- **原始历史 H**：曾发生的事件、写入来源、审计行及其顺序；
- **动态控制状态 D**：被未来转移读取、或决定未来可达性的字段、关系、游标和资源；
- **派生可观察量 O**：由历史/状态导出的报告或统计，除非实际有规则消费者，否则不作为物理状态；
- **未来输出 Y**：新发生的转移与生产事件，例如成功ALLOC、成功WRITE、SEAL/BIRTH及后继实际加工。累计历史长度不是新输出。

“纯历史”是相对于固定机器实现、固定MRO、固定输入/观察契约的消费者性质，不是容器名称性质。一个append-only list可以有未来有效的未消费后缀；一个名为relation的集合也可以在守卫失效后只剩审计意义。

## 2. 完整状态与阶段转移系统

### 定义2.1：运行状态

对冻结机器定义阶段边界状态
\[
X=(N,G,I,T,\Theta,\mathcal R,\mathcal L,\mathcal H)
\]
其中：

- N：当前nodes映射及每个Node的(uid,parent,gen,born,live,mem[0:92],pc,ptr,reg,child,halt,fault)；None与trit 0严格不同。
- G：全局资源与分配状态，至少含nextid、capacity、TTL、budget/终止条件、当前tick及实际使用的模式参数。
- I：输入身份、输入律/step_fn身份、尚未消费的输入后缀及游标；只保留字符名不够，必须保留其未来状态律等价类及位置。
- T：调度器类型、轮转状态或RNG状态、当前拍执行队列/队列位置（若检查点在拍内）。
- Θ：实际冻结规则、profile、MRO、方法覆盖、相关配置及其身份。
- R：reg_source、copy_checks、checked、validated、leases及其他实际动态关系/消费者游标。
- L：所有会影响后续执行的资源、门写、复活、完成入口和待处理状态。
- H：原始事件/审计历史及其游标。可与D分开存储，但不能先验删去其中被未来消费者读取的部分。

该定义不是说每个字段都必须永久保存为独立物理变量；它要求任何被省略的字段必须由投影定理证明可安全商掉。parent/gen等字段也须分别判断，不能按“谱系元数据”整体删除：源码复核确认parent被persistent reuse守卫读取，而gen在当前冻结路径中未见控制分支消费者。

### 定义2.2：阶段转移

一个tick不是单一原子操作。写作有限阶段复合：
\[
F_{a,t}=F_{post}\circ F_{ISA}\circ F_{gate}\circ
F_{TTL}\circ F_{state}(a,t)
\]
并在每一阶段内保留实际UID顺序、逐节点副作用及包装器调用顺序。对本profile，状态律先更新live节点，随后TTL，再门阶段，最后按调度顺序执行ISA；门写先于同拍ISA。拍末满填快照等观察处理另列。若在ISA扫描中父UID先于子UID，父节点的写入与子节点同拍执行不是可交换的两个独立操作。

环境字母a来自冻结输入带；机器门写在给定完整状态下由SHA规则决定，不可把名义1/27触发率当作每个状态下独立可选的随机输入。为证明不可能性，可用过近似的非确定转移关系；为证明存在性，必须提供实际可达的具体状态/输入和确定执行路径。

## 3. 未来有效闭包

### 定义3.1：有效消费者闭包

给定源码调用图与状态变量集合S，若每个s∈S的值都已追踪到：
1. 所有读取它的真实调用点；
2. 这些读取发生的阶段及条件；
3. 读取结果影响的后继状态/输出；
4. 所有能在未来改变该值或其读取资格的写入者/守卫；

则称S在声明的profile/MRO与输入域上构成**消费者闭包**。只扫描静态mem下标或只扫描READ不够；直接LOAD、NEXT地址计算、状态律、SHA门、取指、父代WRITE及资源删除都必须列入。

### 定义3.2：未来充分投影

投影P:X→Z称为指定输出Y的未来充分投影，若存在抽象转移\bar F_a与输出映射\bar O，使对所有声明可达状态及允许输入：
\[
P(F_a(X))=\bar F_a(P(X)),\qquad
O(X,a)=\bar O(P(X),a).
\]
阶段内系统需对每个真实阶段成立，或把一个完整tick作为复合转移并保留所有拍内调度影响。若输出包括节点出生身份，则P必须保留足以确定UID/父子/代次和SEAL事件的状态；若只研究功能输出，可选择较粗输出映射，但必须预注册。

**定理3.3（投影闭包充分性）**：若上述交换关系在声明可达域对所有允许输入成立，且初始状态投影相同，则任意共同允许输入后缀下，两状态的抽象未来状态及指定新输出序列相同。

证明：对后缀长度归纳。零步由初始投影相同；归纳步由P∘F_a=\bar F_a∘P得到下一投影相同，再由输出因子式得到本步输出相同。逐步迭代即得。若允许终止/删除，终止条件也必须由P决定。证毕。

### 定义3.4：行为等价与闭包最小化

\[
X\equiv_Y X'
\iff
\forall w\in\mathcal W_{common},Y_{new}(X,w)=Y_{new}(X',w).
\]
其中\mathcal W_{common}是两状态共同允许的所有未来输入后缀，且输出只计新发生的事件，不比较累计历史账本。若域对前缀封闭，该等价关系对一步转移是右不变的：X≡Y X'蕴含F_a(X)≡Y F_a(X')，前提是a对两臂均合法。按此等价类商掉状态，得到相对于Y和输入域的最粗未来行为状态。

固定有限期限H只能定义H-步行为等价；它不能证明无限后缀闭包。有限机器状态数也不自动给出可计算的最小商，因为输入后缀域、整数时钟/预算、无界日志和外部配置可能使完整状态空间非有限。

## 4. 纯历史外置/删除定理

### 定义4.1：历史外置条件

将X拆为(X_D,H)，其中H是拟外置的历史记录。只有在完整拍边界满足以下条件时，才可把H移至只读归档：
- 所有未来规则、守卫、调度、输出判定均不读取H内容；
- 不存在未消费游标指向H的后缀；
- H的长度、哈希、对象身份或容器真值不会通过参数、hook、veto、缓存等间接影响转移；
- 外置操作不改变D中其他字段、不改变异常行为/迭代顺序/时序；
- 原始审计输出如有需要，归档保留其精确字节和偏移映射。

**定理4.2（外置安全）**：若完整转移可写为F_a(D,H)=(f_a(D),h'_a(D,H))，且指定新输出O_a(D,H)=o_a(D)，则投影P(D,H)=D为未来充分投影；H可外置而不改变指定未来输出。

证明：P(F_a(D,H))=f_a(D)，与H无关；输出亦只依赖D。应用定理3.3。证毕。

**反例4.3（仅“内容未读”不足）**：若规则调用veto(len(generic_writes),...)，则即使从不读取日志行内容，日志长度仍可能影响拒写。只有在当前冻结G14-J默认veto恒False且其具体调用闭包已确认的范围内，长度参数不产生转移差异；若替换为Probe子类，须重新证明。

**反例4.4（已消费与未消费记录）**：copy_checks前缀copy_checks[:checked]不再被ValidatedCopyLeases消费；后缀copy_checks[checked:]则被消费并可新增validated。只保留日志名而丢checked，或只删前缀却不校验所有消费者，均不能推出未来等价。

## 5. 出生后父代写入通道：闭包必须保留的跨代边

### 定义5.1：父代子写可用谓词

对父p、子c、地址j、值v，在父节点ISA槽开始前定义：
\[
W_{p\to c}(X,j,v)=
1[p\in N]\,1[c=p.child\in N]\,1[p.live]\,
1[\neg p.halt]\,1[\neg p.fault]\,
1[0\le p.pc<11]\,
1[p.ptr=j<92]\,1[p.reg=v\ne None]\,
1[decode_{eff}(p.mem,p.pc).op=WRITE(child)].
\]
这里effective decode必须包含真实取指包装器/参数归一。成功写入还须通过Pool的目标存在及相应端口条件。对本冻结Pool，WRITE(child)分支没有child.live限制，SEAL也不清除p.child。

于是：
- pending阶段：该边可用于填孔；
- 满填但未SEAL阶段：该边仍存在，保护active_key可能已因满填释放；
- 出生后：只要父代仍可执行且子节点仍在nodes，该边仍允许改写子代内容或程序；
- 子节点在同一tick的UID序列中排在父节点之后时，父写后的内存可在同拍被子节点后续ISA槽取指/读取；其内容区也会在下一tick状态律作用于live子节点。

**定理5.2（出生后写入的未来影响）**：若存在可达状态X及允许输入后缀w，使W_{p→c}(X,j,v)=1，且写入后的差异在子节点后续状态律、门哈希、直接内存读取、取指或生产守卫中被读取，并最终改变指定新输出，则出生后的父代写入对该输出具有未来因果贡献。反之，仅证明WRITE(child)语法分支存在，只能证明结构可用性，不能证明存在这样的可达X、被消费差异或输出效应。

证明：首个写入按定义使两分支子节点内存坐标不同；后续有效消费者把该差异传入转移状态。若最后指定输出不同，即构成因果路径。此为路径证书，不由单一端口存在自动推出。证毕。

**推论5.3（不能以保护失活判历史失效）**：active_key(p,c)=0仅排除该配对通过leases阻止某次门写；它不推出W_{p→c}=0，也不推出所有后续子节点消费者差异消失。故R6的L3满填保护失活定理不能作为全机历史贡献消失证书。

**调度推论5.4（同拍传播的条件）**：若默认UID排序、nextid单调分配使p.uid<c.uid，且本拍执行列表在p的ISA槽后仍包含c、c未在该拍前被删除/跳过，则p的成功WRITE(child)先于c的ISA槽。该写可被c同拍后续指令读取；若写入程序格并改变后续取指地址，则需精确追踪父写与子取指之间的阶段/节点顺序。此推论是源码顺序条件，不是历史事件断言。

### 定义5.5：完整父子未来闭包

若要删除/合并某父代状态p，不能只检查其自身mem或validated/leases。至少要闭包以下跨代引用：
\[
p.child\to c.uid,\quad
(p.pc,p.ptr,p.reg,p.live,p.halt,p.fault)\to W_{p\to c},
\]
\[
W_{p\to c}\to c.mem[0:92]\to
\{c.state\_law,c.gate,c.READ/LOAD,c.NEXT,c.fetch,c.WRITE,c.SEAL\}.
\]
并包括c的调度资格、TTL/born、父子身份、容量/nextid及c后继的child关系。若父节点删除，须确认删除时机相对本拍节点队列；若子节点删除，须确认目标查找与其他写者。跨代依赖图是动态有向图，不是出生时冻结的一张树。

## 6. 可达性与结构性不可达

令\mathcal R(X_0)为固定profile、输入域及资源条件下从X0经所有允许未来输入得到的可达状态集合。

### 定理6.1（正向不变集的无出生证书）
若存在集合K满足：
1. X0∈K；
2. 对每个X∈K及每个允许输入a，F_a(X)∈K（包括状态律、TTL、门写、复活、全部ISA节点顺序和拍末处理）；
3. K中所有状态均无已可SEAL的pending child，且不存在任何能在未来产生可SEAL完整child的写入/分配路径；

则从X0出发所有允许输入下均无未来BIRTH。

证明：由2归纳所有可达状态均属于K；由3每个可达状态无BIRTH转移。证毕。

这是严格充分条件，不是必要条件。证明K不变时必须覆盖所有门写目标和值的真实可达集合，不能把门概率当作概率零；也必须包含出生后父写子、子代状态律和子代ISA的反馈。

### 定理6.2（固定事务不再出生）
对固定父p的当前child c，若证明在所有未来可达状态中下列条件至少一个永久成立：
(a) p不可再进入可执行ISA槽；
(b) p不能形成有效WRITE(child)（PC/有效指令、ptr、reg、child引用至少一项永远不满足）；
(c) c不存在且不能以相同UID重建；
(d) 所有其他可能写者也不能补全c；
且c当前有孔，所有可达路径均不能把孔填满，则该c不能SEAL出生。
注意：若c已满填，只缺SEAL可达性；若已出生，则不再是“该child能否出生”问题，而是其未来功能/后继生产问题。capacity满只阻止新ALLOC，不阻止已有pending child继续填孔和SEAL。

### 定理6.3（资源锁死的必要附加条件）
若len(nodes)≥capacity永久成立且没有TTL/HALT删除，则新的普通ALLOC不可达。但不能推出无BIRTH，因为已有pending child可能仍由父WRITE(child)填满并SEAL。故“无新ALLOC”严格弱于“无新BIRTH”。

### 定理6.4（程序控制封闭候选）
若在某个可达集合K内，所有live父节点可达PC集合均不包含ALLOC、WRITE(child)、SEAL，且门写不可能把任何程序字改到这些端口或使其复活入口重新进入这些PC；所有pending子代又没有其他写者，则K内无新的生产端口。要把它提升为不变集证书，仍须证明状态律对程序不写、门写受限、复活和CompletionEntry不会破坏PC集合不变量。仅静态解码当前程序不能证明该条件。

## 7. 有限状态/相对状态的正确用途

把完整状态分成“控制商状态”与“外部历史”不是简单把绝对数值换成相对数值。一个相对编码\rho(X)只有在保留全部未来相关关系时才可作为投影。例如：
- UID可尝试按节点图同构重命名，但必须保留父child引用、节点顺序调度、nextid分配次序、TTL年龄及输出身份契约；UID排序调度下任意图同构不一定保持执行次序。
- tick可尝试替换为相对年龄，但输入带位置、TTL剩余量、预算剩余量、哈希/事件审计输出若纳入Y，可能破坏时间平移等价。
- born可与当前tick组合为剩余寿命，但SEAL重置born，pending与live的TTL语义必须分开。
- gen在当前冻结规则转移中可考虑作为审计标签外置，但如果输出要求后代generation或未来实验子类读取gen，则不能商掉。
- 绝对历史事件可外置，未消费copy_checks后缀及checked不能一起删除；reg_source仍是未来消费者输入。
- 已出生子代的mem不能因leases失活而从父代未来闭包中删除，因为父代WRITE(child)仍可改写它。

任何相对状态商都必须证明转移同余：若\rho(X)=\rho(X')，则每个共同允许输入下\rho(F_a(X))=\rho(F_a(X'))且新输出一致。只证明当前ISA解码或当前矩阵相同远远不够。

## 8. 反例组：防止过度缩减

1. **相同92格，不同行为**：两个状态父节点mem相同，但child指针/子节点是否存在不同；后续WRITE(child)的成功与目标不同。
2. **相同节点矩阵，不同未来生产**：矩阵相同，但nextid/capacity/TTL剩余不同，ALLOC或存活机会不同。
3. **关系记录相同，未来不同**：validated/leases相同，但child.live不同；active_key一臂成立、另一臂失活。
4. **日志内容未读，长度仍影响转移**：若veto hook读取generic_writes长度，日志不能删除；仅冻结默认hook恒False时可在该范围外置。
5. **保护失活但父代仍写子代**：满填/出生后active_key为None，父child指针仍保留，父程序仍可WRITE(child)；这条边可能继续改变后继功能。
6. **同拍次序不交换**：父先写子程序带与子先执行程序不同；不能只保留tick末态而丢失拍内节点执行顺序。
7. **当前状态律相同，未来输入身份不同**：同一当前mem但剩余输入带不同，后继48格状态及门哈希可不同。
8. **无新ALLOC但仍有出生**：capacity满而已有pending child，父仍可填孔并SEAL。

## 9. 数学结论分级与待证清单

### 已可严格证明（冻结源码条件）
- 定理3.3：未来充分投影的归纳充分性。
- 定理4.2：纯历史记录在无未来消费者/无长度等旁路影响时可外置。
- 定理5.2：若出生后父代写入沿真实消费者路径改变指定新输出，则它构成未来因果贡献。
- 定理6.1：正向不变集无出生充分证书。
- 定理6.3：容量永久饱和且无删除时无新ALLOC，但不排除已有pending出生。
这些是一般数学定理或条件性定理；没有宣称其前提已在U1全状态域成立。

### 已由当前源码复核（静态FACT）
- Pool的WRITE(child)不检查child.live，SEAL不清除父child指针。
- 满填释放active_key不关闭WRITE(child)。
- 默认UID排序及单调nextid允许父先于子执行；若两者都在执行队列且父指令满足条件，则同拍父写后子可继续执行。
- persistent ALLOC仍可经过TraceCombined的外层observe追加trace行，但该行不区分reuse和真实分配。
- parent有persistent守卫控制消费者；gen在当前冻结转移路径未发现控制分支消费者。

### 未证明（OPEN）
- 自然历史中UID43出生后父UID42是否实际成功WRITE(43)，以及具体写入值、地址、时刻和后继消费者。
- 该写通道是否实际参与UID43后继生产或功能。
- 96文件所有动态消费者/Probe覆写和全部外部运行时变更的全域闭包。
- 在给定完整U1初始状态与所有允许输入下的精确可达集合、状态空间大小、不可达集合或全局无生产证明。
- 原NL53历史身份：独立SEAL指纹与完整出生后账本仍缺；不得用恢复轨迹自身哈希自证。

## 10. 对后续机器数学的唯一建议

不建议立刻运行大规模状态枚举或寻找更多地址。数学上先建立一份**阶段化完整状态契约**：逐阶段列出读集、写集、守卫、输出与调度位置；特别把父代在BIRTH后仍持有child引用的WRITE(child)列入跨代依赖闭包。然后按消费者闭包逐步缩减，未知边保留，不允许按“日志/谱系/历史”标签先验删除。

若未来获得UID43出生后至首次成功ALLOC/SEAL、死亡或TTL删除的连续原始账本及完整检查点，可对真实后继写通道做历史事实核验；这与当前数学定理分开。现有证据不足以声称该通道在自然轨迹实际触发。

交付角色B。下一步由A决定是否要求C将阶段读写集做成机器可检验契约、或由D独立审查本数学成果。未更新CURRENT/HANDOFF；未改变U1/L567；9b仍未通过，10未证。


---

# D要求的最小修订（规范性勘误，2026-12-08）

本节是对原文定义2.1、2.2、3.4、5.1及定理6.1/6.2/6.4的**规范性替代**。如前文简写与本节冲突，以本节为准。未改写其余证明与反例。输入锚点：D审计提交 `1c207b9977fdeffb99a0bca483156aefd5debfda`，审计文件blob `f5363dd4dc01d6fafed16bb8bec310adc8803a0d`；A裁决见 `decisions/U1_FUTURE_STATE_CLOSURE.md`。冻结对象仍为G14-J BootstrapPool、source pin `510d1520f`。仅数学与源码分析；无机器运行、反事实、历史重放或物理修改。

## R1. G14-J完整状态的逐字段契约（替代定义2.1）

**状态切点约定：**本研究的主转移系统只在完整tick边界取状态，定义为FairPool._step(t)及其当前MRO所有覆盖/包装均返回后的边界。拍内状态不属于本研究的可恢复切点；若未来要研究拍内恢复，必须另加phase ID、门阶段是否完成、runnable队列快照及游标、ISA队列位置、已执行UID集合、包装器暂存状态、关系消费游标和拍末快照标志，不能从tick边界状态推断拍内可恢复性。

|状态类别|字段/对象|未来动力学消费者或协议作用|分类裁决|
|---|---|---|---|
|节点动态|nodes[uid].mem[0:92], pc, ptr, reg, child, live, halt, fault, born, uid, parent, gen|状态律、门SHA/目标、取指/ISA、ALLOC/WRITE/SEAL、TTL、调度及后继节点|动力学状态；None与trit 0不同|
|全局动力学/资源|nextid, capacity, ttl, budget, current/next tick, allocation_attempts, denials, faults, active_steps, max_nodes, removed|ALLOC准入及UID生成、TTL删除、预算/停止、运行结果契约|其中nextid/capacity/ttl/budget及时间位置为动力学；其余计数若未被守卫读取则为输出/审计元数据，须逐字段按本MRO核实|
|输入|_input_tape完整内容及身份/SHA、当前tick索引；若无显式tape则固定LETTERS与索引；step_fn/input_law具体函数身份及配置|_update_states读取当前输入字符并调用step_fn；未来后缀改变状态律及门SHA|动力学状态/环境契约；只保留字符集或tape前缀不充分|
|调度|scheduler, scheduler_seed, rng内部状态（shuffle时）, instruction_order生成规则|FairPool.instruction_order决定顺序；UID模式按排序；shuffle消耗RNG|调度动力学状态；当前UID profile下seed/RNG不参与实际排序，但仍保留配置身份，不跨scheduler商掉|
|配置/物理身份|实际profile、MRO、方法拥有者/覆盖、capacity/budget/ttl/scheduler/mode/step_fn/input_tape、protection、release_on_full、pair_only、simultaneous、gate_isa、completion_entry、exploration_entry、local_next、relative_flow、normalize_operands、boundary_flag、soft_failures、wrap_missing及相关构造参数|决定可用转移、门、指令归一、关系及失败语义|固定环境/物理参数；比较状态前必须相同，不是可任意删除的历史|
|关系动态|reg_source、copy_checks及checked游标、validated、leases及其地址集、相关实例配置|Trace/Verify包装器产生来源检查；ValidatedCopyLeases消费未消费后缀；active_key/fetch/veto影响门写|凡可改变未来转移者均为动力学状态|
|跨节点/谱系元数据|founders、parent_map|ALLOC读取parent_map[parent]以派生后代祖先/深度元数据；founders用于初始化/输出说明|若指定输出Y包含谱系/代次/身份，属于输出充分状态；若Y仅限功能轨迹且证明没有其他消费者，可外置。不得把parent_map一概称纯日志|
|事件/观察/审计|events、provenance、branches、trace、generic_writes、selfwrites_all、seal_band、birth_detail、denials/faults等记录|按实际MRO逐一检查是否被未来守卫/钩子/输出读取；容器长度/身份可能被veto/hook读取，未消费后缀可能被游标读取|不是按名字判定。仅在证明内容、长度、身份、迭代顺序、异常行为、hook及游标均不影响未来动力学后，才可对指定Y外置|
|Python运行API/检查点协议|_next_tick, _ran, _stepping|step()要求连续tick；run()要求fresh pool；异常时_run状态会改变；_stepping阻止重入|不属于机器ISA内生状态，但属于“该Python对象能否继续step/run”的协议状态。若Y仅为物理未来轨迹且重建器明确接续，可排除；若Y包含API调用可用性/恢复合法性，必须保留|
|未实例化拍内局部量|当前t、局部order/runnable列表、当前uid、局部门/ISA临时变量|仅在拍内转移执行期间存在|完整tick边界系统中已被转移函数消耗，不另存；拍内checkpoint则必须显式加入|

补充限定：
1. `parent_map`在ALLOC中由`pa=self.parent_map[uid]`读取，并写入新UID的祖先/深度元数据；其影响是谱系输出，不等于当前ISA守卫。
2. `gen`被ALLOC读取以生成`u.gen+1`并写入BIRTH事件；当前冻结转移未发现gen参与状态律、门或ISA控制守卫，但若Y包含generation/BIRTH身份，它不能被商掉。
3. `Pool._step`中的events回填parent_map代码在G14-J实际Bootstrap路径被`FairPool._step`覆盖；当前路径不执行该回填。不得把被覆盖实现当成本profile消费者。
4. `generic_writes`长度作为ordinal传入门veto接口；当前GatedPool默认_veto_gate返回False，故在此固定MRO/无实例覆写下长度不改变该决策。但Probe覆写或不同MRO必须重新证明。
5. 该表是当前冻结G14-J路径的逐字段分类契约，不声称穷尽外部猴补丁、任意子类或其他U1 profile。

## R2. 精确tick阶段（替代定义2.2）

对完整tick t，当前G14-J BootstrapPool实际阶段复合定义为：
`F_tick = F_snapshot ∘ F_relation_consume ∘ F_ISA_scan ∘ F_gate_batch_revival ∘ F_TTL ∘ F_state_law`。

1. **状态律**：FairPool._step先调用_update_states(t)，按当前输入更新nodes中所有live节点的48格；halt/fault但仍live者也更新，pending child不更新。
2. **TTL**：随后按UID顺序删除满足t-born>=ttl的节点，记录removed；删除先于门和ISA。
3. **批量门/复活与runnable队列**：MutationRevivalPool.instruction_order取得本拍节点顺序；对整份顺序先逐个执行live节点门路径及程序变化复活判定，形成runnable序列。当前门方法由DistributedGatePool覆盖，外层按MRO经过ExplorationEntry、CompletionEntry、ValidatedCopyLeases等包装。**全部节点门评估完成后**才进入ISA，不是某节点门后立即执行该节点ISA。
4. **ISA逐UID扫描**：按runnable队列顺序逐节点执行；取指包装器、ISA、READ/WRITE/ALLOC/SEAL及Trace/Verify副作用均按真实MRO发生。若父UID较小，父ISA可能先于子ISA；父WRITE(child)之后子节点仍在队列且未删除/跳过时，可在同拍后续ISA槽读取/取指新值。
5. **关系消费**：内层ISA扫描结束后，ValidatedCopyLeases消费checked之后新增的copy_checks后缀并更新validated/checked。该消费不能提前到每个节点ISA之间。
6. **拍末快照**：CyclicConstructionPool等当前MRO拍末处理记录满填快照/完成信息；与SEAL实际BIRTH事件分开记录。

`Pool._step`中parent_map对events的防御性回填不在当前路径：实际FairPool._step覆盖它，故不属于本profile阶段复合。当前门哈希使用状态律更新后的48格。SHA触发是状态确定的，不可把1/27写成独立随机事件。

## R3. 固定全局输入语言的行为等价（替代定义3.4）

先固定机器物理配置Θ、输入语言W、指定新输出契约Y及运行/终止协议。W可以是：
- 一个确定的完整输入tape及其所有前缀；或
- 明确给定的所有合法输入后缀集合（例如Unicode标量序列），且对所有待比较状态完全相同。

不得分别取两个状态各自允许输入语言的交集，再只比较交集上的输出。输入拒绝、非法输入、预算耗尽、tape耗尽、异常/终止类别及是否还能继续step/run，若属于指定运行契约，必须作为输出观察的一部分。

定义：
[
X simeq_{W,Y} X'
iff
orall win W,quad Obs_Y(X,w)=Obs_Y(X',w),
]
其中Obs包含在同一全局输入w下的指定新事件/生产输出及约定纳入的拒绝、终止和协议结果；原始历史仅在其被Y明确要求时比较。

若W对前缀封闭，且对等价状态的每一步使用同一个全局环境字母a；并且转移在两臂均定义（若一臂拒绝，拒绝结果本身已由Obs区分），则右不变性证明如下：取任意共同输入后缀w=a·v。由等价定义，首步输出相同；再由确定转移及剩余后缀v仍属于固定W的相应后缀域，若后继状态不等价则存在一个后缀区分它们，与原状态对所有W后缀等价矛盾。因此F_a(X)≃F_a(X')。对w长度归纳，得到每步新输出与终止/拒绝观察一致。无限后缀等价要求对所有有限前缀观察一致并对无限运行的终止/无限输出语义另行固定；仅证明有限期限H内一致只能称H-步等价，不能升级为无限未来等价。

## R4. 父代WRITE(child)执行守卫精确定义（替代定义5.1）

在**批量门/复活阶段完成后、父节点ISA槽开始前**取状态X。令`d=decode_code(_fetch_code(p,p.pc))`，其中_fetch_code及normalize_operands绑定当前G14-J实际MRO。定义：
[
W_{p	o c}(X,j,v)=
mathbf1[pin nodes]mathbf1[p.live]mathbf1[
eg p.halt]mathbf1[
eg p.fault]
mathbf1[0le p.pc<11]mathbf1[0le p.ptr=j<92]
mathbf1[p.reg=vin{0,1,2}]
mathbf1[p.childin nodes]mathbf1[d.op=2]mathbf1[d.arg=0].
]
此谓词描述当前Pool基础WRITE(child)分支的执行前提；实际成功还需该ISA槽确实执行、fetch/decode无异常且目标节点在写入时仍存在。实现中WRITE(child)不要求目标child.live，也不要求child.parent=p；若研究“真实谱系子代”身份，另定义`LineageChild(p,c): c.uid=p.child ∧ c.parent=p.uid`，不可把它混进Pool指令守卫。p.reg条件表示寄存器值属于trit域，而不是把变量v与非空条件写成有歧义的混合等式。写入效果为`c.mem[p.ptr] := p.reg`。

## R5. 可达性定理的证书地位（替代定理6.1/6.2/6.4的解释）

定理6.1、6.2、6.4均为**条件充分证书模板**，不是已对G14-J当前真实初态证明的结构不可达结论。

要把6.1实例化为机器定理，必须同时给出：
- 明确的真实完整tick边界初态X0及固定Θ/W/Y；
- 具体、非空且可检验的状态集合K或谓词φ(X)，证明X0∈K；
- 对R2列出的全部阶段逐一证明：若φ(X)成立，则任意W允许输入下φ(F_tick(X))仍成立；
- 证明φ排除所有新ALLOC、已有pending填孔、父代/其他节点WRITE(child)、SEAL及任何替代出生路径；
- 把TTL删除、复活、门写、队列变更、关系消费、资源释放及拍末处理纳入归纳。

在没有上述具体K/φ和归纳保持证明时，只能说“若存在这样的不变集，则无BIRTH”，不得说当前U1结构上不可能生产。6.2固定事务的无出生条件亦须由所有写者/控制流不可达不变量证明，不能把“所有路径均不能填孔”直接当作已经证明。6.4程序控制封闭须证明控制位置集合、门写与复活均保持封闭，且全部现存pending目标及父子写者被覆盖。

## R6. 结论等级及本轮差异

- **严格一般数学证明**：定理3.3投影交换归纳、定理4.2历史外置因子化、R3固定输入语言下的行为等价右不变性（在所列确定转移/拒绝观察前提下）、不变集归纳原理。
- **源码FACT（限G14-J冻结MRO）**：R1/R2/R4所列字段、真实阶段顺序、Pool WRITE(child)执行条件、SEAL不清父child、active_key失活不关闭父写子通道。
- **条件性机器定理/模板**：父写子差异沿真实消费者改变指定新输出；定理6.1/6.2/6.4的不可达充分证书；历史外置与相对商的机器应用。
- **实验支持**：目前仅恢复轨迹中UID42→43四格程序位的实际READ→同址成功子写链；没有UID43出生后执行/消费/下一生产证据。父代出生后WRITE(child)仅源码可用，未证自然发生。
- **未证明**：G14-J真实初态的非平凡正向不变集、完整精确可达集合、全局结构不可达、具体安全相对状态商、自然出生后父写子贡献、全MRO外部覆写闭包。

**本轮只完成D要求的最小数学修订。** 未运行机器、未反事实、未重放、未改U1/L567；未更新CURRENT/HANDOFF（由A维护）。下一步由D仅审本次修订差异，之后A最终裁决。
