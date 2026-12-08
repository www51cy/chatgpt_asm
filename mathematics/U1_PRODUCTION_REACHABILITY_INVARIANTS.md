# U1实际生产可达性与不变集：唯一写者、寿命与槽预算
角色B；2026-12-08；实际输入HEAD aad9e2a243b60391ad2539e4d9950ea2a7d33d08。
A批准CURRENT §32及 [HANDOFF](../artifacts/U1_FUTURE_STATE_CLOSURE/HANDOFF.md)。仅静态数学，零机器拍、零重放、零反事实、零输入搜索。冻结G14-J historical candidate BootstrapPool / historical-bootstrap-path-b / source pin 510d1520f。
继承 [B闭包数学](U1_FUTURE_STATE_CLOSURE_REACHABILITY.md) blob 3dc4d4a0f744e0e2f595786840d995700f20a969；[C v1.2](../science/U1_PHASE_STATE_CONTRACT.json) blob c9a4c7ad29771e165503d97969a4fd2aa6d8b6aa；[D最终审计](../science/U1_FUTURE_STATE_CLOSURE_AUDIT.md) cb1d59fcd6c053671dfd420235fe96fccf72d144 / blob a07ef861356ab7d93ad8a8dd42ced63834d1ca1f；[工程补证](../artifacts/U1_FUTURE_STATE_CLOSURE/corrective_round_29/RESULT.md) bd126942dcef2602f59db76c80f6242c4206a459 / blob 3ec2aaa3c81bea1e80c14c74eabef14cadae2e96。不重新认证工程或全源哈希；已知旧预算违规及fixture非自然可达边界保持。

## 1. 定义：生产不是终态节点计数
X为完整合法tick边界状态，包含前序B/C定义的动态、API、输出控制和所有尚未证可省略字段。固定实际MRO及配置，capacity>=1，ttl为非负整数或None。初态是单创始者、48个合法三态、44零程序、ptr=reg=pc=0、child=-1；只允许从该初态经正常原生转移获得后继，不允许注入节点、修改引用或切换profile。恢复入口必须另证来源合法，不以payload自证历史身份。

令s为下一拍、T为不可变合法Unicode输入tape，预算B。研究协议限定s<=t<min(B,len(T))，h=min(指定期限, B-s, len(T)-s)且h>=0；step本身不强制budget，此限制是研究运行协议而非ISA守卫。API拒绝、运行异常（可能已有部分副作用）、正常终止分别标记；仅完成的tick用于以下正常轨迹定理，异常不能自动续算或被当无出生证据。有限期限事件目标为指定成功SEAL分支产生的 BIRTH(t,p,c,gen,program)，取事件新增后缀；RESEAL_IGNORED、ALLOC、满填快照及拍末节点存在均非BIRTH。固定T有唯一正常轨迹（或带拒绝/异常的有限前缀）。R_h(X,T)为该轨迹在[s,s+h)的BIRTH边集合。若有预先定义的合法环境后缀族L，则条件可达为其并集，保证可达为其交集（非空L）；每个反事实环境从共同合法历史切点、合法后缀和明确输入身份开始，不把修改tape当同一原始历史。固定tape观察期限不是输入选择集合。historical local使用sigma(ch)=(n mod2187,b)，是状态律充分输入类，非完整tape身份或可任意选取的门随机量。人工fixture仅是结构条件见证，独立标记。

目标分别为 (i) 某个已存在live父p产生指定新BIRTH边；(ii) 旧历史角色A对真实加工端口及指定生产收益的因果保持；(iii) 旧A与新B可分离且共同有效参与生产，并在后续周期再次扩张。三者不互相自动推出。

## 2. 源码限定与逐阶段保持
源码根 bases/U1/G14J/source/asm_core/；本轮实际读取下列路径（blob为Git身份）：
|路径|blob|关键符号|
|---|---|---|
|bootstrap.py|e2d04ef938c438e3a9f7cc3fb62a657cfd6f24a8|BootstrapPool.__init__, _step, _MECHANISMS|
|_bootstrap/pool.py|3977419428dd35781f2e7ff950044406332961ae|Pool.__init__, _update_states, _instr_loop, step, run|
|_bootstrap/node.py|dc48733cd3f333e8dd87a54b44c25225265cb0a3|Node.__init__|
|_bootstrap/fairpool.py|24cbf49e91736e172f84674b564ba87dd7e52341|FairPool._step, instruction_order|
|_bootstrap/combined_trial.py|abf93054bef8e3d31334ab155f234b06cf3cca4b|CombinedPool._instr_loop|
|_bootstrap/mutation_revival.py|8671fbaabf7cd2091a0da42e23a73f6dcdc45559|MutationRevivalPool.instruction_order|
|_bootstrap/distributed_gate.py|28f9caf467dc5cc781cddef803ba6609c49e3e06|DistributedGatePool._gate_node|
|_bootstrap/arms.py|345f3a9567b9dcd182e2672bc207781c03cd82ef|GatedPool._veto_gate|
|_bootstrap/validated_copy_leases.py|af88627b210b18614f7db3022916ddf3ad8ecd57|active_key,_fetch_code,_gate_node,_instr_loop|
|_bootstrap/cyclic_construction.py|360cb6d367a1fd0acdb299e8a72c2146eb99d62a|active_key,_instr_loop,_step|
|_bootstrap/dataflow_leases.py|6eb00364a2a253f702a5cfb15791c5f28f34330e|_instr_loop,_fetch_code|
|_bootstrap/local_flow.py|a0da124dd492ad2910cdaaba88f25500a2371d2f|_instr_loop,_fetch_code|
|_bootstrap/completion_entry.py|f4200cbb11b841aa47d896d257a743f298722b81|_gate_node|
|_bootstrap/exploration_entry.py|9b55afd454af945c9df252fb93a23c9ea022c37b|_gate_node|
|_bootstrap/verify_transfer.py|3ec7dd8a3b1e8a1a2c1a232169d377eedf9a756a|TraceCombined.observe,_instr_loop|
|_bootstrap/state.py|722d96759edaeddd51686809b99d261b1abdeff9|candidate_step|
|_bootstrap/law.py|e40f71a107e5f806671a332a9c101afcc499863c|local|

实际MRO为BootstrapPool→DataflowLeasePool→LocalFlowPool→ExplorationEntryPool→CompletionEntryPool→CyclicConstructionPool→ValidatedCopyLeases→TraceCombined→CombinedPool→MutationRevivalPool→DistributedGatePool→GatedPool→FairPool→Pool。C0–C9为受审阶段契约，不是全字段无遗漏证明。以下证明使用具体写者及守卫，不从UNKNOWN推断不存在依赖。默认uid调度、simultaneous、repair、persistent、protection、release_on_full、completion_entry、local_next、relative_flow、normalize_operands、soft_failures均按实际配置；exploration_entry、wrap_missing、pair_only、boundary_flag为False。

### 引理I（PROVED，合法原生可达域）
(a) nextid只递增，UID不复用。任意存在节点q若q.child=c>=0且c仍存在，则c.parent=q.uid；只有ALLOC创建该引用，且c.uid>q.uid。每个非创始UID只有一个历史分配父；不可能被第二个父的child引用指向。父若覆盖child指针或被删，则旧c永远失去这条入边。证明：初态无child；普通ALLOC分配nextid并设置唯一父及父child；persistent reuse只递增PC和计数，不重绑；其他路径不赋child或parent；删除不重新分配旧UID。不存在节点时的悬空引用不能恢复到原UID。
(b) live节点所有92格属于三态，pending节点每格属于三态或None，reg为三态，ptr在[0,91]。初态由构造保证；新pending为92个None且reg=ptr=0；C0状态律只更新live的48格且保持三态；C2门只改live自身一格，值为三态；C4 READ/LOAD只从live合法地址读取，NEXT按模92/置零更新ptr，其他指令不改ptr；C6 WRITE只写三态reg，self写仅live；C8 SEAL检查所有格非None才置live并重置born。C2复活、C7关系记录/回绕（当前关闭）、C9协议无其他内存/引用写者。联合归纳避免先假定reg不变量再用其证明内存不变量的循环。
(c) 每拍在门阶段前已完成TTL删除；随后一次性构造live UID有序队列。Dataflow逐UID委派，LocalFlow特判或下层Combined/Pool执行至多一条原生ISA指令；多次fetch/Trace、soft-failure、复活均不另执行第二指令。新ALLOC pending不在队列，新SEAL live也不在预建队列。已经live的子可在父写后同拍执行，父UID较小；无反向指针边。门不占ISA槽（simultaneous），但可以改变指令或复活资格。HALT可删自身，不删别人的子；TTL可删任意到期节点。无未来阶段能让已删UID复活。
(d) 对固定pending c，孔集 M(c)={j:mem_c[j]=None}。在c存在且未出生期间，M仅在其唯一分配父的成功WRITE(child)指向一个孔时减少该一元素，永不增。无其他live节点可写该pending c；其自身状态律、门、ISA不执行；ALLOC reuse不填孔；SEAL不补孔；关系及快照不补孔。若父失去引用、父死亡或c删除，不能通过另一父接管该UID。
本引理的关键是合法历史来源，不适用任意人工构造的多父指针、负ptr、空值live或外部observer写入。C6.live_child条件不与(b)(d)冲突：已出生子可被继续改写，始终三态；这不再是填孔。

## 3. 可检验生产障碍及最早出生下界

### 定理A：孤儿/失联pending的永久无出生证书（PROVED）
取任意合法边界存在pending c，p=c.parent。若p不在nodes，或p.child≠c.uid，则c在所有原生未来永远不能BIRTH。证明：I(a)保证没有任何未来ALLOC/复用能恢复这条特定UID引用，I(d)保证没有其他写者；SEAL也仅按当前父child指针取目标，故即使c已经满填也不可能被任何节点SEAL。TTL删除只消除c，不改变结论。故障/halt并不等价于父死亡；只要父仍在且引用存在，门可复活，不能使用此证书。该证书非“当前无出生”式同义反复，仅需读节点映射/引用和合法性，不依赖未来哈希或任何输入。未核验某条实际历史是否存在孤儿pending切点。

### 定理B：槽-孔-寿命障碍（PROVED）
对合法边界s、现存pending c及唯一父p，若定理A不触发，p必已live（ALLOC仅由live执行，live不回退）。记m=|M(c)|，r=p.ptr，d_p=p.born+ttl、d_c=c.born+ttl；ttl=None时期限为+∞。在c首次BIRTH前两节点born均不变；若父被提前HALT回收或失去引用，机会更少。定义可用拍上界
A=max(0,min(s+h,d_p,d_c)-s)。
TTL在t=d删除，故边界是严格t<d；不能把到期当拍算入槽。最少父ISA槽数为
L(m,r)=1（m=0）；
L(m,r)=m+(m-1)+1+1[r不在M(c)] = 2m+1[r不在M(c)]（m>0）。
理由：m个不同孔至少m个成功WRITE，最后还须独立SEAL；每两次首次填不同地址之间必须至少一次ptr更新（只有NEXT改变ptr，不能同槽WRITE），故m-1次；若当前ptr不在孔集中，第一次填孔前还至少一次NEXT。任意额外READ、失败、复用、跳转、覆盖、门阻止或等待只增加槽需求。门/state/父代上游写入可改变p.mem与实际opcode，但不能改变p.ptr或代替填孔/SEAL；复活/CompletionEntry只改控制，不增加槽。新生节点和其他节点不能接管固定c。故若 A<L，则该c期限内不可BIRTH；若 min(d_p,d_c)-s<L 且ttl有限，任何延长h也不能令该c出生（永久事务障碍）。最早可能出生tick≥s+L-1；这是必要下界，不是该时刻一定出生的承诺。
具体可检验例（数学数值，非自然轨迹）：m=6,r属于孔集，父剩余11拍、子剩余20拍，A≤11<12，永久不可出生；m=0且A≥1不构成障碍，仍需真实SEAL。m=1但r不在孔集需要至少3槽。即使无限TTL，h<L仍有期限障碍。
更强的条件上界：若已有可信超近似集合U⊆[s,s+A)保证所有可能成功父ISA槽都落在U，且|U|<L，则不可出生。不能用当前fault/当前程序静态解码直接删槽；需证明门写、上游父写及复活在所有允许后缀的限制。此细化尚无具体真实U，不纳入本轮PROVED实例。

### 推论B1：从合法空程序创始态的全机非平凡边界（PROVED）
第一笔BIRTH之前唯一live节点只能是原创始者；任意普通ALLOC产生92孔，目标UID不复用，即便早期分配废弃亦无帮助。出生目标从其ALLOC拍a之后才能写（每父每拍一条指令）；92个不同孔至少92 WRITE、91次NEXT、1次SEAL，共184个后续父槽，再加ALLOC共185槽。最早第一BIRTH tick≥184（零起点）。因此合法单创始态预算≤184无BIRTH；若ttl≤184，创始者在可能第一BIRTH前被TTL删除，所有剩余pending均无法执行或获新父，故对任何合法固定tape、任意延长预算均无BIRTH。证明全机吸收：TTL删去最后live节点后C0/C2/ISA均不执行pending；唯一使pending live的SEAL无法发生；ALLOC亦无法发生，余节点最多继续被TTL删除。capacity=1亦从单创始态永无BIRTH：ALLOC始终满容量而无任何已存在子，HALT不能回收无live child的创始者；若TTL删除创始者，进入无live吸收集。此为实际合法初态族的结构不可达充分证书，并非当前默认ttl=20000、capacity=3的不可达证明。185只是乐观必要槽数（未计READ/门等待/控制跳转），未证明可达到185。取ttl=184或budget=184不是寻找新输入或运行机器，而是定理的参数边界。
反例/失效条件：capacity满不排除已有满填pending的SEAL；非合法fixture可注入第二写者/改ptr使B失效；若不同MRO让门写pending或一次槽执行多指令，则必须重证。出生后父写可能改变子未来控制流，但不能增加已证明的固定pending唯一写者及父槽数。

## 4. 生产可达下界：有限确定路径证书（CONDITIONAL，可实例检验）
对合法s边界，p为live、非halt/fault且pc=k，c为其现存pending子，m∈{1,...,5}，M(c)恰为循环连续m个地址 r,r+1,...,r+m-1 (mod92)，p.ptr=r，p.reg合法。p没有当前入向child引用（创始者或自身父已失联；I(a)保证未来不可重新获得旧UID的入边）。要求s+2m≤min(B,len(T),d_p,d_c)且h≥2m，k+2m-1≤10。实际程序从k开始为  WRITE(child), NEXT(arg0), WRITE(child), ... , NEXT(arg0), WRITE(child), SEAL，共2m条；WRITE按LocalFlow归一arg%2=0，NEXT归一后为0；SEAL不限制arg。对m=0，另取单条SEAL，期限至少1且pc合法。

可检验门前缀证书：对未来2m拍，用给定p的48格和确切T逐拍按historical状态律、SHA三个8字节字段求实际门候选；验证所有计划内指令格不发生有效门改写，或给出更强的保守检查：所有这些拍的触发均不写程序带；允许内容写但必须将其纳入下一拍48格。对前者必须真实追踪保护key/leases、取指扩张（包括LocalFlow特判）、最后一孔后release_on_full以及默认veto。不得假设最后SEAL仍受租约保护。可用无有效程序写的充分检查替代复杂关系跟踪：触发未命中程序带或命中同值即可，不依赖lease；若有效程序候选不能排除，则此证书不成立，不代表无出生。此检查仅是将来计算需求，本轮未计算任何tape/哈希轨迹。

证明：C0仅改48格，TTL前置且两节点全程未到期；无入向child引用保证无其他节点WRITE(p)，其余节点资源竞争不能删除现有p/c（HALT仅删自身，TTL已覆盖）。C2满足给定门证书，p非休眠故无completion/revival重定位；simultaneous保留槽。每个WRITE成功使孔集减一且PC+1，NEXT(arg0)在LocalFlow层使ptr模92递增及PC+1；不改变reg，无失败或分支，不发生ALLOC重绑/HALT。C7关系消费只影响随后门（由门证书覆盖）；c为pending至最后一槽，末槽SEAL检查无孔且非live，生成确切BIRTH(s+2m-1,p,c,gen,program)；拍末快照是否同拍出现不影响事件。m=0同理s拍出生。故R_h至少含该指定边，在满足所有前提时达到定理B的最早出生下界（r属于孔集）。这不是已发现合法自然切点，也不是向机器安装程序的实验；它提供可核查有限路径充分证书，非通用模板。此路径的内容功能未证，仅生产存在性；不同程序可走更长路径。若有已live的上游父，必须另证每个计划程序字在实际p槽前未被上游改写；不能从保护lease推出阻止ISA父写。若出现门改变后仍能出生，则只是此充分证书非必要。

## 5. 历史改变生产机会的数学接口
令A(X)为B的资源槽上界、L(X)为孔槽需求，定义松弛S=A-L。历史填孔减少m、改变ptr、保留父引用、改变存续资源或控制槽资格均可能改变S或更强可用槽集合U。S<0是不可达充分证书，S>=0只排除该证书，不能宣称生产。若在同一合法环境、同一物理及输出域下，两条有来源证书的历史分支分别满足B的障碍及§4的有限路径见证（或完整真实出生轨迹），则指定生产边的可达性确实不同。若仅比较不同初态/不同UID/不同预算，不能把差异归因于某历史机制。为识别原因，还需源事件干预的合法匹配、真实中介及恢复、sham等价；单纯不同S只说明结构机会变化。lease约束不直接填孔或新增槽，但可以保持实际WRITE/READ/NEXT等端口并改变有效机会及U，不能把租约个数视为槽数。
继承 [R5B数学](NL54_R5B_HISTORICAL_CONTRIBUTION.md) blob 86138522a09f44a37ff4c17cfa3a2cf53913dfb5；[R6数学](NL54_R6_EFFECTIVE_RELATION_LIFECYCLE.md) 9a906d9e60845bdf4b74db7b07833ee78910474c。[R6诊断](../artifacts/NL54R6/protection_diagnostic/RUN.md) blob 90cfd93495f65750b29487ae6aa4f953f8a46d02 与 [D审计](../science/NL54R6/AUDIT.md) blob f5363dd4dc01d6fafed16bb8bec310adc8803a0d：636391拒写保护父PC3字0101，解除后2101分支；636428 READ60→636431末孔写→636499 BIRTH，匹配sham及双向中介诊断支持指定期限生产。三阴性臂期限末余孔60，不是永久障碍；尚未证明其A<L或孤儿条件。该证据属于原恢复轨迹/诊断profile，不能直接作为本historical candidate自然见证；原NL53历史身份OPEN。UID43的四格程序材料来源已审，但无出生后功能/后继生产证据。该案例提示历史保护可经有效槽机会改变生产，不证明整个组织必要性。
材料身份(写入版本)≠状态差异≠功能角色(真实端口/匹配反事实签名)≠生产性历史贡献。旧功能在载体改变后仍有内生来源和实际收益才是保持；新角色取代旧贡献为替换候选，旧贡献消失须闭包或限定域因果证书。有限积累需A、B来源可追溯、角色可区分、同一自然后继生产中分别有正向独立边际或预注册必要功能端口；四臂Y11,Y01,Y10,Y00必须合法可分离且11自然/sham等价。A参与B形成另需来源因果证书；A只帮助B形成随后无贡献是接力，不是积累。连续周期再次增加且保持旧集合才支持第9阶。以上为条件操作准入，本轮没有合格新角色对。

## 6. 最小可证伪计算需求（建议，未批准未执行）
优先使用已有真实historical candidate完整合法切点及其原tape，若无则报告缺件，不取DriftProbe/注入fixture替代。无需新平台或输入搜索。C先确认profile、完整输入、切点来源、budget、tape游标及实际MRO；只选一个真实pending事务，记录p/c UID、parent/child、live、born、ttl、ptr/reg、孔集、pc和实际指令、可用拍A及L。若没有符合条件的切点则OPEN，不扩大范围。
- 静态负证：寻找已有账本中满足定理A或永久B的真实切点，核对合法来源/无重绑；给定真实短期限，计算A,L。若同UID在证书禁止区间发生BIRTH，则反证，优先核查TTL边界、写者身份、槽数和profile；不得靠重新定义证书规避。
- 正证：若已有切点满足§4的连续孔、实际程序、寿命及无入边条件，使用原固定tape在既有预算中核对计划程序字/门候选/lease和实际槽、每个首次填孔、最终BIRTH；允许从已验证checkpoint续算需A另批。若不满足条件，不能把未命中路径当阴性；若全部前提经验证而实际输出不符则反证定理。
- 历史作用：只有已获合法自然贡献来源的候选才准入配对诊断；用相同完整起点、同tape/期限及匹配sham，预注册实际门→有效指令→首次孔写→SEAL中介，记录两臂A,L及实际成功槽、未覆盖和终止类别。不得将已审R6直接重跑或扩大窗口，不批准新反事实。最小必要字段包括每拍TTL删除、runnable顺序、实际fetch而非新增查询、父入向WRITE及目标、old/new、孔集、reg_source、checked/leases、BIRTH新增事件；保护记录、材料变化及生产作用分别记账。若两臂皆S>=0但产出不同，须承认粗界不足，不能称S解释了因果；如果仅材料差异无生产差异则限定阴性。
独立D审查应重点尝试推翻唯一写者不变量、born冻结至首次BIRTH、每槽至多一指令、每次不同孔所需ptr改变、185槽边界及§4门证书中满填释放后的最后SEAL。

## 7. 交付裁决
PROVED（冻结合法域）：I(a-d)，A失联永久障碍，B槽-孔-寿命下界，B1从真实构造合法初态族的ttl<=184或capacity=1无第一出生及无live吸收。CONDITIONAL：§4达到下界的有限路径充分证书；历史改变可达性/功能保持/积累的因果准入。OPEN：默认capacity=3/ttl=20000及具体历史切点是否命中这些条件、一般精确可达集、最优下界、安全相对商、全消费者闭包、跨周期历史有效积累。本轮仅实际源码阅读及手工数学推导，未运行机器或验证任何具体自然路径，不把工程fixture当合法可达证明。定理实例的参数族、连续孔证书是B自主选择的数学研究对象，须D独立审查；无新工程需求。U1/L567不改，CURRENT/HANDOFF不改，Draft PR #1不合并。第8阶局部因果保持，第9阶未通过，第10阶未证。下一角色A裁决D数学审计或定向计算。
