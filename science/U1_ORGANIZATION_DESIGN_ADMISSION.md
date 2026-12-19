# U1 整体机器组织发展：具体设计准入（C）
2026-12-09；C 机器与实验研究员；开工 HEAD eea08230e93f2e4bc53e32d6fbbed0e976a57b75。CURRENT §50 blob 3748c3d2dd88a1b2bffc81a97957edae3424ffe3；[HANDOFF](../artifacts/U1_FUTURE_STATE_CLOSURE/HANDOFF.md) ebcd032328d98f805e2266568257d8c07ad77f33；AGENTS 0f8cffafc970fa3058ab1f11379802707527ebb0；CHARTER b23dca8a357e014b2932b582e80ad93bf2e63a6b。只做源码静态契约和条件符号路径；零机器拍、零恢复、零额外机器fetch、零反事实、零搜索。未重审历史。PR#1查询因diff过大422失败，分支HEAD已重新确认，不声明PR实时状态。
## 1. 实际端口与资源
直接回读[B数学](../mathematics/U1_ORGANIZATION_DEVELOPMENT_PRINCIPLES.md) eb243fc74853d769a27ee2afc63e0ea03cdf244c、[阶段契约](U1_PHASE_STATE_CONTRACT.json) c9a4c7ad29771e165503d97969a4fd2aa6d8b6aa。继承（非本轮重新认证）[D审计](U1_ORGANIZATION_FORMATION_AUDIT.md) 0898b707787e815463513942f97958f839fda9f8；R5B 86138522a09f44a37ff4c17cfa3a2cf53913dfb5、R6 128046f4d34f63a4b524f625d2cde1c4a36dd170。源pin 510d1520f，实际源码目录 [asm_core](../bases/U1/G14J/source/asm_core)。本轮实读bootstrap.py e2d04ef938c438e3a9f7cc3fb62a657cfd6f24a8；_bootstrap/ 下 pool.py 3977419428dd35781f2e7ff950044406332961ae、validated_copy_leases.py af88627b210b18614f7db3022916ddf3ad8ecd57、cyclic_construction.py 360cb6d367a1fd0acdb299e8a72c2146eb99d62a、local_flow.py a0da124dd492ad2910cdaaba88f25500a2371d2f、verify_transfer.py 3ec7dd8a3b1e8a1a2c1a232169d377eedf9a756a、dataflow_leases.py 6eb00364a2a253f702a5cfb15791c5f28f34330e、distributed_gate.py 28f9caf467dc5cc781cddef803ba6609c49e3e06、combined_trial.py abf93054bef8e3d31334ab155f234b06cf3cca4b、isa.py add2f8b55027abd25866650de24d03b876fceba0、node.py dc48733cd3f333e8dd87a54b44c25225265cb0a3。其余阶段顺序继承已审契约，非本轮全MRO重新认证。
FACT（静态源码）：默认Bootstrap单创始者、程序44全零；repair、uid、simultaneous、release_on_full、local_next、relative_flow、normalize_operands、soft_failures、persistent、protection开启，pair_only/boundary_flag/wrap_missing关闭。不能用Pool的基类NEXT或绝对跳转代替真实路径。
|载体|内生生产/修改|实际消费|限制|
|---|---|---|---|
|48状态/44程序，pending 92孔|状态律仅live前48；SHA门、WRITE self/child；ALLOC产生None|状态律、门、NEXT2、READ/LOAD、程序解码、SEAL|每节点92格；live全三态；父ISA写live child也许可；租约不挡ISA写|
|pc/ptr/reg|控制流、READ/LOAD等|分支/地址/WRITE|NEXT2=sum(mem[i]*3^i,i=0..4)%92；BRANCH命中相对(pc+1+arg)%11；JUMP同公式；READ成功后reg_source由trace更新，失败也可能更新来源|
|copy_checks未消费后缀|程序带WRITE provenance，TraceCombined.observe|ValidatedCopyLeases消费|actual_read严格是source存在且op1、同记录ptr及值；不替代实际读成功/版本认证|
|validated pair与lease地址集|合格跨UID检查新增pair；active_key下实际fetch并四格|门候选命中租约且异值时拒写|pending未满且当前child匹配才活跃；满填即释放；旧pair不能直接移交新child；关系不是ISA可寻址材料|
|记录及I/O|实际事件、来源、拒写、封存|输出/计数及已审未来消费者|不得把外部图或审计标签装入机器|
实际SHA门字段为digest[0:8]/[8:16]/[16:24]按大端整数分别mod27/92/3。门批次在ISA前，消费新pair不能逆向影响同拍门。材料占用节点容量；reg/source/关系为原有状态，无新存储。原实现关系/历史账本未证明总量有界，不将其说成免费无限物理资源。本设计不新增状态或变更I/O、恢复语义。
## 2. 原U1的有限逐阶段类型路径：间接组合，而非编辑pair
CONDITIONAL：给出局部守卫兼容的人工切点模式，不是合法可达性证书，更不是预装程序的实验授权。只需旧父p与其未满pending子c（capacity=3，第三槽空）；p的旧关系A_R=(p,c)须由更早成功的同址程序READ/WRITE实际消费生成，不能注入；c除一个程序孔52外已填，其余材料与程序约束如下。p已有旧控制功能A_C=PC1的相对条件分支；c的PC1剩余三格为101（52孔，53=1,54=0,55=1），其余必要指令须由先前加工得到，本轮未证明该前缀存在。p的PC1=2101，代表op7,arg1；pc=1、reg=0，p/c年龄均离删除边界足够；所有未列出指令/状态是未指定而非零填充。以下精确词只用于静态类型见证；不是候选元法则的地址或程序特判。
|PC|p所需词|c所需词（出生后）|解码及作用|
|---|---|---|---|
|0|不约束|0000|ALLOC|
|1|2101|2101|BRANCH0相对+1，命中到PC3|
|2|1200|1200|HALT，未跳过则不进入加工|
|3|1002|1002|NEXT arg2，状态低五格选ptr|
|4|0100|0100|READ|
|5|0200|0200|WRITE child|
|6|1100|2212|p:SEAL；c:JUMP arg5到PC1|
|7|1200|不约束|p:HALT并在child已live时回收p|
初态模式S要求p的active_key有效且后续在PC1真实fetch扩张L_A。切点不是历史s20001或s31587，不假称有合法checkpoint。设t为p执行PC1的拍，以下所有未标记门须不破坏实际使用指令/读取值/控制；门候选由状态律及输入决定，不能任意挑选。要求p/c不发生非预期复活/完成入口改PC、TTL删除或异常；c在pending时无状态律/执行；SEAL拍的真实守卫须满足。这里只传播这些谓词，并未求SHA前像、完整状态律路径或输入串。
|相对拍|真实执行（状态律/门批先行）|后置条件|
|---|---|---|
|0|p PC1 reg0 BRANCH|PC3；fetch使52..55进入L_A|
|1|若p门候选触发且52→0、旧值2，L_A拒写；PC3 NEXT2|p.ptr=52（低五格加权和 mod92=52）；PC4|
|2|p PC4 READ|reg=2，source=(op1,ptr52,value2)，PC5|
|3|p PC5 WRITE child|c[52]=2；合格程序检查，A_R已存在；c满填，旧保护端口失活|
|4|p PC6 SEAL|若真实取指及出生守卫均成立，c live、PC0、reg0；无同拍新增UID执行（冻结UID调度/eligibility须按契约核）|
|5|p PC7 HALT；c PC0 ALLOC|p回收，c新增pending d；即使先算ALLOC时p仍占位也有第三空槽；d全None|
|6|c PC1 reg0 BRANCH|A_C继续实际被消费，PC3|
|7|c PC3 NEXT2|ptr=54（低五格加权和mod92=54），PC4|
|8|c PC4 READ|reg=c[54]=0，source op1/ptr54/value0|
|9|c PC5 WRITE child|d[54]=0，成功跨UID程序检查被消费，形成新B_R=(c,d)，d仍有91孔|
|10|c PC6 JUMP5|PC=(6+1+5)%11=1；active_key有效，实际fetch可扩张B_R租约|
|11|c PC1 BRANCH(reg0)|A_C在B_R形成后仍有真实控制消费者；fetch使52..55进入B_R租约|
|12|若c门触发且52→0、旧值2，B_R拒写；PC3 NEXT2|新B_R实际消费于门，随后仍可进入READ/WRITE；不保证后续出生|
逐阶段静态核对：2101解码(7,1)，命中(1+1+1)%11=3；1002为(3,2)，0100为(1,0)，0200为(2,0)，1100为(4,0)，2212为(8,5)，1200为(5,0)。52和54位于程序带；低五格示例(1,2,2,1,0)加权52、(0,0,0,2,0)加权54只是取指阶段代数满足项，非已证连续状态律前像。初始reg0由Node定义；不需外部reg_source；c的新source必须由实际READ形成。全部相关地址非None、ptr在0..91、写目标存在、reg非None、normalized WRITE arg0合法；第二个WRITE留下91孔确保B_R活跃。容量峰值不超过3；时间至相对拍12共13拍，每拍至多3 UID槽（39槽上界），要求各live节点TTL余量及预算覆盖窗口，待完整初态认证。旧pair A_R失活后不声称其仍活跃；旧控制功能A_C的物质桥为被保护且真实读写的三态字，真正组合消费者是c的BRANCH→NEXT2→READ/WRITE→验证→fetch→门，而非外部关系图。此路径说明原U1已有间接端口类型连接，且旧控制功能和新保护功能可有不同时序消费者。A_C旧角色及A_R的形成因果、B_R不同于旧保护角色的功能增量、联合生产性均未证明。尤其B_R是同类pair，不能以新UID当新功能。相对拍1/12冲突的联合可满足性UNKNOWN；不能把这张条件表宣称完整合法路径。
## 3. 负例、可证伪条件与唯一设计决定
静态负例1：若c[52]=0而其他三格保持101，词0101解码READ(arg1忽略)，成功后PC2 HALT，而非跳过PC2；如果另一路门/复活改变控制，则该局部负例域不成立。不是实际运行的反事实。负例2：把c PC4换成LOAD，即使返回同值0且地址相同，source.op6不满足验证谓词；不能将真实材料传输自动视为保护生成。负例3：B_R集合中有新pair但无异值门命中、或满填失活，则记录新增不证明新实际保护。负例4：即使上述局部端口全部实际命中，若没有后续生产或旧角色仅被同类重建替换，仍不满足B的D2及递归集合严格扩张。
HYPOTHESIS（原U1保留）：已有材料—控制—关系间接接口可能支持跨事务生成；缺的是同一合法自然历史中可识别、可分离的旧功能桥与真正新功能共同生产，不是已经证实缺一个直接关系ISA。旧历史D审计无可识别切点，不能将人工切点替代。当前不提出候选物理、不建议安装、不给新转移伪成本。原U1为唯一主动冻结基座；以局部史阴性或缺直接pair操作为由扩大验证、永久保护或额外关系存储，均无本轮因果支持。选择不新增物理是C本轮自主工程判断，不是一般不可达定理。建议结束本静态设计入口，交A全局构造路线裁决；不自动开下一轮文字审查或自然输入搜索。
若A将来另有合法可认证切点且批准单一测试，准入条件是先独立证明前缀身份、旧功能来源与可分离性、13拍完整状态律/门前像联合满足及寿命/容量，且预注册实际消费者与区分功能。静态13拍仅是当前局部合同上界，不是自然寻找成本；不得为满足它搜索输入或人工装载上述程序。后续工程门禁建议：正常/负例各验证真实归一化、相对控制、READ与LOAD来源、copy_check消费、满填释放、同拍批次门顺序、后继ALLOC/容量和回收、两次真实异值门拒绝、完整checkpoint和CSV往返及非干扰；用原U1独立冻结源码做对照。若只需局部人工工程测试，经A另行批准，可设正常与三个负例各最多13拍，总52机器拍/156 UID槽，绝不计为自然结果；本轮没有执行或批准。任何自然因果实验必须另外预注册匹配合法来源/恢复及生产结果，当前无此准入和成本依据。
## 4. 本轮结论
FACT：源码端口和实际解码静态核对；CONDITIONAL：13拍局部符号类型路径及消费者；OPEN：完整状态律/门前像、合法自然前缀、生成因果、不同功能联合生产及递归扩张；原归档/恢复认证OPEN不变。零机器拍、零恢复、零额外机器fetch、零反事实、零输入搜索。无新候选，不改物理/工程/原证据/CURRENT/HANDOFF。工程完整机器和有限恢复限定验收，组织生成物理未验收；科学8阶局部阳性保持、9未通过、10未证。提交本文件交A，不宣布D验收。
