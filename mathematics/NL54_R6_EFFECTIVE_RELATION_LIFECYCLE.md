# NL54-R6：有效关系生命周期与历史贡献的限定数学
角色 B；2026-12-08；输入 HEAD 7a90a74218cd80e589bfffcf48e87d3564e09aa7；审批 CURRENT 第11节及 [HANDOFF](../artifacts/NL54R6/HANDOFF.md)。继承 [R5B数学](NL54_R5B_HISTORICAL_CONTRIBUTION.md)、[D审计](../science/NL54R6/AUDIT.md) c0b63420195800df59453e19f5cda03ebcd95391、[C解释](../science/NL54R6/ORGANIZATION.md)、[恢复轨迹](../artifacts/NL54R6/successor_nl53/RUN.md) 9840d5b1bd1c51920bd22b755e7669359ce001a1。U1冻结 G14-J historical-bootstrap-path-b，source pin 510d1520f；原NL53身份OPEN，以下只对已审恢复对象及明确源码条件成立。零机器拍、零反事实、零工程改动。

## 1. 从真实源码提取四层关系
固定 pair_only=False, protection=True, release_on_full=True, simultaneous、UID调度。实际依赖根 ../artifacts/NL54R5B/dependency/nl71/asm_core/_bootstrap/；本轮读取 validated_copy_leases.py (blob af88627b210b18614f7db3022916ddf3ad8ecd57), cyclic_construction.py (360cb6d367a1fd0acdb299e8a72c2146eb99d62a), verify_transfer.py (3ec7dd8a3b1e8a1a2c1a232169d377eedf9a756a), dataflow_leases.py, distributed_gate.py, mutation_revival.py, fairpool.py, combined_trial.py, pool.py。未全源码重哈希。
用阶段索引 s=(tick,phase,ordinal) 而非单一拍末矩阵。对有序对 k=(u,v)：
R_s(k)=(1[k∈validated], L_s(k), Q_s(k))，L为leases地址集合，Q为关联检查历史（后者是证据，不全部活性）。不同UID对不能因拓扑同形合并身份。
A_s(k)=1[u存在且u.child=v]·1[v存在且非live]·1[k∈validated]·1[至少一个v.mem格为None]。这是 active_key 的等价谓词，不额外加入源码未检查的父live；实际门调用另要求父live，实际取指另有可执行条件。L可以为空，A=1不等于存在受保护地址。
令 H_s 为实际父节点48格SHA256；q=1[int(H[0:8]) mod27=0]，j=int(H[8:16]) mod92，z=int(H[16:24]) mod3。实际门调用上下文中
E_s(k,j)=A_s(k)·1[protection]·q·1[j∈L_s(k)]·1[mem_u[j]≠z]。
E=1是实际拒写约束，非发生概率；L仅在实际_fetch_code调用中由当前4格指令地址扩展，含原生TraceCombined及包装器调用，不能以指令数替代fetch次数。
Y为预先指定的生产输出：实际ALLOC/填充/SEAL出生、92格产物及后续有效功能分别列项；Y不由R/A/E的计数决定。

## 2. 定理：配对关系生命周期（源码条件下严格推导）
L1 形成：令c=checked，Q=copy_checks，T(Q[c:])为其中actual_read真且writer≠recipient的有序对。每次ValidatedCopyLeases._instr_loop消费后 V'=V∪T，c'=len(Q)。故V单调且首次新增等价于先前不在V且消费后缀存在合格检查。证明：源码只add，消费后重置游标。actual_read的原生定义是TraceCombined读取前保存的source.op=1、source.ptr=当时ptr、source.value=当时reg；仅有新增provenance才产检查。程序WRITE来源谓词不是一般的因果证明；不能用布尔值证明出生版本保持，也不能仅凭记录断言写入成功，须实际写边匹配。形成发生在相应内层ISA委派及observe回收后；不能追溯保护同拍先发生的门。形成不保证A=1。
L2 激活/扩展：在完整守卫下A=1当且仅当上述四个因子为1。保护打开时，实际_fetch_code(n,pc)使L'=L∪{48+4pc,...,51+4pc}。固定关系的L只增不减；重复取指不增加已收录地址。首次验证前的取指不被追溯加入。无fetch时仅A=1并不能新增L。证明由active_key、_fetch_code分支直接代入。E=1当且仅当门调用时满足全部条件；同值候选即便有租约也不触发blocks。冻结守卫本身不是新内生规则；新配对及实际取指形成的地址集合是运行态。
L3 满填失活：在冻结原生WRITE把合法寄存器值写入、无清空路径、无外部诊断、固定父子身份且未删除的合法事务内，pending子节点孔数 N_v=Σ1[mem_v[i] is None]非增。成功首次填孔使N减1，覆盖不变；状态律/门仅对live节点，不能使pending子格变None。N首次为0后A=0，即使v仍pending；SEAL后v.live=true再次使A=0；TTL/RECLAIM删除节点也使该配对不能在实际门调用中激活。源码nextid递增不复用，live不回退，已满合法子代不重新挖孔。因此在声明的原生路径中，已满填/出生/删除导致该UID配对永久失去保护活性，不等于删除validated或leases；同一父新的子UID是新配对。必要边界：若未证明写入值非None（原生WRITE检查reg非None）、不允许非法状态注入、或允许其他配置/实现，不能推广。当前守卫仅失效但尚有未满pending原节点时，只有恢复四个因子才可能再激活；故障/halt不直接使A=0，仍live节点可受门保护，复活改变实际fetch机会。是否可达这样的再激活要单独证明；本轨迹未见满填后再激活。
L4 局部门因果：同一完整门前背景固定SHA、旧值、目标和其他守卫，若E=1，则有关系门返回False并保持old；去掉该次阻止条件且底层_veto_gate不否决，DistributedGatePool将写z≠old。由两分支代码直接得局部差异，条件性反事实而非本轮实测。复活、日志、后续控制和写入仍可能放大或汇合；不能推出Y差异或必要性。若底层_veto_gate否决则仅可证blocks路径，不保证值差异。禁止从55次拒写推断55次独立功能。

## 3. 活性消失不等于历史贡献消失
定理L5（条件性投影）：若对某配对k已证明未来所有可达状态A(k)=0，且所有未来有效转移和指定新输出除active_key/保护查询外不读取该配对历史（包含其他消费者、观察器及游标、计数、别名、输出契约），则删除其记录的投影P与转移可交换，按R5B T1归纳，删除本身不改变未来指定输出。若输出包括原始历史，则必须独立归档并处理偏移，不能声称原始账本相同。L3只证明直接保护端口不可再激活，不证明全机记录删除安全。对原始关系形成有无的历史反事实X/X'，还需在整个失活阶段后证明P(X)=P(X')或行为等价，才能判该历史影响消失。删除记录实验与消除历史作用是不同操作。
反例（抽象、非U1新实验）：活性期保护阻止p从0变2；满填后A=0，两个分支p仍0/2；后续执行读取p并产生不同Y。于是记录不可再用但历史影响继续。反例二：保护差异后p及所有未来有效状态合流，历史影响消失；之前的拒写仍为真。反例三：两个代际不同UID配对均通过同一固定守卫，功能端口及收益不变，只是重复；若旧功能失效而新功能生产，是替换候选；若记录增多但A永不满足，是无活性记录，不是机制。不可用固定守卫在不同代被调用等同内生新规则。

## 4. 既有账本实际计算（本轮执行）
输入 [transaction_edges.jsonl](../artifacts/NL54R6/successor_nl53/transaction_edges.jsonl)，blob bec514c0983c53294df37216e74b033b108983df，锚点 7a90a74218cd80e589bfffcf48e87d3564e09aa7。实际通过GitHub按400行分段读取、JSON.parse合并4273行，对UID42 blocks、42→43 copy_check、UID42 generic_writes聚合。复算逻辑（JS，rows为逐行JSON解析结果）：
```js
const b=rows.filter(x=>x.edge==="blocks"&&x.native.uid===42);
const c=rows.filter(x=>x.edge==="copy_check"&&x.native.writer===42&&x.native.recipient===43);
const g=rows.filter(x=>x.edge==="generic_writes"&&x.native.uid===42);
const addresses=[...new Set(b.map(x=>x.native.address))].sort((a,b)=>a-b);
const post=g.filter(x=>x.tick>636431&&x.native.address>=48&&x.native.changed);
```
结果：4273行，255检查、232 true，55 blocks，32个不同拒写地址（48,50,51,54,56,57,58,59,60,61,62,63,66,67,70,71,72,73,74,75,76,78,80,81,83,84,85,86,87,88,89,91）。首次true 631129（copy_checks:116），来源631126 PC3 READ75=0；首拒631166地址48 old0 new2；末拒636391地址60 old0 new2。满填636431之后block=0；程序改写636454地址64 0→2、636496地址89 0→1。终态44租约地址由[摘要](../artifacts/NL54R6/successor_nl53/transaction_summary.json)继承，不等于44个实际拒写地址，差集12地址不能推断无功能。满填后仍有68拍至出生(636499−636431)，这段直接保护已失活但程序继续演化。
关系形成631129早于首实际阻止631166相差37拍，先有R/A后有E；仅凭这37拍不能判断每一拍A或L的精确内容，需原阶段状态。UID41→42的44检查全false且500成功子写，未形成(41,42)；UID42→43有1717成功子写和新配对。前者91格末写来自同一READ1=2，后者首次有效配对的READ75来自出生2经门改1、0，不能将相同数值或共享UID42出生推成旧有效角色的连续因果证书。R6观察到组织差异和实际约束，不是跨周期贡献保持。D已核22/22 SHA，未独立解包或动力学；本轮只重新聚合派生账本，未重核原卷、阶段payload或全MRO闭包。

## 5. 跨周期可证伪证书（仅数学准入，不批准实验）
令旧角色P与新角色Q分别有已验证实际端口、生产收益及可比较探针签名；共同自然背景下，必须有两种不同证书：
(a) 形成边：P源事件的合法对照改变Q自然形成/激活的指定端口，且有具体中介链和匹配恢复，不能直接安装Q或删除全部validated；只有Q形成时间差或出生差异不足以证明特异性。
(b) 继续贡献：在Q已自然形成的共同切点，合法局部分离P/Q的当前承载及消费者；四臂Y11自然或sham等价，Y01、Y10分别削弱P和Q且不把另一角色直接删除，Y00共同削弱。每臂同输入、资源、游标、阶段、记录输出约定、观察与缓存；干预日志外置，同位同阶段同值sham必须完整原生字段等价。允许下游内生改变；若无法在共同切点合法分离，标不可识别，不能强造不存在的组合。预注册收益与功能端口，Y11−Y01>0且Y11−Y10>0为正向独立贡献的充分数值条件，还需端口与来源证书、匹配恢复及排除非特异损坏；交互项非零不是必要或充分条件。若P仅帮助Q形成而形成后已无生产贡献，是因果接力而非积累。若P/Q同一角色重复，不计两个。连续周期再增新角色才是递归积累。
证伪：无旧角色来源、无活性/实际端口、无可分离干预入口则不准入；合法对照仅改变E而Y无差异则限定生产阴性，不判全域消失；旧贡献完全消失且新角色有效并有可比角色证据才判替换。没有合法识别不得将未识别写作不存在。
具体R6：新配对的局部约束端口已识别；旧UID41六拍生产角色的独立生产因果及跨周期来源未获证，不能将其与新保护设为P/Q四臂；合格候选0（未识别）。按审批停止，不追逐地址、不人工安装关系、不提交新增计算任务。未来若A另批，先有旧角色独立证书及合法映射才可能进入上述检验。

## 6. 交付经理
严格源码条件推导L1-L3、L4局部条件反事实、L5条件性闭包；跨周期证书是充分操作准入，不是U1增长定理。数学增量是将单调记录、守卫活性、实际约束、历史传播及生产结果分离，并在固定合法事务下证明满填后同一配对保护不可再激活。未证全机依赖闭包或历史贡献消失，未证跨周期积累。NL53独立原始SEAL指纹及历史等价仍OPEN；不以本次生成指纹自证。9b未通过、10未证；未更新CURRENT/HANDOFF，下一角色A裁决。无需重复R5B研究或已有计算。