# NL54-R6 独立科学审计（D）
2026-12-08；开工HEAD 4d0f94372b8d27297978a1f8470a0faec9c4eafa；按AGENTS、CURRENT第10节及artifacts/NL54R6/HANDOFF.md执行。受审离线提取0a04d6fb39bc37f864715d3c34c0367181d46207，C解释cf3ca3538c0853ab6d50166cfe15721e292e6e35，后继计算9840d5b1bd1c51920bd22b755e7669359ce001a1。零新增机器拍，不作反事实或经理裁决。

## 1. 字节与事务独立核验
从固定后继计算提交读取两个SHA256SUMS及原始base64字节，独立JS SHA256（abc标准向量测试通过）实算离线提取7/7、后继15/15，合计22/22通过。含4966978字节nl53_observation.tar.zst，SHA256 d45f28e530dcf8a5500653582ab51fa6401715e8d3f19ac3c099bcf995305daf。不是复述清单。未自行解包，继承Codex两次提取/重建日志，不宣称独立机器复算。
独立解析原提取transaction_edges.csv 2744行：500成功子写，92目标，248来源，92首填、286同值覆盖、122改值覆盖，410同址。616117源151写/1目标/0末写，616812源103写/91目标/91末写（89首填、2改值、12同值），与C解释相符。44程序检查false不能理解为无真实读取，而是原生同址校验未通过；同源扇出填充非复制父程序。C关于全2条件下relative JUMP PC+9 mod11成立，但不代表实际持续表达。未证明任一独立旧角色生产必要性，0合格候选是未识别。
后继transaction_edges.jsonl独立解析4273行：1717成功子写、92目标/92首填、255检查、232 true、55 blocks、540 generic_writes、83 revivals、1474 read_or_load、143 soft_failed_instruction、1 ALLOC、1 BIRTH、1 RECLAIM、3 RESEAL_IGNORED。对255检查逐tick匹配实际写边并重算source.op=1、source.ptr=目标、source.value=write_value，0缺失/0不符；232 true的来源均与派生read_or_load的reg_source完整匹配。此为派生账本内部独立一致性检查，不代替原卷阶段语义核验。首次true 631129、来源631126 READ75=0；首block631166地址48旧0候选2，末block636391地址60。636431满填后零block；其后636454/636496分别改写程序64/89，支持保护关闭。源码active_key由当前pending child及validated决定，release_on_full满填即返回None；44地址是终态保留的lease集合大小，不是仍活跃保护，出生后亦失活。保护拒写是真实门写因果作用，不等于其对出生的独立必要性。源码TraceCombined的actual_read是来源记录同址同值谓词，不能一般化为出生版本连续；此例READ75值由门改得到，非出生2连续保存。
纠正时间表述：620132已首次程序门改71（2→1）；RUN所述620288地址48是导致后续PC0 HALT的局部改写，不是首个程序改写。观察到新配对验证/租约保护与父代无配对的六拍填充不同；不能证明父代旧角色持续贡献，不能将共享冻结守卫记为新内生规则。

## 2. 异带恢复门禁
实际阅读observe.py、extract.py、preflight.json、result.json、NL53生成源码、Pool.step/run、FairPool、NL15 restore_state及验证/满填源码。NL53生成器固定NL52[:620113]+乙*16387+二续段，预算1100000；NL52预算900000。observe.bound_pool验证原归档checkpoint摘要、恢复后重新capture相等、已消费前缀一致、NL53输入哈希、原历史末拍投影、checked全消费与pair_only=false。原restore拒绝不同profile；派生payload显式替换_input_tape、budget、input_tape_sha256以及对应profile、run_id及摘要；节点/RNG及其它已保存字段保持。Pool.step不以budget决定转移，仅检查游标与输入长度；FairPool uid调度不由预算/带哈希决定，支持该恢复切点上的定域接续合理性。不能把修改envelope后restore成功当作历史等价证明；没有穷尽全部执行栈对带身份/预算/历史的读取闭包，且原UID41起点由NL15 restore_state重建并clear_observables，后续完整检查点只完整保存该恢复轨迹，不证明等于未经恢复的原NL53切点。输入前缀一致是必要非充分条件。结论：派生恢复轨迹可作为明确标注的实验对象，合法原历史接续的充分条件未全部验收。
观察包装沿原DriftProbe逐UID委派，不额外_fetch_code；正式写盘路径与同一起点无观察控制逐拍compare，末态capture与增量重建断言一致。支持该恢复轨迹限定非干扰，不能证明历史切点正确，也不是独立实现。extract核验阶段行、原生记录引用、成功写入前后槽与来源、首满填及出生；其两个重复提取共用程序与同一归档，不是第二次动力学实验。

## 3. 历史身份硬门禁
读取固定计算提交完整递归Git树（truncated=false），仅见NL53实验源码及本轮后继结果，未见原始nl53_uid42_continuation_seals.csv、历史UID43独立出生摘要或已验收NL53切点。NL54-R/REPORT.md记录历史133出生SHA匹配，但未列UID43逐项摘要，不能从汇总推导原始值。所需必需材料：原NL53 natural_full_replay 中636499,42,43,gen33的独立SEAL行及program_sha；若要求完整92格出生身份另需独立原始92格或其可信摘要。原历史归档确切包名未在本轮受审树证实，不猜造。可选历史完整切点用于强恢复证明。现有新生成program SHA 6df96962f44772130e6d42e596bdd3bf183ee38bf200544bb245e92c8e5bbb1e 不可自证；六条产物数量及出生时间一致非唯一身份。原NL53历史身份门禁OPEN，不验收为原自然链复现。原始卷已核验外层SHA，未独立解包或重跑；无历史材料不得靠扩大实验补齐。

## 4. 提交经理
提取与C解释：限定派生账本审计通过；后继：恢复轨迹内事实限定支持、原历史身份未验收；字节22/22通过。真实加工组织有变化，但旧功能保持、旧功能参与新功能形成及共同生产均未识别，9b未通过、10未证。未修改CURRENT/HANDOFF、冻结源码、工程，不扩窗、不重放前缀。经理决定历史缺件处理；不能以本审计替代其裁决。

## 5. 生命周期数学与单一保护诊断协议独立审查（2026-12-08）
输入HEAD 351d92afc43a2dd4e22ad3eadfe9f8ae832122d1；CURRENT第13节与R6 HANDOFF当前D审批。受审B 9a906d9e60845bdf4b74db7b07833ee78910474c（[数学](../../mathematics/NL54_R6_EFFECTIVE_RELATION_LIFECYCLE.md)）、C 16378fee88e6ad89b4b4cc2fa6ee1aa778bf3a1e（[协议](PROTECTION_CONTRIBUTION.md)）、计算9840d5b1bd1c51920bd22b755e7669359ce001a1。此前会话已实际审查，现补交，不重复计算。继承第1—4节。零新增机器拍、零反事实。

### 5.1 数学与真实调用链
实际读取preflight.json的17类MRO、observe.py、DriftProbe/FollowProbe/Probe、BootstrapPool、DataflowLeasePool、LocalFlowPool、ExplorationEntryPool、CompletionEntryPool、CyclicConstructionPool、ValidatedCopyLeases、TraceCombined、CombinedPool、MutationRevivalPool、DistributedGatePool、GatedPool、FairPool、Pool及isa.py。源码根 artifacts/NL54R5B/dependency/nl71/asm_core/。配置pair_only=False、protection=True、release_on_full=True、simultaneous、relative_flow=True、completion_entry=True、exploration_entry=False、mode=repair。
L1限定通过：ValidatedCopyLeases委派ISA后消费copy_checks[checked:]，仅actual_read且writer!=recipient加入validated；checked更新至长度。actual_read是来源谓词，不是独立因果证明。L2限定通过：CyclicConstructionPool.active_key在父子关联、pending、validated基础上排除满填；父存在是调用域条件而非额外检查。真实_fetch_code可由DriftProbe、LocalFlowPool、TraceCombined及底层ISA多次调用，集合并集幂等；不能用执行指令次数代替fetch次数，直接decode不扩张租约。L3限定通过：合法pending写非None、状态律和门只作用live、UID递增、无重新挖孔；满填、出生或删除后同一配对直接保护不可再激活；不是全机历史贡献消失。L4条件通过：同一门前背景、候选不同、active_key及lease命中时阻止分支返回False；解除后底层不否决才写入。L5条件通过：仅在所有未来可达状态失活且删除投影与转移及指定输出相容时成立；没有证明全状态闭包，原始历史输出不得宣称相等。失活不蕴含历史贡献消失。旧新P/Q四臂未识别，不准入，9b不升级。

### 5.2 实际独立派生账本复算
读取[transaction_edges.jsonl](../../artifacts/NL54R6/successor_nl53/transaction_edges.jsonl) 全4273行（400行分段JSON.parse）；独立聚合55 blocks、32拒写地址、1717成功子写、1474 read_or_load、540 generic_writes。重现45匹配链、45不同拒写记录、29末写目标。实际执行的等价JS如下（rows为原顺序解析的全部记录）：
```js
const B=rows.filter(x=>x.edge==="blocks"),W=rows.filter(x=>x.edge==="successful_child_write"),R=rows.filter(x=>x.edge==="read_or_load"),G=rows.filter(x=>x.edge==="generic_writes");
let last=new Map;for(let w of W)last.set(w.native.address,w);
let C=B.flatMap(b=>R.filter(r=>r.tick>=b.tick&&r.reg_source?.op===1&&r.reg_source.ptr===b.native.address&&r.reg_source.value===b.native.old&&!G.some(g=>g.tick>b.tick&&g.tick<=r.tick&&g.native.address===b.native.address&&g.native.changed)).flatMap(r=>W.filter(w=>w.reg_source?.tick===r.tick&&last.get(w.native.address)===w).map(w=>({b,r,w}))));
```
该筛选复现C口径，不是跨节点通用因果算法；需在原卷核对UID、recipient、阶段、所有写入和完整来源身份，不能仅靠tick或地址连接。45条不是45个独立功能，未排除selfwrites及同值重写。
唯一末次拒写链实际输出：blocks:54，636391 UID42 addr60 old0 new2；636395/406/417/428四次PC3 READ raw0101，分别读61/14/67/60；636428 trace:14253 的reg_source={op:1,pc:3,ptr:60,tick:636428,value:0}，native.reg=2是读取前寄存器而非结果；636431 copy_writes:2207，writer42 recipient43 address60 old_value=null write_value=0 actual_read=true，source_tick=636428。636427 generic_writes:1180 addr2 changed=0，program_before/after含PC3=0101。依赖此前已审满填636431及BIRTH636499。2101静态解码(7,1)，LocalFlow相对条件分支：reg==0时PC3→5，否则→4；不是已运行反事实。实际首次该字取指、完整版本连续性及原卷阶段语义未验收。

### 5.3 协议审查与计算前硬门禁
真实顺序FairPool._step状态律→TTL→MutationRevivalPool.instruction_order（UID排序、逐live节点门写、复活）→ISA→CyclicConstructionPool拍末满填记录。门链ExplorationEntryPool→CompletionEntryPool→ValidatedCopyLeases→DistributedGatePool；CombinedPool的MRO经MutationRevivalPool到DistributedGatePool，后者重新计算48格SHA，调用_veto_gate；已读类定义中默认绑定GatedPool._veto_gate返回False，上述探针类无覆盖，仍须恢复实例后核对无实例级覆写。保护拒写不进入底层，不增加generic计数；解除后generic_triggers、generic_changed、generic_program_changes各增1（成功改值条件下），generic_writes追加，blocks少1；门返回True而非False，simultaneous不会因此跳过ISA。外层completion_entry在pending未满时不合资格，exploration_entry=False；MutationRevival仍比较程序前后。不得在整次_gate_node返回后才恢复中介，因为外层检查可能已发生。
N/S：同一已验收完整切点、输入、缓存、游标、配置、观察路径；逐拍完整原生字段、RNG、节点、事件等价，诊断日志外置，无额外fetch。R：仅在636391 UID42、active_key=(42,43)、地址60、old0 candidate2、lease命中且真实触发条件成立时放行一次保护分支；scoped active_key只允许影响该次保护查询，必须立即恢复，不影响其他UID、后续取指和租约；不删除validated或leases。M：真实R底层门返回后且外层entry及revival检查前恢复单trit=0，保留真实generic日志/计数，不伪造原生记录；V：自然拒写返回后且外层检查前置2，保留blocks日志及计数，明确人工诊断。M/V各需同阶段同值sham。R/M/V日志与返回值并不相同，不能把M称自然状态恢复或把V称完全等价于R。需证明日志/计数/ordinal、缓存及其他消费者不会另行影响指定未来端口，或明确无法分离；默认_veto_gate忽略ordinal不等于全闭包证明。允许后续内生差异，不修改冻结物理。
硬门禁：原nl53_observation.tar.zst尚未独立解包；此前外层SHA通过不代替内部清单及阶段核验。计算前必须解包核对uid42_slots.csv、phases.csv、ledger.csv、增量检查点；确认门前完整节点及48格SHA、租约及pending孔数、真实PC/字、实际绑定、全部写通道（含其他节点写入、selfwrites及同值重写）、消费者与原生出生指纹；从最近合法完整拍边界恢复，逐拍匹配既有恢复轨迹，核验观察/包装非干扰。未完成不得执行R/M/V；如不能合法分离则停止，不换地址、不扩窗。
预注册Y：截至636499是否有UID42直接子代出生，另记UID43身份、出生拍及92格输出；中介端口为真实PC3字/有效执行、reg/source、成功WRITE和首次满填拍及636431前后孔数。R造成填孔或生产差异、M恢复指定端口/Y、V重现方向且匹配sham和特异性通过，方支持该次自然约束经程序字参与本周期生产；仅Y不变不能证明永久消失，材料变化不是自动收益；M/V失败则唯一中介未证。禁止推论全保护组织必要性、55次独立贡献或跨周期积累。

### 5.4 提交经理
B L1—L5限定条件通过；C派生链复算通过；唯一候选有诊断价值，协议条件性准入建议，非计算放行。D本项审查完成，原卷预检及全未来依赖闭包未完成，须由A另行裁决后方可开展批准范围内计算。原NL53历史身份OPEN（见第3节），结论限定派生恢复轨迹；旧新共同生产未识别、9b未通过、10未证。未重复机器运行、未修改CURRENT/HANDOFF或冻结基座。此补交保留此前审计的实际证据和边界。

## 6. 七臂正式结果独立科学审计（2026-12-08）
开工HEAD c8327d7c25a13db91987ef1dfdd3a39513b4c1e3；依据最新CURRENT及R6 HANDOFF，受审计算 e9fa4445a128148903762a19e84148791939a972，批准锚点 de069d4bcb63c4ff94be01f3d3d4d665f786444f；继承第5节及C预注册协议。零新增机器拍、零反事实。以下审计区分独立字节实算、源码审查、派生结果交叉核验及尚未独立验证的原卷。

### 6.1 封存完整性（独立实算）
从固定受审提交读取 protection_diagnostic/SHA256SUMS，逐项获取远端base64原始字节，解码并独立JS实现SHA256（abc标准向量通过）。17/17匹配，累计8,237,876字节。七卷分别：M 1163001、M_sham 1158236、N 1158365、R 1157917、S 1160466、V 1160813、V_sham 1159168字节；其余10项为RUN.md、diagnose.py、formal.log、formal_results.json、initial-preflight.log、preflight.json、preflight.log、verification.log、verified_results.json、verify.py。全部实际散列与受审清单逐项相等，非复述清单。本次工具仅能读取远端字节，未独立解压七卷或重建增量，未复跑动力学；不能将外层SHA验收替代原卷逐行验收。

### 6.2 两道硬门禁及真实干预路径
实际阅读[diagnose.py](../../artifacts/NL54R6/protection_diagnostic/diagnose.py)、[verify.py](../../artifacts/NL54R6/protection_diagnostic/verify.py)、[预检](../../artifacts/NL54R6/protection_diagnostic/preflight.json)、首次失败/成功日志、正式及复验结果。
第一门禁：load_boundary检查18项checkpoint/segment文件散列及两个重建终态，选next_tick=634449，至636499为2051拍。preflight两臂逐拍compare并以zip_longest核对原卷phases、slots、ledger全行及终态checkpoint，原卷出生槽与本轮N/S一致有代码断言。独立解析预检门前child_node确认唯一None为60，并将记录的SHA三段重新取模得(0,60,2)，不是独立从48格重算SHA。预检original_endpoint与原计算9840d5b1bd1c51920bd22b755e7669359ce001a1所继承result.json一致（本次从受审树读取）。预检记录636391拒写，636429/430同值自写60；636396/397同值自写61；PC3实际fetch记录四拍各四次，不能计为16次指令。check_write_channels覆盖generic_writes/blocks/selfwrites_all/copy_writes并匹配UID42；固定程序带不受48格状态律直接改写。原卷实际阶段及全部写通道是否完备仍未独立解包确认。
初次预检日志确有AssertionError，但栈行文本与最终源码不对应（版本已变），未封存失败时源码/现场。最终代码对before_node和child_node使用deepcopy，消除列表别名导致后续填孔污染门前观察的可能；该修正位置仅观察记录，不改变原生节点。不能凭现有失败日志独立确定唯一失败原因，或证明从未提前执行干预。正式入口要求存在成功preflight证书并核对切点摘要，报告顺序与日志一致；该门禁不具有防伪或独立运行证明效力。
第二门禁：method_inventory核对真实gate方法拥有者、instruction_order、active_key、_veto_gate绑定及默认False AST；Gate.install只在目标tick/UID/实例进入原生ValidatedCopyLeases._gate_node，断言SHA、原字0101、配对及租约、pending；临时key/veto恢复在finally，实际查询恰一次，validated/leases不变。R/M/M_sham放行真实DistributedGatePool，不手写替代；M/V及其sham在内层返回后、外层entry/revival前写中介，保留原生日志。S/N及V_sham/plain、R/M_sham使用逐拍compare；N本身仍有观察包装，plain才是未包装。fetch_log只委派一次真实fetch，不额外触发租约；观察器读取原始槽不等于实际执行。类方法临时替换为进程内共享，代码串行运行且finally恢复，不能推广到并发执行。
日志消费者扫描仅AST直接self.attr，不穷尽getattr/别名/外部函数或动态调用；结合前轮真实冻结MRO人工检查、默认veto忽略ordinal、simultaneous不跳ISA、M/V反向对照，支持定域日志路径可分离，不构成全未来状态闭包证明。两道门禁有实质代码和封存报告支持，D尚未独立验证内部原卷，故为限定证据支持而非全部硬门禁独立复验通过。verify.py离线重建及比较，不能代替独立运行；其出生账本检查只比较身份/拍/代，不逐格比对birth事件程序与summary，须原卷核查。

### 6.3 七臂派生结果独立交叉核验
实际解析verified_results.json、formal_results.json、preflight.json与继承原运行result.json；五个正式臂共有字段逐项相等，四出生臂完整birth.slots与继承原运行相等。固定Y/孔数/实际PC3结果：
|臂|门返回/内层值/外层值|636395 op与下一PC|636431孔数|Y|终点孔|
|---|---|---|---|---|---|
|N|自然（无gate诊断记录）|READ→4|0|1|无|
|S|False/0/0|READ→4|0|1|无|
|R|True/2/2|BRANCH→5|1|0|60|
|M|True/2/0|READ→4|0|1|无|
|V|False/0/2|BRANCH→5|1|0|60|
|M_sham|True/2/2|BRANCH→5|1|0|60|
|V_sham|False/0/0|READ→4|0|1|无|
四阳性臂copy_writes:2207均为636431 writer42 recipient43 addr60 old=null new0，来源636428 READ60=0、actual_read=true；636499同UID43/gen33及92格。三阴性臂无目标末孔写，UID43仍pending，不能推出永久不育。R/M/M_sham三计数各+1、veto一次False；S/V/V_sham无底层veto、三计数不增；全部skipped_isa增量0、目标查询一次。N/S、R/M_sham、N/V_sham报告终态无原生字段或payload差异且阶段差异0；N/M、R/V阶段差异0、终态仅blocks、generic_changed、generic_program_changes、generic_triggers、generic_writes五字段不同，非完整原生状态相等。
N/R阶段差异651=636391的post_gate/post_isa/post_tick三行+636392..636499的108×6行，与首末差异边界一致；阶段表仅nodes/reg_source及阶段键，不含所有原生字段。此处独立重算的是摘要数字与时间区间，不是独立读取651行。三组sham逐拍完整字段等价及N/M、R/V阶段逐行等价是受审运行报告和代码支持的事实，尚未由D独立读取原卷全行核实。

### 6.4 科学裁决建议及剩余边界
预注册方向全部匹配：真实单次解除R使0101 READ变2101相对条件分支，指定填孔及Y消失；保留R日志但恢复程序值M恢复端口/Y；保留自然拒写日志但反向置值V重现R，匹配sham通过报告。支持在已审派生恢复轨迹及固定636499期限内，该自然形成关系的单次实际保护约束经程序字参与成功生产，因果证据为限定阳性，非全组织必要性、非旧新共同生产或跨周期积累证书。双向诊断支持指定值中介，不证明所有可能路径的唯一中介。完整原NL53独立历史指纹仍OPEN；9b未通过，10未证。
建议A按限定证据验收，不将本轮称为独立原卷复算或全硬门禁独立验收；若要求更强验收，缺项为独立解包七卷及原卷、内部manifest/增量和全行阶段/slot/ledger、原始出生程序核对，以及失败版本出处与执行顺序证据。无权新增计算、扩窗、换靶或修改物理。D本轮指定源码/字节/派生结果审计完成，独立原卷门禁仍未验收；A最终裁决。未更新CURRENT/HANDOFF。
