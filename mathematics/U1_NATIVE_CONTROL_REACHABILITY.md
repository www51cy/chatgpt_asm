# U1原生有限控制可达性与生产端口保持
B数学研究；2026-12-08；开工HEAD fea769b911426de1b755941acbd474c25bc3b10c；CURRENT §40及HANDOFF blob 2cf90890940486e7a569df223e2c597a933119af。
冻结G14-J historical candidate BootstrapPool，source pin 510d1520f，默认mechanisms/UID调度。继承 [生产不变量](U1_PRODUCTION_REACHABILITY_INVARIANTS.md) blob806aa9582da089a3718ebeb44ae8b476f4ae2238、[C v1.2](../science/U1_PHASE_STATE_CONTRACT.json) c9a4c7ad29771e165503d97969a4fd2aa6d8b6aa、[D生产审计](../science/U1_PRODUCTION_REACHABILITY_AUDIT.md) b05a2f794e4d1b1e85f70b79623ba72092d72101、[C跨代研究](../science/U1_NATIVE_CROSS_GENERATION_FUNCTION.md) 82a40eab162854b9421a515bb2d4ceac173b0392及其184格版本表blob180098b63633b7ecf96557588ea7c1d61553f473（继承报告，未独立重建其184行）。固定证据树02ed7c380bebcf29f4864d8dbbb5ff2b1b0a3b07，预注册585c27d168167dd4b3cedc3a1824c977cdfaa57e。只静态数学与已有账本字符串核算，零机器拍、零恢复、零额外fetch、零输入搜索、零反事实。

## 1. 实际端口的阶段定义
完整状态X与合法域沿用前序B。p为指定live父，c为其待生子，M为孔集。以tick t内的**实际ISA槽入口**为端口切点（不是拍首或门前），记P为当时44格程序。D(P,k)=(3a+b,3c+d)；N(D)对WRITE取arg mod2，对NEXT取(0,2,3)[arg mod3]，其他不变。纯数学解码直接读已存在的字，不调用_fetch_code。真实取指会扩张leases，不能拿数学解码替换物理过程。
定义W_raw(P)={k: op=2}；W(X)={k: N(D(P,k))=(2,0)}，是当前实际版本中语义为子写的候选PC集合，而非已执行集合；W_self另计。K_t是所有指定允许历史的槽入口可执行PC集合（需独立上界证明；单轨迹实际PC只是V），未获槽记⊥。G_t(p,c)为p存在/live/非halt/fault、合法PC及ptr/reg、p.child=c且目标存在；若要求填孔，另加c.pending且ptr∈M。资源门G_alloc为len(nodes)<capacity且普通ALLOC而非persistent复用；复用已存在本父pending不受满容量限制。G_seal为目标存在、pending且M空，不能以满填快照替代。
一次成功新孔写的充要条件（合法域、正常实际槽）：k∈W(X)，实际执行此槽且G_t及孔条件成立。不同版本的W、G及K必须在同一槽位置相交；拍首W空不保证门后仍空，门后W空不保证父代同拍上游写后仍空。若所有槽入口W∩K为空，或所有交点G不成立，则零填；只有实际执行/成功及old=None才能计首次填孔。
定义必要生产槽见证V_req：每孔首次成功WRITE一次，按实际顺序任意选两相邻首次写之间至少一次改变ptr的NEXT，最终实际成功SEAL；首ptr不在孔集还需先NEXT。各槽互异，前序B的L=2m+1[ptr不在M]（m>0）及L=1（m=0）成立。V_all为原生trace/flow实际候选/路径槽，非全成功；U为经独立证明覆盖所有允许后缀的机会超近似。不能设U=V_all或直接以观测零WRITE作为证明前提。

## 2. 有限版本-控制闭包定理（PROVED，条件证书）
对半开区间[s,e)，固定tape和预算/拒绝/异常语义，或预定义合法后缀族。对每拍构造拍首抽象集合Q_t，至少联合保存p存在/live/pc/halt/fault/ptr/reg/程序P、c存在/parent/child/孔集、两born、资源及门/输入/上游写所需的约束。可保守扩展为集合，不独立拼接不相容条件去证明存在性。具体状态落入Q_s必须有真实合法来源认证。
证书要求：
(1) C0/C1：历史状态律只改live的48格，输入类(n mod2187,b)不足以代表完整tape身份；内容仍影响门和NEXT/LOAD/branch。TTL在门前删除，删除p/c进入不可恢复的事务终止分支，按前序唯一写者定理不得重用UID。其他节点删除允许改变资源。
(2) C2：为每个Q_t状态及允许输入，给出门候选集合H_t，覆盖真实状态律更新后48格的SHA256三个8字节块取模27、92、3所得候选，含未触发。保护由validated/leases及pending有孔的active_key决定，默认veto=False；可以保守地将候选的提交和阻止两种后果都纳入（不以此证明存在性），同值写不复活；必须覆盖所有可能的程序版本变化及其复活/PC重定位。CompletionEntry只有休眠且当前pending满填才可按变更地址重定位，exploration_entry=False；复活在有效程序变化时清halt/fault并PC mod11。若门候选未知，允许所有单trit候选及对应控制后果，不能只取已观测gate写而称覆盖所有可能。亦可使用独立认证的固定输入有限逐拍门前像证书，逐拍证明候选完整性；它是条件证明义务而不是在本轮重放。
(3) C3及同拍上游：UID队列在整批门/TTL后预建，新生不加入。按实际顺序覆盖所有可能的先行父WRITE(p)（包括已出生p），若唯一入边已永久消失，可删这一写者。租约不阻止ISA写，且LocalFlow特判绕过下层_instr_loop但仍经_fetch_code扩张lease。取指版本应在所有先行写之后，PC与程序联合保留。门保护产生的不同版本须随Q传播；若保守覆盖门提交/阻止，则不必精确模拟lease变化，但不能把保护记录删除当作完整状态等价。
(4) C4-C8：对每个可能的实际槽入口逐个按下表转移。若p absent/dormant未执行则不填孔，invalid PC可fault且不符合soft eligible。普通ALLOC可能新建并改child（旧事务永久失联），persistent reuse保留c、pc+1；容量拒绝保持pc。SEAL有孔/缺子失败，原有效槽soft failure清fault并pc=(oldpc+1)%11；满填pending成功BIRTH；已live reseal不出生。HALT置halt，若child live可删自身。NEXT按归一模式更新ptr、PC模11；BRANCH根据reg可两路（若reg未知），JUMP按相对式。READ/LOAD更新reg，普通成功pc+1不自动模11；self WRITE可改下一拍程序版本，必须纳入Q。child WRITE在目标存在时写一格，不论目标是否live。不得把trace中的候选当成功。关系消费逐UID、拍末快照仅记账不填孔；wrap_missing=False,pair_only=False。
(5) 检查所有可达抽象槽入口：若任一可能子写对c首次填孔，证书不成立；否则在每拍所有分支上M不变（删除或失联分支另标永久不能生产）。所有抽象后继须包含于Q_(t+1)，且正常边界状态、时钟及终止均覆盖。若初始M非空，SEAL始终失败或无目标，故[s,e)零填、零该UID BIRTH。只要某一个合法分支脱离K或引入可能填孔就不能声称本证书通过（不是实际正例）。
证明：初始包含；(1)-(3)依调用顺序覆盖槽入口；(4)覆盖所有实际写者及控制/资源/关系后果；(5)利用唯一写者及孔单调性排除所有首次写，并归纳包含下一边界。异常仅保留已证正常前缀，不能将异常忽略成完整轨迹。由归纳对所有所声明输入后缀成立。固定tape的集合可退化成精确单路径，但仅当实际门前像/入口/所有写者已认证；有限观测记录一致不代替此前提。
一个更强但易验的特例：p/c存在不超TTL、无入边、M非空且p指向c，初始有效pc在K；对所有允许程序版本P，K中每个字只属于以下闭合转移：ALLOC复用→k+1∈K，SEAL失败soft→(k+1)%11∈K，NEXT→(k+1)%11∈K，JUMP→(k+1+arg)%11∈K；门不引入休眠重定位、不改这些转移，其他节点不写p。则K是逐槽闭集，M恒定且无BIRTH。若允许HALT，可额外纳入休眠状态及其所有可能复活入口，不得继续假设每拍有效。此特例不以“零WRITE观测”作为前提，而是以独立程序版本集合和门候选覆盖证明。
推广槽界：若上述抽象转移在每拍给出可能成功新孔写集合U_W、可能ptr更新U_N、可能SEAL U_S，则任何BIRTH前至少m个互异U_W槽、m-1+1[r不在M]个互异U_N槽及一个U_S槽，且SEAL晚于全部首次写。若某一集合数量不足或不存在满足这些数量、互异性、先后顺序的槽分配，即有限不可出生。此必要条件严格可强于粗A≥L；即使满足仍不保证地址覆盖、reg来源或具体路径。可按时间顺序进行有限匹配/自动机计数，不能把资源和功能在不同时间的各自可达合并为同一可达路径。

## 3. 唯一实例：UID2→3，静态版本链核算
固定s18670、e19726（最后含19725），tape SHA a4ee9d159a0cb83ea632980fe36dae1f8d15d38419dc714af6a65881c3c86948。已由D核验终点checkpoint，继承C的ALLOC3初始程序及PC/ptr来源，原生事件表有18669先RECLAIM0后ALLOC2→3，合法唯一入边已失去；p.born11586、c.born18669、TTL20000，区间均不到期。p无入边的结论依赖合法历史身份及唯一写者定理；其他live节点不能接管3。资源容量3已满不阻止复用或SEAL。初始P=22202111111100011200102111200021111011121000；初始pc8由ALLOC7成功pc+1推导。初始m92、r=8由C的首NEXT前ptr及ALLOC构造推导，不独立认证完整边界。
本轮实际读取证据树的 ledger_events.json（blob b440698e35c178f8ce5472740d6a917b8495f5a9），解析1323门记录、67复活、6事件；另读certificates_summary.json（78a749b7ddad93d6a2261dab720d436fc8b1a458）和SHA256SUMS（5ff7bd367405b8ccd0e6b08fca9d4e72fc045c7c）。清单列29 checkpoint，**没有checkpoint_s18670.json**；未声称存在其他可认证增量入口，未恢复/重放。未独立散列该账本原字节、原tape或中间payload；以受审证据树Git blob定位，继承D终点独立核验。
静态核算（实际执行JS，仅字符串及有限PC算术，不调用U1）：32条UID2门记录在区间内，9个不同程序版本，8次有效程序改写。逐条program_before与累积P相等、按地址new改写后与program_after相等；每拍按当时P解码候选K并应用特例控制转移。得到下表（PC为该静态推导的当前槽入口，而非独立新取指）：
|tick|地址|old→new|推导PC|该PC字|
|---:|---:|---|---:|---|
|19042|79|1→0|10|1000|
|19312|65|2→0|10|1000|
|19343|66|0→1|0|2220|
|19374|65|0→1|7|0020|
|19388|87|2→0|0|2220|
|19543|73|1→2|0|2220|
|19709|53|1→0|7|0020|
|19725|85|1→2|8|1110|
其中三次改及PC4、一次PC6、一次PC1均不在K；PC7的79修改仅改ALLOC参数；PC9的87修改仅改SEAL参数；最后85把PC9的1110改成1210（HALT）。最后一次改变**打破时间无关的K内所有字均安全的特例**，但该拍实际推导PC8仍安全；下一拍PC9才HALT，因此需要时变联合(PC,P)闭包而非全K×全版本交叉乘积。不能把19725改写排除在本半开区间之外。剩余候选PC0 JUMP6→7、PC7 ALLOC复用→8、PC8 SEAL失败→9、PC9（至19724）SEAL失败→10、PC10 NEXT0→0。推导1056槽：ALLOC211、NEXT211、SEAL423、JUMP211；无WRITE，无PC脱离K；区间终点s19726 pc9，程序22202011111100011110102112200020111012101000。与D/C较长窗汇总相容：其1061槽另外包含18669的实际ALLOC及4次HALT。本轮没有逐槽独立重读终点36MB原生trace，故相容性不是1056槽逐条独立核验。
复核脚本逻辑（输入为上述JSON解析对象j）：
    let P="22202111111100011200102111200021111011121000", pc=8;
    const K=[0,7,8,9,10], g=j.gate_writes.filter(x=>x.uid===2&&x.tick>=18670&&x.tick<19726);
    let errors=[], counts={}, versions=new Set([P]);
    for(let t=18670;t<19726;t++){
      const e=g.find(x=>x.tick===t);
      if(e){
        if(e.program_before!==P)errors.push([t,"before"]);
        let q=P;
        if(e.address>=48)q=P.slice(0,e.address-48)+e.new+P.slice(e.address-47);
        if(q!==e.program_after)errors.push([t,"after"]);
        P=q;versions.add(P);
      }
      const w=P.slice(4*pc,4*pc+4),op=3*Number(w[0])+Number(w[1]),arg=3*Number(w[2])+Number(w[3]);
      counts[op]=(counts[op]||0)+1;
      if(!K.includes(pc)||![0,3,4,8].includes(op))errors.push([t,pc,op]);
      pc=op===8?(pc+1+arg)%11:(pc+1)%11;
    }
实际errors=[]；脚本仅验证给定记录的字符串转移及PC算术，不验证未记录候选、同拍重复记录、old字段全量或门SHA前像，也不证明原始输入动力学。一般证书须另查所有门候选和记录完整性，不得用find在存在多条同UID同拍记录时静默选取。当前静态计算只对该给定账本有条件解释。
**实例判定：CONDITIONAL账本版本/控制算术一致；OPEN真实起点认证与所有门候选覆盖，不能宣称已证明[s,e)真实固定输入闭包。** D已验收更长窗实际无WRITE/零填是历史事实，不从该事实定义U。没有已认证s18670完整payload及每拍门前48格或可独立验证的转移证书；gate记录的hash字段不自行证明其前像或缺失拍无触发/被阻止。任何一项合法实际WRITE、PC脱离K、有效门版本/阶段不匹配均反证此实例证书。若允许任意候选改PC7字0021的首两位之一，可能引入其他控制；更直接地，PC0字2220可经多拍合法候选变化产生WRITE字，故没有跨任意后缀或无限时间的零填证书。s20001粗寿命松弛11401（若允许到父TTL）仍正，永久不可育未证。

## 4. 资源开放与生产功能保持的相对时间条件
定义资源许可时间集合R_alloc={t:普通ALLOC守卫可满足且实际合法槽}，对固定pending c定义R_c={t:目标存在且p仍持引用、未到期、可执行}。定义F_W={t:实际槽版本及控制允许child WRITE}，F_N、F_S类似；这里F不预先要求首次孔写，成功还需ptr∈M及reg合法。生产必须存在有序见证：先真实ALLOC（或起点已有pending），随后每孔至少一次t∈R_c∩F_W并实际地址覆盖，必要NEXT间隔，最后t∈R_c∩F_S且已满。仅R_alloc与F_W分别非空不够；W可在ALLOC之前消失，或ALLOC之后出现；不要求同一拍同时ALLOC/WRITE（反而单槽不能同时发生）。定义带剩余期限的联合机会为上述完整路径集合，不是R与W的计数乘积。若历史机制使一个已验证生产端口在R_c有效期内保持或重新可达，并改变联合路径集合/指定实际产出，则它改变生产机会；需要真实因果对照方能称历史贡献。端口材料存在、进入控制流、合法成功写、独立功能身份、生产因果收益依次不同。
继承C/D：两次同父生产出生程序相同、内容差30/48（派生重建），持续拍8133/3454及1021/628成功子写为C推导，非独立本轮核算或机制积累；UID1、2年龄997实际控制分叉、UID2出生后可能父内容写11935，不能排除其他背景差异。出生程序中的child WRITE候选PC0/3和self WRITE PC9，不能把三个都称child WRITE。UID2在18669资源开放时全程序无WRITE，随后实际区间未写，说明此自然轨迹资源/功能可用时间错位；不证明特定变异的必要性、恢复任一WRITE即生产或内容差异是唯一原因。相同出生程序不等于相同未来功能：内容律/门、外部父写、资源、控制、关系/输入均可能不同。
功能保持须预先指定端口签名、来源及相同允许环境/资源背景的因果收益；内容替换后仍有内生连续来源和可比较实际加工收益才称保持。消失需声明有限期限阴性或证明全未来行为等价/不可达，不能以W在一拍空或lease失活直接推论。机制替换要求新角色有效、旧角色不再贡献且角色可比；递归积累要求旧、新独立来源及角色在同一后继生产中均有因果贡献，并跨下一周期再次扩张。形成因果与继续贡献分开；同父两次出生不是此证书。本数学推进到资源-控制联合可达性，尚未到第9阶的共同有效历史贡献。

## 5. 最小后续证伪协议（建议，不批准运行）
仅固定UID2→3、原tape、s18670及e19726。优先从已封存证据取得可认证完整边界或足以证明所选投影的独立证书；若无，报告OPEN，不扩大历史搜索。D先核对账本身份、32记录唯一(tick,uid)、程序前后像、初始alloc_band、真实trace/flow/soft、父删除与无其他写者、区间起止；如不能取得完整门前像则不能升级为固定输入闭包。若A以后另批最小计算，先冻结精确切点、原输入和终点，验证完整身份；逐拍记录门前48格/候选/拒写及复活、实际槽版本与PC、ptr/reg/目标孔集、resource、checked/lease、事件，禁止额外fetch；反证即停。先比较自然记录与数学预测，不安装WRITE、不预定干预地址、不搜索输入。只有确认实际合法端口/来源并有可分离自然候选，才另行预注册同值sham及最小来源/中介对照，以相同期限的真实首次孔写与后续SEAL为指标；如果仅改变opcode而不改变加工或生产，保留限定阴性；无合格切点/干预或sham不等价即停止，不能以延寿补救。本轮无任何计算授权扩大。

## 6. 源码与交付边界
本轮实际回读源码根 bases/U1/G14J/source/asm_core/：
bootstrap.py e2d04ef938c438e3a9f7cc3fb62a657cfd6f24a8 (_MECHANISMS/BootstrapPool)；_bootstrap/pool.py 3977419428dd35781f2e7ff950044406332961ae (_update_states/_instr_loop)；fairpool.py 24cbf49e91736e172f84674b564ba87dd7e52341 (_step/instruction_order)；mutation_revival.py 8671fbaabf7cd2091a0da42e23a73f6dcdc45559 (instruction_order)；distributed_gate.py 28f9caf467dc5cc781cddef803ba6609c49e3e06 (_gate_node)；validated_copy_leases.py af88627b210b18614f7db3022916ddf3ad8ecd57 (active_key/_fetch_code/_gate_node/_instr_loop)；cyclic_construction.py 360cb6d367a1fd0acdb299e8a72c2146eb99d62a (active_key/_step)；completion_entry.py f4200cbb11b841aa47d896d257a743f298722b81、exploration_entry.py 9b55afd454af945c9df252fb93a23c9ea022c37b (_gate_node)；local_flow.py a0da124dd492ad2910cdaaba88f25500a2371d2f、dataflow_leases.py 6eb00364a2a253f702a5cfb15791c5f28f34330e (_fetch_code/_instr_loop)；combined_trial.py abf93054bef8e3d31334ab155f234b06cf3cca4b (_instr_loop)；verify_transfer.py 3ec7dd8a3b1e8a1a2c1a232169d377eedf9a756a (observe)；isa.py add2f8b55027abd25866650de24d03b876fceba0 (decode_code)。状态律三态不变量、默认veto及UID唯一写者沿用受审前序数学，非本轮重新全源审计。
PROVED：端口/资源相位条件、有限版本控制闭包归纳定理及必要槽匹配上界（在明确覆盖前提下）。CONDITIONAL：本轮给定账本静态算术，历史作用及功能保持的因果准入。OPEN：s18670完整合法状态、独立门前像/候选完备性、真实固定输入闭包实例、任何更长/任意输入可达性及第9阶积累。自主数学选择时变联合(PC,P)证书及槽匹配条件，待D审查；未修改旧数学、C、工程、原始数据、CURRENT/HANDOFF、U1/L567。39外层/28中间payload/119源字节/tape独立核验遗留保持。第8阶局部阳性保持，第9阶未通过，第10阶未证；下一角色A裁决D联合审查。
