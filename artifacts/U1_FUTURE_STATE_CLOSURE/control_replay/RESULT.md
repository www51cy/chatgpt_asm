# §42 最小合法恢复复算 — RESULT（2026-12-08）

- **角色**：Codex（有限工程计算；不改冻结物理，不做科学裁决，不动 CURRENT/HANDOFF，不改 B/C/D 报告或原始证据，不合并 PR）。
- **授权**：`decisions/U1_FUTURE_STATE_CLOSURE.md` §42（A，2026-12-08）。
- **目的**：认证固定输入下 **s18670 合法切点** 与 **UID2→3 的 1056 拍时变控制实例**。这是 §37 **同一自然历史的恢复复算**，**不是**寻找出生，**不是**新自然演化见证，**不证明**任意后缀可达性或永久不育。
- **预注册锚点**：协议 + 程序 + 零拍预检单独提交 `82680a5da813106c2bf4618b6f754fd957e0e94b`，回读 remote HEAD 一致（本地==origin==`82680a5`）后方执行。实测开工 HEAD 写入 `replay_summary.json::precheck_anchor_head = 82680a5…`。**协议与产物分两次提交。**
- **执行**：一次 restore（原 `checkpoint_s18000.json`）+ 严格重放 **1726 步**（tick 18000..19725 含），到 19726 边界正常结束（`status=COMPLETED_BOUNDED_RESTORE_REPLAY`，`stopped_reason=reached_end`，驻留 `steps_executed=1726` ≤ 预算 1726），退出码 0。无异常、无 TTL 删除、无反证停止。
- **物理改动**：无。只读 `asm_core.bootstrap.BootstrapPool` 与既有 `checkpoint`/trace/events 接口；不改输入/TTL/预算/节点/程序/调度/物理。

## 1. 运行前静态核验 + restore 等价（零拍，全 PASS；详见 `precheck.md` / `source_verify.json`）

| 检查 | 结果 |
|---|---|
| 权威镜像 `bases/U1/G14J_mirror.sha256` | 119 条；present 119、absent 0、mismatch 0 |
| 实际 MRO vs `EXPECTED_MRO` | 15 项逐项相等 |
| step_fn | `asm_core._bootstrap.state.candidate_step` |
| profile | `historical-bootstrap-path-b`、input_law=historical、reference=False、configuration_matches_defaults=True、scheduler=uid（scheduler_seed=960096）|
| capacity / ttl / budget | 3 / 20000 / 60000 |
| tape | 60000 标量 / 180000 UTF-8 字节 / SHA `a4ee9d15…c86948`（== 默认生成）|
| 原 s18000 | 外 SHA `19a22db…f4118d`、内 SHA `ad4c126…3648`、next_tick 18000 |
| 原 s19000（对照预验）| 外 SHA `3d762157…3992`、内 SHA `1b409ec2…12b11`、next_tick 19000 |
| **restore+recapture 等价（不调用 step）** | recapture payload 除 `run_id` 外与原件逐项相等；换回原 run_id 后 canonical SHA == 原内 SHA `ad4c126…`（PASS）|

静态 20/20 PASS，restore+recapture 等价 PASS，**不触发零拍 BLOCKER**。

## 2. 实际执行（逐拍账本见 `ledger_ticks.json` / `ledger_events.json` / `uid2_gate_audit.json`）

一次 restore 进入 tick18000 边界，670 拍前缀重建 `[18000,18670)`，1056 拍目标窗 `[18670,19726)`，共 **1726 步**。

| 里程碑 | 实测 |
|---|---|
| 恢复起点 s18000 | 节点集 {0,1,2}；uid2 pc7/ptr8/child-1、程序 `2220211111110100…`（见 `source_verify.json::restore_gate.nodes_at_restore`）|
| **切点 s18670** | uid1/uid2/uid3，**uid0 已去**（RECLAIM）；uid2 **pc8/ptr8/reg2/child3**、程序 == `22202111111100011200102111200021111011121000`（== B 预切点）；uid3 唯一入边 parent=2、born=18669、92 孔、live=False |
| 运行内对照 s19000 | recapture 与原件 payload 除 run_id 外逐项相等；换回原 run_id 后 canonical SHA == 原内 SHA `1b409ec2…`（PASS）|
| 终点 s19726 | 边界 19726，**不执行 19726**。uid2 最终程序 == `22202011111100011110102112200020111012101000`（== B 终点）|

## 3. 目标窗区间槽（1056 拍，`ledger_ticks.json` / `replay_summary.json::post`）

| 量 | 实测 | 判据 |
|---|---|---|
| 区间槽 ALLOC / NEXT / SEAL / JUMP | **211 / 211 / 423 / 211** | 合计 **1056** ✓ |
| 额外 op（WRITE/READ/HALT/LOAD） | 0 / 0 / 0 / 0 | **零 WRITE** ✓ |
| op 集合 | ∈ {0,3,4,8} | 仅 K_ops ✓ |
| ALLOC 归属 | reuse **211**、真建（real_alloc）**0** | 全为 C5.reuse 复用 ✓ |
| uid3 孔数 | 窗内恒 **92**（唯一取值 92） | **零填、零出生** ✓ |
| pc 入口 | ∈ {0,7,8,9,10} = K | pc 恒在 K ✓ |
| uid2 门记录（窗内） | **32** 条 | ✓ |
| 有效程序改写（窗内） | **8**（tick 19042 / 19312 / 19343 / 19374 / 19388 / 19543 / 19709 / 19725）| ✓ |
| 不同程序版本（窗内，含初始）| **9** | ✓ |

## 4. 独立门候选完备性（不改动力学；每拍重建拍前 48 门前景）

对每个存活节点，用冻结 `step_fn(·, tape[t])` 作用于**已认证的拍前 48 格**独立派生门前景：`digest=sha256(bytes(pre48))`；触发 ⟺ `int(digest[:8])%27==0`；`addr=digest[8:16]%92`；`val=digest[16:24]%3`。逐条与原生 `generic_writes`/`blocks` 比对：

- `gate_candidate_mismatch` = **0**（触发必有且仅一记录/保护拒写；未触发必无；`state_sha256` 必等于门前景 SHA）。
- 32 条 uid2 门记录逐条重算 `address`/`old`/`new`/`state_sha256` 完全一致（见 `uid2_gate_audit.json`）。

## 5. 程序版本链（uid2）

以 s18000 的 uid2 `program_before` 起，逐条核 `program_before==当前P`、`addr≥48 且 changed==1` 时 `program_after==改写后P`：

- `uid2_program_before_mismatch` = **0**；`uid2_program_after_mismatch` = **0**；`uid2_content_gate_changed_program` = **0**（均并入 `no_control_mismatch` PASS）。
- 窗内 8 次有效改写驱动 9 个版本，链条闭合到 B 终点程序。

（注：`uid2_gate_audit.json` 中改写拍对应记录的 `program_before_eq_tracked=false` 属**预期次序产物**——该记录本身即推进 tracked P 的改写，故推进后 `before≠P`；权威判据是推进前的 `uid2_program_before_mismatch` 计数，实测为 0。）

## 6. 逐拍原账本对照（可行侧最强确定性检查）

- 复现 §37 紧凑账本 20 列（除 `calls` 为全局 vs 复算相对计数外，逐列比对）：**1726 行，`ledger_row_mismatch` = 0**（见 `ledger_orig_parity.json`）。
- `gate_writes` / `revivals` / `events` 增量与原 `ledger_events.json` 对应 tick **逐条相等**（`ledger_events_mismatch` = 0）。
- 一个独立 run 的逐拍门写/复活/事件与原 §37 运行逐条一致 → 同一自然历史被逐拍复现。

## 7. 终点认证（tick19725）

`ledger_ticks.json` 末行（t=19725）：uid2 **pc_before=8**、`op=4`（**SEAL**）、同拍门把 **addr85** `1→2`（程序区 pc9 字 `1110→1210` = **HALT**）、soft 失败置 **pc=9**（`soft=1`、`next_pc=9`）、uid3 m=92、`P_ver=8`。**s19726 终止，不执行 19726**。最终 uid2 程序 == `22202011111100011110102112200020111012101000`（B 终点）。

## 8. 检查点封存（`checkpoints/`，完整 payload）

| 边界 | 内 payload SHA | 文件字节 | 说明 |
|---|---|---|---|
| s18000 | `f66be78f…bd484` | 32854966 | 恢复核验 recapture（run_id=control-replay-bounded；换回原 run_id 后 == 原内 `ad4c126…`）|
| s18670 | `e127bd54…4bb14` | 34720681 | 合法切点（P == B 预切点）|
| s19000 | `2a966148…246fa` | 35467159 | 对照：换回原 run_id 后 == 原内 `1b409ec2…`（PASS）|
| s19726 | `10ed1ab8…7bbd` | 36311341 | 终点边界 |

## 9. 判据汇总（`replay_summary.json::checks`，全 PASS）

`steps_within_budget / reached_terminal_boundary / P_at_cut_is_B / final_program_B_end / slot_total_1056 / slot_ALLOC_211 / slot_NEXT_211 / slot_SEAL_423 / slot_JUMP_211 / zero_WRITE / only_K_ops / zero_fill_uid3_92 / pc_stays_in_K / uid2_gate_records_32 / prog_rewrites_8 / versions_9 / no_ttl_removal / no_ledger_row_mismatch / no_ledger_events_mismatch / no_gate_candidate_mismatch / no_control_mismatch / s19000_recapture_matches / s18670_identity / tick19725_pc8_SEAL_then_pc9 / tick19725_gate_85_1to2 / all_verifiable` —— 26/26 PASS，`diffs` 全空。

## 10. 可证实 vs 不宣称

**可证实（本运行实测、可复核）**：同一自然历史从原 s18000 恢复可逐拍复现；s18670 切点身份（uid2 pc8/ptr8/child3、P==B 预切点、uid3 唯一入边 born18669/92 孔、uid0 已 RECLAIM）；1056 拍控制窗槽型 ALLOC211/NEXT211/SEAL423/JUMP211、零 WRITE、uid3 恒 92 孔、pc 恒在 K；窗内 uid2 门 32 条、8 次有效程序改写、9 版本；终点 19725 SEAL@pc8 + 门 addr85 1→2 置 HALT、soft 失败到 pc9、s19726 终止；s19000 recapture 与原封存等价；4 个完整 checkpoint。

**不宣称**：本结果是**单一默认参数、固定输入、同一自然历史**的一次恢复复算；**不是**开放进化，**不是**第 9 阶自然积累证据；第 8 阶局部阳性保持、第 9 阶未通过、第 10 阶未证。只认证 UID2→3 这一条实际切点与 1056 拍时变控制实例的**实际历史**，**不证**任意后缀/更长窗/其他输入的可达性或不可育，不把时序相关当因果。

## 11. 证据文件

| 文件 | 内容 |
|---|---|
| `PROTOCOL.md` / `precheck.md` / `run_control_replay.py` / `source_verify.json` | 运行前冻结协议、零拍预检、复算程序、静态+restore 等价实测（预注册 commit `82680a5`）|
| `checkpoints/` | 完整 checkpoint s18000 / s18670 / s19000 / s19726 |
| `ledger_ticks.json` | 1726 行逐拍 UID2 控制证据（17 列 header）|
| `ledger_orig_parity.json` | §37 20 列行复现与差异（1726 行，0 失配）|
| `ledger_events.json` | 门写 / 复活 / events / soft / flow 明细 |
| `uid2_gate_audit.json` | 32 条窗内 uid2 门候选独立重算 |
| `replay_summary.json` | 汇总 + 26 项 checks + 版本链 + 终点态 |
| `logs/RUN.log` | 开工 HEAD、cmd、stdout、退出码 0 |
| `SHA256SUMS` / `REPRODUCE.md` | 证据清单 / 可复算命令 |
