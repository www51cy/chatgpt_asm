# D · UH2 Origin200 v19 独立最终复审（修订提交 2037ee2f）

- 日期：2026-12-29
- 角色：D（独立审计；非 A）
- 受审分支/提交：`main` / `2037ee2f7eb2c9c21e94b0867e4fe537a755610c`（`A: v19 fix D P1 recovery accounting and verify-before-claim order`）
- 前序受审提交：`1af3d9b10dce641d882d78cd0d74f60bfd07c69f`（D 判 `BLOCKED`；原报告保存为 `science/Q-GAP13-5_UH2_CONTINUOUS/D_UH2_ORIGIN200_V19_BLOCKED_REVIEW.md`，SHA256 `f671afde8e1de6ed999ab8ab9a9b5d2c7f305a927e3d069260bd90e9b9ee7b9e`，实测未改）
- 基线：`4446979252cdf877be7ab171c1955471d8b8438f`
- 裁决：**`ADMIT`**（仅针对精确提交 `2037ee2f...` 的代码/证据复查；未发现 P0/P1，剩余 P2 见 §5。本裁决不替代正式 admission JSON 或用户一次性授权，不授权生产恢复、原生执行或真实 GitHub 操作。）
- 本轮边界：零原生转换调用；未运行 `--execute-after-d-admission`；未接触真实 GitHub；未创建/修改生产 ref、全局 claim、真实 v19 结果或远端生产状态；未修改冻结 `bases/U1-R`、旧 v12/v16/v18 证据、`CURRENT.md`、`HANDOFF.md`；未提交。全部测试只在仓库外隔离副本和临时 `file://` synthetic fixture 中运行。

## 1. 提交、哈希与锁定核验

| 对象 | 期望 SHA256 | 实测 SHA256 |
|---|---|---|
| decision `decisions/A_UH2_V19_CACHE_RECOVERY_AND_V18_SEGMENT251_CONTINUATION.md` | `76c8cef97a3189ec61173b85479ab17be6746a710c1abce33eb55cb10d403767` | 一致 |
| runner `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py` | `a9bded81ea77fb11f77ff17afad96b4b453a07637c5cd54bc90802555633e3a9` | 一致 |
| Publisher `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_i08_segment_publication.py` | `2e1c0a91b60596b7879dd9a65f784cc16ce42b3762d9d9926f72507b5fb83670` | 一致 |
| verifier `science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py` | `d1f048cb768268ac81079861f1efe4745296f2c2450ac47faf333fa171e91299` | 一致 |
| committed v19 preflight `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner_v19_preflight_result.json` | `bc12ee46ced5cee69b92b211e1ed42a070fe5f0ff314b03e0eba01feef20823b` | 一致 |
| committed v19 integration `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_i08_v19_segment_integration_result.json` | `01f21f24b1554eef34b6b1d6172e8c7ccc9c86f5d53229b605ee0197d9a8bdc3` | 一致 |
| A failure diagnosis `science/Q-GAP13-5_UH2_CONTINUOUS/UH2_ORIGIN200_V18_FAILURE_DIAGNOSIS.json` | `e75547b89c679dbb35561945f90f4d926abfa3eab79626bfb3b69688d66f0d0a` | 一致 |
| v11 integration verifier `science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_i08_segment_integration_v11.py` | `f3f4abde5a371436eb5c6e6db8f6bd56e8ee8c706cf1169262c5585db1e0bc82` | 一致 |

`HEAD` 实测 `2037ee2f...`。`git diff --stat 44469792..2037ee2f` 为 7 个文件、`1186 insertions(+), 27 deletions(-)`；相对前序 `1af3d9b1..2037ee2f` 为 6 个文件、`114 insertions(+), 53 deletions(-)`（decision、Publisher、runner、verifier、preflight、integration）。未修改 `bases/U1-R`、旧 v12/v16/v18 运行/证据、`CURRENT.md`、`HANDOFF.md`。

工程锁定实测一致：Publisher `2e1c0a91...`；`artifacts/D09_I08_ORIGIN144/continuity/window.py` `8885ea4c9a4386c376f4273a2d482d65b6954ea183fcfcb48092de800d179d76`；`db_increment/publication.py` `6353eb124f14fceadb93e552ea7dfa416c02f40b595cd4e2fbf8d99fb4adaa6c`；`window_publish/publish.py` `0c8173bd264384716a068bb5c86957a8869dfac2404ccceced67d6846cd3bba6`；`cloud_execute/driver.py` `fef7e25808558ef5933a29eb5596b1a15991a687e64b36d356e98d0cc60a437d`。

## 2. 对两项 P1 的代码复查

### P1-1（失败会计与未验证预填）已修正

- 结果初始化不再从 `rec_binding` 预填 `recovered_*`、`v18_*`；恢复模式仅多设 `recovery_mode=True`，并初始化 `recovery_finalized=False`。
- `validate_recovery_runtime` 之后，先完成 local/cold `archive.audit`、`CLOSE`/boundary 校验和 `world.checkpoint()` 恢复校验；随后才从已验证 `old['v18_result']`/`la` 初始化 `attempt_count`、`completed`、`fields`、`segment_payload_local_bytes`、`segment_payload_mirror_bytes`，并写入已验证的 `v18_result_file`/`v18_result_sha256`/`v18_receipt_chain_head`/`recovered_segment`/`recovered_count`。早期校验失败时这些字段保持初值（0/None），不再预填未验证 binding。
- `publisher.recover_published` 返回后才执行 `mirror_bytes += info['restored_bytes']`；`mirror_bytes` 会计语义与真实 v18 一致：真实 v18 `local-mirror = 466317473 - 464447887 = 1869586` 恰等于 `segment_00251` 本地 payload 文件字节（含 `CLOSE.json`；非 CLOSE `1770342` + CLOSE `99244`），恢复验证成功后加回该段 restored 字节即回到 `466317473`。
- 失败说明改为 `publication_uncertain=((recovery and not recovery_finalized) or (publisher is not None and publisher.failed))`。恢复未完成即失败时保持 `true`；无 publisher 的早期失败也为 `true`；正常非恢复路径行为不变。
- `validate_recovery_scope` 新增 `failed_attempt_count == failed_count` 检查（真实 v18 为 `32128 == 32128`）；篡改 `failed_attempt_count=32127` 实测以 `REFUSED: recovery attempt/count relation` 拒绝。

### P1-2（远端校验前写新 claim）已修正

- `run_authorized` 恢复分支现在先创建 Publisher 并调用 `publisher.recover_published(...)`，完成远端 tip、父链（`pub -> staged -> prev`）、diff/tree 白名单、STAGED/前段 STATE、fresh PUBLISHED payload 与 local/cold 字节的全量只读校验；只有返回成功后才写入新的 global/local/remote 三路 claim。失败时 `claim_status` 保持 `NOT_ATTEMPTED`，新 claim 文件、receipts 目录和 recovery journal 均不创建。
- 代码复查确认 `recover_published` 与 `_verify_tree` 只读旧 local/cold 与远端对象，不写旧回执、旧 result、旧 claim 或旧 archive；仅在 `publisher` 自己的有界 scratch 中创建 cache/fresh checkout。成功后才依次写新 claim、复制 1..250 前缀回执并校验、追加 `segment_00251` 恢复回执、`finalize_recovered` 后才将 `recovery_finalized=True`、写 recovery journal。
- Publisher 本提交相对 `1af3d9b1` 的差异仅为 docstring/注释澄清：普通段缓存仍只保留 commit/tree，恢复验证期间可保留两个小型 STATE 元数据 blob（STAGED/前段 PUBLISHED），当前段 payload chunk 永不缓存且必须 fresh 拉取；无功能性放松。

## 3. 独立测试（隔离副本、零原生、`file://` 合成夹具）

隔离副本位于仓库外 `/root/d_v19_audit/v19fix/{seed1,seed2,integ,code}`，均由 `git archive 2037ee2f` 提取；四份副本的 runner/Publisher/verifier SHA256 均与 §1 一致。

### 3.1 verifier 与 preflight

- 精确 v19 verifier 以 `PYTHONHASHSEED=1`、`2` 各独立运行一次：两次 exit 0、stderr 空、stdout 逐字节一致；`seed1_verify.log` 与 `seed2_verify.log` SHA256 均为 `6a91f85d8dac993209816810c13a2a4fb02545243fffeb4d9dd13f897017e0ad`，内容 `runner a9bded81ea77fb11f77ff17afad96b4b453a07637c5cd54bc90802555633e3a9 tests 61 guard_armed 16 native_calls=0`；`seed1_exit.txt`/`seed2_exit.txt` 均为 `9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa`（`0\n`）。
- 两个隔离 preflight JSON 的 SHA256 均为 `e2adb9b4ae96786adf1be4dfcfcd1882ff9b44794b7854397c1315e65c7ac38e`。与 committed `bc12ee46...` 结构化比较：61 项测试名称/结果全部对应，`native_calls=0`、`guard_armed=16`、`guard_forbidden=0`、`real_global_claim_created=false`、`external_admission=false` 及全部治理/容量字段一致；仅 2 个路径长度相关字段不同：`/tests/long_536_receipt_chain_bounded/bounded_failure_bytes` `848` 对 `822`、`bounded_success_bytes` `832` 对 `806`（隔离临时路径更长 +26）。新增 P1 回归项输出 `completed=8, local_bytes=5000, mirror_bytes=4000, new_claims_absent=true, publication_uncertain=true`。

### 3.2 v11 集成

- 在 `/root/d_v19_audit/v19fix/integ` 运行 `verify_uh2_i08_segment_integration_v11.py`：exit 0、stderr 空；stdout `/root/d_v19_audit/v19fix/integ.out` SHA256 `45677c860d838fabd941b5b6af00c36d45e132543d3674471b6b4c39b23fda44`（8500 B），stderr SHA256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`。`schema=UH2_I08_V11_INTEGRATION_FIXTURE_1`、`fixture_budget=10`、`fixture_root=fff0cbbebb4e21215834e157f62e832a5b72379dc982a340bea12fefa8b95681`、`native_calls=0`、`real_global_claim_created=false`、观察器 phase counts `{age_one:192, gate_one:192, input_one:192}`。
- 与 committed `01f21f24...` 比较：所有顶层/结果语义字段一致；全部 20 个原始差异仅为隔离临时路径、当前时间生成的 Git commit hash 及其派生 receipt chain/expected_tip，以及 `storage_before_receipt.logical_bytes/effective_logical_bytes` `66552` 对 `66318`（+234 B 路径长度）。`successful_replay` 为 45 文件/10 replay callbacks/470 verified fields/远端 PUBLISHED/3 段 3 回执/10 count/`archive_equal=true`；`interruption_after_staged`、`terminal_receipt_loss`（`missing_first=[1]`、`present_count=2`）、`moved_residual` 均保持原语义。

### 3.3 真实 v18 证据只读核验与真实 v19 路径

- 当前候选代码只读快检脚本 `/root/d_v19_audit/v19fix/scripts/real_v18_readonly_fast.py` SHA256 `349285385598e41862f184f2665e4e3bcf0c21a5b522fd3113a05a5d51357bac`；结果 `/root/d_v19_audit/v19fix/real_v18_readonly_fast_result.json` SHA256 `7c52ba7bd425aad56b62a23e3e93fb4e0b8bfff630871d161119632a47e441f2`；日志 `c8df20c8e3d4bd8ba4370855e5b96de9a21cf77b0b493c44671d3edc25fd52d9`。`status=PASS`、`native_calls=[]`：`binding_ok=true`、`validate_recovery_runtime_pass=true`、250 份 receipt chain valid/complete（head `39d555c0...`）、检查 128512 个 segment 文件、close entry hash 全通过、`segment_chain_head_matches_remote_state=true`、boundary32128 等于 CLOSE `after_checkpoint_sha256`、restored world `tick=cursor=32128`、`segment251_previous_matches_receipt250=true`。
- 独立绑定/scope/runtime 重核脚本 `/root/d_v19_audit/v19fix/scripts/real_v18_binding_recheck.py` SHA256 `bcfced19b59f7e8819d33f3b61f8ea2f4d162d70b9e124e8e3071875ae3d1d80`；结果 `real_v18_binding_recheck.json` SHA256 `69a81c457bd5e4a203991e87d5676476df1d30d24de009d2a16c7e7474fba354`；日志 `7a09109d6501ee23d6d5f264e097220547c34dbbd9a2a278b23cdc64152a1332`。`status=PASS`、`binding_ok=true`、`validate_recovery_scope_pass=true`、`scope_attempt_relation_rejected=true`（`failed_attempt_count=32127` 实测拒绝）、`validate_recovery_runtime_pass=true`、`old_receipts_complete=true`、`global_v19_claim_absent=true`、`v19_real_result_absent=true`、`native_calls=[]`。
- 旧 v18 result SHA256 `2afe26db...`，`FAILED`、`executed=false`、错误 `Git operation failed: fetch exit=128`、`completed=attempt_count=32128`、local `466317473`、mirror `464447887`、`publication_uncertain=true`；三路旧 claim 均 `f1ddc7c7...`；250 份回执首/末 `f6c5b0a1...`/`39d555c0...`；无旧 v18 文件 mtime 晚于 `2026-12-29 06:30:00`。
- 六个真实 v19 路径（global v19 claim、`result_v19.json`、两份 v19 claim、v19 receipts 目录、v19 journal）全部不存在；机器仅保留三个原有 v18 512 MiB tmpfs scratch 挂载，无测试新增残留挂载。A 的 `UH2_ORIGIN200_V18_FAILURE_DIAGNOSIS.json` 中远端 tip/staged/commit 等为 A 的 `REPORTED` 观测；按无真实 GitHub 边界，D 未实时查询远端 ref，但已核对本地/cold 哈希、state head、旧 result/回执链与绑定关系。

### 3.4 独立 Publisher 测试（7/7）

脚本 `/root/d_v19_audit/v19fix/scripts/indep_publisher_tests.py` SHA256 `1820c5c2afa6a99156f103e10bde05b2e59bbe8e8366e09723743f5dba69166f`；结果 `/root/d_v19_audit/v19fix/indep_publisher_results.json` SHA256 `4105b83f5ccba471f741534c33c98485263bd9957148afc836ae98f5b0859e68`；日志 `/root/d_v19_audit/v19fix/publisher_tests.log` SHA256 `ced0ee0241bd706591d577e9b2cf90bb4888ec89fde8f64a246e3c7b385d258e`；exit 0、`passed=7 failed=0 tests_run=7`、`guard_events=[]`。

- `v19_normal_cache_multi`：5 段发布，cache cat-file 类型仅 `commit/tree`，每段 `payload_chunk_overlap=0`；cache 从 seq1 `commit=2,tree=6` 增至 seq5 `commit=6,tree=22`，无 blob；writer/cold/final 各有独立仓库通过 alternates 指向 cache，cold/final 自己的对象库含 payload，`terminal_complete=true`。
- `v19_loose_corruption`：`pre`、`post`、`state_post` 三种远端 loose 替换均在 checkout 以 `Git operation failed: checkout exit=128` 拒绝，`publisher_failed=true`、receipt 数不变、`cache_base` 不变、cache 仅 commit/tree；`state_post` 远端 state phase 为 `CORRUPT_STATE_BLOB`，pre/post 为 `PUBLISHED`。
- `v19_cache_update_order`：调用顺序为 writer verify、writer verify、final verify、`cache_update(pub)`；注入 cache_update 失败后 publisher failed、seq/count=0、无 receipt、cache_base 不变，远端已 PUBLISHED 但未回执（fail-closed，见 P2）。
- `v19_prepush_untracked_rejected`：writer 额外未跟踪文件被 `writer not clean before transition: ?? data/segment_00002/extra.bin` 拒绝，remote tip/seq、receipts、cache base 均未变。
- `v19_transient_retry`：仅 production 的 fetch/ls-remote/checkout/show 对瞬时网络错误有限重试（成功计数 3/2/2/2），push、commit、status、非瞬时错误、非 production、blob filter 降级均只尝试一次并拒绝。
- `v19_tmpfs_bound`：4 MiB 隔离 tmpfs 实测挂载/卸载、主账本逻辑 0、reserve 超限拒绝、直写命中 ENOSPC（4096/4194304）。
- `v19_direct_recovery`：错误远端 commit (`recovery remote tip mismatch`)、错误 previous receipt (`recovery previous receipt commit`) 均在 cache 创建前拒绝；错误 expected state (`recovery PUBLISHED state mismatch`) 拒绝且 receipt 目录不创建。正控恢复 + finalize + 续传 segment3 成功（10 拍、3 回执、`terminal_complete=true`、旧 local/cold/receipts 未变）；恢复 cache 仅 2 个 STATE blob（STAGED seq2 348 B、PUBLISHED seq1 410 B），`payload_chunk_leaked=false`；远端 payload/STATE loose 损坏、三类 foreign 历史（段内多余、段外多余、段树不一致）均拒绝且不创建 receipt 目录、不改变旧 local/cold/receipts。

### 3.5 独立 runner 恢复测试（5/5）

脚本 `/root/d_v19_audit/v19fix/scripts/runner_tests.py` SHA256 `6705d79a05de096041705bf27e1cf0fd544b4b074e96563db41ca1d5afd18197`；结果 `/root/d_v19_audit/v19fix/runner_results_raw.json` SHA256 `7b3640700f6c28bcf262a1968face9de8b99e5709b9eaef53faab5b8921f757e`；日志 `/root/d_v19_audit/v19fix/runner_tests.log` SHA256 `ff77fcba83e79e2ba4a3994f45401dfbbb681e6611f46404cd6df60240ce33b4`；exit 0、`passed=5 failed=0 tests_run=5`、`guard_events=[]`。

- `v19_runner_scope_matrix`：96 项 scope 篡改全部拒绝、`accepted=[]`（包含新增 `attempt_relation`）；`v19_runner_runtime_matrix`：61 项 runtime 篡改全部拒绝；`v19_runner_main_flags`：四项 CLI 拒绝与 valid kwargs `{production:true, recovery:true, resume:false}` 均通过。
- `v19_runner_negative_cases`：六个反例均拒绝，旧 v18 证据未变，新 claim/receipts/journal 均不存在；详细结果见 §4。
- `v19_runner_success`：恢复 segment2（count8）并续传至 10 拍，`state=PASS_PRODUCTION_MECHANICS_FIXTURE_NOT_ADMITTED`、`terminal=true`、`attempt=completed=10`、local_bytes `10745`、mirror_bytes `20774`、receipts 3 份、recovery receipt schema `UH2_V19_RECOVERED_PUBLISHED_RECEIPT_V1`、journal `UH2_V19_RECOVERY_JOURNAL_V1`、旧证据保持；恢复 cache 含 2 个 STATE blob（348 B STAGED seq2、410 B PUBLISHED seq1）、`commit=4,tree=14`，segment_00002/00003 payload chunk overlap 均为空。

## 4. P1 反例复跑结果（零原生）

所有结果位于 `/root/d_v19_audit/v19fix/runner_work/runner-neg/attempts/<case>/result_v19.json`；合成旧 v18 fixture 为 `completed=attempt_count=8, local=5000, mirror=4000, publication_uncertain=true`。

| 反例 | result_v19.json SHA256 | error | 会计/恢复字段 | 新 claim / receipts / journal |
|---|---|---|---|---|
| `wrong_remote_commit` | `173fc5f31be07433a09505efd4b7b228ea0974a323cd31a1ef7cdd4cb3eb8ded` | `recovery remote tip mismatch` | `completed=8, attempt_count=8, local=5000, mirror=4000, recovered_segment=2, recovered_count=8, publication_uncertain=true`；`claim_status` 三路 `NOT_ATTEMPTED` | 全部不存在；旧证据未改 |
| `corrupt_remote_payload` | `d9033d70d865060d51e1267c2336981c891ff878d4c6ea151d03476adbdce2ff` | `Git operation failed: checkout exit=128`（远端 loose payload 替换） | `completed=8, attempt_count=8, local=5000, mirror=4000, recovered_segment=2, recovered_count=8, publication_uncertain=true`；`claim_status` 三路 `NOT_ATTEMPTED` | 全部不存在；旧证据未改 |
| `wrong_state_head` | `a3231f7d357863fe51e3f35900356a70ff581f93ecf77cf106148fd2f51a4d71` | `external close anchor/count` | `completed=0, attempt_count=0, recovered_segment/count=null, v18_result_file=null, publication_uncertain=true` | 全部不存在 |
| `tampered_old_result` | `ce2aed0e6d48acde44f465d5337ce1c712f7272426b648002f68e239a63617bc` | `v18 failure result missing or hash mismatch` | `completed=0, recovered_segment/count=null, publication_uncertain=true` | 全部不存在 |
| `tampered_old_receipt` | `5bac45e3e5cc137f1ec616109e4c8577449c56cca9b4f4422da447bd7f5e7964` | `v18 last receipt hash mismatch` | `completed=0, recovered_segment/count=null, publication_uncertain=true` | 全部不存在 |
| `tampered_local_archive` | `8d46e87efbad20f401442d1a497c7b0cdac674b96489c12f92827644db374d75` | `Incorrect length of data produced` | `completed=0, recovered_segment/count=null, publication_uncertain=true` | 全部不存在 |

`wrong_remote_commit` 与 `corrupt_remote_payload` 的关键修复证据：`claims_exist={claim_l:false, claim_r:false, global_new:false}`，无新 receipts 目录/ journal；且两者 `old_result` 文件及旧 claim/回执字节未变。与首轮 BLOCKED 报告中的旧反例对比，原先的 `completed=0`/未验证预填/`claim_status=DURABLE_VERIFIED`/`publication_uncertain=false` 均已被消除。

## 5. 剩余非阻断观察（P2）

1. **恢复 cache 中的 STATE 元数据 blob**：`recover_published` 通过 `git_raw('show', '<staged/prev>:data/STATE.json', cwd=cache)` 会把两个小型 STATE 元数据 blob 留在恢复 cache（测试为 348 B/410 B），普通发布路径 cache 仍仅 `commit/tree`。本提交文档/注释已明确允许该行为并声明当前段 payload chunk 永不缓存；独立测试断言 `payload_chunk_leaked=false`，不构成 P1/P0。
2. **cache update 后置环境残余**：`cache_update(pub)` 失败仍会在 final verify 成功后留下远端 PUBLISHED 而无 receipt 的不可回退状态（独立测试实测 fail-closed：cache_base 不变、无 receipt、publisher failed）；当前 v19 恢复入口只支持精确 v18 segment251，未来 252+ 若在同位置失败没有通用恢复入口。
3. **恢复 Git scratch 无显式预留**：正常 `publish` 在写 scratch 前调用 `begin_git_phase`/`storage.reserve`；恢复路径未调用，仅依赖 512 MiB 有界 tmpfs、ENOSPC 与事后 `measure`。这属于一致性/可观测性改进点，不改变当前已实测的有界失败行为。
4. **真实尺度 `archive.audit` 重算代价**：候选运行路径在真实 32128/68488 事件上会逐事件重算 `verify_event`（纯读取、无 `u1r.step`，合成 guard 为 0 native），CPU/IO 代价高；D 的真实证据只读快检采用非重放字节/哈希/链/世界校验，候选 runtime 绑定/scope 另行验证。
5. **finalize 后 journal 前的失败结果字段**：`recovery_finalized=True` 在 `finalize_recovered` 成功后设置；若随后写 recovery journal 失败，`publication_uncertain` 为 `false`（远端 PUBLISHED 与 receipt 链实际上已最终化，逻辑上正确），但失败 result 可能尚未填入 `recovery_receipt_path`/`recovery_chain_head`/`recovery_journal_path`；receipt 已在 `publish_receipts_dir`，可从目录恢复观察。属报告字段完整性 P2。
6. **文档测试计数笔误**：decision 第 30 行仍写“新增 5 项（共 60）”，而本提交实际 verifier 为 61 项（该句括号内已注明新增 P1 回归）；仅文档计数不一致，不影响测试/运行语义。

### 容量与停止边界

未发现容量常量或停止条件放宽：`BUDGET=68488`、`SEGMENT_SIZE=128`（536 段）、CAPS `{attempt:4096,event:65536,boundary:16384,verified:4096}`、`WORST_CASE_SINGLE_COPY_BYTES=6171590656`、`WORST_CASE_DUAL_COPY_BYTES=12343181312`、`STORAGE_BOUND=9546563584`（dual 超限 `2796617728`，策略 `SAFE_STOP_AT_STORAGE_BOUND_NO_RETRY`）、`GIT_SCRATCH_FS_BYTES=536870912`、`RECEIPT_RESERVE=1048576`；真实 v18 scratch 仍为 512 MiB tmpfs，未发现测试残留挂载。

## 6. 裁决与复现

- **裁决：`ADMIT`**。针对精确提交 `2037ee2f7eb2c9c21e94b0867e4fe537a755610c`，未发现 P0/P1：两项原 P1（恢复失败会计/不确定性、远端校验前写新 claim）已由代码、独立合成反例、61 项 verifier、v11 集成、Publisher 7/7 与 runner 5/5 复跑证实修正；旧 v18 证据/真实 v19 路径/冻结基座均未改动。`ADMIT` 仅是本候选的独立工程与会话审计结论，不写正式 admission JSON，不替代用户一次性授权，也不授权生产恢复或原生执行；真实远端 tip/commit 仍为 A 的 `REPORTED` 观测，执行前须由受权运行路径按绑定再次验证。
- 本裁决保留前序阻断报告 `D_UH2_ORIGIN200_V19_BLOCKED_REVIEW.md`（`f671afde...`）不覆盖，仅更新本报告。
- 复现（全部仓库外隔离/合成，零真实 GitHub/原生运行，不提交）：

```bash
# verifier 两 seed（61 tests，stdout hash 6a91f85d...）
cd /root/d_v19_audit/v19fix/seed1 && PYTHONHASHSEED=1 PYTHONDONTWRITEBYTECODE=1 python3 -I science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py
cd /root/d_v19_audit/v19fix/seed2 && PYTHONHASHSEED=2 PYTHONDONTWRITEBYTECODE=1 python3 -I science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py

# v11 集成（stdout hash 45677c86...）
cd /root/d_v19_audit/v19fix/integ && PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=1 timeout 580 python3 -B science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_i08_segment_integration_v11.py

# 真实 v18 只读核验（PASS，结果 7c52ba7b...；binding 重核 69a81c45...）
PYTHONHASHSEED=1 PYTHONDONTWRITEBYTECODE=1 python3 -I /root/d_v19_audit/v19fix/scripts/real_v18_readonly_fast.py
PYTHONHASHSEED=1 PYTHONDONTWRITEBYTECODE=1 python3 -I /root/d_v19_audit/v19fix/scripts/real_v18_binding_recheck.py

# 独立 Publisher 与 runner 合成测试（7/7、5/5）
PYTHONHASHSEED=1 PYTHONDONTWRITEBYTECODE=1 timeout 1800 python3 -I /root/d_v19_audit/v19fix/scripts/indep_publisher_tests.py
PYTHONHASHSEED=1 PYTHONDONTWRITEBYTECODE=1 python3 -I /root/d_v19_audit/v19fix/scripts/runner_tests.py

# P1 反例结果检查
python3 -I -c 'import json; d=json.load(open("/root/d_v19_audit/v19fix/runner_work/runner-neg/attempts/wrong_remote_commit/result_v19.json")); print({k:d.get(k) for k in ("error","completed","attempt_count","recovered_segment","recovered_count","segment_payload_local_bytes","segment_payload_mirror_bytes","publication_uncertain","claim_status")})'
```

审计结束仓库 `HEAD=2037ee2f...`；除预先存在未跟踪目录 `uh2_i08_v8_target_fixture_g8zr8pk8/` 外，仅保留未跟踪的 `D_UH2_ORIGIN200_V19_BLOCKED_REVIEW.md` 与本报告；未提交。真实 v18 三路 claim/result/回执与三个 scratch 挂载未改，六个真实 v19 路径仍不存在。
