# D-method · AUD-1015–1018 完整有效状态边界、控制后继阴性与周期回落因果复核

- 受审 main HEAD `3baa6a0eb849022efe5dba623112753558fea8c8`，继承D `80c79b9fb437d9f7ca8e630a34c42bf2f7ebab09`。领先1提交、落后0；5文件仅CURRENT/HANDOFF、A裁决及分析程序与结果。冻结基座、原生10拍、已消耗认领及既有D资产不变。
- **LIMITED_ACCEPTANCE_FINITE_PROJECTED_RECURRENCE / NO_NATIVE_ADMISSION**。确认原生有限窗后继阴性，新证明ZERO0关系存在/资格/产出分离、周期的旧新功能分工，以及切除控制不能产生不同持续后继。需纠正完整状态和身份计量边界；NCS-1仅为下一研究约束，不是通用验收证书。
- 同一执行者独立方法核验，非第三方签批；仅冻结辅助函数投影、比较及归档区间内显式切除反事实；0新增原生转移/预算/认领，不改物理、A原件/CURRENT/HANDOFF。

## AUD-1015 真实原件与独立计算
受审[裁决](../../decisions/A_UH2_AUD1011_1014_CONTROL_COMPLETE_EFFECTIVE_STATE.md)，A程序SHA256 `98eb80b13cc4cecab910ec39eb765e0ffd2eaa2c6db8b2014f77f999402242c6`（blob `6b69b3f8d56f6a5428b102033942076e6bd61eb8`）；A结果SHA256 `cde964a7e233effb095488aae321af3f7a4609e2d51f7f2eb85f3dc6893a152e`（blob `082156acdae2d17ad2b8aca1a96983cab52c777f`）。seed17/314各自与远端逐字节相同。
独立实现复核45/45原件、44/44解压manifest、18/18锁定源、11/11完整检查点逐字节恢复，10/10真实阶段、220/220原始字段（完整offer/eligible/committed、历史、成本、digest和image）、180/180 A阶段字段。两种seed D结果一致，原生入口守卫0；上轮真实PASS_JCC1B_NATIVE_10及CONSUMED_NO_RETRY保持。A的 source_boundary_gzip_sha256/source_event_gzip_sha256 字段实际哈希**解压原字节**而非gzip容器；值与D解压原件对应，D另记实际压缩文件哈希，勿混用。

## AUD-1016 结构身份与完整状态边界
- A的9个已提交结构身份(含具体writes)及t5后无新增身份均正确；实际候选offer身份10个，其中1个早期NEXT0提案从未提交。进一步以(actor,address,kind,word)不含写目标/值计，已提交表达式身份仅5个，首次时点0、1、2、4；以(actor,address,kind)亦5个。t5新增WRITE9是t1已有字0201 WRITE的不同目标绑定，不是已证明的新的运算功能。不能以9种提案身份代替9种机制，表达式数也不是功能等价类证明。
- P0行0从边界0..10精确序列[6,6,6,7,8,0,0,0,0,0,0]；A结构化数据正确，裁决文字漏列一个6（不影响有限阴性）。
- rows+H相等对[6,8]、[6,10]、[7,9]、[8,10]精确匹配。**四对完整checkpoint全部不同**：tick和cursor都不同，(6,8)/(6,10) credit分别12535/12527；(7,9)以及(8,10)的credit相等但剩余tape数量分别3/1及2/0；boundary10真实EOF而非ABSENT。故只证指定窗口rows+H两态重复，非全部未来状态等价、非无限吸收子空间。绝对年龄/TTL、外部输入和EOF可能改变未来。冻结physical()在EOF拒绝进一步拍；本轮未续算。NCS代码的“complete future effective state=True”是硬编码标签，不能充当完整有效状态闭包证明。
- NCS窗口阴性成立，但“新增结构身份且未出现2周期”不能作为普遍充分条件：需拆分表达式/上下文提案/实际产物/来源与下游因果，且重复的局部投影可在随后合法输入下被改变。NCS-1是科学构造约束，不是可执行原生准入或通用功能积累判据。

## AUD-1017 实际控制资格衰减与周期功能分工
ZERO0 word1022 在阶段4..9均可由内容真实派生（6个offer），仅4/5具备delta资格并提交（2次），只有t4实际控制变值P0 8→0（1次），t5同值写不改变指定控制。t4支持包含field16 0→2和P0 7→8；t5仅P0 8→0，随后delta只在field9翻转，ZERO0有效读取与delta交为空，未激活而非关系内容被删除。t4单切P0保持8；t5切除ZERO0时rows+H完全相同，t6..9也没有可切的合格ZERO0。由此必须区分结构保留、可派生、合格参与、实际因果贡献及再更新。
实际t6..9的两态切换：t6/8材料字2201不再形成actor0 WRITE，旧actor1 addr48写field9 2→0；t7/9材料字0201恢复actor0 WRITE9=2，旧actor1提案0与新提案2经目标对齐表word0201、索引1取2。独立同前像逐拍切除old1/old2/new9共12项：
- t6/8切old1失去0（仍为2）；切new9不改变实际结果。
- t7/9切new9失去2（仍为0）；切old1仍为2，rows+H不变，但少8单位组合成本。
- 四阶段切old2均无材料或H变化。故旧机制actor1和新机制在不同相位具有相互依赖的有限生产贡献，另一旧机制只出现提交记录、无此窗指定实际变值贡献。周期存在不否定已形成能力，但不是继续产生不同机制。NCS的“旧贡献保持”必须按目标/相位而非旧身份出现计。

## AUD-1018 新反事实：ZERO0切除不是开放后继的解
从真实boundary4完整合法rows/H和冻结输入索引4..9，独立纯投影四臂，每臂6阶段，全部合法且成本满足、原生入口0。未扩大真实10拍预算，非自然运行，未调用step/advance。无切臂6边界与实际完整原件相符。另三臂：
- 仅t4切除ZERO0：P0先保持8，field16的未消费delta保留到t5，ZERO0再次合格，使P0延迟一拍归0；t6开始再次出现WRITE9，t7/9、8/10 rows+H相等，周期回落相位推迟而非消除。
- 仅t5切除ZERO0：所有后继rows+H均与真实基线一致；t5的同值控制写不是产生下一功能所必需。
- t4..9持续切除ZERO0：P0保持8，field9保持0，field16的delta始终未被消费，t5..9无其他提交、无新提交身份；boundary5..10 rows+H固定（15个相等对）。避免原二周期并未带来新生产，而是停滞。
故在此有限、固定输入/前像的反事实中，单切只延迟或无效，持续切导致更低的生产活动；不能把切断回落当作递归能力。现实物理未变，对其他输入、候选构造、时域的行为不作普遍结论。

## 下一科学裁决建议
本轮不是新增原生机器能力。真实增量是确定回落的因果结构：机器形成的控制字仍存在，却在支持delta耗尽后失去激活，后继新旧关系互相恢复内容，只在已有两态交替。此前正向材料—控制—材料证据保留；Stage9/10、9b及GAP13/U10/Φ仍OPEN。下一轮应以**新形成控制机制能否由后继内生产品再次支持、更新并产生不同有效表达/生产贡献**为可证伪问题，继承相位因果证据，旧能力按生产价值保持；不可简单延长拍数、删控制、增格或把新目标绑定当作新机制。须另有意义明确的构造、来源与消费反事实及完整实际验收条件才讨论新一次性预算。本轮不签发准入。

## 证据
执行 `PYTHONHASHSEED=17 python -B science/Q-GAP13-5_UH2_CONTINUOUS/verify_jcc1b_native10_control_successor_independent.py`（314完全同字节）。
- [独立复算程序](verify_jcc1b_native10_control_successor_independent.py) SHA256 `4437ade6d7d37805edfe12f0574fc30a11cdd0c02e00b4e0ceb1c46bab69695b`。
- [完整结构化结果](jcc1b_native10_control_successor_independent_result.json) SHA256 `2c03c9b396fddb1134f3f558cba7da8a85804628d5fbfb624e92bf4dd6e0b6d9`，含完整身份轨迹、四对边界差异、ZERO0支持账本、12个相位负控、4臂24阶段及完整预测边界摘要。沿用已入库原生原件，不复制或伪造原运行。
