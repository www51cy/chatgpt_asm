# A · UH2 v20 快速锚定档案校验与 v19 预 claim 中止

- 日期：2026-12-29
- 角色：A（科研经理；独立 D 审查候选，不替代 D 准入/用户授权）
- 状态：**CANDIDATE_FOR_INDEPENDENT_D_REVIEW**；未创建 v20 正式 claim/结果；v19 运行已在中止前无任何 claim/证据写入。
- 承接：独立 D 已对 v19 精确提交 `2037ee2f...` 给出 `ADMIT`（报告 SHA256 `287bc308...`，已归档于提交 `396a1429`；正式 D admission `e5386b8a`，用户授权 `73c5e623`）。

## 1. 发生了什么（实际运行事实）

- 2026-12-29 11:45 UTC 启动已授权 v19 恢复运行（日志在 `/root/uh2_origin200_run_20261228_03/runner_v19.stdout.log`/`stderr.log`；结果退出码文件 `runner_v19.exitcode=143`）。
- 进程在进入 recovery branch 后、**writing no new claim/result/receipt/journal 之前**，对 local/cold 32128 拍前缀执行 `archive.audit` 的逐事件 `verify_event` 重算。单次进程运行 46 分钟后仍处 local 前缀 audit（CPU 99.9%），按当时进度预计恢复前缀约 1–2 小时、终局 68488 拍双份 audit 再约 4–5 小时，成为与网络传输无关的主要耗时/阻塞。
- 2026-12-29 12:31 UTC 主动停止该进程（143），检查确认 **所有 v19 新路径均不存在**：`/var/tmp/uh2_origin200_global_one_shot_claim_v19.json`、`result_v19.json`、`claim_v19_local.json`、`claim_v19_remote.json`、`result_v19.json.SEGMENT_RECEIPTS`、`RECOVERY_JOURNAL.json` 均不存在；新 scratch tmpfs 为空并已卸载；v18 旧证据、旧 claims、三处旧 scratch 挂载未动；v19 已提交的 D 报告/admission/user 文件保留为历史，不删除、不改写。
- 因此 v20 使用新的全局/本地/远端 claim 路径和新的 `result_v20.json` 路径，不重用 v19 未消费的路径，保持一次性绑定清晰。

## 2. v20 工程变更

- runner 新增 `fast_archive_verify(base, expected_root, expected_count, expected_head, archive_mod)`，仅用于 recovery 模式的恢复前缀与终局档案核验：
  - 精确 top-level 白名单仅 `identity.json`、`boundary_00000.json.gz` 与 `segment_00001..N`；
  - identity 规范/根哈希；root boundary gzip/raw SHA256 与 canonical root world；
  - 逐段 CLOSE canonical、segment/start/end/previous CLOSE 链、root、精确文件清单（含有序步号及四种 kind）与磁盘 inventory，CLOSE entries `bytes`/`sha256`/`raw_sha256` shape；每个文件读取并核对 `bytes` 与 `sha256`；attempt/verified 的 raw_sha256==sha256；local 与 cold 分别独立通过同一 CLOSE 锚点（因此逐文件字节一致）；final CLOSE head==expected head；最终 boundary 解压并 `restore_uh2` 验证 canonical checkpoint 与 `tick=cursor=expected_count`；返回 `verified/closed/head/fields/tail/end_checkpoint_sha256/terminal`。
  - **不做逐事件物理重放**：不验证每个中间 event/boundary 的 `raw_sha256`（只验证压缩文件 bytes/sha256 与 entry shape），不调用 `verify_event`；`fields` 使用固定事件 schema 字段数 47 × 步数（与 archive.audit 在真实前缀及小夹具上实测一致：32128 拍 = 1,510,016）。最终世界经独立 restore 校验；事件压缩字节仍被 CLOSE SHA256 与回执链/远端提交锚定。
  - 在真实 v18 前缀上实测：单份档案约 18.3 秒（local 与 cold 各自 128512 文件/441,407,510 字节，end checkpoint `6cdb1f46...` 与 D 独立快速只读结果一致；fields=1,510,016），对照此前 `archive.audit` 46 分钟仍未完成 local 单份。
- runner recovery branch 与 recovery 终局审计改用 `fast_archive_verify`；非 recovery 旧路径保持原 `archive.audit`。
- `GLOBAL_CLAIM_PATH` 改为 `/var/tmp/uh2_origin200_global_one_shot_claim_v20.json`；v20 目标路径：`result_v20.json`、`claim_v20_local.json`、`claim_v20_remote.json`，archive/cold 根不变。
- verifier：新增 `v20_fast_archive_verify_equivalence_and_tamper`（与 `archive.audit` 的 verified/closed/head/fields/end_checkpoint 等价、额外文件与篡改字节拒绝）；preflight schema/file 改为 v20，共 62 项测试；其他 v19 缓存/恢复/P1 回归全保留。
- 其余物理、冻结基座、原始根、预算 68488、segment_size 128、存储/回执/停止策略、缓存/恢复语义、旧证据保留均不变。

## 3. 恢复绑定（与 v19 相同，仅使用 v20 新路径）

v18 failure result SHA256 `2afe26db...`；v18 claims SHA256 `f1ddc7c7...`；receipts 250 chain/last receipt SHA256 `39d555c0...`；v18 runner `e8f3c71d...`；v18 D admission `c72866a0...`；v18 user authorization `ae73b4b3...`；failed_segment 251 count/attempt 32128；远端 PUBLISHED commit `5b4d0ca8...`、STAGED `7d558e0a...`、previous `6df43853...`；remote state 为 `seq=251,count=32128,head=8371ec0b...,manifest_sha256=46bd7b21...,phase=PUBLISHED`（详见 `UH2_ORIGIN200_V18_FAILURE_DIAGNOSIS.json` 与 v20 D admission 候选）。
- v20 cap 约束/验证顺序同 v19 修订后：先只读验证旧证据、local/cold 前缀（现为 fast）、world；再远端 parent/STATE/tree/fresh payload 验证；成功后写新三路 claim、复制 prefix receipts、追加 recovery receipt、finalize、写 journal；失败保留已验证旧前缀会计与 `publication_uncertain=true`，远端失败不写新 claim。

## 4. 待独立 D 审查与授权

- 需 D 对 v20 精确候选提交独立审计，重点复核 `fast_archive_verify` 的证明边界（字节/清单/CLOSE 链/world；不重放语义）与 v19 中止无证据写入事实；D 通过后由 D 记录新 review/admission，用户事项按同一 `我授权你独立完成所有` 持续授权绑定 v20 精确提交与 D admission（新路径/新一次性 claim）。
- 未获 v20 D admission 与绑定 user authorization 前，不执行 v20。
