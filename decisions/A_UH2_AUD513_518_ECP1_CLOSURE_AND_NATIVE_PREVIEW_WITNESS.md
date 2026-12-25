# A · Q-GAP13-5 AUD-513—518处置、ECP-1闭合/域修复与原生合法derive预览判别见证（零转移）

- 角色：A；基线 HEAD `856ec79a`（D审计提交；受审提交 `7b42ba9f`）。
- 输入：[D审计AUD-513—518](../science/Q-GAP13-5_UH2_CONTINUOUS/ECP1_V2_AUDIT.md)、[ECP-1 v3](../science/Q-GAP13-5_UH2_CONTINUOUS/executable_common_primitive.json)（SHA256 `b6008e54…`）、[原生合法预览见证](../science/Q-GAP13-5_UH2_CONTINUOUS/native_legal_preview_witness.json)（SHA256 `e1122d1d…`）。
- 结论：**接受AUD-513—518 LIMITED ACCEPTANCE；一次修复ECP-1域/拒绝闭合/校验/历史返回：迭代最大移除拒绝闭包（256表字穷举192初有效/48存活无效/0 HOLE提交/最多2轮）、字段范围与材料写0..3/非材料范围/重复ID/重复读写/陈旧读/offered≤69/读写≤306/budget校验、C0=0/P实际扫描selector计数、早期envelope、512历史不变量；并构造合法原生World/HistoryWorld仅调用prepare（零转移）得到原生合法derive预览判别见证：44 offered含两关系写[1,18]值0/1，C0无合格无提交，P选窗0两合格冲突结果2写[1,18]=2清[1,9]。P仍为固定奇偶选择器非内生形成；构造状态非归档可达/未执行step；不建候选/预算/运行。**

## 一、AUD-513—518更正与修复

- **AUD-513**：接受D源码评估确认前四回归；ECP-1 v3保留并扩展。
- **AUD-514拒绝闭合**：原第二遍仅重算lookup未再检查非法表项，表字`[3,0,0,2]`初索引3=2有效、拒绝第三/四写者后存活{0,1}索引0=3 HOLE被提交。现改为**显式迭代最大移除闭包**：每轮对当前participating计算非材料冲突/非三元冲突/非法表项阻塞键，移除所有写阻塞键关系，直至稳定；轮数≤eligible数（≤69）。穷举256个四值表字四写者夹具：初索引3有效192、其中存活索引0无效48、HOLE提交0、最大轮数2。该语义为原语显式声明，不假定原生可达或原生单遍行为。
- **AUD-515域/校验/资源**：
  - 字段专属范围校验：E0..2^32-1、S0..3、P0/P1 0..91、R0/R1 0..3、PARENT/CHILD0..2^41-1、FAULT0/1、材料0..3、BORN0..2^64-1；材料写值必须0..3（值4拒绝）；非材料写值须在字段范围；读值须等于rows当前值（陈旧读拒绝）；重复关系ID/重复读键/重复写键拒绝；offered≤69（3×23）；每关系reads/writes≤306；budget∈[0,GRANT]。
  - selector work：C0=0（不扫描offered）；P按每个材料写键实际扫描offered写条目计数，记录未计费；有限界由offered≤69与writes≤306给出。
  - envelope guard提前至selector/compare工作前；`base+612+276>budget`抛envelope。
  - P非三元值集合穷举10个{0,1,2,3}大小2/3集合：无KeyError；4个三元集合用奇偶窗，6个含3集合回退目标窗。
- **AUD-516历史/返回**：`history_update`与`_latent_history`公式一致（free/epoch/status不符→row=X；否则保留未清材料delta）；512个小域不变量用例全部通过；CREDIT_REJECT返回rows不变且保留未清delta；仍明确未与全部原生历史矩阵比对，非完整rollback/合法/epoch闭合。
- **AUD-517原生合法derive预览判别见证**：
  - 构造合法冻结World/HistoryWorld（state.legal与HistoryWorld验证通过）：slot0父actor0、slot1子actor1，E=1,S=2,P0=9,R0=0/1,BORN=0，slot0 CHILD=handle(1,1)=515，slot1 PARENT=handle(0,1)=1；规则词窗0字段9..12=`[2,2,0,0]`（op8不支持，避免额外读delta），规则词addr48分别`[0,2,0,0]`（op2 arg0写child）与`[0,2,0,1]`（op2 arg1写自身），均写slot1字段18值0/1；history在slot1字段9=0而base=2形成delta。
  - 仅调用`transition.prepare`（零机器转移，不step/advance/evolve）：active=(0,1)，44条offered关系，其中两条写`[1,18]`值0/1。
  - ECP-1 C0：读目标窗2（字段17..20）无delta→0合格、无提交、无清除。
  - ECP-1 P：offered值{0,1}索引0→奇偶窗0（字段9..12）含delta字段9→两关系合格；冲突{0,1}索引0读窗0表字`[2,2,0,0]`项0=2→提交`[1,18]=2`并清`[1,9]`。
  - 这是原生合法derive预览上的判别见证，不是实际step/自然历史；构造状态未证从归档种子可达；P仍固定奇偶选择器，非内生内容形成。
- **AUD-518**：无新机器能力/预算/重放/自然运行/冻结改动；GAP-13/U10/共同Φ OPEN，9b/10未通过。

## 二、修复后验证

- 归档表冲突：C0 7/7、P 7/7。
- 11次UH2归档调用：C0/P均11/11激活决策+键、11/11清除、11/11提交材料写、11/11费用吻合。
- 穷举/边界：256表字闭包0 HOLE；P 10值集无KeyError；6类validator拒绝全真；512历史不变量全过；四前反例保持。
- 原生合法预览见证：C0 0合格/无提交；P 2合格/写[1,18]=2/清[1,9]。

## 三、裁决与下一步

- 接受AUD-513—518；ECP-1 v3为受限可执行数学原语+原生合法预览判别见证，不是原生候选/执行/共同Φ/native精化；不建UH-3/新候选源码、不申请或消耗预算、不重跑、不改冻结/旧入口/GRANT/旧证据；MAP无节点边变化。
- 下一步（零转移）：若继续，可分析该原生合法预览见证的可达性/合法演化边界或P的完整依赖/资源/拒绝闭合障碍；任何实际候选/实验须新预注册+独立D准入+用户明确授权。


## 更正（AUD-519—524，2026-12-25）

- 闭包穷举补144提交/112无提交/208一轮/48两轮/0非法；同时最大移除非最大可行子集（两互斥单写者均移除）。
- selector测试改目标窗2字段18并精确4/6；selector工作改一次遍历全部offered写条目计数（原生P=4328/C0=0，naive两遍805008），未计费。
- 原生预览补完整prepare账本/直接derive重算一致/正确CHILD标签/实际selector-rejection-费用；仍prepare零转移非step/可达。
- 详见 [AUD-519—524](A_UH2_AUD519_524_ECP1_SELECTOR_ACCOUNTING_AND_FULL_PREVIEW_LEDGER.md)。
