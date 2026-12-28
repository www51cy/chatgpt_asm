# A · UH2 v10：有界回执链、Git 写前预留与 PUBLISHED 完整性修复

- 日期：2026-12-28
- 继承：`e3a046f5`（D v9 独立复审否决及 A 3 项 P0 复核）、`d7ebc47e`（v9）
- 角色：A（科研经理/工程候选作者）；不是独立 D 最终准入，不是用户 68488 步授权。
- 裁决：**V10_COUNTEREXAMPLE_REMEDIATION_CANDIDATE_FOR_INDEPENDENT_D / BLOCKED_NOT_ADMITTED**。三项 P0 已在零原生预检中修复并复现负控；仍需独立 D 复审与用户一次性授权，禁止原生启动。

## 1. 对 D v9 否决的继承与修复

接受 `e3a046f5` 的独立 D 否决与 A 的实测；三项 P0 均为确定性程序缺陷，不推进机器自然运行。v10 仅修复这些反例及次要字段/状态问题，不改冻结物理、原根、词带、预算、归档接口或科学验收。

### P0-1 有界终点/失败回执与逐段哈希链

- 每段成功 PUBLISHED 且完成最终冷校验后，向运行专属目录 `<result>.SEGMENT_RECEIPTS/segment_NNNNN.json` 逐段写入不可变回执；每份回执带 `previous_receipt_sha256`，以规范化 SHA256 作为链头；单文件上限 `RECEIPT_FILE_CAP=16384 B`（`storage.claim`/create-only、fsync+回读）。
- 最终成功或失败结果不再内嵌 `publication_receipts` 全列表，只写入固定大小 `publication_summary`（schema、段数/回执数、chain_head、最后已发布段/计数/commit/manifest/head、receipt 路径、publisher_failed）。`persist_failure_receipt` 的 64KiB cap 不再被 536 段累计列表挤爆。
- 实测：以既有真实 v8 夹具回执形状构造全部 536 段，写 589,345 B 的 536 份分段回执（每份 <16KiB），链头逐段校验一致；包含该 summary 的成功结果 806 B、晚期失败结果 822 B，均远小于 64KiB；模拟晚期失败三路径（前两路径不可写、第三路径写入）得到 `FAILED` 回执、2 个回退错误并保留结果。

### P0-2 Git 写前容量预留、残件重计与失败回执空间

- `RunStorage` 新增 `reserve/release_reservation/reconcile_tree/max_used`；所有读写/预检/`project`/`checked`/快照都将 active reservation 计入额度。`Publisher.initialize` 在任何 Git 写前预留 `GIT_INIT_RESERVE=16MiB`；`Publisher.publish` 在每段任何 pack/Git/clone/push 写前预留 `git_segment_reserve(size)=8*(size*90112+131072+32768)+16MiB`（128 段时为 110,362,624 B）。预留超出 `limit - receipt_reserve` 或磁盘 free 不足则在写前拒绝，不创建 Git 目录/ref。
- Git 操作成功或失败后均扫描整个 work tree，按唯一 inode 重计已知残件；失败时保留残件并写入 `accounting_uncertain`、禁止任何后续非应急写入；应急失败回执仍可写并使用独立 1MiB 预留。
- 实测：131,072 B 小限额下，`Publisher.initialize` 在 Git 写前被拒绝（错误 `git scratch reservation would exceed storage bound before write`），工作目录无 initialize、bare 无 ref、前后实际分配均 8,192 B；注入 Git push 失败后，initialize 残件保留 200,704 B 分配、`accounting_uncertain=true`、reserved 归零，模拟前两路径不可写时第三失败回执成功写入（2 个回退错误）。这是软件额度预留与失败后记不确定，不宣称对任意 Git 内部临时峰值有数学硬上界；未知超出仍会停下一步且不重试。

### P0-3 PUBLISHED 最终原始对象完整性

- STAGED 冷回读后、任何 PUBLISHED 提交/push 前，对 writer 工作树的 manifest/对象逐字节复核：对象名 SHA256、对象内容与 STAGED 冷对象相等、所有 manifest 文件解压内容等于本地原始与已核验冷副本、CLOSE/STATE 精确。
- PUBLISHED 转换后复核父链 `pub^ == staged`、`git diff --name-only staged..pub == ['data/STATE.json']`（STATE-only diff 白名单），再以独立 sparse/shallow 冷 clone 读取最终 PUBLISHED commit，逐项复核 manifest/对象/原档字节/STATE；只有全部通过才退休 scratch、推进段数/链头并写回执。
- 实测：用既有 JCC1b 单拍历史，于 PUBLISHED transition 内注入 writer 一个对象单字节翻转；v10 以 `tree object hash` 拒绝，远端分支保持 `STAGED`（未推送损坏 PUBLISHED），scratch 保留、无回执推进、无下一拍；合法 10 拍 JCC1b 集成 fixture 仍通过（10 回放、470 字段、45 文件一致、发布链 3 段）。

### 次要字段/就绪状态

- D 与用户授权均须完整且精确包含五项：`production_scope=SINGLE_HOST_COOPERATIVE_V1`、`publication_url=https://github.com/www51cy/chatgpt_asm`、`publication_branch=run/uh2-origin200-<run_id>`、`publication_mode=SYNC_STAGED_COLD_READBACK_PUBLISHED`、`capacity_policy=SAFE_STOP_AT_STORAGE_BOUND_NO_RETRY`。用户缺项或任一项显式冲突均受控拒绝；D 缺项/错项亦拒绝。
- `--validate-authority-only` 分别返回 `missing_d_production_fields`、`missing_u_production_fields`，`production_fields_ready` 仅在 D、用户均齐备精确一致时为真；该状态仍不是正式 D 准入或用户授权。

## 2. 版本与验证

- runner v10 SHA256 `3a0f88728029f586e3c227aa625ab45b9b2f2b6c6ef3f3fa9d9019b7bcef7aa3`
- I08 适配器 SHA256 `ac94deb9da71a847e7ad779411eb7a526e0e466ad3f616a2a72187b3afe21652`
- verifier SHA256 `49ec97d08ac1eca5911f89e170dca0b9f18cb1f1ffa52fa8e7cf2938af8afa82`
- v10 preflight 结果 SHA256 `a4d90b6112d3e79fd9899e6e74de9b02e22c5af2c88b4ed5ef9ee24fbb905b45`
- v10 集成验证器 SHA256 `2830ada9786b3b79171551889bb0b71b61a204b9e61f8ff206b32d10f28b1318`；v10 集成结果 SHA256 `8ad72837fefdacedcda8fc8bcbea714a33f9312d73c473420301f3405afbc7f2`（schema `UH2_I08_V10_INTEGRATION_FIXTURE_1`，native_calls=0）。

验证记录：
- `PYTHONHASHSEED=1/2` 两次执行 v10 verifier：退出 0、结果逐字节一致；`tests 45`、`guard_armed 16`、`guard_forbidden 0`、`native_calls=0`、真实全局 claim 未创建、`native_admitted=false`。
- 45 项 = v9 原 41 项（含原 38 + 生产绑定 3）+ v10 4 项（`long_536_receipt_chain_bounded`、`git_scratch_prewrite_reservation_refused`、`git_failure_residual_uncertain_and_receipt`、`published_integrity_corruption_rejected`）。原 38 项仍通过，包括写前/短写/fsync/回读/路径迁移/hardlink/失败回退。
- 新集成卫生测试：`verify_uh2_i08_segment_integration_v10.py` 用隔离 `file://` bare Git、JCC1b 旧 10 拍历史回放，成功 3 段并生成 3 份链式分段回执；cold 故障停在 4 拍、远端 STAGED、storage_uncertain=true、scratch 保留、重试拒绝；迁移残件 accounting_uncertain=true、下一非应急写拒绝、应急回执成功。
- 只读 `--preflight-only`：tick/cursor=0、tape_tokens=68488、15 冻结锁 + 5 工程锁通过；未运行目标 GitHub 分支小样本测试（已结项），未改变任何真实 claim/生产 ref/D 或用户凭证。

## 3. 阻断与下一步

1. 当前 **BLOCKED_NOT_ADMITTED**；production runner 已具备修复后的生产接合，但无真实 D 最终准入文件、无用户一次性 68488 授权、无真实 claim。草案仍 `DRAFT_NOT_AUTHORIZED_NO_RUN`。
2. 容量/终止声明保持诚实：`STORAGE_BOUND=9,546,563,584 B` 为同步双副本+scratch 的安全停止额度；最坏双副本逐拍上界 `12,343,181,312 B` 仍大于该额度，不保证 68488 全程必成；触发即 `FAILED` 安全停止并保留前缀/残件/回执，不重试、不补拍。真实 GitHub 端点的 68488 全程配额/吞吐/冷恢复留存仍未实测。
3. 下一步仅交独立 D 对精确 v10 提交（含 `e3a046f5` 三 P0 差异、536 段/失败回退/小额度 Git/损坏 PUBLISHED 负控、用户字段 schema）作针对性复审；若 D 仍拒绝，按具体反例继续限定修复，不回到通用门禁平台。独立 D 正式准入与用户本人对精确最终 SHA、指定单宿主 `d282-run:9935e1ac4ec6c9c7`、`run_id`、原根和 68488 拍的一次性明确授权必须同时存在；任一缺失禁止 `step_uh2`/原生调用、真实 claim 或生产 ref。
4. GAP13、U10、共同 Φ 仍 OPEN，Stage 9b/10 未通过；本轮原生转移 0、自然帧 0、机器科学能力增量 0、预算未消费。
