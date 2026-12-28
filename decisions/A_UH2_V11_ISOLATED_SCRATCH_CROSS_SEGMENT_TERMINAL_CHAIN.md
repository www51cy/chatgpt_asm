# A · UH2 v11：隔离有界 Git scratch、跨段历史保护与终局回执链实证

- 日期：2026-12-28
- 继承：`dd897a4c`（D v10 独立正式复审否决及 A 复核）、`dfdae2fe`（v10）
- 角色：A（科研经理/工程候选作者）；不是独立 D 最终准入，不是用户 68488 步授权。
- 裁决：**V11_TARGETED_P0_REMEDIATION_CANDIDATE_FOR_INDEPENDENT_D / BLOCKED_NOT_ADMITTED**。v10 三项新 P0 的修复已进入 v11 代码与零原生实测；仍需独立 D 复审与用户一次性授权，禁止原生启动。

## 1. 对 D v10 否决的逐项修复

### P0-1：真正隔离 Git 写入额度与应急回执空间（替代纯账本预留）

- 生产 `run_authorized(production=True)` 在 claims/任何原生调用前，实际挂载独立 **tmpfs** 到派生路径 `<result>.PUBLISH_SCRATCH`（默认 `GIT_SCRATCH_FS_BYTES = 512 MiB`），校验：挂载点存在且为独立文件系统（与 result/local/remote/claim 父目录 `st_dev` 不同）、实际总容量不超过声明额度；挂载失败在 claims 前拒绝。所有 Git 工作区/浅克隆/对象/临时文件均只落在此有界文件系统内。
- `RunStorage` 新增 `bounded_scratch_root/cap`：scratch 路径不进入主档案/回执额度（`logical`/`allocated` 保持主文件系统/本地与冷档案/claims/receipts 的 STORAGE_BOUND 口径），并单独输出 `bounded_git_scratch`（总容量、已用、可用）；主文件系统的 1 MiB 回执预留不再会被 Git scratch 侵占。tmpfs 满时内核直接 ENOSPC，超限文件系统写入/失败均保留残件、标记 `accounting_uncertain`/保留 scratch，不重试、不进入下一拍。
- `Publisher` 生产模式强制要求 storage 提供 bounded scratch root 且 work 位于其中；Git fetch 若服务端不支持 blob filter（原 stderr 含 `filtering not recognized`）直接抛出 `Git server does not support blob filter; refusing degraded full-history fetch`，禁止降级到不受本段预留约束的全历史 pack。
- 实测：
  - 4 MiB 独立 tmpfs 内尝试写入 5 MiB，实际内核在 4,194,304 B 已用处 ENOSPC；主 `RunStorage` logical/allocated 均为 0；同一 storage 对主文件系统写失败回执成功。
  - 8 MiB tmpfs 上 16 MiB 初始化预留被写前拒绝（`reservation exceeds bounded scratch filesystem free space`），无 initialize 目录、无 bare ref；64 MiB tmpfs 上生产 `initialize` 成功且主账本仍 0、scratch 已用 >0。
  - 允许降级 `uploadpack.allowFilter=false` 的隔离 bare 上，发布/git fetch 被 `blob filter` 拒绝，残件保留、无成功回执；故障注入 Git push 失败时，残件保留在 bounded scratch，主账本为 0、`accounting_uncertain=true`，前两路径不可写时第三失败回执在主文件系统写入成功（2 个回退错误）。

### P0-2：跨段发布不得破坏既往已验收原件

- `Publisher.transition` 在每次提交前后增加显式树/差异检查：
  - 提交前要求 writer HEAD 恰为本次 expected，且工作区相对 HEAD 无任何已跟踪路径修改；
  - STAGED 提交的父提交必须为上次 expected；`git diff --name-status old..new` 必须**恰好**等于允许集合：本段 `extra` 中新增的 manifest/对象路径（状态仅 `A`）及 `STATE`（仅 `M`），任何旧段路径修改/删除/新增均拒绝；
  - PUBLISHED 提交父为 STAGED，且 diff 仅 `M data/STATE.json`；结束后仍执行本段最终冷树逐字节核验（manifest/对象/本地原档/STAGED 冷对象）。
- 回执增加 `previous_published_commit` 字段；首段等于初始 UNARMED head，其后等于上一段 `published`；终局链校验检查该字段。
- 实测：两段 JCC1b 历史回放 fixture 中，第一段正常 PUBLISHED；在第二段 STAGED 前对 writer 物化并翻转旧段 201 B 对象首字节，第二段 transition 在推送前以 `writer has modified tracked paths before transition: data/segment_00001/objects/...` 拒绝；远端 tip 保持第一段 PUBLISHED，第一段回执保留、无第二段回执，scratch 保留/不确定。此前 v9/v10 的当段对象损坏测试仍被拒绝。

### P0-3：终局实际核验全部持久化回执链，不把内存计数当作完成

- `Publisher.verify_receipt_chain(local, expected_segments)` 从磁盘逐份读取 `segment_001..N.json`：检查期望数量（68488/128 -> 536）、无缺失/无额外文件、规范 JSON 字节、段序号、`count` 与本地 `CLOSE.json` end/head 一致、`previous_receipt_sha256` 链、`previous_published_commit` 链、首段初始 head，最终链头等于内存记录的 `receipt_chain_head`；结果字段固定有界（缺失序号只保留前 16+计数）。
- `Publisher.verify_terminal(local, expected_segments)` 追加实际读取远端 ref tip 与最终确认的 `expected tip` 相等；返回 `terminal_complete`。运行器在写成功结果前强制调用：若缺回执/链断/远端 tip 不符则抛错，进入失败回执而非 PASS。
- 失败摘要 `publication_summary.receipt_chain` 也来自该磁盘核验（不再只报内存 `receipts`/`seq`），并受固定大小 cap 约束。
- 实测：
  - v10 的 536 段/晚期失败测试保留（536 份分段回执 589,345 B，终点摘要 806 B、失败摘要 822 B，第三路径回退成功）。
  - 删除首段回执后调用 v11 终局核验：`complete=false`、`chain_valid=false`、`missing_first=[1]`、`present_count=1/2`、`terminal_complete=false`；runner 集成 fixture 删除第一段回执后，10 拍回放结束仍被 terminal gate 拒绝，结果 `FAILED`、不再 PASS，失败摘要记录缺失。
- 补充终局大详情问题：成功审计对象 `local_audit`/`remote_audit` 改为独立持久附件 `<result>.LOCAL_AUDIT.json` / `<result>.REMOTE_AUDIT.json`（create-only，记录 SHA256/bytes），结果只存固定字段摘要（附件路径/SHA/bytes/verified/closed/fields/head/end_checkpoint/tail/terminal），不在 64KiB 回执内嵌可变长度 `lineages/productive/halts/revivals` 详情；成功结果实测保持有界，附件内容与本地/冷审计一致。

## 2. 版本与实测记录

| 对象 | SHA256 |
|---|---|
| runner v11 | `4e5054b90d7eb94aa528d0245a2f789c65b85edc2d0afd791bff550ff5062ecd` |
| I08 适配器 | `133312d62b88e08ddd1e05fb79e17decec5014193eab9b3776567f84c921545e` |
| verifier v11 | `4239a3d8b4c9fcd4aff135a8be6864a6d1840e21defc759f9c960a42384128cc` |
| v11 preflight 结果 | `3be3f06ee3c428f97e2522ad1e7c45be7d05d19b5bd44f378893c2ed0997563e` |
| v11 集成 verifier | `f3f4abde5a371436eb5c6e6db8f6bd56e8ee8c706cf1169262c5585db1e0bc82` |
| v11 集成结果 | `d28e2b40e67a0003a13fa04957635d0ebe19019a022defce0cd355c99ac851b3` |

- `PYTHONHASHSEED=1/2` 两次执行 v11 verifier：退出 0、结果逐字节一致；**49 tests**、`guard_armed=16`、`guard_forbidden=0`、`native_calls=0`、真实全局 claim 未建、`native_admitted=false`；15 冻结锁 + 5 工程锁通过；原始根 tick/cursor=0、68488 tokens。
- 新 4 项与 v10 4 项均在 preflight 原件中：`bounded_tmpfs_isolated_receipt`、`git_filter_fallback_refused`、`cross_segment_corruption_rejected`、`terminal_receipt_chain_loss_rejected`；旧 45 项全部保留并通过。
- v11 集成 `verify_uh2_i08_segment_integration_v11.py`（隔离 `file://`、JCC1b 旧 10 拍）：成功 10 回放/470 字段/45 文件一致/3 段链式回执；cold-failure 停在 4 拍、远端 STAGED、storage_uncertain；receipt-loss 完成 10 拍后被 terminal gate 拒绝（`FAILED`，missing_first=[1]）；迁移残件 accounting_uncertain 保留；`native_calls=0`，真实 claim/外部测试 ref 未创建。
- 所有 tmpfs 测试挂载均在测试 finally 中卸载；无泄漏挂载、无真实 GitHub 操作。

## 3. 当前裁决、承载方案与停止点

1. **BLOCKED_NOT_ADMITTED 维持**。当前无真实 D 最终准入，无用户一次性 68488 授权，草案 `DRAFT_NOT_AUTHORIZED_NO_RUN`；禁止任何真实原生 `step_uh2`、真实 claim 或生产 ref。
2. 归档承载方案本轮明确为：限定单宿主 `d282` 同步 GitHub 发布 + 本机独立有界 tmpfs Git scratch（512MiB）+ 主文件系统保存本地/冷档案与回执；不启用未获裁决的本地优先/延后发布，不扩展为分布式基础设施。真实 GitHub 端点 68488 全程配额/吞吐/留存仍未实测，最坏双副本逐拍上界 12.34GB 仍大于 9.546GB 安全停止额度，超限只能 FAILED 安全停止，不保证必然完成。若独立 D 或实际承载方认定该端点无法承载，应直接裁决改用另一实际归档承载方案，而不是继续无限迭代门禁。
3. 下一步仅由独立 D 对精确 v11 提交（含 v10 三项 P0 差异、tmpfs 声明容量、跨段 diff 白名单、终局回执/远端 tip 核验、审计附件）实施针对性复审；若仍拒绝，须给出具体可复现反例；不得自动进入原生执行。
4. GAP13、U10、共同 Φ 仍 OPEN，Stage 9b/10 未通过；本轮原生转移 0、自然帧 0、机器科学能力增量 0、预算未消费。
