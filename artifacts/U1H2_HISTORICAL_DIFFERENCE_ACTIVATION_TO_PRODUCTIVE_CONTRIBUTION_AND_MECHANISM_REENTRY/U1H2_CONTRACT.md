# U1H2 历史差分激活→实际生产贡献→后继机制 re-entry 契约

- 任务：`U1H2_HISTORICAL_DIFFERENCE_ACTIVATION_TO_PRODUCTIVE_CONTRIBUTION_AND_MECHANISM_REENTRY`
- 角色：B 形式/结构分析 + C/Codex 固定历史与原始证据分析（`artifacts/U1H2_HISTORICAL_DIFFERENCE_ACTIVATION_TO_PRODUCTIVE_CONTRIBUTION_AND_MECHANISM_REENTRY/`）
- 输入基线：`main` `f58617b7d2f3335b75ee1284f88aff23b4de76cb`（A U1H2 开启/绑定；U1H1 限定接受与纠正基线 `75afc9fee1ebb98b8f07a64982fcfc4eaafe99d2`）
- 证据对象：固定 U1-R G0/G1 原始工程历史归档（各320条/结果/SHA/RESULT）及 D U1H1 审计/纠正原件。**零原生、无新合成夹具、无旧代数/执行器门禁重跑、不调用 `u1r.step`**；固定归档源自真实原始存储段/前像的工程历史，不是自然谱系。

## 交付文件

- `u1h2_checker.py`（SHA256 `aebe4b3ab5eea41f95ede146b8b0944f2cd200b7dd33f0245c88880726f03956`）：静态读取固定 G0/G1 归档/结果与 U1H1/D 原件；核 SHA/320+320唯一记录/逐块 digest 与 `H_t = X_{t-1}` 连续性；对全部355 accepted relations、309 changed writes、558 same-value writes 及全部 delta/activation/reset 统计和分类；给出唯一 L3-only、局部新产物、规则窗载体、SEAL唤醒与候选链。无机器 step/无合成。
- `test_u1h2_checker.py`（`U1H2_TESTS_PASS`）：断言所有核心计数、候选事实、强 L4 阴性边界与结果文件复算一致。
- `u1h2_result.json`（SHA256 `e4493bc1c5260943965cf55f1c3fada76d78badd406a35fecc6e414c05226362`）：机器可复算结构化结果（含固定输入 SHA、检索覆盖、逐掩码事件、候选链、形式条件与可证伪预测）。
- 数学/结构主文：`mathematics/U1H2_HISTORY_DIFFERENCE_PRODUCTIVE_CONTRIBUTION_AND_L4_ENTRY.md`
- 任务报告：`science/Q-GAP13-5_UH2_CONTINUOUS/U1H2_HISTORICAL_DIFFERENCE_ACTIVATION_PRODUCTIVE_CONTRIBUTION_AND_MECHANISM_REENTRY_REPORT.md`

## 固定输入核验

- G0 压缩归档 SHA256 `c054d05c856fa869903b08b65f613a41cfd8d62c45049bdb0afa5e8462958ba2`；逻辑账本 SHA256 `f176b136956e3afe1020589e0d25fadd0a5d796b84e424739deb222d57e234ae`；320条。
- G1 压缩归档 SHA256 `4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c`；逻辑账本 SHA256 `519b0ad2ba027f3aaaaa5a7f233427808ce6cf781aeae931a89763293747fa80`；320条。
- G0/G1 result SHA 与 D U1H1 审计/结果原件 SHA 全部在 checker pins 中逐项核验通过；G1 每块8拍 `before/after` digest 连续、除块首外 `history == 前拍 pre_rel`、每条 `after == sha256(image)` 全通过。

## 核心结果（固定历史内，非新运行）

1. **L3 与同值激活（已确认）**
   - 320条 G1 中355个 accepted relation 全部有非空历史 delta 激活原因；309 changed accepted writes、154唯一字段事件；558 same-value accepted writes、224唯一字段事件。
   - 4条纯同值激活记录（`40885 compat 694961`, `360 compat 5985`, `2242 compat 38081`, `4504 compat 76433`）；其中 tick360/357实例B证明历史 delta 可作为唯一激活条件诱导同值写，但没有新产物/机制。
   - 修正 D U1H1 边界：实例B旧值2在356覆写后仍留在 H，并在357/360作为 delta 消费；但357/360仅同值写1；358写入数值2是新计算（H/X均为1），不可冒充355旧版本保持。B 窗口 child 行始终 pending S1，无新机制。

2. **L3+局部新产物（真实存在，但不自动为强L4）**
   - 41个 distinct-new material changed write事件（相对 X/H 均为新值），其中10个唯一来源事件在紧邻下一拍被 accepted relation 读取（15个关系级读事件）；多数为 pending/临时字段或循环覆盖，未形成持久新规则。
   - 实例A（75617 unified 4449→4450）：WRITE@36 由历史 delta 激活写 `[0,9]` 0→1，使 row0 规则窗字 `[0,0,0,1]→[1,0,0,1]`；下一拍 SET0@0/@44 读该规则写 P0=17，G1固定witness `[0,9] actual1/reverted0 effect_lost=[[0,2],17],[[0,4],1]`。但同拍 HALT@36 写 S=3，4451–4456 accepted/offered均0；P0=17在G0/G1 base及G1历史(4451后image H=17)保持到4456，却无合法可执行消费者/存活S2主体。故满足规则载体改变+一次性后继生产，失败于持续re-entry/资格保留，不是强L4。并核验D纠正的G0/G1差异（G0 4449后P0=1 vs G1 0；G0 4450 firstfill `[[2,1,0]]` vs G1无；child前两格 `[1,0]` vs `[0,3]`）。

3. **L4入口候选：既有潜在程序的延迟解锁+自维持有效循环（限定，需D/A裁决）**
   - 38081 compat tick2244–2248：历史 delta `[0,4]2→0` 激活 WRITE@56/@80 写 child `[1,9]=0`（X=H=2，distinct-new）；下一拍 `[1,9]:2→0` 作为唯一原因激活 SEAL@88（`causes=[[[1,9],2,0]]`），将 row1 S1→S2、BORN→2245；history_reset 对同一拍保持 S1/BORN0。row1 因此从不可derive的pending变为LIVE。
   - tick2246 row1 自身关系被历史 delta S `[1,1]1→2` 等激活并 accepted（6个关系），写 P0 0→1、R0 0→2；tick2247 仅由自身P0 delta `[1,2]0→1` 激活 NEXT0 写 P0 1→2；tick2248 由P0 delta `[1,2]1→2` 激活 READ/NEXT0 写 R0 2→0、P0 2→3；row1 S2保持至窗口末，程序窗48..91未变。
   - 这满足有限结构条件C1–C4的“L4入口候选”（历史消费产生新的有效处理机制并自维持复用输出）。**但不是强L4机制形成**：row1程序窗口48..91为预装保留材料（未由历史产物构造/重组）；row1只写自身P0/R0寄存器，无外部消费者；G0基线早在2241已无历史地seal并运行同一child（甚至更早）。故强L4（产物参与新规则/机制材料形成/重组）仍为 `STRONG_L4_NO_NEW_INCREMENT_NEGATIVE_PAUSE`；不将潜在程序解锁冒充新规则形成。

4. **形式条件与可证伪预测**
   - L1材料保持、L2历史保持（G1 `H_{t+1}=X_t`，写值经物理准备保留到下一拍才进入delta/未来H）、L3历史消费（accepted relation的reads/E与delta交集非空）、L4入口C1–C4与强L4附加C5（产物改变并保留新规则/机制材料，有外部后继消费且非G0既有能力）写入结果与数学文。
   - 5条可证伪预测见 result；包括对38081候选若另行授权的累计history-reset应移除SEAL/row1处理的预测（本轮未执行任何干预）。

## 边界与停止

- 固定 G0/G1 归档是真实原始段/前像的工程历史，**不是自然谱系、不是新机器能力、不是 Stage9/10/M9/H2/D04 准入**；没有新原生运行、没有预算/READY、没有合成夹具、没有旧代数/门禁重跑。
- 不改冻结基座、旧证据、U1H1 原件、A 的 CURRENT/HANDOFF/PROJECT_MAP/manifest；不触碰未跟踪 `uh2_i08_v8_target_fixture_g8zr8pk8/`。
- D 独立审计此提交并绑定精确 SHA；A 最终裁决 L4入口候选是否成立、强L4暂停与下一步；不自动进入执行器/自然/合成循环。
