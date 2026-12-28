# A · UH2 v12：推送前 CAS 白名单修复（独立 D v11 否决的剩余 P0）

- 日期：2026-12-28
- 继承：`D_UH2_ORIGIN200_V11_FINAL_REVIEW.md`（独立 D 对 v11 `f630cb86` 的正式否决，报告 SHA256 `8e2478d45278d04dec40a882614a46ec6c7e22e63561b3075291fba8bcc36adf`）、`f630cb86`（v11）
- 角色：A（科研经理/工程候选作者）；本裁决不是 D 准入，也不代替用户 68488 步授权。
- 裁决：**V12_PREPUSH_WHITELIST_FIX_CANDIDATE_FOR_INDEPENDENT_D / BLOCKED_NOT_ADMITTED**。

## 1. D v11 否决的实际缺陷

独立 D（另一独立上下文，非 A；零原生、未改冻结/旧证据、未创建真实 claim/生产 ref）确认 v11 的 P0-1（有界 tmpfs scratch/回执隔离/filter 降级拒绝）和 P0-3（终局磁盘回执链/远端 tip/审计附件）基本通过；但 P0-2 的“推送前实际 index/commit 白名单”仍未实现：

- v11 `Publisher.transition` 先做工作树 `git diff`，随后调用锁定 I08 `cas()`；`cas()` 内部执行 `git add -- DATA`、`commit`、**`push`**；v11 的 diff 白名单检查发生在 `cas()` 返回后，即远端 ref 已被推进之后。
- D 的独立零原生反例：
  1. 未跟踪探针 `data/segment_00002/unexpected_probe.bin` 在 STAGED 前放入 writer，v11 仍将其随 STAGED 提交推送远端，随后才以 `staged diff whitelist mismatch` 拒绝（`remote_tip_moved=true`）。
  2. 预检干净后、`cas()` 前物化并修改旧段对象 `data/segment_00001/objects/2b8e74cd...`，v11 同样先推送修改旧段 blob 的 STAGED 提交，之后才拒绝（远端旧 blob SHA256 由期望 `2b8e74cd...` 变为 `0842c3c3...`）。
- 这两类情况虽不会产生错误 PASS 回执，但一次性/不重试生产模式不能撤销已被改写的远端分支，因此 D 否决 v11。D 报告与结果原件已归档：`D_UH2_ORIGIN200_V11_FINAL_REVIEW.md`、`d_v11_independent_tests.py`（SHA256 `9d3f6762...`）、`d_v11_independent_tests_result.json`（SHA256 `90272801...`）。

## 2. v12 修复

`uh2_i08_segment_publication.py` 移除对锁定 `cas()` 的调用，改为 `Publisher.transition` 内部的**推送前安全 CAS**：

1. 写前检查：writer `HEAD == expected`、远端 status 等于 expected、`git status --porcelain --untracked-files=all -- data` 必须空（捕获预存未跟踪/修改路径）。
2. 只写入白名单路径：STAGED 仅允许 `extra` 中本段 manifest/object 路径及 `STATE`；PUBLISHED 仅允许 `STATE`。写入后检查工作树状态路径集合必须精确等于预期，不得有旧段修改或额外未跟踪文件。
3. 精确 `git add -- <allowed paths>`，**提交前**检查 `git diff --cached --name-status HEAD` 必须精确等于 `{new paths: A, STATE: M}`；检查 staging 后工作树状态没有未暂存旧路径/额外文件。
4. commit 后、**push 前**复核：提交父必须是旧 expected；`git diff --name-status old..target` 必须精确等于预期白名单；用 `git cat-file blob` 逐字节核对已提交 `extra` 与 `STATE` 内容；工作树必须干净（捕获预检后到提交后的漂移）。
5. 再次检查远端 head 仍为 old expected，才执行非强制 `git push` 并回读远端 tip == target。若任何检查失败，**不执行 push**，远端历史不变；失败残件保留，不重试。

原合法发布流程（STAGED 当段冷读、PUBLISHED 当前段全字节冷读、回执链、终局核验）保持不变；冻结物理/根/原词带/预算/归档接口/观察器未改，未新增通用门禁平台。

## 3. 实测与回归

- 新增零原生负控：
  - `prepush_untracked_probe_rejected`：第二段 STAGED 前在 writer 段目录放入 `unexpected_probe.bin`，在推送前拒绝；远端 tip 保持第一段 PUBLISHED，无第二段回执。
  - `prepush_late_drift_rejected`：在干净状态预检之后、旧 `cas` 等价阶段之前（通过 git_raw 钩子）物化并翻转旧段对象；在推送前拒绝；远端 tip 保持第一段，无第二段回执。
  - 原 `cross_segment_corruption_rejected`、`published_integrity_corruption_rejected` 等全部保留并通过。
- `PYTHONHASHSEED=1/2` 两次运行 v12 verifier：**51 tests**（v11 49 + 2 新负控）、结果逐字节一致、`guard_armed=16`、`guard_forbidden=0`、`native_calls=0`、真实 global claim 未创建、`native_admitted=false`；15 冻结锁 + 5 工程锁通过。
- v11 集成 verifier 对 v12 runner/adapter 重跑：`successful_replay` 10 回放/470 字段/45 文件/3 段回执；`terminal_receipt_loss` 删除首段回执后终局 `FAILED`、`missing_first=[1]`、`present_count=2`；cold-failure 4 拍停 STAGED；`native_calls=0`；无残留 tmpfs 挂载。
- D v11 独立反例的两个 push 场景在 v12 安全 CAS 下被推送前拒绝；未重复真实 GitHub 小样本测试，未创建任何真实 claim/生产 ref/D 或用户凭证。

版本哈希：

| 对象 | SHA256 |
|---|---|
| runner v12 | `f59bfc4edadb5ad1011f2a3930986d000938708972cd44de83b0ab8ca30ce116` |
| I08 适配器 | `f50c3855b2f7e8b1d2e37442150a54fc4a8990a9e9f8bceb68b51b8527564ca8` |
| verifier v12 | `62b7208d17d5a4c5504c74ab166eecd4dec936b55fbe94b7f3c455ab5a55e832` |
| v12 preflight | `fc5153e915161df5b8570ef036d1488d7531ffe908f4d1fbdf4831bf428555a7` |
| v11 集成复跑结果 | `3cc9303b5dfdd840f9a5e14bf4200ef2efbfa2dfee714c50d115aa7b322a927d` |

## 4. 当前裁决与停止点

1. **BLOCKED_NOT_ADMITTED 维持**：v12 是对 D v11 否决的限定修复候选；尚无独立 D 对精确 v12 的正式准入，无用户一次性 68488 授权；草案仍 `DRAFT_NOT_AUTHORIZED_NO_RUN`；禁止原生启动、真实 claim、生产 ref。
2. 下一步由独立 D 对精确 v12 提交（v12 CAS 差异、D v11 两个推送前负控、全部 51 项预检、容量边界）进行复审。若 D 接受，仍需用户本人对精确版本、单宿主 `d282`、`run_id`、原根、68488 拍的明确一次性授权；两者同时具备才可执行。
3. 容量边界仍未证明 68488 全程必成：同步双副本最坏逐拍上界 `12,343,181,312 B` 超过 `STORAGE_BOUND=9,546,563,584 B`（差 `2,796,617,728 B`），超限只能安全停止；独立 tmpfs 512 MiB 是 scratch 有界执行空间，不等于远端全程配额/吞吐。真实目标 GitHub 端点全程容量/留存仍未验证。
4. 本轮零原生、零自然帧、零机器能力增量，68488 预算未消费；GAP13/U10/共同 Φ OPEN，Stage 9b/10 未通过。
