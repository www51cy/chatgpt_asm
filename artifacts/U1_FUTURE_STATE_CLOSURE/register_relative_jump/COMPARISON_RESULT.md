# §60 REGISTER-RELATIVE-JUMP — Codex 单次科学比较（事实层）

角色：Codex（`artifacts/` 内有界工程）。执行 D 准入（`science/U1_REGISTER_RELATIVE_JUMP_PREFLIGHT.md`，commit `e231b60`，工程限定 PASS / READY_FOR_COMPARISON）移交的**一次** A 已批准科学比较，无需 A 复批。基线 HEAD `e231b60`。
本报告只给**原始封存证据 + 事实计数**；「旧生产功能是否保留 / 是否形成可区分新功能 / 后续是否共同被消费」的科学解释属 **C**，最终裁决属 **A**。不升级 U1、不动阶段 8/9a/9b/10 阶梯、不改冻结物理/CURRENT/HANDOFF、不合并 PR。
证据等级：FACT（本地实跑账本）/BOUNDARY（不可由缺记录推断）/PENDING-C（功能解释）。

---

## 1. D §4.1 零拍前置（全部 PASS，才允许开跑）

| 项 | 值 |
|---|---|
| 原包 ZIP sha256 | `c449cd62…062cc`（PASS；且 ZIP 内 `tapes/u1_switch_shuffle51042.txt` 成员 sha `7dfb…f021` PASS） |
| 完整 shuffle 纸带 | `7dfb435…569f021`，100000 标量 PASS |
| 比较前缀 | `12d8a919…59b93`，68488 标量，**逐字等于**全纸带前 68488（PASS） |
| 冻结 119 原件 | 现有 `verify_base()` 零拍 SHA PASS（119 raw / 91 py / 聚合 sha） |
| 候选/接口/matrix_ops | 与 `comparator_prereg.json` 全一致（MATCH） |

（`runs/preflight.json`）

## 2. 两臂实测身份（D §4.2）

| | base（冻结 U1） | candidate（寄存器相对跳转） |
|---|---|---|
| 入口类 | `asm_core.bootstrap:BootstrapPool` | `engineering.candidates.u1_register_jump:RegisterRelativeJumpPool` |
| step_fn | `asm_core.state:candidate_step` | `asm_core.state:candidate_step`（同 widened 律） |
| profile | `U1/G14-J/historical-bootstrap-path-b` | `U1/G14-J/register-relative-jump-v1` |
| 参数 | seed 0212…1102 / blank44 / cap3 / ttl40000 / widened / ref=False | 同左 |
| 实际 step 尝试 | **68488**（跑满预算） | **43340**（tick 43339 后 0 live → 依“无 live 即停”停止） |
| 预算合计 | 111828 ≤ 136976（未超；无延长/搜索/补跑） | |

**身份交叉核对（FACT）**：base 臂在重叠窗 tick 64288..68487 的逐 tick 全节点状态与 M52B 归档自然 `shuffle51042_none_0` **4200/4200 逐字节相等**——所跑 base 即历史自然基线身份，不是另立模糊新基线（`runs/comparison_facts.json:identity`）。

## 3. 事实计数（FACT）

| 指标 | base | candidate |
|---|---|---|
| BIRTH 总数 | **7** | **2** |
| 出生 tick（parent→child, gen） | 2245(0→1,g1) · 3339(1→2,g2) · 20180(1→3,g2) · 58185(3→4,g3) · 61664(4→5,g4) · 64702(5→6,g5) · 68244(6→7,g6) | 2245(0→1,g1) · 3339(1→2,g2) |
| 最后仍有 live 的 tick | 68487（预算末仍活） | 43338（此后 0 live，灭绝） |
| 执行取指 trace 条数 | 35193 | 28500 |
| flow(op3/op8) 条数 | 12801 | 10695 |
| states_hash | `86803a42…` | `be005873…` |

- 两臂**前两次出生完全相同**（2245、3339）。此后 candidate **再无出生**，于 tick 43339 全体节点 live=False（灭绝）；base 继续复制到 gen6/7 并存活至预算末。
- candidate 的 10695 条 flow 中，`jump_reg` 分布：None 1243 / 0 92 / 1 6094 / 2 3266；其中 **9360 次 JUMP 目标相对基座发生位移**（reg∈{1,2}）——候选机制在本臂被真实大量使用，而非未触发。

## 4. 首个状态分歧（FACT，DIRECT）

- 首个状态分歧 tick = **4372**（恰在前两次出生之后）。
- 该 tick 全节点仅一处不同：`uid0` 的 **`pc`：base=6，candidate=2**；其余 11 个字段全等。
- 成因：一次 JUMP 目标位移（`reg=2`）使 next_pc 由 6 变为 2（`(2-6) mod 11 = 7 ≡ 9·2`）。此前两臂逐 tick 全等（5145 个相同 tick），此后开始分叉（38195 个不同 tick，共同观测窗 43340 tick）。

## 5. 可恢复边界与账本

- 每臂封存逐 tick 全节点状态（`{label}_states.jsonl.gz`）+ 原生追加账本（`{label}_events.json.gz`: events/trace/flow_events/provenance/copy_checks/generic_writes/…）+ 边界 checkpoint（`ckpt/cp_4096.json`、`cp_16384.json`，`read_checkpoint`+`verify_checkpoint` 均 PASS）+ 汇总 `{label}.json`。
- 候选观察键 `jump_reg`/`base_next_pc` 仅作观察，未装入动力学。

## 6. 边界（不得越界推断）

- provenance/copy_checks 仅覆盖程序区（ptr≥48）子写；状态区(0..47, 含 T/rule)子写**不落账**——不得由“无记录”断言“无写”，相关转移只能作条件派生并标 DERIVED/UNKNOWN。
- 出生数、取指数、程序差异仅诊断，不等于功能积累或因果证明；本比较是单历史单次配对，未配对反事实不构成新因果证明。
- 本报告**不**判定“旧功能保留/新功能形成/共同消费”，不判定门或租约为失败原因；这些为 **C** 的解释与 **A** 的裁决。

## 7. 合规声明

- 严格两独立实例、同一 seed、从开局；每臂≤68488、两臂≤136976；无干预、无 restore 续跑、无输入搜索、无额外取指、无补跑；candidate 于无 live 时正常停止（未延长预算）。
- 未改候选公式/冻结基座/自然条件；未改 CURRENT.md/HANDOFF.md；未合并 PR。

## 8. 交付物（`runs/`）

`preflight.json` · `base_u1/{base_u1.json,_states.jsonl.gz,_events.json.gz,ckpt/}` · `candidate_reljump/{candidate_reljump.json,_states.jsonl.gz,_events.json.gz,ckpt/}` · `comparison_manifest.json` · `comparison_facts.json` · `run.log`。
复现：`PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=mathematics:engineering/interfaces:bases/U1/G14J/source python3 artifacts/U1_FUTURE_STATE_CLOSURE/register_relative_jump/run_comparison.py`
