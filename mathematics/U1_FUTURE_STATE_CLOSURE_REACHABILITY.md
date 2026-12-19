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

# B第二次最小修订：D复审差异纠正（2026-12-08）

本节整体替代前一节“D要求的最小修订”中的R1–R4表述；R5/R6的条件证书与证据边界继续有效。本次只按A第二次裁决修正，不推倒原数学结构。

## 修订输入与源码身份

- 本轮实际分支最新输入HEAD：4b9a26ec287d3ec24816a2356b984f610c73606a
- 输入数学文件blob：0d482aa1d6994a7bbff4bb3f87faefdb2e4fefe9
- 输入D审计文件：science/U1_FUTURE_STATE_CLOSURE_AUDIT.md；审计在原报告后追加了R1–R6差异复审及第二次修订要求。
- 输入交接：artifacts/U1_FUTURE_STATE_CLOSURE/HANDOFF.md；A裁决锚点为bacce761032e045a0d33d089c5c791951c7cd7dd。HANDOFF的管理基线早于本轮实际分支HEAD，故本次以实际读取的4b9a26ec...作为数学文件修改输入，不沿用旧基线。
- 冻结对象：G14-J BootstrapPool / historical-bootstrap-path-b / source pin 510d1520f。
- 本轮直接回读源码blob：bootstrap.py e2d04ef938c438e3a9f7cc3fb62a657cfd6f24a8；node.py dc48733cd3f333e8dd87a54b44c25225265cb0a3；pool.py 3977419428dd35781f2e7ff950044406332961ae；fairpool.py 24cbf49e91736e172f84674b564ba87dd7e52341；cyclic_construction.py 360cb6d367a1fd0acdb299e8a72c2146eb99d62a；validated_copy_leases.py af88627b210b18614f7db3022916ddf3ad8ecd57；verify_transfer.py 3ec7dd8a3b1e8a1a2c1a232169d377eedf9a756a；dataflow_leases.py 6eb00364a2a253f702a5cfb15791c5f28f34330e；local_flow.py a0da124dd492ad2910cdaaba88f25500a2371d2f；combined_trial.py abf93054bef8e3d31334ab155f234b06cf3cca4b。
- 本轮仅静态读取数学文本、A/D裁决、HANDOFF与冻结源码；未运行机器、未反事实、未重放、未修改U1/L567。

## R1. 状态分类与明确输出契约Y（第三次修订定义2.1）

本节把未来动力学状态、运行API协议状态和指定输出契约分开。本文只对冻结G14-J BootstrapPool / historical-bootstrap-path-b / source pin 510d1520f及其实际MRO作分类。

### 1.1 三类状态与输出

- \(X_{dyn}\)：决定后续物理转移的状态，包括节点内存/寄存器/控制状态、资源、输入位置、配置、实际动态关系及被未来消费者读取的账本后缀。
- \(X_{api}\)：决定同一Python对象能否按API继续运行/恢复的协议字段，包括 _next_tick、_ran、_stepping。本模型切点是完整tick边界；不主张支持拍内checkpoint。若要在拍内恢复，必须增加当前phase、runnable队列/游标、已执行UID、局部包装器状态及各账本偏移。
- \(Y_{G14J}\)：本数学交付明确承诺保留/比较的运行结果。它包括节点/生产/谱系终态与事件、配置/输入身份、SEAL前满填快照及下表列出的审计账本。Y是输出契约，不等于所有字段都是物理状态；但任何影响未来生成Y的控制字段都必须保留在未来充分状态中。

### 1.2 X_dyn的逐字段归属

1. **节点状态**：每个节点的 uid、parent、gen、mem[0:92]、born、live、pc、ptr、reg、child、halt、fault；None与trit 0不同。gen同时是节点/生产身份与代次输出字段：ALLOC以父节点gen+1初始化child，BIRTH事件显式输出child.gen。即使当前冻结规则未以gen作分支守卫，也不能在本Y契约中丢弃。
2. **分配与谱系**：nodes、nextid、capacity、ttl、budget、current tick及parent_map。parent_map不是纯历史：ALLOC实际读取parent_map[uid]以派生新child的祖先/深度元数据并写入新映射；本Y包含父系/祖先映射，所以它是未来动态状态和谱系输出状态。当前FairPool._step覆盖Pool._step，不能误称Pool._step末尾的事件回填在本profile执行；这不改变ALLOC分支直接读写parent_map的事实。
3. **初始来源元数据**：founders纳入Y_G14J的运行来源记录。当前BootstrapPool固定为单一创始者，且profile_record给出初始状态、空程序、输入律与配置；在这个严格profile中founders可由初始配置唯一导出，但本契约仍将其作为来源元数据纳入Y，不把这一可导出性推广到多创始者Pool。
4. **输入与调度**：完整输入tape及SHA身份、当前位置/剩余后缀、input_law/step_fn身份；scheduler及其必要轮转/RNG状态。当前UID调度不使用shuffle RNG，但结论不推广至其他调度器。
5. **规则与MRO**：实际profile、类继承链/MRO、方法覆盖及所有实际配置，包括mode、persistent、protection、release_on_full、pair_only、soft_failures、local_next、relative_flow、normalize_operands、boundary_flag、wrap_missing、completion_entry、exploration_entry、gate_isa等。
6. **未来关系消费者**：reg_source、copy_checks、checked、validated、leases及其地址集合。当前pair_only=False，故pair_checked不推进，是惰性配置字段；不能把它写成当前活跃游标。若切换pair_only=True，须将其重新纳入动态消费状态。
7. **输出控制状态**：alloc_band和full_seen虽不直接改变ISA物理转移，却会改变未来Y，必须保留在Y_G14J的未来输出控制状态中。ALLOC时alloc_band保存程序带快照，SEAL读取它生成seal_band；full_seen决定某UID是否追加一次full_snapshots。因此，复现Y所需的未来充分投影必须保留二者，不能仅保存最终节点矩阵。
8. **外部API**：_next_tick、_ran、_stepping归入X_api，不伪装成ISA内生状态；但若目标是同一对象继续step/run，则它们属于恢复协议必需状态。

### 1.3 Y_G14J的明确账本契约

下表字段均属于本交付的指定输出契约；标为“输出记录”的字段本身未必是物理守卫，但不得从所承诺的Y中省略。标为“未来输出控制”的字段还必须参与未来充分状态。

|来源层|纳入Y_G14J的字段|分类与原因|
|---|---|---|
|Bootstrap/profile|profile_record、founders、initial_state、initial_program、input_law、input_tape_sha256、capacity、budget、ttl、scheduler、MRO/configuration|运行来源与可复算身份；founders在本固定profile可由初态/profile导出，但仍显式记入Y|
|Node/Pool|节点完整终态、parent_map、gen、events、provenance、branches、denials、faults、allocation_attempts、active_steps、max_nodes、removed、selfwrites_all、seal_band|节点/谱系/生产/失败/资源输出；parent_map与gen既有未来消费者也有输出意义|
|Pool/Construction|alloc_band、full_seen、full_snapshots|**未来输出控制状态**：alloc_band被SEAL读取以生成seal_band；full_seen控制满填快照是否追加；full_snapshots为Y中的SEAL前满填观察|
|Gate/DistributedGate|generic_writes、generic_triggers、skipped_isa、generic_changed、generic_program_changes|门触发/写入及程序变化账本；generic_writes长度会传入veto hook，冻结默认hook恒False，但仍按Y保留|
|MutationRevival|revivals|复活事件输出|
|Completion/Exploration|entries、exploration_entries|门写触发的执行入口/PC恢复记录|
|CyclicConstruction|wraps|边界回绕观察记录|
|ValidatedCopyLeases|validated、leases、blocks、checked|validated/leases/checked是当前关系消费者状态；blocks为保护拒写输出|
|TraceCombined|trace、reg_source、copy_checks|trace为观察记录；reg_source/copy_checks及checked影响未来关系验证/保护|
|CombinedPool|reused|持久pending-child复用计数；复用行为改变控制流，计数纳入Y|
|Dataflow/LocalFlow|pair_checked、soft_events、flow_events|pair_checked在当前pair_only=False惰性不推进；soft_events/flow_events为控制与失败观察输出|

因此本契约的Y包含：运行来源、节点与父系/代次、事件/生产、门写/保护/复活/控制流账本、SEAL前满填快照和终态。任何具体实验若未导出上述某字段，必须在该实验manifest中明确缩小Y并列出缺失项；不得将缺失解释为字段不存在或纯历史。任何未列出的外部覆写、其他Probe/MRO或未审查消费者均为UNKNOWN。本表不是所有U1子类的全字段穷尽证明。

## R2. 真实嵌套调用下的tick阶段（第三次修订定义2.2）

冻结BootstrapPool实际主顺序：

状态律 → TTL删除 → 整批门/复活并构造runnable队列 → 逐UID ISA及该UID实际经过的包装器后处理 → 完整扫描返回后的拍末满填快照。

必须区分**指令循环包装链**与**取指方法链**：

1. FairPool._step先更新live节点状态，再按TTL删除节点，随后调用instruction_order(t)。当前MutationRevivalPool.instruction_order在返回runnable队列前，对调度顺序完成整批门写/复活筛选。因此门/复活整批发生在ISA扫描前。
2. DataflowLeasePool._instr_loop对runnable顺序逐UID循环；每个UID调用LocalFlowPool._instr_loop(t,[uid])。该调用返回后，Dataflow层才执行pair_only相关的copy_checks消费（仅pair_only=True时）及soft-failure后处理，然后进入下一个UID。当前BootstrapPool固定pair_only=False，故pair_checked不推进。
3. LocalFlowPool._instr_loop对有效节点在分流前调用self._fetch_code(n,n.pc)，再判断是否由local_next/relative_flow特判直接执行。对NEXT及相对branch/jump特判，确实**绕过下层_instr_loop包装链**：不进入CyclicConstructionPool._instr_loop、ValidatedCopyLeases._instr_loop、TraceCombined._instr_loop/observe，因而该特判本身不生成TraceCombined的copy_checks，也不执行Cyclic层的wrap_missing后处理。
4. 但上述特判**没有绕过取指方法链**。self._fetch_code由LocalFlowPool调用并经super()沿当前MRO到ValidatedCopyLeases._fetch_code；在protection=True且active_key有效时，该方法仍会把当前PC四格地址并入leases[key]。因此特判可能扩张leases，即使它不经过TraceCombined.observe/copy_checks。不能笼统表述为“特判绕过ValidatedCopyLeases”。
5. 对未被LocalFlow特判直接处理的UID，LocalFlow将单UID委派到下层CyclicConstruction/ValidatedCopyLeases/TraceCombined链。TraceCombined.observe在底层ISA前记录局部信息，下层执行返回后追加trace及可能的copy_checks；随后ValidatedCopyLeases立即消费该UID处理产生的copy_checks[checked:]，更新validated并推进checked；之后才逐层返回并执行Cyclic层该UID的wrap_missing后处理。消费发生在该UID下层Trace/ISA返回后、下一个UID开始前，不是整轮ISA结束后的统一操作。
6. 当前pair_only=False，DataflowLeasePool的pair_only专属消费不执行；若另一个profile设为True，Dataflow层会在每个UID的LocalFlow调用返回后消费新增copy_checks并推进pair_checked，仍为逐UID后处理。
7. 全部runnable UID扫描及逐UID外层后处理结束后，FairPool._step返回；CyclicConstructionPool._step随后遍历nodes，依据full_seen追加full_snapshots。该快照严格晚于完整UID扫描。

故精确顺序是：状态律→TTL→整批门/复活→逐UID执行（分清每个UID的_instr_loop委派路径与_fetch_code方法路径）及其逐UID后处理→整轮结束后满填快照。任何将ValidatedCopyLeases消费合并为tick末操作的抽象模型，都需要单独证明其对完整Y、异常截断语义及状态转移可交换；本源码事实不支持无证明合并。

## R3. 残余语言索引的未来行为等价族（替代定义3.4）

固定物理配置Θ、确定性转移/输出语义及指定观察契约Y。对任意输入语言L⊆Σ*，定义：

X ≈_L X'  当且仅当  对所有w∈L，Obs_Y(X,w)=Obs_Y(X',w)。

令a∈Σ，定义消费首字母a后的左残余语言：

a⁻¹L = {v∈Σ* : av∈L}。

这里必须把“状态等价”与“当前环境还允许哪些后缀”一起索引。一般情况下，a⁻¹L不等于L；前缀封闭也不推出二者相等。

**定理R3（残余语言转移定理）**：设a是L中允许的首字母（即a⁻¹L非空）。若X≈_L X'，且两臂对a均有定义、首步输出相同，消费a后分别到达F_a(X)、F_a(X')，则：

F_a(X) ≈_(a⁻¹L) F_a(X')。

**证明**：任取v∈a⁻¹L。由定义av∈L。初态等价给出Obs_Y(X,av)=Obs_Y(X',av)。确定性转移的观察分解为首步输出与后继在v上的观察串接；由两臂首步输出相同，消去相同的首步观察后，得到Obs_Y(F_a(X),v)=Obs_Y(F_a(X'),v)。v任意，故后继状态在a⁻¹L上等价。证毕。

**定义域/拒绝/终止条件**：
- 可将非法输入总化为带显式REJECT标签的终止转移；这样两臂若一臂接受a而另一臂拒绝，首步观察立即不同，不能误判等价。
- 若不采用总化，则定理前提必须明确要求两臂对a均有定义且输出一致；若一臂无定义/拒绝，拒绝结果作为Obs区分。
- 若a⁻¹L为空，后继关系在空语言上真空成立，但它不表示存在任何允许的后续环境输入。
- 对有限固定tape，当前位置i的语言L_i取为该位置剩余tape的所有允许前缀（并按协议纳入tape耗尽/拒绝观察）；消费当前字符a_i后，L_(i+1)=a_i⁻¹L_i。等价关系随输入位置更新，不能固定为一个不变的W。
- 若输入域为全体有限字符串Σ*，则对任意a有a⁻¹Σ*=Σ*，此时残余语言恒定，才退化为同一个≈_(Σ*)右不变等价。
- 对无限输入Σ^ω，定义Obs为完整输出流及明确指定的终止/拒绝/接受语义，残余定义为a⁻¹L={v:av∈L}。不能仅凭所有有限前缀输出相同就宣称任意无限运行性质相同；例如非前缀决定的liveness/公平性性质必须直接纳入无限轨迹观察或另证连续性/有限可判定条件。

此修订替代前文“W前缀封闭即可推出同一个W等价右不变”的说法。该旧推理已由D给出的有限前缀闭语言反例否定，不再作为本研究结论。


### 固定tape语义补充（本轮仅澄清定义域）

对BootstrapPool给定完整固定tape \(T=t_0t_1\ldots t_{B-1}\)，在位置i定义：
\[
L_i^{obs}=\{\epsilon,\ t_i,\ t_it_{i+1},\ldots,t_i\cdots t_{B-1}\}.
\]
这是**同一确定tape所允许观察期限对应的前缀集合**，不是机器可任意选择的未来输入集合，也不表示字符可以被环境替换。消费当前字符\(t_i\)后，左残余\(t_i^{-1}L_i^{obs}\)恰为下一位置的允许观察期限集合（按终止观察约定保留空串）。因此R3残余语言索引定理仍成立，但其有限tape解释是随位置移动的观察期限族。

若比较实际完整运行而非所有有限观察期限，必须同时固定当前位置后的**确切剩余tape后缀**、剩余budget/运行长度，以及tape耗尽、正常终止、fault/halt和拒绝的观察语义；不能只说“未来输入相同”而省略运行终点。完整tape SHA若属于Y，也须固定完整tape身份（包括budget之外的未消费后缀）。本补充不改变R3定理、证明或已通过结论。

## R4. 父代WRITE(child)谓词、可达ptr不变量及取指副作用（修订定义5.1）

### 4.1 ptr非负不是Pool WRITE的显式守卫

Node初始化ptr=0。冻结BootstrapPool实际MRO中，ptr更新路径为：
- Pool基础NEXT arg=0：ptr递增1；
- Pool基础NEXT arg=2：ptr由非负trit表达式对92取模；
- Pool基础NEXT arg=3：ptr置0；
- 当前Bootstrap配置local_next=True时，LocalFlowPool对NEXT arg=0/2/3分别使用模92、模92、置0的非负更新；
- 当前MRO没有其他将ptr写成负值的路径。

因此，对由合法Node初态、正常ISA及固定G14-J MRO可达的状态，ptr≥0是归纳不变量：初态成立，所有ptr赋值保持非负。注意Pool基础WRITE源码只显式检查ptr>=92，没有显式检查ptr<0；Python负索引在外部注入ptr=-1时会指向最后一个内存格。因此0≤ptr<92是“正常可达状态中的成功写地址条件”，不是对任意被外部篡改对象的原始源码守卫。

### 4.2 有效指令字是实际ISA槽消费值，不是无副作用查询

定义d_slot(p,t)为该父节点在本拍实际ISA槽中最终被底层ISA decode的有效四格指令字，已包含当前MRO的operand normalization。不得为数学谓词额外调用_fetch_code来“查询”d，因为_fetch_code可能改变状态。

当前冻结MRO中：
- TraceCombined.observe在让下层执行前调用_fetch_code以记录观察；
- 底层Pool ISA执行时还会再次取指；
- LocalFlowPool为判断local_next/relative_flow特判也可能先取指，再委派下层；
- ValidatedCopyLeases._fetch_code在protection=True且active_key有效时，会把当前PC对应四格地址并入leases[key]；
- 同一节点/PC/配对在本槽重复取指时，leases以集合update并集扩张，对同一地址集合是幂等的；但这些调用仍是有副作用的状态转移，不能从完整状态转移中删除，也不能把任意额外取指视为纯观察。

故谓词中的指令条件应解释为“实际ISA槽消费的d_slot满足decode.op=WRITE且归一化arg=child”，取指包装器引起的lease变化属于该ISA槽前后转移的一部分。

### 4.3 reg三态可达不变量（新增证明）

在冻结G14-J合法初态、固定BootstrapPool MRO/configuration及无外部对象篡改的可达域内：
\[
\boxed{reg\in\{0,1,2\}\quad\text{且}\quad reg\ne None.}
\]

**归纳基**：Node.__init__的默认寄存器值为0；BootstrapPool创建创始者及ALLOC创建pending child时均使用该默认值。

**归纳步**：对当前MRO静态枚举reg写者：
- Pool的READ分支把当前节点mem[ptr]读入reg；READ先检查ptr<N。由ptr≥0可达不变量，读取地址在[0,92)。
- Pool的TEST/LOAD分支先检查0≤address<N，再把当前节点mem[address]读入reg。
- 当前BootstrapPool配置boundary_flag=False，故LocalFlowPool中给reg赋值的边界标志分支不可达。
- 当前冻结MRO未发现其他reg写者；branch只读取reg。WRITE把reg写入目标内存，不把目标内存值反向写入reg。
- 创始者初始92格由_validate_trits验证为三态；live节点的48格状态带由冻结candidate_step/reference_step在模3运算下保持三态；门写值由模3生成；Pool WRITE写入的值来自已归纳为三态的reg。pending child虽可含None，但只有所有92格非None时SEAL才令其live；其所有已填格均来自三态来源。因此任一live节点可被READ/LOAD的内存格均属于{0,1,2}。

于是每个可能的reg赋值都写入三态值；没有其他赋值路径，归纳成立。

**源码守卫与可达域不变量必须区分**：Pool WRITE源码显式检查u.reg is None，并没有显式执行u.reg in {0,1,2}检查。reg∈{0,1,2}是本冻结profile合法可达域上的归纳不变量，不是源码守卫；同理，ptr≥0来自可达域不变量，而Pool WRITE源码仅显式检查ptr>=N。外部直接篡改Node对象、注入非法reg/ptr或换用其他MRO时，上述归纳不适用。

### 4.3 精确执行前置条件与谱系身份分离

在批量门/复活阶段完成后、父p的ISA槽开始前取状态X。对当前可达域，父代成功WRITE(child)的执行前置条件可写为：

- p仍在nodes，p.live=True，p.halt=False，p.fault=False；
- 0≤p.pc<11；
- ptr非负不变量成立，且p.ptr<92；目标地址j=p.ptr；
- p.reg∈{0,1,2}；
- p.child仍指向nodes中的目标c；
- 实际ISA槽有效指令d_slot满足decode.op=WRITE、归一化arg=child；
- ISA槽确实执行，且实际WRITE分支查找目标时c仍存在。

写入效果为c.mem[p.ptr] := p.reg。该基础Pool分支不要求c.live=False，也不要求c.parent=p。若研究谱系子代而非指针当前指向的目标，另加身份谓词c.uid=p.child且c.parent=p.uid；不可把该身份条件伪装成WRITE源码守卫。

## R5. 可达性定理证书地位（沿用）

定理6.1、6.2、6.4仍是条件充分证书模板，不是当前G14-J真实初态的结构不可达证明。实例化必须给出真实完整tick初态X0、固定配置/输入域、具体可检验K或φ、对R2全部真实阶段的归纳保持证明，并覆盖新ALLOC、pending填孔、所有父子/其他写者、门写、复活、TTL、队列及SEAL。缺少这些对象时，不得宣称当前机器全域结构不可达。

## R6. 证据分级与停止线（沿用）

- **源码FACT（限冻结G14-J MRO）**：出生后Pool WRITE(child)分支不检查child.live；SEAL不清除父child引用；ValidatedCopyLeases满填失活只关闭该配对的门写保护，不关闭父代ISA写子通道；R2/R4所列真实包装调用和取指副作用。
- **派生恢复轨迹的实验支持**：UID42→43构造期间四格程序位的实际READ→同址成功子写链；这是P→Q材料/程序角色传递，不是Q出生后功能表达。
- **OPEN**：UID43出生后是否执行并消费这些程序位、UID43→44生产、旧新共同参与生产、原NL53历史身份、完整精确可达集合及安全相对商均未证明。缺失原NL53独立SEAL指纹和UID43出生后连续账本的边界不变。
- 不运行新机器、不反事实、不重放、不扩窗、不改U1/L567。本轮数学修订不构成第9阶递归机制积累阳性；第8阶既有局部因果证据保持，第9阶未通过，第10阶未证。

**本轮只完成A批准的四项数学/源码语义修订。** 交D仅审R1–R4差异；D复审通过后由A最终验收。B不更新CURRENT.md或HANDOFF.md。


---

## 本轮B第三次最小补充交付记录（2026-12-08）

- 角色：B数学研究。
- 实际输入分支HEAD：292f2a0d34c2fee5b9ddd6390765a1106d42d537。
- A管理裁决：c8fb5bc2b9665a084258af7f7d6bc9c13271c6dd。
- D第二轮独立审计：提交7c0df7628718d35e7319811a9f65382ad821480f，审计blob 701639af41b1b0df77ae7ff0b9ec92fd58812fdc。
- 本轮冻结源码直接回读：bootstrap.py e2d04ef938c438e3a9f7cc3fb62a657cfd6f24a8；node.py dc48733cd3f333e8dd87a54b44c25225265cb0a3；pool.py 3977419428dd35781f2e7ff950044406332961ae；local_flow.py a0da124dd492ad2910cdaaba88f25500a2371d2f；validated_copy_leases.py af88627b210b18614f7db3022916ddf3ad8ecd57；state.py 722d96759edaeddd51686809b99d261b1abdeff9；isa.py add2f8b55027abd25866650de24d03b876fceba0。
- 实际改动仅本数学文件：R1明确founders/parent_map/gen与alloc_band/full_seen的Y归属；R2区分特判的_instr_loop包装链与_fetch_code方法链；R4补reg三态归纳不变量并区分源码is-None守卫；R3仅补固定tape观察期限及完整运行语义。
- 未运行机器、未反事实、未历史重放、未修改U1/L567，未更新CURRENT/HANDOFF。
- 适用范围：仅冻结G14-J BootstrapPool指定profile/MRO；不证明完整未来消费者闭包穷尽、不证明精确可达集合或当前U1结构不可达。外部对象篡改、其他MRO/Profile及未知消费者仍为UNKNOWN。
- 本轮后续角色：D第三轮窄域差异审计，绑定本轮最终提交与文件blob；D只追加原审计，之后由A最终限定验收。

