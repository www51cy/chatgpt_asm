# D · UH2 Origin200 v20 独立最终审查（快速锚定档案校验与 v19 预 claim 中止）

- 日期：2026-12-29
- 角色：D（独立审计；非 A）
- 受审分支/提交：`main` / `524c2b5d5c3edc0dbfa6dab4f5d43151d1c1101e`（`A: v20 fast anchored archive verification for recovery and terminal`）
- 父提交：`73c5e623925de13ffd59e66ceff5f12d1dbb7d80`（v19 user authorization 归档）
- 前序：v19 精确提交 `2037ee2f...` 已由 D 判 `ADMIT`；最终报告 `science/Q-GAP13-5_UH2_CONTINUOUS/D_UH2_ORIGIN200_V19_FINAL_REVIEW.md` SHA256 `287bc308da69d70f69527966e44d641e490a178435b141abbfb6b9c39564acfc`，阻断报告 `D_UH2_ORIGIN200_V19_BLOCKED_REVIEW.md` SHA256 `f671afde8e1de6ed999ab8ab9a9b5d2c7f305a927e3d069260bd90e9b9ee7b9e`，本次实测均未改。
- 裁决：**`ADMIT`**（仅针对精确提交 `524c2b5d...` 的代码/证据审查；未发现 P0/P1，剩余 P2 见 §5。本裁决不替代正式 D admission JSON 或用户一次性授权，不授权生产恢复、原生执行或真实 GitHub 操作。）
- 本轮边界：零原生转换调用；未运行 `--execute-after-d-admission`；未接触真实 GitHub；未创建/修改生产 ref、全局 claim、真实 v19/v20 结果或生产路径；未修改冻结 `bases/U1-R`、旧 v12/v16/v18/v19 证据/claims、`CURRENT.md`、`HANDOFF.md`；未提交。全部测试只使用仓库外隔离副本、临时 `file://` synthetic fixture 与只读真实 v18 读取。

## 1. 提交、哈希与锁定核验

| 对象 | 期望 SHA256 | 实测 SHA256 |
|---|---|---|
| decision `decisions/A_UH2_V20_FAST_ARCHIVE_VERIFICATION_AND_V19_PRE_CLAIM_ABORT.md` | `08b9cc1cacc73ba66f1181d7ef7769f733bba421bb5067f5a30996c00d1f4761` | 一致 |
| runner `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py` | `9ecd04006a49a3672e5fd7746eeed2d6f9d72557e81ad01ad67d157f8abdb35e` | 一致 |
| Publisher `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_i08_segment_publication.py` | `2e1c0a91b60596b7879dd9a65f784cc16ce42b3762d9d9926f72507b5fb83670` | 一致（与 v19 相同，未改） |
| verifier `science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py` | `afadb91cfad6ad9463e1cf7790a49f0a698854e1e2029b06b8e3c351e8a8087b` | 一致 |
| committed v20 preflight `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner_v20_preflight_result.json` | `b9258ecf4e4483746cfcc90467a014e1b130b0d9c311d0617b663de52b783679` | 一致 |
| committed v20 integration `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_i08_v20_segment_integration_result.json` | `8428580852cabab45c1fab49c9961315fdbbdd40c5dc31c4cc5ca3c11e19fcdb` | 一致 |
| archive module `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_segment_archive.py` | `ee683b473fe8a5aea755364754f250daaee0272818c95a41e6f66e51b1b48a4e` | 一致（冻结） |

`HEAD` 实测 `524c2b5d...`，`git diff --stat 73c5e623..524c2b5d` 为 5 个文件、`389 insertions(+), 10 deletions(-)`：decision、runner、verifier、v20 preflight JSON、v20 integration JSON。未修改 Publisher、archive module、冻结 `bases/U1-R`、旧运行/证据、`CURRENT.md` 或 `HANDOFF.md`。`check_static()` 实测通过，20 项 `FROZEN | ENGINEERING_LOCKS` 与冻结根 gzip SHA `fecfe43a...` 均一致；`BUDGET=68488`、`SEGMENT_SIZE=128`、`GLOBAL_CLAIM_PATH` 已改为 `/var/tmp/uh2_origin200_global_one_shot_claim_v20.json`。

## 2. `fast_archive_verify` 的证明对象与明确边界

v20 在 runner 中新增 `fast_archive_verify(base, expected_root, expected_count, expected_head, archive_mod, expected_segment_size=None)`，仅替换 recovery 模式下的恢复前缀与恢复终局档案核验；非 recovery 路径仍使用 `archive.audit`。代码逐项核对如下：

1. **外部锚定**：校验 `expected_root`/`expected_head` 格式、`expected_count>0`；读取并拒绝 symlink/non-regular 的 `identity.json`，要求 canonical JSON、精确 keys `{schema,root_sha256,root_gzip_sha256,segment_size}`、root 匹配且 segment size 匹配（production recovery 为 128）；root `boundary_00000.json.gz` 经 `archive_mod.read`（CAP/O_NOFOLLOW）读取，核对 gzip SHA、解压 raw SHA==`expected_root`、`restore_uh2` canonical。
2. **精确 inventory**：顶层必须恰为 `identity.json`、`boundary_00000.json.gz`、`segment_00001..N`；任何额外项（含 `.partial`）拒绝。每段必须为真实目录，`CLOSE.json` 必须为 regular 非 symlink，其余文件集合必须恰等于该段 `start..end` 的四种 kind 文件名。
3. **CLOSE 链**：`prev` 从 `SHA256(identity bytes)` 起，逐段要求 `CLOSE` canonical、schema、`segment==n`、`start/end` 与 `expected_count`/segment_size 一致、`previous==prev`、`root==expected_root`、`files` 精确 map；逐文件核对 `bytes`/`sha256` 与实际磁盘读取字节一致，entry 精确 keys `{bytes,sha256,raw_sha256}` 且 `raw_sha256` 为 64 hex；attempt/verified 要求 `raw_sha256==sha256`；最后一段 `SHA256(CLOSE)==expected_head`。
4. **最终世界**：读取最终 `boundary_<count>.json.gz`，解压并 `restore_uh2`，要求 checkpoint canonical、`tick==cursor==expected_count`；返回 `verified/closed/head/fields/tail=None/end_checkpoint_sha256/terminal='COMPLETE_ANCHORED'`，其中 `fields=47*steps`、`summary.mode='FAST_BYTE_CHAIN_NONREPLAY_V1'`。
5. **证明结论**：在 expected root/head/count 为可信锚点且 SHA256 无碰撞的假设下，任何 archive 文件字节、段清单、identity、CLOSE 链、root 或最终 boundary 的篡改/损坏，要么被直接 inventory/canonical/bytes-sha 检查拒绝，要么改变最终 CLOSE 链头而与 trusted `expected_head` 不符；local 与 cold 分别独立通过同一锚点，因此二者逐文件受同一 CLOSE 锚定。恢复路径中 expected head 来自 D admission 绑定并经 `validate_recovery_runtime` 核验的 v18 `remote_state`；同时 `recover_published` 另行验证远端 tip/父提交链/STATE/tree 白名单/fresh PUBLISHED payload 与 local/cold 字节、segment251 CLOSE 的 `previous` 与 `after_checkpoint`，并校验 1..250 旧回执链与 local CLOSE；全部只读验证成功后才写新三路 claim。
6. **明确边界**：fast 模式**不做逐事件物理重放**：不调用 `verify_event`/`check_unit`，不验证中间 event/boundary 的压缩文件 `raw_sha256`（只做 shape 与压缩 bytes/sha），不重算 CLOSE 的完整 canonical image、`before_checkpoint_sha256` 或中间 `after_checkpoint_sha256`。因此它是“锚定的字节/清单/链/最终世界完整性核验”，不是脱离可信锚点的独立语义重放器；真实 `v18` 前缀的逐步语义已由 v18 producer 的 `check_unit` 验证（见 §3），v20 续传的每一步也继续执行 `check_unit`。该边界已写入代码 docstring、`summary.mode` 与 decision，D 独立反例也实测了“伪造 expected_head 时 fast 接受、archive.audit 拒绝”的差异（§4.3）。

## 3. runner 使用、v19 P1/P0 回归与生产语义

- 恢复前缀调用点：`validate_recovery_runtime` 之后、任何新 claim 之前，分别用 fast 校验 local 与 cold（expected_count/head 来自已绑定的 v18 `remote_state`），随后再核对 local/cold 一致、closed/head/tail、segment251 最终 boundary checkpoint/world，再进入 `recover_published`；`recover_published` 返回成功后才写 global/local/remote claims、复制 250 份旧回执、追加 recovery receipt、`finalize_recovered`、写 recovery journal。v19 的两项 P1 修复顺序（失败会计不预填、远端验证前不写 claim）未被破坏。
- 恢复终局调用点：`if recovery` 时 local/cold 终局核验改用 fast（expected_count=`BUDGET`、expected_head=当前进程累计 head）；`publisher.verify_terminal(local, expected_segments)` 仍校验完整回执链与远端 tip；非 recovery 仍为 `archive.audit(local/remote)`。
- v18 producer 事实独立核对：v18 `result.json` 的 `runner_sha256` 为 `e8f3c71d3bc4f5a5b7e9bdc782e9a9fb16048dfd107b7e2414eb4dcf54b8dd03`；`git show 650ebd5d:science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py | sha256sum` 实测同值；该 v18 正常主循环每一步调用 `archive_mod.check_unit(before_w,i,unit,tracker)` 并检查 `verified_after.checkpoint()==after.checkpoint()`。v20 正常/恢复续传循环同样每步调用 `check_unit`。因此 fast 前缀不是信任未验证原始数据，而是信任 producer 已按冻结 observer 逐步验证、由 CLOSE/回执/远端提交锚定的压缩证据；最终世界仍由 fast 独立 restore 校验。
- 真实 v18 前缀只读核验（独立脚本，零原生，`sys.setprofile` guard，`native_forbidden=[]`）：`status=PASS`、`runner_sha256=9ecd0400...`、`validate_recovery_scope_pass=true`、scope bindings equal、`validate_recovery_runtime_pass=true`；fast local/cold 均 `verified=closed=32128`、`fields=1,510,016=47*32128`、`files_verified=128,512`、`file_bytes_verified=441,407,510`、`head=8371ec0b...`、`end_checkpoint=6cdb1f46...`、`terminal=COMPLETE_ANCHORED`；local/cold 结果相等；CLOSE251 `sha=8371ec0b...` 等于 expected head，`previous=2277d20a...` 等于 receipt250 head，boundary32128 raw SHA 等于 CLOSE `after_checkpoint` 与 fast end checkpoint；restored world `tick=cursor=32128`、canonical；v19/v20 真实路径均不存在；仅 3 个旧 v18 scratch tmpfs 挂载；本轮本机实测单份约 24.72 s / 24.777 s（受当前磁盘负载影响，仍远低于 A 报告 v19 逐事件 `archive.audit` >46 分钟未完成；A 的 18.3 s 属 REPORTED 历史观测）。

## 4. 独立检查结果（全部零原生、仓库外隔离）

### 4.1 Runner verifier 两 seed（62 tests）

- seed1（`PYTHONHASHSEED=1`，`/root/d_v20_audit/iso1`）与 seed2（`PYTHONHASHSEED=222`，`/root/d_v20_audit/iso2`）均 exit `0`、stderr 0 字节、stdout 完全一致：`runner 9ecd0400... tests 62 guard_armed 16 native_calls=0`；stdout SHA256 均为 `965d16bd93b3c1621ebcfd2d1367be08e99f712a855e4249825002e26888315d`，generated preflight SHA256 均为 `7af40ace4d2deb72b10e59683b105be0b1839225aeb1cb4e6dc1129946d3f67c`。
- 与 committed v20 preflight `b9258ecf...` 结构化比较：仅 2 个隔离路径长度相关字段不同（`long_536_receipt_chain_bounded/bounded_failure_bytes` 822→832，`bounded_success_bytes` 806→816，+10 字节路径差）；其余 62 项测试名称/结果、`native_calls=0`、`guard_armed=16`、`guard_forbidden=0`、`real_global_claim_created=false`、`external_admission=false` 及治理字段全一致。v20 新增 `v20_fast_archive_verify_equivalence_and_tamper`（fields=470，extra/tamper rejected）；v19 原 61 项测试名称/结果全部保持不变并通过，包含 recovery 端到端、失败会计、缓存、回执链与 P1 回归。

### 4.2 v11/v20 integration（隔离 synthetic `file://`）

- `/root/d_v20_audit/integ.out` exit `0`、stderr 空、长度 8465，SHA256 `c0a126e53e8b3e5b46b635ecd5de8e495590eeccef4a1703ddd46b788531c1dc`；与 committed v20 integration `84285808...` 共 20 处差异，全部为隔离临时路径、合成 Git 生成的 commit/回执派生哈希/错误文本中嵌入的合成 tip，以及因隔离路径更长造成的 `storage_before_receipt` logical bytes `66315→66426`（+111）；所有 replay/interruption/receipt-loss/moved residual 语义一致。差异明细 artifact：`/root/d_v20_audit/integ_diff_committed_vs_isolated.json` SHA256 `b09019c53591809c46bf38ae3aa10d452c89182448e494e3b319f4e08c709102`。

### 4.3 独立 fast verifier targeted tests（34 项）

脚本 `/root/d_v20_audit/scripts/v20_fast_verify_independent_tests.py` SHA256 `bebf03a78008f038199e0c34697de86d8b736e544962d91bb78030970a09ae43`，在 stored 10-event synthetic fixture（segment_size=4）上运行；结果 `/root/d_v20_audit/v20_fast_independent_tests_result.json` SHA256 `b5f2e97b518df9e070cd9dd42fb3afac94141f2ada971edafce329ab12b37958`，exit 0，stderr 空，`native_calls=[]`。34 项覆盖并通过：clean fixture 上 fast 与 `archive.audit` 的 verified/closed/head/fields/end_checkpoint 完全一致（fields=470，40 files）；错误 root/head/count/segment_size、额外/缺失文件、event/attempt/verified/boundary/root 改 1 字节、非 canonical identity/CLOSE、symlink event/CLOSE/identity/root、attempt raw_sha 不一致、最终 boundary 的 tick/cursor 不匹配均被拒绝；重复调用只读且确定性。差异边界实验确认：若外部锚点被攻击者同时伪造并重链 CLOSE，fast 会接受篡改的中间 event/错误 event `raw_sha256`/额外 CLOSE 字段/错误 `before_checkpoint_sha256`，而 `archive.audit` 逐项拒绝；使用原始可信 head 时 fast 均以链头不符拒绝。该结果正是 §2 明示边界的可复现证据，非 v20 调用路径缺陷。

### 4.4 v19 预 claim 中止与旧证据保留（独立只读复核）

汇总 artifact `/root/d_v20_audit/abort_old_evidence_recheck.json` SHA256 `ad25bfbc59240754201b0c7e437658456115125188a56e91ab941e7252468d9e`：

- v18 `result.json` SHA256 `2afe26db...`（`state=FAILED`、completed/attempt_count=32128、`publication_uncertain=true`）；v18 三路 claims 均 `f1ddc7c7...`；旧 receipts 250 份，`segment_00250.json` SHA256 `39d555c0...`、head `2277d20a...`。v18 local/cold 各 251 段、128,765 文件（128,512 payload + 251 CLOSE + identity + root），top entries 253；旧证据最新 mtime 为 2026-12-29 06:23:07 UTC，早于 v19 运行。
- v19 所有新路径均不存在：global `_v19.json`、`result_v19.json`、local/remote claims、`.SEGMENT_RECEIPTS`、`.RECOVERY_JOURNAL.json`、`.PUBLISH_SCRATCH`、`.QUARANTINE`、`.LOCAL_AUDIT.json`、`.REMOTE_AUDIT.json`；v20 所有对应真实路径亦不存在。`runner_v19.stdout.log`/`stderr.log` 均 0 字节、mtime 11:45:48 UTC；`runner_v19.exitcode` 内容 `143`、mtime 12:31:59 UTC；run 目录内仅这 3 个文件晚于 06:30 UTC。mount 中仅旧 v18 三个 512 MiB scratch tmpfs，无 v19/v20 新挂载。
- v19 review/admission/user 文件保留且哈希不变：final review `287bc308...`、blocked review `f671afde...`、v19 D admission `867b2bb1e10e3d8fe1ca9df3dd80120a800cd201a2d9468af573dbe8496f1ff6`、v19 user auth `eac14f29b704e49f769ab8bf111d4951038a00d07f274352159a89f3c5482051`。

## 5. 剩余非阻断观察（P2）

1. **fast 模式的非重放信任边界**：`fast_archive_verify` 只做锚定字节/inventory/CLOSE 链/最终 world 校验，不逐事件 `verify_event`、不验证中间 event/boundary `raw_sha256`、不重算完整 CLOSE canonical image；脱离可信 `expected_head` 时不能作为独立语义重放器（§4.3 已复现 forged-anchor 差异）。当前 recovery/terminal 调用点分别使用 D 绑定 v18 head 与进程内产生并经回执/远端 Git 锚定的 head，且 producer 每步已执行 `check_unit`；该取舍已明确记录，不构成当前授权路径的 P0/P1。`summary` 形状与 `archive.audit` 不同（`FAST_BYTE_CHAIN_NONREPLAY_V1`），调用方仅消费兼容字段。
2. **identity/CLOSE 读取硬化**：fast 中 `identity.json` 与 `CLOSE.json` 使用 `Path.read_bytes()`（先做 `is_file`/`is_symlink` 检查），未走 `archive_mod.read` 的 `O_NOFOLLOW`/CAP 路径；SHA256 链与 trusted head 使该竞态不能绕过当前验证，但建议后续统一走同一安全读取 helper。
3. **v19 旧 P2 仍在**：恢复 cache 中保留小型 STATE 元数据 blob（已文档化）；`cache_update` 后置失败残余无通用恢复入口；恢复 Git scratch 无显式 `storage.reserve`；`finalize_recovered` 成功后、recovery journal 写入前失败时失败 result 的 `recovery_*` 字段可能尚未填全。均不影响本候选工程/科学 gate 结论。
4. **非 recovery/resume 路径仍用重审计**：fresh 68488 全跑或 resume 的终局仍调用 `archive.audit` 全量重放（CPU 重）；当前 v20 授权范围是 v18→v20 recovery continuation，其恢复前缀与终局均走 fast。若未来完整 fresh run 仍受该耗时影响，可另立任务评审，不在本轮扩充范围。

## 6. 裁决、复现与仓库状态

- **裁决：`ADMIT`**。针对精确提交 `524c2b5d5c3edc0dbfa6dab4f5d43151d1c1101e`，未发现 P0/P1：`fast_archive_verify` 的锚定字节/清单/CLOSE 链/最终 world 校验及明确非重放边界、runner recovery/terminal 调用顺序、v19 两项 P1 修复保持（含 62 项 verifier、v11/v20 integration、34 项独立 targeted、真实 v18 只读核验）、v19 预 claim 中止无证据写入及旧证据/挂载保留均已独立复核。`ADMIT` 仅是该精确候选的独立审计结论，不写正式 admission JSON，不替代用户一次性授权，也不授权生产恢复或原生执行；真实远端 tip/commit 仍为 A 的 `REPORTED` 观测，执行前须由受权运行路径按绑定再次验证。
- 复现命令（仓库外隔离，零真实 GitHub/原生运行，不提交）：

```bash
# verifier 两 seed（62 tests；stdout 均 965d16bd...；preflight 均 7af40ace...）
cd /root/d_v20_audit/iso1/science/Q-GAP13-5_UH2_CONTINUOUS && PYTHONHASHSEED=1 python3 -B verify_uh2_origin200_long_runner.py
cd /root/d_v20_audit/iso2/science/Q-GAP13-5_UH2_CONTINUOUS && PYTHONHASHSEED=222 python3 -B verify_uh2_origin200_long_runner.py

# v11/v20 integration（exit 0；stdout c0a126e5...）
cd /root/d_v20_audit/integ/science/Q-GAP13-5_UH2_CONTINUOUS && PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=1 python3 -B verify_uh2_i08_segment_integration_v11.py > /root/d_v20_audit/integ.out 2> /root/d_v20_audit/integ.err

# 独立 fast targeted tests（34 tests；结果 b5f2e97b...）
PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=1 python3 -B /root/d_v20_audit/scripts/v20_fast_verify_independent_tests.py

# 真实 v18 前缀只读核验（PASS；结果 d1c16571...）
PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=1 python3 -B /root/d_v20_audit/scripts/real_v20_fast_readonly.py /root/d_v20_audit/real_v20_fast_readonly_result.json
```

关键审计 artifact（均在 `/root/d_v20_audit/`）：`scripts/real_v20_fast_readonly.py` `5f6d1b08...`、`real_v20_fast_readonly_result.json` `d1c16571...`、`real_v20_fast_readonly.log` `c329bd64...`、`real_v20_fast_readonly.err` 为空（`e3b0c442...`）；`scripts/v20_fast_verify_independent_tests.py` `bebf03a7...`、`v20_fast_independent_tests_result.json` `b5f2e97b...`；`integ.out` `c0a126e5...`；`integ_diff_committed_vs_isolated.json` `b09019c5...`；`abort_old_evidence_recheck.json` `ad25bfbc...`。

审计结束仓库 `HEAD=524c2b5d...`；未提交正式 admission/user 文件、未创建真实 v19/v20 路径、未改旧 v18 证据/挂载或冻结基座；仅新增本报告（及审计目录 `/root/d_v20_audit/`），保留预存未跟踪 `uh2_i08_v8_target_fixture_g8zr8pk8/`。
