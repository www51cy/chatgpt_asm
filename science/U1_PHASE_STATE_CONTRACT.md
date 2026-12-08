# U1 阶段化机器状态读集、写集、守卫与输出契约

- 角色：C · 机器与实验研究
- 任务：U1阶段化机器状态读集、写集、守卫与输出契约
- 输入HEAD：`70c4bd567d61bb1b0eabc205a88e86d8415970f0`
- 分支：`engineering/e1-e2-u1-matrix-contract`（Draft PR #1，main未合并）
- 冻结对象：G14-J `historical-bootstrap-path-b`，source pin `510d1520f`
- 关键继承：`science/U1_FUTURE_DEPENDENCY_MAP.md`；`mathematics/NL54_R6_EFFECTIVE_RELATION_LIFECYCLE.md`；`engineering/interfaces/CSV_MATRIX_CONTRACT.md`；`engineering/interfaces/checkpoint.py`；`engineering/interfaces/incremental_checkpoint.py`；`engineering/observation/phase_observer.py`；`artifacts/NL54R6/HANDOFF.md`。
- 边界：仅冻结源码与已有证据分析；未运行机器、未重放、未做反事实、未修改U1。观察/检查点代码是工程适配器，不属于U1物理规则。

## 0. 契约目的与语义

将机器每个阶段表示为：

`C_i = (R_i, W_i, G_i, O_i, S_i, Pi_i)`

|分量|含义|
|---|---|
|R|读集：本阶段直接读取及经真实调用链间接读取的状态|
|W|写集：本阶段可能修改的节点字段、内存、关系或运行态字段|
|G|守卫：进入/提交该阶段操作必须满足的条件|
|O|输出：机器状态输出与可观察输出分开列出|
|S|副作用：资源、调度、关系、生命周期、计数器和日志影响|
|Pi|实际源码调用路径，按当前冻结入口的MRO解释|

### 0.1 状态域

- 每节点 `Node`：`uid,parent,gen,mem[0:92],born,live,pc,ptr,reg,child,halt,fault`。
- 内存：`mem[0:48]` 为状态律区，`mem[48:92]` 为11条×4格程序区；pending child允许None。
- 全局运行态：`nodes,nextid,capacity,budget,ttl,mode,scheduler,rng,input_tape,_next_tick,_ran,_stepping,step_fn`及profile配置。
- 动态关系：`reg_source,copy_checks,checked,validated,leases`；其中日志后缀与消费游标必须分别建模。
- 运行账本：`events,provenance,trace,blocks,generic_writes,removed,revivals,entries,flow_events,soft_events,full_snapshots`等。
- 外部输入身份：完整输入tape、输入律/step function身份、source pin、Python/类/MRO身份。

### 0.2 状态读写符号

`N`为节点集合；`u`为当前UID；`v=u.child`为当前child指针目标；`M_u[a]`为节点内存格；`P_u`、`Q_u)、`R_u`分别为PC、ptr、reg。集合/字典操作按原生对象语义处理；写集列出“可能改变”，不表示每次必然改变。

### 0.3 固定profile

|配置|冻结入口值|
|---|---|
|input_law|historical|
|默认输入|BootstrapPool显式构造的`乙丙丁甲`循环；非Pool的`甲乙丙丁`回退|
|scheduler / seed|uid / 960096|
|capacity / ttl / budget|构造参数；默认3 / 20000 / 60000|
|mode|repair|
|arm / gate_isa|default3 / simultaneous|
|protection / pair_only|true / false|
|release_on_full|true|
|completion_entry / exploration_entry|true / false|
|local_next / relative_flow / normalize_operands|true / true / true|
|boundary_flag / wrap_missing|false / false|
|soft_failures / persistent|true / true|

重要：`arm=default3`不代表本路径执行GatedPool的旧触发公式。实际门方法由MRO中的`DistributedGatePool._gate_node`覆盖，使用48格SHA256分段规则。

## 1. 阶段总览与全局顺序

每个成功完成的tick按以下边界组织：

|序号|阶段|边界|主要职责|
|---:|---|---|---|
|0|输入解析/状态律|post_state_law|取当前tick字符并更新所有live节点48格|
|1|TTL与删除|post_ttl|移除到期节点，释放容量|
|2|门写/入口/复活|post_gate|按调度顺序对节点执行门评估、保护拒写和程序变化入口|
|3|逐UID ISA及关系消费|post_ISA|按runnable顺序处理指令；每UID可能经多层包装/提前截获|
|4|拍末构造观察|post_tick|执行CyclicConstruction拍末快照，再由只读observer输出边界|

源码主顺序：

```text
BootstrapPool._step
  -> FairPool._step
       -> _update_states
       -> TTL removal
       -> instruction_order
            -> FairPool.instruction_order
            -> MutationRevivalPool gate loop (all scheduled UIDs)
                 -> ExplorationEntry._gate_node
                 -> CompletionEntry._gate_node
                 -> ValidatedCopyLeases._gate_node
                 -> DistributedGatePool._gate_node
       -> _instr_loop(runnable)
            -> DataflowLeasePool (per UID)
            -> LocalFlowPool (per UID; intercept NEXT/branch/jump)
            -> CyclicConstructionPool (per UID; optional boundary wrap)
            -> ValidatedCopyLeases (consume new copy_checks)
            -> TraceCombined (observe yielded UIDs)
            -> CombinedPool (persistent ALLOC intercept)
            -> MutationRevival / DistributedGate / Gated / Fair / Pool ISA
  -> CyclicConstructionPool._step (full snapshots)
  -> PhaseObserverMixin post_tick callback (observer subclass only)
```

实际MRO：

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

**顺序限定：**所有节点门阶段先于ISA扫描；门写与ISA是同拍前后阶段，不是同一原子指令。当前simultaneous配置下门触发不跳过本拍ISA。ISA阶段按包装器逐UID委派，关系消费也在对应的内层调用返回后进行；不能把它粗化成“所有ISA执行完后才验证关系”。

## 2. 阶段契约

### C0 — 输入解析与48格状态律

**调用路径**

`BootstrapPool.__init__ → _LAWS["historical"] → FairPool/Pool`；每拍 `FairPool._step → Pool._update_states → step_fn(unpack(mem[:48]), ch) → flat`。historical具体为`_bootstrap/state.py:candidate_step → _bootstrap/law.py:local → _bootstrap/input_domain.py:char_params`。

|项目|契约|
|---|---|
|R|输入tape[t]；`_next_tick`/tick；step_fn身份；每个live节点的48格；状态律内部三段、selector、rule依赖|
|W|仅每个live节点的`mem[0:48]`|
|G|输入必须为单Unicode标量且可UTF-8编码；tape长度覆盖当前tick；状态48格为三态值；节点live|
|O|更新后的48格状态；输入字符/编码可由inputs.csv重建|
|S|改变后续SHA门触发、READ/LOAD/NEXT地址及控制相关内容；不直接改变程序44格；pending child不更新|
|Pi|见上方调用路径|

历史输入律把`n mod 3^7`与UTF-8字节长度作为输入参数；不能将widened律的21位三进制窗口混入本契约。BootstrapPool在tape未提供时先构造`乙丙丁甲`循环；直接Pool的无tape回退才是`LETTERS="甲乙丙丁"`。

### C1 — TTL、节点删除与调度序列生成

**调用路径**

`FairPool._step → ttl loop → FairPool.instruction_order`；uid调度为sorted(nodes)。

|项目|契约|
|---|---|
|R|tick、ttl、每节点born、nodes键；调度模式；shuffle时rng状态；round_robin时tick与当前UID列表|
|W|TTL阶段从`nodes`删除到期UID并向`removed`追加记录；shuffle可能推进rng；输出执行顺序列表|
|G|ttl非None且`tick-born >= ttl`时删除；ttl=None则不删除；scheduler必须是uid/round_robin/shuffle之一|
|O|TTL后节点集合；当拍候选UID顺序|
|S|删除释放capacity；不会自动清理`validated`、`leases`、`reg_source`、`parent_map`等关联历史；child指针可能变为悬空；调度影响后续顺序|
|Pi|`FairPool._step`先状态律、后TTL、再调用`instruction_order`；`FairPool.instruction_order`实现三种调度|

当前profile使用uid，不消耗shuffle RNG；但检查点契约仍保留RNG状态，不能把本profile事实推广到其他调度配置。TTL遍历live与pending节点，不只删除live节点。ALLOC时born设为分配tick；SEAL时born重置为出生tick。

### C2 — 门写、保护拒写、入口定位与复活

**调用路径**

`MutationRevivalPool.instruction_order → self._gate_node`；实际嵌套：
`ExplorationEntryPool → CompletionEntryPool → ValidatedCopyLeases → DistributedGatePool`。

|项目|契约|
|---|---|
|R|节点live/halt/fault/pc；完整程序带快照；48格状态；SHA256；候选地址/值；validated、当前child、child是否存在/live/是否满填、leases；配置protection、entry开关|
|W|门命中且未被拒绝时写`mem[address]`；更新generic触发/改值/程序改值计数及generic_writes；保护命中时blocks追加；CompletionEntry/ExplorationEntry可能改PC；MutationRevival可能清halt/fault并归一PC；复活/入口账本追加|
|G|DistributedGate：`int.from_bytes(sha256(bytes(mem[:48]))[:8]) % 27 == 0`触发；地址为digest[8:16]整数模92；值为digest[16:24]整数模3。Validated保护要求当前active_key、protection=true、地址在该pair leases且候选值与旧值不同|
|O|门返回fired布尔值；更新后的内存/PC/标志；runnable UID列表|
|S|门写在ISA之前；门可改内容或程序。simultaneous下fired不剥夺ISA槽位。门触发≠值改变；被拒绝/同值/改值必须分开记录|
|Pi|上述门链；`MutationRevivalPool.instruction_order`对每个调度UID先存程序快照、调用门、比较程序是否变化|

若调用到`DistributedGatePool._gate_node`且SHA门触发，该方法返回True；即使提交值与旧值相同也仍是fired。若Validated层先命中租约拒写，则提前返回False，底层DistributedGate没有执行。故`fired`不能代替`committed`或`changed`。

**入口/复活守卫：**
- CompletionEntry：开启且节点休眠（fault/halt/非法PC）、child存在、pending且满填；若门后程序变化，PC设为首个变化程序格所在指令`i//4`。
- ExplorationEntry：本profile关闭；开启时要求休眠且不存在validated未满构造；程序变化后PC定位到首个变化指令。
- MutationRevival：节点休眠且程序带实际发生变化，清fault/halt并令PC模11。内容带单独变化不满足该守卫。
- 当前CompletionEntry与MutationRevival可能先定位PC再归一；本profile的CompletionEntry定位结果在合法0..10范围内。

### C3 — 逐UID取指与分派

**调用路径**

`DataflowLeasePool._instr_loop → LocalFlowPool._instr_loop → CyclicConstructionPool._instr_loop → ValidatedCopyLeases._instr_loop → TraceCombined._instr_loop/observe → CombinedPool._instr_loop → Pool._instr_loop`。

这是嵌套委派，不是每层对完整order做一次独立ISA扫描。Dataflow、LocalFlow、Cyclic、Combined等层可能逐UID截获或继续调用。

|项目|契约|
|---|---|
|R|UID及节点资格；PC；`mem[48+4*PC:52+4*PC]`；ptr/reg/child；当前active_key与配置|
|W|取指本身不改内存；每次真实调用`_fetch_code`都可能在active_key有效时扩张leases；TraceCombined可更新trace/reg_source/copy_checks；各操作分支再修改节点|
|G|节点存在、live、非halt、非fault、PC在0..10；取指字为4个三态格；有效操作数按LocalFlow归一规则解码|
|O|原始指令字、归一化后的(op,arg)、逐UID处理结果|
|S|TraceCombined在普通指令前预读一次_fetch_code，基础Pool执行时可能再读一次；LocalFlow对NEXT/branch/jump自行取指并直接执行，不进入TraceCombined；Combined的persistent ALLOC由TraceCombined的observe先yield并记trace，再被Combined截获，不进入Pool基础ALLOC|
|Pi|上述MRO逐层调用路径|

取指地址为`48+4*pc ... 51+4*pc`。LocalFlow在normalize_operands=true时将WRITE参数归一为arg%2，将NEXT参数归一为(0,2,3)[arg%3]；其余操作数保持原始值。当前pair_only=false，DataflowLeasePool的pair_only专用取指分支不生效。

**取指账本边界：**TraceCombined在普通ISA委派前先调用_fetch_code记录op/arg，Pool实际执行时还会经_fetch_code取指；leases为set，重复加入幂等。LocalFlow对NEXT/branch/jump自行取指并直接执行，绕过TraceCombined。Combined的persistent ALLOC仍经过TraceCombined.observe的yield与trace记录，但被Combined截获而不进入Pool基础ALLOC；因此trace可包含引擎截获的操作，不能等同Pool基础ISA分支计数。

### C4 — PC、ptr、reg及直接内存访问（ISA微操作契约）

|微操作|R（关键）|W（关键）|守卫与输出|副作用/调用|
|---|---|---|---|---|
|READ op1|ptr、mem[ptr]|reg|ptr<92；reg=本节点mem[ptr]；PC前进|Trace记录来源候选；之后可能被WRITE消费|
|TEST/LOAD op6|arg、ptr、mem[arg或ptr]|reg|arg<=7读立即地址，否则读ptr；地址合法|Trace更新reg_source但source.op=6不满足actual_read|
|WRITE op2|ptr、reg、arg、child、nodes、target.mem[ptr]、mode|目标节点mem[ptr]；可能追加selfwrites/provenance|ptr<92、reg非None；arg0写当前child，arg1写自身；arg非法fault|程序带成功写追加provenance；父自写受mode影响|
|NEXT op3|ptr、mem[0:5]、arg|ptr、PC；boundary_flag开启时也可写reg/reg_source|当前local_next=true：arg0 ptr=(ptr+1)%92；arg2按mem[0:5]三进制取模92；arg3 ptr=0|由LocalFlow直接执行并记flow_events；本profile不设置boundary_flag|
|branch op7|reg、PC、arg|PC；branches|reg==0则相对跳转，否则顺序前进；PC=(PC+1+arg)%11或(PC+1)%11|LocalFlow直接执行并记branches/flow_events|
|jump op8|PC、arg|PC|PC=(PC+1+arg)%11|LocalFlow直接执行并记flow_events|
|HALT op5|child、nodes、child.live|halt；若child live则删除父节点|节点满足ISA资格|可能RECLAIM并释放capacity|
|非法操作/非法端口|PC、ptr、reg、child|fault、fault计数|不满足相应操作守卫|soft_failures可能清fault并将PC设为旧PC+1模11|

直接内存消费者还包括：
- 状态律对48格的整段读写；
- SHA门对48格读、对92格写；
- LOAD立即地址0..7；
- NEXT arg2直接读mem[0..4]；
- 指令取指读取程序带；
- WRITE对当前ptr写内存。

### C5 — ALLOC与pending child建立

**调用路径**

普通路径：`CombinedPool._instr_loop → Pool._instr_loop op0`。
持久复用路径：`CombinedPool._instr_loop`在下层ISA前直接截获。

|项目|契约|
|---|---|
|R|当前节点资格/PC；当前指令原始解码op；child指针；nodes/容量/nextid；child.parent/live|
|W|普通ALLOC成功时创建Node(new_uid,parent=u,gen=u.gen+1,mem=[None]*92,born=t,live=false)，nextid递增，u.child更新，parent_map更新，events追加ALLOC；失败时denials增加；持久复用时PC/reused/active_steps/allocation_attempts更新|
|G|普通分配要求len(nodes)<capacity；持久复用要求persistent、父节点live可执行、当前child存在且pending、child.parent==uid、原始当前指令op==ALLOC|
|O|新pending child或已有pending child的复用推进；分配/拒绝统计|
|S|pending child立即占用容量；分配不等于出生；parent_map只记谱系元数据|
|Pi|CombinedPool先判断persistent；不匹配才委派到Pool op0|

持久复用命中时不创建新UID、不重置child、不执行Pool ALLOC分支；仅PC推进和统计变化。该检查使用原始`decode_instruction`，不是LocalFlow参数归一后的取指。

### C6 — WRITE与子代逐格加工（包括出生后父代WRITE(child)）

**调用路径**

`Pool._instr_loop op2`；来源与程序写账本由`TraceCombined.observe`在内层执行后回收。

|项目|契约|
|---|---|
|R|父节点ptr/reg/child；目标节点是否仍在nodes；目标mem[ptr]旧值；归一化WRITE参数；mode；本次WRITE前reg_source快照|
|W|arg0时写当前child.mem[ptr]；arg1时写父节点mem[ptr]；父自写追加selfwrites_all；程序带成功写追加provenance；PC前进|
|G|父节点可执行；ptr<92；reg非None；arg0要求当前child UID仍在nodes；arg1为自身；其他arg fault|
|O|目标格新值、旧值、是否实际变化；程序带provenance记录|
|S|同值覆盖与首次填孔都属于成功WRITE，但只有None→trit增加填充覆盖；程序带WRITE可能生成copy_check；内容带WRITE不进入该程序来源验证路径|
|Pi|Pool._instr_loop → TraceCombined.observe → provenance新增后构造copy_checks|

**关键边界：出生后父代仍可WRITE(child)。**基础WRITE(arg0)只要求`u.child in nodes`，没有要求child必须`live=False`。因此只要父节点仍可执行且当前child UID仍存在，WRITE可修改已出生子代的内存。此时：
- 子代live，状态律会在本拍状态律阶段先更新它；
- active_key因child.live为真而失活，原validated/leases不再保护该pair；
- 父节点若后续重新ALLOC并替换u.child，则后续WRITE(child)指向新child，不再指向旧出生子代；
- 旧子代仍可独立执行，除非被TTL删除或其他删除路径移除。

这意味着“出生”不是父子内存关系的绝对写保护边界；出生后父代写通道仍可能修改子代，必须纳入后继有效状态与产物身份契约。

### C7 — READ来源、copy_checks与validated/leases关系消费

**调用路径**

`TraceCombined.observe → provenance新增 → copy_checks追加 → ValidatedCopyLeases._instr_loop消费`；取指与门约束分别由`_fetch_code`和`_gate_node`执行。

|项目|契约|
|---|---|
|R|本UID先前reg_source；本次执行前reg/ptr/PC；新增provenance；copy_checks[checked:]；validated；父child及child live/孔位；leases|
|W|READ/LOAD经TraceCombined.observe返回后更新reg_source；普通程序WRITE新增provenance后追加copy_checks；Validated消费时validated加入(writer,recipient)，checked推进至len(copy_checks)；_fetch_code调用扩张leases；门保护命中时blocks追加|
|G|copy_check只由本次执行产生的程序带provenance触发；actual_read要求保存source存在、source.op==1、source.ptr==本次ptr、source.value==执行前reg；validated只吸收actual_read且writer!=recipient|
|O|新增来源检查、validated配对、当前active_key、租约地址集合、拒写记录|
|S|validated单调添加；checked推进；leases按实际取指地址单调扩张；满填/child live/删除使active_key失效，但不自动清理validated/leases历史容器|
|Pi|TraceCombined._instr_loop → observe；ValidatedCopyLeases._instr_loop在其super调用返回后消费新增copy_checks；CyclicConstruction逐UID委派使消费位于每个UID的内层调用之后|

active_key的基础条件：
`(u.uid,u.child) in validated AND child exists AND not child.live`。
CyclicConstruction再施加`release_on_full=True`：若child 92格全非None，返回None。

租约地址仅由active_key有效时实际调用_fetch_code产生：`48+4pc ... 51+4pc`。门拒写还要求门触发、目标地址属于leases且候选值与旧值不同。关系记录存在、active_key有效、leases非空、实际拒写发生是四种不同事实。

### C8 — SEAL、BIRTH与满填拍末状态

**调用路径**

`Pool._instr_loop op4 → events BIRTH → CyclicConstructionPool._step full_snapshots`。

|项目|契约|
|---|---|
|R|父节点child；nodes中child对象；child.mem全92格；child.live|
|W|成功时child.live=true、child.born=t、BIRTH事件追加、父PC前进；若拍末仍存在的非创始节点满填且尚无full_seen记录，full_snapshots追加并写入full_seen|
|G|child存在且92格均非None；若child已live则RESEAL_IGNORED并PC前进；缺child或有None则fault|
|O|BIRTH的UID、父UID、generation、tick、出生程序带；拍末完整性快照|
|S|新出生子代未进入本拍预先形成的runnable列表，从下一拍起才可能接受状态律和调度/门/ISA；容量仍占用；满填守卫不检查程序是否执行、来源是否validated、是否有功能贡献|
|Pi|Pool._instr_loop → CyclicConstructionPool._step在super()._step后检查所有当前节点满填状态|

满填与出生是不同边界。最后一个None被WRITE填掉后，SEAL必须在可执行父节点的后续指令中成功执行。若child已满但父节点fault/halt，CompletionEntry可在程序改值后定位入口；若TTL先删除父或child，生产链可能终止。

### C9 — 拍末快照、运行状态与恢复契约

**观察调用路径**

`PhaseObserverMixin._update_states / instruction_order / _instr_loop / _step`分别在真实方法返回后发出：
`post_state_law, post_ttl, post_gate, post_ISA, post_tick`。
观察器sink保存在外部WeakKeyDictionary，不增加pool实例属性。此observer是适配器，不是冻结U1 MRO。

**快照输出契约**

|表|最小字段/语义|
|---|---|
|inputs.csv|run_id,tick,character,codepoint,utf8_hex；完整输入身份、tape hash、输入律另存manifest/runtime|
|memory.csv|run_id,tick,phase,uid,m00..m91；每节点92格，pending孔位为\N，不得转成0|
|execution.csv|run_id,tick,phase,uid,parent_uid,generation,born_tick,live,pc,ptr,reg,child_uid,halt,fault|
|runtime.csv|配置、MRO、source/input身份、_next_tick、容量/TTL/mode/scheduler、RNG状态、nextid、计数器及运行标志|
|relations.csv|parent/founder-depth、当前child指针、validated、leases、reg_source等稀疏关系|
|events.csv|ALLOC/BIRTH/RECLAIM/RESEAL等原生事件，保留原始payload|
|ledger.csv|provenance、copy_checks、trace、blocks、generic_writes、removed、full_snapshots等账本及其精确顺序|

内存矩阵不是完整机器状态。矩阵快照按UID识别节点，UID不是物理槽位。所有阶段快照必须携带tick和phase；只用tick不足以区分同拍状态。

**检查点恢复读写契约**

`capture_checkpoint`保存：
- 精确pool class及完整MRO、Node class、RNG class；
- step_fn身份与profile_record；
- next_tick/last_completed_tick；
- 完整pool实例字段（除nodes、rng、step_fn外的所有vars字段，包括input tape、配置、关系容器、账本和游标）；
- 所有Node slots（包括92格mem、pc/ptr/reg/child/live/halt/fault/born/parent/gen）；
- RNG完整getstate；
- 输入tape SHA256；
- checkpoint envelope SHA256。

`restore_checkpoint`要求：
- 恢复目标按调用约定为新建同类pool；源码检查_ran/_stepping，但不强制_next_tick==0；
- pool class/MRO、step_fn、profile、Node class、RNG class匹配；
- 检查点hash通过；
- tape hash与next_tick一致；
- 所有动态pool字段和Node字段完整恢复；
- 不支持跨版本/跨MRO迁移。

**恢复守卫与失败边界**
- 只允许完整tick边界；`_stepping=True`时拒绝捕获。
- `_ran=True`时拒绝捕获；Pool.run()一开始就置`_ran=True`，不能把正在run()的进程当作可任意中断检查点。
- `step(t)`只接受严格连续的`_next_tick`。成功完成后才递增next_tick。
- 若tick中途抛异常，Pool.step将`_ran=True`，BootstrapPool还捕获BaseException并置`_ran=True`；部分执行拍不能直接重试或按完整拍边界恢复。
- 增量检查点由一个完整checkpoint加连续delta段构成；段边界、run_id、ordinal、before-value、文件SHA及最终checkpoint SHA均需通过。open segment不等于已封存、可崩溃恢复的完整段。
- 检查点完整性是已捕获pool实例的完整恢复，不自动证明它是某个外部历史运行的正确检查点；还须验证源文件manifest、输入身份、起始状态、预算、配置、tape及前缀身份。

## 3. 可供计算/校验的统一阶段契约记录格式

后续机器观察器/验证器可将每个阶段规范化为以下字段（这是交换契约，不是新运行时物理）：

```json
{
  "contract_version": "u1-phase-state-v1",
  "profile": "historical-bootstrap-path-b",
  "source_pin": "510d1520f",
  "stage": "post_gate",
  "boundary": {"tick": 0, "phase": "post_gate"},
  "read_set": ["nodes[*].mem[0:48]", "nodes[*].mem[48:92]", "validated", "leases"],
  "write_set": ["nodes[*].mem[address]", "nodes[*].pc", "nodes[*].halt", "nodes[*].fault"],
  "guards": ["live node in scheduler order", "sha256(state48)%27==0", "active lease veto if applicable"],
  "outputs": ["updated node state", "runnable uid order"],
  "side_effects": ["generic_writes", "blocks", "revivals", "entries"],
  "call_path": ["FairPool._step", "MutationRevivalPool.instruction_order", "DistributedGatePool._gate_node"]
}
```

字段必须按本节的实际阶段替换，不能将样例的read/write set机械复制到其他阶段。输出契约应同时保留原始事件、状态快照和来源身份；观察账本不能反向成为物理规则。

## 4. 校验不变量与证据等级

### 4.1 可直接从冻结源码检查的不变量（FACT：源码结构）

1. 状态律只写live节点48格，不写程序带。
2. TTL在状态律后、门写前执行；pending节点也可能到期删除。
3. 门评估先于ISA扫描；simultaneous门触发不跳过ISA。
4. 当前门实现由DistributedGatePool覆盖GatedPool，地址空间为0..91。
5. READ/LOAD与NEXT地址模式存在不同的直接内存读取路径。
6. persistent ALLOC可绕过基础ALLOC而复用pending child。
7. SEAL要求92格非None；出生不是自动发生。
8. 基础WRITE(child)没有child.live=false守卫，故出生后仍可能写入当前child。
9. validated、active_key、leases、实际拒写是分层条件，不能混称。
10. 满填可使release_on_full配对失活，但不清理历史关系容器。
11. 拍末CyclicConstruction快照发生在内层tick之后。
12. checkpoint需完整pool状态、节点、输入身份和RNG，不能只保存92格矩阵。

### 4.2 已有工程证据（REPORTED/已归档，不是本轮新运行）

- `engineering/interfaces/CSV_MATRIX_CONTRACT.md`记录G14-J五阶段观察、读表导出与24,271拍非干扰配对测试；适用该报告的DriftProbe/T3路径。
- `engineering/checkpoints/g14j/E3_E4_REPORT.md`记录同一G14-J DriftProbe/T3/Python 3.13.5下五切点续算5/5通过，切点0、1、24260、24271、40001；没有TTL删除，不证明TTL-expiry恢复。
- `engineering/interfaces/checkpoint.py`与`incremental_checkpoint.py`提供精确版本pool checkpoint及增量delta实现；不是通用跨版本迁移协议。
- `mathematics/NL54_R6_EFFECTIVE_RELATION_LIFECYCLE.md`证明限定合法事务条件下同一pair满填后直接保护不可再激活；不证明全机历史贡献消失或9b积累。
- 本轮未运行上述测试，故只继承报告状态，不宣称本轮复测通过。

## 5. 尚未闭合的契约缺口

1. **外部输入生成器广义化**：本profile显式tape已明确；如果其他U1变体使用在线/随机生成器，生成器内部状态、熵源和游标必须单独列入读集/检查点。
2. **全部直接内存访问闭包**：已列核心READ/LOAD/NEXT/门/状态律/取指/WRITE通道；仍需对冻结source pin下全部96源码文件的动态消费者作机器可读逐符号审计。
3. **观察hook对BootstrapPool的具体绑定**：PhaseObserverMixin集成测试当前绑定G14-J DriftProbe；五个方法边界与BootstrapPool路径需按完全相同MRO另作静态/已有证据核对，不能直接声称本轮在BootstrapPool上实测非干扰。
4. **TTL边界恢复**：既有E3/E4五切点运行没有TTL移除；TTL删除后检查点恢复的动态证据尚未由该报告覆盖。
5. **中途异常/进程崩溃**：完整tick边界checkpoint有契约；partial tick与open delta segment的崩溃恢复不支持或未证明。
6. **外部运行依赖**：Python版本、源manifest、模块导入路径、外部输入文件、profile构造参数、运行环境均需纳入复算manifest；类名相同不足以确认物理身份。
7. **后出生父写的实际覆盖**：源码明确允许，但后续历史账本是否存在、频率及其功能影响需依赖真实逐拍记录；本轮不补造实例。
8. **删除后悬空关系的所有消费者**：TTL/HALT删除节点不清理全部关系容器；当前已知active_key通过节点存在性失效，但所有外部/实验子类消费者仍需逐MRO审计。
9. **拍末快照的观察完备性**：memory/execution表不包含完整global history；必须和runtime/relations/ledger/events及输入身份联合使用。五个阶段名只适用于真实observer hook，不可自行插入未验证阶段。

## 6. 结论

本轮将整体依赖图细化为十组阶段契约，覆盖输入/状态律、TTL、门写/复活、逐UID取指与ISA、PC/ptr/reg/直接内存访问、ALLOC、WRITE、关系消费、SEAL/BIRTH、拍末快照与检查点恢复。

一个重要的机器事实需要纳入所有后续契约：**子代出生后，父代仍可通过当前child指针执行WRITE(child)，只要该UID仍存在。**出生使validated/lease的active_key失效，不等于父代写通道关闭。因此“出生后不可变”不是U1的结构性质。

本轮交付的是冻结源码级契约，不是已实现的自动验证器，也不是全域最小状态证明。可直接供后续B形式化状态闭包、Codex设计只读校验器及D独立审计；但在新增动态消费者、TTL删除恢复、后出生父写的真实轨迹证据闭合前，不得宣称契约覆盖了所有U1变体或完整可达状态空间。

科学坐标不变：R6单次生产因果阳性保持其限定边界；第9阶持续递归机制积累未通过；第10阶开放进化未证。U1保持冻结，L567独立归档，Draft PR #1不合并。


## 7. 关键源码与适配器身份绑定

以下Blob SHA均来自本轮输入HEAD `70c4bd567d61bb1b0eabc205a88e86d8415970f0` 的实际GitHub文件读取。

|职责|源码路径|Blob SHA|
|---|---|---|
|Bootstrap入口/配置|bases/U1/G14J/source/asm_core/bootstrap.py|`e2d04ef938c438e3a9f7cc3fb62a657cfd6f24a8`|
|状态律结构|bases/U1/G14J/source/asm_core/_bootstrap/state.py|`722d96759edaeddd51686809b99d261b1abdeff9`|
|局部状态律|bases/U1/G14J/source/asm_core/_bootstrap/law.py|`e40f71a107e5f806671a332a9c101afcc499863c`|
|输入域|bases/U1/G14J/source/asm_core/_bootstrap/input_domain.py|`f1e25d8575714d5eaf9da4e199d9763e36a8b5e3`|
|Node状态槽|bases/U1/G14J/source/asm_core/_bootstrap/node.py|`dc48733cd3f333e8dd87a54b44c25225265cb0a3`|
|状态/TTL/调度|bases/U1/G14J/source/asm_core/_bootstrap/fairpool.py|`24cbf49e91736e172f84674b564ba87dd7e52341`|
|ISA与基础内存操作|bases/U1/G14J/source/asm_core/_bootstrap/pool.py|`3977419428dd35781f2e7ff950044406332961ae`|
|门写与ISA耦合|distributed_gate.py；mutation_revival.py|`28f9caf467dc5cc781cddef803ba6609c49e3e06`；`8671fbaabf7cd2091a0da42e23a73f6dcdc45559`|
|软失败/关系路径入口|dataflow_leases.py|`6eb00364a2a253f702a5cfb15791c5f28f34330e`|
|局部控制流/取指归一|local_flow.py|`a0da124dd492ad2910cdaaba88f25500a2371d2f`|
|休眠入口|completion_entry.py；exploration_entry.py|`f4200cbb11b841aa47d896d257a743f298722b81`；`9b55afd454af945c9df252fb93a23c9ea022c37b`|
|关系消费/保护|validated_copy_leases.py|`af88627b210b18614f7db3022916ddf3ad8ecd57`|
|满填/拍末快照|cyclic_construction.py|`360cb6d367a1fd0acdb299e8a72c2146eb99d62a`|
|READ来源/provenance|verify_transfer.py|`3ec7dd8a3b1e8a1a2c1a232169d377eedf9a756a`|
|persistent ALLOC|combined_trial.py|`abf93054bef8e3d31334ab155f234b06cf3cca4b`|
|阶段观察hook|engineering/observation/phase_observer.py|`611b623a7527b308f622fe07c6916f3ac13db536`|
|矩阵/执行快照|engineering/interfaces/state_matrix.py|`97594b9dc1e425ecf58cc0e8fc99419938a4b50a`|
|runtime/relations/ledger|engineering/interfaces/state_runtime.py|`36a7dcd6e0a5618c670b96ac9298018f6b897840`|
|完整checkpoint|engineering/interfaces/checkpoint.py|`4ead81660f2de56a5f2c2d68100890d3a12e2349`|
|增量checkpoint|engineering/interfaces/incremental_checkpoint.py|`96a5d7448e6caa431b4e44a4e64e44c64912ed65`|
|CSV/矩阵总契约|engineering/interfaces/CSV_MATRIX_CONTRACT.md|`0ca3db40a4e857ccb9207da1f52620bd95bdd6e3`|

冻结物理文件以G14-J source pin及源码镜像清单为最终身份；工程观察/CSV/checkpoint文件是适配器，不属于U1物理规则。


## 8. 第25节最小补齐（2026-12-08，取代前文不一致处）

实际开工 HEAD：`6a7a4bf6d957ab455c2b7a7add3d3e54e324915c`。继承A第25节、当前HANDOFF、数学blob `3dc4d4a0f744e0e2f595786840d995700f20a969` 及源码复核。权威结构化成果：[U1_PHASE_STATE_CONTRACT.json](U1_PHASE_STATE_CONTRACT.json)，首次提交 `53e8256c6ea0e0e42d457cedec08edf8eded527b`，blob `540d26adc22730faba85efb8f0add9a303de30a8`。JSON含C0–C9、41条子契约、378个字段读写条目，字段条目关联Git源码路径、blob、符号；集合是按分支可能访问的静态契约，非实际动态轨迹，也非最小闭包。JSON优先于本报告旧概括。

|经理缺口|修订结果|
|---|---|
|① ALLOC/SEAL输出控制|普通ALLOC读父gen、parent_map、父程序带，写新节点、nextid、child、PC、parent_map、alloc_band、events及计数；capacity拒绝不推进PC。persistent复用只推进PC及reused/active_steps/allocation_attempts，仍有外层trace。max_nodes只在实际Pool._instr_loop返回路径更新，不能按每条外层指令累加。SEAL读child.gen、完整内存、alloc_band，成功输出BIRTH和条件性seal_band；RESEAL只记忽略事件并推进PC。parent_map为未来谱系输出依赖，不是纯历史。|
|② 满填观察|CyclicConstructionPool._step在FairPool返回后，对仍存在、parent>=0、满填、未在full_seen中的节点追加程序快照；可以与SEAL同拍或晚于SEAL，不能保证是SEAL前快照，已删除节点不观察。|
|③ API边界|post_tick是_step返回后的观察回调，仍在Pool.step内；_stepping=True且_next_tick尚未递增。必须在step成功返回后才capture_checkpoint。run()直接调用_step且不推进_next_tick，开始即_ran=True；step(t)检查tape长度但不检查budget。observer sink可执行任意回调，非干扰需另证；profile_record的cached_property可能首次建立input_tape_sha256缓存。恢复fresh为调用约定，不强制_next_tick==0；tape SHA、游标分别核验，不能自证历史身份。|
|④ 门/取指|SHA摘要三个8字节大端字段分别模27/92/3；默认GatedPool._veto_gate恒False，底层调用读取generic_writes长度为ordinal。保护层提前拒写返回False、不增加底层门计数。取指方法链与指令循环链分离：LocalFlow先fetch分流，Trace再fetch，普通Pool再fetch；归一字不回写内存，租约扩张有副作用。非法PC在下层Pool设fault并计数，初始非法PC不满足外层soft eligibility。|
|⑤ READ/LOAD/WRITE及跨代|READ显式只检查ptr>=92，LOAD检查0<=address<92；成功均PC+=1，失败保留寄存器和PC、置fault并计数，外层可能软恢复；Trace对失败READ/LOAD也可更新来源，LOAD来源ptr是原指针而非立即地址。WRITE源码只检查ptr上界、reg is None及目标存在等，不额外检查ptr>=0/reg三态/child.live/child.parent；前两者是合法可达域归纳性质。既有live子代若仍在本拍runnable后续位置且通过当时执行资格，父写可影响同拍取指；新出生子代不在本拍预构造队列。此为源码允许边，非自然见证。|
|⑥ profile/证据|默认historical/candidate；reference及widened为显式选择，不混用其证据。既有DriftProbe/T3测试标REPORTED，不构成本轮BootstrapPool动态验收。|

### 状态和输出分账

X_dyn：节点内存、执行/生命周期、parent复用守卫、资源、输入位置/规则、有效关系及copy_checks未消费后缀。X_api：_next_tick、_ran、_stepping及运行终止预算。Y_G14J另含gen、parent_map、founders、配置身份、全部指定账本及计数；其中gen和parent_map参与未来谱系生成，alloc_band/full_seen参与未来输出控制，不能因不改变ISA而从保Y的充分投影删除。计数器累计值、原生账本偏移/长度也须按指定输出保留；generic_writes长度虽传入hook，固定默认hook不依赖它决定物理。pair_checked、UID调度下的RNG、关闭的边界/探索/回绕分支为指定profile惰性；外部覆盖和未审消费者标UNKNOWN。固定tape观察期限使用B的残余语言族；完整运行还固定budget、剩余tape及拒绝/终止协议，不把字符等价类当作完整输出身份。

### 交付核验与边界

本轮只生成契约数据并静态读回，未执行U1、反事实、重放或冻结源码修改。已对JSON作解析、C0–C9覆盖、ID唯一性检查及提交后内容相等核验；不声称自动静态校验器已实现或语义独立审计已通过。上一轮第三次D报告实际由A会话完成，独立性未验证，后续D须独立核验数学锚点和本契约。精确可达集、全消费者穷尽、其他profile/动态hook、任意对象别名恢复及自然出生后父写见证均未闭合。不扩大到96文件扫描；不更新CURRENT/HANDOFF。科学坐标8阶局部证据保留，9阶未通过，10阶未证。C交付待A验收。


## 9. §30 一次性纠偏（2026-12-08；取代前文冲突处）

角色C；实际开工HEAD `7f679396bdb743f3409df740c5ccf842a70c4b8d`。依据CURRENT §30、[HANDOFF](../artifacts/U1_FUTURE_STATE_CLOSURE/HANDOFF.md)、B数学blob `3dc4d4a0f744e0e2f595786840d995700f20a969`、D准入及工程审计（541a1ad6591bb2437cf125a15ebc8c7c278393f0 / 1d43a65e0c8c0f6eed044f1dfe57eec86192540c）、Codex补证 `bd126942dcef2602f59db76c80f6242c4206a459`（[RESULT](../artifacts/U1_FUTURE_STATE_CLOSURE/corrective_round_29/RESULT.md)）。JSON v1.2权威文件blob `c9a4c7ad29771e165503d97969a4fd2aa6d8b6aa`，保留41项，435个读写条目、480个含阶段/字段/附加分析及构造引用的源码锚点。引用按本轮Git tree重新绑定；不是自动符号语义证明。

|修订项|实际修订及限定|
|---|---|
|C0.init|标传递构造摘要非穷尽，列明API、谱系、计数、RNG、alloc_band、各层容器及UNKNOWN。|
|C0.local|historical充分输入类(n mod2187,bit_len)，保留ch与encode_char；carry明确含(1<<b)。补证同余异长度输出不同、同类异字符对照相同，各local/ref_local四次；有限见证不是全类最小性证明。|
|Pool公共尾部|C3.invalid、C4.read/load/halt、C5.alloc、C6.write、C8.seal列旧max_nodes AND len(nodes)读，正常返回含continue/skip时执行max；异常可截断。容量守卫仅len(nodes)>=capacity；LocalFlow特判、persistent复用不直接进入Pool尾部。补t/uid/target.uid及Node构造字段来源。|
|C6.live_child|把target.live/runnable/slot_index移入分析谓词，不当作WRITE直接读；已live且有后续合格槽时可同拍传播，仅条件结构边。fixture验证出生当拍排除、次拍执行及随后父写；未验证已live子同拍实际消费。|
|C9.capture|明确(not _stepping) AND (not _ran)，非空字符串run_id、实例/属性覆盖、函数、RNG、Node及游标/tape/编码检查；profile缓存可能物化。|
|C9.restore|预检profile可物化缓存；替换dict之后仍可能失败，无回滚；失败目标必须丢弃。fresh为调用约定，不强制目标next_tick=0。|
|C9.delta|re-pin新工程blob `a4686359a5b2b56fb8236220cb8e616de5818e45`；多组CSV正向连续、每组ordinal从0连续、首末端点、总行数、SHA、run_id、选定checkpoint后的后缀、逐组重建边界及最终游标；不认证被忽略前缀及其他checkpoint。N4由更早端点守卫拒绝，不称最终守卫独立覆盖。|

D其余CONDITIONAL处理：UID调度t/rng非活动；门批处理t/uid与baseline边界；exploration关闭仍先计算validated_incomplete且短路休眠判断；entry补日志t/uid；默认veto只返回False、参数传入不等于实际消费；fetch以传入pc为准，active_key为传递调用；Trace区分yield前reg/source与yield后n.reg/provenance，匹配谓词不证明版本连续；拍末快照用n.uid且不保证SEAL前；外置sink的异常可能位于Bootstrap捕获范围之外，Pool.step只捕获Exception，任意回调效应UNKNOWN。固定local_next=True合法可达域ptr在0..91，不能套用基础NEXT递增至92的其他配置。R3只在首步输出可消去分解前提下成立。JSON字段路径为符号化静态摘要，direct_or_local不声称AST精确穷尽；传递/分析/惰性标注优先，未知边保留。

证据分账：P0矩阵12/12、接口8、校验器14及输入律见证为Codex已提交运行证据，待D本轮独立核验；C未重跑。TTL删除后fixture续算支持所比较投影与payload SHA相等，非任意对象别名或字节文件等价。P1(d)为API状态测试，实际五相位逐(tick,phase)拒绝记录仍OPEN。23为报告推进/失败tick计数，不是所有尝试严格计数；各脚本独立预算不等于跨进程统一门禁。旧至少44377拍预算违规永久保留，不追认。校验器仅结构启发式，不能验证完整语义、类作用域、所有引用或实际日志身份；不以STRUCTURAL_PASS作为科学门禁。

本次只修改既有C JSON/MD，不改数学、工程、管理文件或冻结U1/L567；零机器拍、零反事实、零重放。未独立散列Codex新20项证据，未作全域消费者闭包或自然可达性证明。下一角色由A调度D联合差异复核，非关键OPEN不自动启动新补证。第8阶局部因果证据保持，9阶未通过，10阶未证。
