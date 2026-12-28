# D 独立正式复审：UH2 origin200 v11（精确提交 `f630cb86`）

- 日期：2026-12-28
- 角色：独立 D（科学审计）；不是 A，不是用户 68488 步授权，不签发真实 D admission JSON。
- 受审精确提交：`f630cb86c4f44a6f09b25ca31f6b092cb1667da5`（branch `main`；父提交 `dd897a4c`）。
- 复核输入：`artifacts/U1_R_UNIFIED/HANDOFF.md`、`decisions/A_UH2_V11_ISOLATED_SCRATCH_CROSS_SEGMENT_TERMINAL_CHAIN.md`、`science/Q-GAP13-5_UH2_CONTINUOUS/D_UH2_ORIGIN200_V10_INDEPENDENT_FINAL_REVIEW.md`、v10 D 反例脚本/结果及 v11 六个指定文件；`CURRENT.md` 仅作状态阅读，未修改。
- 本复审全程零原生：未调用任何真实 `u1r.step`/`step_uh2`/`advance`/`evolve` 或真实 claim、真实生产 ref、真实 GitHub 凭证/远端；全部 Git 测试使用一次性 `file://` 隔离 bare 仓库与合成 authority；未修改冻结物理、原始根、归档/observer、旧证据、`CURRENT.md`、`HANDOFF.md`；未提交。
- **最终裁决：`BLOCKED_NOT_ADMITTED`。** v10 的 P0-1（有界 Git scratch 与回执隔离）和 P0-3（终局磁盘回执链 + 远端 tip）在本次独立负控中基本通过；v10 的特定旧对象前置漂移反例也被新预检拦截。但 v10 P0-2 的“推送前核验实际 index/commit”最小修复仍未达到：v11 在 `cas()` 已经把提交**推送**到远端之后才检查 STAGED/PUBLISHED diff 白名单。独立零原生负控证明存在非竞争性的未跟踪文件/窗口内漂移情形，使远端分支被推进到**实际修改旧已发布段 blob 或夹带非法路径的 STAGED 提交**后才被拒绝；虽然不会产生错误 PASS 回执，但跨段不可变保证与推送前约束不成立，且一次性生产运行无法撤销该远端污染。按本次复审标准，存在剩余 P0/P1 缺陷即必须 `BLOCKED_NOT_ADMITTED`。

## 一、提交与哈希核验

已确认 `f630cb86c4f44a6f09b25ca31f6b092cb1667da5` 为实际提交（`git rev-parse HEAD` 与 `git log -1` 均返回该 SHA），六个指定文件在工作树和由 `git archive` 提取的隔离检出 `/root/uh2_v11_isolated` 中 SHA256 均一致：

| 文件 | SHA256 | 核验 |
|---|---|---|
| `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py` | `4e5054b90d7eb94aa528d0245a2f789c65b85edc2d0afd791bff550ff5062ecd` | 匹配 |
| `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_i08_segment_publication.py` | `133312d62b88e08ddd1e05fb79e17decec5014193eab9b3776567f84c921545e` | 匹配 |
| `science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py` | `4239a3d8b4c9fcd4aff135a8be6864a6d1840e21defc759f9c960a42384128cc` | 匹配 |
| `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner_v11_preflight_result.json` | `3be3f06ee3c428f97e2522ad1e7c45be7d05d19b5bd44f378893c2ed0997563e` | 匹配（A 提交原件） |
| `science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_i08_segment_integration_v11.py` | `f3f4abde5a371436eb5c6e6db8f6bd56e8ee8c706cf1169262c5585db1e0bc82` | 匹配 |
| `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_i08_v11_segment_integration_result.json` | `d28e2b40e67a0003a13fa04957635d0ebe19019a022defce0cd355c99ac851b3` | 匹配（A 提交原件） |

隔离检出命令（不写仓库工作树）：

```bash
rm -rf /root/uh2_v11_isolated && mkdir -p /root/uh2_v11_isolated
git -C /root/chatgpt_asm archive f630cb86c4f44a6f09b25ca31f6b092cb1667da5 | tar -x -C /root/uh2_v11_isolated
```

## 二、独立运行 v11 自带 verifier（隔离检出）

### 2.1 静态/预检 verifier

命令：

```bash
cd /root/uh2_v11_isolated/science/Q-GAP13-5_UH2_CONTINUOUS
PYTHONHASHSEED=1 python3 -I verify_uh2_origin200_long_runner.py
```

结果：退出码 0；`test_count=49`、`guard_armed=16`、`guard_forbidden=0`、`native_calls=0`、`real_global_claim_created=false`。独立生成结果写入隔离目录的 `uh2_origin200_long_runner_v11_preflight_result.json`，SHA256 为 `f4dd38905130dfe0d2c7fc2b47d1691b18f91a44c2c30acc1efcd9d47cd7b044`。

与 A 提交原件 `3be3f06...` 的差异仅在 `tests.long_536_receipt_chain_bounded` 的两项绝对路径长度相关字节数：独立运行为 `bounded_success_bytes=816`、`bounded_failure_bytes=832`，A 原件为 `806`/`822`（隔离路径长度不同导致，差值各 10 B）；49 项测试与其余字段一致。运行后检查 `/proc/mounts`，无残留 tmpfs 挂载。

### 2.2 I08/runner 集成 verifier

命令：

```bash
cd /root/uh2_v11_isolated/science/Q-GAP13-5_UH2_CONTINUOUS
PYTHONHASHSEED=1 python3 -I verify_uh2_i08_segment_integration_v11.py > /root/uh2_v11_integration_out.json
```

结果：退出码 0；输出 SHA256 `80428ce16d3f01cb17d533b4f9df3b1cc0208aab6bee3baf0ee9b6b5ec12f06e`；JSON 中 `native_calls=0`、`real_global_claim_created=false`、`read_only_observer_phase_calls={age_one:192, gate_one:192, input_one:192}`。各场景数值与 A 提交原件 `d28e2b40...` 在动态提交哈希/临时路径/路径长度字节数之外功能一致：

- `successful_replay`：10 次回放、470 fields、45 files、`archive_equal=true`、3 段/3 份回执、PUBLISHED。
- `interruption_after_staged`：4 次回放后失败，远端停在 STAGED，0 回执，`storage_uncertain=true`、`retry_refused=true`、`failed_receipt=FAILED`。
- `terminal_receipt_loss`：10 次回放后删除第 1 份回执，终局 gate 抛 `terminal receipt/Git chain verification failed`，结果 `FAILED`，失败摘要 `present_count=2, missing_first=[1], chain_valid=false, complete=false`，不再 PASS。
- `moved_residual`：1107 B 残件/1 inode 保留、`accounting_uncertain=true`、后续非回执写拒绝、应急回执成功。

运行后无残留 tmpfs 挂载。

## 三、剩余 P0/P1 缺陷（否决主因）：跨段 diff 白名单在推送之后才执行

### 3.1 代码事实与 v10 要求

D v10 对 P0-2 的最小修复明确要求（`D_UH2_ORIGIN200_V10_INDEPENDENT_FINAL_REVIEW.md` 第 50 行）：

> “此约束应在推送前核验实际 index/commit，并在独立冷回读验证该精确父链及 diff，PUBLISHED 仍保持 STATE-only 和当前段逐字节核验。”

v11 实际顺序（`uh2_i08_segment_publication.py` 311–339 行）：

1. `transition()` 先做 `git diff --name-only HEAD`（317 行），只检查**已跟踪工作树修改**；未跟踪文件不在该 diff 中。
2. 322 行调用 `self.ns['cas'](self.writer, old_expected, state, extra, label)`。
3. 被锁定的 `artifacts/D09_I08_ORIGIN144/cloud_execute/driver.py` 的 `cas()`（32–46 行）内部依次执行：写 `extra` 与 STATE → `git add -- DATA` → `git commit` → `git push origin HEAD:REF` → 远端 status 回读。**`push` 发生在 `cas()` 内部。**
4. 326–337 行才执行 `git diff --name-status old_expected target` 白名单检查（`staged diff whitelist mismatch` / `published diff must modify STATE only`）。

因此，对实际 index/提交的白名单核验位于**远端推送之后**。一旦提交内容与 `extra` 名集不一致，v11 能发现并抛错、阻止成功回执与终局通过，但远端 ref 已经被推进到不合法提交；`transition()` 直到抛错前都没有回滚远端（也没有任何回滚设计）。

### 3.2 独立零原生反例 A：未跟踪文件（无竞争、无 mock 时序窗口）

文件：`/root/d_v11_audit/d_v11_independent_tests.py`（SHA256 `9d3f676253f46fc2fd1d9322d13a790d1262ae405e3f74a20a260705f4e629ac`），由 A 未参与编写；结果 `/root/d_v11_audit/d_v11_independent_tests_result.json`（SHA256 `9027280160784d05ca63e9f83c74ec12a941020394a92d8f1657a8151a37f750`）。全程 `native_calls=0`、`guard_u1r_calls=53035`、`real_global_claim_created=false`、`production_ref_created=false`，仅一次性 `file://` bare 仓库、合成 authority 与两段 JCC1b 归档 prefix 重放；tmpfs 挂载均在 finally 卸载，运行后无残留挂载。

场景 `stray_untracked_pushed_then_rejected`：第一段正常 PUBLISHED 后，在第二段 `transition()` 前把**未跟踪文件** `data/segment_00002/unexpected_probe.bin` 放入 writer 的 sparse-checkout 段目录（该路径不被 `git diff --name-only HEAD` 看见，但会被 `git add -- data` 暂存）。结果：

- 第二阶段 `publish()` 抛出 `staged diff whitelist mismatch`（白名单事后拒绝）。
- 远端 ref 已在拒绝前被推进：`remote_tip_before=9bf414b27d213266053cbad49cb5187f8db1726a` → `remote_tip_after=a9b90e35c9ad5db00562595c7fcac305ad447d11`，`remote_tip_moved=true`。
- 远端该提交的 diff 包含非法新增：`A data/segment_00002/unexpected_probe.bin`（以及允许的 STATE 修改/本段 manifest 与对象）；`remote_state_phase=STAGED`、`remote_state_seq=2`。
- 虽然 `p_failed=true`、`p_seq=1`、`receipts_count=1`（不会生成第二段回执或终局 PASS），但远端分支已经带上了包含非法路径的 STAGED 提交。

该反例不需要任何并发或时钟竞争；根因是 `git diff --name-only HEAD` 天然忽略未跟踪文件，而 `cas()` 后续 `git add -- DATA` 会暂存它们。

### 3.3 独立零原生反例 B：预检与推送之间窗口内旧段对象被修改

场景 `old_object_change_between_precheck_and_push`：包装 `Publisher.git`，使 `transition()` 的预检 `diff --name-only HEAD` 返回干净结果后、`cas()` 运行前，对 writer 执行 `sparse-checkout set` 物化旧段并翻转 `data/segment_00001/objects/2b8e74cd...` 首字节（模拟预检后到提交推送前的临时漂移/故障注入）。结果：

- `publish()` 最终抛出 `staged diff whitelist mismatch`，但同样是在 `cas()` 已完成 `commit`+`push` 之后。
- 远端 tip 从 `48e8bbebf0d38e88f1a0c8e60b969c1f0f2e0581` 推进到 `ac1e9f3bb20d50cb67b3559a2df5a938857054e9`；该提交的 diff 实际包含：
  - `M data/STATE.json`
  - **`M data/segment_00001/objects/2b8e74cd254a3903d6497903d6953b93d0e89b285b1a5f7bb713eea6d8f1d6b4`**（旧已发布段对象；该 SHA 确实存在于第一段 manifest 的 `chunks` 集合）
  - `A data/segment_00002/...`（本段新证据）
- 远端 tip 上该旧对象 blob 的 SHA256 已变为 `0842c3c31f089356a5ca0f0a74b220e40a1d16da75b9ff24f021e530a6d55ca5`，与第一段已发布 manifest 期望的 `2b8e74cd254a3903d6497903d6953b93d0e89b285b1a5f7bb713eea6d8f1d6b4` 不一致（`old_blob_corrupted_on_remote=true`、`manifest_expected_old_sha_present=true`）；`remote_state_phase=STAGED, remote_state_seq=2`。
- 同样 `p_failed=true`、`p_seq=1`、`receipts_count=1`（无错误 PASS 回执），但远端已存在一个**实际修改既往已验收段 blob 的新 STAGED 提交**。

### 3.4 已修复部分与缺陷边界

v11 确实修复了 D v10 原样复现的“第二段 STAGED 前旧对象已经漂移”情形（场景 `old_object_existing_drift`）：同一脚本在第二段 `transition()` 之前物化并翻转旧对象，被 `writer has modified tracked paths before transition: data/segment_00001/objects/...` 在推送前拒绝；`remote_tip_unchanged=true`（保持第一段 published `281e8a8d1fa17df9ea8ce405a0d5da7afe7ecbaa`）、第一份回执字节不变、无第二份回执、scratch 保留。PUBLISHED 阶段也有预发布冷树校验（`_pre_published_verify`），可提前拒绝许多损坏。

但“旧已发布段路径/blob 不得被新 STAGED/PUBLISHED 提交改变”的保证必须在**推送前**对实际 index/commit 成立；当前仅在推送后拒绝，不能防止远端分支被写入如反例 A/B 的不合法提交。生产模式下规格要求 one-shot/无重试且禁止强推/重写历史，公开分支一旦被推进到污染提交，后续没有自动恢复路径；因此这不是纯观测问题。修复方向（供 A 参考，不代替实现）：在锁定 `cas` 中把“写 extra/STATE → `git add` → 验证 index 相对 HEAD 的精确白名单与父链 → commit → push”拆开或在 push 前调用独立校验，且白名单校验应针对 staged index/待推提交（`git diff --cached --name-status --no-renames HEAD` 或等价的 commit tree diff），不能只看未跟踪不可见的工作树 diff；同时需覆盖未跟踪/额外文件。并应补充上述两个零原生负控回归测试。

## 四、P0-1（有界 Git scratch / 回执隔离 / filter 拒绝）独立结果

来自同一独立测试脚本 `results.bounded_scratch_and_filter`：

| 测试 | 独立结果 |
|---|---|
| 4 MiB tmpfs 硬边界与主回执隔离 | 挂载总容量 4,194,304 B；在 scratch 内写 5 MiB 实际于 4,194,304 B 已用处触发 `ENOSPC`（errno 28）；主 `RunStorage` `logical_bytes=0`、`allocated_bytes=0`；同一 storage 向主文件系统写失败回执成功（`receipt_written=true`、`receipt_errors=[]`、内容 `state=FAILED`）。 |
| 生产 Publisher 拒绝非有界 scratch | 普通 `RunStorage` 构造生产 Publisher 被 `production requires bounded git scratch filesystem` 拒绝。 |
| 写前预留 vs 过小 tmpfs | 4 MiB tmpfs 上初始化预留 `110,362,624` B（= `git_segment_reserve(128)`）在写前被 `git scratch reservation exceeds bounded scratch filesystem free space` 拒绝；未创建 initialize 目录、未创建远端 ref，`publisher_failed=true`，主账本 0/0。 |
| filter fallback 拒绝 | `uploadpack.allowFilter=false` 的隔离 bare 上发布被 `Git server does not support blob filter; refusing degraded full-history fetch` 拒绝；远端 ref 不变、`receipts_dir_exists=false`、`p_failed=true`、`p_seq=0`、scratch 残件保留。 |
| 挂载清理 | 两次 tmpfs 测试结束后 `/proc/mounts` 无残留（`mounts_left_after_test=[]`、`mounts_left_after_test2=[]`）。 |

边界：本次和 A verifier 使用的都是 4/8/64 MiB 级 tmpfs fixture 模拟，未在真实 512 MiB 生产路径上运行完整发布；512 MiB 声明常数与 4 MiB 硬上限机制经独立验证。runner 源码中没有卸载 tmpfs 的 `umount` 调用（残件/挂载有意保留供失败审计），运行后需人工/宿主清理，属运维边界而非本次否决主因。filter 降级检测依赖 Git stderr 英文短语 `filtering not recognized`；若服务端静默忽略 filter 或 Git 消息变化，则硬 tmpfs 上限仍在，但“显式拒绝”不保证触发；本次可复现路径已按预期拒绝。

## 五、P0-3（终局回执链 + 远端 tip）独立结果

脚本 `results.terminal_receipt_chain`（两段正常发布后直接调用 `Publisher.verify_terminal`）：

| 负控 | 独立结果 |
|---|---|
| 正常基线 | `terminal_complete=true`、`complete=true`、`chain_valid=true`；恢复后 `verify_terminal=true`、摘要 `receipt_count=2`、`summary_chain_valid=true`。 |
| 删除第 1 份回执 | `terminal_complete=false`、`complete=false`、`chain_valid=false`、`missing_first=[1]`、`present_count=1`（即使远端 tip 仍匹配 `remote_matches_expected=true` 也拒绝）。 |
| 翻转第 2 份回执首字节 | `terminal_complete=false`、`complete=false`、`chain_valid=false`、`error_count=2`（JSON/规范字节错误 + chain head mismatch）。 |
| 截断回执 | `terminal_complete=false`、`complete=false`、`chain_valid=false`、`error_count=2`。 |
| 期望段数多于磁盘回执（2 对 3） | `terminal_complete=false`、`complete=false`、`missing_first=[3]`、`present_count=2`。 |
| 远端 ref 回退到第一段提交 | `terminal_complete=false`、`remote_matches_expected=false`、`remote_tip` 与 `expected_tip` 不同（即使磁盘链 `complete=true`）。 |
| 远端 ref 缺失 | `terminal_complete=false`、`remote_tip=null`、`remote_error="remote ref status"`。 |
| 额外 `segment_99999.json` | `terminal_complete=false`、`complete=false`（由文件数不等于期望值拒绝；注意 `unexpected_files=[]` 且 `errors_first=[]`，因为该名字匹配 `segment_\d{5}\.json` 正则，仅计数检查拦截；终局 gate 不会误放行，但可诊断性有轻微缺口）。 |

另由独立运行的 v11 集成 verifier 证实：runner 在 10 拍结束时删除第 1 份回执后，终局 gate 将其变为 `FAILED`，失败摘要来自磁盘核验 `present_count=2, missing_first=[1], chain_valid=false, complete=false`，不再输出 PASS_FIXTURE。审计附件 `LOCAL_AUDIT.json`/`REMOTE_AUDIT.json` 为独立 create-only 回执附件、结果仅存摘要，在独立集成运行中 45 files/470 fields 一致且结果有界（成功/失败摘要字节数见上文 806→816/822→832 的路径长度差异）。

## 六、容量边界（未宣称 68488 全程容量已证明）

独立脚本 `results.capacity_arithmetic` 复核常数（`matches_preflight_constants=true`）：

- `BUDGET=68488`、`SEGMENT_SIZE=128` → 536 段；每拍 caps 合计 `4096+65536+16384+4096=90112` B。
- 单副本最坏逐拍上界：`68488 × 90112 = 6,171,590,656` B。
- 双副本（本地 + 冷档案）最坏逐拍上界：`12,343,181,312` B。
- 安全存储上限 `STORAGE_BOUND=9,546,563,584` B；双副本最坏值超出 `2,796,617,728` B。
- 独立有界 Git scratch 声明 `GIT_SCRATCH_FS_BYTES=536,870,912`（512 MiB）；每段预留 `git_segment_reserve(128)=110,362,624` B；初始化预留 `16,777,216` B；主文件系统回执预留 `1,048,576` B（1 MiB）。

结论：单副本上界低于 9.546 GB 上限，但双副本最坏情形**超过**上限，超限时只能是 SAFE_STOP/FAILED 安全停止（A 决策文件也如此说明）。真实 GitHub 端点 68488 拍全程配额、吞吐、留存与恢复未在本窗口实测，**不能声称 68488 全程容量已获证明**；本审计的 `BLOCKED_NOT_ADMITTED` 首先由第三节推送前白名单缺陷决定，容量边界是独立保留限制。

## 七、裁决与停止点

- **精确 v11 裁决：`BLOCKED_NOT_ADMITTED`。** 不是因为 v10 三项全部原样未修：P0-1（有界 tmpfs/回执隔离/filter 拒绝）与 P0-3（终局磁盘回执链/远端 tip/附件有界）在本次独立零原生负控中通过，v10 旧对象前置漂移反例也被拦截；但 **P0-2 的推送前实际 index/commit 白名单约束仍未实现**，独立反例 A（未跟踪文件）与反例 B（预检-推送窗口旧段对象修改）均证明远端分支可在被拒绝前推进到修改旧已发布段 blob 或夹带非法路径的 STAGED 提交。
- 未签发真实 D admission JSON；未修改 `CURRENT.md`/`HANDOFF.md`；未创建真实 claim、真实 production ref 或接触真实 GitHub；未提交任何文件。本报告留在工作树，供 A 复核并实施“推送前对 staged index/待推提交验证精确 diff/父链”的有限修复后，再由独立 D 复审。
- 在修复并通过独立零原生负控（包含未跟踪额外文件与预检后漂移两类）之前，禁止任何真实原生 `step_uh2`、真实 68488 运行或真实生产 ref。
