# U1H2 历史差分激活→实际生产贡献→后继机制 re-entry 取证报告（零原生）

- 任务：`U1H2_HISTORICAL_DIFFERENCE_ACTIVATION_TO_PRODUCTIVE_CONTRIBUTION_AND_MECHANISM_REENTRY`
- 角色：B 形式/结构分析 + C/Codex 固定历史与原始证据分析
- 输入基线：`main` `f58617b7d2f3335b75ee1284f88aff23b4de76cb`（A U1H2 授权绑定；A 开启 U1H2 提交 `75afc9fee1ebb98b8f07a64982fcfc4eaafe99d2`，含 U1H1 限定接受与纠正）
- 产物目录：`artifacts/U1H2_HISTORICAL_DIFFERENCE_ACTIVATION_TO_PRODUCTIVE_CONTRIBUTION_AND_MECHANISM_REENTRY/`
  - checker SHA256 `aebe4b3ab5eea41f95ede146b8b0944f2cd200b7dd33f0245c88880726f03956`
  - test SHA256 `6a273b7884faf87b18908a20763cef4286805c45c2062048bd1ce236f8520e1a`
  - result SHA256 `e4493bc1c5260943965cf55f1c3fada76d78badd406a35fecc6e414c05226362`
- 状态：`U1H2_L3_TO_L4_ENTRY_CANDIDATE_AND_STRONG_L4_GAP_VERIFIED`；强L4为 `STRONG_L4_NO_NEW_INCREMENT_NEGATIVE_PAUSE`（待D独立审计、A最终裁决）
- 零原生约束：`native_step_calls=0`、`natural_run=false`、`ready_to_run=false`、无新合成夹具、无旧代数/执行器门禁重跑；不调用 `u1r.step`；不改冻结基座/旧证据/U1H1原件；未跟踪 `uh2_i08_v8_target_fixture_g8zr8pk8/` 未触碰。

## 1. 固定证据核验与检索覆盖

固定输入（checker pins 全部通过）：
- G0 `world.jsonl.gz` SHA `c054d05c856fa869903b08b65f613a41cfd8d62c45049bdb0afa5e8462958ba2`，逻辑 SHA `f176b136956e3afe1020589e0d25fadd0a5d796b84e424739deb222d57e234ae`，320条；
- G1 `world.jsonl.gz` SHA `4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c`，逻辑 SHA `519b0ad2ba027f3aaaaa5a7f233427808ce6cf781aeae931a89763293747fa80`，320条；
- G1 result SHA `5d4542170b862d62750501ca11d9599f720025286e845a1e26f4ebee9264c4ce`；G0 result SHA `75ec5708866ac043fac7820de6bf591d0fcd1a78a156a6dfd261b8b4b1071690`；
- D U1H1 审计/独立核验/结果与 U1H1 result/checker SHA 全通过（pin 于 `u1h2_result.json`）。

结构核验：G0/G1 各320唯一 `(segment,profile,tick)` 键且键集相同；G1 40个8拍块；每块 `after->before` digest 连续、除块首外 `history == 前拍 pre_rel`、每条 `after == sha256(image)` 全部通过（零缺失）。

全量静态分类（G1 320条）：
- accepted relations 355；其中非空历史 delta cause 355/355；
- changed accepted writes 309（唯一字段事件154）；same-value accepted writes 558（唯一字段事件224）；
- **纯同值激活记录4条**：tick40885 compat 694961、tick360 compat 5985、tick2242 compat 38081、tick4504 compat 76433；
- distinct-new material changed write 41个唯一事件（相对 X、H均为新值）；
- 其中10个唯一来源事件在紧邻下一拍被 accepted relation 读取（15个关系级读）；规则窗持久再进入事件仅1个（Instance A）；历史激活使某槽 S≠2→S=2 的 SEAL 事件2个（38081 compat tick2245、38081 unified tick2241；后者仅活到2242后自HALT且新分配row2 pending未再活动）。

## 2. L3-only 同值激活：Instance B 与纯同值记录（已确认，不是积累）

固定 compat 段 `000000005985-000000006256`（source boundary6001，ticks353–360）：
- tick355：X/H child `[1,9]`=3，历史差分 cause（含 `[0,4]2→0`/`[0,66]2→0` 等）激活 WRITE@56/@80，写 `[1,9]=2`，G1 firstfill `[[1,0,2]]`；G0 同拍也写 child2且 firstfill相同（非G1独有新产物）。
- tick356：pre X child2, H3；WRITE@56 读 child2（以及当前 R0=1）写 child1，relation_changes `[[[1,9],2,1]]`；G1固定 witness tick356 field `[0,4]` actual1/reverted2 使 `effect_lost=[[1,9],1]`。
- tick357：X child1,H2；accepted WRITE@56 **写同值1**，其唯一 cause 为 `[[[1,9],2,1]]`；同拍 READ关系写 R0 `[0,4]` 1→2（另一历史 delta cause `[0,9]1→2` 驱动），故 relation_changes 仅 R0。
- tick358：X child1,H1；WRITE@56 写 child `[1,9]=2`（cause `[0,4]1→2`）；输出2数值上等于355旧值，但 H/X均为1，**不是旧版本保持/历史复制**，只是当前关系重新计算出的同数值；359 又写1。
- tick359：X2,H1；WRITE@56 读2写1；tick360：X1,H2；accepted仅 WRITE@56 同值1，唯一 cause `[[[1,9],2,1]]`，`relation_changes=[]`、`history_reset.differences=[]`——纯同值激活。
- row1 在窗口末仍 pending S1；无新规则/机制形成。D U1H1 纠正成立：356覆写后旧值2没有被数值抹除，357/360确以历史差分被消费，但只导致同值写，不能夸大为旧值对后继不同产物的因果必要性；358同数值不可冒充旧版本保持。
- 另外三条纯同值记录同样无 C1 新生产写：tick2242 compat 38081 的 READ@48/64/72/76/84 写 R0=2（X/H=2，因为 delta 在 S/status 等字段激活/未改变值；G1对全部接受关系仍要求cause）；tick40885 compat 694961 与 tick4504 compat 76433 的纯同值关系。

## 3. L3+规则窗新产物但失活：Instance A（修正版）

固定 unified 段 `000000075617-000000075888`（source boundary75633，ticks4449–4456）：
- tick4449 pre_rel row0 material offset0..3 word `[0,0,0,1]`；历史 delta（如 `[0,45]1→0`, `[0,46]0→2`, `[0,48]1→2`）激活 WRITE@36，写 `[0,9]`0→1，word变为 `[1,0,0,1]`；row1同时HALT写 S=3。
- tick4450 pre word `[1,0,0,1]`；SET0@0 与 @44 读该规则/字段并写 P0 `[0,2]` 0→17；同拍 HALT@36 写 row0 S=3。G1固定witness `[0,9]` actual1/reverted0 的 `effect_lost=[[[0,2],17],[[0,4],1]]`。
- P0=17在G0/G1 base 4450–4456持续存在；G1 image history 自4451起为17（pre-transition H 在4452–4456为17，4451 pre-H仍0，因 `H_{t+1}=X_t` 一拍滞后，后态H4451起=17）。但4451–4456 unified 块 accepted=0、offered=0；窗口末 S=[3,3,1] 无S2活跃主体。数值保持(L1)与历史保持(L2)成立，但没有合法可执行后继消费者；C4/C5失败，不是强L4。
- D U1H1 纠正的G0/G1差异已在checker逐项核验：G0 4449后 P0=1 vs G1 P0=0；G0 4450 firstfill `[[2,1,0]]` vs G1 firstfill `[]`；child row2 material前两格 G0 `[1,0]` vs G1 `[0,3]`。故P17的后续存在不等于同拍child继承；不得把G0/G1拼为同一自然谱系。

## 4. 最强候选：38081 compat 历史差分→SEAL→自维持有效循环（L4入口候选，非强L4）

固定 compat 段 `000000038081-000000038352`（source boundary38049，ticks2241–2248）：
- tick2244：child row1 仍 pending S1；pre X/H `[1,9]`=2；历史差分 cause `[[0,4],2,0]`（R0由前拍关系写产生）激活 WRITE@56/@80 写 child `[1,9]=0`（相对 X/H新值；注意根因之一是早前 material offset0 外部输入导致R0关系写，但2244→后链为内生关系/差分）。
- tick2245：`Δ[1,9]=(2,0)`（H=2,X=0）为 SEAL@88 **唯一 cause**（activation `(0,88,[[[1,9],2,0]],true)`）；SEAL accepted 写 `[1,S]=2`、`[1,BORN]=2245`，row1 S1→2 LIVE。`history_reset.after`同拍 row1保持 S1、BORN0，`differences`含 `[1,1,2,1],[1,101,2245,0]`。
- tick2246：row1 现已 LIVE，自身程序窗口48..91（预装材料）derive 出9个 offered、6个 accepted（READ@48/60/64/72、NEXT0@88、LOAD@84）；delta S `[1,1]=(1,2)` 是 NEXT0@88 等关系 cause，另有 `[1,9]0→2`（LIVE后输入）。accepted 写 P0 `[1,2]`0→1、R0 `[1,4]`0→2；relation_changes含 `[[1,2],0,1],[[1,4],0,2]`。
- tick2247：H P0/R0=[0,0]，X=[1,2]（来自2246自身输出）；delta P0 `[1,2]0→1` 与 R0 `[1,4]0→2` 为 row1关系 cause；accepted row1 仅 NEXT0@88（cause 为 P0 delta），写 P0 1→2；row1程序窗48..91未变。
- tick2248：H P0/R0=[1,2]，X=[2,2]；delta P0 `[1,2]1→2` 为全部 row1 accepted cause；accepted 4个READ@48/60/64/72 写 R0 2→0，NEXT0@88 写 P0 2→3；row1 S2保持至窗口末；row1仅写自身寄存器P0/R0，无外部关系读取其P0/R0；程序窗48..91从头到尾完全相同。
- G0基线：同段同profile在tick2241已由SEAL将row1 S1→2（无历史激活门控），2242起 actor1已接受关系运行（2242有6 accepted）；G1的2245 SEAL只是因历史delta门控而延迟/解锁既有潜在child程序。

判定：
- C1（历史差分触发新child写0；SEAL状态写新值）成立；
- C2（0经delta在2245成为SEAL唯一cause；SEAL写S=2/BORN2245进入未来状态，2246 row1自身关系以S delta为cause）成立；
- C3（2246新P0/R0、2247新P0、2248新P0/R0，相对X/H均新）成立；
- C4（row1输出P0/R0成为下一拍历史delta并驱动2247/2248 accepted关系；S2延续到窗口末）成立；
- C5（强L4）不成立：row1程序窗口48..91为预装未变材料；SEAL仅为固定生命周期资格写；row1只写自身寄存器、无外部消费者、无新规则/机制材料形成；G0已在更早拍无历史地运行同一child。故**L4入口候选成立（有限归档域），强L4仍未证**，记录 `STRONG_L4_NO_NEW_INCREMENT_NEGATIVE_PAUSE`。

## 5. 形式条件、M/N/C 与可证伪预测（摘要）

- L1–L4定义、固定G1“历史只通过Act筛选、写值由X派生”、引理2载体存活、引理3规则窗再进入、引理4自维持寄存器循环，见数学文 `mathematics/U1H2_HISTORY_DIFFERENCE_PRODUCTIVE_CONTRIBUTION_AND_L4_ENTRY.md`。
- `M_{t+1}=C(M_t,N_t)`：`M_t` 拆分保留规则/程序材料 `R_t`、可执行资格/寄存器 `Q_t` 与功能 `F_t`；`N_t` 是历史差分激活投影及前拍产物差分；`C` 为物理准备+固定derive/历史门控组合。38081候选证明历史差分可成为N并触发对既有R的新有效加工循环（入口），但未改变R（非强L4）；A改变R却因HALT杀Q导致惰性；B同值/循环未增新结构。
- 5条可证伪预测已入 result 与数学文：包括全量accepted必有非空cause（355/355实测）；纯同值/数值恢复不能算L4；载体在下一拍不存活则无C2；强L4须规则窗产物改变并活体消费（固定G0/G1中不存在）；对38081另行授权的累计history-reset预测移除SEAL/row1处理（本轮未执行）。

## 6. 结论、边界与后续

- 结论：固定真实历史中，L3历史差分激活明确存在；L3-only同值（B 357/360等4条）与L3+局部新产物（41个different-new material事件）可区分；Instance A是规则窗产物一次性后继生产但HALT失活、无数值消失却有资格/消费缺口；Instance B 355 firstfill有后继读取但无持续新机制；38081 compat 2244–2248给出符合C1–C4的**L4入口候选**，但**强L4机制形成/重组无固定历史实例**（C5缺口：预装未变程序、无新规则材料、无外部消费、G0已有）。
- 阴性暂停：`STRONG_L4_NO_NEW_INCREMENT_NEGATIVE_PAUSE`；不自动进入执行器/自然/新合成/门禁循环；具体候选与任何原生计算须另行授权。
- 边界：固定工程归档非自然谱系；无新机器能力、无Stage9/10/M9/H2/D04准入、无92格/完整历史身份/永久保留结论；D独立审计绑定本提交SHA，A最终裁决。
