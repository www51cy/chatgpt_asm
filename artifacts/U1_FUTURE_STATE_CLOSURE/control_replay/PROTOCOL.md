# §42 最小合法恢复复算 — 冻结协议（运行前预注册）

- **角色**：Codex（有限工程计算；不改冻结物理，不做科学裁决，不动 CURRENT/HANDOFF，不改 B/C/D 报告或原始证据，不合并 PR）。
- **授权**：`decisions/U1_FUTURE_STATE_CLOSURE.md` §42（A，2026-12-08）。
- **目的**：认证固定输入下 **s18670 合法切点** 与 **UID2→3 的 1056 拍时变控制实例**。这是**同一自然历史的恢复复算**，**不是**寻找出生，**不是**新自然演化见证，**不证明**任意后缀可达性或永久不育。
- **预注册纪律**：本文件 + `run_control_replay.py` + `precheck.md` 在执行前单独提交并回读 remote HEAD；执行脚本把开工 HEAD 写入 `source_verify.json`/`replay_summary.json`。**协议与产物分两次提交。**

## 1. 冻结身份（原证据树，不复制旧包）

| 项 | 冻结值 |
|---|---|
| 原证据树提交 | `02ed7c380bebcf29f4864d8dbbb5ff2b1b0a3b07` |
| §37 预注册提交 | `585c27d168167dd4b3cedc3a1824c977cdfaa57e` |
| 原证据目录 | `artifacts/U1_FUTURE_STATE_CLOSURE/reachability_default/`（只读复用其输入与冻结源路径）|
| 引擎 | `asm_core.bootstrap.BootstrapPool`（historical/candidate，`reference=False`，默认机制）|
| 容量 / TTL / 预算 | 3 / 20000 / 60000 |
| 输入 tape | 默认原生 `乙丙丁甲` 循环截取 60000 标量；UTF-8 180000 字节；SHA256 `a4ee9d159a0cb83ea632980fe36dae1f8d15d38419dc714af6a65881c3c86948` |
| 恢复源 | `reachability_default/checkpoints/checkpoint_s18000.json`：外字节 SHA `19a22db…f8d15d38419dc714af6a65881c3c86948`-family（完整 `19a22dbdb1fc56f76b6bcff3cbebe3cb2d4a2ebdab297779145a146bb5f4118d`），内 payload SHA `ad4c12601ba8315d721ab7b2c3fa77a7bf16720acf2c84bd62e252b7367bb48b`，next_tick 18000 |
| 运行内对照封存 | 原 `checkpoint_s19000.json`：外 `3d762157…`，内 `1b409ec2…`，next_tick 19000 |

若 s18000 不可认证/不可恢复 → **零拍 BLOCKER**，不改换切点。

## 2. 执行纪律

- **一次**逻辑历史恢复：`restore_checkpoint(pool, s18000)` 用现有受审接口，进入同一自然历史边界 18000。
- **严格最多 1726 次 `step()` 调用**：tick **18000..19725**（含）。其中 **670 拍前缀重建** `[18000,18670)`、**1056 拍目标验证** `[18670,19726)`。**调用前计数**。
- 不改输入/TTL/预算/节点/程序/调度/物理；不额外 fetch/run/反事实/搜索/延窗/退回 s0 重跑。
- 停止：到达 19726 边界 / 无 live / 异常（含 `BaseException`，保留已得副作用、非零退出、不得用非法 checkpoint capture 掩盖）/ 首个实质不符（见 §5）。
- **零拍预检**（本文件同批提交前）：静态核验 + 一次 `restore`+`recapture` 等价（**不调用 step**），仅证明状态同一，不推进历史。正式运行再 restore 一次并重放 1726 拍——**只有正式运行产生 tick 历史**。

## 3. 运行前静态核验（任一不符 → 零拍退出非零）

1. 权威镜像 `bases/U1/G14J_mirror.sha256` 逐条 119/119 路径存在且原字节 SHA256 匹配（0 absent / 0 mismatch）。
2. 实际 MRO 与 `EXPECTED_MRO` 15 项逐项相等；`step_fn` = `asm_core._bootstrap.state.candidate_step`。
3. profile：input_law=historical、reference=False、configuration_matches_defaults=True、scheduler=uid。
4. capacity=3、ttl=20000、budget=60000；tape 长度/SHA 与 §1 一致；`pool.input_tape_sha256` 一致。
5. s18000 外字节 SHA 与内 payload SHA 全等；s19000 外/内 SHA 全等（运行内对照预验）。
6. **restore+recapture 等价（不调用 step）**：restore s18000 后 recapture，payload 除 `run_id` 外与原件逐项相等；把 recapture 的 `run_id` 换回原件值后重算 canonical SHA == 原内 SHA `ad4c126…`。

## 4. 目标区间观测（逐拍）

- **候选完备性（独立派生，不改动力学）**：每拍对每个存活节点，用冻结 `step_fn(·, tape[t])` 作用于**已认证的拍前 48 格**得到门前像；独立计算 `digest=sha256(bytes(pre48))`、触发 `digest[:8]%27==0`、地址 `digest[8:16]%92`、值 `digest[16:24]%3`。与原生 `generic_writes`/`blocks` 逐条比对：触发必有且仅一个记录/保护拒写；未触发必无。`state_sha256` 必须等于门前景 SHA。
- **UID2 槽分类**：由 trace(op0/1/2/4/5/6) 与 flow_events(op3/7/8) 及 `soft_events` 实测归属；`reused` 增量区分 ALLOC 复用/真建。记录 pc/ptr/reg/child、next_pc、目标孔数、程序版本序号。
- **程序版本链**：以 s18000 的 UID2 `program_before` 起，逐条核 `program_before==当前P`、`address≥48` 时 `program_after==改写后P`；统计有效程序改写与版本。
- **s18670 身份**（封存 s18670 后）：真实 `ALLOC 2→3` 于 tick18669、uid0 `RECLAIM`、uid3 唯一入边（parent=2 且仅此）、92 孔、born=18669；uid2 pc=8/ptr=8/child=3/P==`22202111111100011200102111200021111011121000`；节点集 {1,2,3}、uid0 已去。
- **逐拍原账本对照**：复现 §37 紧凑账本行（20 列中除 `calls` 外逐列）与原 `ledger_ticks.json` 对应 tick 相等；`gate_writes`/`revivals`/`events` 增量与原 `ledger_events.json` 逐条相等。
- **终点**：tick19725 UID2 于 pc8 执行 SEAL(4)，同拍门把 addr85 `1→2`（pc9 字 `1110→1210`=HALT），soft 失败置 pc=9；**s19726 终止，不执行 19726**。最终 P == `22202011111100011110102112200020111012101000`。

## 5. 目标判据（B 预期，逐项核）

- 区间槽 `ALLOC 211 / NEXT 211 / SEAL 423 / JUMP 211`（合计 1056）；op∈{0,3,4,8}；**零 WRITE**；uid3 孔数恒 92（**零填、零出生**）；pc 恒在 K={0,7,8,9,10}。
- UID2 门记录（区间内）**32** 条；有效程序改写 **8**；不同程序版本 **9**（含初始）。
- **首实质不符即停**并留反证：任何真实 WRITE/填孔、pc 越 K、门候选触发/未触发不符、版本/阶段不符、原账本不符、s19000 recapture 与原封存实质不符、TTL 删除出现。
- 观测缺失**不算反证**，但对应证书 OPEN，精确记录 UNKNOWN，不宣称全候选覆盖。

## 6. 完整检查点与对照

封存完整 payload：**s18000 恢复核验（recapture）**、**s18670**、**s19000**、**s19726**。运行内 `s19000` recapture 与原 `checkpoint_s19000.json` 比对：payload 除 `run_id` 外逐项相等，换回原 `run_id` 后重算 canonical SHA == 原内 SHA `1b409ec2…`。任何实质差异立即停止。

## 7. 交付（`artifacts/U1_FUTURE_STATE_CLOSURE/control_replay/`）

`PROTOCOL.md`、`run_control_replay.py`、`precheck.md`、`source_verify.json`、`checkpoints/`（s18000/s18670/s19000/s19726）、`ledger_ticks.json`（UID2 逐拍控制证据）、`ledger_orig_parity.json`（§37 行复现与差异）、`ledger_events.json`（门/事件/复活/soft/flow 明细）、`uid2_gate_audit.json`（门候选独立重算）、`replay_summary.json`、`RUN.log`、`RESULT.md`、`SHA256SUMS`、`REPRODUCE.md`。

## 8. 界限（不宣称）

- 属**单一默认参数、固定输入、同一自然历史**的一次恢复复算；**不是**开放进化，**不是**第 9 阶自然积累证据；第 8 阶局部阳性保持、第 9 阶未通过、第 10 阶未证。
- 只认证 UID2→3 这一条实际切点与 1056 拍时变控制实例的**实际历史**；**不证**任意后缀/更长窗/其他输入的可达性或不可育，不把时序相关当因果。
- 若工具/环境不可执行或预算/异常中断，如实记录，不虚构实测，不补跑。
