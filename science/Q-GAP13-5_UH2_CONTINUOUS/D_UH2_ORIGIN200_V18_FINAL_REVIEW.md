# D · UH2 Origin200 v18 独立最终复审

- 日期：2026-12-28
- 角色：D（独立审计；非 A）
- 受审分支/提交：`main` / `650ebd5d8682bf3f1a8236ba91ce25fa1e1301b9`（`650ebd5d A: restore full PUBLISHED cold readback in v18 after D v17 block; keep fast batch sync`）
- 前序审查：`D_UH2_ORIGIN200_V17_FINAL_REVIEW.md`（SHA256 `d08dd27ec260f5ee289e440901fc981e3d093eeef647fe169dea59d7dafcb8f5`，`BLOCKED`）
- 裁决：**`ADMIT`**（独立复审接受精确 v18 的 `V18_FULL_PUBLISHED_COLD_READBACK_CANDIDATE`；不替代正式 admission JSON 或用户一次性授权）
- 本轮边界：零原生调用；未修改冻结基座、原始根、旧证据、`CURRENT.md`、`HANDOFF.md`；未创建真实 claim、生产 ref、凭证；未接触真实 GitHub；未提交；全部测试仅使用仓库外隔离副本与一次性 `file://` synthetic fixture。

## 1. 提交与哈希核验

| 对象 | 期望 SHA256 | 实测 SHA256 |
|---|---|---|
| v18 decision `decisions/A_UH2_V18_FULL_PUBLISHED_COLD_READBACK_RESTORED.md` | `79248f9a98ee8b507171896e1ed0063d17351e5f8755319583a0ccb6d4c91de7` | 一致 |
| runner `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py` | `e8f3c71d3bc4f5a5b7e9bdc782e9a9fb16048dfd107b7e2414eb4dcf54b8dd03` | 一致 |
| I08 adapter `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_i08_segment_publication.py` | `ef7993311a8fab8d04dcca28ba8152611792381649508d01317c12ac28a54db5` | 一致 |
| verifier `science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py` | `421a3c2424569407d9911796a24ee57243d725d547040206fe1218d5d78c37f0` | 一致 |
| committed v18 preflight result `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner_v18_preflight_result.json` | `d3337977e4399771fd9b1425affe40317b768d93a83fba77dbeeea1723df1df2` | 一致 |
| committed v18 integration result `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_i08_v18_segment_integration_result.json` | `27a03ff2ecf24268963201732bfdd6c9f3696a3a25399e88f0b49cb2b7d593d5` | 一致 |
| archived v17 review `science/Q-GAP13-5_UH2_CONTINUOUS/D_UH2_ORIGIN200_V17_FINAL_REVIEW.md` | `d08dd27ec260f5ee289e440901fc981e3d093eeef647fe169dea59d7dafcb8f5` | 一致 |

`HEAD` 实测为 `650ebd5d8682bf3f1a8236ba91ce25fa1e1301b9`。相对 v17（`5a9aebc388ca8c2b621b8546a7697f454ce238f7`）的源码差异仅为：

- adapter 删除 `fresh_state_only`，在 PUBLISHED transition 后恢复 `fresh(final,pub,seg)` 与 `_verify_tree(final,..., state_expected=pubstate, staged_pkt=pkt)`；其余 Publisher 逻辑不变。
- runner 仅更新 docstring 版本文字与 `ENGINEERING_LOCKS` 中 adapter 哈希；`fast_persist_bytes`、`fast_mkdir_path`、`fast_archive_context`、`syncfs_path`、每段 `syncfs_path(local)`、cold `syncfs`、压缩线程与续传主循环均未改动。
- verifier 仅更新 `EXPECTED_RUNNER_SHA256`、preflight schema 与输出文件名；55 项测试内容未变。

## 2. 独立 verifier、预检与集成

隔离副本位于仓库外 `/root/d_v18_isolated`（由 `git archive 650ebd5d | tar -x` 提取，源码哈希与上表一致）。

- 精确 v18 verifier 以 `PYTHONHASHSEED=1/2` 独立运行两次：两次 exit 0、stderr 空、stdout 逐字节一致，SHA256 `7dd0e941601a110e75cae0a37025ee6e81fa239d80ab11f94013e8518a6636f5`；内容为 `runner e8f3c71d... tests 55 guard_armed 16 native_calls=0`。
- 独立生成的 preflight JSON SHA256 `9a1dcd1835fbdb104d26224f99d4977a0d3f38c3843b4ef30906a1bdaef09b33`。与 committed `d3337977...` 的结构化比较仅有 2 个字段差异：`long_536_receipt_chain_bounded.bounded_failure_bytes` `822→828`、`bounded_success_bytes` `806→812`，均来自隔离路径 `/root/d_v18_isolated` 比 `/root/chatgpt_asm` 长 6 字节后嵌入收据路径；55 项测试名称/结果、guard、全部容量与策略字段逐项一致。
- 独立 v11 集成（`cd /root/d_v18_isolated && PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=1 timeout 580 python3 -B science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_i08_segment_integration_v11.py`）：exit 0、stderr 空，stdout SHA256 `db392ccb673efd577dc06959681675305e5d5adef2a2fa0bd5e4951a49a66d2d`；`native_calls=0`、`real_global_claim_created=false`、observer phase counts `{age_one:192, gate_one:192, input_one:192}`。`successful_replay` 为 3 段/10 拍/470 字段/45 文件且 `archive_equal=true`；`interruption_after_staged` 保持远端 STAGED、失败回执和 scratch；`terminal_receipt_loss` 为 FAILED、`missing_first=[1]`、`present_count=2`；`moved_residual` 正常。与 committed `27a03ff2...` 的差异仅为隔离临时路径、当前时间生成的 Git commit hash 及其派生收据链/`logical_bytes`（66372 对 66315），全部语义字段一致。

## 3. 独立 targeted tests（零原生，合成 `file://`）

脚本：`/root/d_v18_audit/d_v18_targeted_tests.py`，SHA256 `bf2de492dd2b67592b3a9aa1b5d3f41e3abb72705477407fde6569fa0dd4afe1`；
结果：`/root/d_v18_audit/v18_targeted_result.json`，SHA256 `a6cf1292f2ff1c52df1facc1a194de1b37d609c10115b688eb3385e572e83f9e`。
exit 0、stderr 空；`native_calls=0`、guard 观测 `u1r` 调用 478090 次但无 native call、`real_global_claim_created=false`、`production_ref_created=false`、`real_remote_contact=false`。

### 3.1 fast persist / syncfs 与断电边界

- `fast_archive_context` 内 `arc.persist`/`arc.mkdir` 切换为 fast create-only 版本，10258 B 写入回读一致、mode 600、无 `.partial` 残留；退出上下文恢复 frozen persist/mkdir；fast 路径不调用 fsync/fdatasync。
- create-only 拒绝覆盖既有文件/symlink final/symlink partial；4 MiB+1 拒绝；短写 37 B 后 ENOSPC 时 final 不存在、`.partial` 保留 37 B，`write_all` 收到 `[100, 63]` 两次进度；storage 记录 `12000 / 12500 / 11` 逻辑字节且无 `accounting_uncertain`。
- `syncfs_path` 与 `Publisher._syncfs` 在真实本地目录成功；缺路径抛 `FileNotFoundError`、普通文件抛 `NotADirectoryError`；伪造 `syncfs=-1, errno=EIO` 抛 `OSError(EIO)` 且 fd 只关闭一次；伪造成功时两者各调用一次并关闭 fd。
- 真实 Publisher/runner 两段 4 步：事件顺序每段严格为 `local_sync → publish_start → cold_sync → publish_end`；local sync 时当前段已 CLOSE 且无 partial；fast persist 实际调用 40 次；2 个回执、远端 `PUBLISHED seq=2 count=4`、local==cold。注入 local syncfs EIO 时在 publish 前停止（FAILED 回执、attempt=completed=2、Publisher seq=0、无 segment 回执、远端 tip 不变、claims 已存在）；注入 cold syncfs EIO 时停在 STAGED 之后（FAILED 回执、`publication_uncertain=true`、无 receipt、远端 STAGED）。
- 续传/断电边界：local/cold 未封段残留（含 `.partial`）被 quarantine 后从 receipt 边界重放 `[5,6]`；已 fast 写入且 local syncfs 但未发布的 segment2 被 quarantine 后重放；未封段 page-cache 丢失且无残段时仍从 receipt 边界重放完成。远端已推进到 PUBLISHED seq2 但本地只有 seg1 回执时，以 `history HEAD mismatch` 拒绝且不 quarantine、不写回执。未发现新的断电边界缺口。

### 3.2 正控：v18 恢复完整 PUBLISHED 冷读

正控 `publisher_positive_full_published_cold_proof`：

- `fresh` 实际调用序列为 `["writer", "cold", "final"]`，最后 `final` 拉取 `pub` commit；
- `_verify_tree` 调用为 writer/STAGED 两次（显式 pre-publish 与 transition 内 `_pre_published_verify`）及 final/PUBLISHED 一次，均为 `staged_pkt=true`，final 调用 `state_phase=PUBLISHED`；
- final 完整冷 clone 含 13 个文件，其中 `data/STATE.json` 与 `data/segment_00001/...` 均在，11 个 payload blob 全部存在于 final 对象库并逐字节匹配 STAGED 冷对象与本地原件；
- `pub^==staged`、diff 仅 `data/STATE.json`、segment tree oid 相等、STATE blob oid 改变、local==cold、scratch 退场、`verify_terminal()` 完整。
- 接收据实测临时存储峰值 `measured_peak_logical=158868`、`measured_peak_allocated=1171456`，退场后仅保留 local/cold 6749 逻辑字节。

### 3.3 v17 两个远端 payload 替换攻击在 v18 均被拒绝

| 攻击 | 注入位置 | 结果 |
|---|---|---|
| 5c 后发布替换 | PUBLISHED transition push 已返回后、final 冷读前，替换远端 loose payload blob 内容（路径/oid 不变） | `accepted=false`，`error=RuntimeError: Git operation failed: checkout exit=128`，`git fsck --full --strict` rc=3，实际 blob SHA1 `237c2820...` 与原 oid `4827f43a...` 不符；`publisher_failed=true`、`publisher_seq=0`、`publisher_count=0`、无 receipt、`terminal_complete=false` |
| 5d 发布前替换 | STAGED 冷读后、PUBLISHED transition push 前替换远端 loose payload blob | `accepted=false`，`error=RuntimeError: Git operation failed: checkout exit=128`，`git fsck --full --strict` rc=3，实际 blob SHA1 `237c2820...` 与原 oid `4827f43a...` 不符；`publisher_failed=true`、`publisher_seq=0`、`publisher_count=0`、无 receipt、`terminal_complete=false` |

两者均在 v17 中被错误接受并写回执；v18 的新 `fresh(final,pub,seg)` checkout 下载 payload 时即失败，随后不会写入 receipt、不会推进 `Publisher.seq/count`，`verify_terminal()` 不报告完整。需要精确说明：由于协议在 final 冷读前已推送 PUBLISHED commit，两个 fixture 的远端 ref 此时为 `phase=PUBLISHED`（`postpublished` tip `fad590d4...`，`prepublished` tip `5e738be0...`）；但这是失败停止前的不可回退远端提交，Publisher 本地进度与 receipt 链均未前进，续传路径会以 ahead-of-receipt 拒绝。该顺序是 v18 设计要求（先发布再独立冷读最终树），不是新 P0/P1。

另：writer payload 在 PUBLISHED transition 前被翻转一字节时，仍在 push 前以 `writer not clean before transition` 拒绝且远端保持 STAGED；STAGED 后远端分支 force-update 以 `stale remote head` 拒绝且无回执。

### 3.4 旧证据与真实 claim/ref 未动

- 旧 v12 claim `/var/tmp/uh2_origin200_global_one_shot_claim.json` SHA256 保持 `c2b9e8ac17beeefed0d8ef9e917e72141b93539835081e095083da1211d42ede`。
- 旧 v16 claim `/var/tmp/uh2_origin200_global_one_shot_claim_v13.json` SHA256 保持 `5b3c5d5dbfeaa67a501fdfa4aec4463d737741e6ee0157c9a1c578b85db7552e`。
- 真实 v18 沿用的新 global claim `/var/tmp/uh2_origin200_global_one_shot_claim_v17.json` 仍不存在。
- 旧运行目录 `/root/uh2_origin200_run_20261228_01`（3 个 segment 回执）与 `/root/uh2_origin200_run_20261228_02`（11 个 segment 回执，`segment_00001.json` SHA256 `801c94b7...`、`segment_00011.json` SHA256 `fb35c2a1...`）保留；旧 v12/v16 的 scratch tmpfs 挂载保持原状，无测试新增残留挂载。

## 4. 并发、回归与容量

脚本：`/root/d_v18_audit/d_v18_concurrency_tests.py`，SHA256 `400cf08b7aac1c68854b48cd5ac94159bf187683fd416a5faf21a0985a2f938b`；
结果：`/root/d_v18_audit/v18_concurrency_result.json`，SHA256 `1ceda378c4511acb543daa0832179623216d0ffdd9c4bcdfbb38b64d952d7597`。
exit 0、stderr 空；`native_calls=0`、guard 观测 `u1r` 调用 121998 次、无 native call、无真实 claim/ref/remote。

- 生产机制夹具 4 步完成，2 个 gzip worker `ThreadPoolExecutor-0_0/0_1`、`max_concurrent_gzip=2`；并发输出与串行基线逐字节一致（local 与 remote 均 19 文件相等）；步进始终主线程；bounded tmpfs 已挂载并卸载（`mount_left=false`），无残留线程。
- 注入 event gzip 失败（step2）与 boundary gzip 失败（step1）：均为 FAILED、保留注入错误、attempt/completed 正确、无下一步文件、失败回执存在、无残留线程/mount。
- v18 verifier 55 项测试全部通过，覆盖 P0 回归：`published_integrity_corruption_rejected`（writer 损坏仍先拒绝）、`cross_segment_corruption_rejected`、`prepush_untracked_probe_rejected`、`prepush_late_drift_rejected`、`git_filter_fallback_refused`、tmpfs 容量/ENOSPC、prewrite reserve、claim/收据/终局链、resume 前缀与伪造历史、post-quarantine 计量、536 段收据上限等（详见 seed1/seed2 输出与独立 preflight JSON）。
- 容量边界保持原值且未见新回退：`BUDGET=68488`、`SEGMENT_SIZE=128`（536 段）、CAPS `{attempt:4096,event:65536,boundary:16384,verified:4096}`、`WORST_CASE_SINGLE_COPY_BYTES=6171590656`、`WORST_CASE_DUAL_COPY_BYTES=12343181312`、`STORAGE_BOUND=9546563584`（dual 超限 `2796617728`，策略 `SAFE_STOP_AT_STORAGE_BOUND_NO_RETRY`）、`GIT_SCRATCH_FS_BYTES=536870912`、`RECEIPT_RESERVE=1048576`。
- v18 新恢复的 final 全量冷 clone 只发生在 512 MiB 受限 Git scratch tmpfs 内；`git_segment_reserve(128)=110362624` B 仍小于该 tmpfs，Publisher 每段开始前做 reserve/free 检查、操作后重新测量并在超限/失败时保留残件但拒绝推进。无论 full final clone 增加的临时副本如何，最终 archive 双副本的既有超限边界仍由 `SAFE_STOP_AT_STORAGE_BOUND_NO_RETRY` 明确停止；未发现容量常量或停止条件被放宽。

## 5. 非阻断观察、裁决与复现

- **非阻断观察**：
  1. 两个远端 payload  corruption 反例中，PUBLISHED 远端提交在 final 冷读前已推送，因此拒绝时远端 phase 为 PUBLISHED；但无成功 receipt、无 Publisher seq/count 前进、无 terminal_complete，且后续 resume 会因 receipt 落后而拒绝。这是协议顺序导致的 fail-stop 边界，不构成新的真实 P0/P1。
  2. 隔离副本 preflight 文件哈希与 committed 不同仅来自路径长度嵌入 536 段收据后的两个字节数字段；独立集成输出哈希与 committed 不同仅来自临时路径、时间相关 Git commit 哈希及其派生字段；两者语义逐项一致。
  3. public final 冷读验证的是当前发布段的完整 payload、STATE、manifest 与 STAGED 对象一致性；历史段 payload 的远端对象 id 树绑定仍按 v16 既有实现通过 resume 历史检查，不能把远端视为可被事后任意篡改的敌手。这是单机协作协议继承边界，v18 未引入新缺口。
- **裁决**：**`ADMIT`**。v17 的两个精确远端 payload 替换反例在 v18 均在 final 完整冷 clone/`_verify_tree` 处被拒绝且不产生成功回执/终局完成/Publisher 数值推进；fast persist/syncfs 优化未被回退且断电/错误边界测试通过；续传、历史、并发、P0 回归、容量算术、旧证据与 claims 均保持。未发现新的真实 P0/P1。本裁决仅独立接受精确提交 `650ebd5d8682bf3f1a8236ba91ce25fa1e1301b9` 的 v18 工程候选，不写正式 admission JSON，不创建或替代用户一次性授权，也不授权原生 68488 运行。

复现（全部在仓库外，不提交）：

```bash
# verifier（隔离副本，seed 输出哈希 7dd0e941...）
cd /root/d_v18_isolated && PYTHONHASHSEED=1 PYTHONDONTWRITEBYTECODE=1 python3 -I science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py

# v11 集成（隔离副本，stdout 哈希 db392ccb...）
cd /root/d_v18_isolated && PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=1 timeout 580 python3 -B science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_i08_segment_integration_v11.py

# 独立 targeted 与并发测试（零原生 synthetic file://）
PYTHONHASHSEED=1 PYTHONDONTWRITEBYTECODE=1 python3 -I /root/d_v18_audit/d_v18_targeted_tests.py
PYTHONHASHSEED=1 PYTHONDONTWRITEBYTECODE=1 python3 -I /root/d_v18_audit/d_v18_concurrency_tests.py
```

审计前仓库仅有预先存在未跟踪目录 `uh2_i08_v8_target_fixture_g8zr8pk8/`；写本报告后新增本报告为未跟踪文件，未提交，无正式 admission JSON。
