# §45 原生全机组织生命周期前瞻观察 — 冻结协议（运行前预注册）

- **角色**：Codex（有限工程计算；不改冻结物理，不做科学裁决，不动 CURRENT/HANDOFF，不改 B/C/D 报告或原始证据，不合并 PR）。
- **授权**：`decisions/U1_FUTURE_STATE_CLOSURE.md` §45（A，见 `652b6c1` / `2147bf9` / `b4c2bcb`）。
- **研究问题**：创始人（uid0）退出之后，整机能否**自主维持/重构加工组织与实际功能**？
- **性质**：这是 A 新授权的一次**前瞻全机观察**，**不是** §37/§42 `[18670,19726)` 窗口的重跑或延窗；**不是**寻找出生，**不证明**任意后缀可达性或永久不育；只记录本固定输入下实际发生的组织/生产/终止事实。
- **预注册纪律**：本文件 + `run_organization_lifecycle.py` + `precheck.md` + `source_verify.json` 在执行前单独提交并回读 remote HEAD；执行脚本把开工 HEAD 写入 `replay_summary.json::precheck_anchor_head`。**协议与产物分两次提交。**

## 1. 冻结身份（原证据树，只读复用，不复制旧包）

| 项 | 冻结值 |
|---|---|
| 原证据树提交 | `02ed7c380bebcf29f4864d8dbbb5ff2b1b0a3b07` |
| 原证据目录 | `artifacts/U1_FUTURE_STATE_CLOSURE/reachability_default/`（只读复用其输入与冻结源路径）|
| 引擎 | `asm_core.bootstrap.BootstrapPool`（historical/candidate，`reference=False`，默认机制）|
| 容量 / TTL / 预算 | 3 / 20000 / 60000 |
| 输入 tape | 默认原生 `乙丙丁甲` 循环截取 60000 标量；UTF-8 180000 字节；SHA256 `a4ee9d159a0cb83ea632980fe36dae1f8d15d38419dc714af6a65881c3c86948` |
| 恢复源 | `reachability_default/checkpoints/checkpoint_s20001.json`：外字节 SHA `18c376c055a6efe3c9b32f1b546da728665b395acc3649880c67176add5635d0`，内 payload SHA `ff0a19abceda23c9f62300ea05bf8e8ab80ea1aecc781a12c6efeabaaf53bf37`，`next_tick=20001` |

若 s20001 不可认证/不可恢复 → **零拍 BLOCKER**，不改换切点。

## 2. 执行纪律

- **一次**逻辑历史恢复：`restore_checkpoint(pool, s20001)` 用现有受审接口，进入同一自然历史边界 20001。
- **严格最多 39999 次 `step()` 调用**：tick **20001..59999**（含），即新窗 `[20001,60000)`。**调用前计数**。
- 不改输入/TTL/预算/节点/程序/调度/物理；不额外 fetch/run/反事实/搜索/延窗/退回 s0 重跑。
- 停止（取最先到者）：到达原预算边界 60000（不执行 60000）/ **无 live 的吸收态**（`halt` ≠ 无 live；pending 子节点 `live=False` 不算 live）/ 异常（含 `BaseException`，保留已得副作用、非零退出、不得用非法 checkpoint capture 掩盖）/ 首个实质不变量不符（见 §5）。
- **零拍预检**（本批同提交）：静态核验 + 一次 `restore`+`recapture` 等价（**不调用 step**），仅证明状态同一，不推进历史。正式运行再 restore 一次并重放，**只有正式运行产生 tick 历史**。

## 3. 运行前静态核验（任一不符 → 零拍退出非零）

1. 权威镜像 `bases/U1/G14J_mirror.sha256` 逐条 119/119 路径存在且原字节 SHA256 匹配（0 absent / 0 mismatch）。
2. 实际 MRO 与 `EXPECTED_MRO` 15 项逐项相等；`step_fn` = `asm_core._bootstrap.state.candidate_step`。
3. profile：input_law=historical、reference=False、configuration_matches_defaults=True、scheduler=uid。
4. capacity=3、ttl=20000、budget=60000；tape 长度/SHA 与 §1 一致；`pool.input_tape_sha256` 一致。
5. s20001 外字节 SHA 与内 payload SHA 全等、`next_tick=20001`。
6. **restore+recapture 等价（不调用 step）**：restore s20001 后 recapture，payload 除 `run_id` 外与原件逐项相等；把 recapture 的 `run_id` 换回原件值后重算 canonical SHA == 原内 SHA `ff0a19ab…53bf37`。
7. 起点节点态与 §45 声明一致：uid0 已去；uid1/uid2 `live+halt`；uid3 pending `live=False`、92 孔、`parent=2`、`born=18669`。

## 4. 目标区间观测（逐拍，非扰动）

- **观测面**：`trace`(op0/1/2/4/5/6)、`flow_events`(op3/7/8)、`soft_events`(SEAL 软失败)、`provenance`(程序区 WRITE p≥48)、`copy_checks`、`validated`、`leases`、`blocks`、`generic_writes`、`revivals`、`events`(ALLOC/BIRTH/RECLAIM/RESEAL_IGNORED)、`removed`(TTL)、`selfwrites_all`、`seal_band`、`reg_source`、`alloc_band`。全部按增量 suffix 记录。
- **候选完备性（独立派生，不改动力学）**：每拍对每个存活节点，用冻结纯 `step_fn` 作用于**已认证的拍前 48 格**得到门前像：`digest=sha256(bytes(post48))`；触发 ⟺ `int(digest[:8])%27==0`；`addr=digest[8:16]%92`；`val=digest[16:24]%3`。与原生 `generic_writes`/`blocks` 逐条比对：触发必恰有一记录（提交→`generic_writes`；保护拒写→`blocks`）且字段一致；未触发必无。该项为 **DERIVED**；原生记录为 **DIRECT**。注意：`MutationRevivalPool.instruction_order` 对**所有 live 节点**（含 halt/fault）在 `_fetch_code` 前调用门，故候选覆盖所有 live 存活节点。
- **UID/槽分类**：由 trace/flow_events/soft_events 实测归属；记录 pc/ptr/reg/child、next_pc、孔数、程序版本。
- **旧节点命运**：uid1/uid2/uid3 的 TTL 边界（声明 28132/31586/38669）必须**实测**，不得预设。

## 5. 即时不变量（任一实质不符即停并留反证）

- **I1 游标**：`step` 后 `_next_tick == t+1`。
- **I2 配置**：每拍后 `capacity/budget/ttl/scheduler/…` 与起点一致。
- **I3 门候选完备性**：见 §4；触发有且仅一记录/拒写、字段逐条相等；未触发必无记录。
- **I4 执行槽**：每 `(tick,uid)` 至多一个执行槽（trace 与 flow 不重叠；trace 记录 ≤1）。
- **I5 事件结构**：ALLOC → 子节点 pending、92 孔、`parent` 相符、`gen=父.gen+1`、`born=t`、父 `child` 指向它；BIRTH → 子 live、0 孔、`born=t`、程序==记录码；RECLAIM → 父已去。
- **I6 TTL 精确**：`removed` 记录满足 `t-born≥ttl` 且节点已去；`t-born≥ttl` 的存活节点必须被移除。

观测缺失**不算反证**，但对应证书 OPEN，精确记录 UNKNOWN，不宣称全候选覆盖。任一 I1–I6 实质不符 → 首停并记录反证于 `replay_summary.json::invariant_violations`。

## 6. 检查点与对照（避免巨大归档；逐拍账本已载完整轨迹）

封存完整 payload：**s20001 恢复核验（recapture）**、**first_revival**、**first_birth**、**first_validated_pair**、**终点边界**（各若发生）。不设周期全量检查点。逐拍 `ledger_ticks.json`/`ledger_nodes.json`/`ledger_events.json`/`gate_candidates.json` 为完整轨迹证据。

## 7. 交付（`artifacts/U1_FUTURE_STATE_CLOSURE/organization_lifecycle/`）

`PROTOCOL.md`、`run_organization_lifecycle.py`、`precheck.md`、`source_verify.json`、`input_tape.sha256`、`checkpoints/`、`ledger_ticks.json`、`ledger_nodes.json`、`ledger_events.json`、`gate_candidates.json`、`replay_summary.json`、`RESULT.md`、`SHA256SUMS`、`REPRODUCE.md`。

## 8. 界限（不宣称）

- 属**单一默认参数、固定输入、同一自然历史**从 s20001 的一次前瞻观察；**不是**开放进化，**不是**第 9 阶自然积累证据；不证任意后缀/更长窗/其他输入的可达性或不可育。
- 只记录本窗实际发生的组织/生产/终止事实；**不由共同出现断言因果**，旧新不可分离处标 UNKNOWN。
- 若工具/环境不可执行或预算/异常中断，如实记录，不虚构实测，不补跑。
