# §35 原生 historical candidate 有界可达性负证 — RESULT（2026-12-08）

- **角色**：Codex（有限工程计算；不改冻结物理，不做科学裁决，不动 C/B 权威件，不动 CURRENT/HANDOFF）。
- **授权**：decisions/U1_FUTURE_STATE_CLOSURE.md §35（A，2026-12-08）。
- **实际开工 HEAD**：`dcdf6b43cf99313737c982d6b11ce69b3d83b8d5`（运行脚本实测 `git rev-parse HEAD`，见 `logs/run.log`）。
- **执行**：一次原生实例，**`step()` 调用 = 21**（tick 0..20），在 max_steps 正常结束（`stopped_reason=reached_max_steps`），退出码 0。**无异常、无拒绝、无提前停止。**
- **物理改动**：无。仅读取 `asm_core.bootstrap.BootstrapPool`（冻结 U1 G14-J historical/candidate）与既有 `checkpoint` 捕获。未改工程/冻结基座/B/C/CURRENT/HANDOFF，未合并 PR。

## 1. 运行前静态核验（全 PASS）

| 检查 | 结果 |
|---|---|
| 冻结源清单 `bases/U1/G14J/SHA256SUMS` | 122 条；**present 118 全部匹配、0 mismatch**；absent 4（`./C.json`,`./W.json`,`./ref11.json`,`./trace.json`，既有 untracked/缺件，非源）；实际文件（除 `__pycache__`）**119** |
| tape `"乙丙丁甲"*100` | 标量 400、UTF-8 1200 字节、SHA256 `1aef1d97daefad0086cddc31790b425a4ce027f4afcb280bd6026530f59d2d88`、codepoints U+4E59/4E19/4E01/7532 |
| 初态 | `"0"*48`；初始程序 44 零 |
| 配置 | capacity=3、budget=400、ttl=20 |
| 机制 | `input_law=historical`；`profile_record.configuration_matches_defaults=True` |
| 单创始者 | 仅 uid0 |
| 实际 MRO | 记录于 `logs/run.log`（BootstrapPool→…→Pool）|

## 2. 实际执行轨迹（逐拍普查，见 `certificates.json` / `logs/run.log`）

| 边界 s | 末执行 tick | live | pending | reused | faults | alloc_attempts | 门触发/改程序 | TTL 删除 |
|---|---|---|---|---|---|---|---|---|
| 0 | — | [0] | [] | 0 | 0 | 0 | 0 / 0 | [] |
| 1 | 0 | [0] | [1] | 0 | 0 | 1 | 0 / 0 | [] |
| 2..10 | 1..9 | [0] | [1] | 1..9 | 0 | 2..10 | ≤1 / 0 | [] |
| 11 | 10 | [0] | [1] | 10 | 0 | 11 | 2 / 0 | [] |
| 12 | 11 | [0] | [1] | 10 | 1 | 11 | 2 / 0 | [] |
| 13..20 | 12..19 | [0] | [1] | 10 | 1 | 11 | 2 / 0 | [] |
| **21** | 20 | **[]** | **[]** | 10 | 1 | 11 | 2 / 0 | **[0,1]** |

**实际机制说明（实测，非预测）**：
- tick0：创始者 uid0 执行首个 ALLOC（`('ALLOC',0,0,1)`），创建 pending uid1，`u0.child=1`，`pc 0→1`。
- tick1..10：C5.reuse 连续 10 次（`pc 1→11`，每次 `reused+1`、`allocation_attempts+1`，**不建节点、不查容量**）；uid1 始终 pending，无人写其孔。
- tick11：`pc=11` 触发 base `_instr_loop` 的 `not 0<=pc<11` 守卫 → 创始者 **fault**（`faults=1`）；此后不再执行。
- 分布式门（`default3`/sha256%27）全窗 **触发 2 次**，但 `generic_program_changes=0`（写落在 content 区或 old==val，未改程序），**revivals=0** ⇒ 创始者程序始终 44 零（B1 的“空程序创始者”前提在实测中保持），且无复活。
- tick20：TTL 删除 born=0 的 **uid0 与 uid1**（`removed=[(20,0,0,1,0),(20,1,1,0,0)]`），池空。

## 3. 首个合法 pending 的负证证书（定理 B；实测计算）

选择规则（预注册、数据驱动）：最早出现、`live=False`、有孔、父存在且 `p.child==uid` 的 pending。→ **固定目标 uid=1，首次出现边界 s=1**（tick0 后）。

| 量 | 实测值 |
|---|---|
| 目标/父 UID | 1 / 0；`parent_child=1`（父引用存在，**定理 A 未触发**）|
| 孔集 `M(c)` | 全部 92 位（创始人从未 WRITE 该子，门只写执行者自身 mem）|
| `m = |M(c)|` | **92** |
| `r = p.ptr` | **0**（ALLOC/reuse 不改 ptr）|
| `d_p = p.born+ttl` / `d_c = c.born+ttl` | 20 / 20 |
| 窗口剩余 `h = min(21-s,400-s,len(tape)-s)` | 20 |
| 可用拍 `A = max(0,min(s+h,d_p,d_c)-s)` | **19** |
| 孔槽需求 `L=2m+[r∉M]` | **184** |
| 松弛 `S = A-L` | **−165** |
| 期限不可出生 `A<L` | **是** |
| 永久事务障碍 `min(d_p,d_c)-s<L`（ttl 有限）| **是**（19<184）|
| 最早出生 tick 下界 `s+L-1` | 184 |

即：在首个合法切点上，目标 pending 需要 184 个父槽填满 92 孔再 SEAL，而父/子寿命仅余 19 拍，`A=19≪L=184`，**期限内不可出生且为永久事务障碍**（任意延长 h 亦不能令其出生）。逐拍重算 s=1..20 全程 `S<0`、`permanent_obstruction=True`。

## 4. 出生 / B1 / 吸收

- **全窗 `BIRTH` = 0**；目标 uid1 的 `BIRTH` = 0；**无反证**（禁止区间内无同 UID 出生）。
- **B1 有界见证**：合法空程序单创始态，第一笔 BIRTH 下界 tick≥184；实测窗口末执行 tick=20 ≪ 184；ttl=20≤184；创始者（born=0）于 tick20 被 TTL 删除。
- **吸收**：tick20 后 `live_after=[]`（无 live 节点）⇒ 结构吸收（无 ALLOC/SEAL 可能，剩余 pending 冻结）。结合 `ttl≤184` 与实测零 BIRTH，**该冻结参数轨迹在任意延长预算下亦无 BIRTH**（数学推论，非经验外推）。

## 5. 结论与证据边界

- **负证成立**：目标 uid1 在首个合法切点即满足定理 B 的期限不可出生 + 永久事务障碍（A=19<L=184，S=−165）；全窗零 BIRTH；tick20 后无 live → 吸收。状态 `THEOREM_B_PERIOD_NOT_BIRTHABLE`，无同 UID 反证。
- **这是对 B 负证的“有界数学验证”**：人为选定环境/参数（ttl=20 的既有参数族负证），**不是**默认机器（capacity=3/ttl=20000）障碍证据，**不是**第 9 阶自然积累证据，不宣称任何自然可达性/功能/积累。
- 第 8 阶局部因果保持、第 9 阶未通过、第 10 阶未证。未证明 §4 正证。
- 实测有限窗口（0..20）与数学推论（吸收）已**分账**标注：观测=零 BIRTH、t20 删除、t20 后无 live；推论=任意延长预算零出生（absorption）。

## 6. 证据文件

| 文件 | 内容 |
|---|---|
| `PROTOCOL.md` | 运行前冻结协议（参数、选择规则、公式、停止条件）|
| `run_reachability_native.py` | 运行脚本（数据驱动，≤21 步）|
| `logs/run.log` | 实际 stdout/stderr、开工 HEAD、源身份实测、退出码 |
| `checkpoints/checkpoint_s0..s21.json` | 初态与每完成拍完整 checkpoint（22 个，全部 verify 通过；s21 节点=0）|
| `input_tape.txt` | 完整 tape |
| `certificates.json` | 逐拍普查 + 逐拍证书 + 汇总 |
| `SHA256SUMS` | 本目录证据清单 |

## 7. 下一角色继承

- **A（科研经理）**：据本 RESULT 裁决是否需 D 定向核验；是否需要默认配置（capacity=3/ttl=20000）研究。本运行**未**改 CURRENT/HANDOFF。
- **D（独立审计）**：重点复核 (i) `capture_checkpoint` 每拍封存与 s21 零节点；(ii) 目标证书 A/L/S 的实测 m=92/r=0 与 ttl 边界（tick20 删除 uid0 与 uid1）；(iii) 门触发 2 次但 0 程序改变、无复活、创始者 tick11 fault 的轨迹是否与日志一致。
- 本运行**未**声明 8/9/10 阶任何科学结论；仅一次有界工程/数学负证验证。
