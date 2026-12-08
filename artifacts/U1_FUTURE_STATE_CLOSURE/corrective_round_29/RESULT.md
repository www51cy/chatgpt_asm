# corrective_round_29 — 定向补证 RESULT（decisions §29，2026-12-08）

- **任务**：A §29「接受 D 审计并授权一次有界定向工程修正运行」。
- **角色**：Codex（有限工程计算；不改冻结物理，不做科学裁决，不动 C 权威 JSON，不动 B）。
- **输入 HEAD**：`d2283964d3d67eb11a2273f0ea5ef3adaac42c6c`（§29 裁定）。
- **受审工程基线**：`4d073ec5e94fca40a5324042df6496dd1f0dc57a`（引入 `incremental_checkpoint.py` 多组缺陷的接口提交）。
- **D 审计锚点**：`1d43a65e0c8c0f6eed044f1dfe57eec86192540c` / blob `5e86161ee69cc83c2957155f8b8f5d4d23a00e5f`。
- **旧证据**：根目录 11 项（RUN.md、HANDOFF.md、SHA256SUMS、4 个 json/log、negatives/5、tests/1）**原样保留**；本目录仅新增证据。
- **未改动**：`CURRENT.md`、`HANDOFF.md`、`science/U1_PHASE_STATE_CONTRACT.json`、B/C 权威件、冻结物理。

## 源码身份（冻结、固定）

| 项 | 值 |
|---|---|
| Python | 3.13.5 |
| 基座 profile | `U1/G14-J/historical-bootstrap-path-b`（`profile_record` 见各 log） |
| 源码 pin | `510d1520f` |
| 初始态 | `"0"*48` + 44 零程序 |
| 引擎 MRO | BootstrapPool→DataflowLease→LocalFlow→ExplorationEntry→CompletionEntry→CyclicConstruction→ValidatedCopyLeases→TraceCombined→CombinedPool→MutationRevival→DistributedGate→Gated→Fair→Pool（P1(b)/P1(d) log 完整记录） |
| 历史法则 | `asm_core._bootstrap.law`（`sigma=(n mod 3^7, b)`，MODULUS 2187） |
| 合法输入带 | P1(c) `甲乙丙丁甲乙` sha256 `2b6c3095f9988ccb2d7fcef6f246d9f648ae1e479cc6feaa42f0af01a577e210`；P1(d) `甲乙丙` sha256 `2f4be7790292444c5c8c79462d208fa139dba32b55f63b6db4130a4f009deec2`（合成固定带，不作自然输入搜索/历史重放） |

## 命令与退出码（全部实跑）

| 项 | 命令（PYTHONPATH 见括号） | 退出码 | 证据 log |
|---|---|---|---|
| P0 多组复现（修复前） | `p0_repro_multi_group.py`（`engineering/interfaces`，对 4d073ec 旧 `_segment_row_stats`） | 0 | `logs/p0_repro_prefix.log`：**REJECTED**「delta segment mixes tick groups」 |
| P0 多组复现（修复后） | 同上，当前树 | 0 | `logs/p0_repro_postfix.log`：**ACCEPTED** `next_tick=11` |
| P0 矩阵 12 例 | `run_p0_cases.py`（`bases/U1/G14J/source:engineering/interfaces`） | **0**（12/12 ok） | `logs/p0_matrix.log` |
| P0 单测 8 例 | `python3 -m unittest test_incremental_checkpoint`（`engineering/interfaces`） | **0**（Ran 8, OK） | `logs/full_battery.log` |
| P1(a) 输入类 | `p1_local_ref_local.py`（`bases/U1/G14J/source`） | **0**（PASS；local 4 / ref_local 4 调） | `logs/p1_local_ref_local.log` |
| P1(b) WRITE/SEAL/父写 | `p1_writeseal_fixture.py`（`bases/U1/G14J/source`） | **0**（A/B/C 全 PASS；11 步） | `logs/p1_writeseal.log` |
| P1(c) TTL 删除后恢复 | `p1_ttl_after_restore.py`（`bases/U1/G14J/source:engineering/interfaces`） | **0**（PASS；8 步） | `logs/p1_ttl_after_restore.log` |
| P1(d) 逐相位拒绝 | `p1_phase_refusal.py`（`bases/U1/G14J/source:engineering/interfaces`） | **0**（PASS；8 检查全真；4 步） | `logs/p1_phase_refusal.log` |
| P1(e) 静态校验器 | `python3 -m unittest test_u1_phase_contract_validate`（`engineering/interfaces`） | **0**（Ran 14, OK） | `logs/full_battery.log` |
| P1(e) 真实契约校验 | `u1_phase_contract_validate.py --contract science/... --root .` | **0**（CONDITIONAL_OPEN，8 OPEN） | `logs/validator_strengthened.json` / `.summary` |

## 预算（预检 → 实际，硬门禁）

- 新独立预算：真实机器步累计 ≤2000、单实例 ≤400；local/ref_local ≤10000 另计；MiniPool 另计。旧违规（已知≥44377 拍）**不追认、不覆盖**。
- 每真实机器脚本内置 `StepBudget(max_total=2000, max_instance=400)`，超限抛 `BudgetExceeded` 并标 `BUDGET_STOP`、封存部分结果。
- **实际机器步 = 23**：P1(b) 11（A 5/B 3/C 3）+ P1(c) 8（源 6/目标 2）+ P1(d) 4。单实例最大 6。远低于上限。
- local/ref_local 调用 = 8（≤10000）。MiniPool 0 机器拍。禁止项（canonical verifier/全量 discover/长程重放/自然输入搜索/反事实/物理改动）均未触发。

## P0 — 多组增量段误拒：复现 + 最小修复 + 矩阵

**根因**：旧 `_segment_row_stats` 记忆首行的 `(from,to)`，一旦后续行组不同即抛「mixes tick groups」。但 `IncrementalCheckpointWriter`（`checkpoint_every=N`）本就把 N 个逐拍 diff 组合并进同一段文件，合法多组被误判为损坏。

**最小修复**（`engineering/interfaces/incremental_checkpoint.py::_segment_row_stats`）：逐行解析，允许组切换，但校验（a）组内 ordinal 从 0 连续；（b）相邻组前向连续（`pair[0]==current[1]`）；（c）每组 `to>from`；（d）非空；返回 `((首from, 末to), 行数)`。**保留** schema、SHA、run_id、选中 checkpoint、最终边界等全部原有交叉校验（未削弱）。

**矩阵 12/12**（`logs/p0_matrix.log`）：
- 正例 2：`pos_multi_group_from_start` / `_from_middle` → ACCEPTED，且 `verify_checkpoint(rebuilt)==verify_checkpoint(full)`（从 start 与从 middle 恢复均重建完整 payload）。
- 单组原始负例 4（N1–N4）：各自记录**实际** `ValueError` 文案——`neg_single_run_id`→「run_id does not match…」；`neg_single_interior_endpoint`→「endpoints disagree」；`neg_single_segment_rows`→「row count disagrees」；`neg_single_final_boundary`→「endpoints disagree」。
- 恶意多组负例 6（**均重算段文件 SHA 写入 manifest**，故拒绝来自结构/元数据守卫，非外层 hash）：`mal_group_gap`/`mal_group_overlap`→「not forward-contiguous」；`mal_ordinal`→「ordinals are not contiguous」；`mal_rows_manifest`→「row count disagrees」（文件 SHA 保持完整）；`mal_endpoint_file`→「endpoints disagree」；`mal_run_id_file`→「run identity mismatch」。每例记录 `sha_matches_after_tamper=true`。
- **N4 说明**：`neg_single_final_boundary` 实际由更早的「endpoints disagree」守卫拦截，未抵达最后重建边界分支——**不声称该分支被覆盖**。
- **后缀语义**：`replay_from_manifest(checkpoint_index=k)` 校验选中 checkpoint 之后的后缀（非全历史认证）。

## P1(a) — historical local/ref_local 输入类（`logs/p1_local_ref_local.log`）

固定 `c=[0,1,2,1,0,2,1]`、`w=[1,2,0,1,2,0,1]`，真实字符：
- **见证（同 residue、异 b → 输出不同）**：U+0003（residue 3, b=8）vs U+0100（residue 3, b=16），`output_differs=true` ⇒ residue 单独**不**充分，契约须携 `bit_len`。
- **对照（同 `(residue,b)`、异字符 → 输出相同）**：U+0080 vs U+04D6（均 residue 1678, b=16），`output_equal=true` ⇒ `(residue,b)` 等价类确实可互换。
- local/ref_local 对每个评测字符一致（转写守卫）。保存 codepoint/UTF-8/sigma/c/w/双输出。**PASS**。

## P1(b) — WRITE/SEAL/出生后父写结构 fixture（`logs/p1_writeseal.log`，ENGINEERING_FIXTURE）

- **A 写/封/后继**：手搭父程序 SEAL 注入的全填非 live 子，父在出生后自写、并写子。诚实发现：**中途封存的子在同 tick 不执行**——`instruction_order` 在任何指令前快照且排除尚未 live 的节点，后继在**下一 tick**首执行（`same_tick=false, next_tick=true`）；子自写落到 `mem[5]`，父自写记于 `selfwrites_all`（tick2），父→子写记于 `provenance`（recipient=1, tick3）。子由 fixture 全填注入 ⇒ 自然可达性 **UNPROVEN**。
- **B 槽守卫**：admission 守卫为 `len(nodes) >= capacity`（容量 3，达到即拒）。`max_nodes` 是 `max(max_nodes,len(nodes))` 高水位，**不**门控分配。轨迹实测 `denials=3, successes=1, max_nodes==峰值`。
- **C 复用旁路**：对已有 pending 未封子的节点再 ALLOC 被 `CombinedPool` 截为 C5.reuse（pc 前进、`reused+1`、**不建节点、不查容量**），故陌生重复-ALLOC 探针永不入拒绝分支。`reused=1, denials=0, len=2`。

## P1(c) — TTL 删除后独立捕获/恢复再续（`logs/p1_ttl_after_restore.log`，ENGINEERING_FIXTURE）

`ttl=3`：founder uid0（born0）于 **tick3 被 TTL 删除**（`removed=(3,0,0,1,1)`），注入的 uid1（born2）存活并继续执行 ⇒ tick3 边界是**真实删除之后**且非平凡。在该边界 `next_tick=4` 捕获 → 独立恢复到全新同配池 → 源与目标均续跑 t4、t5。**全态比较方法**（显式 dict：`next_tick, events, removed, selfwrites_all, provenance, active_steps, max_nodes, nextid, denials, faults, reused, allocation_attempts` + 每节点 `mem,born,live,pc,ptr,reg,halt,fault,gen,parent,child`）：边界恢复全态相等、续跑后全态相等；最终 checkpoint payload SHA 亦相等。续跑含 t5 对 uid1 的第二次 TTL 删除。**PASS**。自然可达性 UNPROVEN（晚出生幸存者由 fixture 注入）。

## P1(d) — 逐 (tick,phase) 拒绝记录（`logs/p1_phase_refusal.log`，ENGINEERING_FIXTURE）

记录每相位实际操作的真实结果（异常类型+文案），非声称单一守卫：

| 相位 | 操作 | 实际结果 |
|---|---|---|
| fresh_before_first_tick | capture | **成功**（sha 记录） |
| mid_tick（`_stepping=True` 注入） | capture | `RuntimeError: cannot checkpoint during a tick` |
| mid_tick（同上） | step | `RuntimeError: cannot step while a tick is in progress` |
| post_step（step0 返回后） | capture | **成功**（post-step 捕获），restore 全态相等 |
| after_run（run() 后 `_ran=True`） | capture | `RuntimeError: cannot checkpoint a pool after run() or a failed tick` |
| after_run | step | `RuntimeError: cannot step a pool after run() or a failed tick` |
| after_failed_tick（真实 `_step` 异常，注入 None 态） | step | `TypeError: unsupported operand type(s) for %` 且 `_ran=True, next_tick=0` |
| after_failed_tick | capture | `RuntimeError: cannot checkpoint a pool after run() or a failed tick` |

覆盖 8/8 检查全真。记录实际 MRO / profile / tape SHA / 全态比较方法 / 缓存（`alloc_band` 已覆盖；`input_tape_sha256` 为 cached_property 部分覆盖；`rng`/`step_fn` 按身份恢复）/ 未覆盖（`_stepping` 瞬态标志、cached_property 物化时机、tick 内 scheduler RNG 抽样的帧内序列）。

## P1(e) — 静态校验器强化（`logs/validator_strengthened.*`，`engineering/interfaces/u1_phase_contract_validate.py`）

- `source_refs_complete`：字段引用缺 path/blob **不再 `continue`**，记 missing。
- `symbol_definitions_present`：由子串存在改为 **def/class 定义正则**（`\bdef NAME\s*\(`/`\bclass NAME\b`/`\bNAME\s*=`），杜绝字符串假阳性。
- `C0_local_input_class_is_residue_and_bitlen`：要求 residue **且** `b|bit_len`。
- `C6/C8 reads_old_max_nodes_and_len_nodes`：要求 `max_nodes` **且** `len(nodes)|len_nodes`。
- `C9_capture_guard_double_negation`：要求「not stepping」且「not ran」，拒绝「not stepping or ran」。
- `C9_delta_replay_checks_manifest_semantics`：经新增 `delta_evidence(root)` **绑定到实际测试证据**（生产守卫 token + `ManifestMetadataTamperTests` 多组回归），而非字面。
- 测试 `test_u1_phase_contract_validate.py` 重写为三层（真实契约结构 / 独立正误样本深拷贝变异 / `delta_evidence` 合成根），**不锁定旧 OPEN、不锁定旧 pin**；保留 41 阶矩阵与 C 未修订 OPEN。
- **真实契约结果**：`CONDITIONAL_OPEN`，41 阶，8 blocker，**8 OPEN**（`source_refs_identity` + C0.init/C0.local/C6.write/C6.live_child/C8.seal/C9.capture/C9.restore，均待 **C** 修订 JSON）；`C9_delta...` **PASS**。单测 14/14。

## 覆盖矩阵（§29 条目 → 证据）

| §29 要求 | 证据 | 状态 |
|---|---|---|
| P0 复现合法多组被拒 | `logs/p0_repro_prefix.log` | 已复现（REJECTED「mixes tick groups」） |
| P0 最小修复 `_segment_row_stats` + 保留原校验 | `interface_changes.diff`、`logs/p0_repro_postfix.log` | PASS（ACCEPTED next_tick=11） |
| P0 四单组负例实际文案 | `logs/p0_matrix.log` N1–N4 | PASS |
| P0 多组正例从 start/middle 恢复==full | `logs/p0_matrix.log` pos_* | PASS |
| P0 恶意 gap/overlap/ordinal/rows/endpoint/run_id（重算 SHA） | `logs/p0_matrix.log` mal_* | PASS（拒绝来自守卫） |
| P0 N4 最终边界确认（不谎报分支覆盖） | 本 RESULT「N4 说明」 | 已说明（被更早守卫拦截） |
| P1(a) 同 residue 异 b 见证 + 同类异字符对照 | `logs/p1_local_ref_local.log` | PASS |
| P1(b) WRITE/SEAL/父写 + 同 tick 后继 + max_nodes∧len 联合 + 槽守卫 | `logs/p1_writeseal.log` | PASS（ENGINEERING_FIXTURE；同 tick=否，下一 tick=是） |
| P1(c) TTL 删除后独立捕获/恢复再续 | `logs/p1_ttl_after_restore.log` | PASS |
| P1(d) 逐 (tick,phase) 拒绝 + MRO/profile/tape/全态/缓存/未覆盖 | `logs/p1_phase_refusal.log` | PASS |
| P1(e) 静态校验器强化 + 正负样本 | `logs/validator_strengthened.*`、`logs/full_battery.log` | PASS（14/14）；真实契约 8 OPEN 待 C |

## 证据边界 / 未覆盖（诚实标注）

- 所有真实机器 fixture 均 **ENGINEERING_FIXTURE**：不主张自然可达性；P1(b)/P1(c) 的子/幸存者由 fixture 注入，`natural_reachability=UNPROVEN`。
- 不主张物理或机制层面的新自然事实；不构成对 P1 冻结引擎的任何改动（引擎文件未触碰）。
- 静态校验器**仅结构校验**，非语义完备性证明；8 项 OPEN 属 **C** 修订 JSON 的范围，本运行**不**改 C 权威件。
- 预留未覆盖项见 P1(d) log 的 `uncovered` 字段；P0 的最终边界分支（N4）未被独立触发。
- 旧预算违规（≥44377 拍）不追认、不被本新预算覆盖。

## 下一角色继承

- **A（科研经理）**：读取本 RESULT 与各 log，据以裁决 P0 修复是否收口、P1 补证是否满足 §29 验收；更新 CURRENT/HANDOFF（本运行未改）。
- **C（科学/契约）**：修订 `science/U1_PHASE_STATE_CONTRACT.json` 以消解 8 项 OPEN（C0.init/C0.local/C6.write/C6.live_child/C8.seal/C9.capture/C9.restore + source_refs_identity）；`C9.delta` 已由工程证据支撑 PASS。
- **D（独立审计）**：对本子目录证据做独立复算；注意 P0 的 N4 分支未独立命中、P1(b)/(c) 为注入 fixture。
- 本运行**未**声明 8/9/10 阶任何新科学结论；P0/P1 均为有界工程补证。
