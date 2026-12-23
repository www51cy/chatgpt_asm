# A · Q-GAP13-5 基础组合综合、停止审计循环与 6137 首填功能后果预注册

- 角色：A（科研经理）；基线 HEAD：`15560c8f07ffd8fa6902513b38c718efec287894`。
- 输入：AUD-83—87；固定 64 条 Q-GAP13-5a 见证及 v2 集合结果 [RESULT.md](../artifacts/U1_R_UNIFIED/gap13_5a_combination_sets/RESULT.md)（输入 G1/formation gzip SHA 不变）；[R5B](../mathematics/NL54_R5B_HISTORICAL_CONTRIBUTION.md)、[未来有效状态闭包](../mathematics/U1_FUTURE_STATE_CLOSURE_REACHABILITY.md)、[BR-W 资产链](../bases/MINIMAL_UNIT/MANIFEST.md)、[§159](../artifacts/U1_FUTURE_STATE_CLOSURE/witnessed_writer_handoff/RESULT159.md)、[§178](../artifacts/U1_FUTURE_STATE_CLOSURE/productive_contribution_carry/RESULT178.md)、[§180](../artifacts/U1_FUTURE_STATE_CLOSURE/product_feedback_consumer/RESULT180.md) 与冻结 `bases/U1-R/src/u1r/` 实际语义。
- 边界：本轮**不再修补归档验证器、不再重跑固定归档计算、不新增机器/自然运行**；本文件是 A 的基础组合综合与一个具体预注册命题（待独立 D 准入），不是构造完成、D 验收或运行授权。冻结 U1/L567/I08、公开入口、GRANT、旧证据不变。

## 一、§58 五问

1. **为什么产生这一步**：上一轮 AUD-78—82 的 v2 集合核验已确认 64 条固定材料中的 11 条单关系、18 条集合级替代供值、35 条 no-op，并提取出 1 条首填材料值差异（formation holdout 6137 的 363→364→365）。AUD-83—87 又指出实现/数学边界，并明确近几轮已陷入“审计修订—补验证器—再更新文档”的循环。当前缺少的不再是局部证据数量，而是把这些认识综合成基础组合数学并给出一个可进入机器构造检验的具体命题。
2. **继承什么**：固定 64 条见证及归档 SHA；单关系/集合 v2 结果（含 18 条替代供值、3 条状态输出差、1 条首填值差、全 140 keep-one 臂）；C0—C3 与组合来源 L0—L3 的区分；R5B 的 F=(K,Y,D)、S+Cert_h、未来闭包定义；BR-W 的有限组合能力问题；U1-R 的 `World`/`HistoryWorld`、`derive`、`history delta`、`_compose_derived` 与 `evolve_history` 实际语义；§159/§178/§180 只作为 U1 历史问题约束，不移植为 U1-R 端口已证事实。
3. **新科学问题**：在不改变冻结物理、只在固定材料上提出一个具体可反驳命题的前提下，局部首填材料值差异（formation holdout 6137 的自然臂首填 `[1,4,1]` vs 整组移除臂首填 `[1,4,0]`）在固定的有限未来输入域和明确输出契约下，能否到达后继加工/生产输出？还是只是固定时刻的局部材料差，未进入未来功能端口？同时，基础组合数学如何容纳替代供值、互补核心、合法域 A_Q 及历史/终值/功能三层区分？
4. **成功增量**：形式化 U1-R 组合约束（单步合成不合成新值；替代/互补核心/support family 的区分；资源固定和工作域合法前置），并把首填值差异变成一个有确定种子、有限输入域、端口输出合同、负控和停止条件的 Q-GAP13-5 候选命题 P1；若后续 D 准入并执行后出现 K/Y/D 差异，就得到首填历史材料进入未来功能端口的有限见证；若在域内全同，则得到该局部首填差在声明时域/端口下无未来功能效应的有限边界。本文件本身不授权执行。
5. **失败/反证与停止**：若 P1 无差异，不把“首填材料不同”继续称为潜在生产贡献；只记录有限域/端口边界，不推广到无限未来；若 P1 有差异，因三个 keep-one 臂在已有结果中等同于自然臂的完整 t+2 事件/状态，它仍是替代供值的未来后果，不能直接称互补新能力，必须另立版本化候选并检验旧 F 保持、C1/C2/C3、资源/Q、匹配对照和独立 D 准入。无论结果如何都停止默认扩大归档分析。

## 二、AUD-83—87 的独立处置（不再进入新的本地验证器循环）

| 编号 | 复核与裁决 |
|---|---|
| AUD-83 | 成立。既有 v2 的 `arms_admissible_status_commit` 只在 a1 状态 COMMIT 上取布尔，未把每个后继臂的状态直接合取；这是程序判据实现边界。读取现有 JSON 可确认 actual/单 d/整组后继输出均为 COMMIT（64/64），本轮不新建验证器或重跑归档；后续命题须把合法性/状态作为每臂独立检查。 |
| AUD-84 | 成立。3 条状态输出差异不是 3 个终值差异：38233 compat/unified t2249 是旧值 2 vs 0、同收敛到新值 1 的路径差；只有 6137 t363→365 的首填终值 1 vs 0 不同（槽1内容格4；伴随槽1字段13 3→1 vs 3→0）。区分历史路径差、终值材料差与功能差。 |
| AUD-85 | 成立。18/18 集合组移除后完整后继状态摘要不同，但只有 3/18 指定局部加工事件差、1/18 首填终值差；后继局部事件相同不推出完整未来有效状态相同，后继状态不同也不自动是功能差异。采用未来有效状态闭包与明确输出合同，不用下一个未预注册局部字段继续追证。 |
| AUD-86 | 成立。互补性不能强制整个组织对某功能不可约；需允许互补核心与冗余/替代成员共存。采用 support family 与最小支持核心：单个成员即可提供为替代，存在大小为 2 的最小核心且无单成员可提供才是组合互补核心。 |
| AUD-87 | 成立。停止以审计编号驱动的新增固定归档验证器/修补循环；把 AUD-83—86 作为上述数学与下一预注册命题的约束，不再各自另开归档任务。 |

## 三、基础组合数学与 U1-R 物理约束（A 综合，待 B/D 核验）

### 3.1 当前 U1-R 组合语义的两个源码级事实

对固定冻结源码（`bases/U1-R/src/u1r/relations.py`、`state.py`、`transition.py`）记 \(X_t\) 为物理阶段后的 rows（`pre_rel`），\(R_t\) 为 accepted 关系集，\(C(X_t,R_t)=\mathrm{patch}(X_t,\bigcup_{r\in R_t}\mathrm{writes}(r))\)，冲突键先排除。

**F1（单组合不产生新值）**：在冲突筛后的 accepted 集合上，对任意字段 \(p\)，
\[
C(X_t,R_t)(p)\in\{X_t(p)\}\cup\{(p,v): (p,v)\in\mathrm{writes}(r),\ r\in R_t\}.
\]
即 `_compose_derived` 只做冲突筛选、许可筛选和已有 writes 的并集/patch，不在单步合成中产生新的写入值。证明直接由 relations.py 124--128 的 union 与 state.py 48--58 的 `patch` 逐键赋值得到。故任何基础组合“新增值/新能力”不能仅从单拍合成 union 中声称，必须经过后续合法状态、history delta、关系形成/激活/输出或资源/控制条件。

**F2（后继条件进入实际时机）**：`evolve_history` 的激活条件以 `reads ∩ delta` 与 writes 非空决定 eligible，再经 conflict/permit 合成；当前 `HistoryWorld.history` 保存上一拍物理 \(X_t\)，后继物理 `prepare` 生成 \(X_{t+1}\)。因此关系写入只有在下一拍仍保留在状态/被物理作用并在后继 delta/读取/合法性路径中被使用时，才可能影响后继加工。该事实限定了后继预注册必须观察实际未来输出，而非单拍 union 或记录存在。

### 3.2 合法域、贡献层与 support family

在固定背景 \(b\)、合法状态域 \(W_b\)、输出契约 \(Y\)（含拒绝/终止/期限域 \(D\)）与 accepted 集合 \(R_t\) 上，对 \(S\subseteq R_t\) 先定义
\[
A_Q(S): \text{实际臂和移除/替代臂均合法且转移状态为 COMMIT（或预注册的允许终止状态）}.
\]
只对合法臂定义状态/字段/后继贡献（不合法或拒绝不等于阴性定理）：
- \(C_1^{\mathrm{rel}}(S)=A_Q(S)\wedge[C(X_t,R_t)\ne C(X_t,R_t\setminus S)]\)；
- \(C_1^p(S)=A_Q(S)\wedge[C(X_t,R_t)_p\ne C(X_t,R_t\setminus S)_p]\)；
- \(C_2(S)\)：同一固定后继输入下，后继加工/输出事件（按明确端口）不同；
- \(C_3(S)\)：固定 \(b,W,Y\) 与 K/Y/D 下，旧 F 保持或新能力增量有匹配对照和 S+/Cert_h。

对给定局部性质或功能端口 \(f\)，定义 support family \(\mathcal S_f(R)=\{S\subseteq R:f\text{ 在合法臂 }S\text{ 成立}\}\)：
- **单成员/替代供值**：存在多个 \(S\in\mathcal S_f(R)\) 仅由不同成员提供，且 \(f\in\mathcal S_f(\{r\})\) 对多个 r 成立；冗余成员可并存；不能把冗余直接视为无贡献；
- **互补核心**：存在最小支持核心 \(K\subseteq R\)（\(f\in\mathcal S_f(K)\) 且对每个真子集 \(S\subsetneq K\)，\(f\notin\mathcal S_f(S)\)），且 \(|K|\ge 2\)；不要求整个组织 R 不可约，R 可有冗余/替代成员；
- **弱组合新增**：存在 \(A,B\subseteq R\) 使 \(f\) 在 \(A\cup B\) 出现而不在 A 或 B 单独出现；这是比“整个 R 不可约”弱的可用判据，不等同于 \(|K|\ge2\) 的最小核心判定，二者都要报告。

本轮固定证据在 C 层：\(C_0=64\)；单关系严格状态/读取 \(C_1=11\)；集合组 target 字段 \(C_1\) 共29（11单+18替代供值）；18/18 group removal 只改目标字段、keep-one任意成员恢复实际事件、全140 keep-one臂事件一致；但**没有功能端口互补核心、旧F保持或C3证据**。3条状态输出差→只有1条首填终值差；其余2条是路径差收敛，不能用路径差当功能差。

### 3.3 对基础机器构造的约束

1. 不能以单拍 accepted 关系或单个字段写入作为“新组合能力”的充分证据；F1 说明单拍 comp 不新造值，F2 要求后续合法状态和实际消费者路径。
2. 不能把不能独立贡献的单成员排除出组合研究；替代供值是多支持集合问题，需同时报告 support family、最小核心、冗余成员及合法域。
3. 不能把局部路径差/完整状态摘要差/终值材料差/功能端口差互相替代；后继闭合和外部输出合同按 R5B/未来闭包固定。
4. 后续具体候选必须同时给出 \(A_Q\)、\(C_1/C_2/C_3\)、旧 F 保持、固定资源与观察边界、匹配对照；本轮唯一新的具体命题如下。

## 四、具体 Q-GAP13-5 预注册命题 P1（待独立 D 准入，不执行）

### 4.1 固定背景与种子

- **b**：冻结 `u1r`（基线 HEAD `15560c8f07ffd8fa6902513b38c718efec287894`；源码 SHA 按 `verify_single_engine.py`）；profile=`compat`；输入/资源/检查点/观察契约保持；固定 law_id=`formation_trial=True`（与固定 formation 归档状态来源一致，不混用 G1 律）；世界合法域为 `World`/`HistoryWorld` 校验域、GRANT/cost/Q 原样。
- **固定输入证据**：formation 归档 `formation_integration_world.jsonl.gz` SHA `8c4f34afa8188087a519b03521f256d0229e9aa2889fbd1e4c39eb4d4656e2db`；窗口 `holdout|store/writer/segments/000000005985-000000006256.jsonl.gz|compat|6137`；见证 `t=363→364→365`，字段 `0:4`（control R0）整组移除。现有 v2 状态摘要（World digest after event tick365）：
  - \(s_1\) 实际臂：`721a39e4e207b4de92b8fc4dba651cedcc3a8edd2cb4520a67320bb26b8924ab`（首填 `[[1,4,1]]`）；
  - \(s_0\) 整组移除臂：`135070d98219a8acf2203994d9a315caab7aad77c4c60cabcabb23c479dcfeb5`（首填 `[[1,4,0]]`）。
  组 \(G_p=\{(0,48,READ,0100),(0,72,READ,0101),(0,84,LOAD,2000)\}\)，三者均写 `0:4=1`；已有结果中三个 keep-one 臂的完整 t+2 事件与实际臂相等（其状态即为 \(s_1\)）。种子须从固定归档 SHA 与经 D 审查的基线重建，若摘要/状态不符则停。
- **有限输入域 \(W_b\)**：固定 token 集 \(\Sigma=\{65,66,67,19990,19993,20320,22909,30028,65281,65292,1114112,128512\}\)（Q-GAP13-2 的 12 固定探针，含 ABSENT）；\(W_b=\Sigma^2\)（144 个长度2输入词）。对每个种子只重置 tape=w、cursor=0，保留 profile/rows/history/tick/credit；执行 H=2 个原生拍，law_id 同一 `formation_trial=True`。不得改动种子其它字段、不重跑归档搜索。
- **输出契约** 对每臂 \(s=\{(s_1,s_0)\}\)、每 \(w\in W_b\)，记每拍 \(t=1,2\) 的原生事件投影为
  \[
  K_t=\{\text{ordered accepted relation identities/write keys},\ \text{control-field relation\_changes }(0\ldots8,101)\},
  \]
  \[
  Y_t=\{firstfill,\ allocation,\ seal,\ released,\ \text{content/program cell (fields }9\ldots100)\text{值变化}\},
  \]
  \[
  D_t=\{status,\ cost/credit,\ legal/exception,\ EOF\}.
  \]
  定义行为结果 \(\operatorname{Res}_b(s,w)=((K_t,Y_t,D_t))_{t=1,2}\)；只用上述端口，不以完整 state digest、状态全像、累计历史或未声明字段代替 Y。观测器不得改变状态/随机/调度；非法状态、异常或拒绝在 D 中分别记录。
- **P1 命题**：是否存在 \(w\in\Sigma^2\) 使 \(\operatorname{Res}_b(s_1,w)\ne\operatorname{Res}_b(s_0,w)\)？报告首个分歧的 \(w\)、拍、端口 (K/Y/D) 和完整 witness；若都不存在，报告在 \(W_b,H=2\) 上的有限行为等价。特别记录归档剩余词 `(19993,19993)`。

### 4.2 对照、负控、资源与停止条件

- 重建/回放：固定归档 SHA 强制；\(s_1,s_0\) 摘要与现有 v2 记录一致；full restore 与观察非干扰检查；三 keep-one 臂状态等于 \(s_1\)（若 D 复核；其已有 t+2 事件等于实际）。
- 对照：\(s_1\) vs \(s_0\) 同输入域逐词配对；不做全归档扫描或额外窗口；若需额外参照，只允许独立 D 事先批准的固定校验，不事后追加。
- 负控：非法 token/越界状态构造必须被拒绝；若出现异常必须记 D 而不是跳过；任一臂非法/摘要不符则停止，不把失败当阴性。资源/GRANT/profile 不变，成本/信用记录在 D。
- 停止：P1 只在独立 D 核准本预注册与种子身份后，经用户授权执行一次固定集合（2 种子×144词×2拍）；不得据结果自动扩词长、换档案、加窗或启自然运行。出现 Y 差异只报告为有限 K/Y/D 发现，并进入版本化候选设计与旧 F 保持检验；出现有限等价则记录有限阴性边界，不推出普遍等价。无论结果均停止本支线，不把局部结果称 C3/递归/自然。

## 五、MAP 与下一步

- S01 综合节点维护：组合来源 L0—L3 与贡献层 C0—C3 分开；保留 64 条固定证据、18 条替代供值、1 条首填材料值差异、AUD-83—87 的边界与本 P1 预注册提案；不新增节点/边，S01 OPEN，坐标仍 U10，GAP-13 OPEN。下一地图快照在独立研究提交中包含本裁决/预注册，避免指向早于继承原件的版本。
- 下一步不启动归档修订或新验证器：把本文 P1 作为 D 准入材料；准入前不执行 P1、不新建版本化机器/自然运行；若 D 准入并要求候选，再以 P1 输出合同和旧 F 保持条件锁定有限候选。
- 状态：Q-GAP13-5 仍只有具体预注册命题 P1、尚无已执行结果/版本化机器候选；C0—C3、F1/F2、support family、替代/互补核心为可反驳的 A 综合，待 B/D 独立核查。冻结 U1/L567/I08、公开入口、GRANT、旧证据不变，零新机器/自然运行。
