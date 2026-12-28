# A · UH2 v9：最终生产接合、容量/终止义务与独立 D 复审请求

- 日期：2026-12-28
- 继承：`6499ef77`（v8 目标端点独立冷回读审计）、`62f7c7e7`（目标端点有限通过）、`56c8c1ed`（v8 接合）、`54613827`（限定单宿主路线 B）
- 角色：A（科研经理/工程候选作者）；不是独立 D 最终准入，不是用户 68488 步授权。
- 裁决：**PRODUCTION_BINDING_CANDIDATE_READY_FOR_INDEPENDENT_D / BLOCKED_NOT_ADMITTED**。生产候选代码已接合，但无真实 D 正式准入与用户一次性授权，禁止原生启动。

## 1. 接受上轮审计并关闭目标端点小样本

接受 `6499ef77` 的独立冷回读审计：目标分支 `test/uh2-i08-d282-v8-20261227-01` @ `48b55b1f...` 的 61 件远端对象、45/45 冷恢复文件、28,378 B、10 拍/470 字段与原生 0 均获独立复核；目标端点有限验收结项，不再重复同类 10 拍传输试验，不再开发通用门禁平台。审计指出的两项剩余：生产接合未完成、最坏容量边界需明确。

## 2. v9 生产接合（零原生代码候选）

改动文件：
- [uh2_origin200_long_runner.py](../science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py) SHA256 `8690d8eccff3224e7f186d941465408eb4e356eca71abaedb9f68504ea0d33a5`
- [uh2_i08_segment_publication.py](../science/Q-GAP13-5_UH2_CONTINUOUS/uh2_i08_segment_publication.py) SHA256 `471585e214fdfc0b814915451c34ae5636744bccfa638bd4fbfba0c116dd06d2`
- [verify_uh2_origin200_long_runner.py](../science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py) SHA256 `8617c9cd8a290d54ecfc0af3cd28f90408ca01cfba6c7fe31ea3718ede707c97`
- [v9 preflight](../science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner_v9_preflight_result.json) SHA256 `e38ef75fa84e16cf116677a656fbd9df2a892655e82daccf380ccbe52685a28f`

实现事实：
1. 生产模式 CLI `--execute-after-d-admission` 调用 `run_authorized(args, production=True)`。仅在该生产模式且 `step_fn is None` 时默认调用 `u1r.unified_history_v2.step_uh2`；fixture/测试路径默认仍拒绝或注入 fake callback。成功状态仅在生产模式+默认原生路径才可为 `PASS_UH2_ORIGIN200_LONG_68488`、`executed=true`；生产模式注入 fake 回调最多为 `PASS_PRODUCTION_MECHANICS_FIXTURE_NOT_ADMITTED`、`executed=false`，防测试冒充。
2. D 准入文件必须显式包含生产字段并与本候选绑定：
   - `production_scope = "SINGLE_HOST_COOPERATIVE_V1"`
   - `publication_url = "https://github.com/www51cy/chatgpt_asm"`
   - `publication_branch = "run/uh2-origin200-" + run_id`
   - `publication_mode = "SYNC_STAGED_COLD_READBACK_PUBLISHED"`
   - `capacity_policy = "SAFE_STOP_AT_STORAGE_BOUND_NO_RETRY"`
   用户授权须包含 `production_scope`、相同 `publication_branch` 和 `capacity_policy`，并沿用 `d_admission_sha256` 绑定 D 文件；其余原字段不变。缺少或不匹配在创建 claim/调用原生之前受控拒绝（`BLOCKED_NOT_ADMITTED`）。
3. I08 `Publisher` 新增明确生产接口 `allow_production=True`：仅接受 `run/uh2-origin200-<run_id>` 生产 ref 与固定 GitHub 候选 URL；测试模式仍仅接受 `test/uh2-i08-*`，两模式互不冒用。`initialize()` 在第一次封段前一次性创建该 ref 的 `UNARMED` 初始状态（`head=sha(local/identity.json)`），推送后立即用独立浅层稀疏冷 clone 回读核验；已存在/不可达即失败，不重试。初始化 scratch 纳入 `RunStorage` 账本。生产首次 `publish` 后沿用既有 STAGED→独立冷读→PUBLISHED 逐段流程；Git 子进程超时 600s（原 120s，容纳慢速端点而不改变失败即停语义）。
4. 生产接合新测试（零原生）：`production_scope_fields_required`（缺失/错 branch/缺用户字段均拒绝）、`production_initialize_before_first_step`（fake step 证明 `initialize` 先于第一次调用，失败回执保存）、`publisher_production_initialize_local_fixture`（本地 bare Git 上真实初始化+冷读回读，状态 `UNARMED`）、`synthetic_chain_execute_blocked`（无生产字段的合成链仍在 claims/native 前拒绝）、`publisher_production_interface` 约束检查。既有 v7/v8 38 项全部保留，共 41 项。
5. 运行 `PYTHONHASHSEED=1/2` 两次 verifier：退出 0、结果逐字节一致、`tests 41`、`guard_armed 16`、`native_calls=0`、真实全局 claim 未创建；`preflight` 仍 `native_admitted=false`。非目标本地集成 fixture（JCC1b 10 拍，既有 `verify_uh2_i08_segment_integration.py`）仍通过：10 回放/470 字段/45 文件一致/迁移残件 `accounting_uncertain=true`，`native_calls=0`。目标 GitHub ref 不重复运行、不改变。

## 3. 容量与终止证据义务（本轮明确）

1. **保留现行同步模式**：本地原始 archive + 冷恢复 archive + Git scratch 共用同一 `RunStorage` 限额 `STORAGE_BOUND=9,546,563,584 B`，其中含 1 MiB 回执预留与 2 GiB 宿主余量。不启用此前仅作为提案的“本地优先、延后全量发布”（需另行裁决），不降低逐段远端冷回读要求。
2. **最坏容量界限（算术上界，不是实际自然输出）**：每拍四件文件 CAP 合计 90,112 B；68488 拍单份逐拍文件最大合计 `6,171,590,656 B`，双份（本地+冷恢复）逐拍文件最大合计 `12,343,181,312 B`，较总上限已超 `2,796,617,728 B`，且未计根、封段清单、目录元数据、Git 内部临时空间。因此当前 cap 是**写前安全停止约束，不是全部 68488 拍必能完成的保证**。
3. 终止行为：每次 `archive_mod.persist/mkdir`、claim、回执、镜像与发布均先预测（逻辑+块估计）后写；超限在写前抛出，运行器进入 `FAILED`、保留已证前缀、失败回执、已创建 claims/残件，`publication_uncertain` 按 publisher 状态记录，不自动重试、不删除残件、不补拍。若在 68488 前触发资源上限，只能产生 `FAILED`/部分前缀证据，不得记为科学 PASS。
4. **未证项**：目标 GitHub 端点的 68488 全程配额/吞吐、Git 内部峰值、完整 68488 冷恢复与长期留存仍未实际验证；本机 923GB 仅本地容量，不等于远端容量。D 必须在该边界下决定是否准入；本候选不声称已证明完整长程必然成功。

## 4. 独立 D 与用户授权仍是硬条件

- 当前没有真实 D 最终准入文件，没有真实用户一次性 68488 授权，未创建真实 claim；`uh2_origin200_long_run_admission_draft.json` 仍为 `DRAFT_NOT_AUTHORIZED_NO_RUN`。
- 下一步仅由独立 D 对精确 v9 提交（含本裁决、runner/适配器/verifier/v9 preflight 哈希及上述容量/终止边界）实施最终准入复审；若 D 认为容量/生产集成/证据义务不满足，必须维持阻断并记录具体反例，不得用本候选或合成测试替代。
- 只有在 D 正式准入归档回读 + 用户本人明确一次性 68488 授权（绑定最终精确 SHA、同一原根/物理、`run_id`、指定宿主 `d282-run:9935e1ac4ec6c9c7`、固定预算、禁止重试）同时存在后，方可在唯一指定单宿主发起一次真实运行；在此之前禁止任何 `step_uh2`/原生调用、真实 claim、真实发布 ref 或预算消费。
- GAP13、U10、共同 Φ 仍 OPEN，Stage 9b/10 未通过；本轮原生转移 0、自然帧 0、机器科学能力增量 0。
