# U1H3 固定完整原始历史产物→可执行功能组织与功能继承契约

- 任务：`U1H3_HISTORICAL_PRODUCT_TO_EXECUTABLE_FUNCTIONAL_ORGANIZATION_AND_INHERITANCE`
- 角色：B 形式/结构分析 + C/Codex 固定完整原始历史取证（`artifacts/U1H3_HISTORICAL_PRODUCT_TO_EXECUTABLE_FUNCTIONAL_ORGANIZATION_AND_INHERITANCE/`）
- 输入基线：`main` `2578831ecc051aa6f11602103baf7b61b1db3440`（A 开启 `d083cfee0d4d88cd45c27802d75bbbdbd2d0bcd7`/绑定 `2578831e...`；继承 U1H2 D 审计纠正与 U1H3 requirement）
- 证据对象：固定已提交的 §200 `run200` 完整原始单次工程历史六件原件（68488连续状态/136976 attempt-done行/34877 trace/14 births/0 alternate）及既有 `science_inheritance` 零机器派生结果；D09/I08 既有 resident_history/continuity 清单仅作固定工程/合成来源身份盘点。**零原生、无新合成、无历史重跑、无旧代数/执行器门禁、不调用 `u1r.step`**。

## 交付文件

- `u1h3_checker.py`（SHA256 `94bbc9d002979299c2ae5ad7fa2d7e6d48e96feb27ad5c7fecc3dd4156f2ae46`）：只读核验 run200 六件原始文件压缩/逻辑 SHA、68488连续状态、136976 attempts、34877 trace、14 births、全部14子体 ALLOC空内存与父体44格程序写入、child7/child9 完整同历史链；无机器/step/合成/旧代数。
- `test_u1h3_checker.py`（`U1H3_TESTS_PASS`）
- `u1h3_result.json`（SHA256 `8dcd10d5fa4ce7b9c5605b322de08a3daa3f547e0c53ce31cf5962bf87dcda0c`）
- 数学/结构主文：`mathematics/U1H3_HISTORICAL_PRODUCT_TO_EXECUTABLE_FUNCTIONAL_ORGANIZATION_AND_INHERITANCE.md`
- 科学报告：`science/Q-GAP13-5_UH2_CONTINUOUS/U1H3_HISTORICAL_PRODUCT_TO_EXECUTABLE_FUNCTIONAL_ORGANIZATION_AND_INHERITANCE_REPORT.md`

## 固定原件清单与完整性

1. 主选固定完整原件：`artifacts/U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition/run200/`（§200 固定原始开局候选工程单次历史；非自然谱系、非当前 U1-R/Stage 准入）。
   - 六件逻辑 SHA 与 `run200/SHA256SUMS`（文件 SHA `95c2e19c...`）逐项相等：`states.jsonl 7b2eb6c2...`、`events.json d90db4e7...`、`attempts.jsonl fcd418c3...`、`start.json 2217a3da...`、`end.json 611c3474...`、`status.json 81673897...`。
   - 完整性：68488条状态行 tick 0..68487连续；136976 attempt/done行（首`["attempt",0]`末`["done",68487]`）；34877 trace；14 BIRTH；`alternate_branch_events=[]`、`status.alternate=0`；start next_tick=0、end next_tick=68488。
2. 既有派生交叉引用：`artifacts/D09_I08_ORIGIN144/science_inheritance/`（`result.json` SHA `31592370...`、`births.csv` `71eb39b5...`、`firstfills.csv` `6049cdc9...`、`RESULT.md` `18c04f54...`）：`source_sha256` 与 run200 六原件逻辑 SHA 精确一致；`births=14/states=68488/trace_rows=34877/firstfills=1290/units_executed=0`。仅引用既有结果，不重跑旧扫描。
3. D09/I08 固定工程/合成原点原件清单（身份盘点，不作主阳性）：`resident_history/SHA256SUMS` SHA `f089ac40...`（其 RESULT 明示创始槽/首子体为人工夹具）、`continuity/SHA256SUMS` SHA `4329eed3...`。

## 核心结果（固定 run200 同历史，零原生）

1. **全部14个子体程序均由父体实际产物写入，不是预装**：14个 BIRTH 子体在各自 ALLOC tick 状态节点存在、`live=false`、92格全 None；出生前对程序带 `[48..91]` 的 provenance 写入均唯一 writer=parent、`selfwrite=0`、覆盖全部44格，末写值逐格等于出生 program；每子体与父体出生前 program 指令字差值 0..11不等。
2. **候选 U1H3-A（child7，最小指令改换+旧循环保持）**：
   - ALLOC tick22674 child7 全 None；BIRTH tick23055 parent6。出生前 parent6 写 child7 程序带最后值覆盖全部44格，child7 出生 program pc0=`[0,1,0,1]`（decode op1 READ arg1），而 parent6 tick23054 program pc0=`[1,2,0,1]`（decode op5 HALT arg1）；三处指令字差异为 pc0/8/9，**8/11 指令字与父体相同**。
   - 子体出生后首条 trace：tick23056 uid7 pc0 op1 arg1 ptr0 reg0（执行新 READ，而非父体 pc0 HALT）；后续继续执行共享 pc2/3/5/6/7 等旧指令；child7 postbirth trace=1152，tick24230 生成 child8；parent6 postbirth trace=445 并保持旧程序执行至 tick23853，tick23854 HALT/移除；期间 distributed gate 对 parent6 程序有7次变更（记录于结果，未作字节永久保持声称）。
   - 结论：子体程序带由父体真实写入产物构成，新 pc0 READ 被实际 fetch/执行并延续后代，同时共享旧循环指令继续执行且父体旧功能继续；满足同历史 C1–C4 型功能组织改变+局部旧功能保持。
3. **候选 U1H3-B（child9，全44格构造+计算所得新 cell→新指令+两后代）**：
   - ALLOC tick24992 child9 全 None；parent8 在 ticks25361–25591 共46次 provenance 程序写入（唯一 writer8、selfwrite0、覆盖44格、45次 changed entries），逐格末写等于 tick25793 birth program。
   - 出生前 state tick25792 parent8 program 与 child9 birth program 差16格/10指令字（共享仅pc1）；parent pc0=`[0,1,1,2]`（READ arg5），child pc0=`[0,2,1,0]`（raw op2/arg3，固定候选normalize下有效 self-write op2/arg1）。
   - 精确产物链：tick25580 parent8 pc7 op1 ptr90 reg2 → tick25581 pc8 WRITE child9 ptr90=2 → tick25582 pc9 WRITE child9 ptr49=2（provenance new2 oldNone，source_value2），而 parent8 自身同一 cell49 在 tick25582 为1（child9=2）；16次写入的 source_value 不同于 parent 同格值。tick25793 BIRTH child9 live=true；tick25794 首 trace uid9 pc0 op2 arg1 ptr0 reg0，state child9 mem0 2→0，`selfwrites_all` tick25794 band=content changed=1 old2 new0；child9 postbirth trace=3258，tick26182/32624 生 child10/child11；parent8 postbirth trace=802保持至tick27317、tick27318 HALT后移除；distributed gate 对 parent8 程序有多次后续变更（记录于结果，作为“局部功能保持而非字节永久”边界）。
   - 结论：同一固定完整历史中，父体计算产物（READ→WRITE）写入后继全部程序带，形成与父体当前不同的新指令字并由后继实际执行产生状态改变，后继持续并产生后代，父体旧程序局部保持；为固定候选工程历史内**有限强 L4 型/功能组织继承阳性证据**。

## 边界、形式与停止

- run200 是已有 §200 候选工程物理单次固定原始开局历史（含分层候选特性与 distributed gate；alternate branch 未触发），**不是自然谱系、不是当前 U1-R 最小物理、不是 Stage9/10/M9/H2/D04 能力证书**；无新原生/预算/READY/合成/反事实干预运行；没有做独立消融反事实，只给出记录内结构/唯一写入/状态/trace 因果链。
- 形式条件 N1–N6、充分条件、`M_{t+1}=C(M_t,N_t)`、5条可证伪预测见 result 与数学文；旧 U1H2 预装未变程序阴性保持，不把本固定候选工程史外推 U1-R 自然强 L4。
- 状态：`U1H3_FIXED_HISTORY_PRODUCT_TO_EXECUTABLE_FUNCTIONAL_ORGANIZATION_VERIFIED_BOUNDED`；自然/最小 U1-R 强 L4 未证，Stage9/10未通过；D 独立审计、A 最终裁决。若 D 判定 run200 候选工程史证据不满足 A 的“同固定物理/同合法历史”强 L4 验收，则保留有限功能组织继承事实但降为 `BOUNDED_ENGINEERING_FIXED_HISTORY`，不升级自然机制/Stage。
