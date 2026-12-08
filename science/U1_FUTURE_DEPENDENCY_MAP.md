# U1 整体未来有效依赖结构图（C：机器与实验研究）

- 角色：C，机器与实验研究
- 输入提交：`249e58d79e217f556573dfbf11811fa1e5beeb45`
- 分支：`engineering/e1-e2-u1-matrix-contract`
- 冻结源码：`bases/U1/G14J/source/asm_core/`，G14-J source pin `510d1520f`，源清单 `bases/U1/G14J_source.sha`（96个源码文件）
- 继承：`AGENTS.md`、`CHARTER.md`、`CURRENT.md`、`engineering/audits/U1_E1_SOURCE_AUDIT.md`、`artifacts/NL54R6/HANDOFF.md` 及 NL54-R6 已审源码/账本结论。
- 方法边界：只读真实源码和已有材料；未运行机器、未重放、未做反事实、未修改U1。结论针对该 G14-J `BootstrapPool` 冻结执行路径，不自动推广到所有历史U1变体或实验子类。

## 0. 总结

U1不是“92格内存加一个程序解释器”这么简单。它的未来状态由四个相互耦合层构成：

1. **内容动力学层**：48格状态受单字符输入和状态律持续更新；这层也作用于已halt/fault但仍live的节点。
2. **控制与写入层**：门写先于ISA；程序带可被门写和父代自写改变；PC、ptr、reg及直接内存访问决定下一条指令、读写位置和数据来源。
3. **关系与保护层**：实际READ→成功程序子写形成copy_check；其消费结果可进入validated，实际取指形成leases，后续门写据此被拒绝或放行。
4. **生产与资源层**：ALLOC建立pending child；WRITE逐格填充；SEAL在92格无None时将子代变为live；TTL、容量、调度、复活和持久分配共同决定这些步骤是否有机会发生。

本轮最重要的结构认识：

- 真正影响未来的不是日志名称，而是被后续方法读取的动态状态：节点的`mem/pc/ptr/reg/child/live/halt/fault/born`、输入与时钟、`nextid`、容量/TTL/调度器状态、`reg_source`、`checked`、`validated`、`leases`及当前节点集合。
- `validated`不是保护本身；它必须与当前存在的pending child组成有效`active_key`，再经实际取指扩张leases，最后被门写路径查询，才产生执行约束。
- `copy_checks`、`trace`、`blocks`、`generic_writes`等并非一概无用；必须按具体消费者区分。部分日志的内容只供审计，部分日志的新增后缀会被消费并改变未来关系状态。
- 在`release_on_full=True`下，pending child满填后同一父子配对的直接保护立即失活；原`validated`与`leases`记录仍可能留在集合/字典中，但不等于仍活跃。
- 门写触发后返回“fired”不等于数值改变；保护拒写、同值提交、改值提交是三种不同结果。门写可改92格任一位置，且默认`gate_isa=simultaneous`，本拍ISA不会因门写而跳过。
- 目前可给出若干局部结构边界和充分条件候选，但还不能声称已经穷尽全部未来依赖或证明全机结构不可达。

## 1. 冻结执行身份、输入生成器与状态律

### 1.1 机器身份

本报告对应`BootstrapPool`路径。入口`asm_core/bootstrap.py`继承`DataflowLeasePool`；初始化默认机制配置包括：

|参数|该入口默认值|未来作用|
|---|---|---|
|scheduler|uid|决定节点指令次序|
|scheduler_seed|960096|shuffle调度时决定随机序列；uid调度不消费它|
|mode|repair|影响父节点WRITE(self)的值语义|
|arm|default3|使MutationRevival层启用门评估；不等于最终门算法|
|gate_isa|simultaneous|门写触发后仍执行本拍ISA|
|release_on_full|true|pending child满填时保护配对失活|
|completion_entry|true|程序变更可将已满填pending构造的休眠父节点重新定位到改变指令|
|exploration_entry|false|关闭另一种未完成构造/探索入口|
|local_next|true|启用局部NEXT指针语义|
|relative_flow|true|启用相对分支和跳转|
|normalize_operands|true|归一化WRITE与NEXT参数|
|boundary_flag|false|NEXT不写边界标记到reg|
|pair_only|false|采用普通取指保护路径|
|soft_failures|true|部分ISA fault可软恢复|
|persistent|true|pending child存在时重复ALLOC转为复用推进|
|protection|true|启用validated/leases门写保护|

容量、预算、TTL、初始48格状态、输入带及`input_law`由具体运行参数决定；不得只看profile名字就假设这些值相同。

### 1.2 两种输入律不能混为一谈

`BootstrapPool`有两个显式状态律入口：

- historical：`_bootstrap/state.py` + `_bootstrap/law.py` + `_bootstrap/input_domain.py`。
- widened：顶层`state.py` + `law.py` + `input_domain.py`。

共同点：每拍取一个Unicode单标量，编码为UTF-8整数`n`和字节位长`b=8×UTF8长度`；对每个live节点的48格状态执行一次状态转移。三段各14格，另有3格selector与3格rule；输出仍为48格。状态律不直接改44格程序带。

差异：
- historical只使用`n mod 3^7`与`b`，有效输入等价类为`sigma(ch)=(n mod 2187,b))。不同字符可落入同一等价类。
- widened按三段分别读取`n+q`的三个七位三进制窗口（位段0..6、7..13、14..20），减少历史截断；参数不同仍不保证可观察状态或出生结果不同。

输入来源：
- 显式`input_tape`：按全局tick索引取`tape[t]`，长度必须覆盖预算。
- 直接`Pool`未提供tape时使用`LETTERS[t % 4]`，即常量表`甲乙丙丁`。
- 但`BootstrapPool`在tape为None时会主动构造`乙丙丁甲`循环并传给父类；因此不能把直接Pool默认顺序误认为BootstrapPool默认顺序。
- 每拍同一输入字符供所有live节点使用；输入游标/tick与tape身份属于未来有效状态。

### 1.3 状态律实际调用路径

```text
BootstrapPool._step(t)
  -> FairPool._step(t)
     -> Pool._update_states(t)
        -> tape[t] / Bootstrap默认乙丙丁甲[t]
        -> step_fn(unpack(mem[0:48]), ch)
           -> historical或widened candidate_step
              -> 每段 local(...)
              -> selector/rule跨段混合
           -> flat(...)
        -> 写回每个live节点 mem[0:48]
```

`FairPool._step`先调用`_update_states`，再TTL删除，再进入调度/门写/ISA。状态律更新对象是当时live的节点；pending child（`live=False`）不更新。halt/fault节点只要仍live，48格状态仍持续演化，因此“停止ISA”不等于“整个节点冻结”。

## 2. 每拍真实顺序：门写先于ISA

本入口的`BootstrapPool._step`只做异常安全包装，实际父类`FairPool._step`执行：

1. 所有live节点状态律更新。
2. TTL扫描并删除满足`t-born >= ttl`的节点（包括pending节点；本拍状态律已先执行）。
3. 调用`instruction_order(t)`构造执行序列。
4. `MutationRevivalPool.instruction_order`先取得`FairPool.instruction_order`的UID/轮转/随机顺序，再对其中每个live节点调用门路径。
5. 所有节点门评估结束后，才把返回的runnable顺序交给`_instr_loop`执行ISA；因此本配置的门写阶段整体位于该拍ISA扫描之前。
6. ISA扫描按返回顺序逐节点处理；观察/关系包装器在每个节点指令前后处理取指和成功写入来源。
7. `CyclicConstructionPool._step`在内层tick后记录满填快照；`Pool`/父类代码还维护事件与父图元数据。

门路径真实调用：

```text
MutationRevivalPool.instruction_order
  -> self._gate_node
     -> ExplorationEntryPool._gate_node
        -> CompletionEntryPool._gate_node
           -> ValidatedCopyLeases._gate_node
              -> super()._gate_node
                 -> DistributedGatePool._gate_node   [实际覆盖]
  -> 如程序带发生改值且节点原本halt/fault/PC非法：清fault/halt，PC归一
  -> gate_isa=simultaneous时仍纳入ISA序列
```

关键MRO纠偏：虽然配置`arm=default3`，实际`_gate_node`由`DistributedGatePool`覆盖`GatedPool`版本。故本路径不是只检查状态格7..9为零的旧arm规则。真实门规则为：

- 对更新后的`mem[:48]`计算SHA256；
- digest前8字节整数模27为0时触发；
- 接下来8字节整数模92选择目标地址；
- 再接下来8字节整数模3选择写值；
- 地址范围是整个`mem[0:92]`，可命中内容带或程序带；
- `ValidatedCopyLeases`先检查当前保护关系，若目标在已租用指令格且拟写值与旧值不同，则拒写并返回False；否则进入DistributedGate实际写入；
- DistributedGate即使提交同值，也记录触发；其返回True表示门已触发，不代表内容一定改变。

`GatedPool`的`gate_isa=simultaneous`决定触发后仍执行ISA；只有显式exclusive才跳过该节点ISA。当前Bootstrap默认simultaneous。

## 3. PC、ptr、reg_source与直接内存访问

### 3.1 取指及参数归一化

程序带为`mem[48:92]`，11条指令，每条4格。PC为0..10；原始四格`(a,b,c,d)`解码为`op=3a+b,arg=3c+d`。

实际取指先经过`_fetch_code`的MRO包装：
- `DataflowLeasePool._fetch_code`在`pair_only=False`时向下调用；
- `LocalFlowPool._fetch_code`在`normalize_operands=True`时，将WRITE参数归一为`arg % 2`，NEXT参数归一为`(0,2,3)[arg % 3]`；
- `ValidatedCopyLeases._fetch_code`在当前`active_key`有效且protection开启时，将本次取指四个程序地址加入对应lease集合；
- 最终返回该PC的四格原始程序字（归一化只改解码参数，不改内存字）。

### 3.2 ISA实际端口

|操作|实际作用|未来依赖|
|---|---|---|
|ALLOC (op0)|容量允许且当前没有persistent复用拦截时分配92格None的pending child，设置父节点child、nextid、parent_map|节点集合、容量、nextid、父节点|
|READ (op1)|从本节点mem[ptr]读值到reg；ptr越界fault|ptr、mem、reg|
|WRITE (op2)|arg归一为0=写child、1=写自身；要求ptr<92且reg非None|ptr、reg、child、mem、mode|
|NEXT (op3)|归一为三种模式：ptr+1并局部环绕；按mem[0..4]计算新ptr；ptr=0|程序、ptr、mem[0..4]|
|SEAL (op4)|child存在且92格均非None时，将child.live置True、born设为当前tick并发BIRTH|child、完整内存、live、节点状态|
|HALT (op5)|设置halt；若child已live则删除父节点并记RECLAIM|halt、child、nodes|
|TEST/LOAD (op6)|arg<=7时直接读本节点mem[arg]，否则读mem[ptr]，结果进reg|直接地址/ptr、mem、reg|
|branch (op7)|reg==0时分支|reg、PC、arg|
|jump (op8)|改变PC|PC、arg|

在`relative_flow=True`下，op7命中时PC=(PC+1+arg)%11，否则PC=(PC+1)%11；op8为PC=(PC+1+arg)%11。基础Pool的绝对分支/跳转语义被LocalFlow覆盖。

在`local_next=True`下，NEXT arg0令ptr=(ptr+1)%92且PC=(PC+1)%11；arg2令ptr=(mem[0]+3mem[1]+9mem[2]+27mem[3]+81mem[4])%92；arg3令ptr=0。边界模式`wrap_missing`默认关闭；即使关闭，local_next arg0自身仍是92格环绕。

直接内存读取不止READ：
- `Pool._instr_loop`的TEST/LOAD可直接读地址0..7，或读ptr。
- NEXT arg2直接读取mem[0..4]形成三进制地址。
- 状态律直接读写48格状态。
- 门写直接读48格哈希输入并可写92格任意地址。
- 取指/动态入口检查直接读程序带。
因此任何只扫描READ指令或只扫描`mem[ptr]`的依赖分析都不完整。

### 3.3 reg_source是未来有效状态

`TraceCombined.observe`在指令执行前保存当前`reg`和已有`reg_source`；若本条是READ/LOAD，执行后将`reg_source[uid]`更新为`(tick,op,pc,ptr,value)`。当本条WRITE成功产生程序带provenance时，copy_check使用WRITE前保存的source，判断：

- source存在；
- source.op==1（必须是READ，不是TEST/LOAD）；
- source.ptr等于本次WRITE的ptr；
- source.value等于WRITE前的reg；
- writer!=recipient。

因此READ来源记录不是纯审计字段：其当前值会被后续WRITE读取并决定是否产生`actual_read=True`。它不是要求紧邻上一拍的时间窗口；若期间没有新的READ/LOAD覆盖source且reg仍匹配，较早READ仍可能被消费。此条件只对成功程序带写入生成copy_check；不能把普通内容写或TEST/LOAD当作同一验证关系。

## 4. validated、leases与关系状态

### 4.1 实际形成路径

```text
READ(op1) -> reg + reg_source[uid]
  -> 后续成功WRITE(child)，且ptr/value与来源相符、目标在程序带
     -> Pool.provenance追加
     -> TraceCombined据新增provenance追加copy_checks
        -> ValidatedCopyLeases消费copy_checks[checked:]
           -> actual_read && writer!=recipient
              -> validated.add((writer,recipient))
           -> checked前移
```

`validated`是父子UID配对集合。它不是任意读取、不是复制次数，也不是直接保护地址集合。

### 4.2 激活、取指扩张与门写约束

```text
active_key(parent)
  = (parent.uid,parent.child) 当且仅当：
    pair在validated中 && child当前存在 && child尚未live
  -> _fetch_code(parent,pc)
     -> leases[pair]加入该PC的4个程序地址
  -> 后续门阶段 _gate_node(parent)
     -> active_key仍有效
     -> SHA门触发
     -> 目标地址属于leases[pair]
     -> 新值与旧值不同
     -> 拒绝本次门写
```

关键限定：
- `validated`记录本身不等于当前活性。父节点child指针、child是否仍在nodes中、child是否pending均参与active_key。
- `leases`只在真实取指时按PC四格扩张；不是预先保护整条程序带。
- 保护只针对门写，不阻止ISA自身写入、其他写通道或内容变化。
- 同值门写不被拒绝，因为不会改变已租用字。
- `release_on_full=True`时，child的92格全部非None，`CyclicConstructionPool.active_key`返回None；保护在满填时释放，不必等到SEAL/BIRTH。
- child满填后原生ISA/门写只写trit，不把格子恢复成None；其后若SEAL或TTL终止该pending child，同一配对也不会重新变成有效active_key。UID由nextid单调增加，不复用。

### 4.3 pair_only与本轮适用边界

当前Bootstrap默认`pair_only=False`。DataflowLeasePool的`pair_only=True`分支会使用另一套_fetch_code归一化路径，并在copy_check消费后按来源PC/写入PC扩张leases；它不是本报告当前冻结profile的执行分支。不可把该变体与默认分支混写成一条物理路径。

## 5. ALLOC、WRITE、SEAL与生产资源

### 5.1 ALLOC及持久复用

普通ALLOC要求`len(nodes)<capacity`。容量计数包括live节点、halt/fault节点和pending child。成功后：
- `nextid`递增；
- 新Node有92个None，live=False；
- 父节点child指向新UID；
- child的born初始为ALLOC拍；
- parent_map记录父UID、创始者和谱系深度。

`persistent=True`增加一条特殊路径：如果父节点已有同UID的pending child、child.parent仍是该父、父节点当前指令原始解码op为ALLOC，则不再次创建节点，而是PC前进、reused及allocation_attempts计数增加。它使重复ALLOC成为持久构造过程的推进，不等于重复出生。该分支使用原始decode_instruction，不经过LocalFlow的操作数归一化；本例只检查op0，因此不影响op识别。

### 5.2 WRITE与填充

WRITE(child)要求有效ptr、reg非None、child UID存在；将reg写入child.mem[ptr]。可以是首次填孔、同值覆盖或改值覆盖，三者都属于成功写入，但只有首次填孔增加非None覆盖率。父代WRITE(self)在mode=repair下写reg；mode=disabled下保持旧值；wrong_value下写(reg+1)%3。所有成功程序带写入可追加provenance，内容带写入不经此程序复制检查路径。

### 5.3 SEAL/BIRTH守卫

SEAL要求父节点child存在且child.mem的92格全部非None。通过后child.live=True、born=t并发BIRTH。守卫不检查：
- 内容是否来自父代；
- 程序是否被真实执行过；
- 是否具有validated关系；
- 是否每格都发生改值；
- 是否存在某种特定程序结构。

所以满填是出生的必要条件，但不是功能有效性的充分条件。满填和出生是两个时钟：最后一格填入后，父节点仍需实际执行SEAL。

### 5.4 资源、TTL与调度

- TTL在状态律更新之后、门写/ISA之前检查；`t-born>=ttl`即删除节点，代码没有只对live节点过滤，因此pending child也可能被移除。
- ALLOC时born=t；SEAL成功时born重置为出生拍。
- 容量检查使用`len(nodes)`，pending与休眠节点都会占槽。
- UID调度按排序UID；round_robin使用tick偏移；shuffle每次调用消耗rng并改变后续顺序。Bootstrap默认uid，故该profile不消费shuffle RNG。
- 软失败：DataflowLeasePool在符合资格的节点本条指令造成fault后清除fault并令PC=(旧PC+1)%11；失败操作没有完成其端口效果。它不能恢复halt。
- 复活：MutationRevivalPool在门阶段检测程序带是否改值；原节点若halt/fault/PC非法且程序实际变化，则清halt/fault并令PC归一。仅内容改值不能触发此复活。
- CompletionEntry可在pending child已满时将休眠父节点PC移到程序首次改值指令；ExplorationEntry在未处于validated未满构造时提供另一入口，但本profile默认关闭。
- HALT后若child已live，父节点会被删除；TTL也可删除节点。节点删除会释放capacity，但不会自动清理validated/leases等历史集合。

## 6. 完整MRO与方法覆盖审计

### 6.1 精确继承链

本冻结入口的实际链（不含object）：

```text
BootstrapPool
→ DataflowLeasePool
→ LocalFlowPool
→ ExplorationEntryPool
→ CompletionEntryPool
→ CyclicConstructionPool
→ ValidatedCopyLeases
→ TraceCombined
→ CombinedPool
→ MutationRevivalPool
→ DistributedGatePool
→ GatedPool
→ FairPool
→ Pool
```

这条链说明不能只读Pool或GatedPool基类。尤其：
- `MutationRevivalPool.instruction_order`直接调用FairPool.instruction_order并自行先做gate，绕过GatedPool.instruction_order的旧arm触发实现。
- `DistributedGatePool._gate_node`覆盖GatedPool._gate_node。
- `ValidatedCopyLeases`、CompletionEntry、ExplorationEntry层在门写前后包装真实门调用。
- `DataflowLeasePool`、LocalFlow、CyclicConstruction、ValidatedCopyLeases、TraceCombined、CombinedPool逐层包装ISA扫描；但LocalFlow和Combined可在外层截获指令，故Trace并非完整ISA轨迹。
- `FairPool._step`覆盖Pool._step；BootstrapPool._step只包异常安全并调用该实现。

### 6.2 本profile关键覆盖点

|方法|实际覆盖/调用者|真实作用|
|---|---|---|
|_step|BootstrapPool → FairPool|异常安全；状态律、TTL、执行序列|
|instruction_order|MutationRevivalPool；内部调用FairPool|门阶段、休眠节点程序改值复活、ISA runnable筛选|
|_gate_node|ExplorationEntry → CompletionEntry → ValidatedCopyLeases → DistributedGatePool|休眠入口、关系保护、SHA门写|
|_fetch_code|DataflowLeasePool → LocalFlowPool → ValidatedCopyLeases|参数归一、真实取指lease扩张|
|_instr_loop|DataflowLeasePool → LocalFlowPool → CyclicConstruction → ValidatedCopyLeases → TraceCombined → CombinedPool → Pool|软失败、局部控制流、填充边界、关系消费、来源跟踪、persistent ALLOC、基础ISA；LocalFlow与Combined的提前截获会绕过下层Trace/Pool|
|active_key|CyclicConstructionPool → ValidatedCopyLeases|满填释放与父子配对活性|
|_veto_gate|GatedPool默认False；实验Probe子类可覆盖|当前冻结基础路径无额外拒写策略；实验包装不能反推基础物理|

### 6.3 动态消费者与未扫描范围

本报告以静态源码调用链及既有MRO审计为基础。实验Probe、FollowProbe、DriftProbe可在子类覆盖方法（例如`_veto_gate`、读取/记录钩子），其观察/诊断逻辑不属于冻结BootstrapPool物理本身。不能把某个Probe的MRO或日志字段当作所有运行的统一物理。

## 7. 未来有效状态与仅历史记录：按消费者分类

### 7.1 已识别的未来有效状态

|状态/对象|未来消费者|影响方式|
|---|---|---|
|每个Node.mem[0:48]|下一拍状态律、SHA门、READ/LOAD、NEXT地址、分支输入|改变内容动力学、门目标、数据与控制|
|Node.mem[48:92]|取指、门写、self-write、程序变更入口、SEAL出生产物|改变指令、控制路径、后继程序|
|pc|取指位置、门记录、分支/跳转、复活入口|决定下一条指令|
|ptr|READ/WRITE地址、NEXT|决定读写位置|
|reg|WRITE值、branch条件|决定写入内容与控制分支|
|child/live/born/parent/gen|ALLOC复用、active_key、WRITE(child)、SEAL、TTL、谱系|决定生产目标、关系活性、资源生命周期|
|halt/fault|ISA资格、门复活、软失败|决定是否执行；fault可软恢复，halt需程序改值复活|
|nodes/nextid/capacity|ALLOC、UID唯一性、调度|决定资源槽与后继身份|
|input_tape/tick/step_fn|状态律下一次输入|决定所有live节点内容更新|
|ttl/budget/mode/调度器/RNG|删除、终止、写值、执行次序|改变可用资源和未来执行序列|
|reg_source[uid]|TraceCombined后续成功程序WRITE|判定真实READ来源与actual_read|
|checked|ValidatedCopyLeases下一次消费的copy_checks起点|决定哪些新检查被消费|
|validated|active_key、入口判断|决定父子事务是否具备保护资格|
|leases|ValidatedCopyLeases门写查询|决定目标程序格是否拒绝改值|
|父节点当前指令/子节点孔位|persistent ALLOC、WRITE、SEAL|决定是否复用、填孔和出生|

### 7.2 历史记录、观察记录或统计量

|记录|当前真实消费者|分类|
|---|---|---|
|events|当前Bootstrap路径没有冻结执行方法读取；外部世界指纹/分析读取|纯事件历史/外部审计记录。注意Pool._step中的reconciliation在本MRO被FairPool._step覆盖且未调用，不能误算为活动消费者|
|provenance|TraceCombined用追加前后长度提取本拍新程序写，生成copy_checks|记录内容被增量消费；旧内容不直接再次参与物理，长度/新增后缀有用途|
|copy_checks|ValidatedCopyLeases读取`copy_checks[checked:]`|未消费后缀是未来有效输入；已消费前缀在checked推进后主要是历史证据|
|trace|无冻结执行方法读取|部分ISA历史观察账本；不包含LocalFlow直接执行的NEXT/branch/jump，也不包含Combined直接复用的ALLOC|
|blocks|无冻结执行方法读取|保护拒写审计记录|
|generic_writes|长度作为门veto ordinal；记录内容供审计|在当前默认veto恒False时，内容不是物理输入；长度仍传给可覆盖hook|
|generic_triggers/changed/program_changes/skipped_isa|无后续物理判断读取|统计量|
|selfwrites_all/seal_band/removed/branches/flow_events/soft_events/revivals/entries/exploration_entries/wraps/full_snapshots|无冻结转移规则读取|事件/诊断/归档记录|
|alloc_band/full_seen|仅用于满填快照、出生时比较及避免重复快照|观察辅助状态，不影响出生/执行|
|active_steps/denials/faults/max_nodes/reused|统计或报告；reused计数随persistent分支变化但不被读取作决策|非控制性统计|
|parent_map|ALLOC时读取父代谱系元数据并生成后继元数据|未来元数据依赖；不参与ISA、门写或状态律|
|founders|初始化/报告元数据|不参与运行中的规则判断|

重要限定：append-only日志不自动等于“纯历史”。`provenance`新后缀会触发copy_checks；`copy_checks`未消费后缀会进入validated。当前Bootstrap路径中`events`没有冻结执行消费者；Pool._step的事件回填代码被FairPool._step覆盖绕过。正确分类单位是“字段/游标/新增后缀及其调用点”，不是整个Python容器名称。

## 8. 真实源码依赖图

### 8.1 总体转移图

```mermaid
flowchart TD
  I[输入字符 / tape游标 / tick] --> L[48格状态律]
  S[节点48格内容] --> L
  L --> S1[更新后的48格]
  S1 --> H[SHA256门触发]
  H --> V[validated + pending child判断]
  V --> Q[leases查询 / 门写拒绝或提交]
  Q --> M[92格内存可能改变]
  M --> R[程序改值复活/入口定位]
  M --> F[取指PC与参数归一]
  F --> C[PC/ptr/reg及直接内存访问]
  C --> D[READ/LOAD来源与reg_source]
  D --> W[WRITE child/self]
  W --> P[provenance新增程序写]
  P --> T[copy_checks]
  T --> X[checked消费]
  X --> Y[validated父子配对]
  Y --> Z[下一拍active_key]
  C --> A[ALLOC / persistent复用]
  A --> N[pending child 92格None]
  W --> N
  N --> G{92格均非None?}
  G -->|是| E[SEAL]
  E --> B[BIRTH / child变live]
  G -->|否| N
  TTL[TTL / 容量 / HALT / 调度] --> A
  TTL --> C
  B --> L
```

此图是源码调用依赖，不表示所有边每条自然轨迹都激活，也不表示输入/门写/ISA之间独立。

### 8.2 调用链绑定

|关系边|源码路径|边的含义|
|---|---|---|
|输入→状态|bootstrap.py → _bootstrap/state.py 或顶层state.py → law.py → input_domain.py|选择字符及状态律实际实现|
|状态→门写|fairpool.py:_step → mutation_revival.py:instruction_order → distributed_gate.py:_gate_node|状态律先更新，门对48格哈希并写92格|
|门写→复活/ISA|mutation_revival.py:instruction_order → completion_entry.py / exploration_entry.py → validated_copy_leases.py → distributed_gate.py|程序带改值可定位/复活，simultaneous下仍执行ISA|
|PC/取指→保护|local_flow.py:_fetch_code → validated_copy_leases.py:_fetch_code → active_key|归一操作数并在实际取指时扩张leases|
|READ→来源|pool.py:_instr_loop → verify_transfer.py:observe|READ/LOAD更新reg，Trace保存reg_source|
|来源→copy_check|pool.py程序带成功WRITE → provenance → verify_transfer.py|只有满足前次READ同ptr/value条件才actual_read|
|copy_check→validated|validated_copy_leases.py:_instr_loop|消费checked之后的新增检查|
|validated→lease/veto|validated_copy_leases.py:active_key/_fetch_code/_gate_node|当前父子pending配对才有保护；取指地址集合限制门写|
|ALLOC→pending|combined_trial.py:_instr_loop / pool.py:_instr_loop|持久复用或实际创建pending child|
|WRITE→填孔|pool.py:_instr_loop|父节点reg写入child.mem[ptr]|
|满填→保护释放|cyclic_construction.py:active_key|release_on_full时active_key变None|
|满填→出生|pool.py:_instr_loop op4|SEAL守卫通过后live=True、born=t、BIRTH事件|
|资源→未来机会|fairpool.py:_step/instruction_order + pool.py:ALLOC/HALT|TTL、capacity、调度和删除改变后续可用执行机会|

## 9. 已证明的结构边界

以下是源码层可直接证明的局部性质，不是全输入可达性定理：

1. **pending child不参与状态律**：状态更新只遍历live节点；pending child的None格不会被状态律填充。
2. **出生需要完整92格**：SEAL检查child存在且每格非None；没有宿主自动填孔。
3. **ALLOC与BIRTH分离**：ALLOC创建pending child，只有后续成功填充并SEAL才出生。
4. **READ/WRITE依赖当前节点寄存器和指针**：READ从父节点mem[ptr]取值；WRITE(child)把reg写到child.mem[ptr]。
5. **程序/内容都可被门写命中**：DistributedGate目标地址对92格取模，不局限于内容带。
6. **门写在ISA之前且simultaneous不跳过ISA**：当前入口的MutationRevival先生成runnable顺序并执行门，再运行ISA扫描。
7. **只有实际程序带写入才形成copy_check输入**：provenance在ptr>=48时产生；actual_read还要求前一保存来源是READ且ptr/value匹配。
8. **validated并不等于当前活性**：active_key还要求当前child存在且未live。
9. **满填释放同一配对的直接保护**：release_on_full时满填即返回None；原生写通道不会把非None格写回None；UID不复用。
10. **休眠节点不是完全静止**：live的halt/fault节点仍接受状态律和门评估；程序改值可复活，内容改值不能触发MutationRevival的程序变更判据。
11. **容量包含pending节点**：len(nodes)参与ALLOC准入，pending和休眠节点占用容量；TTL删除或HALT reclaim才可能释放槽位。
12. **历史关系记录可保留但失去直接执行效力**：validated/leases可残留；若active_key不成立，残留本身不再阻止门写。

## 10. 结构不可达的充分条件候选

本节是从源码结构提炼的候选证明模板，尚未对U1全部状态空间证明。

### C1：全局无后继生产的封闭死状态

若某状态集合K满足：
- K中没有pending child能在未来达到92格完整；
- 所有live节点均不能通过任何未来可达PC/寄存器/ptr状态成功执行ALLOC、有效WRITE(child)或SEAL；
- 所有允许输入下的状态律与门写都不能使节点离开上述控制/数据不变量（包括不能程序改值复活或改变可达指令）；
- 没有外部节点注入，UID/调度不会产生新的可执行节点；

且K对每个允许输入字符和每个可能门写结果正向封闭，则从K出发未来BIRTH不可达。

这是一个可证明的充分条件模板。关键难点是“所有允许输入及所有可达门写下正向封闭”，不能由一段有限轨迹无出生推出。

### C2：无有效子写的局部充分条件

对一个固定父子事务，若能证明未来所有可达状态下，父节点都不能同时满足：
- live且该拍能执行；
- 有合法ptr；
- reg非None；
- 取指的有效解码是WRITE(child)；
- child仍存在且可写；

则该事务不可能再增加任何子代格内容。若child仍有孔，且没有其他写者/写通道能填孔，则该child不能SEAL出生。

注意：必须排除门写对程序带的改变、软失败推进、CompletionEntry/MutationRevival复活、其他节点写入和已有寄存器残留；仅证明当前PC不是WRITE不够。

### C3：无新分配的资源充分条件

若`len(nodes)>=capacity`在所有未来可达状态中保持，且没有TTL删除、HALT reclaim或其他删除路径，则普通ALLOC不能成功。该条件单独不排除已有pending child继续填充并SEAL，因此只能证明“无新pending child”，不能单独证明“无新出生”。

### C4：特定保护配对永久失活的充分条件

对固定UID对(parent,child)，若：
- child已满填，且`release_on_full=True`；
- 原生写通道不会将非None写回None；
- child不会被移除后以相同UID重建（nextid单调）；

则该配对的`active_key`永远不再成立，原leases不能再通过该配对触发直接门写保护。

这只证明“同一配对的直接保护不可再激活”，不证明父代历史影响、程序角色或材料因果完全消失。

## 11. 尚未闭合的依赖与审计缺口

1. **全域控制流可达性**：需要把PC、ptr、reg、mem、输入律、门写和复活组合成状态空间分析；本轮没有证明任意状态下可达PC集合。
2. **全部动态消费者闭包**：本轮已核对冻结MRO主路径及其关键字段消费者，但尚未对96文件中所有实验子类、动态猴补丁、所有外部调用者作全仓库形式化调用图。实验Probe必须按各自MRO单独审查。
3. **输入域与状态律联合可达性**：历史/宽输入律的字符类、48格状态与门SHA触发之间的可达约束尚未联合求解；不能把名义1/27触发率当作每个状态下的保证。
4. **程序写入来源完整性**：门写、父自写、子写、状态律、实验子类覆写及其他直接mem下标写入需逐个运行路径闭包；当前报告识别核心物理通道，不宣称96文件所有mem访问都穷尽。另一个重要观察边界：`TraceCombined.observe`不是全指令观察器。LocalFlow对op3/op7/op8直接执行并只写flow_events；Combined对persistent ALLOC直接推进并只增加reused/active_steps/allocation_attempts；这些路径不会形成同样的trace记录。对于进入Trace的普通ISA指令，Trace在执行前取指一次，Pool实际执行时又通过_fetch_code取指；lease集合为set，重复加入幂等，但取指账本/包装调用次数不能直接当作实际ISA条数。
5. **保护之外的关系/记忆**：`reg_source`、`copy_checks`游标、`validated`、`leases`已识别；未来是否存在其他子类将历史记录、parent_map或外部输入缓存用于规则决策，需要绑定其具体MRO。
6. **完整状态检查点**：单独92格矩阵不是完整状态。至少需纳入节点执行寄存器、live/child/时间、输入身份与游标、调度RNG、资源参数、未来有效关系及必要的未消费日志后缀/游标。
7. **状态律版本**：historical与widened实现不同；同一输入字符串在两律下不能假定同一轨迹。每条自然证据必须绑定`input_law`、step_fn、tape SHA、source pin和配置。
8. **门与ISA的全局时序**：本profile中所有门评估先于ISA扫描；更换为其他类或exclusive profile后需重新核对，不得跨配置沿用。

## 12. 科学增量与结论边界

本轮把U1从“指令和关系列表”推进到一张有真实方法调用路径的未来依赖图，并区分了：
- 内容动力学输入；
- 程序/控制状态；
- 实际数据来源与加工；
- 关系状态的形成、激活、失活；
- 资源与生产守卫；
- 历史记录与未来消费者。

最重要的纠偏是：**一条关系是否存在，取决于它是否沿着完整调用链进入未来转移；一个日志是否有价值，取决于其未消费部分是否被未来方法读取。**

本轮没有证明U1整体可达集合、没有证明全局不可达，也没有证明9b持续递归积累。R6既有单次保护对本周期生产的局部因果阳性仍保持其原有边界；不能用这张静态依赖图升级为跨周期功能积累。

下一步若A批准，B最有价值的工作不是抽象扩展所有数学，而是基于本图选择一个严格定义的未来有效状态闭包，形式化C1/C2/C4的条件并审查反例；随后D独立核验源码覆盖与证明条件。当前C的源码结构分析交付到此为止。
