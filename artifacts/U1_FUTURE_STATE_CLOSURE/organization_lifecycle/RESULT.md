# §45 原生全机组织生命周期前瞻观察 — RESULT（2026-12-09）

- **角色**：Codex（有限工程计算；不改冻结物理，不做科学裁决，不动 CURRENT/HANDOFF，不改 B/C/D 报告或原始证据，不合并 PR）。
- **授权**：`decisions/U1_FUTURE_STATE_CLOSURE.md` §45（A）。
- **研究问题**：创始人（uid0）退出之后，整机能否**自主维持/重构加工组织与实际功能**？
- **性质**：A 新授权的一次**前瞻全机观察**（非 §37/§42 窗口重跑或延窗）；**不是**寻找出生，**不证明**任意后缀可达性或永久不育；只记录本固定输入下实际发生的组织/生产/终止事实，**不由共同出现断言因果**。
- **预注册锚点**：协议 + 脚本 + 零拍预检单独提交 `e8c3697e394f32ba758f3cd6fd29f3c225860c2d`，回读 remote HEAD 一致（本地==origin==`e8c3697`）后方执行；实测开工 HEAD 写入 `replay_summary.json::precheck_anchor_head = e8c3697…`。**协议与产物分两次提交。**
- **执行**：一次 restore（原 `checkpoint_s20001.json`）+ 前瞻重放 **11586 步**（tick 20001..31586 含），到 **31587 边界无 live 吸收态**正常结束（`status=COMPLETED_NO_LIVE`，`stopped_reason=no_live_before_tick_31587`，驻留 `step_calls=11586` ≤ 预算 39999），退出码 0。无异常、无 TTL 之外的删节点、无反证停止。
- **物理改动**：无。只读 `asm_core.bootstrap.BootstrapPool` 与既有 `checkpoint`/trace/events 接口；不改输入/TTL/预算/节点/程序/调度/物理。

## 1. 零拍预检（不推进历史，全 PASS；详见 `precheck.md` / `source_verify.json`）

| 检查 | 结果 |
|---|---|
| 权威镜像 `bases/U1/G14J_mirror.sha256` | 119 条；present 119、absent 0、mismatch 0 |
| 实际 MRO vs `EXPECTED_MRO` | 15 项逐项相等 |
| step_fn / profile | `asm_core._bootstrap.state.candidate_step`；`historical-bootstrap-path-b`、input_law=historical、reference=False、defaults=True、scheduler=uid（seed 960096）|
| capacity / ttl / budget | 3 / 20000 / 60000 |
| tape | 60000 标量 / 180000 UTF-8 字节 / SHA `a4ee9d15…c86948`（== 默认生成）|
| 原 s20001 | 外 SHA `18c376c0…5635d0`、内 SHA `ff0a19ab…53bf37`、next_tick 20001、36342704 字节 |
| **restore+recapture 等价（不调用 step）** | recapture payload 除 `run_id` 外与原件逐项相等；换回原 run_id 后 canonical SHA == 原内 `ff0a19ab…`（PASS）|
| **起点节点态 match §45** | uid0 已去；uid1/uid2 live+halt；uid3 pending（92 孔、parent=2、born=18669）|

静态 20/20 PASS，restore+recapture 等价 PASS，**不触发零拍 BLOCKER**。

## 2. 实际执行与终止（逐拍账本见 `ledger_ticks.json` / `ledger_nodes.json` / `ledger_events.json` / `gate_candidates.json`）

一次 restore 进入 tick20001 边界，前瞻重放 **11586 步**（tick 20001..31586 含），无 live 后于 **31587 边界**终止（不执行 31587），退出码 0。

| 里程碑 | 实测 |
|---|---|
| 起点 s20001 | 节点 {1,2,3}；uid1/uid2 live+halt；uid3 pending 92 孔；n_live=2 |
| **首次复活** | tick **20124**，uid2（was_halt），首个执行 op=5(HALT)——复活后立即自 HALT；首个 checkpoint s20125 |
| uid1 TTL 实测 | **28132**（born 8132+20000）；present 3→2、n_live 2→1 |
| uid2 TTL 实测 | **31586**（born 11586+20000）；present 2→1、n_live 1→0 |
| **终止 s31587** | 无 live（uid3 pending live=False 不算 live），`COMPLETED_NO_LIVE` |

## 3. 目标窗实测摘要（`replay_summary.json::post`）

| 量 | 实测 |
|---|---|
| trace op 分布（op0/1/2/4/5/6）| ALLOC **2144** / READ 280 / WRITE **985** / SEAL **980** / HALT 132 / LOAD 45 |
| flow op 分布（op3/7/8）| NEXT **1042** / JUMP **986** / BRANCH **1121** |
| **复活**（`revivals`）| **160**（uid2 **106** / uid1 **54**；was_halt 133、was_fault 27）；均由门对程序区的有效改写触发 |
| 门记录（`generic_writes`，DIRECT）| **765**（changed **517** / same 248）；程序区改写 **253**、内容区 **264** |
| 保护拒写（`blocks`）| **0**（无新验证对 → 无新 lease）|
| 有效程序区子写（`provenance`）| **213**（uid2→uid3 **202**、uid2/uid1 自写 11）；实际改动 51 |
| SEAL 软失败（`soft_events`，含 SEAL 失败）| **1053** |
| 事件 ALLOC / BIRTH / RECLAIM / RESEAL | **0 / 0 / 0 / 0** |
| 新验证对（`validated_new_pairs`）| **0**（`validated` 恒为起点继承的 2 对，窗内不新增）|
| ALLOC 尝试处置 | 2144 次全部无新节点：uid1 满容量拒绝、uid2 命中持久化 pending 子复用（见 §5）|
| TTL 移除 | uid1 @28132、uid2 @31586；uid3 未到 38669，终点仍在场（pending）|

## 4. 独立门候选完备性（不改动力学；每拍重建拍前 48 格门前像）

对每个存活节点，用冻结纯 `step_fn(·, tape[t])` 作用于**已认证的拍前 48 格**独立派生门前景：`digest=sha256(bytes(post48))`；触发 ⟺ `int(digest[:8])%27==0`；`addr=digest[8:16]%92`；`val=digest[16:24]%3`。逐条与原生 `generic_writes`/`blocks` 比对（`gate_candidates.json`，DERIVED）：

- 候选 **19718** 条：untriggered **18951**、changed **517**、same **248**、ttl_removed **2**；**mismatch / trigger_missing / phantom_trigger / veto_mismatch 全 0**。
- 触发侧恰计数：517+248 = **765** == DIRECT `generic_writes` 总数；拒写 0 == `blocks`。`gate_input_sha`/`address`/`old`/`new`/`changed`/`program_before` 逐条一致。
- 结论：**门触发与写入在每一拍被独立重建并逐条吻合**（`MutationRevivalPool.instruction_order` 对所有 live 节点含 halt/fault 调门，故候选覆盖全部 live 存活节点）。

## 5. 实际生命周期事实（只记录，不声称因果）

- **组织再点火 = 是（限域）**：起点的两个 halted 子节点（uid1/uid2）在窗内被分布式门对**程序区**的有效改写反复**复活 160 次**（uid2 106、uid1 54；首复活 tick 20124）。复活后立即执行（多次首 op 即 HALT，随即再被门改写-复活），整窗维持了真实执行（trace 4566、flow 3149 条）。
- **对 pending 孙代 uid3 的真实构造 = 是（未完）**：uid2 经程序区子写（`provenance` 202 条 + 内容区子写）把 uid3 的孔从 **92** 降到 **3**（自 tick **28440** 起稳定在 3 孔并维持 3147 拍）；uid3 的 state48 亦被演化填充为有意义图案。
- **构造为何不完 = 结构性缺口**：uid3 剩余的 **3 个孔（地址 31=state、68 与 87=program）从未被指针访问/写入**（provenance 覆盖 48..91 除 68、87；state 31 亦被跳过）。SEAL 要求 92 格全非 None，故 **SEAL 尝试 980 次全部软失败**（child 有 None → fault → soft 恢复），**不产生 BIRTH**。
- **繁殖尝试为何不成立**：ALLOC 尝试 2144 次全在 3 节点在场期（tick 20641..26926）：uid1（无子）受容量 3 满拒绝；uid2（已有 pending 子 uid3）命中持久化复用（`reused`）而非新建。**uid1 于 28132 移除、容量腾出后（28132..31586），实测 ALLOC 尝试 = 0**——演化后的执行不再取 ALLOC，未再尝试繁殖。
- **实际功能闭环 = 否**：窗内 **0 BIRTH、0 新验证对、0 新合法事务**；门因无新 lease 从未拒写（blocks=0）。
- **终点态 = 吸收**：uid2 @31586 TTL 移除后仅剩 uid3（pending、3 孔、parent 已去），**无法再被 SEAL**，进入 **no-live 吸收态**（n_live=0，n_present=1），于 31587 终止。uid3 若续存将直到其自身 TTL（38669），但在本模型停止口径下已成 3 孔滞留胚。

## 6. 检查点封存（`checkpoints/`，完整 payload，均 verify PASS）

| 边界 | 内 payload SHA | 文件字节 | 说明 |
|---|---|---|---|
| s20001 | `13f8469e…` | 36342706 | 起点恢复核验 recapture（run_id=organization-lifecycle-bounded；换回原 run_id 后 == 原内 `ff0a19ab…`）|
| s20125 | `dca5c499…` | 36350898 | 首次复活（tick20124）后边界 |
| s31587 | `259cb775…` | 45754411 | 终止边界（无 live，uid3 3 孔 pending）|

（无 first_birth / first_validated_pair 检查点——对应事件本窗未发生。）

## 7. 判据汇总

- 执行：`steps_within_budget(11586≤39999)`、`reached_no_live`、`terminal_boundary_31587` 成立；退出码 0。
- 不变量 **I1–I6 全 PASS，`invariant_violations=[]`**：I1 游标逐拍 +1；I2 配置不变；I3 门候选 19718 条全一致（§4）；I4 单执行槽；I5 事件结构（本窗无 ALLOC/BIRTH/RECLAIM 事件，平凡成立）；I6 TTL 精确（removed 2 条：uid1@28132、uid2@31586）。
- 门：DIRECT `generic_writes` 765 == DERIVED 触发 765；`blocks` 0 == DERIVED 拒写 0。

## 8. 可证实 vs 不宣称

**可证实（本运行实测、可复核）**：从原 s20001 恢复的一次前瞻历史；uid1/uid2 被门反复**复活 160 次**（首 20124）；uid2 对 pending 孙代 uid3 做出 202 条程序区子写，把孔 92→**3**（28440 起稳定），**980 次 SEAL 全软失败**、0 BIRTH；ALLOC 尝试 2144 次全不新建（容量拒绝 + pending 复用），uid1 移除后 0 次 ALLOC；无新验证对（恒 2 对，继承）；TTL **实测** uid1 28132、uid2 31586；无 live 吸收态于 **31587** 终止；门候选 DERIVED 与 DIRECT 逐条吻合、0 失配；3 个完整 checkpoint。

**不宣称**：本结果是**单一默认参数、固定输入、同一自然历史**从 s20001 的一次观察；**不是**开放进化，**不是**第 9 阶自然积累证据；不证任意后缀/更长窗/其他输入的可达性或不可育，不把时序相关当因果；"复活/构造"是门（基座物理）在本窗的实际作用，不作机制普遍性断言。

## 9. 证据文件

| 文件 | 内容 |
|---|---|
| `PROTOCOL.md` / `precheck.md` / `run_organization_lifecycle.py` / `source_verify.json` | 冻结协议、零拍预检、复算程序、静态+restore 等价实测（预注册 commit `e8c3697`）|
| `checkpoints/` | 完整 checkpoint s20001 / s20125 / s31587 |
| `ledger_ticks.json` | 11586 行逐拍全机摘要（21 列）|
| `ledger_nodes.json` | 逐拍每在场节点紧凑行（15 列）|
| `ledger_events.json` | trace/flow/soft/provenance/copy_checks/validated/blocks/gw/revivals/events/removed/selfwrites/leases/reg_source/alloc_band 增量明细 |
| `gate_candidates.json` | 19718 条 DERIVED 门候选（含 outcome/字段）|
| `replay_summary.json` | 汇总 + 研究事实 + 不变量 + 里程碑 + 终点态 |
| `logs/RUN.log` | 开工 HEAD、cmd、stdout、退出码 0 |
| `SHA256SUMS` / `REPRODUCE.md` | 证据清单 / 可复算命令 |
