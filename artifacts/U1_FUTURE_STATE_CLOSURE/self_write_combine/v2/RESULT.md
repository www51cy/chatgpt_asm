# §63 SELF-WRITE-COMBINE-V2 — Codex 继承性工程验证（READY_FOR_D）

角色：Codex（`artifacts/` 内有界工程计算）。本窗口**只做 V2 候选的继承性工程验证 + 源/原料/基线身份登记 + 自然协议/runner 提交**；未改候选公式/源替换/MRO 约束、未改冻结物理/基座、未改自然实验条件、未改 `CURRENT.md`/`HANDOFF.md`、未合并 PR、**未运行自然机器**（被 D 准入门控）。
继承基线 HEAD：`3bf038d`（`engineering/e1-e2-u1-matrix-contract`，A 的 V2 提交）。§62 的 V1（`074e4fd`）被 D（`0ba8f52`）判 **BLOCKED**，其工程预算已关闭；本窗口是 §63 允许的**一次**有限纠偏 pass。
证据等级：FACT（本地实跑/账本）/BOUNDARY（未越权）。工程验证与受 D 门控的自然比较严格分账。

---

## 0. D（§62）两个阻断在本轮的回应

| D 阻断（`0ba8f52` AUDIT） | V2 的机械处理 | 本轮独立见证 |
|---|---|---|
| 原生真实 fetch 次数 3，V1 仅 1 | `CombineWritePoint(Pool)` 放在**所有原生 wrapper 之下、Pool 之上**，`_instr_loop` 体逐字复制冻结 Pool，仍调用 `self._fetch_code`；LocalFlow + TraceCombined 的 fetch 不被绕过 | native 3 == candidate 3；`fetch_log` 逐项相等；`leases` 相等（见 §3.2） |
| 合法旧自写别名测试缺口（用 0203/0205 非法三态字） | A 的 v2 夹具按 `raw=0..8` 生成 `"02"+str(raw//3)+str(raw%3)`，合法旧别名 = **0201 / 0210 / 0212**；组合判别用真实字节 `tuple(mem[opcell:opcell+4])==(0,2,2,1)` | A 夹具 4 tests / 56 尝试 PASS（见 §5）；harness 另以真实字节谓词复证 |

结论（FACT）：V2 在源码与动态两条面都回应了两个阻断；未靠改公式或改 MRO 绕过。

---

## 1. 候选身份 / profile / 实际 MRO

| 项 | 值 |
|---|---|
| 候选类 | `engineering.candidates.u1_self_write_combine_v2:SelfWriteCombinePoolV2(BootstrapPool, CombineWritePoint)` |
| 候选 profile | `U1/G14-J/self-write-combine-v2` |
| parent_profile | `historical-bootstrap-path-b`；`configuration_matches_defaults=False` |
| 唯一源改动 | 真实 `0221`（op2 / raw_arg7 self）成功自写时存储 `(old+reg)%3`，并追加观察账 `combine_writes`（动力学从不读回）；其余映射原样继承 |
| 实际 MRO | `SelfWriteCombinePoolV2 → BootstrapPool → DataflowLeasePool → LocalFlowPool → ExplorationEntryPool → CompletionEntryPool → CyclicConstructionPool → ValidatedCopyLeases → TraceCombined → CombinedPool → MutationRevivalPool → DistributedGatePool → GatedPool → FairPool → **CombineWritePoint → Pool** → object` |
| MRO 断言 | 删去候选插入类后与 `BootstrapPool.__mro__` **完全相等**；`CombineWritePoint` 紧贴 `Pool` 之上；`_instr_loop` **不在** `SelfWriteCombinePoolV2.__dict__` |
| 原生注册表 | `{"L567/D222/G1-C4", "U1/G14-J/historical-bootstrap-path-b"}`——候选**不在其中**；原生 U1 仍 `resolve_profile` 成功 |

结论（FACT）：14 层原生 wrapper 全部保留；唯一插入点是 Pool 正上方的写点覆写；候选是独立 profile，未冒充原生基座。

## 2. 静态源替换可逆性

`artifacts/.../self_write_combine/verify_v2_splice.py`：取 `inspect.getsource(Pool._instr_loop)` 为 `old`，把唯一插入片段换回锚点得 `new`，断言 `new.replace(insertion, anchor) == old`（且 anchor/insertion 各出现一次）。**PASS**：V2 的 `_instr_loop` 与冻结 Pool 的差异**只有** raw0221 取值选择与 `combine_writes` 观察记录两处，其余逐字符一致。

---

## 3. 动态工程见证（harness `v2/verify_v2.py`，7 段，全 PASS）

产出 `evidence/verify_v2.json`（`verdict: READY_FOR_D`）。

### 3.1 纯代数复用（0 引擎）
直接 `from engineering.candidates.test_self_write_combine import AlgebraTests`，6 tests OK / 0 fail / 0 error。

### 3.2 真实 fetch 次数保持（D 阻断 #1 的独立见证）
用旁路探测子类记录每次真实 `_fetch_code`：同一合法 op2/0221 写（old=1, reg=2, ptr=60），native 与 candidate 各产生 **3** 次真实 fetch，`fetch_log` **逐项相等**，`leases` **相等**。差异仅在存储值：native `mem[60]=2`，candidate `mem[60]=(1+2)%3=0`。证明 V2 走 LocalFlow+TraceCombined+Pool 三处 fetch 的真实路径，未少 fetch、未多 fetch。

### 3.3 读源→程序自写→后继消费（HANDOFF 要求的真实来源见证）
node0 ptr=60，`mem[60]=1`；程序 pc0 `0100`(READ) / pc1 `0221`(WRITE self) / pc2 `0100`(READ)：
- pc0 READ 后 `reg=1`，`reg_source={op:1,pc:0,ptr:60,value:1}`（**真实来源**，非伪造）。
- pc1 写：`combine_old=1`、`entry_reg=1`、`value=2`、`value==(old+entry_reg)%3`、`old_was_effective=(2≠1)`；`provenance.new=2`、`provenance.selfwrite=1`。
- `copy_checks.actual_read=True` 但 `writer==recipient`（self 写）→ **`validated` 集合不变（仍为空）**：actual_read 只作**来源记录**，不新增跨 UID 复制规则。
- pc2 复读：`reg=2 == combined_mem60`，**组合材料可被后继真实消费**。

### 3.4 checkpoint（非空 combine_writes）+ 续跑 + 交叉类型拒绝 + CSV/矩阵
- 执行一次真实 0221 使 `combine_writes` 长度=1、`mem[60]=0`；`capture → write → read → restore` 全等（`roundtrip_equal`）。
- 捕获后两实例续跑 tick1–2，每步 checkpoint 全等（`continue_equal`）；`combine_writes` 账本在 restore 后**保留相等**。
- 用候选 checkpoint restore `BootstrapPool`：`TypeError` 拒绝（`native_rejects_candidate_checkpoint`）。
- `state_matrix`: `capture_node_tables → write_table(MEMORY_FIELDS) → read_memory_csv` 与 `tuple(nodes[u].mem)` 逐节点相等（`match=True`，uids `[0,1]`）。

### 3.5 非干扰 / 忠实重放（全部原生 wrapper 下的 3 拍 step）
把候选 `write_value` 在 harness 局部强制回 `lambda raw,old,reg: reg`，跑**完整 `step()`** 3 tick（状态律+门+调度+ISA+全部 wrapper），逐拍比较基座 vs 候选的**全部节点字段 + 每条共享账本**（`combine_writes` 为候选专属，排除）：差异清单全空 `[[],[],[]]`。真语义样例 `old=1,reg=2 → stored=0`。证明 V2 在保留全部原生 wrapper 下**逐字节复现冻结基座**，真候选与基座唯一差异是存储值。

---

## 4. 尝试计费（HANDOFF §63：单槽累计 ≤128，step 累计 ≤64）

见 `evidence/attempt_ledger.json`。仅计真实机器尝试（pass/fail 均计）；失败与通过同价；既有 CI 回归单列 0 计；自然机器 0。

| 运行（捕获件） | 单槽 | step |
|---|---|---|
| A 的 v2 夹具 `test_self_write_combine_v2.py`（`__main__`，`evidence/a_fixture_suite.log`，自计 56） | 56 | 0 |
| harness `v2/verify_v2.py`（`evidence/verify_v2.json` 内计 6/14） | 6 | 14 |

保守累计（含开发期重复执行：A 夹具两次、harness 两次）：**单槽 122 ≤ 128，step 28 ≤ 64**，`within_budget=true`（余量 6 / 36）。无额外手工 fetch、无输入搜索、无 restore 扩展、无自然 step。

---

## 5. A 的 v2 夹具执行

`PYTHONPATH=.:mathematics:engineering/interfaces:bases/U1/G14J/source python3 -B engineering/candidates/test_self_write_combine_v2.py` → **Ran 4 tests, OK**，`ACTUAL_SINGLE_SLOT_ATTEMPTS 56`（日志 `evidence/a_fixture_suite.log`）。覆盖：9 组 (old,reg) 真实组合且每次都 3 fetch；强制 identity（ptr 10/60/69）；**全部合法非目标写别名**（raw 0..8 除 7，含合法旧别名 0201/0210/0212，不出现 0203/0205）；guard 路径（reg None / ptr 越界 / child None）。全程只调用真实继承 fetch，测试不主动发 fetch。

---

## 6. 源身份 / 原料 / 基线身份（D 复核用）

全量 sha256 见 `evidence/attempt_ledger.json:source_identity` 与 `evidence/verify_v2.json:source_identity`。

- 候选文件：`self_write_combine.py ff9eeb76…`、`test_self_write_combine.py ea52c296…`、`u1_self_write_combine_v2.py 575ddc34…`、`test_self_write_combine_v2.py 9db2e464…`、`verify_v2_splice.py 0101ddef…`、`manager_v2_static.json 810b1797…`。
- 契约 `science/U1_EFFECTIVE_EXECUTION_CONTRACT.json 434ee097…`；`engineering/interfaces/*.py` 18 文件 + `mathematics/matrix_ops.py 94cec323…`（逐文件 SHA 见 evidence）。
- 绑定：`source_pin 510d1520f`，profile `U1/G14-J/self-write-combine-v2`，实际 MRO 见 `evidence/verify_v2.json:binding`。
- 原料（沿用 §60 冻结身份）：`.../register_relative_jump/input/u1_switch_shuffle51042_prefix68488.txt`，68488 Unicode 标量，sha256 `12d8a9194bc40351f4f2e504613622b84c18d55c6af76be77887d4de21b59b93`；种子 `021200211200222202210201111101000121220222101102`、capacity3、ttl40000、widened、reference=False、UID 调度，其余同 §60。
- **基线复用（不重跑）**：`.../register_relative_jump/runs/base_u1`，`attempts=68488`、`last_completed_tick=68487`、`states_hash=86803a42…5654d4`、`events_hash=4aa0007c…052ce6`、`n_births=7`。

---

## 7. 自然协议 / runner 提交（**未运行**）

- `v2/natural_protocol.json`：`status=PENDING_D`，gated_on D 独立准入。钉住候选 6 文件 + 契约 + 18 接口 + matrix_ops SHA、输入前缀 SHA、§60 基线绑定的 attempts/states_hash/events_hash（`rerun=false`）、共享参数、`candidate_single_arm_cap=68488`、`base_rerun=0`、stop_conditions、forbidden。
- `v2/run_natural_v2.py`：候选单臂 ≤68488 step 的受门控 runner；复用 §60 常量与冻结基座证据，`preflight()` 做零步门（候选/接口/矩阵 SHA、前缀、原 ZIP/tape、`verify_base()` 119 冻结件、基线 states/events 绑定），任一不符即 BLOCKED 且不落 step；`run_candidate()` 单臂执行 + 首异常/无活/预算停止 + 逐拍 states/events/ckpt + 事实 `factual_paths`（与 base_u1 事实分歧，不含解释）。`py_compile` 通过，**本窗口未执行**。
- 原引擎身份：`ZIP_SHA c449cd62…`、`TAPE_SHA 7dfbd435…f021`、`TAPE_CHARS 100000`（runner preflight 内校验，若本地存在）。

---

## 8. 既有 CI 本地镜像（单列，不计入 §63 预算）

逐条镜像 `.github/workflows/engineering-verify.yml`（本机 Python 3.13.5；CI 用 `python`，本机 `python3`；L567/UID41 照 CI 用 `-B -S`）。日志 `evidence/ci_logs/`，摘要 `SUMMARY.json`。

| CI job | 结果 |
|---|---|
| g14j verify (`tools/verify_g14j_e4i.py`) | PASS：119/119 原始文件、91 Python 文件 SHA256 PASS；E4-I 五段 CSV `full_state_equal` |
| g14j candidate fixtures (`test_register_jump`+`test_register_jump_pool`) | OK，8 tests |
| l567 (`SHA256SUMS/FROZEN.sha256` + `verify.py` + `test_profiles`+`test_checkpoint_l567`) | PASS：SHA + 5 worlds + 8 tests OK |
| uid41 (`UID41_EVIDENCE.sha256` + `uid41_stream.py` + `cmp` + `diff -qr`) | PASS：214 ticks / 16 sealed CSV / restart 608809；`UID41_ALL_EQUAL` |

结论（FACT）：冻结基座哈希未因 V2 发生任何变化（119/119 + 91 全 PASS）；历史/冻结/profile 回归保持通过。

---

## 9. 判定与移交

- 本窗口工程验证：**READY_FOR_D**（`evidence/verify_v2.json` `verdict=READY_FOR_D`；`evidence/attempt_ledger.json` `within_budget=true`）。
- **未做**：运行自然比较、干预、restore 续跑补跑、输入搜索、改参数/输入、改冻结件、改 `CURRENT.md`/`HANDOFF.md`、合并 PR、改 `.github/workflows`。自然单次比较仍**必须 D 出具精确 READY_FOR_COMPARISON（对 candidate+protocol 原样）后才执行**；若 D 仍判 BLOCKED，候选终止，不设第三版。
- 交接 D：请独立核验 §2 静态替换、§1 MRO、§3.2 fetch=3、§3.3 来源/后继消费、§3.4 checkpoint/交叉拒绝、§5 合法别名覆盖、§4 计费，以及 §7 协议/runner 与原料/基线身份；再决定是否签发 READY_FOR_COMPARISON。

## 10. 交付物

- `engineering/candidates/u1_self_write_combine_v2.py`、`.../test_self_write_combine_v2.py`（A 的 V2 源与夹具，继承未改）。
- `.../verify_v2_splice.py`（A，静态可逆性）。
- `artifacts/U1_FUTURE_STATE_CLOSURE/self_write_combine/v2/verify_v2.py` — 7 段可复算工程验证。
- `v2/evidence/verify_v2.json` — 机器可读结果 + 源身份 + MRO/绑定。
- `v2/evidence/a_fixture_suite.log` — A v2 夹具自计日志（56 单槽）。
- `v2/evidence/attempt_ledger.json` — 完整计费证据 + 源/原料身份。
- `v2/natural_protocol.json`、`v2/run_natural_v2.py` — 受门控自然协议/runner（未运行）。
- `v2/evidence/ci_logs/{SUMMARY.json,g14j_verify.log,g14j_candidate_fixtures.log,l567.log,uid41.log}` — CI 本地镜像。
- `v2/RESULT.md` — 本报告。

**复现**（工程验证 + A 夹具 + CI 镜像；自然 runner 不在此列，需 D 准入）：
```bash
PYTHONPATH=.:mathematics:engineering/interfaces:bases/U1/G14J/source \
  python3 -B artifacts/U1_FUTURE_STATE_CLOSURE/self_write_combine/v2/verify_v2.py
PYTHONPATH=.:mathematics:engineering/interfaces:bases/U1/G14J/source \
  python3 -B engineering/candidates/test_self_write_combine_v2.py
```
