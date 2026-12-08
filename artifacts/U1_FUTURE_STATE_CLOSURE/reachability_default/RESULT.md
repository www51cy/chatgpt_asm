# §37 默认寿命固定输入原生有效槽研究 — RESULT（2026-12-08）

- **角色**：Codex（有限工程计算；不改冻结物理，不做科学裁决，不动 CURRENT/HANDOFF，不动 B/C 权威件，不合并 PR）。
- **授权**：decisions/U1_FUTURE_STATE_CLOSURE.md §37（A，2026-12-08）。
- **预注册锚点**：协议 + 脚本 + 零拍预检单独提交 `585c27d168167dd4b3cedc3a1824c977cdfaa57e` 并回读 remote HEAD 一致后才执行；实测开工 HEAD = `585c27d…`（见 `logs/run.log`、`certificates_summary.json::precheck_anchor_head`）。**协议与产物分两次提交**。
- **执行**：一次原生实例，**`step()` 调用 = 20001**（tick 0..20000），到 `MAX_STEPS` 正常结束（`stopped_reason=reached_max`，`status=COMPLETED_BOUNDED_WINDOW`），退出码 0。无异常、无拒绝、无提前停止、无反证停止。
- **物理改动**：无。只读 `asm_core.bootstrap.BootstrapPool` 与既有 `checkpoint`/trace/events 接口。

## 1. 运行前静态核验（零拍，全 PASS；详见 `precheck.md` / `source_verify.json`）

| 检查 | 结果 |
|---|---|
| 权威镜像 `bases/U1/G14J_mirror.sha256` | 119 条；present 119、absent 0、mismatch 0（逐条原字节+路径）|
| 实际 MRO vs 预期 | 15 项逐项相等（BootstrapPool→…→Pool→object）|
| step_fn | `asm_core._bootstrap.state.candidate_step` |
| profile | `historical-bootstrap-path-b`、input_law=historical、reference=False、configuration_matches_defaults=True、scheduler=uid |
| 初态 / 初程序 | `"0"*48` / 44 零 trit |
| capacity / budget / ttl | 3 / 60000 / 20000 |
| tape | 60000 标量 / 180000 UTF-8 字节 / SHA256 `a4ee9d15…c86948`（== 默认生成）|
| 17 项判据 | 全 PASS（任何不符即零拍退出非零，未触发）|

## 2. 实际执行轨迹（逐拍账本见 `ledger_ticks.json` / `ledger_events.json`）

| tick | 事件（实测）|
|---|---|
| 0 | 创始者 uid0 执行首个 `ALLOC 0→1`，建 pending uid1（92 孔、live=False）。|
| 11 | uid0 `pc=11` 越界 → 首次 **fault**。|
| 28 | 门首次改写**程序区**（addr72 `0→1`，程序区首个有效 trit 改变）；同拍 **首次复活** uid0（was_fault）。|
| 219 | **首次填孔**：uid0 以 `WRITE`(op2)@pc10 写 uid1 一个孔，m 92→91。|
| 8131 | uid1 **首次满填**（m→0）。|
| 8132 | uid1 `SEAL` → **BIRTH uid1**（gen1，父 uid0）。|
| 8133 | uid0 再次 `ALLOC 0→2`，建 pending uid2。|
| 11586 | uid2 **满填+SEAL → BIRTH uid2**（gen1，父 uid0）。|
| 18669 | uid0 执行 `HALT`（其子 uid1 已 live）→ `RECLAIM`（uid0 自删，**非 TTL**）；同拍 uid2 `ALLOC 2→3`，建 pending uid3（gen2、92 孔）。|
| 20000 | 终点。节点：uid1（halt=True, live, born8132, 0 孔）、uid2（halt=True, live, born11586, 0 孔, child=3）、uid3（pending, born18669, **仍 92 孔从未被填**）。|

全窗事件计数：`ALLOC=3, BIRTH=2, RECLAIM=1`。**TTL 删除 = 0（`removed=[]`）**——所有节点出生较晚未到 20000 期限；创始人 uid0 于 tick18669 经 `RECLAIM`（HALT+子已活）离开，**不是 TTL**，故 `removed` 空是正确的，非缺记录。

## 3. 直接回答 §37 必答问题

1. **有效程序改变（effective program change）？是。** 门触发 1323 次；程序区（addr≥48）真实改变 **349** 次（另有内容区 addr<48 改变 474 次、同值未改 500 次）。首次有效程序改写 tick 28（addr72 `0→1`）。创始者程序从 44 零演化出含 `ALLOC/READ/WRITE/NEXT/SEAL` 的可用程序。
2. **复活（revival）？是。** 共 **67** 次复活（uid0=14、uid1=37、uid2=16），首次 tick 28；复活机制在窗内持续把 fault/halt 节点重启，驱动后续推进。
3. **首次填孔（first hole fill）？是。** tick 219，目标 uid1，m 92→91，来源 uid0 `WRITE`(op2)@pc10。随后 92 次单格填满至 m=0（tick 8131）。
4. **生产（birth）？是，但仅限第一代。** 全窗 **BIRTH = 2**：uid1（tick8132）、uid2（tick11586），均 gen1、父 uid0，且两子程序载荷**逐 trit 相同**（44 trit 一致）。**无孙代（gen2）出生**：uid3 由 uid2 于 tick18669 `ALLOC` 建出后，其 92 孔**全窗未获任何 WRITE**，m 恒为 92。
5. **主要实际阻断环节**：gen2 生产阻断在**父代填子步**——父 uid2 `ALLOC` 建 uid3 后即 `HALT`（终点 halt=True），未对 uid3 写入任一孔；窗内对 uid2 的 16 次复活未产生对 uid3 的 WRITE。两子（uid1/uid2）均以 `HALT`（pc=9）终止，孙代因此冻结于空白 pending。基因级「可持续第二/三代」未达。

## 4. 证书 A / L / S（首合法 pending 固定目标 uid=1，s=1）

选择规则（预注册、数据驱动）：最早出现、live=False、有孔、父存在且 `p.child==uid` 的 pending → 固定 **uid1，首次出现边界 s=1**。

| 量 | 实测 |
|---|---|
| s=1：m / A / L / S | **92 / 19999 / 184 / +19815** |
| 全窗 A 范围 | 11867 .. 19999 |
| 全窗 L 范围 | 1 .. 184 |
| 全窗 S 范围 | 11866 .. 19815 |
| S<0（期限不可出生）出现 | **否（从未）** |
| 实际结局 | uid1 于 tick8132 满填、BIRTH，落在 s+A 内 |

**结论**：`S≥0` 全程 → **不是 B 负证**；本实例是§35（S=−165、零出生）的**正面对照**：S≫0 且确实出生。无反证（`period_not_birthable` 从未成立，`counterexample` 未触发）。

## 5. V（实测槽）与 U（未来超近似）分账

**V = 本运行原生 trace/账本实测的父槽实际结果**（tick 级，uid0 视角）：

| 类 | 计数 |
|---|---|
| op0 ALLOC | 7877 |
| op1 READ | 1246 |
| op2 WRITE | 2546 |
| op4 SEAL | 3414 |
| op6 TEST/LOAD | 69 |
| op3 NEXT / op5 HALT / op7 branch / op8 jump | 0 / 0 / 0 / 0（见注）|
| 父已删除(absent) | 1332 拍 |
| live 未执行(dormant：fault/halt/越界) | 3514 拍 |
| C5.reuse 复用 | 2210 拍 |
| 复活当拍(revival) | 14 拍 |

注：`HALT`(op5) 于删除拍被归类为 `absent`（行内 `u0_present==0` 优先归 absent），故 op5 计数为 0 而节点可见 halt=True 与 `RECLAIM` 事件；这是 V 账本在「删除拍」的已知归类边界，不影响事件层证据。

**U = 未来超近似：本轮不计算、不宣称。** 有限观察 V 不能充当全未来 U；「349 次程序改写 / 2 次出生 / 孙代 0」只裁定**本单一默认环境这一条实际历史**，不是默认机器的普遍可达性、不是第 9 阶自然积累。

## 6. 可证实 vs 需后续验证

- **可证实（本运行实测、可复核）**：程序区确实被门改写了 349 次；复活 67 次；首次填孔/满填/BIRTH 的 tick 与来源操作；两子程序载荷逐 trit 相同；gen2 uid3 全窗 92 孔零填；uid0 经 RECLAIM（非 TTL）离开；零 TTL 删除；29 个 checkpoint 全部 `verify_checkpoint` 通过。
- **仅候选 / 需后续数学或因果验证（本轮不宣称）**：
  - 门改写「导致」程序可执行化、复活「导致」推进、某次 WRITE「贡献」于出生——**时序相关不等于因果**，未做干预/反事实，仅列候选。
  - 孙代为何冻结（父 HALT 的确切触发指令/是否可复活继续填）需 B/C/D 定向研究；本行不对机制归因。
  - 子程序 44-trit 的算子分解（`WRITE/SEAL/ALLOC/NEXT/READ` 混合）为观察描述，其功能语义需另行验证。
  - V→U：有限窗是否能外推到更长预算，本轮不计算。

## 7. 证据文件

| 文件 | 内容 |
|---|---|
| `PROTOCOL.md` / `precheck.md` / `run_reachability_default.py` | 运行前冻结协议、零拍预检、运行脚本（单独 commit `585c27d`）|
| `source_verify.json` | 镜像 119 原字节 + MRO + step_fn + profile + tape 实测 |
| `input_tape.txt` | 完整 tape（60000 标量，SHA `a4ee9d15…`）|
| `logs/run.log` | 开工 HEAD、cmd、stdout/stderr、退出码 0 |
| `ledger_ticks.json` | 逐拍紧凑账本（20001 行，header 20 列）|
| `ledger_events.json` | 事件 / 门写（含 old/new/program_before/after）/ 复活 / 填孔明细 |
| `certificates_summary.json` | 汇总 + 里程碑 checkpoint SHA + 节点终态 + V 账 |
| `checkpoints/` | 29 个完整 checkpoint（s0、首 pending/fault/程序改写/复活/填孔/满填/出生、每 1000 拍、终点），全部 verify 通过 |
| `SHA256SUMS` | 本目录证据清单 |
| `REPRODUCE.md` | 可复算命令 |

## 8. 界限（不宣称）

- 属**人为选定单一默认环境/参数（capacity3/ttl20000）**的一次原生历史观察，**不是**开放进化，**不是**第 9 阶自然积累证据。
- 第 8 阶局部阳性保持、第 9 阶未通过、第 10 阶未证；未证 §4 正证。
- 2 次 BIRTH 只证明「本窗出现生产」，**不证明可持续繁殖/孙代/共同保持**（gen2 实测 0）。
- 未把时序相关当因果；未把有限 V 当 U。
- 若工具/环境不可执行即记录真实阻塞，未虚构实测（本运行正常完成，无阻塞）。

## 9. 下一角色继承

- **A（科研经理）**：据本 RESULT 决定是否需 C/B/D 最小研究；是否就「gen2 填子阻断」定向核验。本运行**未**改 CURRENT/HANDOFF。
- **D（独立审计）**：可复核 (i) 29 checkpoint verify；(ii) `removed=[]` 与 RECLAIM@18669 的对应；(iii) 92 次填孔、两次 BIRTH 载荷相同、uid3 恒 92 孔；(iv) 349 程序写/474 内容写/500 同值 与门 old/new 明细一致；(v) `S≥0` 全窗无负证。
- 本运行**未**声明 8/9/10 阶任何科学结论；仅一次有界默认参数原生历史观察 + 有效槽 V 台账。
