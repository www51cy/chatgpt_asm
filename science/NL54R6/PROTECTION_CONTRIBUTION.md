# NL54-R6 保护组织向后继产物的传递：C研究与单一诊断建议
输入HEAD 3b3e3a82a0185ce5aff6880d8523c264e77be40c；继承B 9a906d9e60845bdf4b74db7b07833ee78910474c、D c0b63420195800df59453e19f5cda03ebcd95391、计算9840d5b1bd1c51920bd22b755e7669359ce001a1。按 [HANDOFF](../../artifacts/NL54R6/HANDOFF.md) 当前C任务，仅既有证据分析；读取AGENTS、CURRENT、README、CHARTER、数学生命周期、D审计、后继RUN/summary/extract/observe、冻结保护及门源码。原NL53历史身份OPEN，以下仅针对已审恢复轨迹。零新增机器拍。

## 实际账本聚合
实际分段读取 [transaction_edges.jsonl](../../artifacts/NL54R6/successor_nl53/transaction_edges.jsonl) 全4273行，解析JSON；分别提取55 blocks、1717成功子写、1474 read_or_load、540 generic_writes，并对92地址取最后子写。筛选每条拒写之后同地址同旧值实际READ（reg_source.op=1），中间无该地址已记录改值门写，再匹配同源成功子写且为该目标末写；同拍门写先于READ。结果45条匹配链，45个不同拒写记录，涉及29个不同末写目标：48,50,51,54,56,57,58,59,60,61,62,63,66,67,70,71,72,73,78,80,81,83,84,85,86,87,88,89,91。不是45个独立功能。三条链末写为首次填孔（631520/632295拒写→634646 READ→634649 WRITE66；636391→636428→636431 WRITE60）。筛选仅排除了已记录改值门写，派生边未含全部selfwrites及所有fetch，不能宣称完整版本连续或反事实因果；同值重写也不等于保持原版本。

可复算聚合（实际工具运行等价JS；rows为固定派生JSONL）：
```js
const B=rows.filter(x=>x.edge==="blocks"), W=rows.filter(x=>x.edge==="successful_child_write"), R=rows.filter(x=>x.edge==="read_or_load"), G=rows.filter(x=>x.edge==="generic_writes");
let last=new Map;for(let w of W)last.set(w.native.address,w);
let C=B.flatMap(b=>R.filter(r=>r.tick>=b.tick&&r.reg_source?.op===1&&r.reg_source.ptr===b.native.address&&r.reg_source.value===b.native.old&&!G.some(g=>g.tick>b.tick&&g.tick<=r.tick&&g.native.address===b.native.address&&g.native.changed)).flatMap(r=>W.filter(w=>w.reg_source?.tick===r.tick&&last.get(w.native.address)===w).map(w=>({b,r,w}))));
console.log(C.length,new Set(C.map(x=>x.b.evidence)).size,new Set(C.map(x=>x.w.native.address)).size);
```

## 唯一候选：保护组织的最后填孔功能端口
不以地址为搜索或优化单位；在全保护组织的55次实际约束中，以“连接唯一首次满填事件的末次拒写”为选择原则，唯一候选如下：
- 631129：自然配对(42,43) validated形成，631166首拒写；保护集合由真实取指逐步扩张（B L1-L2），固定守卫不是内生新规则。
- 636391：blocks:54，UID42地址60旧0、候选2，拒写。该格为PC3指令首trit，非只作数据。
- 636395、636406、636417、636428：实际PC3 READ，raw_word均[0,1,0,1]，分别读取61、14、67、60；前三次各有成功子写636398/636409/636420，最后一次读取60=0（trace:14253），636431 PC6 WRITE60（copy_writes:2207、copy_checks:806）将UID43最后空格填0。636427门记录generic_writes:1180的完整程序字串确认PC3为0101。若同背景下该首trit改2且其余字未变，则原始字2101解码op7,arg1（相对条件分支），不是READ；只为条件性局部语义，未证明实际反事实路径。
- 636431 post_isa首次92/92满填，配对保护失活（B L3）；636499实际PC10 SEAL，events:8，出生program[12]=0即UID43[60]=0。该写为末写且首次填孔，不是仅同值末写。后继表达未观察。
这条自然记录链同时连接程序字作为控制与数据的实际消费者、成功加工、满填及出生，优于单纯读取/同值匹配。它是组织级局部因果检验的唯一准入候选（待A/D），不是保护必要性已经证实。没有逐拍原卷独立解包，636391至636395间全部写版本与门前完整背景仍需预检；未证明首个实际PC3取指恰为636395（派生表只提供已列出的READ）。旧UID41角色P仍未识别，不准入P/Q四臂。

## 一个诊断协议建议（未批准、未执行）
限定已有恢复轨迹和原NL53输入哈希、预算、完整切点、同一真实MRO及固定末拍636499。复用现有归档检查点与观察程序；选636391之前最近已验收完整拍边界，恢复至636391门前，逐拍核对自然原卷，禁止重放历史前缀或扩窗。预检读取原卷uid42_slots.csv、phases.csv、ledger.csv和增量检查点：确认目标配对当前pending未满、真实租约含60、门前全48格哈希触发及地址/值、原生PC/指令字、实际_veto_gate身份、期间全部写通道及消费者、636431填孔和出生指纹；不能验证则停止。所有臂从同一切点，保留其他节点、资源、输入、游标、RNG、已消费历史、validated及leases，不删除整组关系或人工安装配对。

仅针对已自然形成的(42,43)保护组织的最后一个实际约束作局部诊断，预注册一次，不能根据结果换地址或增加拒写点：
1. N自然与匹配S：经过同一门包装及诊断日志路径，但S保留原生阻止条件；N/S完整原生字段及事件逐拍一致。记录外部诊断日志，不加额外fetch。
2. R解除一次拒写：仅在636391、UID42、实际active_key=(42,43)、哈希候选及原租约条件全部匹配时，原生ValidatedCopyLeases._gate_node的本次阻止分支不拦截，继续真实super路径；不关闭protection全局、不修改leases集合。可用临时 scoped active_key wrapper 仅在该次保护门调用内返回None，退出立即恢复；须核查MRO和其他调用，若不能保证仅改变此查询则不执行。底层DistributedGatePool重新计算同一哈希并调用_veto_gate（GatedPool默认False，需核验实际绑定），不得手写跳过；记录blocks与generic_writes差别、计数、返回值和复活。simultaneous配置下返回True/False不直接跳过ISA，但仍须核验。
3. M恢复中介：沿R同一真实门写路径，在DistributedGatePool返回后、外层completion/exploration entry和MutationRevivalPool检查程序差异前，把该次实际改值恢复old=0；原生写日志仍如实保留，诊断恢复外置。只恢复这一程序trit，不恢复全状态或抹除历史；如果没有合法内层边界或日志/计数本身另有未来消费者，判不可识别，不以M当自然。匹配恢复sham走相同钩子且不改变值。
4. V反向中介：自然阻止分支完成后、同一外层检查之前施加同一候选值2，仅作为人工值中介诊断，保持原生拒写日志真实，记录额外诊断。需同位同阶段同值sham；V与R的日志路径不同，不要求全部历史字段相同，只对预注册中介及生产端口检验。不可将R/M/V等同自然或把M恢复数值称为全部状态恢复。

预注册Y为固定636499截止是否出现UID42直接子代出生；另列UID43身份、出生拍与完整92格（不同产物不是自动正收益），填孔端口为636431前后孔数及首次满填拍，消费者端口为门后PC3原始字/有效解码、首个实际该字执行、reg/source、后继成功WRITE及地址值。R改变消费者并延迟/阻止自然满填或出生、M恢复指定端口及Y、V重现R方向，且sham等价、局部特异性和日志路径可分离时，支持该保护约束经程序字传递至本生产周期的因果作用。若R只改变字而Y及填孔无损，记录限定生产阴性；若只改变出生材料，记录产物因果而非生产收益；若M/V不支持，唯一中介未证；若不可合法分离，停止标未识别。只证明该组织中一个真实约束的贡献，不推断55次独立效应或整个保护组织必要性，也不证明旧新积累。执行须A批准，D先审协议与B定理；Codex复用已有流式和增量复算，不新增平台。

## 结项交接
C完成已有派生账本聚合与唯一组织级候选识别、提交一项协议建议。原卷逐行预检未完成（本轮无原卷独立解包），原NL53独立历史SEAL指纹仍OPEN；无新机器拍、无反事实、未改冻结物理或管理文件。结论限已审派生恢复轨迹；9b未通过。下一角色A裁决并按交接安排D。