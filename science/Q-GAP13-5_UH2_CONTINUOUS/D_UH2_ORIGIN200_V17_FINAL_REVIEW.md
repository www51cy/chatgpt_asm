# D · UH2 Origin200 v17 独立最终复审

- 日期：2026-12-28
- 角色：D（独立审计；非 A）
- 受审分支/提交：`main` / `5a9aebc388ca8c2b621b8546a7697f454ce238f7`（`5a9aebc3 A: optimize UH2 v17 with page-cache batch sync and state-only final publish readback`）
- 裁决：**`BLOCKED`**（不允许作为 v17 准入；不满足 v16 已建立的 P0-3 PUBLISHED 最终树/原字节完整性要求）
- 本轮边界：零原生调用；未修改冻结基座、原始根、旧证据、`CURRENT.md`、`HANDOFF.md`；未创建真实 claim/生产 ref/凭证；未接触真实 GitHub；未提交；所有测试均为隔离 `file://` synthetic fixture。

## 1. 结论摘要

v17 的 page-cache fast persist、段末 `syncfs(local)`、cold 恢复 `syncfs(cold)`、失败路径、未发布残段 quarantine、续传、并发 gzip、旧证据保留和回归测试均按预期通过，没有发现这些部分的运行时错误。

但 **PUBLISHED 最终读回证明不足**：v17 删除了 v16 在 PUBLISHED 后的整段 payload 冷下载/逐字节校验，改为仅在 writer 侧比较 `staged:data/segment_N` 与 `pub:data/segment_N` 的 Git tree object id、STATE-only diff，再用 `fresh_state_only` 只取 `STATE`。该证明只在“远端 Git 对象库在 STAGED 冷读之后永远保持原对象字节完整”这一额外假设下成立；它没有检查 PUBLISHED 最终树引用的远端 payload blob 是否仍然等于 STAGED 冷读已核验的字节。

独立反例已实际复现：在 STAGED 完整冷读通过之后、PUBLISHED 最终读回之前，把远端 bare Git 对象库中一个 payload blob 的 loose object 内容替换为不同内容而保持对象路径/oid 不变；v17 `Publisher.publish()` **返回成功**、写入 `segment_00001.json` 回执、`verify_terminal()` 报告 `terminal_complete=true`，而远端对象库已被 `git fsck --full --strict` 判定 `hash-path mismatch` / `missing blob`。同一损坏在 v16 的 `fresh(final, pub, seg)` + `_verify_tree(final, ...)` 全量冷读路径中会被读取并拒绝。该缺口与 A 在 v9 P0-3 中被 D 阻塞的“最终只冷读 STATE 不够”属于同一类最终树完整性缺口；v10 用 PUBLISHED 全量冷读修复，v17 又把该最终树 payload 校验移除。

因此 v17 当前只能判 **BLOCKED**。要么恢复 PUBLISHED 后对最终树 payload 的独立字节级验证（并保留优化其他部分），要么由 A/用户/D 明确修改协议安全假设及 P0-3 验收标准，并相应收缩“已 PUBLISHED 段在 cold 读后持久/逐字节冷证”的宣称；在修改前不能准入 68488 真实运行。

## 2. 提交与哈希核验

| 对象 | 期望 SHA256 | 实测 SHA256 |
|---|---|---|
| v17 decision `decisions/A_UH2_V17_PAGECACHE_BATCH_SYNC_AND_FAST_PUBLISH.md` | `eb51a34811fe4fa1fde888339cb9794198c0097e0b843ad1848182de58ad8831` | 一致 |
| runner `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py` | `8b2fb3ea4014e4d0f63e1c7b53d98d6c31054a9f0fb78851b35090f082d29df3` | 一致 |
| adapter `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_i08_segment_publication.py` | `18a2923747cb1dda1171dc5474e4a7f4a62652ab9cdd11fbfad7ecfd4d3b32ea` | 一致 |
| verifier `science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py` | `6fa488fc10db6adc6fa2f816b3825005894a1b7eb5d20d96b871c96cb5f65237` | 一致 |
| v17 preflight result `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner_v17_preflight_result.json` | `2c0835586faea4e673714dadb8a93f52f6a4c02a953570cebc3dee4482965880` | 一致 |
| v17 integration result `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_i08_v17_segment_integration_result.json` | `ef77447a9c78e0cc699f71f79e55dcb27a82662564b8c18416cdd5423c2c97a3` | 一致 |
| v17 preflight 运行副本（隔离路径） | 路径长度导致 bounded receipt 字节数差异 | 语义一致：55 tests、guard_armed=16、guard_forbidden=0、native_calls=0、real_global_claim_created=false |

`HEAD` 实测为 `5a9aebc388ca8c2b621b8546a7697f454ce238f7`；工作树在写本报告前只保留原有未跟踪目录 `uh2_i08_v8_target_fixture_g8zr8pk8/`。

## 3. 独立实测结果

### 3.1 Verifier、集成和预检

- 隔离副本执行 v17 verifier 两次（`PYTHONHASHSEED=1/2`）：两次退出 0、stderr 空、stdout 逐字节一致，SHA256 `4bb9c629af0da80df30520a1c7343f08eb9a2404d7a237d76fb83cf88669c206`；输出为 `runner 8b2fb3ea... tests 55 guard_armed 16 native_calls=0`。
- 隔离副本执行 v11 集成：退出 0、stderr 空、`native_calls=0`、`real_global_claim_created=false`；successful replay 为 3 段/10 拍/470 字段/45 文件且 local==remote，cold-failure 保留 STAGED/失败回执，receipt-loss 终局为 FAILED，moved_residual 保留并记账。输出 SHA256 `b9659954ef8ddfe7651319d8c84b183740d472fd70752aed8f3c2e8ffa79cf22`。
- v17 预检输出确认 `test_count=55`、`guard_armed=16`、`guard_forbidden=0`、`native_calls=0`、`real_global_claim_created=false`、`external_admission=false`；容量算术边界保持 `worst_case_dual_copy_bytes=12343181312 > storage_bound_bytes=9546563584`（超出 `2796617728`），这是继承的容量边界，不是本轮新增缺陷。

### 3.2 独立 targeted tests（零原生，synthetic file://）

脚本：`/root/d_v17_audit/d_v17_targeted_tests.py`，SHA256 `fea31be847d6b29bc2bdb9fa582fa4170cef1315c0c50b90856a3d55382d5d38`。
结果：`/root/d_v17_audit/v17_targeted_result.json`，SHA256 `fac8c30b51a7e0087c5a73711f29e0d2b91cbd4b0f42962b2049d6e278b5b010`。
执行退出 0，stderr 空；`native_calls=0`、`real_global_claim_created=false`、`production_ref_created=false`、`real_remote_contact=false`，guard 观测 `u1r` 调用 478090 次但无一次 native call。

实测覆盖与结果：

- **fast persist/syncfs**：
  - `fast_archive_context` 内 `arc.persist`/`arc.mkdir` 为 fast 版本，禁止 fsync/fdatasync；10258 B 内容写入回读一致、mode 600、无 `.partial` 残留；异常退出后正确恢复 frozen persist/mkdir。
  - create-only 拒绝覆盖既有文件/symlink final/symlink partial；4 MiB+1 拒绝；模拟短写 37 B 后 ENOSPC 时 final 不存在、`.partial` 保留 37 B，`write_all` 收到 `[100,63]` 两次进度；storage wrapper 记录逻辑字节（12000 / 覆盖尝试 12500 / 中途失败 11），回读核对成功且不标记 accounting_uncertain。
  - 实际 `syncfs_path` 与 `Publisher._syncfs` 在本地 ext4 路径成功返回；缺路径抛 `FileNotFoundError`，普通文件抛 `NotADirectoryError`；伪造 libc `syncfs=-1, errno=EIO` 时抛 `OSError(EIO)` 并精确关闭 fd 一次，伪造成功时两者各调用一次并关闭 fd。
- **真实 Publisher/syncfs 顺序**（2 段、4 步、真实 `file://` bare Git）：
  - 事件严格为 `local_sync → publish_start → cold_sync → publish_end`（段 1、2 各一次），local_sync 时当前段已有 CLOSE 且无 partial；fast persist 实际调用 40 次，frozen `arc.fsync_dir` 在 fast context 内被禁止调用；2 个回执写入，远端 `PUBLISHED seq=2 count=4`，local/cold 树逐字节一致。
  - 注入 local syncfs EIO：在 publish 前退出 2，FAILED 回执、attempt=completed=2、Publisher seq=0、无 segment 回执、远端 tip 不变、local segment1 已 CLOSE 且无 partial、claims 已存在。
  - 注入 cold syncfs EIO：STAGED 之后、PUBLISHED 之前退出 2，FAILED 回执且 `publication_uncertain=true`，远端保持在 STAGED，无 receipt。
- **续传/未封段丢失**：
  - local/cold 未封段残留（含 `.partial`）在新 resume 中被 quarantine（moved=2），从 receipt 边界重放 [5,6]，2 个回执完成，resume sync 事件为 local/cold 且均见 segment1、segment2。
  - fast 写入并真实 `syncfs(local)` 但未发布的 segment2 被 quarantine（moved=1），重放 [5,6] 完成。
  - 未封段在 page-cache 丢失后无残段可移动（moved=[]），从 receipt 边界重放 [5,6] 完成。
  - 远端已被推进到 PUBLISHED seq2 但本地只有 seg1 回执时，resume 在 quarantine 前以 `history HEAD mismatch` 拒绝，未移动 seg2、未写 receipt。这是 v16 继承的保守拒绝边界，不是 v17 新增回归。
- **Publisher STAGED/PUBLISHED 证明正控与对抗**：
  - 正控：STAGED 对 writer/cold 做完整 `fresh`，PUBLISHED 仅 `fresh_state_only(final)`；final clone 实际只有 `data/STATE.json` 一个工作树文件，11 个 payload blob 均不在 clone 对象库；writer 侧 parent、STATE-only diff、segment tree oid 相等、STATE blob oid 变化均成立；local==cold；scratch 清除；`verify_terminal()` 完整。
  - writer 在 PUBLISHED 转换前 payload 被翻转一字节：在推送前以 `writer not clean before transition` 拒绝，远端保持 STAGED，无回执。
  - 远端分支在 STAGED 后被 force-update：以 `stale remote head` 拒绝，无回执。
  - **远端 payload 损坏反例（阻断）**：见第 4 节。
- **旧证据/claim**：
  - 旧 v12 claim SHA256 保持 `c2b9e8ac17beeefed0d8ef9e917e72141b93539835081e095083da1211d42ede`；
  - 旧 v16 claim SHA256 保持 `5b3c5d5dbfeaa67a501fdfa4aec4463d737741e6ee0157c9a1c578b85db7552e`；
  - 真实 v17 claim `/var/tmp/uh2_origin200_global_one_shot_claim_v17.json` 仍不存在；
  - `/root/uh2_origin200_run_20261228_02` 保留；其 `result.json.SEGMENT_RECEIPTS` 仍有 11 个已发布段回执（segment_00001..00011），archive/cold/scratch 目录仍在。

### 3.3 并发/回归独立测试

脚本：`/root/d_v17_audit/d_v17_concurrency_tests.py`，SHA256 `037f743ee89c1544b2faec7f004aea3cecb307f846c690b6ed1fde1fb681bc70`；
结果：`/root/d_v17_audit/v17_concurrency_result.json`，SHA256 `a3204c3bc6c3889dd315d849abb5ade1a4fead0f71fc1db2fa25536b033ee5e0`；退出 0、stderr 空、native_calls=0、guard calls 121998、无真实 claim/ref/remote。

- 生产机制夹具 4 步完成，2 个 gzip worker (`ThreadPoolExecutor-0_0/0_1`)，最大并发 gzip=2；并发输出与顺序基线逐字节相等（local 与 remote 均 19 文件一致），无残留线程、bounded tmpfs mount 已卸载。
- 注入 event gzip 失败（step2）和 boundary gzip 失败（step1）：均为 FAILED、保留注入错误、attempt/completed 正确、无下一步文件、失败回执存在、无残留线程/mount。

## 4. 阻断反例：PUBLISHED 最终树 payload 字节损坏未被检测

### 4.1 反例 A：PUBLISHED 推送后、`fresh_state_only` 前损坏远端 payload blob

复现脚本：`/root/d_v17_audit/d_v17_targeted_tests.py` 的 `remote_postpublished_payload_corruption_not_detected`（结果见上）。
操作：在真实 `file://` bare fixture 中，STAGED 完整冷读已通过、PUBLISHED 提交和推送已完成后，把远端 `objects/<oid[0:2]>/<oid[2:]>` 中一个 `data/segment_00001/objects/...` blob 的 loose 文件内容替换为不同的压缩 Git blob（路径/oid 不变）。然后执行 `Publisher.publish()` 的剩余步骤和 `verify_terminal()`。

实测结果：

- `accepted=true`，`p3.failed=false`，`segment_00001.json` 回执已写入；
- 远端分支 tip 等于回执的 `published`，`verify_terminal(local, 1)['terminal_complete']=true`；
- 损坏后的远端对象在解码后计算 blob SHA1 为 `237c2820509e8a513ed90a89f6d4a481886a05b5`，而路径期望 oid 为 `4827f43a7aa411d8f204af30121067a025665a21`；两者不一致；
- 对同一保留夹具执行：
  `git -C /root/d_v17_audit/work/targeted/pub_corrupt_remote_postpush/bare.git fsck --full --strict`
  输出 `hash-path mismatch` 与 `missing blob 4827f43a...`。

原因是 v17 的 PUBLISHED 最终路径（`uh2_i08_segment_publication.py:581-592`）只校验父链/STATE-only diff/writer 侧 tree id，再 `fresh_state_only` 只取 STATE；远端 payload blob 从未在 PUBLISHED 阶段下载或哈希校验，因此损坏被完全遗漏。

### 4.2 反例 B：STAGED 冷读后、PUBLISHED 推送前损坏远端 payload blob

复现脚本：同一脚本的 `remote_prepublished_payload_corruption_probe`。
操作：在 STAGED 完整冷读已经完成、PUBLISHED `transition` 执行前，把远端 `data/segment_00001/objects/...` 的一个 loose payload blob 替换为不同内容，然后让正常 PUBLISHED 推送/读回继续。

实测结果：

- `accepted=true`，无异常，`segment_00001.json` 回执存在，远端最终 ref 为 `b4778f5c1dc943e5526d400c8c69de3c50257165`；
- 对 `/root/d_v17_audit/work/targeted/pub_corrupt_remote_prepublished/bare.git` 执行 `git fsck --full --strict` 同样报 `hash-path mismatch` / `missing blob 4827f43a...`；
- 说明“STAGED 冷读已逐字节验证的 payload 与 PUBLISHED 树相同 Git 对象”这一推理只保证了对象引用 id 相同，没有保证远端实际 blob 字节仍与 STAGED 冷读对象一致。

### 4.3 为何这是 P0-3 阻断而非仅文档边界

在 v16（及 v10 的 P0-3 修复）中，PUBLISHED 之后会调用 `fresh(final, pub, seg)` 完整 shallow/sparse 冷读最终树，并 `_verify_tree(final, ..., local, cold, ...)` 校验 manifest、对象集合、每个对象哈希以及恢复后的原始字节；远端 payload blob 损坏会在最终读回被 Git 哈希/字节核对发现，不会写成功回执。v17 为实现“避免重复下载整段 payload”而删除了该全量最终验证，仅保留 writer 侧树对象 id 比较与 STATE-only 冷读。这使“PUBLISHED 最终树对象未变/先前 STAGED 冷证字节仍成立”的证明依赖于额外的远端对象库不可损坏/不可变更假设，而该假设既未被协议声明为可接受弱化，也没有被任何检查覆盖。

若保留 v17 优化，必须二选一：

1. 在 PUBLISHED 后恢复对最终远端树 payload 的独立字节级验证（v16 的完整冷读路径，或其他能真正验证远端实际 payload 字节/writeback 完成的方法）；或
2. 由 A/用户重新明确协议边界与 P0-3 验收标准，承认远端已有对象在 STAGED 冷读后可能损坏且系统不检测，并删除/收缩“已 PUBLISHED 段在冷读后逐字节持久”的宣称；在此变更被独立确认前不应准入真实 68488 运行。

## 5. 其他观察（不作为独立阻断）

- `uh2_i08_segment_publication.py` 模块 docstring（第 5 行）仍写“verifies STAGED and PUBLISHED cold trees byte-for-byte”，PUBLISHED 代码上方注释（约 584-586 行）也仍写“exact manifest/objects/bytes must equal”；与 v17 实际 STATE-only 读回不一致，应修正，避免归档语义误导。
- `fast_archive_context` 下 quarantine/oversize 残件的写入没有单独 `syncfs`；断电时失败回执/已发布前缀保持，但 quarantine 页面缓存权益由未同步页缓存承担。若该残件要求掉电后可用，需要补充边界说明或同步策略。
- `remote_published_ahead_of_receipt_refused` 显示远端已 PUBLISHED 但本地未落 receipt 的窗口会在 resume 以 `history HEAD mismatch` 拒绝（继承 v16）。这与决策中“从最后远端 PUBLISHED 段恢复”的表述存在需澄清的保守窗口。
- 未进行真实硬件断电测试；已验证实际 ext4 `syncfs` 调用成功路径、fake libc 失败路径、段末顺序、cold syncfs 顺序和 local/cold 错误中止行为。真实远端的断电/崩溃/网络错误及硬件 writeback 语义仍是未证边界；容量双副本超限边界也与 v16 相同（最坏 12,343,181,312 B > 9,546,563,584 B）。

## 6. 最终裁决

**`BLOCKED`**。

独立实测确认 v17 的 fast persist/syncfs 机制、失败与续传路径、并发/回归、旧证据保留和 STATE-only 正控均可运行；但存在可复现的最终树 payload 损坏反例：v17 在 PUBLISHED 后仅做 writer 树对象 id 与 STATE-only 冷读，不验证远端最终 payload blob 字节，能够对损坏的远端 PUBLISHED 最终树返回成功、写入回执并报告 `terminal_complete=true`。该缺口违反 v16/v10 已建立的 P0-3 最终树完整性验收要求，必须先修复（或完成协议边界的正式重新裁决）后才能进入 v17 准入。

本报告仅为独立 D 复审结论；不写正式 admission JSON，不提交。
