# U1H1 报告：U1-R 真实历史有效机制形成、后继生产使用与积累丧失物理转换取证

- 任务：`U1H1_HISTORICAL_EFFECTIVE_MECHANISM_ORIGIN_AND_ACCUMULATION_LOSS_FORENSICS`
- 角色：C 原始证据分析（B 形式取证文档同轮；Codex 工件）
- 输入提交：`main` `bcb81ad8dd729140cd5871c5fddc21d4b91f5188`（U1H1 开启 `820cd76697bc88d049416ab2eb9d49c3f88f6f79`）
- 交付目录：`artifacts/U1H1_HISTORICAL_EFFECTIVE_MECHANISM_ORIGIN_AND_ACCUMULATION_LOSS/`
  - `u1h1_forensics_checker.py` SHA256 `c1544a881adbacd7f0060311f201aa9b0ff5359d889238f22a02d5c73e7189fb`
  - `test_u1h1_forensics.py` SHA256 `76588d393bd4d0564857f3f725f35a280982ca29bf90a8d2db0b8d58666c623f`
  - `u1h1_result.json` SHA256 `6bf1721bf49a58c8e1caaa15d9fd21b546cd8549afccfd397eba8f37b341f6ab`
  - `U1H1_CONTRACT.md`
- 数学/取证主文：`mathematics/U1H1_HISTORICAL_EFFECTIVE_MECHANISM_EVENT_CHAIN_AND_LOSS_TRANSITION.md`
- 状态：`U1H1_HISTORICAL_MECHANISM_AND_LOSS_TRANSITIONS_VERIFIED`（零原生历史取证；非自然谱系、非机器实现/Stage验收）。

## 1. 执行边界与证据门禁

执行：
1. `python3 -I artifacts/U1H1_.../test_u1h1_forensics.py` → `U1H1_TESTS_PASS`；
2. `python3 -I .../u1h1_forensics_checker.py` 生成 `u1h1_result.json`；
3. `tools/check_repository.py` 全 PASS，`tools/test_root_contracts.py` 5 tests OK。

`natural_run=false`、`ready_to_run=false`、`native_step_calls=0`；仅静态读取固定 G0/G1 原始归档/结果，不调用 `u1r.step`、不重跑/不合成夹具/不重复旧代数，未改冻结/旧证据；未触碰 `uh2_i08_v8_target_fixture_g8zr8pk8/`。

8 项 U1-R G0/G1 原件 SHA-256 全通过；G0/G1 归档各320条/320 unique keys；G0逻辑SHA `f176b136...` 与G0 result ledger_raw一致，G1逻辑SHA `519b0ad2...` 与G1 result ledger_raw一致。明确这些是固定原始存储段/前像上的 U1-R 工程历史，**非自然谱系**。

## 2. 实例A：材料规则形成→后继SET0→HALT失活/无再入

固定段 `000000075617-000000075888`，unified，source_boundary75633，idx296–298/ticks4449–4451（G0与G1均有）：
- tick4449：pre_rel row0材料offsets0..3 `[0,0,0,1]`；accepted WRITE actor0 address36 word `[0,2,1,2]` 写 `[0,9]=1`，after word变为 `[1,0,0,1]`（ALLOC族→SET0规则word）。
- tick4450：pre_rel word `[1,0,0,1]`；accepted SET0 actor0 address0（及44）写 `[0,2]=17`（P0=17）；同拍 accepted HALT actor0 address36 读 `[0,1]=2` 写 `[0,1]=3`，row0 S2→3；after S=[3,3,1]。
- G1固定result反事实witness（tick4450 unified field `[0,9]` actual1/reverted0）：`effect_lost=[[0,2],17],[[0,4],1]`、`effect_gained=[]`，证明材料规则形成对后继生产P0=17的真实因果贡献。
- tick4451：pre_rel word被INPUT变异为 `[1,1,0,1]`；idx298–303 accepted全0（derive要求S2 live，而row0/row1 S3）；P0=17从未被后续accepted relation读取；窗口末S[3,3,1]无LIVE；规则state未被保留/转移/再入。
- **丧失点**：tick4450同拍HALT使唯一执行主体S2→3，后续关系资格阻断；同时输出17无消费者/无后继载体。有效加工机制只执行一拍即失去积累能力；G0/G1共见说明非G1 H激活伪影。

## 3. 实例B：R0=2供给贡献→firstfill=2→下拍覆写无消费者

G1段 `000000005985-000000006256` compat source_boundary6001 idx241–243/ticks354–356：
- tick354：pre_rel R0=0；accepted READ@48/READ@72/LOAD@84共同写 `[0,4]=2`（after R0=2）。
- tick355：pre_rel R0=2；accepted WRITE@56写 `[1,9]=2`，firstfill `[1,0,2]`，after row1 off0=2；G1 witness tick355 compat field[0,4] actual2/reverted0：`effect_lost=[[1,9],2]`、`firstfill_lost=[[1,1,0,2]]`、`firstfill_gained=[[1,1,0,0]]`。
- tick356：pre_rel row1 off0=2；accepted WRITE@56写 `[1,9]=1`，relation_changes `[[1,9],2,1]`，firstfill空，after off0=1；之后无非目标消费者读取旧值2；row1窗口末仍pending S1，无seal/live消费；R0亦被后续写1替换。
- **丧失点**：下一拍accepted覆写改变唯一产物通道且无消费者/保持路径；贡献仅存续一拍。

## 4. 由真实历史导出的结构约束与可证伪预测

- **C1 活载体/后继/再入**：形成规则执行后必须保留合法可读活载体或有合法后继承接；A的HALT+无再入导致一次性执行。预测：若新候选在同类似tick4450后杀载体且不转移，后续无对应生产/输出不被消费。
- **C2 产物消费/可读持久**：产物须在下一合法覆写前被真实消费者读取或合法保存/版本化；B的firstfill2覆写1且无读者。预测：若未消费即覆写，观测无法区分2/1，历史贡献丢失。
- **C3 规则身份非瞬态材料巧合**：材料word `[0,0,0,1]→[1,0,0,1]` 改变规则种类；INPUT随后变异word；需合法持久/重编码/再入路径，否则规则仅为瞬态材料巧合。
- **C4 不预设扩格/全身份/一般不可能**：约束仅涉及相关载体的合法生存、读取、消费与再入，不推出92格必须扩容、不要求永久保存所有历史/完整身份；固定G0/G1阴性不是所有构造不可能。
- 与D-T1-01对照：真实历史损失是生命周期/资格（HALT导致S≠2）和覆写无消费者，而非抽象矩形带首末选择；T1核/路径/容量必要约束适用，但真实物理转换需由历史指定。4条可证伪预测写入 `u1h1_result.json`，供未来候选及其后续独立机器/原生授权验证。

## 5. 边界

- 仅固定 G0/G1 工程历史原始记录与内置反事实witness的静态取证，无新原生运行/预算/READY/M9/H2/Stage9/10/D04；无机器实现/自然谱系声明；未改冻结基座/旧证据。
- D 独立审计、A 最终裁决；若未来提出新候选，须证明其在实际合法物理中满足C1–C4并在类似历史链上保持贡献；若不能，应按新证据判定而非再用抽象/合成替代。
