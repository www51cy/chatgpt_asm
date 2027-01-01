# U1H1 真实历史有效机制形成、后继参与与积累丧失取证契约

- 任务：`U1H1_HISTORICAL_EFFECTIVE_MECHANISM_ORIGIN_AND_ACCUMULATION_LOSS_FORENSICS`
- 角色：B 正式取证 + C/Codex 原始证据分析（`artifacts/U1H1_HISTORICAL_EFFECTIVE_MECHANISM_ORIGIN_AND_ACCUMULATION_LOSS/`）
- 输入基线：`main` `bcb81ad8dd729140cd5871c5fddc21d4b91f5188`（U1H1 开启 `820cd76697bc88d049416ab2eb9d49c3f88f6f79`）
- 证据对象：固定 U1-R G0/G1 原始工程历史归档（`world.jsonl.gz` 320条/结果/SHA/RESULT），来源于真实原始存储段/前像；**非自然谱系、非新合成夹具**；零原生重放/内部不调用 `u1r.step`。

## 交付文件

- `u1h1_forensics_checker.py`（SHA256 `c1544a881adbacd7f0060311f201aa9b0ff5359d889238f22a02d5c73e7189fb`）：静态读取 G0/G1 原始压缩账本与结果，核 SHA/320唯一记录、逐事件验证两条真实历史链和能量化物理转换；无机器 step/无合成/无旧代数。
- `test_u1h1_forensics.py`（`U1H1_TESTS_PASS`）
- `u1h1_result.json`（SHA256 `6bf1721bf49a58c8e1caaa15d9fd21b546cd8549afccfd397eba8f37b341f6ab`）
- 数学/取证主文：`mathematics/U1H1_HISTORICAL_EFFECTIVE_MECHANISM_EVENT_CHAIN_AND_LOSS_TRANSITION.md`
- 任务报告：`science/Q-GAP13-5_UH2_CONTINUOUS/U1H1_HISTORICAL_EFFECTIVE_MECHANISM_AND_ACCUMULATION_LOSS_REPORT.md`

## 核心取证结果

1. **Instance A（材料规则形成→后继SET0生产→同拍HALT/失活致积累丧失）**：
   - 固定 G0/G1 unified 段 `000000075617-000000075888`（source_boundary75633, idx296–298, ticks4449–4451）。
   - tick4449 pre_rel row0 材料偏移0..3 `[0,0,0,1]`；accepted WRITE actor0 address36 word `[0,2,1,2]` 写 `[0,9]=1`，规则word变为 `[1,0,0,1]`。
   - tick4450 pre_rel word `[1,0,0,1]`；accepted SET0 actor0 address0（及44）写 `[0,2]=17`；同拍 accepted HALT actor0 address36 读`[0,1]=2`写`[0,1]=3`，row0 S2→3；G1固定result witness tick4450 unified field[0,9] actual1/reverted0 `effect_lost=[[0,2],17],[[0,4],1]` 证明该材料规则形成对后继生产的真实因果贡献。
   - tick4451 pre_rel word已被input变异 `[1,1,0,1]`，accepted为空；idx298–303 accepted全空；窗口末S[3,3,1]无LIVE；P0=17之后从未被读取/消费。积累在tick4450 HALT导致S2→3及后续关系derive要求S2的资格阻断中丧失，无存活载体/re-entry/消费者；G0/G1均观察同一事件链。
2. **Instance B（供给值R0=2→firstfill=2→下一拍被覆写无消费者）**：
   - G1 compat 段 `000000005985-000000006256`（source_boundary6001, idx240–247, ticks353–360）。
   - tick354 accepted READ@48/READ@72/LOAD@84 写R0 `[0,4]=2`（pre0→after2）。
   - tick355 pre_rel R0=2；accepted WRITE@56 写 `[1,9]=2`（firstfill `[1,0,2]`，after row1 off0=2）；G1 witness tick355 field[0,4] actual2/reverted0 `effect_lost=[[1,9],2]`、`firstfill_lost=[[1,1,0,2]]`、`firstfill_gained=[[1,1,0,0]]` 证明供给值因果贡献到后继产物。
   - tick356 pre_rel row1 off0=2；accepted WRITE@56 写 `[1,9]=1`（relation_changes `[[1,9],2,1]`）；旧值2之后无任何非目标消费者读取，row1在窗口末保持pending S1；供给值R0同时被1替换。积累在下一拍覆写且无读者/保持路径中丧失。
3. **由真实历史导出的约束与可证伪预测**：
   - C1 活载体/ref-entry：新形成规则执行后须有合法存活载体或后继路径；Instance A预测：若HALT杀载体且无后继，规则只能一次性执行且输出不被消费。
   - C2 产物消费/可读持久：新材料/寄存器产物须在被覆写前被活消费者读取或存入合法可读状态；Instance B预测：下一覆写将杀死贡献。
   - C3 规则身份载体耦合：word变化导致关系种类ALLOC→SET0；input随后变异word，规则若无持续可读保存则不是机制状态而是瞬态材料巧合。
   - D-T1-01比较：真实损失是生命周期/资格阻断+无消费者/覆写，不是抽象矩形带首末选择；支持核/路径/容量必要约束但未将其当充分构造。
   - 4条可证伪预测见result；无92格扩张结论、无全历史身份要求、无机器实现/原生/Stage声称。
4. **边界**：固定工程归档非自然谱系；无新原生、无合成夹具、无旧代数/归档扫描重复（仅静态取证读取固定G0/G1原始账本/结果）、无冻结改动；待D独立审计/A裁决。
