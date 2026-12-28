# D · UH2 origin200 v13 独立终审（断电续传与受控并发）

- 日期：2026-12-28
- 角色：D（独立审计；未参与 v13 实现）
- 受审提交：`c5e848c49eb75cfcefce721f44eefacbaf0bca9f`（父提交 `7c49f08b1fcba08cc594f39ab9bc3bbde88e9d69`）
- 裁决：**`BLOCKED`**（发现可复现的续传证据绑定缺陷与失败路径副作用缺陷；不是对 v13 的 `ADMIT`）
- 受审范围：精确提交 `c5e848c4` 的 runner、I08 publication 适配器、preflight verifier、v13 preflight 结果、集成 verifier/结果及 A 决策 `decisions/A_UH2_V13_RESUME_AND_CONTROLLED_CONCURRENCY.md`

**裁决边界**：本次审计零原生，未调用 `u1r.step`/`advance`/`evolve`；所有运行均为受控 fixture replay/单元测试或隔离 checkout 的 verifier。未修改冻结物理、旧证据、`CURRENT.md`、`HANDOFF.md`；未创建真实 claim/生产 ref/真实凭证；未写正式 D admission JSON；未提交本报告。`BLOCKED` 仅针对下列实际测试反例，不声称其他未见路径必然失败。

---

## 1. 精确提交与哈希

- 工作树 `HEAD`：`c5e848c49eb75cfcefce721f44eefacbaf0bca9f`
- 受审版本 SHA256（工作树与 `/root/uh2_v13_isolated` 均核对一致）：

| 对象 | SHA256 |
|---|---|
| `uh2_origin200_long_runner.py` | `1b9f8bd38cf31c7dcf2b81935fd5fe67a52a2406097519ec9f20b4573ad46479` |
| `uh2_i08_segment_publication.py` | `4f16953e523a6d1b188b3a7b19752642a4655b3801cee0adad52fd8dd49a83b8` |
| `verify_uh2_origin200_long_runner.py` | `65374cea9a0475c2acfda08804d370b5b431cf32c93f59a94b9e0847b45b86f9` |
| committed v13 preflight result | `3d8b0336f403320030c6766714a5537e134460a37cca762b079031e474828e3c` |
| committed v13 integration result | `a2d34437694d4ecc3f7f0b78669d1bc5230c1175816f051978abc7a69604a00b` |
| A v13 decision | `a93616cad99965916c6138f4008783d4350107af9189f34cef23d812b77ad678` |

隔离方法：

```bash
rm -rf /root/uh2_v13_isolated && mkdir -p /root/uh2_v13_isolated
git archive c5e848c49eb75cfcefce721f44eefacbaf0bca9f | tar -x -C /root/uh2_v13_isolated
```

---

## 2. 零原生运行：preflight 与集成 verifier

### 2.1 v13 preflight（52 tests）

```bash
cd /root/uh2_v13_isolated/science/Q-GAP13-5_UH2_CONTINUOUS
PYTHONHASHSEED=1 python3 -I verify_uh2_origin200_long_runner.py \
  > /root/uh2_v13_preflight_stdout.txt \
  2> /root/uh2_v13_preflight_stderr.txt
```

- exit 0；stdout：

```text
runner 1b9f8bd38cf31c7dcf2b81935fd5fe67a52a2406097519ec9f20b4573ad46479 tests 52 guard_armed 16 native_calls=0
```

- 生成结果 SHA256：`40dc55aee21e98c3e85737b8b94836eda8b1054bbcea9f92f30f2c3a7abb292c`。
- 与 committed `3d8b0336...` 的差异仅为隔离路径长度引起的两个字节计数：`long_536_receipt_chain_bounded.bounded_failure_bytes` 832 vs 822，`bounded_success_bytes` 816 vs 806；全部 52 个 test、`guard_armed=16`、`guard_forbidden=0`、`native_calls=0`、`external_admission=false`、`real_global_claim_created=false` 一致。

### 2.2 集成 verifier

```bash
cd /root/uh2_v13_isolated/science/Q-GAP13-5_UH2_CONTINUOUS
PYTHONHASHSEED=1 timeout 900 python3 verify_uh2_i08_segment_integration_v11.py \
  > /root/uh2_v13_integration_out.json \
  2> /root/uh2_v13_integration_err.txt
```

- exit 0，stderr 为空；输出 SHA256：`3924b1c53d26adf49b9c723bc7095d3e3c17089f99bd2b88229fb486d5339479`。
- 将路径、时间相关的 Git commit hash 归一化后，与 committed `a2d34437...` 的唯一语义差异是隔离路径长度导致的 `storage_before_receipt.logical_bytes/effective_logical_bytes` 66408 vs 66318（相差 90 字节）；其余结构一致。

---

## 3. 独立续传测试：结论与阻断反例

独立脚本 `/root/d_v13_audit/d_v13_resume_tests.py`（SHA256 `2ac6b5a6ec74df6e8d6c955bd606d9a4c1213713d67aac1bdf41a97eae694f6c`）运行结果 `/root/d_v13_audit/resume_result.json`（SHA256 `7165b67babc4598de6b229990d2ccb72109a685e702a0046fafc094746789aff`，exit 0）：
`native_calls=0`，`guard_u1r_calls=2089159`，`real_global_claim_created=false`，`real_remote_contact=false`，`production_ref_created=false`。测试只在 `file://` 临时 Git 仓和 `/root/d_v13_audit/work/` 中进行。

### 3.1 已通过的续传行为（正例与负控）

- **K=1 / K=2 正常续传**：仅从连续收到 receipt 的前缀恢复，调用步骤精确为 `[5,6,7,8,9,10]` / `[9,10]`；结果 `resumed_from_segment=1/2`、`resumed_from_count=4/8`，3 条最终 receipt，`terminal_complete=true`，3 个近端/远端段一致，旧前缀字节未变，quarantine 中未发布/截断段完整保留，claim 三元组未变。
- **receipt 形状/连续链负控 7 项**：缺 receipt、意外文件、非规范收据、首条计数错误、gap、多收据形状、链哈希/前链错误均拒绝。
- **远端状态/回执锚定负控**：远端 STAGED 而非 PUBLISHED、staged/tip/state 不一致、staged 字段篡改均拒绝（分别报 `fresh stale remote head`、`resume remote state mismatch` 等）；冷/本地前缀不一致报 `resume refused: close manifest`。
- **身份段长不匹配**：篡改 identity `segment_size` 后虽在 `attach_resume` 的远端 PUBLISHED state 复核处被拒绝（`resume remote state mismatch`，state FAILED，无新段/远端提交），但这是实际阻断点而非 archive audit 的显式 runner-size 绑定；见 §8 的附加边界说明。
- **重复续传**：模拟首轮 `SystemExit(143)` 后，第二轮成功以 `resume_index=2` 从 receipt 边界恢复；`RESUME_QUARANTINE/resume_0001` 与 `resume_0002` 均保留，journal `RESUME_0001/0002` 存在，最终 `terminal=true`。
- **536 段终局验证**：合成 536 条 receipt 时 `complete=true`、`terminal_complete=true`、present_count=536；删除第 268 条后 missing_first=`[268]` 且 false；期望 535 或篡改第 400 条也拒绝（链错 137 项）；runner 期望段数为 `(68488+128-1)//128=536`。
- **已有 result 拒绝**：已有 `result.json` 时拒绝且不产生 quarantine（`resume requires absent result/audit attachments`）。

### 3.2 阻断缺陷 P1-A：伪造的 receipt 前史被续传与终局验证接受

**实测反例 1（K=1）**：把 receipt 1 的 `previous_published_commit` 改为 `ffffffffffffffffffffffffffffffffffffffff`（远端 `git cat-file -e` 明确不存在，`forged_commit_exists_in_remote=false`）。`resume_prefix` 仍完全接受：

- 结果 `state=PASS_FIXTURE_REPLAY_ONLY_NOT_ADMITTED`，`resumed_from_segment=1`，`resumed_from_count=4`，调用步骤 `[5,6,7,8,9,10]`；
- `publisher_initial_head` 被设为伪造的 `ffff...`，生成 3 条 receipt，远端 7 个提交，`terminal_complete=true`，journal 写入；
- 说明 resume 将 receipt 1 的 `previous_published_commit` 当作初始可信锚点，而不是验证它对应实际远端 Git 提交/权威初始状态。

**实测反例 2（K=2）**：同时篡改 receipt 1 的 `previous_published_commit=dddd...`、`published=aaaa...`、`staged=bbbb...`、`manifest_sha256=cccc...`，并同步改写 receipt 2 的 `previous_published_commit=aaaa...` 与链哈希；三个 `aaaa/bbbb/dddd` 在远端均不存在（逐项 `forged_commits_exist=false`）。续传仍被完全接受：

- 调用步骤仅 `[9,10]`，`resumed_from_segment=2`，`resumed_from_count=8`，3 条 receipt，`terminal_complete=true`，远端 7 提交；`publisher_initial_head=dddd...`。

**根因（源码定位）**：

1. `uh2_origin200_long_runner.py:739-746`：`resume_prefix` 从 receipt 1 自身取 `initial_head = first.get('previous_published_commit')`，再把这个不可信值传给 `verify_receipt_files`；没有与远端初始提交、`identity.json`、D/user 绑定或 Git 对象存在性交叉验证。
2. `uh2_i08_segment_publication.py:73-125` 的 `verify_receipt_files` 只检查字段正则、ordinal、链式 hash 和本地 CLOSE 的 head/count；不执行 `git cat-file`/祖先关系/manifest-staged 与 Git tree 内容核对；对除最后一条外的 `published`/`staged`/`manifest_sha256` 没有独立锚定。
3. `uh2_i08_segment_publication.py:172-188` 的 `attach_resume` 重新校验 receipt 链，但只对**最后一条** receipt 取远端 `PUBLISHED` state 和末端 tip（`fresh` + `remote_tip()==expected_published`）；它接受伪造的 `initial_head`、早期 `published`/`staged` 及早期 manifest 声称。
4. `uh2_i08_segment_publication.py:190-200` 的 `verify_terminal` 复用同一 `verify_receipt_chain` 及末端 tip 比较，因此伪造前史同样满足 `terminal_complete=true`。

该缺陷直接违反“resume 仅从实际远端 PUBLISHED/回执链可证边界恢复”和“防止伪造回执”；不是测试专用伪影，而是实际恢复路径对 receipt 前史缺乏可证锚定。

### 3.3 阻断缺陷 P1-B：claim 篡改/不同身份被拒绝前已破坏性隔离且无失败回执

对 claim 三元组执行 **35 个独立攻击用例**（`missing_global/local/remote`、字节不一致、非规范 JSON、timestamp 缺失/布尔、runner/D/user/run_id/root/host/paths/schema/state/budget/one_shot/no_retry 错误、旧 v12 claim 字节、以及同时破坏全部核心字段的 all-* 变体）。所有用例都确实拒绝了续传（`calls_len=0`，无新步骤、无新远端提交），但共同出现：

- `local_tree_changed=true`；
- `quarantine_marker_exists=true`，`result.json.RESUME_QUARANTINE/resume_0001` 已创建，未发布 `segment_00002` 已从 `archive/` 和 `cold_archive/` 移入 quarantine；
- `result_exists=false`、`journal_exists=false`，异常为 `RuntimeError`（如 `resume claim bytes differ`、`resume claim field mismatch: run_id`、`resume claim missing`），而不是 `SystemExit(2)` 的失败回执。

**根因（源码定位）**：

- `uh2_origin200_long_runner.py:779` 在 `run_authorized` 中先调用 `resume_prefix`；该函数 `714-727` 行在任何 claim 校验前就创建 quarantine 目录并 `shutil.move` 未发布段。
- `resume_prefix` 的 receipt 前链校验也在移动之后（739-745）；而 `verify_existing_claims` 直到 `787` 行才执行。
- `779-787` 行位于 `834` 行开始的 `try ... except ... finally`（失败回执持久化块）之外；claim 错误直接作为未捕获 `RuntimeError` 冒出，无法生成既有失败回执，并留下被改动的归档树。

因此，对“不同 run_id / 版本 / D / user 的续传”和“claim 篡改”确实做到了不执行新步，但未做到失败路径不改写归档、也不满足既有失败回执约束；这是可复现的失败语义缺陷，不能仅按“拒绝即通过”归为无害。另：衍生 scratch/journal 路径冲突检查（785 行）同样在 quarantine 之后进行（该点由源码顺序确认；独立测试仅验证了 base-file 冲突本身被拒绝）。

---

## 4. 受控并发与线程失败路径（通过项）

独立脚本 `/root/d_v13_audit/d_v13_concurrency_tests.py`（SHA256 `eaa0d3eca8eca9c358afa94ffdfa59c545a6334e94136d09759008d09e71b257`）结果 `/root/d_v13_audit/concurrency_result.json`（SHA256 `a6996819e8a35462e56a6a1a85c67a1c6e9614196cc86f708ee6904bc6b4c122`，exit 0；`native_calls=0`，`guard_u1r_calls=121998`，无真实 claim/生产 ref/远端）：

- 生产路径 fake authority/publisher 下 `IO_COMPRESSION_WORKERS=2`；实际观察到 2 个工作线程 `ThreadPoolExecutor-0_0`、`ThreadPoolExecutor-0_1`，`max_concurrent_gzip=2`，8 条 gzip 记录全部非主线程且与串行基线逐字节相等。
- 所有原生 `step_fn` 均在 `MainThread` 按 1→4 顺序执行，无并发/无乱序；publisher `initialize/publish/verify_terminal` 也在主线程；本地/远端 archive 19 文件相等且与串行基线相等；tmpfs 512 MiB 挂载并清除，无残留活动线程。
- 注入 **event gzip 失败于 step 2**：state=`FAILED`，steps=`[1,2]`，attempt_count=2，completed=1，`attempt_00002` 存在，event/boundary 02 不存在，`attempt_00003` 不存在，失败 result 存在；`storage_before_receipt`: logical=6795、allocated=65536，`accounting_uncertain=false`、`publication_uncertain=false`，mount_left=false。
- 注入 **boundary gzip 失败于 step 1**：state=`FAILED`，steps=`[1]`，attempt_count=1，completed=0，`attempt_00001` 存在，event/boundary 01 不存在，`attempt_00002` 不存在，失败 result 存在；logical=4975、allocated=49152，`accounting_uncertain=false`、`publication_uncertain=false`，mount_left=false。

结论：并发实现仅将 event/boundary gzip 移至 2 个工作线程，原生步序、执行线程、guard 和归档证据顺序不受影响；上述线程异常路径符合既有停止/不重试/失败回执观察。

---

## 5. P0 回归与容量边界

独立脚本 `/root/d_v13_audit/d_v13_regression_tests.py`（SHA256 `8d12b770f17125da60e0a0baf25ded1c9b6496bb03bb4e21246b2733bd4f5484`）结果 `/root/d_v13_audit/regression_result.json`（SHA256 `d115eb01520931115da573c64aa62c82709c532b1ca0dabf1f21d19a650be57f`，exit 0；`native_calls=0`，`guard_u1r_calls=104193`）：

- **正常 3 段发布**：published_segments=3，receipts=3，chain_links 全 true，`locked_cas_called=false`，remote_state_phase=PUBLISHED，remote commit count=7，terminal_complete=true；全部 17 个旧 blob 不变。
- **推送前 CAS/漂移窗口**：旧对象漂移的 precheck、staging、commit 后各窗口，以及新路径/STATE 篡改、未跟踪文件等均 `rejected_before_push=true`，远端 commit 数/tip 不变。
- **P0-1/P0-2 资源与受限 scratch**：4 MiB tmpfs 强制 ENOSPC 时 `errno=28`，主文件系统 allocated/logical 均 0，失败 receipt 写入且 state FAILED；4 MiB 下 prewrite reserve 被拒绝（初始化目录不创建、无 ref）；24 MiB tmpfs 初始化成功且 UNARMED、scratch 274432 字节；无界 scratch 与 blob filter fallback 均拒绝；无残留挂载。
- **P0-3 终局回执链**：健康链通过；删首条、字节翻转、截断、期望数不符、额外非段文件/段形状文件、远端 tip 回退、远端 ref 缺失全部 `terminal_complete=false`；无残留挂载。
- **容量算术**：`BUDGET=68488`、`SEGMENT_SIZE=128`、536 段、CAPS `{attempt:4096,event:65536,boundary:16384,verified:4096}`、`RECEIPT_RESERVE=1048576`、`GIT_SCRATCH_FS_BYTES=536870912`；`single=6171590656`，`dual=12343181312`，`STORAGE_BOUND=9546563584`，dual 超出 `2796617728`。容量未被证明，仍诚实标记为边界，不能把 preflight/模型值当作 68488 全程容量证明。

---

## 6. 旧证据、claim 与挂载状态

- 旧 v12 证据快照 `/root/d_v13_audit/old_v12_snapshot_before.json`（SHA256 `9f7cd9549c45e86e8c265665716d11470791b2a1c272dbc0b856f0eaad82a9be`）列出 3967 个文件，审计前后核对 `changed=0, missing=0`。
- 旧 v12 global claim `/var/tmp/uh2_origin200_global_one_shot_claim.json` 仍为 SHA256 `c2b9e8ac17beeefed0d8ef9e917e72141b93539835081e095083da1211d42ede`；v13 global claim `/var/tmp/uh2_origin200_global_one_shot_claim_v13.json` 不存在（未创建）。
- 测试未留下 tmpfs；当前仅存在预先存在的旧 v12 scratch 挂载 `/root/uh2_origin200_run_20261228_01/result.json.PUBLISH_SCRATCH`（tmpfs, 524288k）。无测试残留挂载。
- 工作树除预先存在的 `M science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner_v12_preflight_result.json` 与未跟踪 `uh2_i08_v8_target_fixture_g8zr8pk8/` 外未被修改；本报告是唯一新增文件。

---

## 7. 裁决与阻断项摘要

**裁决：`BLOCKED`（不 ADMIT 精确 v13 `c5e848c49eb75cfcefce721f44eefacbaf0bca9f`）。**

阻断项：

1. **P1-A（续传证据链可伪造）**：`resume_prefix` 从 receipt 1 自身读取 `initial_head`，`verify_receipt_files` 只做格式/链式 hash/CLOSE 对齐而不验证 Git commit 存在性、祖先或早期 `staged`/`manifest`；`attach_resume` 仅锚定最后一条 receipt 的远端 PUBLISHED state 与末端 tip，`verify_terminal` 复用同一不完整链检查。已给出 K=1 和 K=2 两个完整反例，伪造不存在的 commit 被接受并产生 `terminal_complete=true`。
2. **P1-B（claim 拒绝前已破坏归档且无失败回执）**：`resume_prefix` 在 `verify_existing_claims` 与失败回执 `try/except` 之外先创建 quarantine 并移动未发布段；35 个 claim 身份/篡改攻击全部虽拒绝但 `local_tree_changed=true`、quarantine marker 存在、`result_exists=false`、`journal_exists=false`、无失败回执，违反失败路径归档完整性与回执约束。receipt 前链校验也在移动之后。

其他结论：受控并发线程、线程异常停止路径、主线程步序、正常 3 段/漂移/P0-1/P0-2/P0-3 回归、容量边界与旧证据未动均通过本次独立检查；这些问题不抵消上述两个阻断缺陷。需修复后重新独立审查精确新提交；本次不生成正式 D admission JSON。

复现入口（均在本报告之外，未提交）：

```bash
python3 /root/d_v13_audit/d_v13_resume_tests.py
python3 /root/d_v13_audit/d_v13_concurrency_tests.py
python3 /root/d_v13_audit/d_v13_regression_tests.py
```
