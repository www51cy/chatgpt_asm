# §67 RESULT-RELAY — Codex 有界工程验证（READY_FOR_D）

角色：Codex（`artifacts/` 内有界工程/真实计算）。本窗口只按 §67 MANAGER 边界运行已提交候选 `ResultRelayPool` 的工程验证；**零自然比较、零 68488、零输入搜索、零干预、零恢复扩展**；未改 CURRENT/HANDOFF、未合并 PR、未改冻结 U1。输入 HEAD `454d5ca`（A §67 实现）。证据等级：FACT（本地实跑/日志）/ DERIVED（局部代数）/ BOUNDARY（全机/科学未证）。

**判定：READY_FOR_D。** 已提交候选通过全部有界工程检查，含完整机器构造：候选仅按同时快照在 `{c6_i}∪{T_i}` 上加 delta，其余 42 格与 rule 精确为原生；恒等 delta 下逐字节复现冻结放宽基座。交由 D 独立审查实际精确提交后，A 再决定单次固定自然比较；**本文件不构成自然证据，不进入 9b**。

---

## 1. 身份 / MRO / profile（FACT）

| 项 | 值 |
|---|---|
| 候选类 | `engineering.candidates.u1_result_relay:ResultRelayPool` |
| step 函数 | `engineering.candidates.u1_result_relay:relay_step`（reference 为 `relay_reference_step`） |
| candidate 源码 sha256 | `result_relay.py 8b8c9cd8…`、`u1_result_relay.py e250363b…`、`test_result_relay.py d5c38808…` |
| profile | `U1/G14-J/result-relay-v1`，`parent_profile=historical-bootstrap-path-b`，`input_law=widened`，`configuration_matches_defaults=False`，`relay_semantics="old T=r=2; snapshot y[i+1]; add to c6 and T"` |
| 冻结清单 sha256 | `4c1cdab7…`（G14J_mirror，119 项；CI 复核通过） |
| 输入前缀 | `12d8a919…`，68488 Unicode 标量（= §60/§65） |

MRO 检查：`ResultRelayPool` 只新增一个类层，去掉后与 `BootstrapPool.__mro__` 完全一致；step_fn 为 `relay_step`。候选显式拒绝非 widened：`ResultRelayPool(..., input_law="historical")` 抛 `ValueError`（`rejects_non_widened_input_law=true`）。registry：`U1/G14-J/result-relay-v1` 不在原生 PROFILES；`U1/G14-J/historical-bootstrap-path-b` 正常解析。

## 2. 已提交候选套件（FACT）

`PYTHONPATH=… python3 -B -m unittest -v engineering.candidates.test_result_relay` → **3 tests OK**：
- `test_summary_exhaustive`：`relay_coordinates` 在全部 3⁹=19683 个 (T,r,y) 组合上 delta/z 与定义一致（0 bad）。
- `test_full_coordinates`：512 随机 48 格态上 `relay_step == relay_reference_step`，仅 `{6,20,34,42,43,44}` 变化，rule 与其余坐标不变。
- `test_pool`：12 candidate + 12 reference 拍（**允许的 24 拍 smoke**），逐拍节点 mem 与 events 相等，profile 非默认。

## 3. 纯代数（0 机器步，DERIVED）

- 摘要穷举：19683 组，`bad=0`。
- 全坐标真值 512 态：`coordinate_errors=0`、`identity_errors=0`（无 mask 时候选与原生完全相等）。
- `relay_expect` 每次皆验证 `candidate_step == reference_step`（冻结放宽律两序自洽）与 `relay_step == relay_reference_step`。

## 4. 完整机器构造（FACT）

**(a) 非干扰 / 恒等复现。** 在 harness 内把 `relay_coordinates` 强制为恒等（候选源码不变），native widened `BootstrapPool` 与候选 `ResultRelayPool` 同步 3 拍：节点 mem、events、provenance、branches、selfwrites、parent_map、validated、leases、reg_source、计数**全部逐拍相等**（`mismatch_ticks=[]`）。即候选除 relay delta 外对机器其它部分零影响。

**(b) 真实 relay 的结构增量与 laws 归属。** 同 seed/tape 下 native 与候选各 3 拍：
- **每拍** `mem[0:48]` 精确等于该池自身 step 律对上一拍的应用（`law_mismatches=0`；ALLOC 不写内容区，故内容区只由状态律推进）。
- **tick 0（共享 pre-state）**：候选相对原生仅差 `[6,34,42,44]`，且 `c6=(y_i+m_i·y_{i+1}[6])%3`、`T=(native T_i+m_i·y_{i+1}[6])%3` 精确成立，rule（45:48）与 program（48:92）不变（`structural_delta_bad=0`）。
- relay 在 tick 0、2 实际触发（`relay_fired_ticks=[0,2]`，tick0 mask=(1,1,1)）。tick≥1 原生与候选轨迹按定义合法分叉，故结构增量只在共享 pre-state 拍直接对比；各拍 laws 归属单独核验。

## 5. Checkpoint / 矩阵（FACT）

- 同候选 checkpoint 往返：捕获→写盘→读回→restore 到全新候选，`capture_checkpoint` 全等（`roundtrip_equal=true`）；继续 2 拍逐拍 checkpoint 全等（`continue_mismatches=0`）；**含 relay 后的 mem 被完整保存**（`relayed_mem_preserved=true`）。
- 跨类拒绝：候选 checkpoint 灌入 native widened `BootstrapPool` → `TypeError`；native widened checkpoint 灌入候选 → `TypeError`（`candidate_rejects_native_base_checkpoint=true`、`native_base_rejects_candidate_checkpoint=true`）。
- CSV/内存矩阵往返：`capture_node_tables → write_table → read_memory_csv` 与真实节点 mem 全等（`csv_matrix.match=true`；UID0 live、UID1 pending）。

## 6. 冻结清单 / CI 镜像（FACT）

按 `.github/workflows/engineering-verify.yml` 本地镜像（`python3` 3.13.5，命令其余逐字）：
- G14-J：`python3 tools/verify_g14j_e4i.py` → **PASS**（119/119 raw、91 Python SHA256；E4-I 47 tests + 五切点 `full_state_equal`）。
- register-jump fixtures → **8 tests OK**。
- L567 → SHA PASS + 5 worlds PASS + 8 tests OK。
- UID41 → 214 历史拍、16 封存 CSV、restart 608809；`cmp`/`diff -qr` 空（ALL_EQUAL）。

日志见 `evidence/ci_logs/`（含 `SUMMARY.json`）。CI 镜像独立于 §67 步预算，计 0 步。

## 7. 未做（依 MANAGER 的有界停止）

- **未运行自然比较**（未跑 §60 tape/seed 的 68488/臂）；该单次固定比较须 D 独立审查本精确提交后由 A 授权。
- 未干预、未恢复扩展、未输入搜索、未改候选公式/冻结基座、未重跑旧失败 runner、未新增平台。
- 未做科学裁决、未追踪真实 relay 消费者到可辨别新形成/生产性联合贡献（属比较阶段与 A/C）。
- 9a 有限、9b/10 未过，身份/全机因果 OPEN。

## 8. 步预算（FACT）

- 已提交套件 smoke：12 candidate + 12 reference = **24 拍/次**（允许额度）；`test_pool` 为确定性固定输入，开发中为定位 harness 断言而重复运行该确定性套件，最终复现运行计 24 smoke。重复仅为同一确定性夹具的重放，非新增覆盖、非自然。
- harness 自有池步（checkpoint/矩阵/结构）：**22 拍 ≤ 64**（`attempt_ledger.within_budget=true`，每单次运行）。
- 自然比较拍：**0**；输入搜索/干预/恢复扩展：**0**。

## 9. 交付物（复现）

- `artifacts/U1_FUTURE_STATE_CLOSURE/result_relay/verify_result_relay.py` — 有界复用验证程序（复用 checkpoint / state_matrix / state_runtime / registry 既有接口）。
- `artifacts/U1_FUTURE_STATE_CLOSURE/result_relay/evidence/verify_codex.json` — 机器可读全部结果（含负数项为空、身份哈希、逐拍结构、预算）。
- `artifacts/U1_FUTURE_STATE_CLOSURE/result_relay/evidence/ci_logs/` — 四 CI 作业日志 + `SUMMARY.json`。
- `artifacts/U1_FUTURE_STATE_CLOSURE/result_relay/RESULT.md` — 本报告。

```bash
PYTHONPATH=.:mathematics:engineering/interfaces:bases/U1/G14J/source \
  python3 -B artifacts/U1_FUTURE_STATE_CLOSURE/result_relay/verify_result_relay.py
```
