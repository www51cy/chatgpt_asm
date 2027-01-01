# D · U1H5 独立科学审计（2027-01-01）
- 受审 main ed05d3ae04d2652dc70259e5fd198ff0b9a0eb2a；绑定 cc094d0d1adb243198973c208f9d5f9906b1dd7a。
- 建议裁决：LIMITED_ACCEPTANCE_RT1_SAME_TICK_MATERIAL_ACTIVATION_AND_COMPATIBILITY_WITNESS_NO_STRICT_CHAIN。
- 预注册 15a80e83c4f24d8882c27ea2ffd4562640763719 为受审直接父提交，后一个提交仅新增测试/ledger/result/math/report；契约/候选/runner不变。4提交/13变更文件，冻结基座/旧证据未改，A采纳U1H4纠正且manifest requirements48/next_task U1H5。真实执行发生时间/总尝试外部不可独立证明；确认远端证据提交序。
- D 0机器转移。verify_u1h5_independent.py 读取原档，不加载候选/runner/transition，不运行 INPUT/AGE/GATE。冻结 state/relations 纯快照派生与独立竞争合并重构；静态 test_u1h5.py PASS。六文件SHA匹配、G1及7 frozen source pins匹配。

## 1 原始事件复核
18/18矩阵唯一连续、完整状态哈希与合法域、234/234首轮与80/80第二轮offered、历史差分/激活、独立两轮竞争合并/Q、4/4第二轮接受关系、成本/首填/seal对账；6/6基线匹配G1原件。withheld与base六拍rows/accepted相同，但完整digest不同3拍：257 step1 +192、288 step0/2 +141抽象信用消耗；不称完整基线中性。actual/withheld在288三拍完整digest相同。

## 2 Opening257：有限真实产物变化引起同拍资格取得，并非新规则
2244第一轮WRITE@56/80同写child[1,9] 2→0，旧7条关系接受。独立 derive audit：第二轮SEAL@88确实在 consumed 中读该值0（非仅目标旧像）；实际接受，S1→2、BORN0→2244；withheld保留生产最终材料0，仅第二读视图恢复2，SEAL第二轮不接受。下一拍2245，实际父体七条非SEAL关系与基线同actor/address/kind/word/writes（两WRITE读域因子状态变化而不同，非完全关系身份），子体六条接受（四READ、一LOAD、一NEXT0），只有子P0 0→1发生新增变化，没有子体新增材料生产。
关键深化：同拍第一轮 frozen derive 已 offered SEAL@88，activation=false，无历史差分交集；第二轮actual/withheld皆派生同word/kind/writes的SEAL，两值2和0均非hole，均满足已有完整材料条件；区别仅新增 RT-1 的 diff_material_reads 资格谓词。不是值0决定了新的SEAL条件或地址/产物；是值变化与本拍先写后读激活既有SEAL。这是生产变化→资格→真实生命周期后果的有限因果链，材料反事实撤回可见差分有效，但未识别材料值差异对加工语义的独立作用。不能称材料本身新供址规则，也未证成新加工组织的形成。
继承性对照：原G1 idx260 tick2245原生归档已SEAL，idx261 tick2246子体执行同六个address/kind/word，44程序格与候选2244/2245字节一致；G1当时R0=2而候选提前读R0=0，不是全轨迹仅平移，但新有效组织未证。U1H2已限定接受同一38081 compat2244→2245→2246的历史差分激活、子体解锁。RT-1新增的是同拍传播/提前一级时机及局部旧关系兼容，不是再发现旧L3或强L4。候选旧优先是外加通用组合规则，局部保留旧关系由规则保证，不代表机器内生解决竞争或长期保持。
C3按事前契约每拍首轮=baseline，257最后一拍失败，不能事后改判阳性。C5形式非空写成立但子体读/寄存器更新不等于新材料或独立生产。保留实际有限工程阳性。

## 3 Opening288：真实值消费，但无增量生产
4450首轮WRITE改child[2,9]1→0、self[1,27]0→2；第二轮READ@64/68/72 consumed 真读[1,27]2（原派生读0并提议写R0=0，首轮eligible但被冲突拒绝）。新读取确实改变拟写值到2，而R0早已为2。三条新accepted皆同值写，actual/withheld三拍after哈希完全相同，rows/首填/封存/后继状态无差异。证成值读取及重新取得接受资格，不证新增生产。runner以accepted_equal=false判C2阳性不符合A的有效生产后果要求；C2亦将digest差(可能纯cost)当后果。撤回其 positive label，2例严格科学阳性=0，无普遍不可能结论。

## 4 过程与模型边界
预注册版本/结果独立提交是实质改善；软件能核实冻结源码/G1 pins，candidate/runner/contract hash仅记录未比较预期期望值，实际执行历史仍依赖提交者声明。异常分支继续其他臂、run_arm抛异常会丢部分已完成事件，未触发，本轮不另建执行器任务。第二轮成本按offered read计抽象增量，未完整精化新增派生、写/冲突比较及资源；不称物理成本完成。旧优先通用仲裁并非内生机制，不能把固定的阶段顺序/旧关系保护当机器学会兼容。无新自然运行、强L4/Stage9/10未证。

## 5 全局科学方向建议
保留RT-1的真实同拍材料传播、资格提前、真实消费以及局部旧关系不破坏；将257与U1H2原链明确关联，288同值消费反例继续有效。不要再用相同SEAL链的更短延迟、扩大样本或纠正判据作为新科研任务。下一构造目标必须从已有生产函数出发，让实际普通材料中的具体值/组织决定后继加工映射（如实际选择目标、构造/改变可执行词并被消费），而非只改变已有关系何时执行；在不靠预置旧优先冻结所有旧接受的情形下，检验旧功能和新功能的共同有效生产与后代继续生产。通过价值/结构语义、激活资格、实际贡献三层区分吸收本轮资产。科学继续、此矩阵不重跑；D不直接开启新候选/预算，交A科学裁决。
