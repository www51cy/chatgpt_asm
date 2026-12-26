# D · AUD-985—990 | JCC-1 v60 独立完整前像、预测边界与宽字符坐标审计

受审 main HEAD `6fcc4172f521cdcc655cde4f756af26d3bfd0404`，前 D `c4508ec980231d144715a05b62520f6f83bc67c8`。

**LIMITED ACCEPTANCE / COMPLETE CONSTRUCTED START CHECKPOINT VERIFIED / 20-PHASE CONDITIONAL NATIVE STATE PREDICTION / WIDECHAR COORDINATE CORRECTION / NOT NATIVE RUN ADMISSION.** 接受v60对v59读者归属/最小性修复及两条完整构造前检查点的有限数学映射；独立补齐实际原生源码条件下的全态预测、成本、时钟游标和终点身份。纠正A继承自D v59的宽字符相对/绝对坐标误读；不证明自然可达、连续实际宽字符生产或递归机制积累。

## AUD-985 原件、复算及限域

- Git compare相对D前基线ahead1/behind0，6文件改变：CURRENT/HANDOFF/A裁决/分析源码JSON清单；未修改冻结物理、原证据。受审源SHA256 `60440707d54d4b9ea8fe7f3bafab313dc35b464594768d2e75b9abfb04710a7b` blob `bbf743aa6bea4f14d10f6f066e78a9f07d5cec4d`；结果SHA256 `218cb152f8ac99119d72de75d6b6a140fc747a2e288c6426017ef20b65c9a4af` blob `357cc2dd44b4d350561295107eb76ea7a88ed348`；均匹配远端。17/17绑定依赖匹配，UC1已纳入常规源清单。冻结ROM加载自带身份验证；另记录D04 input ROM SHA256 `10c07c4bf98bc32165f97db5b9d0e94d84ef0ee5fcda4a402f4812da34a12d4d`、SHA48 ROM SHA256 `bb536f149291990824f22defcac6333af5b151636073141d8ef1e3155037b27f`。
- A完整分析PYTHONHASHSEED 17/314两次按manifest匹配；每次旧closure_step108及INPUT/AGE/GATE helpers各729（旧669加两候选各10×3）。D独立程序也双种子逐字节一致，禁止原生step/advance/evolve/prepare/physical及World._successor；明确允许仅在独立准备映射中调用input_one/age_one/gate_one（72/60/60次，其中12 input用于下文4次单相位诊断）。无原生入口调用，零原生转移，不调用A分析函数。

## AUD-986 JCC-1继承修复独立复核

- 四臂40/40完整关系阶段记录逐项匹配，实际get/同reader材料实现/当前阶段材料因果单切区分为8/7/6；stage2 ZERO0仅控制，无reader-local材料产出。既有45 frontier字段、6条非eligible单例诊断保持。
- stage3—9四种定点切除共28比较（含无eligible负控）逐项匹配；stage4起持续切旧，后6阶段无材料产出；baseline 3=5、4=6、5=7、6=8、7=9 rows+H等同。后期旧f879偶数阶段实际必要、新actor0奇数阶段实际必要，非仅启动。
- 8子集×两臂×10=160阶段的构造与预测吻合；W4+W8七实际变格保留全10产出、W12不必要；W4单块syncH的JCC1b仅3格改值（13,14,15），start D仍仅旧控制(1,2),(2,2)，材料阶段0,1,3,5,6,7,8,9，old stage0切除则无物质生产；全三块syncH结果一致。有限子集非全局最小。
- A仍保留equal_value_sham字段，但它实际是有值预安装救援而非等态sham。本轮可复现；前D的H同步救援也复现。下轮用词改为value rescue即可，不单独启动修补轮。

## AUD-987 完整合法原生准备前检查点

两个候选独立从实际归档原件构造，不使用A构造代码。冻结UH2 schema及profile确认，tick=0、cursor=0、credit=53248、完整10×ABSENT tape（原fixed8源token也为ABSENT）；合法rows/history及epoch相容。独立写出规范JSON含image与hash的封套，与官方checkpoint_uh2字节完全一致，restore_uh2对象逐项相等。

| 候选 | 初态world digest | 初态envelope SHA256 |
|---|---|---|
| JCC1三块 | 2ae6cf59cd415f62696c24f341cf4a0bfd6326debbbcdd9285e56749970394b7 | 7849ed330f18f98dcde80ff28bb68e863ed79c0093c7b80e023c3674a1970a63 |
| JCC1b W4 syncH | 397143baa2b3cf51476d8dbbdc7b98353e5f3cca37caa197a8040c0f8c15cad3 | fff0cbbebb4e21215834e157f62e832a5b72379dc982a340bea12fefa8b95681 |

初态与A原件image/封套/摘要等同；分别10/10原生准备相位的INPUT(ABSENT)/AGE/GATE均为严格identity，无AGE释放、无GATE事件。固定方案在初态已构造出来；不是从有限空白原始开局的自然可达性证明。

## AUD-988 独立全态预测链与可证伪终点（非原生计算）

阅读冻结实际调用链 `unified_history_v2._evolve_uh2` → `transition.prepare` → 资源/派生/组合/latent → `World._successor`。不调用这些原生转移入口，独立逐阶段：
1. 从合法前像World推导原始active/occ；按冻结顺序纯helper求值，20/20前像identity，故后准备数组及组分等于已复算关系阶段；资源arithmetic_usage合法。
2. 同一snapshot重建所有offer/eligible、组合冲突和实际写入、latent历史；20/20正反枚举的完整关系态、成本、提交映射集合一致。冻结关系函数与成本包含式吻合。
3. 按静态源码的有限归纳边界公式构造新World：tick+1、cursor+1、原完整tape不变、credit=GRANT−charged、rows=Y、history=H'，通过完整HistoryWorld合法性与UH2 checkpoint封套校验。并未调用_successor。各候选11个完整边界对象均restore后相等，共22个；提供全部image、逐阶段before/after digest、成本、实际模型材料变化、读写、清除标记供后续逐原生拍判反。

| 候选 | 10阶段成本顺序 | 预测终点(tick,cursor,credit) |
|---|---|---|
| JCC1三块 | 40717,40730,40726,40713,40704,40721,40704,40721,40704,40721 | (10,10,12527) |
| JCC1b W4 syncH | 40704,40717,40717,40717,40717,40713,40704,40721,40704,40721 | (10,10,12527) |

JCC1预测终点world digest `3aa4b4a4b40c1164e6f9e7f5f96675656f0ffe9af7dc0cd11a37b95476580976` / envelope SHA256 `d1868a1345dddf8067b2b4f44cbd606d00497144b43326d39ee853e54817c03c`。
JCC1b预测终点world digest `c1d9a071179df9763dda5b753c4a6fcb495c5826981c6426acbcd231de9aee3f` / envelope SHA256 `c83874dd161d4fcb70e74d0b717b83fcd5aa5d4355d4a593ad15c98994472675`。
两者10个输入位置耗尽即外部EOF（静态边界条件，未调用原生第11拍）。完整世界摘要每个边界均不同；row,H周期不等完整世界周期。信用为每拍固定抽象GRANT下的余量，不是资源全物理成本细化。这里是独立条件数学预测，不是原生事件或机器运行结果。独立原生运行必须验证这些精确边界。

## AUD-989 发现并纠正宽字符证据坐标系错位

冻结 `_evolve_uh2` 的 event input_changes 由 enumerate(zip(b.rows[j][M:M+48], after_input[j][M:M+48])) 生成，故第二列为**相对内容区偏移**；归档 pre_rel 的字段是完整整机绝对列。M=9。先加9再与词块比较。D v59此前直接比较两种坐标，A v60继承错误。本轮读取原始输入日志，按实际物理源码修正：

| 源词块 | 绝对field | 原生输入实际改变 |
|---|---|---|
| W8，明 U+660E（26126） | 45—48 | (0,45)2→0、(0,46)1→2、(0,47)0→2、(0,48)0→1；**4/4** |
| W12，A U+0041（65） | 49—52 | (0,50)1→2、(0,51)0→2、(0,52)0→2；**3/4**，49未改 |

两归档事件均无AGE释放/GATE写；原生输入变化after值与pre_rel对应绝对位置完全一致。所以此前“W8仅46/47变化，W12无变化”的叙述必须撤回。W8在该归档输入相位4个组成格都实际改变；W12有3格实际改变。该事实加强已验证宽字符物质路径，但JCC1将这些归档块复制到新位置、JCC1b取UC1内容，仍是外构材料，不是JCC自然形成。

另作明确单相位诊断：仅用原归档明/A token调用固定input_one，在两个已验证候选初态分别产生实际材料变化次数：JCC1三块71/72；JCC1b 68/72。两候选都不是非ABSENT的输入identity。没有继续执行AGE/GATE或关系阶段，不生成新全机轨迹；不证明正常宽字符输入下周期一定失败，也不证明周期保持。限定ABSENT映射不能推广到真实宽字符持续输入。

## AUD-990 科学增量及下一步裁决建议

A从关系前像推进到合法可恢复完整构造checkpoint，是实际工程/数学增量；D补齐20阶段同法则的完整状态预测和可验收终点，避免再次用局部关系周期替代整机证据。保留JCC1/JCC1b有限生产性复用阳性；无新原生计算/自然起源/递归机制形成，9b/10未通过，GAP13/U10/Φ OPEN。

建议下一步**只针对优先缩减JCC1b**做明确的单次原生整机验收预注册：选定准确初始checkpoint、10×ABSENT既定有限窗口、冻结源码及微程序身份、实际宿主和runner、记录一次性预算/授权消耗，要求逐拍核对上述完整边界及真实原生事件，任何偏离即记录停，不擅自重跑。采用另行完整合法的宽字符输入构造作为将来的独立实验，而不是把本次ABSENT替代宽字符通路。若该有限整机证据通过，后续科学问题是既有生产能否支持新非周期关系/组织形成并保留旧贡献，而非继续扩大周期、加格或重复分析。当前A提交没有正式一次性运行协议、宿主/runner锁定与用户授权；此D报告是限定数学/工程接受，**不签发原生运行准入**。不得据此自行启动机器。

不修改CURRENT、HANDOFF、MAP或冻结物理/原证据，不扩大预算。

证据（以下为数学预测和完整构造检查点，不是native run原始账本）：
- `verify_jcc1_v60_independent.py` SHA256 `8e3a02b62cbe6347bb8562f3b891231c8a7a166a668e9904784c962c446c05e3`。
- `jcc1_v60_independent_result.json` SHA256 `d7219519a7665f815035cd75f3a3b097e25e95b3de529ae3b149086d8a094f11`；两条完整预测链、22个完整边界images、20阶段原生准备及独立组合预测、坐标修正/单相位诊断。PYTHONHASHSEED17/314完全一致。
- `jcc1b_absent10_prestart_d_verified.json` 精确1612字节、SHA256 `fff0cbbebb4e21215834e157f62e832a5b72379dc982a340bea12fefa8b95681`，本地原生restore_uh2校验完全匹配，明确仅供下一轮预注册，不是原始自然开局或运行授权。
