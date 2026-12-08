# U1未来状态闭包与可达性：D独立科学审计

- 角色：D独立科学审计；日期：2026-12-08
- 审计HEAD：34d38f1a6308c6b1abe5d72dc4ba4b7e3a9482c3
- 分支：engineering/e1-e2-u1-matrix-contract
- 受审B文件：mathematics/U1_FUTURE_STATE_CLOSURE_REACHABILITY.md
- B文件blob SHA：197ca75ff7177e1c0f0d06a246900dbedaab3fb3
- B声明输入提交：5743535b34e9a525f006b4e0a9d0e25a77592611
- C依赖图blob：36ae5346b5c500de7840a7e96f9444d9343003f4
- C源码复核blob：d608052032043c731db8a001bc42c33bbdf95bbf
- 冻结对象：G14-J BootstrapPool，historical-bootstrap-path-b，source pin 510d1520f
- 范围：只读数学、C报告及冻结源码；无新机器拍、无历史重放、无反事实、无物理修改。

## 1. 总裁决

**B的数学框架方向正确，多个一般充分定理成立；但尚未严格给出G14-J完整未来状态的可操作字段契约。定义3.4的行为商需修正，定义2.2的阶段顺序需精确化，定义5.1谓词需消除歧义。整体数学成果“方向接受、严格验收暂缓、最小修订后复审”。**

|用户问题|独立结论|
|---|---|
|1. B定义是否覆盖U1完整未来状态？|部分覆盖。抽象分组全面，但缺少逐字段实例化、运行API状态、元数据/输出契约、完整拍内阶段定义。|
|2. 定理是否严格成立？|3.3、4.2、6.1、6.3在其前提下成立；3.4需修订；5.2是条件路径命题而非独立因果识别定理；6.2、6.4为有效但偏强的条件充分式。|
|3. 出生后父写子、子代执行、同拍调度？|B已纳入父写子通道；源码确认整批门阶段先于ISA，ISA按UID逐节点执行，父先子后可同拍传播。B应精确写出批量门阶段。|
|4. 相对状态能否安全压缩绝对状态？|可以，但仅当对固定输入域及输出契约构成未来充分投影/转移同余。当前没有一个已证明安全的具体相对商。|
|5. 是否有结构不可达条件？|有条件性充分证书模板；没有从真实初态构造并证明非平凡不变集。|
|6. 数学条件与源码支持如何区分？|一般条件定理可证明；源码只支持静态结构事实。没有全域可达/不可达或自然发生的新事实。|

## 2. 独立读取的源码及身份

直接读取受审HEAD的README、CHARTER、AGENTS、CURRENT、HANDOFF、B数学文件、C依赖图与源码复核，以及冻结G14-J源码。关键blob：

|文件|Git blob SHA|
|---|---|
|asm_core/bootstrap.py|e2d04ef938c438e3a9f7cc3fb62a657cfd6f24a8|
|_bootstrap/node.py|dc48733cd3f333e8dd87a54b44c25225265cb0a3|
|_bootstrap/pool.py|3977419428dd35781f2e7ff950044406332961ae|
|_bootstrap/fairpool.py|24cbf49e91736e172f84674b564ba87dd7e52341|
|_bootstrap/mutation_revival.py|8671fbaabf7cd2091a0da42e23a73f6dcdc45559|
|_bootstrap/distributed_gate.py|28f9caf467dc5cc781cddef803ba6609c49e3e06|
|_bootstrap/arms.py|345f3a9567b9dcd182e2672bc207781c03cd82ef|
|_bootstrap/combined_trial.py|abf93054bef8e3d31334ab155f234b06cf3cca4b|
|_bootstrap/validated_copy_leases.py|af88627b210b18614f7db3022916ddf3ad8ecd57|
|_bootstrap/cyclic_construction.py|360cb6d367a1fd0acdb299e8a72c2146eb99d62a|
|_bootstrap/verify_transfer.py|3ec7dd8a3b1e8a1a2c1a232169d377eedf9a756a|
|_bootstrap/dataflow_leases.py|6eb00364a2a253f702a5cfb15791c5f28f34330e|
|_bootstrap/local_flow.py|a0da124dd492ad2910cdaaba88f25500a2371d2f|
|_bootstrap/completion_entry.py|f4200cbb11b841aa47d896d257a743f298722b81|
|_bootstrap/exploration_entry.py|9b55afd454af945c9df252fb93a23c9ea022c37|
|_bootstrap/isa.py|add2f8b55027abd25866650de24d03b876fceba0|
|_bootstrap/state.py|722d96759edaeddd51686809b99d261b1abdeff9|
|_bootstrap/law.py|e40f71a107e5f806671a332a9c101afcc499863c|
|_bootstrap/input_domain.py|f1e25d8575714d5eaf9da4e199d9763e36a8b5e3|

实际BootstrapPool MRO（不含object）：
BootstrapPool → DataflowLeasePool → LocalFlowPool → ExplorationEntryPool → CompletionEntryPool → CyclicConstructionPool → ValidatedCopyLeases → TraceCombined → CombinedPool → MutationRevivalPool → DistributedGatePool → GatedPool → FairPool → Pool。

本次审计范围限此冻结入口与MRO；不声称穷尽所有历史U1变体、Probe子类、动态猴补丁或外部运行时替换。未重新运行96文件SHA清单，也未运行机器。

## 3. 完整状态及阶段转移审计

### 3.1 定义2.1：抽象框架通过，完整字段契约需修订

B正确纳入Node槽位、92格None/trit差异、nodes/nextid/capacity/TTL/budget/tick、输入身份/游标、调度/RNG、MRO/profile、reg_source/copy_checks/checked/validated/leases及历史消费者游标。

但要称为可操作的完整运行状态，至少还须逐项分类：

- Pool运行协议字段：_next_tick、_ran、_stepping。它们未必是机器内生动力学，但决定step/run调用是否合法、检查点能否恢复。必须区分“物理未来tick”等价与“Python运行API可继续调用”等价。
- founders、parent_map：ALLOC时读取父代parent_map以派生后代祖先/深度元数据。当前不是ISA/门/状态律守卫，但若输出包含谱系，不能删除。
- events、provenance、trace、generic_writes等容器的内容、长度、游标和输出契约必须分开。B已识别generic_writes长度旁路及copy_checks未消费后缀；还须注意Pool._step的事件回填在当前MRO下被FairPool._step覆盖，并非本profile实际post阶段。
- 明确实例配置：capacity/budget/TTL、scheduler及seed/RNG、mode、arm、gate_isa、persistent、protection、release_on_full、completion_entry、exploration_entry、local_next、relative_flow、normalize_operands、boundary_flag、pair_only、soft_failures、wrap_missing、step_fn/input_law、tape身份和运行协议。
- 若允许拍内检查点，必须包括phase ID、预建执行队列、队列位置、已完成节点集合、门阶段完成标志及包装器暂存状态；若只允许完整tick边界检查点，应明确禁止拍内恢复。

events细节：Pool._step存在遍历events回填parent_map的代码，但Bootstrap入口实际走FairPool._step，覆盖Pool._step且不调用它。不能把该段代码误判为当前路径的未来消费者。parent_map仍在ALLOC派生谱系元数据时被读写。

**裁决：定义2.1作为抽象容器分类通过；作为G14-J完整未来状态/检查点规范，需修订。**

### 3.2 定义2.2：复合转移正确，但真实门/ISA顺序应更精确

源码实际顺序：

1. FairPool._step先调用_update_states(t)，按当前输入字符更新所有live节点mem[0:48]；halt/fault但仍live的节点也更新，pending child不更新。
2. TTL扫描并删除t-born>=ttl节点，发生在门和ISA之前。
3. MutationRevivalPool.instruction_order先取得FairPool的调度顺序。
4. 它遍历整份顺序，对所有live节点执行门路径及程序变化复活，构造runnable序列。当前_gate_node实际由DistributedGatePool覆盖，前面再经ExplorationEntry/CompletionEntry/ValidatedCopyLeases包装。
5. **全部节点门评估完成后**，才把runnable序列交给ISA扫描。不是每个节点门写后立即执行该节点ISA。
6. ISA按当前UID顺序逐节点执行；包装器在节点指令前后更新reg_source/copy_checks/trace；ValidatedCopyLeases在内层ISA扫描后消费checked之后的新copy_checks。
7. CyclicConstructionPool在内层tick结束后记录满填快照。

推荐复合：
F_tick = F_post_snapshot ∘ F_relation_consume ∘ F_ISA_scan ∘ F_gate_batch_and_revival ∘ F_TTL ∘ F_state_law。

Pool._step的parent_map事件回填不属于此Bootstrap/FairPool路径的实际post阶段。当前profile的DistributedGate按状态律更新后的48格SHA256确定性决定触发、地址和值；名义1/27不是独立随机输入。为证明不可能性可用任意门写过近似作保守上界，但存在性必须给出实际可达的确定路径。

**裁决：定理框架通过；定义2.2应补充整批门阶段、ISA逐UID扫描、关系消费与拍末观察的边界。**

## 4. 定义与定理逐项审查

|项目|结论|依据/边界|
|---|---|---|
|定义3.1消费者闭包|条件通过|读取者、阶段、后继影响、未来写入者方向正确；应按字段/切片/新增后缀/游标/容器长度逐项闭包，并包括输出消费者和MRO覆写。|
|定义3.2未来充分投影|通过|交换图与输出因子式定义正确；应用时需固定输入域、终止协议和指定输出。|
|定理3.3投影闭包充分性|通过|在声明域上满足P∘F=Fbar∘P、输出因子式及初始投影相同，逐步归纳成立。终止/删除必须由投影决定。|
|定义3.4行为等价|**需修正**|共同允许后缀的交集域不保证商状态保留完整输入契约；须固定共同全局输入语言，或要求允许输入语言及拒绝/终止行为相同。|
|定义4.1历史外置|条件通过|完整转移、输出、长度/身份/hook/veto/异常/时序均不受H影响时可外置；按消费者性质分类而非按容器名。|
|定理4.2历史外置|通过|F(D,H)=(f(D),h')且O=o(D)时，P(D,H)=D满足投影交换与输出因子，证明正确。|
|反例4.3 generic_writes|限域通过|当前GatedPool._veto_gate恒False；长度作为ordinal传入但不影响本MRO决策。Probe覆写hook须重审。|
|反例4.4 copy_checks/checked|通过|ValidatedCopyLeases消费copy_checks[checked:]并推进checked；未消费后缀及游标不能删。|
|定义5.1父代子写谓词|**需修正**|p.ptr=j<92符号有歧义，p.reg=v≠None混淆等式与非空；需明确有效解码、0≤ptr<92、reg∈{0,1,2}、child目标存在及当前门阶段后的状态。|
|定理5.2出生后写入影响|条件通过|若可达状态中成功写入、后续真实消费者读取差异并改变指定新输出，则路径贡献成立；但把输出变化写进前提，故不是可达性定理或独立反事实因果识别。|
|推论5.3保护失活|通过|active_key失效不关闭Pool WRITE(child)；SEAL不清父child引用。|
|调度推论5.4|条件通过|父UID小于子UID、子仍在本拍队列且未被删除/跳过时，父ISA可先写、子ISA后执行。门阶段已整体完成，不可与父ISA写入交错。|
|定义5.5父子闭包|通过（必要依赖清单）|应再列队列快照、节点删除时点、输出契约及所有其他写者。|
|定理6.1正向不变集无出生|数学通过，未实例化|若K含初态、对完整转移及所有输入正向封闭、且排除所有出生路径，则归纳正确；没有构造K。条件3接近直接排除结论，不能当作当前机器证书。|
|定理6.2固定事务不出生|条件通过|充分条件成立，但“所有路径不能填孔”近乎待证结论；需具体不变量/写者闭包。|
|定理6.3资源饱和|通过|容量始终饱和且不存在TTL/HALT等任何删除路径时普通ALLOC不可达；不排除已有pending child出生。|
|定理6.4程序控制封闭|条件通过|若控制位置、门写、复活和所有写者均保持不进入生产端口，则无新生产；需全阶段不变性证明。|
|第8节反例|大体通过|矩阵、资源、关系、输入、调度反例有效；同拍反例须按“批量门后逐UID ISA”重述。|

### 4.1 定义3.4最小反例

令Σ={a,b}。状态x允许后续a或b，状态x'只允许a；两状态在共同后缀{a}上的新输出相同，但x在b上产生新输出。按交集域定义可能判x≡x'，但完整输入契约不同。前缀封闭性本身不能修复。

建议：指定固定全局环境语言W（例如固定输入tape后缀，或所有合法Unicode单标量序列），并将输入拒绝/终止行为纳入输出。要求对W所有后缀新输出及终止行为一致，再定义行为等价。如此才可构造保留完整环境契约的商，并证明右不变性。

### 4.2 定义5.1精确化建议

在父ISA槽开始前、批量门阶段和复活处理已完成后，令d=decode(_fetch_code(p,p.pc))，其中_fetch_code绑定当前MRO与normalize_operands。对当前Pool基础WRITE(child)分支，成功条件应明确为：
p∈nodes；p.live且非halt/fault；0≤p.pc<11；0≤p.ptr<92；p.reg∈{0,1,2}；p.child∈nodes；d.op=2且d.arg=0。
随后c=nodes[p.child]，执行c.mem[p.ptr]←p.reg。当前实现不要求c.live=False，也不要求c.parent=p。若研究“谱系子代”而非任意child引用，另加c.parent=p作为身份条件，不要误写成Pool WRITE(child)执行守卫。

## 5. 出生后父写子、子代执行与同拍调度：源码FACT

- Pool的WRITE(child)检查ptr、reg、arg及u.child是否仍在nodes，然后写target.mem[ptr]；不检查target.live。
- SEAL只检查child存在且92格均非None，设置live=True、born=t、追加BIRTH；不清父child引用。
- ValidatedCopyLeases.active_key要求child存在且not child.live；release_on_full满填时失活，只关闭该配对直接门写保护。
- FairPool先构造节点执行顺序；UID调度排序，ALLOC用单调nextid，通常父UID小于子UID。
- MutationRevival先完成整批live节点门评估并构造runnable队列，再执行ISA。
- ISA扫描中，若父节点仍在队列并先于子节点执行成功WRITE(child)，且子节点仍在队列且未被删除/跳过，则子节点可在同拍后续ISA读取或取指父写后的内存；内容带写入还可进入下一tick子代状态律。

这证明源码允许出生后父写子及同拍传播，**不证明自然轨迹实际发生**，也不证明该通道已参与UID43后继生产。

## 6. 相对状态压缩裁决

B原则正确：相对编码ρ仅在保留全部未来有效关系、满足转移同余且保持指定新输出时才可安全压缩。当前未证明任何具体相对状态商。至少逐项处理：
- UID排序、父child引用、nextid分配顺序；若Y含UID/出生身份，不可任意重命名。
- born与tick差、TTL剩余、pending/live生命周期。
- tick、输入tape身份及剩余后缀、input_law/step_fn、预算。
- scheduler/RNG（UID调度下RNG在此profile不参与物理转移，其他调度不同）。
- parent是persistent复用守卫输入；gen虽非当前控制分支，却影响u.gen+1及BIRTH/谱系输出，只有Y忽略代次时才可外置。
- reg_source、copy_checks未消费后缀、checked、validated、leases。
- 父child引用及出生后WRITE(child)路径。
- 若目标含检查点恢复，还须保留运行API状态。

**结论：相对状态可以安全压缩绝对状态，但绝非自动成立；必须逐投影证明交换图。当前没有已验收的G14-J完整机器相对商。**

## 7. 结构不可达条件的真实地位

存在严格充分条件：若能给出K包含真实初态、对所有允许输入及完整真实阶段转移正向封闭，并证明K中无pending可达满填/SEAL路径、无其他分配和写者路径，则无未来BIRTH。也可给出固定事务的PC/ptr/reg/child/写者不变量，证明其永远无法填孔。

但当前没有：
- 明确真实初态X0及固定运行/输入协议下的K或不变量φ；
- 对状态律、TTL、批量门/复活、逐UID ISA、copy_checks消费和拍末处理的归纳保持证明；
- 对全部父写子、门写、其他写者和已有pending事务的闭包证明。

因此，定理6.1/6.2/6.4是条件充分证书模板，不是当前U1真实初态的结构不可达证明。定理6.3只证明无新ALLOC，不证明无BIRTH。

## 8. FACT / PROOF / CONDITIONAL / OPEN

### FACT（冻结G14-J源码静态事实）
- Node有uid,parent,gen,mem,born,live,pc,ptr,reg,child,halt,fault。
- 状态律更新所有live节点48格，pending不更新；之后TTL删除。
- 批量门评估先于ISA；当前DistributedGate按更新后48格SHA256决定门写。
- ISA按UID队列逐节点执行；父UID较小时可先于子UID。
- WRITE(child)不检查child.live；SEAL不清父child指针。
- active_key满填/出生后失效不等于父写子失效。
- persistent复用、关系消费、输入律及配置依赖当前实际MRO。

### PROOF（数学一般定理）
- 定理3.3投影交换+输出因子推出未来指定输出一致。
- 定理4.2无未来消费者且转移/输出因子化时历史可外置。
- 定理6.1正向不变集且排除全部出生路径时无未来BIRTH。
- 定理6.3容量永久饱和且无删除时无新ALLOC。

### CONDITIONAL（条件正确、前提未在机器全域实例化）
- 定理5.2出生后父写子对指定输出的未来贡献。
- 定理6.2固定事务不出生；定理6.4程序控制封闭。
- 所有相对状态商与历史外置应用。
- 定理3.3/4.2在G14-J完整状态上的应用。

### OPEN（本轮未建立）
- G14-J完整未来状态逐字段及阶段读写集机器可检验规范。
- 真实初态精确可达集合或非平凡正向不变集。
- 全局结构不可达、无生产或所有未来输入下停止生产。
- 自然历史中出生后父写子及其后继功能/生产效应。
- 所有U1变体、Probe子类、外部运行时替换的闭包。
- 已验证可用于G14-J完整机器的具体相对状态压缩映射。

## 9. 最小修订要求与最终裁决

建议B最小修订，不推倒重来：
1. 定义2.1增加G14-J逐字段实例表，区分动力学状态、运行API状态、输出元数据、观察记录；明确只在完整tick边界定义，或定义可恢复的拍内状态。
2. 定义2.2改为批量门/复活→ISA逐UID→关系消费→拍末快照；说明Pool._step事件回填被FairPool._step覆盖。
3. 定义3.4固定全局输入语言，并纳入拒绝/终止行为，再证明右不变性。
4. 定义5.1消除符号歧义，区分执行守卫与谱系身份条件。
5. 明确6.1/6.2/6.4是充分条件模板；无具体K/不变量时不得称当前U1结构不可达。
6. 不在修订前把绝对状态压缩为相对状态并宣称等价。

不建议新增机器运行、重放或反事实。B修订后由D只审修订差异；再由A决定是否让C构造阶段读写集契约。

最终：B数学成果方向接受、严格验收暂缓；源码支持关键结构路径但完整动态状态闭包仍OPEN；相对状态压缩理论可行但当前无安全商；结构不可达条件存在但真实U1初态尚无证书。科学坐标保持第8阶局部生产因果证据，第9阶持续递归机制积累未通过，第10阶开放进化未证。U1 G14-J冻结，L567独立归档。未更新CURRENT/HANDOFF，交A最终裁决。


---

# D对B修订差异的独立复审（2026-12-08）

- D角色：独立科学审计，仅审B的R1–R6修订差异
- 分支最新审计起点HEAD：\`14503f5caedb89a8efce50333194b3ed31171bae\`
- A指定B受审提交：\`05f14fef5821496cbc7d1c4a9847dbd69aa132e6\`
- B文件blob（在最新HEAD回读仍相同）：\`0d482aa1d6994a7bbff4bb3f87faefdb2e4fefe9\`
- 原D审计blob（追加前）：\`fca6fbaf08637bcfa32194a013160ecf418b88a9\`
- A裁决：\`decisions/U1_FUTURE_STATE_CLOSURE.md\`
- 当前交接：\`artifacts/U1_FUTURE_STATE_CLOSURE/HANDOFF.md\`
- 冻结源码：G14-J BootstrapPool / historical-bootstrap-path-b / source pin \`510d1520f\`
- 本轮未运行机器、未重放、未反事实、未修改U1/L567。

## 1. 总裁决

**B的R1、R5、R6主体通过；R2阶段顺序有一处源码级错误；R3右不变性证明不成立；R4主体方向正确，但应补充可达状态不变量及取指副作用。整体不建议A现在最终验收。要求B作第二次最小修订，之后D仅审修订差异。**

| 修订 | D裁决 | 关键结论 |
|---|---|---|
| R1 完整状态字段 | 条件通过 | 主要动力学、输入、配置、关系及API边界已覆盖；活动的观察状态仍有漏项，不能称字段穷尽 |
| R2 tick阶段 | 需修正 | 门批次与ISA顺序正确；copy_checks消费不是全体ISA扫描后才发生，而是按节点嵌套调用逐UID消费 |
| R3 固定输入语言行为等价 | **不通过，需数学修正** | 前缀封闭W不保证后继残余语言等于W；B仍把残余语言误当作原W |
| R4 父代WRITE(child)谓词 | 条件通过 | 有效取指/归一方向正确；ptr非负是可达不变量而非WRITE源码显式守卫，_fetch_code本身有lease副作用 |
| R5 不可达证书地位 | 通过 | 明确要求X0、具体K/φ及全阶段归纳，未把条件模板冒充当前机器证明 |
| R6 证据分级 | 通过（限域） | UID42→43构造期间四格READ→同址成功子写链有派生恢复账本支持；UID43出生后表达、下一生产及原NL53身份仍未证 |

## 2. R1：状态字段契约

B已正确补入：
- 完整tick边界与拍内检查点的排除条件；
- 节点92格、PC/ptr/reg/child/live/halt/fault/born及父子/代次；
- nextid、容量、TTL、预算、输入带完整身份与游标、step_fn/input_law；
- scheduler/RNG、profile/MRO/配置身份；
- reg_source、copy_checks/checked、validated、leases；
- parent_map、founders、gen的谱系输出边界；
- _next_tick、_ran、_stepping的Python运行API协议边界；
- 容器内容、长度、游标、hook和输出契约不能按名字直接外置。

源码核对支持这些分类方向。特别是：
- parent_map在Pool ALLOC分支读取父代元数据并生成后代祖先/深度记录；它不是当前ISA守卫，但属于谱系输出依赖。
- gen被读取以生成子代gen+1并进入BIRTH事件；若输出含代次身份，不可删除。
- _next_tick/_ran/_stepping决定step/run的API可继续调用条件；只研究物理tick未来时可在明确重建协议下排除。
- generic_writes长度作为ordinal传给_veto_gate；冻结默认hook恒False时不改变该profile的门决定，但Probe覆写不得继承这一结论。

**残留缺口：**当前CyclicConstructionPool/FairPool实际实例还包含\`alloc_band\`、\`full_seen\`、\`full_snapshots\`；前者在SEAL时参与生成seal_band观察，后两者控制是否追加满填快照。它们不属于ISA动力学守卫，但若指定输出Y包括seal/full snapshot账本，就属于观察输出充分状态。B的R1列了seal_band等记录，却未逐项列出这三个活动字段。此外\`reused\`、\`blocks\`、\`generic_triggers/changed/program_changes\`、\`revivals\`、\`entries\`、\`flow_events\`、\`soft_events\`等也应在“完整输出账本”契约中逐项标注，或明确声明不属于Y。当前写“等记录”可作为概括，但不足以支持“逐字段穷尽”这一强表述。

**裁决：R1条件通过。**可接受为当前机器未来动力学的主要状态分类；若要作为完整checkpoint/全部输出账本规范，须补活动观察字段清单并声明Y范围。不得把未列字段默认为纯历史。

## 3. R2：源码阶段复核及发现的嵌套消费时序

B关于状态律→TTL→整批门/复活及runnable队列→ISA逐UID→拍末快照的主干顺序正确。实际源码：
- \`FairPool._step\`：状态律、TTL、随后调用instruction_order并进入ISA；
- \`MutationRevivalPool.instruction_order\`：先取得FairPool顺序，对整份节点顺序完成门写/复活及runnable筛选；所以全部门评估在ISA开始前；
- \`CyclicConstructionPool._step\`：super()._step返回后再记录full_snapshots；
- ISA执行时父UID小于子UID，且两者仍在runnable队列时，父可先写、子后执行。

但B R2第5项“内层ISA扫描结束后，ValidatedCopyLeases消费checked之后新增的copy_checks”**与当前实际MRO不符**。源码调用链的关键嵌套是：

\`\`\`text
CyclicConstructionPool._instr_loop(t, order)
  for uid in order:
    super()._instr_loop(t, [uid])
      -> ValidatedCopyLeases._instr_loop(t, [uid])
           super()._instr_loop(...)
             -> TraceCombined._instr_loop
               -> CombinedPool._instr_loop(t, [uid])
                  -> 底层ISA/TraceCombined.observe
           for e in copy_checks[checked:]: 更新validated
           checked = len(copy_checks)
\`\`\`

也就是说，CyclicConstructionPool逐UID调用父类；ValidatedCopyLeases的消费循环在每个单UID嵌套调用返回后执行，不是等所有UID的ISA扫描完成才统一消费。DataflowLeasePool和LocalFlowPool也采用逐UID委派；不能把某个内层包装器看到的order参数误当作完整全局队列。

在正常完整tick且无异常的当前profile下，validated最终集合通常仍是本拍全部合格检查的并集，checked最终追到copy_checks长度；由于整批门阶段已经结束，新增validated不会反向影响本拍门阶段。但这不使源码阶段顺序描述变正确：逐UID消费与整轮消费的中间状态、异常截断语义及拍内观察不同，完整转移分解必须忠实反映实际嵌套。

**建议替代表述：**“ISA按runnable顺序逐UID扫描；每个UID的ValidatedCopyLeases包装在其下层单UID指令/Trace处理返回后，立即消费当时新增的copy_checks并推进checked；整个扫描结束后，CyclicConstructionPool再执行满填快照。”如果未来证明完整tick边界下可把这些逐UID消费合并为同一抽象后置步骤，必须另给交换/合并证明，不能直接写成源码事实。

**裁决：R2需修正。**门/ISA/快照主序列通过，关系消费的阶段位置不通过。

## 4. R3：固定W右不变性证明的最小反例

B的定义为：
\[
X\sim_W X' \iff \forall w\in W,\ Obs(X,w)=Obs(X',w)
\]
并声称W前缀封闭即可推出消费首字母a后，后继状态仍按同一个W等价。

这个推理不成立。前缀封闭只保证：若\(av\in W\)，则\(a\)及其更短前缀属于W；它不保证对任意\(v\in W\)，都有\(av\in W\)。后继状态可用的输入语言是左残余：
\[
W_a=\{v\mid av\in W\},
\]
而不是一般意义上的W。

### 最小确定性Mealy反例

取字母表\(\Sigma=\{a,b\}\)，前缀封闭语言：
\[
W=\{\epsilon,a,b,ab\}.
\]
构造两个确定性状态x、x'：输入a时分别转入y、y'，并产生相同输出；输入b时二者输出/后继也相同。令y与y'只在输入a时输出不同，而在输入b时输出相同。则：
- 从x与x'出发，W中\(\epsilon,a,b,ab\)的所有观察均相同，所以\(x\sim_W x'\)；
- 但\(y\not\sim_W y'\)，因为a∈W且y/y'在a上不同；
- 这个区分在原状态需要输入aa才能观察，而aa∉W；
- 消费首个a后的真实残余语言是\(W_a=\{\epsilon,b\}\)，其中不含a，故两后继在\(W_a\)上仍等价。

这直接反驳“前缀封闭W下，同一\(\sim_W\)自动右不变”。B文中“v仍属于固定W的相应后缀域”实际已经换成了残余语言，却仍把后继关系写作同一个\(\sim_W\)，存在语言索引偷换。

### 精确修正A：残余语言索引等价族（推荐）

对每个语言L定义：
\[
X\sim_L X' \iff \forall w\in L,\ Obs(X,w)=Obs(X',w).
\]
消费首字母a后定义左残余：
\[
a^{-1}L=L_a=\{v\mid av\in L\}.
\]
若两臂在a上均有定义且首步输出/拒绝结果相同，则：
\[
X\sim_L X'
\Longrightarrow
F_a(X)\sim_{L_a}F_a(X').
\]
证明：任取\(v\in L_a\)，按定义\(av\in L\)；由初态L等价，输入\(av\)的首步输出相同，且后续v的观察相同，故两个后继在\(L_a\)上等价。拒绝/终止须作为Obs的一部分；若某臂不能消费a，拒绝类别本身即区分。

这样得到的是**按环境残余语言索引的等价族**，不是一个不带环境位置的固定商。对固定输入tape，L应是当前位置之后的全部允许后缀；每消费一个字符就更新为其残余语言。对所有Unicode串的全输入域\(\Sigma^*\)，每个a都有\(a^{-1}\Sigma^*=\Sigma^*\)，此时才退化为单一\(\sim_{\Sigma^*}\)右不变等价。

### 精确修正B：强制shift-closure（较强前提）

若坚持使用同一个\(\sim_W\)，至少要对每个可消费字母a要求：
\[
W\subseteq a^{-1}W
\quad\text{等价于}\quad
aW\subseteq W.
\]
如此对任意v∈W，av仍属于W，初态W等价才足以推出后继在W上的观察一致。若要求残余语言恰好不变，则要求\(a^{-1}W=W\)。普通前缀闭语言、有限tape前缀集均不自动满足此条件。

**裁决：R3不通过，是当前B修订中唯一明确的核心数学错误。**推荐采用修正A；不得保留“前缀封闭足以使同一个W等价右不变”的结论。无限后缀另需固定无限运行观察语义；对所有有限前缀观察一致不自动涵盖非安全/非连续的无限性质，必须说明目标性质是否由有限前缀决定。

## 5. R4：父代WRITE(child)谓词复核

B已正确把谓词切点放在批量门/复活之后、父ISA槽之前；使用当前MRO实际\`_fetch_code\`与LocalFlow操作数归一，区分WRITE(child)执行守卫和谱系身份条件。这一结构正确。

需补两点：
1. Pool WRITE源码显式检查\`u.ptr >= N\`，没有显式检查\`u.ptr >= 0\`。G14-J正常可达机器从ptr=0开始，NEXT在当前LocalFlow配置下只作模92、置0或相应非负更新，故ptr≥0可作为可达状态不变量；但它不是WRITE分支的独立源码守卫。B的\(0≤ptr<92\)须标注为“在可达状态不变量下的成功条件”，或给出ptr非负不变量证明。若讨论任意外部注入状态，Python负索引会使ptr=-1访问最后一格，当前谓词并非源码原始守卫。
2. \`_fetch_code\`不是纯查询：ValidatedCopyLeases._fetch_code可按active_key扩张leases；TraceCombined.observe在实际ISA前也会取指，底层Pool执行时又取指，当前路径的重复lease扩张是集合并集幂等。形式化谓词应把d视为“实际ISA槽所取到的有效指令字”，并把取指产生的lease副作用纳入该阶段转移，不应把额外调用_fetch_code当作无副作用的数学测试。

其他条件：PC合法、节点live且非halt/fault、reg非None且在trit域、child引用存在、归一后op=WRITE/arg=child，均与当前可达域执行路径相符。目标在实际WRITE分支查找时仍存在是必要条件；B已在后文补上。实现不检查child.live或child.parent=p，B区分正确。

**裁决：R4条件通过。**补足ptr不变量和fetch副作用后可验收。

## 6. R5/R6复核

### R5：通过

B明确把6.1/6.2/6.4定位为条件充分证书模板，要求真实完整tick初态X0、具体可检验K/φ、对R2全部阶段的归纳保持，以及排除新ALLOC、已有pending填孔、父代/其他写者和SEAL等所有生产路径。没有把条件定理冒充当前U1不可达结论。保留“真实初态尚无非平凡不变集证书”的边界正确。

### R6：通过（严格限域）

B将下列三件事分开：
- 冻结源码允许出生后父代WRITE(child)：静态FACT；
- UID42→43在构造期间的四格程序位实际READ→同址成功子写：恢复派生账本的实验支持；
- UID43出生后表达、参与下一生产、旧新共同生产：OPEN。

C的跨周期角色报告列出四格63/62/61/60的父代READ→同址成功子写记录；D此前审计解析4273条派生边，未发现UID43出生后连续逐拍账本或UID43→44事务记录。原NL53独立SEAL指纹\`nl53_uid42_continuation_seals.csv\`仍缺，恢复轨迹不能自证原历史身份。因此B R6没有把源码允许边说成自然发生，也没有把构造期间P→Q程序材料传递说成Q出生后功能表达。

## 7. 管理锚点差异与最终建议

本轮最新分支HEAD为\`14503f5caedb89a8efce50333194b3ed31171bae\`，由三个A管理提交在B修订提交\`05f14fef...\`之后推进；B数学文件blob仍为\`0d482aa...\`，内容未变化。HANDOFF头部仍写“当前HEAD=05f14fef...”，与分支实际HEAD不一致；CURRENT已记录后续管理提交。此为交接元数据陈旧，不改变A明确指定的B文件受审锚点，但A应在下一次更新HANDOFF时修正，避免下一角色误判最新现场。

**D最终裁决：不建议A现在最终验收B数学修订。**要求B只做以下最小二次修订：
1. R3改用残余语言索引等价族\( \sim_L \to \sim_{a^{-1}L}\)，或明确增加足以保证\(aW\subseteq W\)的强shift-closure前提；删除“前缀封闭本身足够”的说法。
2. R2把ValidatedCopyLeases消费位置改为逐UID嵌套调用后消费；如希望抽象合并到tick末，须另证明合并不改变指定完整tick输出。
3. R4标注ptr≥0来自G14-J可达状态不变量，并说明实际_fetch_code的lease副作用。
4. R1将alloc_band/full_seen/full_snapshots及其他活动观察字段纳入明确的Y/审计输出分类，或收窄“完整字段契约”声称。

不批准机器运行、反事实、历史重放、C新任务或冻结物理修改。B修订后由D仅审上述差异，A再作最终验收。科学坐标不变：第8阶局部生产因果证据保持；第9阶持续递归机制积累未通过；第10阶开放进化未证。U1 G14-J继续冻结，L567独立冻结归档。


---

# D对B第二轮最小修订的独立差异审计（2026-12-08）

- 审计角色：D；仅审A批准的B第二轮R1–R4差异及R5/R6边界
- 实际分支开工HEAD：\`0b98b62b5bc2addb074b4316e835c5a31547a39b\`
- B实际输入HEAD：\`4b9a26ec287d3ec24816a2356b984f610c73606a\`
- B首提交：\`0aee061fd63c9d88eeb114adf46d496c5ebbb9ae\`
- B最终受审提交：\`9d7cace844090cdd63ce19aa075ffb8acaad16fb\`
- B文件blob：\`6ae185d852938ff284b297345036db01097babac\`
- B输入旧文件blob：\`0d482aa1d6994a7bbff4bb3f87faefdb2e4fefe9\`
- 本轮A裁决/任务：\`decisions/U1_FUTURE_STATE_CLOSURE.md\`；交接：\`artifacts/U1_FUTURE_STATE_CLOSURE/HANDOFF.md\`
- 冻结对象：G14-J BootstrapPool / historical-bootstrap-path-b / source pin \`510d1520f\`
- 本轮仅静态数学与源码复核；未运行机器、未重放、未反事实、未修改U1/L567。

## 1. 总裁决

**B第二轮修订已实质修复R3数学核心、R2逐UID消费时序和R4指针/取指问题；但尚不建议A最终验收。R1的Y_G14J字段契约仍未逐项明确founders、parent_map、gen的归属；R2对LocalFlow特判的描述仍把“绕过指令循环包装器”误写成“绕过ValidatedCopyLeases”，忽略特判取指仍会扩张leases；R4尚未明证reg三态可达不变量。**这三处均可最小补充，不需要推倒数学框架或启动新实验。

| 项目 | D裁决 | 依据 |
|---|---|---|
| R1 状态/输出契约 | **NEEDS_CORRECTION（小修）** | 活动账本字段基本列全，但founders/parent_map/gen未明确落入已定义Y_G14J；alloc_band/full_seen的输出控制状态分类仍可更精确 |
| R2 嵌套阶段 | **NEEDS_CORRECTION（小修）** | checked逐UID消费与拍末快照正确；LocalFlow特判绕过的是下层\`_instr_loop\`包装链，不是取指方法链 |
| R3 残余语言等价 | **PASS（带语义限定）** | 左残余定理证明正确；旧错误推理已被明确废止；有限固定tape的“所有允许前缀”需明确是观察期限集合，不是任意可选输入 |
| R4 父代WRITE(child) | **CONDITIONAL** | ptr≥0归纳不变量及实际槽取指副作用说明正确；reg∈{0,1,2}尚缺同等不变量证明 |
| R5 不可达证书 | **PASS** | 仍是未实例化条件充分证书模板 |
| R6 历史证据边界 | **PASS（限域）** | 构造期P→Q材料传递与Q出生后功能/下一生产严格区分，原NL53身份仍OPEN |

## 2. 受审身份与源码回读

本轮直接读取最新HEAD的README、CHARTER、AGENTS、CURRENT、HANDOFF、A裁决、B数学文件及冻结源码。B最终受审提交仅对数学文件作第二轮修改；管理HEAD在其后由A更新CURRENT/HANDOFF并指定D审计。

冻结源码关键blob（与B所声明source pin一致）：

| 文件 | Blob SHA |
|---|---|
| \`bootstrap.py\` | \`e2d04ef938c438e3a9f7cc3fb62a657cfd6f24a8\` |
| \`node.py\` | \`dc48733cd3f333e8dd87a54b44c25225265cb0a3\` |
| \`pool.py\` | \`3977419428dd35781f2e7ff950044406332961ae\` |
| \`fairpool.py\` | \`24cbf49e91736e172f84674b564ba87dd7e52341\` |
| \`mutation_revival.py\` | \`8671fbaabf7cd2091a0da42e23a73f6dcdc45559\` |
| \`distributed_gate.py\` | \`28f9caf467dc5cc781cddef803ba6609c49e3e06\` |
| \`arms.py\` | \`345f3a9567b9dcd182e2672bc207781c03cd82ef\` |
| \`combined_trial.py\` | \`abf93054bef8e3d31334ab155f234b06cf3cca4b\` |
| \`validated_copy_leases.py\` | \`af88627b210b18614f7db3022916ddf3ad8ecd57\` |
| \`cyclic_construction.py\` | \`360cb6d367a1fd0acdb299e8a72c2146eb99d62a\` |
| \`verify_transfer.py\` | \`3ec7dd8a3b1e8a1a2c1a232169d377eedf9a756a\` |
| \`dataflow_leases.py\` | \`6eb00364a2a253f702a5cfb15791c5f28f34330e\` |
| \`local_flow.py\` | \`a0da124dd492ad2910cdaaba88f25500a2371d2f\` |
| \`isa.py\` | \`add2f8b55027abd25866650de24d03b876fceba0\` |

实际MRO仍为：BootstrapPool → DataflowLeasePool → LocalFlowPool → ExplorationEntryPool → CompletionEntryPool → CyclicConstructionPool → ValidatedCopyLeases → TraceCombined → CombinedPool → MutationRevivalPool → DistributedGatePool → GatedPool → FairPool → Pool。结论只限该冻结入口/MRO，不推广到其他Probe、子类、猴补丁或U1变体。

## 3. R1：字段表基本完成，但Y_G14J尚有三个明确归属缺口

B新增X_dyn、X_api、Y_G14J三层区分，列出了alloc_band、full_seen、full_snapshots、reused、blocks、generic_writes及其计数、revivals、entries/exploration_entries、wraps、soft_events、flow_events、pair_checked、checked、reg_source、copy_checks、validated和leases。此为实质改善。

源码核对：
- \`Pool._instr_loop\`的ALLOC从\`parent_map[uid]\`读取祖先/深度并写入新child映射；SEAL读取\`alloc_band[child]\`生成\`seal_band\`。
- \`CyclicConstructionPool._step\`在完整tick后读取\`full_seen\`，决定是否追加\`full_snapshots\`；因此full_seen虽不改变ISA物理转移，却是指定快照输出Y的动态控制状态。
- \`CombinedPool\`的persistent reuse分支依据父子关系及当前ALLOC指令决定跳过真实ALLOC；\`reused\`计数本身不是守卫，但reuse行为会改变控制流。
- \`DistributedGatePool._gate_node\`将\`len(generic_writes)\`传入\`_veto_gate\`；冻结GatedPool默认实现返回False，当前调用不因ordinal改变门结果，但Probe覆写必须重新审查。
- \`Node.gen\`在ALLOC时用于生成child.gen+1，并进入BIRTH事件；不是可以仅按“谱系标签”删除的字段。

**尚未满足A明确要求的点：**
1. B写“founders、parent_map和gen依指定Y分类”，但没有在Y_G14J定义/表格中明确三者是否纳入。parent_map是未来ALLOC的实际读取状态；若Y包括谱系输出，应纳入Y_G14J的父系/祖先映射，或明确用完整events/provenance作等价替代并证明。gen必须纳入节点/生产身份输出，因为ALLOC读取gen并生成后代代次，BIRTH也输出gen。
2. founders在当前BootstrapPool固定单创始者profile下不参与后续转移读取；应明确作为初始运行/来源元数据纳入Y_G14J，或说明其由profile与初始状态唯一确定而不单独保存。不能继续只写“依指定Y分类”。
3. alloc_band和full_seen已列入表，但其角色应明确标为“Y_G14J的未来输出控制状态”：alloc_band内容在SEAL时被读取并改变seal_band比较结果；full_seen决定是否生成满填快照。不能因其“不直接改变ISA物理状态”而将其排除在未来充分状态之外。

**裁决：R1 NEEDS_CORRECTION（小修）。**不要求再扩大静态属性扫描；只需在既有Y契约中逐项明确founders、parent_map、gen及alloc_band/full_seen的分类，并保证投影状态包含所有影响已承诺Y的未来输出控制量。

## 4. R2：逐UID关系消费已纠正，但LocalFlow取指路径仍描述不准

B对正常委派路径的描述正确：
- FairPool._step先更新状态，再TTL删除；
- MutationRevivalPool.instruction_order在ISA前完成整批门写/复活及runnable队列；
- DataflowLeasePool逐UID调用LocalFlowPool._instr_loop(t,[uid])；
- 非特判UID继续进入CyclicConstructionPool，再进入ValidatedCopyLeases与TraceCombined；
- TraceCombined.observe在下层指令返回后追加trace/copy_checks；
- ValidatedCopyLeases随该UID的下层Trace/ISA返回立即消费\`copy_checks[checked:]\`并推进checked；
- DataflowLeasePool仅在pair_only=True时推进pair_checked；当前BootstrapPool固定pair_only=False，故该游标惰性；
- 完整扫描返回后，CyclicConstructionPool._step再用full_seen追加满填快照。

**发现一处残余源码表述错误。**B写道LocalFlow的NEXT/relative branch/jump特判“不继续委派到CyclicConstructionPool/ValidatedCopyLeases/TraceCombined”。如果限定为\`_instr_loop\`包装链，这句话成立；但这些特判在分流前执行：
\`self._fetch_code(n,n.pc)\`。
当前pair_only=False时，方法分派为：
\`DataflowLeasePool._fetch_code\` → \`LocalFlowPool._fetch_code\` → MRO继承到 \`ValidatedCopyLeases._fetch_code\` → 读取真实四格。
而ValidatedCopyLeases._fetch_code在protection=True且active_key有效时，会把当前PC四格加入leases。故特判路径：
- **绕过**CyclicConstructionPool/ValidatedCopyLeases/TraceCombined的\`_instr_loop\`包装与TraceCombined.observe/copy_checks生成；
- **没有绕过**ValidatedCopyLeases的\`_fetch_code\`，仍可能扩张leases；
- 不经过CyclicConstructionPool._instr_loop，因此不会执行该层的wrap_missing边界后处理；
- 返回DataflowLeasePool后仍执行其pair_only/soft_failures外层后处理（当前pair_only=False）。

这与R4所述“取指有副作用”并不矛盾，但R2必须把“指令循环包装链”和“取指方法链”分开表述，否则会误以为LocalFlow特判没有ValidatedCopyLeases影响。

**裁决：R2 NEEDS_CORRECTION（小修）。**逐UIDchecked消费及拍末快照顺序通过；仅需将LocalFlow特判改述为“绕过下层\`_instr_loop\`及TraceCombined.observe，但其_fetch_code仍经ValidatedCopyLeases._fetch_code，可能扩张leases”。

## 5. R3：残余语言索引定理通过

B定义：
\[
X\approx_L X' \iff \forall w\in L,\ Obs_Y(X,w)=Obs_Y(X',w)
\]
并令：
\[
a^{-1}L=\{v:av\in L\}.
\]
在两臂对a均有定义、首步输出相同，且确定性观察满足前缀分解
\[
Obs_Y(X,av)=o_a(X)\mathbin{\|}Obs_Y(F_a(X),v)
\]
的前提下，由初态L等价，对任意v∈a⁻¹L有av∈L；消去相同首步输出即可得到后继在a⁻¹L上的观察相同。证明正确。拒绝显式化、空残余语言、Σ*左残余恒等及无限轨迹liveness限制均已补入。

B也明确写明该修订替代旧“前缀封闭W足以使同一W等价右不变”推理，旧推理不再作为结论；故未发现未标记的规范性冲突。旧定义仍留在历史正文，但有后续规范性替代说明，属于保留审计轨迹而非双重现行定义。

**有限固定tape语义限定：**B将当前位置语言定义为“剩余tape的所有允许前缀”。这可正确表示固定tape下所有有限观察期限/前缀窗口；但不能不加说明地说成机器可任意选择的未来输入语言，因为BootstrapPool的tape字符是确定的，budget决定实际消费长度。建议明确L_i是“允许观察期限对应的tape前缀集合”，若比较实际完整运行则固定剩余后缀及终止/budget语义一并纳入观察。该澄清不影响残余语言定理本身。

**裁决：R3 PASS（带上述语义限定）。**本轮数学核心错误已修复。

## 6. R4：ptr不变量成立；reg三态不变量需补证明

### 6.1 ptr≥0：源码归纳成立

Node初始化ptr=0。冻结BootstrapPool当前MRO中：
- LocalFlowPool以local_next=True直接处理所有有效NEXT；
- arg=0时\`(ptr+1)%92\`；
- arg=2时非负trit表达式对92取模；
- arg=3时置0；
- 非法归一化/分支路径不产生负ptr；
- 当前MRO未发现其他ptr负值写者。

因此正常合法初态及冻结profile可达状态中ptr≥0归纳成立。Pool WRITE源码显式检查\`ptr>=N\`而非\`ptr<0\`；Python负索引只在外部注入不可达负ptr时相关。B对此说明正确。

### 6.2 reg∈{0,1,2}：结论成立，但B尚未给出归纳依据

Node构造函数默认reg=0；Pool为创始者及新child构造Node时均未传入其他reg。当前MRO中reg的实际赋值路径为：
- Pool READ：从live节点内存当前ptr读取；
- Pool TEST/LOAD：从内存地址读取；
- LocalFlow boundary_flag在BootstrapPool默认配置为False，因此不走其reg赋值分支；
- branch只读取reg；其余当前冻结类不写reg。

对live节点，48格状态律输出三态；程序带由合法三态初态、三态门写和三态WRITE组成；SEAL前子代所有None槽必须已填为trit。因此在ptr非负且读取地址合法的可达状态中，READ/LOAD写入reg的值属于{0,1,2}。Node初值为0，归纳得到reg始终为三态值，不会为None。

但Pool WRITE源码真正的显式检查是\`u.reg is None\`，不是\`reg in {0,1,2}\`。B应将两者明确区分：前者是源码守卫，后者是固定G14-J合法可达域不变量。这样才能使R4的执行前置条件成为可审计的可达域谓词。

### 6.3 取指副作用及目标守卫

B正确指出TraceCombined观察、LocalFlow分流及底层ISA可能重复取指；当前protection=True、active_key有效时，ValidatedCopyLeases._fetch_code以集合update扩张对应四格leases。对同一key/address集合重复update幂等，但额外取指可能扩张新地址，不能当作无副作用查询。B对实际ISA槽有效字、operand normalization、child仍存在条件，以及child.live/parent不是Pool WRITE(child)显式守卫的区分正确。

**裁决：R4 CONDITIONAL。**ptr与取指部分通过；补reg三态归纳不变量及源码显式\`is None\`守卫后可通过。

## 7. R5/R6：通过，边界未扩大

- R5仍要求真实完整tick初态X0、具体K/φ及覆盖状态律、TTL、批量门/复活、逐UIDISA、关系消费、拍末快照的归纳保持；没有把条件模板冒充当前机器不可达证明。
- R6仍只把UID42→43构造期间四格程序位的实际READ→同址成功子写视为派生恢复轨迹中的P→Q材料/程序角色传递。未声称UID43出生后实际取指/表达、UID43→44生产或旧新共同生产。
- 原NL53历史身份仍OPEN：独立SEAL指纹及完整历史切点证据缺失；不能用本次派生恢复轨迹自证。
- 没有新机器运行、反事实、重放、输入扩窗或U1/L567修改。

**裁决：R5 PASS；R6 PASS（限域）。**

## 8. 最小二次补充及A建议

建议B只补三项，不再改写已通过的数学框架：

1. **R1：**在Y_G14J表内明确：founders是初始来源元数据（纳入或说明由固定profile/初态唯一导出）；parent_map与gen属于谱系/代次输出所需状态（明确纳入，或证明由Y内其他账本无损重建）；alloc_band与full_seen是未来输出控制状态，须保留以复现seal_band/full_snapshots。
2. **R2：**把LocalFlow特判描述精确限定为绕过下层\`_instr_loop\`及TraceCombined.observe；其\`_fetch_code\`仍通过ValidatedCopyLeases._fetch_code并可能扩张leases。
3. **R4：**补reg三态归纳证明，并区分Pool显式\`reg is None\`守卫与可达域\`reg∈{0,1,2}\)不变量。

完成后D可仅复审这三处差异；无需机器运行。若A接受上述最小补充，数学框架即可作限定验收，但“完整未来状态闭包已被证明”仍不成立：未知消费者、其他MRO/profile、外部运行时覆写及真实可达集合尚未穷尽。

**本轮D裁决：暂不推荐A最终验收；建议一次最小文字/证明补充后复审。**科学坐标不变：第8阶局部生产因果证据保持；第9阶持续递归机制积累未通过；第10阶开放进化未证。U1 G14-J冻结，L567独立冻结/归档，Draft PR #1不合并。


# D第三轮窄域差异审计：B第三次最小补充（2026-12-08）

## 0. 审计身份、锚点与方法

- 角色：D，第三轮窄域独立差异审计。
- D实际开工HEAD：`5a0d201afa012aa2ae6ee6499fd4b406f86e5a91`（分支`engineering/e1-e2-u1-matrix-contract`）。
- B实质数学修订提交：`fdf3fcb5b1f8d6ed2b663d2dbf7fafe65d5e51f7`；其父提交为A管理输入HEAD `292f2a0d34c2fee5b9ddd6390765a1106d42d537`。
- B交付记录提交/受审最终分支HEAD：`7a80a14a4a9d7062c83bc20c9067e906493872f6`。
- 受审数学文件：`mathematics/U1_FUTURE_STATE_CLOSURE_REACHABILITY.md`；blob `3dc4d4a0f744e0e2f595786840d995700f20a969`。
- 本轮A裁决：`c8fb5bc2b9665a084258af7f7d6bc9c13271c6dd`；D第二轮审计提交：`7c0df7628718d35e7319811a9f65382ad821480f`。
- 冻结对象：`bases/U1/G14J/source/asm_core`，G14-J BootstrapPool / `historical-bootstrap-path-b` / source pin `510d1520f`。
- 本轮回读源码blob：`bootstrap.py` `e2d04ef938c438e3a9f7cc3fb62a657cfd6f24a8`；`node.py` `dc48733cd3f333e8dd87a54b44c25225265cb0a3`；`pool.py` `3977419428dd35781f2e7ff950044406332961ae`；`local_flow.py` `a0da124dd492ad2910cdaaba88f25500a2371d2f`；`validated_copy_leases.py` `af88627b210b18614f7db3022916ddf3ad8ecd57`；`combined_trial.py` `abf93054bef8e3d31334ab155f234b06cf3cca4b`；`cyclic_construction.py` `360cb6d367a1fd0acdb299e8a72c2146eb99d62a`；`dataflow_leases.py` `6eb00364a2a253f702a5cfb15791c5f28f34330e`；`fairpool.py` `24cbf49e91736e172f84674b564ba87dd7e52341`；`state.py` `722d96759edaeddd51686809b99d261b1abdeff9`；`isa.py` `add2f8b55027abd25866650de24d03b876fceba0`；`mutation_revival.py` `8671fbaabf7cd2091a0da42e23a73f6dcdc45559`；`distributed_gate.py` `28f9caf467dc5cc781cddef803ba6609c49e3e06`；`verify_transfer.py` `3ec7dd8a3b1e8a1a2c1a232169d377eedf9a756a`；`arms.py` `345f3a9567b9dcd182e2672bc207781c03cd82ef`；`exploration_entry.py` `9b55afd454af945c9df252fb93a23c9ea022c37b`；`completion_entry.py` `f4200cbb11b841aa47d896d257a743f298722b81`。
- 方法：重新读取最新AGENTS/CURRENT/HANDOFF/A裁决/前轮D审计/B数学文件；逐项对照冻结源码，不把B交付声明当作审计证据。未运行机器、未反事实、未重放、未修改U1/L567。

## 1. 总裁决

**本轮A指定的R1/R2/R4/R3补充均通过；R5/R6边界保持通过（限域）。推荐A作限定数学验收。**未发现需要再次要求B修改的实质缺口。验收范围仍严格限于冻结G14-J BootstrapPool指定profile/MRO；不等于全机未来状态闭包穷尽、精确可达集合、结构不可达或第九阶自然递归积累证明。

| 项目 | D第三轮结论 | 核验摘要 |
|---|---|---|
| R1：Y_G14J字段归属 | **PASS（限域）** | founders、parent_map、gen、alloc_band、full_seen均有明确归属；与当前profile源码用途一致。 |
| R2：嵌套执行与取指链 | **PASS** | 逐UID消费、LocalFlow绕过_instr_loop但仍经_fetch_code扩张leases、拍末快照时序一致。 |
| R3：固定tape观察期限 | **PASS** | L_i是剩余固定tape的全部有限前缀；左残余恰为下一位置前缀族；完整运行另固定后缀/budget/终止语义。 |
| R4：reg/ptr可达不变量及WRITE(child) | **PASS（固定可达域）** | 当前MRO的reg/ptr写者、初态、trit内存和SEAL条件支持归纳；源码守卫区别正确。 |
| R5：不可达充分证书 | **PASS（条件模板）** | 仍未冒充当前U1真实初态的不可达证明。 |
| R6：历史证据边界 | **PASS（限域）** | 未把UID42→43构造期材料传递扩大为UID43出生后功能或后继生产。 |

## 2. R1：Y_G14J状态与输出契约

### 2.1 founders、parent_map、gen

- `Pool.__init__`将`founders`保存为创始者数量；创始节点以`Node(j,-1,0,...)`创建，`parent_map`初值为`j:(-1,j,0)`。`BootstrapPool`严格只传入一个创始者，初始状态经48格三态校验，初始程序固定为44个0。B把founders列入Y来源元数据，同时说明其在该单创始者profile下可由profile/初态导出，没有推广到多创始者Pool，表述成立。
- `Pool._instr_loop`的ALLOC分支实际读取`parent_map[uid]`，并写入新child的父系/根/深度映射；因此parent_map不是纯审计历史，未来ALLOC会消费它。`FairPool._step`覆盖`Pool`的`_step`，所以不能依赖Pool `_step`末尾的事件回填来论证当前路径；B明确指出当前profile的实际直接读写路径，避免了旧版混淆。
- ALLOC用`u.gen+1`初始化child；SEAL生成BIRTH事件时显式输出`ch.gen`。故gen虽不一定是当前ISA分支守卫，仍是节点/代次身份输出并参与未来后代代次形成，纳入Y正确。

### 2.2 alloc_band、full_seen与Y

- `FairPool.__init__`初始化`alloc_band`；ALLOC时保存父程序带快照；SEAL时读取该快照并生成`seal_band`。故alloc_band必须保留以复现未来Y。
- `CyclicConstructionPool._step`在完整`super()._step(t)`返回后才遍历节点；对首次满填子代更新`full_seen`并追加`full_snapshots`。full_seen决定未来是否追加观察快照，属于Y的未来输出控制状态；full_snapshots属于承诺的输出观察。
- B将上述字段明确列为未来输出控制状态，并将输出记录与动力学变量区分，分类正确。

**R1裁决：PASS（限域）。**Y表与上述冻结profile实际用途一致；未声称覆盖其他Probe、外部覆写或全部U1子类。

## 3. R2：真实MRO、逐UID消费与双路径取指

本轮按源码调用链核对：BootstrapPool → DataflowLeasePool → LocalFlowPool → ExplorationEntryPool → CompletionEntryPool → CyclicConstructionPool → ValidatedCopyLeases → TraceCombined → CombinedPool → MutationRevivalPool/DistributedGatePool → GatedPool → FairPool → Pool。

### 3.1 tick主顺序及逐UID关系消费

- `FairPool._step`先更新live节点状态，再执行TTL删除，最后调用动态分派的`instruction_order(t)`；当前`MutationRevivalPool.instruction_order`先完成整批门写/复活筛选并形成runnable列表。门/复活因此先于ISA扫描。
- `DataflowLeasePool._instr_loop`逐UID调用`LocalFlowPool._instr_loop(t,[uid])`；返回后才执行Dataflow自己的pair_only后处理及soft-failure后处理。当前Bootstrap配置`pair_only=False`，所以`pair_checked`不推进；外层soft-failure路径仍存在。
- 对不走LocalFlow特判的UID，调用继续经`CyclicConstructionPool._instr_loop` → `ValidatedCopyLeases._instr_loop` → `TraceCombined._instr_loop/observe` → 下层ISA。TraceCombined在下层执行前观察，返回后记录trace/copy_checks；ValidatedCopyLeases随该UID下层调用返回立即消费`copy_checks[checked:]`并推进checked；之后才返回Cyclic层执行该UID的wrap_missing后处理。不是整轮扫描后的统一消费。
- 完整UID扫描及逐UID外层后处理结束后，`FairPool._step`返回，`CyclicConstructionPool._step`才根据full_seen追加full_snapshots。B的阶段位置描述与真实嵌套一致。

### 3.2 LocalFlow特判与_fetch_code方法链

`LocalFlowPool._instr_loop`在判断NEXT/relative branch/jump特判前先调用`self._fetch_code(n,n.pc)`。在当前`pair_only=False`配置下，`DataflowLeasePool._fetch_code`委派给LocalFlow取指；LocalFlow归一化后沿MRO进入`ValidatedCopyLeases._fetch_code`。该方法在`protection=True`且`active_key(n)`有效时，把当前PC的四格地址并入对应leases集合。

因此特判只绕过下层`_instr_loop`包装链（Cyclic/Validated/TraceCombined）及TraceCombined.observe/copy_checks生成，不绕过`ValidatedCopyLeases._fetch_code`。它仍可能扩张leases。当前同一key/地址的set update幂等，但新PC/地址仍可扩张集合。B本次明确拆开两条链，纠正了前轮误述。

**R2裁决：PASS。**`checked`逐UID消费、当前`pair_checked`惰性、LocalFlow特判取指副作用和拍末快照位置均与源码相符。

## 4. R3：固定tape观察期限语言与左残余

给定固定tape后缀`T_i=t_i...t_(B-1)`，B定义`L_i^obs`为其全部有限前缀（包含ε）。对`a=t_i`，

\[a^{-1}L_i^{obs}=\{v:av\in L_i^{obs}\}=L_{i+1}^{obs}.\]

理由是：`L_i`中的非空元素恰为`t_i`开头的各个前缀；去掉首字符后，恰得到下一位置剩余tape的全部前缀，包含空串。故其是观察期限集合，不是机器可自由选择/替换的输入语言。B另明确比较实际完整运行时必须固定剩余tape的确切后缀、剩余budget/运行长度及耗尽、正常终止、fault/halt、拒绝语义；避免把有限观察期限等价误写成任意环境可选输入等价。

边界说明：在最后一个字符消费后，残余集合为`{ε}`，即终止位置的零长度观察。B未单独命名`L_B`，但其残余关系和终止观察约定已足以确定该边界；不构成实质缺陷。

**R3补充裁决：PASS。**不改变已通过的残余语言索引定理，也未恢复旧的固定W右不变性错误论证。

## 5. R4：reg三态、ptr非负与父代WRITE(child)

### 5.1 当前MRO中的reg赋值路径

- `Node.__init__`默认`reg=0`；当前Pool创建创始者和ALLOC pending child均未覆盖该默认值。
- 当前冻结MRO中，Pool READ把`u.mem[u.ptr]`写入reg（当前MRO没有`_read_value`覆写，故Pool的fallback直接读取）；READ源码只检查`ptr<N`，不显式检查`ptr>=0`。
- Pool opcode 6 TEST/LOAD先检查`0<=address<N`，再把`u.mem[address]`写入reg。
- LocalFlow的额外reg写路径只在`boundary_flag=True`的NEXT边界分支；BootstrapPool固定`boundary_flag=False`，该路径不可达。其余当前MRO文件未发现reg赋值者；TraceCombined的reg_source是来源账本，不是Node.reg写者。

### 5.2 live内存三态与归纳闭合

- 初始创始者92格由Pool校验为trit；BootstrapPool初始44格程序全0，48格状态输入也经过三态校验。
- live节点的48格状态带每拍由冻结candidate_step/reference_step更新；局部状态律的输出和内部规则运算均在模3下，保持三态。
- Gate写值为哈希字段模3；ISA WRITE从已归纳为三态的reg写入目标内存。当前mode=repair不破坏三态；即使self-write的其他mode也通过模3保持，但本轮结论仍限当前profile。
- 新ALLOC节点为全None且live=False；READ/LOAD不会在其live前运行。SEAL只有在92格全部非None时才将child设为live；这些格在当前路径中来自初始三态、门写三态或父/自身WRITE的reg三态值。因此pending child变为live时所有可读内存格均为三态。
- 由初值reg=0、所有可能赋值源都是live三态内存、且boundary_flag写reg分支关闭，得到reg∈{0,1,2}且非None的固定profile可达域归纳不变量。

Pool WRITE源码实际显式守卫为`u.ptr>=N or u.reg is None`；没有显式执行`reg in {0,1,2}`检查。B将源码守卫与可达域不变量区分正确。ptr同理：Node初值0，Pool NEXT仅递增/模运算/归零，LocalFlow NEXT仅模运算/归零；当前MRO无负值写者，故ptr≥0是可达域不变量，而非WRITE分支的显式下界守卫。ptr可在NEXT递增到92，之后READ/WRITE因上界检查失败，但不会变负。

### 5.3 实际ISA槽及取指副作用

TraceCombined.observe、LocalFlow分流和Pool底层ISA都可能取指；ValidatedCopyLeases._fetch_code会在有效active_key/protection条件下扩张leases。集合重复update对相同地址幂等，但这些取指不是纯查询。B将`d_slot`定义为实际ISA槽最终decode的、含operand normalization的有效四格指令，并把取指造成的lease变化纳入转移，表述正确。

对于WRITE(child)，Pool显式检查ptr上界和reg非None，再检查`arg==0`且`u.child`仍在nodes；基础分支没有检查child.live，也没有检查child.parent。B将谱系身份条件与源码执行守卫分离，且把目标在实际分支查找时仍存在列为成功条件，正确。

**R4裁决：PASS（固定G14-J合法可达域）。**该归纳不适用于外部直接篡改Node、注入非法ptr/reg或切换MRO/profile。

## 6. R5/R6与整体证据边界

- R5仍为条件充分证书模板：需真实完整tick初态、具体不变集/谓词及覆盖状态律、TTL、批量门/复活、逐UIDISA、关系消费、拍末快照、所有写者及SEAL的归纳保持。没有将其说成当前U1真实初态的结构不可达证明。
- R6仍严格区分源码允许的出生后父代WRITE(child)边、UID42→43构造期间四格程序位READ→同址成功子写的派生恢复轨迹证据，以及UID43出生后执行/功能表达/UID43→44生产/旧新共同生产。后三者仍OPEN；原NL53独立SEAL身份仍缺原始指纹与连续出生后账本。
- 本轮没有新自然机器运行、反事实、历史重放、输入扩窗或物理修改；B交付记录声明与审计内容一致。

**R5裁决：PASS（条件模板）；R6裁决：PASS（限域）。**

## 7. 最终D建议

**D第三轮窄域差异审计：R1 PASS、R2 PASS、R3补充 PASS、R4 PASS、R5 PASS、R6 PASS（限域）。建议A作限定数学验收，不再要求B进行第四次文字修补。**

限定验收仅覆盖冻结G14-J BootstrapPool / historical-bootstrap-path-b / source pin 510d1520f的指定profile/MRO下：Y_G14J分类、逐UID执行/取指调用语义、残余语言索引定理及固定tape观察期限解释、reg/ptr可达域不变量、父代WRITE(child)条件契约。

仍未证明：全部未来消费者穷尽、其他MRO/profile/外部覆写闭包、精确真实可达集合、当前U1结构性不可达、自然UID43出生后功能继承或后继生产、第九阶持续递归机制积累、第十阶开放进化。第8阶既有局部生产因果阳性保持；第9阶未通过；第10阶未证。U1 G14-J继续冻结，L567独立冻结/归档，Draft PR #1不合并。

本审计仅追加，不覆盖历史审计；未修改数学文件、CURRENT、HANDOFF或冻结源码。最终科学裁决留给A。

---

# D独立准入审计：B第三次修订及C阶段契约（2026-12-08）
实际开工HEAD b2c7b38aa009bbd657bd79e887ed2685c02b44ce；C受审HEAD ba9583f73d534f950b5db8623c75cbf89f022891，JSON blob 540d26adc22730faba85efb8f0add9a303de30a8，MD blob 5b98cf51e3aef51040d9b5c31e9966b9e4546aaa；B数学blob 3dc4d4a0f744e0e2f595786840d995700f20a969。依据CURRENT §26及HANDOFF。继承本D会话上一回合未提交的静态审计，补齐实际源码及数学差异审查；不是A代写。零机器拍、零反事实、零重放。上一回合批量工具调用超限，本回合以单次递归树比对替代重复逐文件请求。

## 1. 独立身份核验及数学结论
实际解析JSON全41子契约，41唯一ID、378读写条目、20源码路径；读取完整递归Git树(truncated=false)，逐项比对全部419条阶段及字段引用的source.blob，无不一致。复算代码核心：refs=j.stages.flatMap(s=>[s,...s.read_set,...s.write_set]); mismatch=refs.filter(x=>treeMap.get(x.source.path)!==x.source.blob)。这是Git身份核验，不是所有字段语义证明。
独立回读B最终数学文本、上一轮D审计及关键冻结源码；继承本D窗口此前对Pool、Node、Bootstrap、LocalFlow、Dataflow、Validated、Cyclic、Distributed、Gated等的源码审查，本回合直接回读law/state/input_domain、MutationRevival、TraceCombined、Combined、Completion/Exploration、FairPool、Pool API。
R1 PASS（限定Y）：founders明确纳入，parent_map/gen由ALLOC实际消费，alloc_band/full_seen控制未来Y。但B仍把full_snapshots称为SEAL前观察，这是过强标签：实际在完整ISA后扫描仍存在的满填非创始节点，可能已经出生。采用C的修正语义，不需再启动一轮B文字修订。
R2 PASS：批量门先于全部ISA，Dataflow→LocalFlow逐UID，特判绕过下层_instr_loop但实际_fetch_code仍可能扩张leases；普通路径Trace生成器yield后记录，Validated消费checked后缀，Cyclic返回后wrap，外层soft处理。pair_only=False不推进pair_checked。注意前一份由A代做审计称ptr可在NEXT达到92，不适用于固定local_next=True正常域；当前NEXT三种更新均保持0..91，wrap_missing关闭。
R3 PASS（条件定理）：对任意v∈a^{-1}L，有av∈L；确定性观察满足可消去的首步串接，首步输出相同且均可消费a，则后继观察相同。固定tape的全部期限前缀族左残余恰为下一位置前缀族；终点为{ε}。不是机器自由选择输入。终态矩阵或累计输出若不满足所需观察分解，应先定义逐步输出和终止观察，不能直接套定理。旧错误固定W结论已废止。
R4 PASS（合法域）：联合归纳：初始live内存三态、pending已填格三态、reg初值0；状态律及门写保持三态，WRITE取三态reg，SEAL要求无None，READ/LOAD只执行于live节点，故保持reg三态；ptr初值0及模92/归零保持非负。WRITE显式仅检查ptr上界及reg非None、目标存在及arg；child.live/parent非守卫。无外部非法注入或其他MRO。R5 PASS条件证书模板；R6 PASS限派生构造期材料传递，原NL53身份及UID43后继功能OPEN。由本D窗口独立补核，弥补A代做报告的角色独立性缺口，但不声称技术权限隔离已验证。

## 2. C全部41子契约静态审查索引
以下PASS指核心语义支持；CONDITIONAL指需要限定或缺字段；BLOCKER指不能作为无漏项机器可读读写规范直接驱动验证。读集必须区分直接读、调用传递读、分析条件、惰性分支及旧值读。所有字段身份已比对，未对每个字段做自动AST符号解析或运行验证。

|ID|裁决|源码依据及差异|
|---|---|---|
|C0.init|BLOCKER|Bootstrap构造经全部MRO；仅8个写字段及configuration概括不足，遗漏显式Pool API、founders/parent_map、账本、FairPool RNG/alloc_band及各层关系初始化；应展开或标传递摘要非完整写集|
|C0.law|PASS|Pool._update_states按tape[t]或fallback，live含halt/fault，pending不更新|
|C0.local|BLOCKER|law.local明确使用(1<<b)*w[i]；仅n mod2187不足，必须保留b。例ASCII A(n=65,b=8)与合法不同长度同余字符可不同；取w[0]=1,c=w其余0，首位含2^b模3虽相同，后续carry可不同。充分类为(n mod2187,b)，非仅residue；无需声称所有类最小|
|C0.mix|PASS|candidate_step三14格及T/rule、donor snapshot混合保持三态|
|C0.encode|PASS|UTF8 scalar，n为大端整数，b=8*len(raw)|
|C1.ttl|PASS|FairPool删除所有过龄节点，removed含gen/live/halt；无关系清理|
|C1.order|CONDITIONAL|固定UID路径只排序nodes，不实际读t/rng；应标其他分支非活动读|
|C2.batch|CONDITIONAL|MutationRevival批量顺序正确；缺uid/t日志依赖、arm baseline分支应保留明确范围|
|C2.explore|CONDITIONAL|exploration关闭但validated_incomplete先计算，读u.uid遗漏；halt/fault/pc因短路实际不读，属条件非活动读|
|C2.entry|CONDITIONAL|Completion先取child，eligible后保存program，super返回比较差异并写PC；entries还读t/uid|
|C2.key|PASS|validated配对且child存在未live|
|C2.fullkey|PASS|release_on_full且全非None返回None，不删除关系|
|C2.block|PASS|三段SHA触发、地址和值；提前拒绝不进入底层门计数|
|C2.gate|PASS|DistributedGate实际日志没有gen；不可误用GatedPool旧日志模式；三个计数读写、ordinal长度正确，True表示触发非一定改值|
|C2.veto|CONDITIONAL|参数是传入值，默认函数体没有读取任何参数，须区分调用依赖与实际消费|
|C3.slot|PASS|Dataflow保存eligible/pc，委派后soft恢复；pair_checked惰性|
|C3.fetch|CONDITIONAL|Validated取指使用传入pc，不保证等于u.pc；active_key传递依赖需引用C2.key/fullkey；租约有副作用|
|C3.normalize|PASS|LocalFlow仅归一返回字，不改原内存|
|C3.dispatch|PASS|实际分流先fetch；特判仍经lease方法链|
|C3.invalid|CONDITIONAL|Pool尾部仍更新max_nodes，读旧max_nodes及len(nodes)需列明；初始非法PC外层不soft恢复|
|C4.next|PASS|固定归一及local_next下三种ptr更新；boundary_flag关闭，无reg写|
|C4.branch|PASS|相对branch/jump，trace/checked不经过下层|
|C4.read|CONDITIONAL|成功PC+1；失败fault后可soft恢复；缺max_nodes旧值及len(nodes)读取|
|C4.load|CONDITIONAL|立即地址或ptr；失败源记录仍可能更新；缺max_nodes旧值及len(nodes)读取|
|C4.halt|CONDITIONAL|child存在且live时删除当前父；缺max_nodes旧值及len(nodes)读取|
|C5.reuse|PASS|Combined直接raw decode op0，pending且child.parent==uid；reused/active_steps/allocation_attempts加1，不走Pool尾部|
|C5.alloc|CONDITIONAL|parent_map/gen/alloc_band/PC/计数补齐，仍应显式t及Node构造字段绑定；max_nodes旧值已列|
|C6.write|BLOCKER|目标写语义正确，缺max_nodes旧值、len(nodes)、uid/t及target.uid等输出读；须引用公共Pool槽尾依赖，不能只列写|
|C6.live_child|BLOCKER|target.live、runnable、slot_index属于分析谓词，不是Pool WRITE源码直接读；拆为分析边，绑定实际调度消费者，不能标全部FACT_STATIC直接读|
|C7.trace|CONDITIONAL|TraceCombined.observe pre-yield保存source、ptr/reg/pc/child，post-yield读取n.reg及provenance新增后缀，源字典取值非READ版本连续性证据；应标post读取及t/uid/arg，避免把前reg等同后reg|
|C7.consume|PASS|每次下层调用返回消费全部未消费后缀，非仅该UID新增；跳过UID仍可能消费旧后缀|
|C7.wrap|PASS|当前wrap_missing关闭，仍取n和child，但无回绕写入|
|C8.seal|BLOCKER|BIRTH/RESEAL及seal_band语义正确；缺max_nodes旧值/len(nodes)、t/父uid输出依赖；应拆共用尾部读写或完整列明|
|C8.snapshot|PASS|完整扫描后满填非创始仍存在节点首次观察；不保证SEAL前；需输出t|
|C9.step|PASS|检查ran/stepping/tape/连续t，成功游标递增；step不检查budget|
|C9.exception|CONDITIONAL|Bootstrap._step捕获BaseException，但若外置Mixin在super返回后sink抛KeyboardInterrupt，Bootstrap捕获范围已结束；Pool.step只捕获Exception，故外置观察器异常边界须另标UNKNOWN|
|C9.run|PASS|要求_next_tick为0且未ran/stepping，run置ran后直接_step，不推进游标|
|C9.observe|CONDITIONAL|外置Mixin非冻结MRO；实际sink任意回调，writes=[]只能解释为包装器自身无直接写，不能保证被调用者无写；post_tick在step API边界之前|
|C9.capture|BLOCKER|guards写not stepping or ran有歧义；实际要求not stepping AND not ran；另有run_id非空、属性覆盖、key/uid、mem长度、Node同类、游标类型等校验；profile cache可能写|
|C9.restore|BLOCKER|profile_fn预检可建缓存；清空/更新__dict__之后仍有profile/游标/phase校验，异常无回滚；必须声明失败后目标不能假定原状。fresh只是调用约定|
|C9.delta|BLOCKER|manifest检查文件SHA/声明连续边界，但replay_incremental只核对实际行组自身边界，不核对每文件实际端点及最终重建next_tick==manifest.current_next_tick；未核对manifest.run_id与checkpoint.run_id、segment.rows。不得承诺完整清单语义验证|

## 3. 最小反例与准入建议
- C0.local：符号b出现在carry传播项，删b不能从源码推出充分性。独立数学证明可用(n mod2187,b)相同推出七次取位及carry相同，随后j及nc相同。无需运行U1。
- C6/C8：两状态仅旧max_nodes不同且均大于当前节点数，执行同一成功WRITE或SEAL，Pool尾部max(old,len(nodes))仍不同；Y明确包含max_nodes，故漏旧值读无法支持Y充分投影。
- C9.capture：_ran=True,_stepping=False满足字面not stepping or ran，却真实抛RuntimeError。
- C9.restore：合法自哈希payload但其decoded_state._stepping=True，其他条件满足时先替换对象字典，最后phase检查抛错；不能假定失败原子性。此为静态反例非执行测试。
- C9.delta：构造自洽文件哈希的清单声称segment 0→2，实际CSV只含合法0→1组，manifest.current_next_tick=2；声明连续性通过，实际重建可停1，最后函数直接返回，不作二者相等检查。非声称历史已封存归档存在该问题。
- Y字段分类应显式区分当前物理、未来输出控制、累积记录、API及外部观察器；JSON classification中gen/parent_map列Y_future_control可接受，但若投影保存Y必须保留它们；copy_checks已消费前缀只能在指定输出/归档及游标映射证明下外置。
六项§25修订主干已实质完成，尤其父写已出生子代及同拍条件、SHA三段、原始/归一取指、快照时间、profile与历史证据分账。剩余缺项集中在结构化读写覆盖和工程失败语义，不建议继续无限文字修补。建议A允许Codex以现有接口建立静态校验及有限工程反例测试（须A另行授权），把上述BLOCKER作为验收测试目标；在补齐前不得将JSON作为完备自动证明输入。无需重新调度B或修改冻结物理。当前D完成静态准入审计，结论为条件准入候选、完备性验收阻塞；未运行任何测试或机器，不声称动力学验证。第8阶局部因果保持，9b未通过，10未证。未修改B/C、CURRENT/HANDOFF、U1/L567。


---

# D独立工程证据与执行偏差审计（2026-12-08）
实际开工HEAD 411055fa150798af1b437c67f34349faf527e973；依据CURRENT §28、HANDOFF。受审Codex 4d073ec5e94fca40a5324042df6496dd1f0dc57a，输入d4c8e95e559a95cd2dac9326ed7b5cba6ced66bf，RUN blob d52fa26aca52db0bfd813dbbdc30f036e8c4bc47。继承前次D准入审计541a1ad6591bb2437cf125a15ebc8c7c278393f0。本轮只读证据、源码及diff；零新增机器拍、零重放、零反事实、零测试重跑。

## 1. 身份与封存 PASS
实际读取受审commit API的16文件diff：12新增artifacts文件、2修改及2新增engineering/interfaces文件，无bases/B/C/管理文件。实际读取SHA256SUMS的11项远端base64原字节并独立JS SHA256（abc标准向量通过），11/11匹配，累计59620字节；包含RUN、baseline、两校验JSON、两负例日志、负例/恢复程序和结果、有界脚本及结果。此为字节实算，不是运行复验；冻结119文件SHA为受审日志报告，本D未重新散列119文件。未封存的临时checkpoint/CSV不能据此宣称独立重建。

## 2. 负例脚本疑点纠正及修复审计
A所疑_build五步与终点7矛盾，独立读取engineering/interfaces/test_checkpoint.py发现MiniPool初始_next_tick=2而非0。range(5)推进至7，record于tick1/3/4，即next_tick4/6/7；checkpoint_every=2产生三段(2,4),(4,6),(6,7)。N2把中段改(4,5)、末段改(5,7)，声明连续且长度<=2，CSV仍原样；因此N2构造合法，prefix四例ACCEPTED next_tick=7与脚本一致。N4末段从(6,7)改(6,8)，长度2也合法。N1仅改manifest.run_id，N3仅改rows。四例确实针对原实现缺口，不是构造错误。纠正A的疑点，不要求重做旧prefix。
postfix仅SUMMARY 0 accepted 4 rejected，无逐例异常，_run捕获任意Exception且main始终返回0，不能凭退出码证明拒绝原因。新增unittest的N1/N2/N3分别assertRaisesRegex(run_id/endpoints disagree/row count disagrees)，baseline日志实际列出四项ok，支持目标守卫；N4仅assertRaises(ValueError)，且会先触发端点不一致，不能独立证明最终重建边界检查本身被命中。PASS（静态机制及报告回归），CONDITIONAL（逐例运行原因和独立末端守卫覆盖）。
新实现_segment_row_stats拒绝混合tick组，这是实质新增回归风险：既有IncrementalCheckpointWriter.record可每拍记录，checkpoint_every=40时同一封存CSV含多组如(0,1),(1,2),...；旧replay_incremental明确支持多组，新函数遇第二组即报错。当前有界测试每40拍才record一次，MiniPool每区间一次，均不覆盖正常多组段。必须用首组起点、末组终点、内部连续组/ordinal及总行数核验，而非要求单组。BLOCKER：不能认定通用增量接口修复验收；建议有限fixture覆盖正常多组和恶意不连续组，保留单组四负例。
replay_from_manifest核对所选checkpoint的hash、边界、manifest.run_id，筛选from>=所选next_tick的段，逐段SHA、声明连续/区间长度、实际端点和行数，重建后终点一致；replay_incremental核对行run_id与payload、ordinal、before值。选择后部checkpoint时不审此前段及其他checkpoint，这是合法后缀语义，不是全历史验证；清单未交叉核验全部checkpoint、start_next_tick和被筛掉的跨界段。不能以此证明历史身份、全清单真实性或所有恶意payload安全。修复仅工程层，不改物理。

## 3. 实际预算与测试计数 BLOCKER
baseline_verify.log独立读取：Ran 53 tests in 34.039s / OK，末尾固定47来自tools/verify_g14j_e4i.py硬编码；TESTS不含新增test_u1_phase_contract_validate（8项），RUN所称15测试被canonical全覆盖不成立，单独15项无原始输出，标REPORTED。四manifest新测试已在53项列表中。
canonical脚本明确运行engineering/checkpoints/g14j/test_checkpoint.py，并要求baseline_ticks=41001、continuation_ticks=2112、五切点0/1/24260/24271/40001；日志五个full_state_equal=True及VERIFY_EXIT=0。仅这部分43113拍已超过10000总预算，且41001单臂超1000，尚未计长程测试与其他前缀复算。不能给精确总体步数，已知最低远超批准。1258仅有界脚本：300×2=600；300+100×2=500；120；3+3=6；10+11×2=32；合计1258，单臂最大400不是300；另restore_capture脚本1+5=6拍未纳入。已知报告总计至少44377拍（43113+1258+6），不含其他基线测试和切点重复前缀；不宣称完整实计总数。基线是T3历史DriftProbe体系而非指定historical candidate BootstrapPool；保留实际结果但记录越权范围，不再重跑。RUN的400 trit应为400 Unicode字符。

## 4. 有界工程结果的实际覆盖
独立读取bounded_real_machine.py、结果JSON、restore_capture程序及结果。
- 非干扰 CONDITIONAL PASS：实际构造BootstrapPool与ObservedBootstrap(PhaseObserverMixin,BootstrapPool)，固定historical、默认reference=False、0×48、重复字符tape、capacity3/ttl20000；每拍立即比较所有vars及Node slots、RNG getstate、step_fn module/qualname。state_of容器非深拷贝但即时比较两个独立实例，当前用法并非跨拍历史快照；不能证明任意别名或sink的非干扰，也不能保证相同最终状态排除额外幂等fetch。sink仅追加(tick,phase)，1500回调报告与300×5一致。未封存每拍快照、实际运行MRO/输入SHA/profile输出，代码构造支持身份，运行时精确身份待补。
- 续算 CONDITIONAL PASS：source先300拍，capture/restore后即时比较，再双方100拍，原source累计400；比较非完整字节，未模拟进程中断/掉电。capture在收集pool_state后profile_fn可能首次填cache，restore末尾profile_record可补cache；当前即时相等支持该案例，不证明所有缓存状态的可逆序列化。
- 增量 CONDITIONAL PASS：120拍，每40拍record，报告0/40/80/120及三段；verify_checkpoint返回payload作Python相等比较，非逐字节文件对比，临时目录已删除，无原始CSV/manifest/checkpoint独立复算。只覆盖单组段，不能消除第2节多组BLOCKER。
- 相位拒绝 CONDITIONAL：3拍每拍5次尝试，但outcomes字典按phase覆盖，只有最后一次结果；sink_all_refused只检最终5项且任意Exception算拒绝。3次step返回后capture均成功报告。不能称15次拒绝均实证，需逐(tick,phase)记录及严格RuntimeError理由。
- TTL CONDITIONAL PASS：next_tick10切点恢复后逐拍跨tick20删除，removed两节点一致、终态无节点；没有在删除之后独立capture/restore再续算。未覆盖出生后父写、有效WRITE/SEAL的明确guard fixture。
- capture/restore CONDITIONAL PASS：fresh接受、手工_stepping/_ran及空run_id拒绝，_ran是人工置位非真实失败tick；restore篡改capacity3→4并重算payload SHA，预检target profile正常，替换dict后postprofile检查失败，target capacity4/cursor5，与源码及结果一致。确认失败非原子，应丢弃对象；未改API。未证明任意失败路径或缓存无副作用。
- historical local/ref_local同余异长度与同类回归未见源码或结果，OPEN。不能把静态字符串检查当实际输入律回归。

## 5. 静态校验器 CONDITIONAL / 不能作为准入门禁
实际阅读validate及8测试：41项顺序和ID、分类键、D verdict矩阵有用；_refs产生stage但两个循环跳过kind=stage，378而非419。缺path/blob/symbol的条目会静默continue；source_refs_identity不检查missing_paths；符号token仅子串，非类/函数绑定；REQUIRED_STAGE_FIELDS不含side_effects/evidence/unknown；UNKNOWN只检查分类键存在。C0.local explicit_b用任意字符b子串；例如无关字段blob可假阳性，亦不验证n residue。C6/C8用max_nodes OR len(nodes)，非两者都存在；writes_max只记录不约束。capture仅排除一条错误短语，空guard或另一错误短语可通过；restore含atomic/rollback等任意词即可通过，甚至声称atomic也可通过，且忽略side_effects。delta检查writer已有run_id/rows/current_next_tick字符串即可误判，并未验证端点、实际调用分支或多组段兼容。测试锁定旧OPEN及唯一旧blob偏移，修订后必须更新；退出码0仅执行完成。建议结构化字段/显式依赖类别与严格缺失检测，语义由实际有限反例测试及人工审计分账；不得声称完整闭包。保留41项矩阵，不重复建设平台。

## 6. 交A裁决
封存身份PASS；B已限定验收不重审；C七项契约OPEN及re-pin保持，另需明确多组增量段语义。工程修复有正向增量，但新引入正常多组段拒绝为BLOCKER、预算违规为BLOCKER、证据覆盖与静态校验为CONDITIONAL。建议A一次性批准最小补证：仅现有接口多组段修复及单组/多组正负例、严格异常断言和完整日志；固定有限historical local/ref_local测试、缺少的合法结构WRITE/SEAL/父写fixture、TTL后恢复及相位逐次记录（若A仍要求）；校验器改严格字段引用及读集/守卫测试，C按实际修复re-pin。所有新增运行须预先分账与硬预算，不调用canonical长程验证；不重跑已证长程、不扩大科学任务、不改冻结物理。D本轮静态及封存证据审计完成，工程最终验收不通过；A决定后续角色。第8阶局部因果保持，第9阶未通过，第10阶未证。未修改工程、B/C、CURRENT/HANDOFF。


---

# D联合最终差异复核（2026-12-08，A §31）
实际开工HEAD 2748613a1ef2bdbc8755f46c4d00ae8dd868d94d；C受审HEAD da24d93749345466d5ae9e1ad70426a458099165，JSON v1.2 blob c9a4c7ad29771e165503d97969a4fd2aa6d8b6aa、MD blob 563b2108493d67452bf67b149a7f6901c9e80a21；Codex bd126942dcef2602f59db76c80f6242c4206a459，RESULT blob 3ec2aaa3c81bea1e80c14c74eabef14cadae2e96；增量接口blob a4686359a5b2b56fb8236220cb8e616de5818e45；B数学锚点3dc4d4a0f744e0e2f595786840d995700f20a969。读取AGENTS、CURRENT、HANDOFF、README、CHARTER、A裁决及此前D报告；继承541a1ad6、1d43a65e，不重审全机数学。零机器拍、零测试重跑、零反事实。

## 1. 封存与身份 PASS
独立从受审Codex提交读取SHA256SUMS全部20项base64原字节，两批各10项，独立JS SHA256实现先通过abc标准向量；20/20一致，145066字节。首轮20项单调用超过工具次数上限，改两批完成。读取commit API确认25个变更文件：21新增补证文件及4接口/测试文件，无冻结基座、B/C、管理文件。SHA仅证明封存身份，不证明运行来源或结果正确；未复算原始checkpoint/CSV（临时目录未封存），未重验119冻结镜像文件。

## 2. P0多组兼容 PASS（限既定接口及已提交测试）
直接阅读新_segment_row_stats及replay_incremental/replay_from_manifest：新函数按组切换重置ordinal，从0逐行连续；新组from=旧组to；每组to>from；非空、表头准确；返回首from/末to及行数。仍核对所选checkpoint文件SHA/payload游标/run_id、声明连续正向且有区间上界、段SHA、实际端点/rows、逐组payload游标、行run_id及before值、终点。修复前拒绝合法多组的直接原因已消除；未发现本次改动再次破坏原正常多组路径。组可跨多个拍，不必逐拍record；禁止把每组称为必然单拍。
独立核对p0_matrix.py构造及日志：MiniPool从2开始，九次推进每次record，every=4得(2,6),(6,10),(10,11)，首两段各4组，checkpoint 2/6/10。prefix拒绝mixes tick groups，postfix接受11；start与middle两个正例程序实际比较verify_checkpoint payload，日志记录ACCEPTED及ok。十个负例的预期/实际原因逐项吻合：单组run_id、内部端点、rows、最终边界；多组gap、overlap、ordinal、rows、文件端点、文件run_id。恶意组mutator重算SHA，rows例保持原SHA；程序检查sha_matches，但driver汇总日志未保留该布尔字段及正例payload_equals_full_checkpoint，ok依赖它们，属代码及运行报告联合支持，不是D独立读取文件验证。12/12、各子进程exit0；full_battery记录8接口测试、14校验器测试OK及对应退出0。N4由较早endpoints disagree拒绝，最后重建边界守卫无独立覆盖。选中checkpoint后缀语义，未认证前缀、其他checkpoint和跨界被忽略段；不认证自然历史。结论：关闭前轮多组兼容BLOCKER，限已测正常writer与受审后缀协议；不声称任意清单或所有writer调用组合均受验证。

## 3. 预算与P1边界
- 新轮实际脚本/日志分账11+8+4=23次引擎推进/失败拍尝试，另P1(d)两次未计入的被拒step调用（mid_tick及after_run），故按已见程序全部尝试计25拍当量；其中22成功推进、1进入_step后失败、2在API守卫拒绝。run()两拍已预扣。每实例最多6，phase_pool标签合并三个实例并非真实实例计数。各脚本各自StepBudget 2000/400，不构成统一跨进程硬门禁；但点名脚本及日志的有限运行量远低新预算，未见canonical/长程调用证据。严格全局执行历史未独立认证，CONDITIONAL；旧至少44377拍违规永久保留，不追认。
- P1(a) PASS限输入见证：独立核对日志UTF8字节03/c480对应n=3/50304，50304 mod2187=3；c280/d396对应49792/54166，均mod2187=1678。b=8/16及16/16；第一对local输出不同，第二对相同，四个ref_local逐项一致，各4次调用。数学充分性由固定b及低七位相等推出carry及全部输出相等；不证明输入类划分全局最小性，也不将输入SHA身份商掉。没有重跑函数。
- P1(b) CONDITIONAL PASS：直接读脚本与日志，手工全填pending UID1在tick0 BIRTH，active_steps=0，tick1执行并自写mem5；父tick2自写88，tick3写已出生UID1程序88旧0新1。此为注入结构fixture，子born=-1、父程序/节点直接注入，不证明合法初态自然可达。子tick2 HALT路径，故没有证明已live后继在父写当拍实际消费；不能从新生儿排除推出所有同拍传播不可能。provenance.source文本READ at pointer不是实际READ证明，父前一读为TEST/LOAD；不把该标签升级为真实读来源。B容量fixture显示三次denial、一次ALLOC及max_nodes=3，C复用reused=1/denials0/len2；没有对不同旧max_nodes做两值隔离，旧值与len读由源码确认，非该fixture因果对照。
- P1(c) CONDITIONAL PASS：日志与代码一致，tick3 TTL删除uid0、注入uid1仍存，next_tick4 capture、恢复后两臂t4/5，tick5删除uid1；报告明确投影相等和final payload SHA相等。PASS判定只要求投影与TTL，不把sha_equal列入ok，但本次日志为true。无原始checkpoint供独立复算；比较不含所有关系/缓存/别名，不能宣称任意全对象相等；注入未来born的节点不作自然可达见证。
- P1(d) CONDITIONAL PASS：日志8项为fresh、手工_stepping、step后、run后及真实失败tick（注入非法None导致TypeError）；失败后_ran=True,next_tick=0。异常类型和消息吻合守卫。不是PhaseObserverMixin五相回调逐次记录；未调用该Mixin。repr投影排除rng/step_fn/cache，factory恢复身份不等于独立状态比较。此前五相最后一次拒绝报告仍有效，完整逐次五相验收OPEN。不再因这一非关键覆盖遗留启动补证。
- 实际MRO日志与冻结14类链一致，P1(c)/(d) profile_record包含historical/reference false、配置、tape SHA；P1(b) MRO及Python版本有记录，但profile只标签、无每臂输入SHA，注入后的节点不是profile_record宣称的初始程序。证据限fixture运行报告。

## 4. C v1.2契约差异 PASS（限定静态研究契约）
独立解析C JSON，遍历全部对象中source.path，41阶段+435读写+4额外=480；对受审HEAD完整递归树逐项比对blob，0不一致。四额外引用：C5.alloc.node_constructor→Node.__init__（已回读12 slots及默认值）；C6.live_child三分析谓词target.live→Pool._instr_loop、local.runnable→MutationRevivalPool.instruction_order、local.slot_index→DataflowLeasePool._instr_loop，均CONDITIONAL_STATIC/analysis，不是直接源码读。后两者实际变量名称是runnable/order及循环uid，slot_index为分析抽象，不冒充源码局部变量。继承前轮冻结方法源码核验。MD旧表仍列旧增量blob，但§9明示取代冲突且权威JSON已re-pin，非实际身份错误。
逐项差异：
|项目|D裁决|依据|
|---|---|---|
|C0.init|PASS限摘要|明确MRO传递构造摘要非穷尽，UNKNOWN保留；不能据此删字段|
|C0.local|PASS|guards明确(n mod2187,bit_len)，读ch/local.n/local.b，原encode_char路径不删；historical范围|
|C3.invalid/C4.read/load/halt/C5.alloc/C6.write/C8.seal|PASS限静态摘要|old max_nodes与len(nodes)均列读，正常返回公共尾部、continue/skip亦执行，异常可截断；capacity仅len守卫；t/uid/target.uid输出及构造字段已补|
|C5.reuse/C4.next/branch|PASS|不进入下层Pool槽尾，仍保留外层实际观察/取指副作用；不可对所有UID无条件更新max_nodes|
|C6.live_child|PASS条件边|分析谓词独立，已live且后续合格槽才可能同拍传播；新出生不在预建队列，实际同拍消费及自然见证OPEN|
|C9.capture|PASS|not stepping AND not ran，非空run_id、类型/属性/Node/游标/编码检查；profile缓存可能在pool_state采集后物化|
|C9.restore|PASS|失败非原子，预检缓存与dict更新后检查；丢弃目标，fresh为调用约定，非历史认证|
|C9.delta|PASS限后缀|多组、ordinal、端点、行数、run_id、实际重建游标；新blob一致；N4边界准确|
其余前轮CONDITIONAL已实际逐项读取：C1.order标UID惰性t/rng；C2.batch补t/uid与baseline旁路；C2.explore补uid及短路；C2.entry补t/uid；C2.veto参数传入与恒False实际无读取分开；C3.fetch以传入pc为准且引用active_key传递依赖；C7.trace补pre/post reg、t/uid/arg并限定来源匹配不证明版本连续；C8.snapshot补t并排除SEAL前必然性；C9.exception标外置sink BaseException范围；C9.observe无直接写不等于外部回调无写，逐次拒绝OPEN。C3.slot/LocalFlow补t/uid。classification保留gen/parent_map/alloc_band/full_seen及累积计数作为Y_future_control，X_api/identity/惰性/UNKNOWN分账。direct_or_local仍为符号摘要，不是逐访问AST完备性；不将未列字段默认无消费者。B R3的观察分解前提及合法ptr/reg不变量维持。41项不再发现需阻止B开始研究的核心前提错误。

## 5. 校验器限用
实际读现行u1_phase_contract_validate.py及日志：比旧版改进字段引用缺失检查、定义正则、max_nodes AND len(nodes)、测试样本不锁死旧OPEN；14项报告OK。仍跳过stage引用及四附加项，缺symbol可continue，正则不能核验所属类；capture双否定检查未解析AND逻辑；restore关键词可能把相反语义误判；delta_evidence绑定生产/测试代码token而非运行日志或SHA。C0.local的充分性在guards，校验器只读字段名，可能假OPEN；C0.init summary及C9.restore非原子在side_effects，检查未读取该键，可假OPEN。未执行v1.2校验器，不能宣称其实际结果全绿或具体OPEN数。以人工本轮核验和受审日志为证据，STRUCTURAL_PASS不能作完整语义门禁。无需为使工具全绿改写正确契约。

## 6. 最终D建议
**联合差异审计完成；建议A限定验收并转B实际生产可达性/不变集研究。** P0前轮多组兼容BLOCKER关闭；C七项纠偏及re-pin通过限定语义审查；20/20证据SHA及480/480引用身份PASS。P1未覆盖、全局硬预算认证、日志未封存原始payload及启发式校验器保持CONDITIONAL/OPEN；旧预算违规不撤销。没有要求本轮再做新工程或自然实验的核心BLOCKER。B可继承冻结profile阶段契约及已验证恢复能力，以UNKNOWN和具体输出约束为前提构造可检验不变量；不得以此声称完整未来闭包、安全相对商、精确可达集、结构不可达或自然跨周期机制积累已成立。不要求消除全部非关键OPEN，不再开启文字/校验器循环。第8阶局部因果保持，第9阶未通过，第10阶未证。未改工程、B/C、CURRENT/HANDOFF、U1/L567；Draft PR #1不合并；最终裁决留A。
