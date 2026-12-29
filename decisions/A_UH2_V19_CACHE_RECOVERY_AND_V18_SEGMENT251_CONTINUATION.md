# A · UH2 v19 生产树缓存加速与 v18 第 251 段 PUBLISHED 未回执恢复

- 日期：2026-12-29
- 角色：A（科研经理；本文件为 A 的增量工程裁决与 D 审查请求，不签署 D 准入，也不替代用户授权）
- 状态：**CANDIDATE_FOR_INDEPENDENT_D_REVIEW**（零新增原生调用；未创建正式 v19 claim/结果/远端 ref）
- 承接运行：v18 `uh2-origin200-20261228-03`，精确受审/授权提交 `650ebd5d...`/`44469792...`，其 v18 执行在完成 32128 拍、250 份回执后于第 251 段最终 PUBLISHED 冷读的 `git fetch` 网络失败（exit=128）停止。

## 1. 实际失败证据与远端只读诊断

事实见 `science/Q-GAP13-5_UH2_CONTINUOUS/UH2_ORIGIN200_V18_FAILURE_DIAGNOSIS.json`（本轮新增只读诊断记录）：

- v18 `result.json` SHA256 `2afe26db045993e5eba52da7a60d78220f7c760c162817cd027c670587dcf913`，`FAILED`、`completed=attempt_count=32128`、`publication_uncertain=true`；v18 三份 claim SHA256 `f1ddc7c7...`；250 份回执链完整，`chain_head/last_receipt` SHA256 `39d555c0...`，最后 PUBLISHED 段 250 commit `6df43853...`。
- 本地档案 `archive/segment_00251` 与 `cold_archive/segment_00251` 均完整封段，`CLOSE.json` 字节一致；v18 已将 segment_00251 恢复到 cold archive 并在推送 PUBLISHED 后才失败。
- 远端只读 `ls-remote` 当前分支 tip 为 `5b4d0ca8fc3993c4a4426538f2dd4c28cd51400a`；远端 `data/STATE.json` 为 `phase=PUBLISHED, seq=251, count=32128, head=8371ec0b..., manifest_sha256=46bd7b21..., staged_commit=7d558e0a...`。
- 远端 STAGED commit `7d558e0a...` 的父为 receipt-250 的 `6df43853...`；抓取的 PUBLISHED commit 树/父、manifest、objects 已在仓库外临时 sparse checkout 中与 local/cold segment_00251 逐字节核对一致（该临时核对仅作 A 诊断；v19 运行时会重新独立验证）。
- 因此缺失的是 `segment_00251.json` 回执及已发布段的正式校验/接续，而不是原生计算结果的丢失；不重放 1..32128 拍。

## 2. 为什么上一步产生这一步（§58 五问摘要）

1. **触发原因**：v18 每段 `fresh` 浅稀疏克隆在仓库历史增大后重复下载全历史 tree pack（约 8 MB/克隆，且每段 3 次），叠加快照网络限速，导致单段耗时升至 18 分钟；最终段在 PUBLISHED 推送后的 final `fetch` 网络失败，未写回执。若直接重跑 v18，剩余 285 段将继续随历史增长而恶化。
2. **继承事实/能力**：保留 v18 全部证据、冻结基座/根/档案、claim/回执/STAGED/PUBLISHED 顺序、pre-push CAS 白名单、有界 tmpfs 与 `SAFE_STOP_AT_STORAGE_BOUND_NO_RETRY`。v19 工程仅改变 Git 传输层缓存与增加显式恢复模式。
3. **新问题**：在保持每段 PUBLISHED payload 字节级冷证（能拒绝远端 loose payload 替换攻击）的前提下，消除每段重复全历史 tree 下载；并在不修改旧证据/claims 的情况下，对 v18 已 PUBLISHED 但未回执的精确段做一次性验证补录并继续未用预算。
4. **能力增量**：树对象缓存只含 commit/tree（不含当前段 payload blob）；writer/cold/final 仍是独立 fresh 仓库，STAGED/PUBLISHED payload blob 必须从远端新下载并由 Git 哈希与本地/冷档案双字节校验；v19 恢复模式先只读核验旧 result/claims/回执/档案与远端父链/树白名单/STATE，再写新 claim（旧 v18 claim 不动）、在新回执目录复制不可变前缀并写带明确 recovery 元数据的 segment_00251 回执，继续 32129..68488。另有只读 fetch/ls-remote/checkout 的有限网络瞬时错误重试（push/commit 不重试）。
5. **失败反证**：若远端链/STATE/tree/字节或旧证据任一不符，v19 必须在 claim/SECTION 校验或恢复验证处拒绝并写新的失败回执，不得补写回执或继续原生；若缓存导致远端 payload 替换攻击漏检，则独立对抗测试应阻断候选。

## 3. 工程变更要点（待独立 D 审计）

- `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_i08_segment_publication.py`：生产模式新增 `_tree_cache.git`（普通段仅 commit/tree，`--filter=blob:none` 且测试断言无 blob；显式恢复的 STAGED/前段 STATE 小元数据 blob 可能保留在该缓存，当前段 payload chunk 永不缓存且必须新拉取）；`fresh(..., base=...)` 在独立 fresh repo 中用 alternates 指向缓存树对象并设置基 commit、shallow 边界与 sparse-checkout；writer 无需下载旧树；cold/final 仍各自对新 commit 做 `git fetch --filter=blob:none`（无 `--depth`，以基 commit 协商仅取增量 commit/tree）并在 checkout 时从远端 promisor 新拉取当前段 payload blob；PUBLISHED 最终 `_verify_tree` 通过后才 `cache_update(pub)`。远端 loose payload 替换（STAGED 后/PUBLISHED 后）本地对抗已复现为 `checkout exit=128` 拒绝、无 receipt、cache_base 不前进。新增 `recover_published()`/`finalize_recovered()`，核验 PUBLISHED->STAGED->前 PUBLISHED 父链、commit tree 差仅 STATE、STAGED 段 tree 白名单精确等于 manifest+chunk objects、STAGED/前段 STATE blob 从远端校验、fresh PUBLISHED checkout 与 local/cold `_verify_tree` 及 archive audit 一致；恢复验证不写旧回执。
- `uh2_origin200_long_runner.py`：新全局 claim 路径 `/var/tmp/uh2_origin200_global_one_shot_claim_v19.json`；`--recover-v18-published-unreceipted` 仅可与 `--execute-after-d-admission` 同用，绑定 D/用户完全相同的 `recovery` 结构（旧 v18 result/claim/回执路径与哈希、旧授权摘要、精确 remote state/commits）；运行时只读校验旧证据并审计 local/cold 档案与边界 checkpoint 世界恢复；创建 publisher 并完成远端父链/STATE/tree/字节级只读验证后才写新三路 claim；在新回执目录复制并校验 1..250 前缀，追加 segment_00251 恢复回执（含 recovery 元数据，不伪造未知历史存储峰值字段），写 new RECOVERY_JOURNAL；不覆盖 v18 result/claims/receipts/scratch；继续原预算至 68488。只读 Git 网络操作有限重试（transient 判定，不改 push/commit 一次性语义），长读超时 1800s。
- `verify_uh2_origin200_long_runner.py`：在原有 55 项上新增 5 项（共 60）：生产树缓存两段正控（断言缓存无 blob、cold/final 基 commit 与 fresh 调用）、远端 payload 替换 pre/post 双反例、恢复正控（错误远端 commit 拒绝、恢复验证、回执与继续 segment3/终局）、恢复 runner 模式端到端合成 v18 失败夹具（新 claims/journal/回执、旧证据字节不变、完成 10 拍预算；另补 D v19 首轮 P1 回归：远端校验前失败不写新 claim、失败会计继承已验证 v18 前缀并保持 publication_uncertain=true）、恢复 runtime/scope 篡改拒绝。preflight 输出改名 `uh2_origin200_long_runner_v19_preflight_result.json`。
- 容量：`BUDGET=68488`、`SEGMENT_SIZE=128`、`STORAGE_BOUND=9546563584`、`GIT_SCRATCH_FS_BYTES=536870912`、`RECEIPT_RESERVE=1048576`、dual worst-case 超限边界均未放宽；缓存位于有界 tmpfs 且实测远小于配额。

## 4. v19 恢复精确绑定（D/用户需逐字段一致）

`recovery` 对象（D admission 与 user authorization 相同）：

- `schema`: `UH2_V18_PUBLISHED_SEGMENT251_RECOVERY_V1`
- `v18_result_file`: `/root/uh2_origin200_run_20261228_03/result.json`
- `v18_result_sha256`: `2afe26db045993e5eba52da7a60d78220f7c760c162817cd027c670587dcf913`
- `v18_claim_files`: global `/var/tmp/uh2_origin200_global_one_shot_claim_v17.json`, local `/root/uh2_origin200_run_20261228_03/claim_local.json`, remote `/root/uh2_origin200_run_20261228_03/claim_remote.json`
- `v18_claim_sha256`: `f1ddc7c772332d1c7d758bbbe866a5a9c5f6f2dac36ccae4369fc41865cfbbc0`
- `v18_receipts_dir`: `/root/uh2_origin200_run_20261228_03/result.json.SEGMENT_RECEIPTS`
- `v18_receipt_count`: 250
- `v18_receipt_chain_head` / `v18_last_receipt_sha256`: `39d555c08415f6d3b0068e3e87b9f9d99b29f4b3a0e2c6b82ba764b1325bc909`
- `v18_runner_sha256`: `e8f3c71d3bc4f5a5b7e9bdc782e9a9fb16048dfd107b7e2414eb4dcf54b8dd03`
- `v18_d_admission_sha256`: `c72866a091ccf2818816e859167a99ed8990d2da4be4b2c4de8461ab539477ca`
- `v18_user_authorization_sha256`: `ae73b4b3b02f79258fbcbb8026bb48992c7f9e0b74838ba34c36fc20ecc6965d`
- `failed_segment`: 251; `failed_count`: 32128; `failed_attempt_count`: 32128
- `remote_published_commit`: `5b4d0ca8fc3993c4a4426538f2dd4c28cd51400a`
- `remote_staged_commit`: `7d558e0a1a73b36c9ee86d98c4b9262119b08b01`
- `remote_previous_published_commit`: `6df43853e04b39279f69b6340b2142af31812e0c`
- `remote_state`: `{"count":32128,"head":"8371ec0bddabd4bac5c522d8f2abd82f0244ab00c901424eda899d2c860c86ef","manifest_sha256":"46bd7b21551c4fb45baffc0be69dd692f3cd3d2e040c54ca5af4fbb6c72c975e","phase":"PUBLISHED","root":"e941beb38a11d2e982d01ee6ea7f766b7c52b25b011717a77772fbbd7309c75e","run_id":"uh2-origin200-20261228-03","schema":"UH2_I08_CLOSED_SEGMENT_FIXTURE_V1","seq":251,"staged_commit":"7d558e0a1a73b36c9ee86d98c4b9262119b08b01"}`

新路径（与 v18 分离）：archive/cold 仍为 `/root/uh2_origin200_run_20261228_03/archive` 与 `cold_archive`；新 result `/root/uh2_origin200_run_20261228_03/result_v19.json`；新 claims `claim_v19_local.json`/`claim_v19_remote.json`；新 global `/var/tmp/uh2_origin200_global_one_shot_claim_v19.json`；新 scratch/回执/journal 由 result_v19 派生。运行 `--recover-v18-published-unreceipted`；`run_id` 保持 `uh2-origin200-20261228-03` 以匹配原 publication branch。

## 5. 边界与待独立审查

- 未进行真实 GitHub 生产执行、未创建 v19 claims/ref/结果；v19 候选需独立 D 审计后由 D 出具正式 admission；用户授权仍须显式绑定精确候选提交与 D admission SHA，且声明同一用户持续授权（2026-12-28 “我授权你独立完成所有”）下的这次一次性恢复接续，不继承/恢复已消费的 v18 授权。
- 网络重试只作用于只读命令 `fetch`/`ls-remote`/`checkout`/`show`；不重试 push/commit、不重放原生步骤、不覆盖旧证据。
- 预估耗时：恢复验证首次树缓存下载约 8–9 MB 一次性 + 后续每段约上传/两次远端 payload 冷读（受宿主机实际 GitHub 链路速率限制，无法在协议内跳过 PUBLISHED 全字节冷证）；不承诺固定完成时刻，但不再随历史段数重复下载全树。
- 独立 D 未核验前，本候选不得执行任何原生 68488/恢复接续运行。


## 6. 独立 D 首轮反馈与修正

独立 D 首轮审查提交 `1af3d9b1` 判 `BLOCKED`（2 个 P1，无 P0；报告 `D_UH2_ORIGIN200_V19_FINAL_REVIEW.md` 保留）：(1) 恢复失败路径会计为 0、早期预填 `recovered_*` 且 `publication_uncertain=false`；(2) 先写新 claim 后做远端校验。本修订提交：
- 远端完整校验移到任何新 claim/证据写入之前；校验失败时不创建新 claim/新回执目录；校验成功后才写新 claim 并复制前缀/写恢复回执/journal。
- 移除初始化时未验证 `recovered_*` 预填；在旧结果/claims/回执/档案/boundary/world 全部验证通过后立即继承 `attempt_count/completed/fields/segment_payload_local_bytes/mirror_bytes`、`recovered_segment/recovered_count/v18_receipt_chain_head`；`recover_published` 返回后才累加 restored 字节；远端回执 `finalize_recovered` 后才置 `recovery_finalized=true`。
- 恢复未完成/失败时保持 `publication_uncertain=(recovery and not recovery_finalized) or (publisher and publisher.failed)`；新增 scope 约束 `failed_attempt_count == failed_count`。
- 文档/注释澄清恢复缓存可保留小 STATE 元数据 blob、永不缓存当前 payload chunk。
