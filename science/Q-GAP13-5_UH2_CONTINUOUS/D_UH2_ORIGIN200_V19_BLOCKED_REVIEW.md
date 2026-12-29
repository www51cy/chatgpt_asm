# D · UH2 Origin200 v19 独立最终复审

- 日期：2026-12-29
- 角色：D（独立审计；非 A）
- 受审分支/提交：`main` / `1af3d9b10dce641d882d78cd0d74f60bfd07c69f`（`1af3d9b1 A: v19 production tree cache and v18 segment251 PUBLISHED recovery candidate`）
- 前序基线：`4446979252cdf877be7ab171c1955471d8b8438f`
- 裁决：**`BLOCKED`**（未发现 P0；发现 2 个 P1：恢复失败路径的会计/不确定性错误，以及远端校验前先写新 claim 违反先只读校验约束。本裁决不替代正式 admission JSON 或用户一次性授权，不授权生产恢复或原生执行。）
- 本轮边界：零原生转换调用；未运行 `--execute-after-d-admission`；未接触真实 GitHub、未创建/修改生产 ref、全局 claim、真实结果或远端生产状态；未修改冻结 `bases/U1-R`、旧 v12/v16/v18 证据、`CURRENT.md`、`HANDOFF.md`；未提交。全部测试仅在仓库外隔离副本和临时 `file://` synthetic fixture 中运行。

## 1. 提交、哈希与锁定核验

| 对象 | 期望 SHA256 | 实测 SHA256 |
|---|---|---|
| decision `decisions/A_UH2_V19_CACHE_RECOVERY_AND_V18_SEGMENT251_CONTINUATION.md` | `cfbc6b2e8e151f16af1a6af045d3dc062910ab8a2eeec84e661b57ee474d81e0` | 一致 |
| runner `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py` | `153a4f0dc2e7e8835008779701a3260255dafe1a1d6cef924e1dbcec8cf7333d` | 一致 |
| Publisher `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_i08_segment_publication.py` | `bc2cecba2bd7e457ab8ca228572b4571d9d1f04be80a2bc16eba23db17ffdfd6` | 一致 |
| verifier `science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py` | `2d07c9f92b3f22809eacb7f86413c9afe8c0b9db6bed6404d556a899289102f1` | 一致 |
| committed v19 preflight `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner_v19_preflight_result.json` | `2ef31cbfda89807e06e6fd91d2c7ab473d0c1c53640bba31c0098fe628198080` | 一致 |
| committed v19 integration `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_i08_v19_segment_integration_result.json` | `4fdde48afe75722df97fe2aa719c3ca290cfaa55d01698beddf0d4f241178b15` | 一致 |
| A failure diagnosis `science/Q-GAP13-5_UH2_CONTINUOUS/UH2_ORIGIN200_V18_FAILURE_DIAGNOSIS.json` | `e75547b89c679dbb35561945f90f4d926abfa3eab79626bfb3b69688d66f0d0a` | 一致 |
| v11 integration verifier `science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_i08_segment_integration_v11.py` | `f3f4abde5a371436eb5c6e6db8f6bd56e8ee8c706cf1169262c5585db1e0bc82` | 一致 |

`HEAD` 实测 `1af3d9b1...`。`git diff 44469792..1af3d9b1` 仅 7 个文件、`1124 insertions(+), 26 deletions(-)`：新增 decision、failure diagnosis、v19 preflight、v19 integration 结果；修改 Publisher、runner、verifier。`bases/U1-R`、旧运行/旧证据、`CURRENT.md`、`HANDOFF.md` 均未被本提交修改。

工程锁定实测一致：Publisher `bc2cecba...`；`continuity/window.py` `8885ea4c9a4386c376f4273a2d482d65b6954ea183fcfcb48092de800d179d76`；`db_increment/publication.py` `6353eb124f14fceadb93e552ea7dfa416c02f40b595cd4e2fbf8d99fb4adaa6c`；`window_publish/publish.py` `0c8173bd264384716a068bb5c86957a8869dfac2404ccceced67d6846cd3bba6`；`cloud_execute/driver.py` `fef7e25808558ef5933a29eb5596b1a15991a687e64b36d356e98d0cc60a437d`。

## 2. 独立 verifier、预检与 v11 集成

隔离副本位于仓库外 `/root/d_v19_audit/seed111`、`/root/d_v19_audit/seed222`（由 `git archive 1af3d9b1 | tar -x` 提取，源码哈希与上表一致）。

- 精确 v19 verifier 以 `PYTHONHASHSEED=1`、`2` 各独立运行一次：两次 exit 0、stderr 空、stdout 逐字节一致，`/root/d_v19_audit/seed111_verify.log` 与 `seed222_verify.log` SHA256 均为 `db50e30915e6a14b4f08ec1897bcf292308cb4eaa7c879090f04cf94506414aa`；内容为 `runner 153a4f0dc2e7e8835008779701a3260255dafe1a1d6cef924e1dbcec8cf7333d tests 60 guard_armed 16 native_calls=0`。退出码文件均为 `9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa`（`0\n`）。
- 两次独立 preflight JSON `/root/d_v19_audit/seed111/science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner_v19_preflight_result.json` 与 seed222 对应文件 SHA256 均为 `73c3ad6038faa5a1d28b239dc4d6b803a2d11b2f788193bb74427293bd9418cc`。与 committed `2ef31cbf...` 的结构化比较仅有两个隔离路径长度相关字段：`/tests/long_536_receipt_chain_bounded/bounded_failure_bytes` `838` 对 `822`、`bounded_success_bytes` `822` 对 `806`；60 项测试名称/结果、`guard_armed=16`、`native_calls=0`、`real_global_claim_created=false`、`external_admission=false`、全部容量/停止策略字段逐项一致。
- 独立 v11 集成（`/root/d_v19_audit/integ`，`PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=1 timeout 580 python3 -B science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_i08_segment_integration_v11.py`）：exit 0、stderr 空；stdout `/root/d_v19_audit/integ.out` SHA256 `e60cf303c9f01ecbc0a97e0c5017116b5bb92cf1a88851173b90d3fe5fd23438`（8465 B），stderr SHA256 为空文件 `e3b0c442...`。`native_calls=0`、`real_global_claim_created=false`、观察器 phase counts `{age_one:192, gate_one:192, input_one:192}`；`successful_replay` 为 3 段/10 拍/470 字段/45 文件、`replay_callbacks=10`、远端 `PUBLISHED`、`archive_equal=true`；`interruption_after_staged` 保持 STAGED/失败回执/scratch；`terminal_receipt_loss` 为 `missing_first=[1]`、`present_count=2`；`moved_residual` 正常。与 committed `4fdde48a...`（8435 B）的差异仅来自隔离临时路径、当前时间生成的 Git commit hash 及其派生收据链，以及 `storage_before_receipt.logical_bytes` `66426` 对 `66318`（+108 B 路径长度）；全部语义字段一致。

## 3. 真实 v18 证据只读核验与 v19 真实路径未动

独立脚本 `/root/d_v19_audit/scripts/real_v18_readonly_fast.py`（SHA256 `c09d3cc380a6e3b3418dd8e378942a60acc949b30d9c4478fb07d182ae581e15`）结果 `/root/d_v19_audit/real_v18_readonly_fast_result.json`（SHA256 `7c52ba7bd425aad56b62a23e3e93fb4e0b8bfff630871d161119632a47e441f2`），`status=PASS`、`native_calls=[]`。该方法在真实档案上执行非重放的字节/哈希/回执链/世界恢复校验，未调用会逐事件重算物理的 `archive.audit`，以遵守零原生/零重放边界；候选恢复路径的 `archive.audit` 调用另在合成夹具端到端运行。

- `binding_ok=true`、`validate_recovery_runtime_pass=true`；旧 v18 result SHA256 `2afe26db045993e5eba52da7a60d78220f7c760c162817cd027c670587dcf913`，`FAILED`、`completed=attempt_count=32128`、`segment_payload_local_bytes=466317473`、`segment_payload_mirror_bytes=464447887`、错误 `Git operation failed: fetch exit=128`、`publication_uncertain=true`。
- 旧三路 v18 claim 均为 `f1ddc7c772332d1c7d758bbbe866a5a9c5f6f2dac36ccae4369fc41865cfbbc0`；250 份回执 chain valid/complete，chain_head/last_receipt `39d555c08415f6d3b0068e3e87b9f9d99b29f4b3a0e2c6b82ba764b1325bc909`，last segment250 count32000 head `2277d20a87e2448c41b38942aed276de8b27f4dc7d5d6df7e966d20764721144`、published `6df43853e04b39279f69b6340b2142af31812e0c`；initial head `9fb2b552cb9592db1bb5053ab1b33a00f621fa44`。
- local/cold 128512 个 segment 文件核验无坏项，总文件字节 `441407510`；`segment_00251/CLOSE.json` local 与 cold SHA256 均为 `8371ec0bddabd4bac5c522d8f2abd82f0244ab00c901424eda899d2c860c86ef`，与远端 state head 一致；start/end `[32001,32128]`、previous 匹配 receipt250、root identity 一致。
- boundary32128 gzip SHA256 `4161a5a80a6d824138df15410862aff76de6566ec0ab13d905536b0657944657`，raw SHA256 `6cdb1f46be8f111b14688efd3bf00d6d34038a363da283765c99b13484081791` 等于 CLOSE `after_checkpoint_sha256`；restore 世界 canonical 检查通过，`tick=cursor=32128`、`tape_len=68488`、`root_sha256=e941beb38a11d2e982d01ee6ea7f766b7c52b25b011717a77772fbbd7309c75e`。
- `/var/tmp/uh2_origin200_global_one_shot_claim_v19.json`、真实 `result_v19.json`、其 `SEGMENT_RECEIPTS` 目录、`claim_v19_local.json`、`claim_v19_remote.json`、`RECOVERY_JOURNAL.json` 全部不存在；旧 v18 三处 scratch tmpfs 挂载（524288 KiB、mode 700）仍在，未新增测试残挂载。
- A 的 `UH2_ORIGIN200_V18_FAILURE_DIAGNOSIS.json` 中远端 tip `5b4d0ca8...`、staged `7d558e0a...`、state/manifest 等为 A 的 `REPORTED` 诊断，D 按边界未实时连接 GitHub 复核；本地上述哈希和 CLOSE/state head 与诊断一致。

## 4. 独立 Publisher / runner 合成测试（零原生，`file://`）

### 4.1 Publisher 测试

脚本 `/root/d_v19_audit/scripts/indep_publisher_tests.py` SHA256 `642ede8c318d7bd7ee533cb5a42eb71fec2b2edaccbb0d471d0506ef55f8a3da`；结果 `/root/d_v19_audit/indep_publisher_results.json` SHA256 `e22bf36b4cdde9168c6a38483df00a58e6fe902408e6d0cc04774c5fdecd164d`；日志 `/root/d_v19_audit/indep_publisher_tests.log` SHA256 `8eadbd27c0c8fc91c835ef563ac672634574992836b22690067fa7b542c901fe`。exit 0、`passed=7 failed=0 tests_run=7`、`guard_events=[]`。

- `v19_normal_cache_multi`：5 段发布，cache cat-file 类型仅 `commit/tree`，每段 payload_chunk_overlap=0；cache 从 seq1 `commit=2,tree=6` 增至 seq5 `commit=6,tree=22`，无 blob；writer/cold/final 各自独立仓库通过 alternates 指向 cache，cold/final 自己的对象库包含 payload，`terminal_complete=true`。
- `v19_loose_corruption`：`pre`、`post`、`state_post` 三种远端 loose 替换均在 checkout 以 `Git operation failed: checkout exit=128` 拒绝，`publisher_failed=true`、receipt 数仍为 1、cache_base 不变、cache 仅 commit/tree；`state_post` 远端 phase 为 `CORRUPT_STATE_BLOB`，pre/post 为 `PUBLISHED`（协议先推 PUBLISHED 再 cold 校验的既有边界）。
- `v19_cache_update_order`：调用顺序为 writer verify、writer verify、final verify、cache_update；注入 cache_update 失败后 publisher failed、seq/count=0、无 receipt、cache_base 不变，远端已为 PUBLISHED 但未回执（fail-closed，见 P2）。
- `v19_prepush_untracked_rejected`：writer 额外未跟踪文件被 `writer not clean before transition` 拒绝，远端 tip/seq、receipts、cache base 均未变。
- `v19_transient_retry`：fetch/ls-remote/checkout/show 仅对 production 瞬时网络错误重试，超时分别 1800/600/1800/1800；push、commit、status、非瞬时错误、非 production、blob filter 降级均只尝试一次并拒绝。
- `v19_tmpfs_bound`：4 MiB 隔离 tmpfs 实测挂载/卸载、主账本不计 scratch、reserve 超限拒绝、直写命中 ENOSPC。
- `v19_direct_recovery`：错误远端 commit/previous receipt 在 cache 创建前拒绝；错误 expected state 拒绝且 receipt 目录不创建；正控恢复 + finalize + 续传 segment3 成功（10 拍、3 回执、terminal_complete=true、local/cold 旧前缀未变、旧 receipts 未变）；远端 payload/STATE loose 损坏、三类 foreign 历史（段内多余、段外多余、段树不一致）均拒绝且不写回执目录/不改变旧 local/cold/receipts。

独立 loose 复核脚本 `/root/d_v19_audit/scripts/recheck_publisher_loose.py`（SHA256 `a3f092c381e225a92151e2cfda6fda8ff3e33e34b0bc48cca25b8ebd12888021`）结果 `/root/d_v19_audit/indep_publisher_loose_recheck.json`（SHA256 `53f6b6b91bf5d524016ed9892119658e40a0bb73f09dc3baa58a5f54244dae96`），日志 `indep_publisher_loose_recheck.log`（SHA256 `83eef8edc67b9f1cce027d8806af369f9698fda695d5de7391324b3ea9b1a45b`），`status=PASS`，三模式结果与上一致。

### 4.2 runner 恢复测试

脚本 `/root/d_v19_audit/scripts/indep_runner_recovery_tests.py` SHA256 `b8185a9f4894b5c13feb0d459ba54030dadef22a4cc9613a1f0f8565c37f5783`；结果 `/root/d_v19_audit/indep_runner_recovery_results.json` SHA256 `0d393ac173643331e663bf4a8db9c9b7fc4dd9423af1f06495829d8e47617c1f`；日志 `/root/d_v19_audit/indep_runner_recovery.log` SHA256 `a852b973e8b9738e8c3727da0eef8d45f75b3a2b8f67dfa8d5f5595970f87a`。exit 0、`passed=5 failed=0 tests_run=5`、`guard_events=[]`。

- `v19_runner_scope_matrix`：95 项 scope 篡改全部拒绝、accepted=[]；`v19_runner_runtime_matrix`：61 项 runtime 篡改全部拒绝；`v19_runner_main_flags`：缺 execute、resume 缺 execute、recover+resume 冲突、缺 binding 4 项均拒绝。
- `v19_runner_negative_cases`：`wrong_remote_commit`、`corrupt_remote_payload`、`wrong_state_head`、`tampered_old_result`、`tampered_old_receipt`、`tampered_local_archive` 均拒绝且旧 v18 证据未改（见 P1）。
- `v19_runner_success`：恢复 segment2（count8）并续传至 10 拍，`state=PASS_PRODUCTION_MECHANICS_FIXTURE_NOT_ADMITTED`、terminal=true、attempt=completed=10、local_bytes=10745、mirror_bytes=20774、receipts 3 份、journal `UH2_V19_RECOVERY_JOURNAL_V1`、recovery receipt `UH2_V19_RECOVERED_PUBLISHED_RECEIPT_V1`、旧证据保持；恢复 cache 含 `blob=2`（仅 STAGED seq2 348 B 与 PUBLISHED seq1 410 B 两个 STATE blob）、`commit=4,tree=14`，segment_00002/00003 payload chunk overlap 均为空。

## 5. 阻断问题（P1）与非阻断观察

### P1-1：恢复阶段失败时结果会计为零，且未校验 binding 字段被提前写入结果

`uh2_origin200_long_runner.py` 在结果初始化后立即从尚未验证的 `rec_binding` 写入 `recovered_segment`、`recovered_count`（1036–1040 行）和 `v18_receipt_chain_head`；而旧前缀的 `attempt_count/completed/local_bytes/mirror_bytes/fields` 直到恢复成功路径末尾才赋值（1189–1192 行）。失败处理（1379–1394 行）直接写出仍未赋值的零值，并把 `publication_uncertain` 写为 `False if publisher is None else publisher.failed`。

可复现反例（均为合成夹具，结果位于 `/root/d_v19_audit/indep_runner_work/runner-neg/attempts/*/result_v19.json`；旧 v18 夹具 result 为 `completed=attempt_count=8, segment_payload_local_bytes=5000, segment_payload_mirror_bytes=4000, publication_uncertain=true`）：

- `wrong_remote_commit/result_v19.json`（SHA256 `edb5b0d619723d0f6ff571626dcb8105e28341521f6e270195c1d038eb82a783`）：错误 `recovery remote tip mismatch`；结果却为 `completed=0, attempt_count=0, segment_payload_local_bytes=0, segment_payload_mirror_bytes=0`，同时 `recovered_segment=2, recovered_count=8`，且三份新 claim 已存在并标记 `DURABLE_VERIFIED`。真实 v18 尺度下应至少保留已验证旧前缀 `completed=attempt_count=32128`、local `466317473`、mirror `464447887`，而不是 0。
- `corrupt_remote_payload/result_v19.json`（SHA256 `acc9b98c77cfb615ad0a7083173c2371fc0e92d7ca64db5299dc08c3151080c4`）：`checkout exit=128`；同样 top-level 会计全 0，`recovered_count=8`，三路 claim 均已写；镜像字节若在 `recover_published` 成功后失败也未加回 `info['restored_bytes']`。
- 早期验证失败 `wrong_state_head`（`23dcf397...`）、`tampered_old_result`（`e1264b82...`）、`tampered_old_receipt`（`8df3ed1c...`）、`tampered_local_archive`（`4c67b835...`）：未写新 claim，但失败结果仍预填未验证的 `recovered_segment=2/recovered_count=8` 与 `v18_receipt_chain_head`，且 `publication_uncertain=false`，把继承的 v18 未决发布时间状态错误报告为 false。

最小修复：移除初始化时对 `rec_binding` 的 `recovered_*` 预填；在 `validate_recovery_runtime` 与 local/cold archive audit/boundary/world 校验全部通过后，立即用已验证的 `old['v18_result']`/`la['fields']` 初始化 `attempt_count/completed/local_bytes/mirror_bytes/fields` 与 `recovered_segment/recovered_count/v18_receipt_chain_head`；在 `recover_published` 返回后把 `info['restored_bytes']` 加到 `mirror_bytes`；失败处理在恢复尚未完成前保留继承的 `publication_uncertain=true`（例如 `(recovery and not recovery_finalized) or (publisher is not None and publisher.failed)`）。补充失败会计断言（成功前失败必须保留已验证旧前缀计数、不得预填未验证字段、恢复未决时 uncertainty 为 true）。

### P1-2：远端校验与新 claim 写入顺序违反“先只读校验再写新 claim”

`decisions/A_UH2_V19_CACHE_RECOVERY_AND_V18_SEGMENT251_CONTINUATION.md` 第 23 行明确“恢复模式先只读核验旧 result/claims/回执/档案与远端父链/树白名单/STATE，再写新 claim”；但 runner 实际在 1114–1121 行先写三路新 one-shot claim 为 `DURABLE_VERIFIED`，到 1142–1143 行才调用 `publisher.recover_published()` 校验远端 tip/parent/STATE/tree/payload（决定文档第 29 行亦描述了当前顺序，与第 23 行及任务要求“remote corruption without mutation/receipt”矛盾）。上述 `wrong_remote_commit` 与 `corrupt_remote_payload` 反例中 `claims_exist={claim_l:true, claim_r:true, global_new:true}`，即远端错误已消耗新的全局/本地/远端一次性 claim；`wrong_remote_commit` 连 `_tree_cache` 尚未创建就已提交 claim。

最小修复：把 `Publisher.recover_published()`（此处仅做读取远端校验和临时 scratch 验证，不写成功回执）移到新 claim `storage.claim` 之前；将 `old`/`la`/`ra` 作为已有审计输入传入，待远端父链/STATE/树白名单/本地冷字节全部验证成功后再写三路新 claim，随后复制 prefix receipt、追加 recovery receipt、`finalize_recovered`、写 journal。增加 `wrong_remote_commit` 与 `corrupt_remote_payload` 断言：拒绝时新 claim 路径不存在（或至少未进入 `DURABLE_VERIFIED` 且无新 claim 文件）、无新 receipt 目录。这样也与第 23 行一致；若保持当前顺序则必须由 A 明确修订决定文档与用户要求，但按现受审要求应判阻断。

### 非阻断观察（P2）

1. 恢复路径 `_tree_cache.git` 实际含 2 个 STATE blob（355/360 行 `git_raw('show', ... cwd=self.cache_path)`；合成夹具 348 B STAGED seq2、410 B PUBLISHED seq1），普通发布路径 cache 无 blob 且无 payload chunk；与 decision 第 28 行“唯一对象集为 commit/tree、测试断言无 blob”的绝对表述不完全一致。未泄露 payload chunk，不构成 P0；建议把 STATE blob 读取移到独立临时元数据仓库，或明确文档和断言仅要求 payload=0、允许最多两个 STATE 元数据 blob。
2. `cache_update(pub)` 失败（第 814 行）发生在最终 verify 成功后，会留下远端 PUBLISHED 而本地无 receipt 的不可回退状态；当前 v19 仅支持精确 v18 segment251 恢复，未来 252+ 若在同位置失败缺少通用恢复入口。现有测试证明 fail-closed（cache base 不变、无 receipt），属运行残余风险。
3. 恢复模式未在 Git scratch 写入前调用 `begin_git_phase`/`reserve`（正常 publish 在 741 行有），仅依赖 512 MiB 有界 tmpfs 的 ENOSPC 与事后 `measure`；建议补预留检查以保持一致。
4. `validate_recovery_scope` 仅检查 `failed_count == failed_segment*SEGMENT_SIZE`，未显式要求 `failed_attempt_count == failed_count`；runtime 后续要求旧 result 的 `attempt_count == failed_attempt_count`，对精确 v18 32128/32128 无放宽，但 scope 自检可显式补上。
5. 真实尺度候选运行时在 runner 1101–1102 与 1321–1322 调用 `archive_mod.audit`，会逐事件重算 `verify_event`；纯读取、无 `u1r.step`（合成 guard `native_calls=0`），但在 32128/68488 事件上代价高，未计入本轮独立真实只读核验（D 采用非重放字节/哈希/链/世界校验）。

### 容量与停止边界

未发现容量常量或停止条件放宽：`BUDGET=68488`、`SEGMENT_SIZE=128`（536 段）、CAPS `{attempt:4096,event:65536,boundary:16384,verified:4096}`、`WORST_CASE_SINGLE_COPY_BYTES=6171590656`、`WORST_CASE_DUAL_COPY_BYTES=12343181312`、`STORAGE_BOUND=9546563584`（dual 超限 `2796617728`，策略 `SAFE_STOP_AT_STORAGE_BOUND_NO_RETRY`）、`GIT_SCRATCH_FS_BYTES=536870912`、`RECEIPT_RESERVE=1048576`；真实 v18 scratch 仍为 512 MiB tmpfs，未发现测试新增残留挂载。

## 6. 裁决与复现

- **裁决：`BLOCKED`**。未发现 P0（树缓存未缓存 payload、PUBLISHED 冷读 payload 替换仍被拒绝、旧 v18 证据/真实路径未动、验证器/集成/锁定/容量保持）；但 P1-1 恢复失败会计/不确定性错误与 P1-2 远端校验前写新 claim 均是可复现的阻断项，精确提交 `1af3d9b10dce641d882d78cd0d74f60bfd07c69f` 不获 `ADMIT`。本裁决不写正式 admission JSON，不创建/替代用户一次性授权，也不授权生产恢复或原生执行。
- 复现（全部仓库外隔离/合成，零真实 GitHub/原生运行，不提交）：

```bash
# verifier 两 seed（输出哈希 db50e309...）
cd /root/d_v19_audit/seed111 && PYTHONHASHSEED=1 PYTHONDONTWRITEBYTECODE=1 python3 -I science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py
cd /root/d_v19_audit/seed222 && PYTHONHASHSEED=2 PYTHONDONTWRITEBYTECODE=1 python3 -I science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py

# v11 集成（stdout 哈希 e60cf303...）
cd /root/d_v19_audit/integ && PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=1 timeout 580 python3 -B science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_i08_segment_integration_v11.py

# 真实 v18 只读核验（PASS，结果 7c52ba7b...）
PYTHONHASHSEED=1 PYTHONDONTWRITEBYTECODE=1 python3 -I /root/d_v19_audit/scripts/real_v18_readonly_fast.py

# 独立 Publisher 与 runner 合成测试（7/7、5/5）
PYTHONHASHSEED=1 PYTHONDONTWRITEBYTECODE=1 timeout 1800 python3 -I /root/d_v19_audit/scripts/indep_publisher_tests.py
PYTHONHASHSEED=1 PYTHONDONTWRITEBYTECODE=1 python3 -I /root/d_v19_audit/scripts/indep_runner_recovery_tests.py

# P1 反例结果
python3 -I -c 'import json; d=json.load(open("/root/d_v19_audit/indep_runner_work/runner-neg/attempts/wrong_remote_commit/result_v19.json")); print({k:d.get(k) for k in ("error","completed","attempt_count","recovered_segment","recovered_count","segment_payload_local_bytes","segment_payload_mirror_bytes","publication_uncertain","claim_status")})'
```

审计前仓库仅有预先存在未跟踪目录 `uh2_i08_v8_target_fixture_g8zr8pk8/`；写本报告后新增本报告为未跟踪文件，未提交，无正式 admission JSON。
