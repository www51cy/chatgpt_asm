# M4-C 候选合同：联合提交所有权 + 无人工干预多机制共存 + 运行时功能重组原型

- 日期：2026-12-31
- 角色：Codex/C 候选实现、接口、测试；B 数学见 [M4_JOINT_COMMIT_OWNERSHIP_AND_RUNTIME_RECOMBINATION.md](../../mathematics/M4_JOINT_COMMIT_OWNERSHIP_AND_RUNTIME_RECOMBINATION.md)；科学结果见 [M4_JOINT_PRODUCTION_COMPOSITION_REPORT.md](../../science/Q-GAP13-5_UH2_CONTINUOUS/M4_JOINT_PRODUCTION_COMPOSITION_REPORT.md)
- 输入提交：`cc453fd2d675de3df8cf0f6a8f7e7e5f8a7061db`（A M3 裁决/M4 开启与授权绑定）；不修改冻结 `bases/U1-R`、旧原始证据、`CURRENT.md`、`HANDOFF.md` 或 manifest
- 状态：M4 第一版零新自然运行工程候选；待独立 D 审计/A 裁决；不授权自然运行/READY/Stage 9/10

## 1. 身份、文件与继承

- 候选 ID：`M4-JPC-v1`；法则 `M4-JOINT-OWNED-COMMIT-RUNTIME-RECOMBINATION-v1`
- 实现 `artifacts/M4_JOINT_PRODUCTION_COMPOSITION/m4_candidate.py` SHA256 `06cfcbd33fa54ebd7012b0973ae8b811f62d4bb245e91f3a19be0b5ca6c7117b`
- 评估 `evaluate_m4_candidate.py` SHA256 `fd06cf7f2cdb2b88d41e5d66e3a613194478ce551e98fd4da020bed358e26d6b`
- 测试 `test_m4_candidate.py` SHA256 `902a0bb55dbee033735c53a68a4b6a6a8c346c8c3cb48debef7b15f8bc8a38a3`（`python3 -I` 输出 `M4_TESTS_PASS`）
- 结果 `m4_capability_result.json` SHA256 `1e49cf050cc607b8a465de064bc8829bb3d2bed2990683d8153c2427fd880ce5`
- 入口：`M4World.step(record=True)`；`M4World` 只有完整 `u1r.state.HistoryWorld` 字段，无兼容关闭开关；每个 active step 先调用未修改冻结 `u1r.step`（record=True）或 `u1r.advance_state`（record=False），如实报告继承冻结调用，不声称 native=0。
- 结构固定写入 `STRUCTURE`/checkpoint：角色 bases `(0,8,16)`，每单位8格 P(b..b+3)/F(b+4..b+7)；候选产品通道 `A=(60,61,62)`、`B=(64,65,66)`、`C=(68,69,70)`；旧公共运行时材料格 `(80,81,82)` 只读不写；所有地址均在冻结92材料格内，无新增状态容量/侧表。<br>候选 checkpoint envelope 绑定 candidate_id/law/完整结构（含成本）/候选源码 SHA256/冻结 U1-R 7源码+sha48/microprogram启动 pins/inner `U1-R-G1/v1`；任何字段/hash 篡改拒绝；pin 为可信启动身份非运行时度量。

## 2. 联合提交与旧实际写保持（核心对账）

- 冻结旧 transition 在完整 `HistoryWorld` 上产生旧后继与旧观察账本（旧输入/AGE/GATE/关系/资源/历史/接受写入/首填不变）。
- 定义 **protected old material cells**：`state0` 与冻结旧后继 row1材料值不同的全部材料格；仅由完整状态差确定，record True/False 完全相同，不依赖候选侧表。
- 候选层对任何 protected 格 **不清除、不写、不覆盖**；若候选通道或单位块包含 protected 格，候选层按所有权阻断该单位/通道并记录 `M4_OWNERSHIP_BLOCK`/冲突，旧值必须端到端保持；最终提交前断言全部 protected 值等于冻结旧后继值。
- **统一提交观察**（record=True 第三返回字典）：
  - `legacy_observation`：冻结旧观察原对象（其中 `after` 明确为中间冻结阶段 digest）；
  - `m4_events`：候选阶段事件；
  - `commit`：`legacy_intermediate_after_digest`、`final_digest`、`old_protected_material_cells`（旧值/最终值）、`old_accepted_write_fields_final` 与 `old_accepted_write_fields_end_to_end_preserved`、`old_firstfill_final`/`old_firstfill_end_to_end_preserved`、`unified_final_material_delta`（每变化格初始/冻结阶段/最终/owner：`old_protected` 或 `candidate`）、`candidate_writes`、`conflicts`、`runtime_ctx`、`cost_items`/`cost_total`/`credit_after`。
- 旧账本中间 digest 不再冒充最终态；`commit.final_digest` 绑定最终状态，旧 accepted 写/首填逐项对账到最终值。候选最终行写回后下一冻结 step 的 observation delta 实际包含候选最终改动格（见评估 `next_frozen_history_delta`），候选提交进入后续旧历史差分，不是隐藏侧路。
- record=False 不产生事件/观察，但状态、材料、H、credit 与 record=True 完全一致（同 protected 定义、同成本/credit 扣减）。

## 3. 单位资格、运行时上下文与固定阶段

- **逐单位资格强制**：完整 P/F、`p0∈{0,1}`、`f0=1`、`F[2]=sig2(map(P))`、`F[3]=sig3(map(P))`，其中 `map(P)=((p1+1)%3,(p2+2)%3,(p3+1)%3)`。不满足签名的完整单位在生产与反馈阶段均被拒绝（记录 `M4_INVALID_SIGNATURE_REJECT`），不生产、不获反馈；修复 M3 仅存在性触发不一致。
- **运行时上下文**（每拍由实际冻结输入/旧提交材料派生，无隐藏表）：
  `ctx = (input_token % 3 + sum(v for v in legacy_committed_cells[80:83] if v∈{0,1,2})) % 3`；`ctx_info` 记录 token mod3、旧公共值、有效和。旧公共格被旧机器写入时其提交值直接改变 ctx。
- **处理函数**：`proc(M,ctx)=((M0+ctx+1)%3,(M1+2ctx+2)%3,(M2+ctx)%3)`，对所有 ctx 非恒等且随 ctx 变化。
- 阶段（仅在触发状态，即 row1 S=1 且 bases 0/8/16 有完整签名单位）：
  0. 所有权扫描；若某产品通道含 protected 旧格则整通道阻断不写；否则清空该通道为 HOLE（成本项 clear）。
  1. **并发生产**：所有完整已识别 ready 单位（p0=1,f0=1）在各自独立通道同时生产 `proc(map(P),ctx)`，消费 p0:1→0；不同单位不共享同一通道，故无生产冲突拒绝；通道被旧所有权阻断则不生产不改 token；无效签名拒绝。
  2. **形成/组合**：读取实际已提交产品通道材料（允许反事实覆盖证据）：base8 全 HOLE 且产品A为合法三态时形成 B，`mapB=propagate(actual_A,ctx)`；base16 全 HOLE 且产品A、B均合法三态时形成 C，`mapC=combine(actual_A,actual_B,ctx)`（真正依赖两个独立机制输出+ctx）；F 为动态签名；形成成本4；写入受 protected 目标块所有权保护。
  3. **反馈**：对完整已识别 p0=0,f0=1 单位，以其本周处理函数预期 `proc(map(P),ctx)` 比较**实际该通道公共材料**；相等则恢复 p0:0→1 并推进 F ack f1=(f1+1)%3；不等只记录 mismatch 不写；成本2/被评估单位。
  4. **提交**：检查 protected 未变，构造冻结合法后继（`st.legal`），保留冻结旧 `legacy_after.history`；按成本表从冻结后继 credit 扣减，拒绝对称；成本项覆盖 scan/ownership_check/clear/producer/formation/feedback/conflict/commit。
- **无人工关源**：普通 `step()` 中源 A 与形成 B（及组合 C）按各自通道同时生产、反馈恢复，无需研究者清零 token/抑制源/覆盖输出/切模式。`counterfactual_step` 只用于独立因果证据（产品通道覆盖、阶段阻断），非普通生产语义。

## 4. 成本、合法性与观察者

- 成本常数：`scan=1/role`、`ownership_check=1/role`、`clear=1/channel`、`producer=4/单位`、`formation=4/单位`、`feedback=2/单位评估`、`conflict=1/处`、`commit=2/拍`；每触发拍基础项 scan3+ownership3+clear(未阻断通道)+commit2。实测成本 step1=21、step2=27、step3=29；credit 差额等于总成本，旧成本不被重算/覆盖。默认 archive 最小 legacy 后继 credit=14610 远大于单拍成本，默认拒绝不可达；用 `_charge_credit` 边界和临时合成高成本对 record True/False 对称测试。
- 观察者：record True/False inner digest/材料/H/credit/checkpoint 完全相等；record=False events=[]、observation=None；无副作用。
- 单键 `with_material_cell(offset,value)` 只改一个材料格并保持 H/credit；用于反馈阻断后恢复 token。

## 5. 评估门与明确边界

- 18/18 门通过 `M4_JOINT_COMPOSITION_PASS`：320 archive active 精确；普通三拍 A/B→A/B/C 生产反馈无冲突；27 实际源 step2 A+B 生产/反馈、C组合、step3 A+B+C 生产/反馈全部27/27无冲突；D 9 旧真实 WRITE/首填最终9/9保持且候选同拍也提交；旧写值改变候选输出3种；候选通道冲突旧值保持候选被阻断；token/旧材料变化使 A输出/B映射3种；公共覆盖改变组合/反馈/形成；无效签名B不执行；反馈阻断单键恢复；形成阻断；观察/检查点/成本/下一冻结delta。
- **边界/未闭合**：
  - 旧保护由初始-冻结后继材料差确定；若旧关系 accepted 写回与初始相同的同值写，该格不在 protected（D 9控制均为 HOLE→三态变化，覆盖9/9）；不宣称全类型同值写保护闭合。
  - 每拍冻结旧层先提交、候选层只在不相交未保护材料格追加提交；最终状态/旧写保持/统一观察已对账，但不是单次重写冻结关系组合器的形式化同事务证明；旧 `legacy_observation.after` 仍是中间冻结 digest，明确标为 intermediate。
  - 固定三单位 bases/三通道/固定函数 `proc/propagate/combine` 是候选律手设算子，非学习获得/用户任意新算法；新功能是运行时输入/材料条件化映射与两机制组合，仍有限固定域，不声称内生元律/开放进化。
  - 27映射上签名词仍仅9种（P词唯一编码映射）；签名+完整P共同资格，非签名单独身份。
  - 无自然运行/READY/D04全物理成本/Stage9/10；无新自然证据，不改冻结基座/旧证据。
