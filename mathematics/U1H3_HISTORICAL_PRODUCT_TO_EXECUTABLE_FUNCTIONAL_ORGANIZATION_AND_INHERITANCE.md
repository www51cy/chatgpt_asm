# U1H3 固定历史中产物→后继可执行功能组织与功能继承：条件、M/N/C 与边界

- 角色：B 形式/结构分析 + C/Codex 固定历史取证；零原生、无新合成夹具、无旧代数/执行器门禁。
- 固定证据：§200 `run200` 六件原件的逻辑 SHA 全部匹配 `SHA256SUMS`（`states.jsonl 7b2eb6c2…`、`events.json d90db4e7…`、`attempts.jsonl fcd418c3…`、`start.json 2217a3da…`、`end.json 611c3474…`、`status.json 81673897…`）；复算见 `artifacts/U1H3_HISTORICAL_PRODUCT_TO_EXECUTABLE_FUNCTIONAL_ORGANIZATION_AND_INHERITANCE/u1h3_result.json`（SHA256 `8dcd10d5…`）。
- 边界：run200 是既有固定原始开局候选工程历史（含分层候选特性与 distributed gate；alternate branch 事件0），不是自然谱系、不是最小 U1-R 物理、不是 Stage9/10 准入。以下定理仅在该固定历史/候选法律的有限证据域内陈述。

## 1. 形式对象与定义

一次固定历史的连续状态序列
\[
S_0,S_1,\dots,S_T,\quad T=68487,
\]
其中每拍状态包含各节点 `uid` 的 92 格材料 `mem[0..91]`、`live`、`pc`、`ptr`、`reg`、`child`、`halt/fault` 与 `born`，以及全局 `events/trace/provenance/selfwrites/generic_writes`。程序带固定为
\[
\mathcal P=[48,91],\qquad R(u)=\mathrm{mem}_u[48:92]\in\{0,1,2\}^{44}
\]
即 11 条 4-trit 指令；固定解码 `op=3a+b, arg=3c+d`（运行200候选另含局部 `normalize_operands` 对 `op=2/3` 的有效归一化，记录于 trace）。

**产物写 (product write)**：在 tick t 由活节点 p（writer）执行的 accepted `op=2` WRITE，写入 recipient 节点 q 的域地址 `f`、值 `v`，使后态 `mem_q[f]` 由 `old` 变为 `v`（`old=null` 表示首次填入），并记录于 trace/provenance；若 `f∈\mathcal P` 且 `q` 是 pending 子体/后续主体，则该写可构成后继可执行程序材料。

**功能组织形成/改变 (FOC)**：存在同一固定历史中的产物写序列，使某后继节点 q 的程序带由空或旧值变为新程序字 `R(q)|_{pc}`，其后 q 被 SEAL/出生并在 tick t'>t 首次/再次 fetch 该 pc；trace 的 `(op,arg)` 与修改后的指令字相符（在固定归一化下）且产生可区分状态/行为效果（写入、寄存器、指针、控制流或后代）。

**已有有效功能保持 (OFR, local)**：在 FOC 后同一历史区间内，至少存在以下可核验执行证据之一：
1. q 继承并实际执行与父体相同的未改指令字（shared word executed），且父体或同历史其他活体继续执行旧程序；或
2. 父体在同一历史中继续按旧程序执行若干 accepted trace 后才终止；
3. 新行为产生的后代继续执行从旧结构保留的指令。
OFR 是**执行/功能保持**而非要求所有 92 格字节永久不变；run200 的 distributed gate 可在出生后改写父体程序格，故“字节永久等同”不是必要条件，也不是本证据的主张。

## 2. 固定 U1 候选域的必要条件

**N1（空初始程序与完整写入）** 子体 q 在 ALLOC tick 的 92 格全为 `null`、`live=false`；出生前其 44 个程序格全部由 accepted WRITE 写入且 `selfwrite=0`，末写值逐格等于 BIRTH 记录的 program。若出生时程序已预装/未变（如 U1H2 G0/G1 C候选），不能声称产物构建了后继程序组织。

**N2（产物来自运行计算而非旁路标签）** 程序格新值来自 writer 的 `reg`（实际运行状态）；trace 记录 `op=2,arg=0,ptr=f,reg=v,child=q`，provenance `new=v` 且写前后状态旧值/新值匹配。对于固定域中的组合值，应有 `v` 不同于父体同格旧值（或覆盖 `null`），从而不是复制/预装同一字节。

**N3（指令有效并实际 fetch/执行）** 修改后的 4 格字在固定解码/归一化下产生有效的 `(op,arg)`；q 出生后 trace 出现对应 `pc` 且 `op/arg` 与修改后字相符；若无出生后 fetch/执行，则只是静态材料差异，不构成功能行为。

**N4（行为效果可区分）** 新指令的执行必须造成可核验的状态/控制效果（例如 run200 child9 的 `op2 arg1` 自写使 content `mem[0]:2→0`、selfwrites_all changed=1；child7 的 `pc0` 由父体当前 `op5 HALT` 改为 `op1 READ` 并使子体延续执行/繁衍），而非只写同值或无效果空转。

**N5（旧功能局部保持）** 需出现 shared unchanged word 的实际执行、父体出生后继续 accepted trace、或后代继续执行旧结构之一；若所有旧指令均被替换且旧主体在产出前终止，则不能声称同时保留已有有效功能。

**N6（同一固定完整历史与零拼接）** 所有链必须来自同一份完整原始历史的连续 tick/状态/事件，原件 SHA/状态连续性可独立复算；不得把不同窗口、不同候选或 G0/G1 与 run200 拼接。零新原生/合成/反事实重跑的证据类型须明确。

## 3. 有界充分条件与证据

**命题（固定域有界功能组织继承）** 若一份完整固定的合法历史同时满足 N1–N6，则在该历史域内存在“前次实际产物→后继可执行程序组织改变→后继实际消费→旧有效功能局部保持”的同历史证据（bounded FOC/OFR）。这不是对任意法律或自然演化的普遍定理。

run200 中两个独立实例满足 N1–N6（详见 result/报告）：
- **child7**：ALLOC22674（全 None）→ parent6 在22724/22784/22820/22836将 child7 程序格48/51/50/49最终写成 `[0,1,0,1]`（覆盖44格、唯一父写者）；出生23055 program pc0 `[0,1,0,1]=(op1 READ,arg1)`，而 parent6 tick23054 pc0 `[1,2,0,1]=(op5 HALT,arg1)`；3个指令字差（pc0,8,9）、**8/11字相同**；child7 tick23056 首条 trace 在 pc0 执行新 READ；postbirth trace1152、tick24230生child8；parent6 postbirth trace445并保持旧循环执行至23853，23854 HALT；shared pc实际执行≥3。小改动+旧循环保持+父体延续 = FOC+OFR 最直接实例。
- **child9**：ALLOC24992（全 None）→ parent8 46次程序带写入（唯一writer、覆盖44格）→ BIRTH25793；与 parent8 tick25792 program 差16格/10字，仅 pc1共享；具体计算产物链：tick25580 parent8 READ ptr90 reg2 → tick25581 WRITE child9 ptr90=2 → tick25582 WRITE child9 ptr49=2（provenance changed, oldNone, new2），而 parent8 同格cell49=1；16次程序写入的source_value与parent同格不同。出生后 tick25794 child9 pc0 `[0,2,1,0]`（raw op2 arg3，归一化 op2 arg1）自写 `mem[0]` 2→0（selfwrites_all changed=1）；postbirth trace3258、生child10(26182)/child11(32624)；parent8 postbirth trace802至27317，27318 HALT；旧功能保持为 parent8 局部继续执行而 gate 之后改写父体部分程序格（记录于结果，非字节永久主张）。全44格从空构造+计算所得非拷贝字+新行为+后代 = 更强的程序组织形成/重组固定域实例。

**失败/阴性对照（同历史/前任务）**：
- U1H2 G0/G1 C候选：预装44格程序在 G0/G1 全部 pre/after 完全相同，历史门控只改变启用时点；虽自输出再激活，但 N1/N2 不成立，不能作程序组织形成的强证据。
- U1H2 B355/357/360 同值/寄存器循环：无程序改变，N3/N4不成立。
- 仅静态程序字节差、无出生后 fetch/执行或旧主体/共享指令保持的候选，只满足材料变化，不满足 N3–N5。

## 4. `M_{t+1}=C(M_t,N_t)` 与保功能

对固定 U1 候选，抽象分解
\[
M_t=(R_t,Q_t,F_t)
\]
其中 `R_t` 为各主体程序带 44 格与材料，`Q_t` 为节点存活/待生/子体/寄存器/指针等资格状态，`F_t` 为在 `R_t` 上由固定 ISA/候选归一化给出的执行功能；`N_t` 为 t 拍真实产物与环境输入（READ 输出、父体 WRITE 的 `reg`、gate/input 扰动）；`C` 为 WRITE+SEAL+FETCH/execute 的组合：
\[
M_{t+1}=(R_{t+1},Q_{t+1},F_{t+1})=C(M_t,N_t).
\]
- child7：N_t（parent6 的44格程序写产物）重建 child7 的 `R_{birth}`，C 在 child7 上保留8/11共享字并形成新 pc0 READ；`F_t` 的旧循环（pc5/6/7）在 child7 和 parent6 继续执行，同时新行为使 child7 延续到 child8；C 不是只保存旧 R，也不是只换启用时点。
- child9：N_t 的 READ90→WRITE49 等产物写入改变 `R` 的 pc0/多字，使 `F` 产生新自写行为并生成后代；旧 parent8 在出生后继续执行旧 R 802条 trace，构成局部旧功能保留。之后 gate 与后代继续改变 R/Q，说明 M 的保持是动态执行保持而非固定字节身份。
- 对 U1H2 C 候选：N 只触发 SEAL/self-output register loop，R 不变，故 M 的更新只是 Q/寄存器层而非程序组织层；这是两者关键区别。
- 对 U1H2 A 4449→4450：N 改变规则窗使 SET0 产 P0=17，但 HALT 夺走 Q 的可执行资格，R 后续又被 input 变异，无持续功能保持；失败 N5。

## 5. 可证伪预测与最小下一步约束

1. 若某候选声称产物形成后继程序组织，但 child ALLOC 状态非空/非全None或程序带未被 sole-parent accepted writes覆盖44格，则该声称应被拒绝（U1H2 C预装程序即反例）。
2. 若程序字改变后无对应出生后 trace fetch/execute，或执行效果与旧字无差异，则不能称功能行为改变（N3/N4检验）。
3. 若新行为后无共享旧指令执行、父体postbirth continuation或后代旧结构执行，则旧功能保持不成立（N5检验）。
4. run200 的 gate 漂移预测：不能以“parent字节永久不变”作保持判据；未来若在另行授权实验中隔离 gate/改写并重跑，应预测 parent-child 程序差与共享执行统计随 gate 变化，但 child7/9 的 birth program 写入链及新 pc0 行为链应仍由写入产物给出。
5. 本结果不蕴含当前自然 U1-R G0/G1/Stage9：若固定自然/最小 U1-R 历史中不存在“空子体→44格父产物写入→新字执行→共享旧功能保持”的链，则自然强 L4 仍未证；需要另行新的固定自然原件或明确授权实验，不在本轮执行。

## 6. 结论

在固定完整候选工程历史 run200 的同一次 68488 拍连续记录中，N1–N6 有可核验实例：子体程序不是预装，而由父体真实 WRITE 产物44格构造；改变后的指令被后继实际 fetch/执行并产生状态/后代效果，同时共享旧指令/父体旧程序局部保持。故本轮得到**固定候选工程历史内有限功能组织继承阳性证据**（`U1H3_FIXED_HISTORY_PRODUCT_TO_EXECUTABLE_FUNCTIONAL_ORGANIZATION_VERIFIED_BOUNDED`）；但该历史含工程候选层与 gate 漂移，无自然谱系/最小 U1-R/反事实重跑/Stage9 证据，自然强 L4 与 Stage9/10 仍未通过，待 D 独立审计、A 最终裁决。
