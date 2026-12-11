# U1 轮次非碎片化闸门与阶梯台账 规格 v0.1（提案）

状态：DESIGN / PROPOSAL，UNADOPTED。零机器拍、零 fetch、零物理改动。待 A 决定是否并入 `AGENTS.md`「结束条件」与「从实际计算到数学与机器构造」。只做两件复用件，不建平台。

## 目的

把四环链条——真实计算产生数学 → 数学参与机器构造 → 测试保障工程继承 → 新机器产生新科学事实——从"文字纪律"变成"每轮机械可判"，防止 CSV/矩阵/检查点/测试在轮末临时补。

## 动机（本轮实测反例，非假想）

- §138/§140/§141 提交时 `runNNN/SHA256SUMS` 列 12 项，仓库却只存 10 个臂文件，`eligibility.json`、`start-delta.json` 漏，事后才发现补回。
- §146 `verify146.py` 内嵌 EXPECTED 哈希与随包 `run146/SHA256SUMS` 不一致（end/events/start/states 四项），即 verifier 未绑定实际产物。

两例都是"最后补充 / 测试没绑真产物"的碎片化，具体且可复现。

## ① 每轮自检闸 ROUND-GATE（机械、只读哈希，零 VM）

**输入**：某节 `protocolNNN.json`、`runNNN/SHA256SUMS`、`verifyNNN.py`、`evidenceNNN.json`、`runNNN/` 原始件与派生证据。

**检查项（全过才 PASS）**：
- G1 预注册在，且候选/runner 文件哈希 == 预注册记录；
- G2 `runNNN/SHA256SUMS` 能从 git 逐条复算通过——`.gz` 比存储字节；`attempts/start/end` 比解压后明文；小明文 json 直接比；
- G3 `verifyNNN.py` 的 EXPECTED 集合 == `runNNN/SHA256SUMS`（一致性核对，不重跑科学）；
- G4 派生证据（`*_end_execution.csv`、`*_end_memory.csv`、`bridge_manifestNNN.json` 等）在库且哈希被 `evidenceNNN.json` 绑定；
- G5 若存在节级 `runNNN_SHA256SUMS`，须与 `runNNN/SHA256SUMS` 逐字节一致。

**输出**：`ROUND-GATE PASS|FAIL` + 每项明细；退出码 0=PASS、非 0=FAIL。FAIL 即"本节不得标结项 / 不得推进阶梯"。

**复用**：一个脚本 `--section <dir>` 通吃所有节，放 `engineering/` 或复用已有包内自证入口；不逐轮重造。

**边界**：只判"证据链闭合"，不判科学有效性；PASS ≠ 科学验收（同 READY ≠ 验收）。零 step、零物理。

## ② 每线阶梯 + 停止台账 LADDER-LEDGER（索引，不替代 CURRENT）

每条科学线一张小台账，列：线、当前阶段、最近推进轮、开放命题、反证 / 有界阴性条件、停止路线、最近裁决。

**每轮义务**：
- 开工（HANDOFF/预注册）必须写明本轮回合属哪种——**推进某一阶梯一格** / **判某子命题有界阴性并退役** / **NO_NEW_INCREMENT 不启动**——并链接同题历史（AGENTS §58）；
- 结项更新台账，三态取一：advanced / bounded-negative / no-increment。

**机器可判部分（轻量 lint）**：新节必须引用台账既有条目；阶段不得静默回退；标记 no-increment 的题不得换个编号重跑。

**边界**：台账是索引与防重复闸，不替代 `CURRENT.md`（A 独写）与 `RESULT`。

## 两闸如何咬合四环

- 真实计算→数学：G1 + 预注册中"一个可执行的数学关系"；
- 数学→构造：候选/runner 哈希绑定该关系（G1/G3）；
- 测试保障继承：G2/G3/G4 把 verifier、manifest、派生证据、raw 绑死；
- 新机器出新事实：新节 raw 过 G2 即"远端可复算"，再由 ② 判是否真推进，防"同题换号"。

## 采纳建议（交 A 改 AGENTS 的两句）

- 「结束条件」补：结项前须过 ROUND-GATE（G1–G5）；未过不得标完成。
- 「从实际计算到数学与机器构造」补：每轮在 HANDOFF 声明阶梯属态（推进/有界阴性/无增量）并更新 LADDER-LEDGER；no-increment 不得换号重跑。

## 非目标

不新增机器拍 / 物理 / 预算；不替代 A 裁决或 D 审计；不建调度平台；不回溯改老节。

## 落地最小件（实施时才做，当前未授权）

- `engineering/round_gate.py`（或复用现有 selfcheck 入口）；
- 线目录下 `LADDER.md` / `ladder.json` 模板一份；
- `AGENTS.md` 两处各一句。
