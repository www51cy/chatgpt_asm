# U1实际生产可达性与不变集：D独立定理审计

2026-12-08；角色D；实际开工HEAD 2b07bdb31d78f750c0ee005d7227362acc026d2d；依据CURRENT §33、HANDOFF、README、CHARTER、AGENTS。受审B提交00e25c37e517fb12dc1252890178a7e66b63886d，数学文件 [U1_PRODUCTION_REACHABILITY_INVARIANTS.md](../mathematics/U1_PRODUCTION_REACHABILITY_INVARIANTS.md) blob 806aa9582da089a3718ebeb44ae8b476f4ae2238；B输入aad9e2a243b60391ad2539e4d9950ea2a7d33d08。继承C v1.2 blob c9a4c7ad29771e165503d97969a4fd2aa6d8b6aa、B闭包blob 3dc4d4a0f744e0e2f595786840d995700f20a969、D cb1d59fcd6c053671dfd420235fe96fccf72d144/blob a07ef861356ab7d93ad8a8dd42ced63834d1ca1f。仅静态独立数学及源码审计；零机器拍、零输入搜索、零重放、零反事实。

## 1. 总裁决
I(a-d)、A、B、B1在声明的合法原生域严格成立；§4为有限路径充分条件，数学证明通过但尚未实例化自然切点；§5为条件因果准入，不是机制积累定理。无核心BLOCKER；建议A限定验收，不再启动文字修订循环。首次证明适用于真实构造合法参数族的非平凡无出生证书，不是默认capacity3/ttl20000不可达结论。185为必要槽数而非可达最优值。

## 2. 源码身份及范围
从开工HEAD直接读取B全文、Bootstrap、Pool、FairPool、Node、ISA、LocalFlow、Dataflow、Combined、MutationRevival、DistributedGate、GatedPool、Validated、Cyclic、TraceCombined、Completion、Exploration、state、law。B列17源码blob与完整递归Git tree逐项一致（17/17，truncated=false）；另读isa.py解码。引用R5B、R6数学及七臂RUN/D审计的实际文件身份均核对；R6的9a906d9e60845bdf4b74db7b07833ee78910474c是commit，当前数学blob为128046f4d34f63a4b524f625d2cde1c4a36dd170，不是blob误用为身份。无新增原卷认证。
BootstrapPool固定historical、reference=False及默认机制：uid、simultaneous、repair、persistent/protection/release_on_full/completion_entry/local_next/relative_flow/normalize_operands/soft_failures为真，exploration_entry/wrap_missing/pair_only/boundary_flag关闭。构造只允许单创始者48合法整数三态与44零程序；capacity正整数且非bool，budget非负整数且非bool，ttl非负整数且非bool或None；无显式tape则实际构造固定循环串，显式tape需覆盖budget且UTF8合法。数学域固定合法正常step历史、无外部注入或猴补丁，切点必须可继续（_ran=False,_stepping=False,next_tick=s），0<=s<=budget且tape未越界；step不限制budget，研究协议另限制。run()不推进_next_tick且不可恢复为step，不能混入切点。对异常已产生的部分事件单列，不以未完成拍无出生作证。

## 3. 引理I：独立归纳
I(a) PASS。Pool唯一创建路径ALLOC取nextid并递增，创建Node(j,uid,gen+1,[None]*92,t,live=False)，仅此处更新父child。初始child=-1；persistent reuse仅在现存pending且child.parent==uid时跳过ALLOC，只改PC及计数。SEAL不清child；HALT仅删执行者且有live child；TTL可删任何节点。无其他引用/parent/nextid写者，门、状态律、关系记录皆不写这些字段。因此所有有效入边来自唯一历史分配父，父UID严格小于子，失联旧UID永不重绑。parent_map不是child指针。顺带强化：固定persistent=True且pending仍存在时，合法父不能通过ALLOC覆盖该指针；定理A允许的父仍在但指针不等情形可能在本合法域空集，不影响父被TTL删除的非平凡失联证书。不要把此分支说成已发现可达。
I(b) PASS。联合不变量：live内存全三态、pending已填格三态、reg三态、ptr∈0..91。Node默认reg=ptr=0；historical local每位模3，candidate混合及规则/selector模3；DistributedGate只写三态且仅由live门调用；WRITE从三态reg写一个值，repair不替换值；SEAL检查全非None才live；READ走mem[ptr]（当前MRO无_read_value覆盖），LOAD从合法地址读；NEXT三分支模92/置0，boundary_flag关闭；Cyclic wrap关闭。没有其他寄存器/ptr写者。先假定上一步联合不变量再逐阶段保持，不循环假设。非法外部负索引、None live等不在域内。
I(c) PASS。FairPool先状态律再TTL删除；MutationRevival按sorted UID构造批量runnable，只有当时live加入；全部门先于ISA。门仅改内存、PC/休眠标志及账本，不执行ISA；Completion仅调PC。Dataflow/LocalFlow/Cyclic/Validated/Trace/Combined逐UID嵌套，Trace生成器每UID仅yield一次，fetch可多次但不执行额外指令，soft失败仅清fault与推进PC。每个UID最多一个槽且最多一条指令。新ALLOC与新SEAL不进入本拍队列；已有live子后槽可以受父同拍ISA写影响，但不改变其ptr/reg/UID/配对指针，不能追溯影响本拍已完成的门。注意队列可含仍dormant live，实际执行资格在各槽再次检查，故槽数上界仍成立。
I(d) PASS。对固定pending c，在存在且未出生期间，状态律及门只作用live，自身无ISA，唯一父WRITE(child)最多将一孔改成三态，覆盖不增孔，其他写者由I(a)排除。SEAL不补孔；TTL删除终止此事务，出生重置born后不再讨论pending孔。Validated/leases/Trace/快照不填内存。已出生子仍可被父改写，但已无None，不能反证此不变量。

## 4. A与B：独立证明及反例边界
A PASS。若父不存在或失去c引用，I(a)排除未来任何节点重获该入边；SEAL的唯一目标为self.nodes.get(u.child)，无其他激活pending路径。因此即使m=0也永不BIRTH，TTL删除不改变结论。仅halt/fault不能用此证书，门程序改变可复活。合法域下父仍在的失联情形可能不可达；父删除情形具有实际源码允许路径（未运行，不称自然见证）。
B PASS。设首次填孔时刻依次为w1<...<wm，独立SEAL时刻z>wm；每次WRITE不改ptr，而不同孔地址必异；在wi与w(i+1)之间至少一个真实NEXT槽，其他指令、内容律、门、上游父写、Completion及复活均不能直接改ptr。若初始r∉M，w1前也必须NEXT。每拍父至多一个槽，故m>0时至少m+(m-1)+1+1[r∉M]=2m+1[r∉M]；m=0仍需独立SEAL一槽。任意失败、等待、额外覆盖只耗槽。p及c的born在目标首次BIRTH前不变（p已live，RESEAL_IGNORED不重置born），TTL在t>=born+ttl时先于ISA删除，故s至min(s+h,d_p,d_c)的半开区间给A=max(0,min(...)-s)。A<L否定期限内目标BIRTH；若有限寿命本身不足L，则延长观察也无法救该UID事务。最早s+L-1。若s已经超过寿命边界仍存节点（上拍后切点），A=0正确；ttl=0及m=0亦无例外。若父早删、控制不可执行或更换child，机会更少。U细化只有在U覆盖全部所需成功WRITE/NEXT/SEAL槽时成立；若U仅表示成功WRITE的拍，则|U|<L不够，必须明确U含推进ptr及SEAL的全部必要槽。B正文称所有可能成功父ISA槽，可按前者解释，非核心错误。S>=0不是可达充分条件，例如全满子却始终无可执行SEAL；此是结构条件反例而非自然轨迹。
独立计数复核：m=6,r∈M需12；父剩11子20则永久目标障碍。m=1,r∉M需3，m=0需1。不是全机无未来出生结论。

## 5. B1：首出生与全机吸收 PASS
取第一笔BIRTH的父和子。在之前唯一live节点为原创始者；其他节点均pending；目标ALLOC是单独一槽，产生92个None。ALLOC拍a不能再写，随后92次首次WRITE，至少91次ptr变更，独立SEAL，故至少184个后续槽+ALLOC=185。第一出生z>=a+184>=184。预算184覆盖0..183，不包含184；TTL=184在t184先删除父，最后可用t183；ttl<=184同理，ttl=0时在tick0状态更新后删除创始者，无ISA。TTL=None不适用寿命结论。capacity=1创始者仍存时普通ALLOC永远拒绝、无pending可供reuse/SEAL；HALT不会在无live child时回收自己；若TTL删创始者则无live。无live为吸收集合：状态律/门无live对象，队列空，无ALLOC/WRITE/SEAL，只有TTL可继续删pending。预算延长、不同合法tape、任意合法48格初态均无法打破ttl<=184或capacity1障碍。仅预算<=184是协议内无出生，延长预算可能解除。capacity满的一般切点仍可SEAL已有满填pending，不可套capacity1初态证明。185下界忽略门等待、READ和程序长度限制，不保证存在达到下界轨迹。实际默认参数不满足无出生证书，不能据此裁定自然生产是否可达。

## 6. §4：有限正证 CONDITIONAL，证明通过
m=1..5，循环连续孔r..r+m-1 mod92，ptr=r，reg固定三态，p合法live非休眠，实际程序有效字从k依次WRITE(child),NEXT0,...,WRITE(child),SEAL共2m；k+2m-1<=10防止普通WRITE fallthrough到非法PC，NEXT modulo11不在中途绕回；最后SEAL后PC=11也不妨碍已经发生的BIRTH。m=0是单条SEAL，要求相同无入边/实际程序与门条件、s+1<=min(B,len(T),d_p,d_c)、h>=1。时间不等式s+2m<=d确保末拍s+2m-1严格小于TTL删除边界。无入向child引用且I(a)禁止新入边，其他节点不能写p；c唯一写者为p，其他节点不能通过HALT删p/c，容量竞争不改变已有c。
对固定T和p初始48格，按state law→真实门递归更新内容；本路径ISA只写child、NEXT及SEAL，父内容无ISA写，其他节点无入边。故保守无有效程序候选检查可在不模拟其他节点的情况下有限验证；同值候选也安全，默认veto False。若使用实际lease阻止程序候选的较宽证书，必须按当前pending孔、validated/checked及真实_fetch_code（LocalFlow特判也扩张）计算，且最后WRITE填满后active_key为None，下一拍SEAL不得假设旧租约仍有效。仅验证当拍实际计划字不变即可，非计划字改变不必否决，因父不休眠无复活重定位；更强全部程序候选无效是充分非必要。有效程序字是经归一的实际指令，非原始arg=0的必要条件。按槽归纳，WRITE每次减少恰一孔，NEXT改变ptr一格且不改reg，末槽SEAL成功，BIRTH程序为实际填充后的44格（不是先验指定任意基因组）。达到B下界。若目标要求特定program值，还需额外逐格匹配，单凭出生存在不能保证指定基因组。
非空性边界：存在语法合法2m字序列、孔模式和合法寿命数值，不意味着从零程序创始态可自然到达这些联合前提，尤其无入边条件及真实SHA窗口。未求任何合法切点或哈希轨迹，故本定理不构成存在性见证、也不排除前提在某个固定tape下为空。不得将程序装入机器再称自然可达。门证书可检查且不是直接假定BIRTH；未来C仅用已有真实切点核验，不命中即OPEN。

## 7. §5历史因果与目标定义
PASS限数学接口。生产事件取新增BIRTH后缀而非终态数量；同一拍后续异常可能已追加BIRTH，B明确正常完整拍域，异常轨迹须保留部分副作用、单独分类，不得当无出生。固定T/配置唯一正常轨迹；允许后缀族的并/交是指定期限及目标身份映射下条件/保证可达，不能把不同UID偶然同号或不同出生拍的完整边交集直接等同同一功能目标；跨臂应预注册匹配谓词或共同父/事务身份。替换后缀是另一环境，须合法完整来源和缓存/身份重建，不声称同一原始历史。输入sigma仅局部状态律充分，不是完整输出商。
A-L松弛只给必要机会边界，若m减少同时TTL流逝或ptr变化，S不必增加，须实际计算；两臂S均非负而Y不同不构成反证。只有合法匹配历史分支一臂有不可达证书、另一臂有真实路径证书，才可比较指定域可达；因果还需可分离源干预、实际中介、恢复、sham及特异性。对不变式I的自然历史证明不能未经检查套到任意干预注入状态。
直接回读R5B数学blob 86138522a09f44a37ff4c17cfa3a2cf53913dfb5、R6数学及RUN blob 90cfd93495f65750b29487ae6aa4f953f8a46d02、D审计blob f5363dd4dc01d6fafed16bb8bec310adc8803a0d。七臂报告636391保护拒写0→2、636395实际PC3 READ/BRANCH分离、636428 READ60、636431末孔、636499出生；既有D仅独立字节/摘要/派生来源核验，原始卷未独立解包。三阴性臂期限末一孔，不证明永久不育或A<L；R6是另一恢复/诊断profile，原NL53身份OPEN，UID43出生后表达及下一生产未证。材料传递、局部生产因果不等于旧新共同贡献。四臂两边际及功能端口、来源形成链、共同背景、合法分离和重复周期是条件操作证书，不是自然必然积累定理。B正确继承此边界。
附非核心历史文字纠偏：旧R6 D §7.2把636429/430写成晚于636431子写，时间顺序实际为636428读→636429/430同值自写→636431子写；这两次晚于READ，不是该次读取的先行来源。当前B没有复述错误，不影响本定理；不修改旧审计历史。

## 8. 交A裁决
|对象|裁决|
|---|---|
|I(a-d)|PROVED/PASS，固定合法域|
|A固定UID永久失联|PROVED/PASS|
|B孔槽寿命|PROVED/PASS，U须覆盖全部必要ISA槽|
|B1首出生185及ttl<=184/capacity1|PROVED/PASS，参数族非默认机器|
|§4连续孔有限路径|CONDITIONAL，证明通过，自然前提未实例化|
|§5历史作用与积累|CONDITIONAL，非新因果证据|
|源码17引用及继承证据身份|PASS，R6 commit/blob注明|
建议A限定验收，授权C时先只查既有historical candidate合法完整切点及原tape身份；选一个pending事务记录UID、父子指针、born/TTL、ptr/reg、孔集、PC、预算、tape、A/L。若有负证与后续已存在BIRTH记录矛盾，优先核对完整合法来源、实际profile、写者及槽时间；若有§4前提，按实际门候选和完整原始槽账本核对，不能另取DriftProbe或fixture替代。无符合切点则OPEN，由A另裁决，不扩窗、不运行新实验。当前仅定理审计完成，具体自然切点、默认机器可达性、精确可达集、完整未来闭包、安全商、递归积累未证。未改B/C/工程/CURRENT/HANDOFF或U1/L567；Draft PR #1不合并。第8阶局部因果保持，第9阶未通过，第10阶未证。


---

# §36 D原生短TTL负证独立验收（2026-12-08）
开工HEAD eea64ab6a9e7f4b029af6fc482fc36981c695d7e；依据AGENTS、CURRENT §36、HANDOFF；受审Codex 09a5bf9415fcd132bfde3bbb071840a6ad92b791，输入dcdf6b43cf99313737c982d6b11ce69b3d83b8d5；RESULT blob af425059e43090293de13b6cba17d031225388d9、脚本 d0d38d0bcc4923bafb93ed53f795d3575a01031f、日志41c5d56512b73d627c7c7e9d8f3ee922d55e7168、清单39117f950596d1efd0f109bdcc728676bbd30987。继承B数学blob806aa9582da089a3718ebeb44ae8b476f4ae2238及D前审计4082f2ad39691386b648ac62159a4c5f1b2936f3/blob feaf147a2fd1014707e6ce94df9418653b662edf，不重审定理。零机器拍、零恢复、零测试重跑、零反事实。证据根 [reachability_native](../artifacts/U1_FUTURE_STATE_CLOSURE/reachability_native/)。

## 1. 原始封存与镜像身份
PASS：实际从固定受审提交读取SHA256SUMS，三批10/9/9项获取base64原字节，独立JS SHA256先验证abc标准向量，每项原字节散列与清单一致，28/28。对22个checkpoint逐个JSON解析，按checkpoint.py的canonical规则（递归键排序、紧凑JSON、UTF8、非ASCII不转义）独立散列payload，22/22与内层sha256相等。未调用capture/restore或引擎。原字节哈希和内层哈希两层均通过，不代表独立动力学重放。
实际读取权威bases/U1/G14J_mirror.sha256和内部SHA256SUMS，完整Git递归树(truncated=false)：权威119唯一文件全部存在，内部122条中118存在且与权威对应SHA逐项一致，缺C.json/W.json/ref11.json/trace.json四项不在权威镜像；权威另含SHA256SUMS自身。实际119个镜像blob在输入HEAD与受审提交完全相同，权威清单blob51c4babf961e63740c0f8ed49944abbb502512d6未改变。CONDITIONAL：本轮独立核验的是119项路径、Git blob身份及两份清单的对应摘要，不是119项原字节SHA256复算；受审日志118项原字节匹配属运行报告。由于需逐文件读取119项且本轮工具调用预算有限，未执行该全量字节复算；不得称权威119项运行前门禁已经独立实算验收。四缺件不在权威镜像是独立树证据，不能仅凭名称断言运行环境中绝无其他缺件。
输入文件原字节1200、SHA256 1aef1d97daefad0086cddc31790b425a4ce027f4afcb280bd6026530f59d2d88通过；脚本固定乙丙丁甲重复100次，400标量；profile记录同一SHA。MRO日志为预期BootstrapPool至Pool的14类及object；profile historical/reference false、capacity3/budget400/ttl20、uid/repair/simultaneous等与固定入口一致；22份payload中的step_fn_id及profile抽取支持该身份，初始92格零、单UID0、ptr/reg/pc0、child=-1、born0、live true。运行身份有代码、封存状态及日志支持，非独立运行时认证。

## 2. 检查点与证书独立核算
PASS（封存轨迹）：s0..s21逐一解码节点和pool_state；next_tick=s,last_completed_tick=s-1，_next_tick=s,_ran=False,_stepping=False，连续边界。s0唯一创始者；s1首个pending UID1，parent0、父child1、born均0，92个None，ptr/reg0；选择规则与实际首出现一致。s1..20固定同一父子及孔集，程序44格全零，ptr/reg0；s21 nodes为空，事件始终只有ALLOC(0,0,1)，无BIRTH。独立从各边界节点计算：
- s=1..20：h=21-s，d_p=d_c=20，m=92，r=0属于孔集；A=max(0,20-s)=20-s，L=184，S=-164-s；即s1 A19/S-165，s20 A0/S-184。逐拍与certificates.json全部20行一致，s21目标不存在，不能再计算L或称定理A触发。
- A<L且寿命剩余不足L，定理B永久事务障碍成立；同UID无后续出生。定理A并未实例化（父与子同拍删除，不存在被观察到的孤儿pending）。
- s21 removed=[[20,0,0,1,0],[20,1,1,0,0]]，next_tick21，最后完成20；TTL严格边界正确。零live且零节点，依已验收B1吸收证明，在相同物理参数下任意延长期限也无BIRTH；这不是实际运行到无限时间。
- log内容以certificates.json全文为前缀，额外换行及EXIT_CODE=0；报告21正常调用、22边界，实际封存证据一致。不能将同一程序生成的两份摘要当成两次独立实验。

## 3. 控制与门的实质核验
s1 ALLOC，s2..11 PC2..11，reused从1到10、allocation_attempts从2到11，固定nextid2；s12 PC11且fault=true、faults1，此后至s20保持，trace长度11。初始程序全零，普通ALLOC后persistent复用与非法PC守卫的解释符合已独立审查的Combined/Pool/LocalFlow/Dataflow源码；非法PC在槽前不符合soft eligibility，故不立即清fault。不是每拍都执行ISA；门仍可对live fault节点作用。
实际generic_writes两条：tick4 UID0 addr89 old0 new0 changed0，state_sha256 1200cdb40df4341d879abfceb62e8ec1cb89e0dff9ca067389cd9c409c0776fd；tick9 addr41 old2 new1 changed1，state_sha256 f7e942c6e4c5b86951eb95b3117287f18485fefe784b82f1d70401149258463f。程序前后均44零。故两次触发，一次实际内容变更，一次程序同值写，0有效程序变化、0复活；不能说没有门写或所有门均写内容。根据程序字及节点状态支持11次ALLOC类有效执行（含10 reuse），不是完整真实fetch账本，重复取指数未证。未独立重算每拍48格状态律或所有门触发的前像SHA；本轮检查的是封存轨迹和实际门记录，不宣称动力学独立复现。

## 4. 门禁缺陷及影响
CONDITIONAL：脚本static_verify仅要求内部清单present无mismatch，missing不失败；未使用权威119清单，MRO仅记录不硬比较，reference依赖构造默认而非显式检查。calls在step正常返回后加一，异常/拒绝不计；反证仅末尾检查，异常可返回0；捕获Exception而非BaseException；首pending排除满填且要求父引用，不能测试全部A候选。实际本例正常21次，所有22 checkpoint合法API标志，未出现异常/反证，选择首pending确有92孔，因此这些缺陷不自动否定已封存结果，但脚本不能作为未来通用预算/身份/停止硬门禁。任何后续新运行前须明确修正相关门禁；不要求为了历史脚本完善而重复短TTL计算。协议与产物同一提交不能单独证明执行前冻结，但A §35先于受审计算锁定参数与选择规则。未独立验证实际命令执行环境的全部文件身份。
无核心证据矛盾；未完成的权威119原字节核验列OPEN，不能将本节称为所有硬门禁通过。

## 5. 最终D建议
限定验收：28/28外层SHA、22/22内层payload SHA、22边界解析、20个目标证书算术、零出生和TTL吸收证据一致；B/B1在A人为选定ttl20的合法构造参数族上获得一个封存有界运行实例。实际结果PASS（限证据核验），运行前源字节全量身份及脚本硬门禁CONDITIONAL/OPEN；无新的自然可达性、§4正证或历史机制积累。建议A结束短TTL负证路线，不重跑，不调整TTL寻找阳性；若转默认寿命固定输入研究，须先由A授权并锁定实际预算/证据/严格停止条件，重点研究有效槽集合而非把粗寿命上界当生产能力。不修改B/C、工程、Codex证据、CURRENT/HANDOFF或冻结物理；不合并PR。第8阶局部因果保持，9未通过，10未证。
