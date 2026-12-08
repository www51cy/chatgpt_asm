# U1时变控制闭包与跨代功能联合独立审计（部分交付）
D 独立审计；2026-12-08；§41。受审开工HEAD 5c39696264f3d5aa718ed0cc5fc533e66ef9e90c；固定计算证据树 02ed7c380bebcf29f4864d8dbbb5ff2b1b0a3b07；预注册 585c27d168167dd4b3cedc3a1824c977cdfaa57e。

## 实际核验
已读取 AGENTS.md、CURRENT.md、artifacts/U1_FUTURE_STATE_CLOSURE/HANDOFF.md（blob 608c4f55aed15191e6c7aabafe004ed8cb0a0027）及 B 全文 [数学报告](../mathematics/U1_NATIVE_CONTROL_REACHABILITY.md)（实读 blob 136f359523ef071c15f9e1caf42febbf2dc90ff3，与授权一致）。当前任务仍为§41。C报告与184格表的指定blob分别为82a40eab162854b9421a515bb2d4ceac173b0392、180098b63633b7ecf96557588ea7c1d61553f473，本次未独立回读核验。

## 数学审查（限域）
- PASS（纯逻辑）：若真实初态属于Q_s且每拍真实转移的全部可能后继包含于Q_(t+1)，则逐拍包含由归纳成立。这不证明实际机器的覆盖前提。资源许可和有效端口分别存在也不推出同一条合法生产路径存在。
- CONDITIONAL：必要槽匹配。m>0时，在唯一写者、每槽最多一次首次填孔、仅NEXT可改变有效指针且无其他跳过必要步骤的机制前提下，需要m次首次写、至少m-1+1[初始ptr不在孔集]次指针改变及一次最终SEAL。m=0单列：只在目标仍pending且满填且合法可执行时需要一次成功SEAL；不得把负的NEXT需求或已出生对象纳入。匹配是必要条件而非充分条件。
- OPEN：源码层完整转移覆盖、容量拒绝与soft failure实际PC区别、上游写入、门前像、复活、异常部分副作用、合法起点及所有候选完备性。本次未完成这些义务，不能将形式归纳当作机器实例证书。
- OPEN：UID2在[18670,19726)的真实固定输入闭包；不支持永久不育结论。

## 继承与待完成
此前聊天报告称已完成核心源码检查、1056槽静态算术、取得36.22 MB终点检查点及识别原生账本；此处标REPORTED，本次未重新解析检查点或独立认证上述完成度。
1. 1056槽与原生trace/flow/soft/provenance逐条交叉核验，32门记录唯一键、版本及实际槽顺序。
2. C的184格材料版本独立重建，含首末写、NEXT、READ/LOAD来源、L/S、出生后父写及控制分叉。
3. 完整门前像与合法切点认证；缺失时保持OPEN，不得推断。
4. 既有39外层/28中间payload/119源及tape字节核验遗留保持OPEN，非本次全量重复审计。

## 状态
部分交付，CONDITIONAL / OPEN，非总体PASS。零机器拍、零恢复、零反事实、零输入搜索；未修改冻结基座、工程、B/C、原始证据、CURRENT或HANDOFF。仅登记已实际完成的身份及逻辑审查；不声称完成原生复核或新增科学证据，不建议据此升级科学阶段或启动下一实验。

## 第二次执行：原生账本联合复核（2026-12-08）
开工/继承HEAD 8eac362f13408562b03a0efa9cfc6b240b371b84。实际获取固定证据树 checkpoint_s20001.json，36222704字符（ASCII JSON），blob d5beb527fc665bed8d9fc19485e952aeb11670ee，内层声明SHA ff0a19abceda23c9f62300ea05bf8e8ab80ea1aecc781a12c6efeabaaf53bf37。解析typed dict/list/tuple；继承此前D字节核验，本次未重散列。实读C报告及184行CSV blob 180098b63633b7ecf96557588ea7c1d61553f473。零机器拍。
### 原生1056槽：PASS（记录交叉核验）
合并trace/flow_events并筛UID2、18670<=tick<19726；每拍恰一槽。generic_writes同域32条且每拍至多一条；按alloc_band[3]的44格和起始pc8推导，每条记录program_before/after及程序地址old一致。9版本，8次有效程序变化。逐槽核对PC、归一op/arg、flow next_pc及SEAL对应soft事件，1056/1056一致，0错误；211 ALLOC、211 NEXT、423 SEAL软失败、211 JUMP。区间无UID2复活、无writer或recipient为2的程序provenance。原生事件18669 RECLAIM0后ALLOC2→3，alloc_band[3]为22202111111100011200102111200021111011121000，全带无WRITE。19725实际PC8 SEAL，下一边界推导PC9、P=22202011111100011110102112200020111012101000。终态UID3仍92孔。此为记录与条件算术一致，不证明门前像或未记载门候选的完备性。
### C材料：PASS（静态重建一致），内容值INFERRED
从每次ALLOC的92孔开始，独立按父0 trace op2 arg0、目标child、合法ptr/reg、无同拍soft筛写入，按地址累积；每格首/末写的tick/pc/reg、最近READ/LOAD源tick/op/addr、末写old对照C表，184/184行一致，0错误。两事务分别1021/628笔，内容605/366、程序416/262；程序笔数与provenance相同，逐笔tick/ptr/new/pc匹配零差异（本次未逐笔核对全部provenance old）。首末首次填孔219/8131、8134/11585；两次91/91相邻首次写之间有实际改变ptr的NEXT。两次SEAL实际PC1 arg4无soft，出生事件8132/11586。重建程序均02001111000202221011002001001111111002211110，与BIRTH一致；内容分别002021202211022010100012020120021112100020101122、022221001000101002010021100101020211102201001202，差30/48。内容带是守卫推导而非原生内存快照，最近寄存器源不是完整因果来源。11935父0 PC3 child WRITE addr0 reg2无soft，支持出生后写入推导。年龄997所列两槽确为UID1 tick9129 PC2 ALLOC1及UID2 tick12583 PC2 LOAD1；后者同拍门addr56 0→2，未重新穷举此前年龄对齐以认证“首次”。出生PC0/3 child WRITE、PC9 self WRITE按arg%2成立。
### 槽界
独立逐拍孔集/ptr算术得两事务L范围1..184。首次计算误用20001为父期限，得S范围11868..19816、8414..11683；父born=0,ttl=20000，min(20001,20000,子期限)=20000，故统一减1为11867..19815、8413..11682，与C一致。出生后不应用pending公式。
### 源码审查
实读Pool blob3977419428dd35781f2e7ff950044406332961ae、Combined abf93054bef8e3d31334ab155f234b06cf3cca4b、LocalFlow a0da124dd492ad2910cdaaba88f25500a2371d2f、ISA add2f8b55027abd25866650de24d03b876fceba0、Dataflow 6eb00364a2a253f702a5cfb15791c5f28f34330e、TraceCombined 3ec7dd8a3b1e8a1a2c1a232169d377eedf9a756a、MutationRevival 8671fbaabf7cd2091a0da42e23a73f6dcdc45559、Completion f4200cbb11b841aa47d896d257a743f298722b81。部分路径404后按B精确blob取得。配置实读 boundary_flag=false, local_next/relative_flow/normalize_operands/soft_failures/persistent/completion_entry=true, pair_only/exploration_entry/wrap_missing=false, repair, simultaneous, ttl20000,capacity3。
容量拒绝只增加denials并continue，不置fault；Dataflow软失败仅对原eligible且仍存在且fault的节点，因此普通容量拒绝实际保持PC，B该条成立，须与缺子WRITE/SEAL软失败区别。Combined persistent复用已有本父pending先于容量拒绝并pc+1；LocalFlow NEXT循环指针/PC，relative JUMP；boundary_flag=false故NEXT不改reg。PC11非法不eligible，不被soft复位；有效程序门变更可复活，Completion只对休眠且满填pending重定位。Pool child WRITE允许live目标，HALT可RECLAIM自身；异常可保留部分副作用，不能等同正常闭包。TraceCombined在yield前取候选、yield后记来源，不能单独认证成功或完整来源。必要槽匹配在上述唯一写者和指针条件下成立，m=0单列；不同历史的匹配不是充分路径。尚未重新独立读取lease/gate/fair/cyclic全部实现或建立完整阶段覆盖证书。
### 结论与遗留
1056槽和184格静态交叉核验已完成，B条件实例与C静态材料推导得到支持。精确s18670 checkpoint未列于29项清单，完整门前48格、拒写及所有候选完备性仍OPEN；不能升级为独立动力学闭包，不能宣称永久不育。剩余39外层/28中间payload/119源/tape字节核验维持OPEN。建议A决定是否批准一次最小合法恢复观察补证；D不自行运行。无新增机器拍、恢复、反事实、输入搜索；不修改基座、工程、B/C、原始证据、CURRENT/HANDOFF。总体CONDITIONAL/OPEN，不升级科学阶梯。
