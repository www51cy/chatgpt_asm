# U1H3 固定完整原始历史：产物→后继可执行功能组织与功能继承取证报告（零原生）

- 任务：`U1H3_HISTORICAL_PRODUCT_TO_EXECUTABLE_FUNCTIONAL_ORGANIZATION_AND_INHERITANCE`
- 角色：B 形式/结构分析 + C/Codex 固定历史原件分析
- 输入基线：`main` `2578831ecc051aa6f11602103baf7b61b1db3440`（A 开启 `d083cfee0d4d88cd45c27802d75bbbdbd2d0bcd7`/绑定 `2578831e...`）
- 产物目录：`artifacts/U1H3_HISTORICAL_PRODUCT_TO_EXECUTABLE_FUNCTIONAL_ORGANIZATION_AND_INHERITANCE/`
  - `u1h3_checker.py` SHA256 `94bbc9d002979299c2ae5ad7fa2d7e6d48e96feb27ad5c7fecc3dd4156f2ae46`
  - `test_u1h3_checker.py` SHA256 `c04d08562b46d7a6b9904a4f4a989fde6d571101b204f4aa6abedf64a4e3430d`
  - `u1h3_result.json` SHA256 `8dcd10d5fa4ce7b9c5605b322de08a3daa3f547e0c53ce31cf5962bf87dcda0c`
- 状态：`U1H3_FIXED_HISTORY_PRODUCT_TO_EXECUTABLE_FUNCTIONAL_ORGANIZATION_VERIFIED_BOUNDED`
- 零原生：`native_step_calls=0`、`natural_run=false`、`ready_to_run=false`、无新合成夹具、无历史重跑/旧代数/执行器门禁、不修改冻结/旧证据/U1H1/U1H2/A文件；未跟踪 `uh2_i08_v8_target_fixture_g8zr8pk8/` 未触碰。

## 1. 固定完整原始历史清单与完整性

主选：`artifacts/U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition/run200/`（§200 固定原始开局候选工程单次历史；工程候选法律，含分层候选特性与 distributed gate；**非自然谱系、非当前 U1-R、非 Stage9/10 准入**）。
- `run200/SHA256SUMS` 文件 SHA `95c2e19c063eebeb310658ba464c96dd1caa5012b8275de929d2b276ce7fb62c`；六件逻辑 SHA 与 checker 逐项匹配：`states.jsonl 7b2eb6c2…f0e841`、`events.json d90db4e7…bf168`、`attempts.jsonl fcd418c3…90002`、`start.json 2217a3da…fc80`、`end.json 611c3474…50ff`、`status.json 81673897…520`；压缩文件 SHA 亦已 pin（见 result）。
- 完整性：states 68488行 tick0..68487连续；attempts 136976行（首`["attempt",0]`末`["done",68487]`）；trace 34877条；BIRTH 14；`alternate_branch_events=[]`、`status.alternate=0`；start `next_tick=0`、end `next_tick=68488`。
- 既有派生交叉引用：`artifacts/D09_I08_ORIGIN144/science_inheritance/`（`result.json` SHA `31592370…`、`births.csv` `71eb39b5…`、`firstfills.csv` `6049cdc9…`、`RESULT.md` `18c04f54…`）确认 `source_sha256` 与 run200 六件逻辑 SHA 一致，`births=14/states=68488/trace_rows=34877/firstfills=1290/units_executed=0`；只引用不重跑。
- 既有 D09/I08 工程/合成原点原件清单：`resident_history/SHA256SUMS` `f089ac40…`（RESULT 明示创始槽/首子体为人工夹具）、`continuity/SHA256SUMS` `4329eed3…`，仅作身份盘点，不作为本轮主阳性或自然证据。

## 2. 全14子体程序均由父体实际产物写入

Checker 对每个 BIRTH 子体核验：
- 各 child 对应 ALLOC tick 状态存在、`live=false`、92格全 `None`；
- 出生前程序带 `mem[48..91]` 的 provenance 写入全部由唯一父体 writer、`selfwrite=0` 产生，覆盖全部44格；每格末写 `new` 与 BIRTH 事件 program 逐格相等；
- 14个出生 program 与父体出生前 program 的指令字/格差异不同（diff_word_count 0..11：child1:4、child2:0、child3:4、child4:2、child5:2、child6:0、child7:3、child8:3、child9:10、child10:10、child11:11、child12:11、child13:10、child14:10；diff_cell_count对应见 result）。即子体程序不是预装，也不是单纯全局复制；多数在出生时已不同于父体当前程序。

## 3. 候选 U1H3-A：child7 最小指令改换 + 共享旧循环/父体延续

- 时间线：ALLOC child7 tick22674（parent6，92格全None）→ parent6 程序带写入 ticks22724..22836（最终 child7 pc0 cells48..51=`[0,1,0,1]`；共46条程序写入、44唯一格、唯一writer6）→ BIRTH tick23055 parent6→child7。
- 指令对比：parent6 tick23054 program pc0=`[1,2,0,1]`（raw decode op5 HALT, arg1），child7 birth pc0=`[0,1,0,1]`（raw decode op1 READ, arg1）；共3个指令字不同（pc0/8/9），**8/11 指令字与父体完全相同**。
- 出生后行为：tick23056 首条 child7 trace `uid7 pc0 op1 arg1 ptr0 reg0`（执行新 READ 而非父体当前 pc0 HALT）；tick23057 pc2、tick23058 pc3、随后进入共享 pc5/6/7 循环；child7 出生后 trace=1152、tick24230 BIRTH child8（parent7）；实际执行的 shared pc 集合≥3。
- 旧功能保持：parent6 出生后 accepted trace=445，继续执行其旧程序至 tick23853，tick23854 HALT/移除；同一历史 distributed gate 之后改写 parent6 程序格7次（记录于 result），因此本报告只主张“共享旧指令实际执行+父体出生后继续旧功能”，不主张父体字节永久不变。
- 判定：ALLOC空→父体产物写入全部44格→形成 pc0 READ→出生后实际执行并延续后代+旧循环/父体继续执行，满足 N1–N6 的有限 FOC/OFR 证据。

## 4. 候选 U1H3-B：child9 全44格构造 + 计算所得非拷贝 cell + 自写新行为 + 两后代

- ALLOC child9 tick24992（parent8，92格全None）→ parent8 在 ticks25361..25591 共46次程序带 provenance 写入（唯一writer8、selfwrite0、覆盖44格，45次 changed entries；末写逐格等于 BIRTH tick25793 program）。
- 与父体出生前程序比较：state tick25792 parent8 program 与 child9 birth program 差16格/10个指令字（仅 pc1共享）；parent8 pc0=`[0,1,1,2]`（raw op1 READ arg5），child9 pc0=`[0,2,1,0]`（raw op2/arg3；固定run200候选normalize下有效 `op2 arg1` 自写）。
- 精确产物链：
  - tick25580 parent8 trace pc7 `op1 READ ptr90 reg2`；tick25581 pc8 `op2 arg0` 写 child9 cell90=2（provenance recipient9 ptr90 new2 oldNone）；tick25582 pc9 `op2 arg0` 写 child9 cell49=2（provenance recipient9 ptr49 new2 oldNone, source_value2）；
  - 同 tick25582 state：parent8 自身 cell49=1，而 child9 cell49=2；child9 pc0 cells48..51 在25582为 `[0,2,2,0]`，随后 cell50 在25591最终写为1，出生 program pc0=`[0,2,1,0]`。共有16次 child9 程序写入的 `source_value` 不同于 parent8 同格值，说明部分程序字来自父体运行计算/读取产物而非同格复制。
- 出生与消费：tick25793 child9 `live=true`（born25793）；tick25794 首条 trace `uid9 pc0 op2 arg1 ptr0 reg0`，随后 state tick25794 child9 `mem[0]` 由tick25793的2变为0；`selfwrites_all` tick25794为 `band=content, pc0, ptr0, old2, new0, changed1, writer9`。child9 出生后 trace=3258，tick26182生child10、tick32624生child11。
- 旧功能保持边界：parent8 出生后 accepted trace=802 持续至 tick27317，tick27318 HALT/移除；distributed gate 出生后改写 parent8 程序格多次（结果记录）；故旧功能保持为局部执行保持而非字节身份。child9 后续亦有程序自写/后代，显示动态演化而非一次静态产物。
- 判定：同一固定候选工程历史中，前次实际产物写入后继全部程序带并形成不同于父体当前字的可执行 pc0；后继实际 fetch/执行、产生可核验新状态变化并繁衍后代，同时父体旧程序局部延续；满足 N1–N6 的更强固定域 FOC/OFR 阳性证据。

## 5. 与 U1H2 阴性的关系及形式条件（摘要）

- U1H2 G0/G1 C候选：child 44格程序在 G0/G1全部pre/after相同、G0更早SEAL运行；历史只改变启用时点，不满足 N1/N2（预装未变程序）。本轮 run200 则明确：ALLOC时全None、44格全部由父体 WRITE 写入、出生 program 与父体不同、执行新/changed指令并产生状态/后代，故二者严格区分。
- U1H2 A：改变规则材料但同拍HALT失活；run200 child7/9 则有 shared旧指令执行/父体继续执行与新后代，保留 N5。
- 形式 N1–N6、充分条件、`M_{t+1}=C(M_t,N_t)` 中 `R_t/Q_t/F_t` 动态保持、失败对照与5条可证伪预测见数学文 `mathematics/U1H3_HISTORICAL_PRODUCT_TO_EXECUTABLE_FUNCTIONAL_ORGANIZATION_AND_INHERITANCE.md` 与 result。
- 关键边界：run200 是 **既有固定候选工程历史**（含分层候选特性、distributed gate、alternate branch事件0），不是自然谱系/最小 U1-R；没有独立反事实消融重跑；不能据此宣布自然强L4/Stage9/10/M9/H2/D04通过。若 D 审计认为工程候选层不足以作为“同固定物理强L4”验收，本结果至少保留 `BOUNDED_ENGINEERING_FIXED_HISTORY` 功能组织继承事实，不升级自然机制。

## 6. 可证伪预测与下一步

1. 声称产物构建后继程序者，子体 ALLOC必须全None且程序带44格均由sole-parent accepted writes覆盖；预装未变程序（U1H2 C）应被判阴性。
2. 改变后的指令必须在出生后trace中实际fetch/执行并产生可核验状态/控制效果；无执行/无效果则只是静态材料差。
3. 旧功能保持需有共享未改指令执行、父体出生后继续旧程序或后代旧结构执行证据；不能以字节永久不变为必要条件（run200 gate会改写父体程序）。
4. run200 child7/9 的 birth program 与 PC 行为可由 provenance/state/trace 精确复算；任何相反声明需给出SHA/事件反证。
5. 自然/最小 U1-R 强L4与Stage9仍未证；未来需另行固定自然原始历史或经用户明确授权的新实验，本轮不执行。

## 7. 验证

- `python3 -I artifacts/U1H3.../u1h3_checker.py` → 与 `u1h3_result.json` 一致；`U1H3_TESTS_PASS`。
- `python3 tools/check_repository.py`、`PYTHONPATH=tools python3 tools/test_root_contracts.py` 执行记录见最终提交说明；无冻结/旧证据/A文件被修改。
- 待 D 独立审计、A 最终裁决。
