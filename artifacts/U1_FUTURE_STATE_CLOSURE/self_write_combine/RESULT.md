# §62 SELF-WRITE-COMBINE — Codex 候选工程验证（READY_FOR_D）

角色：Codex（`artifacts/` 内有界工程计算）。本窗口**只做候选工程实现 + 工程验证 + 源身份/基线身份登记**；未改冻结物理/基座、未改候选公式、未改自然实验条件、未改 `CURRENT.md`/`HANDOFF.md`、未合并 PR、**未运行 §62 的自然比较**（那被 D 准入门控）。
读取基线 HEAD：`ad79965`（`engineering/e1-e2-u1-matrix-contract`）。
证据等级：FACT（本地实跑/账本）/BOUNDARY（未越权）。工程验证与受 D 门控的 §62 单次自然比较严格分账。

---

## 1. 候选身份与“非原生基座”

| 项 | 值 |
|---|---|
| 候选类 | `engineering.candidates.u1_self_write_combine:SelfWriteCombinePool(BootstrapPool)` |
| 候选 profile | `U1/G14-J/self-write-combine-v1` |
| parent_profile | `historical-bootstrap-path-b` |
| configuration_matches_defaults | `False`（明确非默认基座） |
| 单一改动 | 仅原始 op2/raw_arg7（`0221`，self 别名）成功自写时，存储值由 `reg` 改为 `(old+reg)%3`，`old` 为该地址实际旧三态；其余 80 原始词、全部非目标路径原样继承 |
| 原生注册表 | `{"L567/D222/G1-C4", "U1/G14-J/historical-bootstrap-path-b"}`——**候选不在其中**；原生 U1 仍可 `resolve_profile` 成功 |
| 实际 MRO | `SelfWriteCombinePool → BootstrapPool → DataflowLeasePool → LocalFlowPool → ExplorationEntryPool → CompletionEntryPool → CyclicConstructionPool → ValidatedCopyLeases → TraceCombined → CombinedPool → MutationRevivalPool → DistributedGatePool → GatedPool → FairPool → Pool → object` |

结论（FACT）：候选是独立 profile、未冒充为原生基座；原生 U1 解析未受影响；引擎/状态律/ISA/门/调度/账本类全部真实继承，未重开发平台。

---

## 2. 写入点实现（无越权捷径）

候选仅在 `_instr_loop` 中对**真实合法的 raw7 self 写**做最小拦截（与 §60 op8 相同的最小覆写模式），在真实写入点：

- 前置只读判定（非 fetch、无副作用）：`op==2 and raw_arg==7 and ptr<len(mem) and reg is not None`；
- 命中才 `_fetch_code` 一次（真实 fetch，租约更新为幂等集合并，与原生 3 次 fetch 的终态 `leases` 相同）；
- 在真实写点按原生 op2/self 账本逐项复现：`active_steps`、`selfwrites_all`、`provenance`（ptr≥48）、`pc+=1`、`TraceCombined.observe` 的 `copy_checks`/`trace`、`ValidatedCopyLeases` 的 `validated`/`checked` 消费——**唯一差异是写入值**。
- 非目标 uid 一律 `super()._instr_loop(t,[uid])` 原样下沉。

未做（合规边界）：不临时篡改 `reg`、不伪造来源、不写后回改节点/账本、不改冻结源码。`reg_source` 取真实来源，仅作来源记录；self 写 `writer==recipient`，故**不新增 validated 规则**、不标成跨 UID 复制。`combine_writes` 为纯观察账本（动力学从不读回），字段含原始字、旧目标、入口 reg/真实来源、计算后值、目标 UID、ptr、pc、tick（满足 HANDOFF §62 "记录原始字/旧目标/入口 reg/真实来源/计算后值/目标/时序"）。

结论（FACT）：改动干净隔离在单指令写入点；非目标路径与原生逐字节一致（见 §5）。

---

## 3. 同一类 checkpoint 恢复 + 交叉类型拒绝；CSV 矩阵

- 候选 checkpoint 捕获→写入→读回→restore：`roundtrip_equal=True`。
- 捕获后两实例继续同步步进到 tick 5，每步 checkpoint 全等：`continue_equal=True`。
- 用**候选** checkpoint 去 restore `BootstrapPool`：被拒（class/MRO mismatch）：`base_rejects_candidate_checkpoint=True`。
- 既有 `state_matrix`: `capture_node_tables → write_table(MEMORY_FIELDS) → read_memory_csv`，与 `tuple(nodes[u].mem)` 逐节点相等：`match=True`（uids `[0,1]`）。

结论（FACT）：候选走既有 checkpoint / 矩阵 / CSV 接口，无私有格式；不同类不可串用。

---

## 4. 原始事件/账本可读性（工程 smoke，NOT §62 科学比较）

- 在**冻结比较输入前 8 个字符**上实例化候选跑 8 tick（仅内存；工程 smoke，非科学比较）。
- 全账本流均存在且可序列化（`events, trace, flow_events, provenance, copy_checks, generic_writes, soft_events, branches, blocks, validated, selfwrites_all, removed, reg_source, active_steps, leases, entries, exploration_entries, revivals, wraps, full_snapshots` + 候选观察账 `combine_writes`）：`readable=True`。
- 该 8-tick 段 births=0、combine_writes=0：因冻结初态程序为全 0，前 8 tick 内无 `0221` 被执行——**仅诊断，不构成自然机制证据**；组合语义由 §2/§5 的单槽与短步测试证明，自然是否产生/调用 raw7 归 §62 科学比较（D 准入后）。

结论（FACT，限域）：账本接口可读；短窗出生/组合数为 0 不作结论。

---

## 5. 非干扰 / 忠实重放证明（候选机制不改非目标物理）

方法：把候选的 `write_value` 在 harness 局部强制回基座公式 `lambda raw_arg, old, reg: reg`，再逐项比较基座 vs 候选的**全部节点字段 + 每条共享账本**（`first_mismatch` 差异清单）：

- (a) 单指令真实 op2 写路径：4 组 (old,reg,ptr) fixture，分别为 content/program 目标——差异清单全空 `[[],[],[],[]]`。
- (b) 短多拍全程 `step()`（状态律 + 门 + 调度 + ISA）：3 tick，逐拍差异清单全空 `[[],[],[]]`。
- 真语义样例：`old=1, reg=2 → stored=(1+2)%3=0`（`real_value_example`）。

结论（FACT）：强制回 `reg` 时候选**逐字节复现冻结基座**（节点状态 + 所有共享账本），证明手工写点重放忠实；真候选与基座的唯一差异就是存储值。非目标路径、原生 fetch 次数/租约副作用、`active_steps`/soft failure/trace/selfwrites/provenance/checked 消费语义均一致。

---

## 6. 全 81 词静态映射 + 覆盖（21 测试全 PASS）

`PYTHONPATH=mathematics:engineering/interfaces:bases/U1/G14J/source python3 -B -m unittest -v engineering.candidates.test_self_write_combine_pool` → **21 tests OK**。

- 继承 A 的 6 纯代数测试（`AlgebraTests` 直接 `from test_self_write_combine import ...`）。
- 全 81 原始词静态映射：唯一 raw7 词=`0221`，80 词下沉；写族映射 = child 60（含 None 填孔）+ self 27 局部输入 + 新 9 组合。
- 合法新模式 9 组合：真实写点存 `(old+reg)%3`，`pc+1`、`reg` 不变，provenance/selfwrites/trace 字段逐项断言。
- 非法/故障路径（reg=None、ptr 越界）：soft failure 被软消费，与原生零差异（`soft_events` 相等、fault 复位、pc 推进）；child None 填孔保持原生。
- 无 raw7 的整段 `step()`：6×2 步逐字节等价。

结论（FACT）：无未覆盖项，不假称 PASS。

### 预算计费（HANDOFF §62）

- 单槽 `_instr_loop` 实际单 UID 调用：测试 ≈32 + 验证 ≈9 = **≈41 ≤ 128**。
- 完整 `step` 调用：测试 ≈36 + 验证 ≈24 = **≈60 ≤ 64**（含恢复续跑、失败、配对）。
- 每次尝试计费（pass/fail 均计），无额外手工 fetch、无输入搜索、无门前像。

---

## 7. 源身份 / 基线 / 原料身份（D 复核用）

全量 sha256 见 `evidence/verify_candidate.json:source_identity`。

- 候选文件：`self_write_combine.py ff9eeb76…`、`test_self_write_combine.py ea52c296…`、`u1_self_write_combine.py 70454b1a…`、`test_self_write_combine_pool.py 4c8bb929…`。
- 契约 `science/U1_EFFECTIVE_EXECUTION_CONTRACT.json` `434ee097…`；`engineering/interfaces/*.py` 18 文件 + `mathematics/matrix_ops.py` `94cec323…`。
- 绑定：`source_pin 510d1520f`，profile `U1/G14-J/self-write-combine-v1`，实际 MRO 见 `evidence/verify_candidate.json:binding`。
- §62 原料（沿用 §60 冻结身份）：`artifacts/U1_FUTURE_STATE_CLOSURE/register_relative_jump/input/u1_switch_shuffle51042_prefix68488.txt`，68488 Unicode 标量，sha256 `12d8a9194bc40351f4f2e504613622b84c18d55c6af76be77887d4de21b59b93`；原种子 `021200211200222202210201111101000121220222101102`、blank44、capacity3、ttl40000、widened、reference=False、UID 调度，其余同 §60。

---

## 8. 现有 CI 任务本地镜像复算（全部 PASS）

本地 Python 3.13.5，逐条镜像 `.github/workflows/engineering-verify.yml`（CI 用 `python`；本机同版本 `python3`；L567/UID41 照 CI 用 `-B -S`）。日志在 `evidence/ci_logs/`。

| CI job | 命令 | 结果 |
|---|---|---|
| g14j verify | `tools/verify_g14j_e4i.py` | PASS：冻结基座 119/119 原始文件、91 Python 文件 SHA256 PASS；E4-I 五段 CSV `full_state_equal` |
| g14j candidate fixtures | `unittest test_register_jump test_register_jump_pool` | OK，8 tests（既有 register-jump 夹具不受新候选影响） |
| g14j self-write-combine fixtures | `unittest test_self_write_combine_pool` | OK，21 tests |
| l567 | `sha256sum -c SHA256SUMS/FROZEN.sha256; verify.py; unittest test_profiles test_checkpoint_l567` | PASS：SHA PASS + 5 worlds PASS + 8 tests OK |
| uid41 | `sha256sum -c; uid41_stream.py replay; tar; cmp; diff -qr` | PASS：214 historical ticks / 16 sealed CSV / restart 608809；cmp、diff 全空 |

结论（FACT）：冻结基座哈希未因新候选发生任何变化（119/119 + 91 全 PASS）；三线历史/冻结/profile 回归保持通过。

---

## 9. 判定与移交

- 本窗口工程验证：**READY_FOR_D**，生成 `evidence/verify_candidate.json`（verdict `READY_FOR_D`）。
- **未做**：运行 §62 自然比较、干预、restore 续跑补跑、输入搜索、改参数/输入、改冻结件、改 `CURRENT.md`/`HANDOFF.md`、合并 PR。§62 单次自然比较仍**必须 D 独立通过后才执行**。
- 未新增/修改 `.github/workflows`（避免改动共享 CI 基础设施）；新候选测试以本地镜像日志登记，供 D 决定是否纳入 CI。

## 10. 交付物

- `engineering/candidates/u1_self_write_combine.py` — 独立候选引擎（真实写入点组合）。
- `engineering/candidates/test_self_write_combine_pool.py` — 21 工程夹具/继承测试。
- `artifacts/U1_FUTURE_STATE_CLOSURE/self_write_combine/verify_candidate.py` — 7 段候选工程验证（profile/registry/checkpoint/CSV/smoke/non-interference/source identity），可复算。
- `artifacts/U1_FUTURE_STATE_CLOSURE/self_write_combine/evidence/verify_candidate.json` — 机器可读验证结果 + 源身份 + MRO/绑定。
- `artifacts/U1_FUTURE_STATE_CLOSURE/self_write_combine/evidence/ci_logs/{SUMMARY.json,g14j_verify.log,g14j_candidate_fixtures.log,g14j_self_write_combine_fixtures.log,l567.log,uid41.log}` — CI 本地镜像日志与摘要。
- `artifacts/U1_FUTURE_STATE_CLOSURE/self_write_combine/RESULT.md` — 本报告。

**复现**（工程验证 + 候选夹具）：
```bash
PYTHONPATH=mathematics:engineering/interfaces:bases/U1/G14J/source \
  python3 artifacts/U1_FUTURE_STATE_CLOSURE/self_write_combine/verify_candidate.py
PYTHONPATH=mathematics:engineering/interfaces:bases/U1/G14J/source \
  python3 -B -m unittest -v engineering.candidates.test_self_write_combine_pool
```
