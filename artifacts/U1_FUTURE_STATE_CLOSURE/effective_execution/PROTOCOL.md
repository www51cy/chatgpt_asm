# E6-U1-SEMANTICS — Codex 有效执行语义与证据检查器（预注册）

工程角色 Codex（§53）。零改冻结物理；不做科学裁决；不动 CURRENT/HANDOFF；
不改 B/C/D 报告与原始证据；不合并 PR。**本文件在真实机器步骤与取指之前提交，
提交回读后，`--run` 才允许推进任何 tick / 调用任何 `_fetch_code`。**

## 0. 任务

继承 C 的 `science/U1_EFFECTIVE_EXECUTION_CONTRACT.json`（READY，无新数学义务），
实现**独立只读**有效执行语义接口 + 可复用证据检查器 + 机读失败诊断 + 回归测试，
按 contract `acceptance` 逐条取数。复用既有 interface（`state_runtime`、`checkpoint`、
`transitions`、`streaming`、`phase_observer`、§51 封存工程）与冻结引擎。

## 1. 冻结物理身份（零拍核验，`--run` 首步断言）

- 镜像：`G14J_mirror.sha256` = **119/119** 条，`absent=[]`，`mismatch=[]`。
- 实际 MRO（15 类）逐类字符串等于 `EXPECTED_MRO`（BootstrapPool → … → object）。
- `step_fn` = `asm_core._bootstrap.state.candidate_step`。
- tape：`乙丙丁甲` 历史环，`sha256_utf8` = `a4ee9d15…`。
- `profile_record().configuration_matches_defaults == True`（`_MECHANISMS` 冻结默认）。
- 有效 gate 解析：`_gate_node` 沿 MRO 落到 `DistributedGatePool`（
  `sha256(bytes(mem[:48]))`，`trigger=u64(d[0:8])%27==0`），与语义接口一致；
  `arms.default3` 标签不是触发函数，B103 直写门不在本 MRO 链上。

## 2. 模式（严格顺序）

```bash
export PYTHONPATH=engineering/interfaces:engineering/observation:bases/U1/G14J:bases/U1/G14J/source

# (A) 预注册：零拍、零取指，产出 fixtures.json / identity.json（已提交）
python3 artifacts/U1_FUTURE_STATE_CLOSURE/effective_execution/run_effective_execution.py --emit-fixtures

# (B) 一次性真实计算：取指交叉 + 动态臂 + 负例 + 恢复（禁止补跑）
python3 artifacts/U1_FUTURE_STATE_CLOSURE/effective_execution/run_effective_execution.py --run
```

静态单测（纯，无引擎、零拍）：`cd engineering/interfaces && python3 -m unittest test_effective_execution`。

## 3. 预注册夹具（人工固定，非搜索、非自然初态、非历史 checkpoint）

`fixtures.json` 固定：81 词静态表；8 个动态臂（每个 ≤16 拍）：

| arm | 意图 | 步 |
|---|---|---|
| A_alloc_chain | ALLOC 分配 + 持久复用 ×2 | 3 |
| A_alloc_deny | `len(nodes)>=capacity` 时 ALLOC 拒绝 | 1 |
| A_write | WRITE 到 pending(非 live) child + WRITE self | 2 |
| A_write_fault_soft | WRITE 到缺失 child → fault → soft 恢复 | 1 |
| A_source | READ 地址(=ptr) vs LOAD 立即地址(≠ptr); reg_source | 2 |
| A_flow | 纯控制 NEXT / BRANCH(hit) / JUMP（flow_events） | 3 |
| A_seal_birth | SEAL 满且非 live → BIRTH，再 SEAL → RESEAL_IGNORED | 2 |
| N_a | A_write 的非干扰孪生（同夹具、独立池） | 2 |

合计 **16 拍**（≤128），单臂 ≤3 拍（≤16），8 臂（≤8）。**不搜索** 种子/门原像/输入；
不强制门触发；不跑自然运行；不改状态律/TTL/容量；不复现/修补 §51 的 13 拍示例。
门触发仅在冻结物理于固定夹具内自然发生时才记录，否则该路径记 `NOT_REACHED`。

## 4. 预算（contract budgets.Codex，调用前计数、即时停止）

- 隔离夹具取指 `≤81`（S81，一词一取指，仅工程测试，记录副作用：new_lease/new_validated/extra_steps 必须为 0；不用于证明非干扰）。
- 总步数 `≤128`，单臂 `≤16`，臂数 `≤8`。任一步/取指超限即停，记 `OPEN`，不自动扩额。

## 5. 验收映射（contract `acceptance`）

| id | 类型 | 本包取数 |
|---|---|---|
| S81 | STATIC | 81 词 `_fetch_code` 逐词比对 `effective_word`；9/op；副作用 0 |
| NEXT_REGRESSION | STATIC | 单测 9 向量 + `next_ptr` 0/2/3 分支（依赖有效 arg，非 raw） |
| WRITE_NORMALIZATION | STATIC | 单测 0200/0201/0222 → 0/1/0 |
| SOURCE_ADDRESS | STATIC_CONDITIONAL | 单测 `load_address`(3,73)=3/(8,73)=73 + A_source 动态记录 |
| BRANCH | STATIC_CONDITIONAL | 单测 pc1/reg0→3, pc1/reg1→2, pc10→5 |
| HISTORICAL_REGRESSION | 继承 D | 读 §51 档案重算：52 拍/53 机会/28 槽/[6,2,6,14]/P lease 24 址/0 新 validated/0 触发 |
| NATIVE_GUARDS | 条件动态 | 8 臂记录 allocate/reuse/deny、pending/live/缺失 child 写、READ vs LOAD 源、纯控制流、soft 恢复、SEAL BIRTH/RESEAL；触发类路径 NOT_REACHED |
| NONINTERFERENCE | 动态 | A_write vs N_a：同夹具+冻结 tape+uid 调度+固定种子，比较全未来有效状态 + 本征输出 + 完整 checkpoint 载荷（仅去 run_id 观察者字段） |
| EVIDENCE_NEGATIVES | 工程 | 复用/合成证据变异 8+ 类，必须拒绝或显式 OPEN，无假 PASS |
| RECOVERY | 工程 | 各臂 start checkpoint 还原入新池再捕获，payload 全等（零额外拍）；不据此推断自然起源 |

每臂证据经 `effective_execution_checker.validate_run` 裁决：PASS / OPEN / FAIL；
缺字段 → OPEN（非静默 PASS）；UNKNOWN provenance 不得 PASS；DERIVED 冒 DIRECT → FAIL；
gate 原像重算不一致 → FAIL；超预算 → FAIL。

## 6. 产物

- 库：`engineering/interfaces/effective_execution.py`（纯只读，无引擎 import）+
  `effective_execution_checker.py`（纯 dict 检查器）+ `test_effective_execution.py`。
- 工程：`run_effective_execution.py`、`fixtures.json`、`identity.json`（本预注册）→
  `--run` 后新增 `evidence.json`、`run_summary.json`、`SHA256SUMS`、`RESULT.md`。

## 7. 边界（不会发生）

- 不修改 `bases/U1/L567` 或把派生语义/审计标签接入动力学；不改冻结基座/旧数据。
- 不复现或修补 §51 13 拍示例；不搜索门/输入/种子；不新增自然运行。
- 无门触发时**不**声称动态门序/保护通过；本征门触发概率 ~1/27，固定夹具内未触发即 `NOT_REACHED`。
- 人工夹具非自然初态、非历史 checkpoint、非自然可达证书；不作科学裁决。
