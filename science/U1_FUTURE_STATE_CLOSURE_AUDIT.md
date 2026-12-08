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
