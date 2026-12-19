# §60 REGISTER-RELATIVE-JUMP — Codex 候选工程验证（READY_FOR_D）

角色：Codex（`artifacts/` 内有界工程计算）。本窗口**只做候选工程验证 + 冻结科学比较条件**；未改冻结物理/基座、未改候选公式、未改自然实验条件、未改 `CURRENT.md`/`HANDOFF.md`、未合并 PR、未运行 §60 的 136976 步科学比较。
读取基线 HEAD：`adf904c910e3ce50ed3c7a2f7b13360f831106c1`（`engineering/e1-e2-u1-matrix-contract`）。
证据等级：FACT（本地实跑/账本）/BOUNDARY（未越权）；工程 smoke 与受 D 门控的科学比较严格分账。

---

## 1. 候选身份与“非原生基座”

| 项 | 值 |
|---|---|
| 候选类 | `engineering.candidates.u1_register_jump:RegisterRelativeJumpPool(BootstrapPool)` |
| 候选 profile | `U1/G14-J/register-relative-jump-v1` |
| parent_profile | `historical-bootstrap-path-b` |
| configuration_matches_defaults | `False`（明确非默认基座） |
| 单一改动 | JUMP(op8) 相对目标 `(pc+1+arg)%11 → (pc+1+arg+9*reg)%11`，reg None→0；不新增内存/指令/阶段/槽 |
| 原生注册表 | `{"L567/D222/G1-C4", "U1/G14-J/historical-bootstrap-path-b"}`——**候选不在其中**；原生 U1 仍可 `resolve_profile` |

结论（FACT）：候选是独立 profile、未被冒充为原生基座，原生 U1 解析未受影响。

---

## 2. 同一类 checkpoint 恢复 + 交叉类型拒绝

- 候选 checkpoint 捕获→写入→读回→restore：`roundtrip_equal=True`。
- 捕获后两实例继续同步步进到 tick 12，每步 checkpoint 全等：`continue_equal=True`（同类全状态未来等价）。
- 用**候选** checkpoint 去 restore `BootstrapPool`：被拒（class/MRO mismatch）：`base_rejects_candidate_checkpoint=True`。

结论（FACT）：候选走既有 `checkpoint` 接口可恢复；不同类不可串用。

---

## 3. CSV / 记忆矩阵往返

- 用既有 `state_matrix`: `capture_node_tables → write_table(MEMORY_FIELDS=96) → read_memory_csv`，与 `tuple(nodes[u].mem)` 逐节点相等：`match=True`（uids `[0,1]`）。

结论（FACT）：候选接入既有矩阵/CSV 接口，无私有格式。

---

## 4. 原始事件/账本可读性（工程 smoke，NOT 科学比较）

- 在**真实比较输入前 600 个字符**上实例化候选跑 600 tick（仅在内存、不落大包；属工程 smoke，非 §60 科学比较）。
- 12 条账本流均存在且可序列化：`blocks, branches, copy_checks, events, flow_events, generic_writes, provenance, removed, selfwrites_all, soft_events, trace, validated`；`readable=True`。
- 本 600-tick 段 births=0（仅诊断，不作自然机制证据；科学比较才计出生）。

结论（FACT，限域）：账本接口可读；出生数在本短窗不构成结论。

---

## 5. 非干扰校验（候选机制不改变非-JUMP 物理）

方法：把候选的 `jump_target` 在 harness 局部强制回基座公式 `(pc+1+arg)%11`，基座 vs 候选各跑 400 tick，逐 tick 比较全部实例属性（rng→getstate，nodes→字段元组，flow_events 剔除观察键 `{jump_reg, base_next_pc}`，跳过 class 层 `step_fn`）。

- 物理首个分歧 tick：`null`
- 全属性等价：`True`；nodes/rng/next_tick/其余账本全等；flow_events 去观察键后相等

关键口径修正（属测试/接线错误修复，**未动公式/基座**）：初稿把整份 `capture_checkpoint` 直接对比，因其内嵌 `pool_class/pool_mro/profile_record/sha256`（**类身份，非物理**）而恒不等——tt=0 即误报分歧。已改为只比较物理实例属性，得到真正的 byte-for-byte 等价。这说明候选拦截只改 JUMP 目标、不波及其他非-JUMP 动力学。

---

## 6. 现有 CI 任务本地镜像复算（全部 PASS）

本地 Python 3.13.5，逐条镜像 `.github/workflows/engineering-verify.yml`（CI 用 `python`；本机只有 `python3`，同版本；L567/UID41 照 CI 用 `-B -S`）。日志在 `evidence/ci_logs/`。

| CI job | 命令 | 结果 |
|---|---|---|
| g14j verify | `tools/verify_g14j_e4i.py` | PASS：冻结基座 119/119 原始文件、91 Python 文件 SHA256 PASS；E4-I 五段 CSV `full_state_equal` |
| g14j candidate fixtures | `unittest test_register_jump test_register_jump_pool` | OK，8 tests |
| l567 | `sha256sum -c SHA256SUMS/FROZEN.sha256; verify.py; unittest test_profiles test_checkpoint_l567` | PASS：SHA PASS + 5 worlds PASS + 8 tests OK |
| uid41 | `sha256sum -c; uid41_stream.py replay; tar; cmp; diff -qr` | PASS：214 historical ticks / 16 sealed CSV / restart 608809；cmp、diff 全空 |

结论（FACT）：三线历史/冻结/profile 回归在新候选存在下全部保持通过。

---

## 7. 源身份（D 复核用）

- 候选文件 sha256、`engineering/interfaces/*.py` 18 文件 sha256、`mathematics/matrix_ops.py` sha256 全量见 `evidence/verify_candidate.json:source_identity`。
- 比较输入：`input/u1_switch_shuffle51042_prefix68488.txt`，68488 Unicode 标量 / 174323 UTF-8 字节，sha256 `12d8a9194bc40351f4f2e504613622b84c18d55c6af76be77887d4de21b59b93`，等于全纸带（`7dfb…f021`，100000 字符）前 68488 字符。

---

## 8. 判定与移交

- 本窗口工程验证：**READY_FOR_D**，生成 `evidence/verify_candidate.json`（verdict `READY_FOR_D`）。
- 科学比较预注册已冻结：`comparator_prereg.json`（status `PENDING_D`）。**比较必须在 D 独立通过后才执行**；按 HANDOFF §60，D 通过后该一次比较无需 A 重复审批，但本 Codex 窗口不执行 136976 步比较。
- 未做：运行科学比较、干预、restore 续跑补跑、输入搜索、改参数/输入、改冻结件、改 CURRENT/HANDOFF、合并 PR。

## 9. 交付物

- `verify_candidate.py` — 7 段候选工程验证（profile/registry/checkpoint/CSV/smoke/non-interference/source identity），可复算。
- `evidence/verify_candidate.json` — 机器可读验证结果 + 源身份。
- `comparator_prereg.json` — 冻结的 §60 单次科学比较条件（PENDING_D）。
- `evidence/ci_logs/{SUMMARY.json,g14j_verify.log,g14j_candidate_fixtures.log,l567.log,uid41.log}` — 三线 CI 本地镜像日志与摘要。
- `input/u1_switch_shuffle51042_prefix68488.txt` — 冻结比较输入（68488 标量）。
- `RESULT.md` — 本报告。

**复现**（工程验证）：
```bash
PYTHONPATH=mathematics:engineering/interfaces:bases/U1/G14J/source \
  python3 artifacts/U1_FUTURE_STATE_CLOSURE/register_relative_jump/verify_candidate.py
```
