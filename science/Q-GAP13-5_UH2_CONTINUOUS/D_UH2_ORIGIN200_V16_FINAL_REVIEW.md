# D · UH2 origin200 v16 独立复审

- 角色：独立 D 审计
- 输入提交：`acaf897858ca97b9e10deaf4b86285fa2992f4bd`（`main`）
- 前序审查：`D_UH2_ORIGIN200_V15_FINAL_REVIEW.md`（SHA256 `00514933545c7251898d281e029fd9b945c17b17cc09284d9a9c4e3afdc56b93`，`BLOCKED`）
- 约束：零原生运行；未修改冻结物理/旧证据/`CURRENT.md`/`HANDOFF.md`；未创建真实 claim、生产 ref、真实凭证或正式 D admission JSON；未提交。
- 裁决：**`ADMIT`（独立复审接受精确 v16 `acaf897858ca97b9e10deaf4b86285fa2992f4bd` 的 V16_HISTORY_PAYLOAD_BINDING_CANDIDATE）**

## 1. 精确版本与独立运行

| 对象 | SHA256 |
|---|---|
| runner v16 | `552693b1289a24f2d2d5a32013902e302cfbac67c14eb3d2057df4415f213eae` |
| I08 adapter v16 | `012c1e2578d1e6f610177091a0dbf2a766531af18c488c14810ae8324811ffbf` |
| verifier v16 | `1576f7ea12f7e9710344f81983a042829e34a1620379ebe4d84b8399fada3e3f` |
| 集成 verifier v11 | `f3f4abde5a371436eb5c6e6db8f6bd56e8ee8c706cf1169262c5585db1e0bc82` |
| committed v16 preflight result | `3de4008b4283d6527a5c23d5ad7577d941d7cf3d7c759b3d17df4f451fe1c1b7` |
| committed v16 integration result | `c509c5aef070e5e3087bbbbfe38253393f961953882b3c67526c792ad2e7d43b` |
| A v16 decision | `a2c1a88b43ca14c995fbc529dce542400b281fcf482f897e5992718dac5a5c50` |

- 在干净 `git archive acaf8978` 工作区 `/root/uh2_v16_isolated` 独立运行精确 v16 verifier（源文件未改）：exit 0，stderr 空；stdout SHA256 `bd64964660acace3841aee444fccb72927ee837a5bbaea88dc0b8979519495dd`，内容为 `runner 552693b1... tests 55 guard_armed 16 native_calls=0`。独立生成的 preflight JSON SHA256 `c0f871aa48cea58127fbd8c52d1fd6056cb7fbd688c39d25803f1e93bcfbebca`；与 committed `3de4008b...` 仅因隔离工作区路径长度不同导致 `long_536_receipt_chain_bounded` 的 `bounded_failure_bytes` 822→832、`bounded_success_bytes` 806→816，55 项测试和全部语义字段一致。
- 独立运行 v11 集成 verifier：exit 0，stderr 空；stdout SHA256 `ad244f0807b1c355d8e420fd4d1180219290602c617cfab4fc99e651a91dc23d`。`successful_replay`、`interruption_after_staged`、`terminal_receipt_loss`、迁移残件等场景均符合预期；`native_calls=0`、`real_global_claim_created=false`、observer phase counts `{age_one:192,gate_one:192,input_one:192}`。与 committed `c509c5ae...` 的差异仅为隔离工作区临时路径、由当前时间生成的 Git commit hash，以及路径长度导致的 `logical_bytes` 66318→66408 和对应路径字段；语义字段一致。

## 2. 独立审计脚本与结果

脚本与夹具位于仓库外 `/root/d_v16_audit/`；全部为 `file://` 一次性裸仓/临时目录，捕获 U1-R 原生入口（测试进程内中和 `os.fsync` 仅为避免共享主机 journal 等待，不改变语义）。三项均 exit 0、stderr 空；`native_calls=0`、`real_global_claim_created=false`、`production_ref_created=false`、`real_remote_contact=false`。

| 脚本 | 脚本 SHA256 | 结果 SHA256 |
|---|---|---|
| `d_v16_resume_tests.py` | `7c89c1b166786371e4fc4311458130a41ae25c4e7a8af47833f6c1132b2557f5` | `d1b00437c334adf3ab869c2d4227ae98ebe221901a4ecb0ef00e0ae5f4e4a3ce` |
| `d_v16_concurrency_tests.py` | `59d780fa9e959e17b2e01995131cc283168a4eae560c61440981e679f0f1697f` | `06a1ce762731291246ebeda48ca981e9ab595ce0b2c8872d1fb6f10bd98eab40` |
| `d_v16_regression_tests.py` | `fb3c1b17f2e76e40af7bd271c4f3536a7f261a4af38c8a37c1f3fa8d7c5bacc6` | `00a4be0af5816653df4bfd8c9526cb99d3e5579105f9d5c4097902eebe461731` |

`guard_u1r_calls` 分别为 846431、121998、104193。

## 3. v15 阻断反例的关闭：manifest 内容与远端 tree object 绑定（H5）

在真实初始 root、完整路径名、重写本地 receipt 的一致伪造历史模型下，v16 新增检查位于 `uh2_i08_segment_publication.py:202-255`：按 I08 冻结规则（`.gz` 原样，其余 `gzip.compress(raw, mtime=0)`，512 KiB 分块）从本地文件重算 `size/sha/chunks` 与 Git blob SHA1，并对最终 published tree 的 `data/segment_*/objects/<chunkhash>` 路径集合和 blob SHA1 精确比较；同时校验 `manifest.dirs == [segment_N]`。独立 H5 结果如下（除明确标注的 accepted 正控外，均 `state=FAILED`、`result_state=FAILED`、`calls=[]`、`local_unchanged=true`、`cold_unchanged=true`、`quarantine_exists=false`、`journal_exists=false`、`remote_tip_unchanged=true`）：

| H5 场景 | 结果/错误 |
|---|---|
| `v16_history_coherent_fake_names_boundary`（精确 v15 反例：19 路径、全零 sha/chunks、`dirs=[]`、无 payload object） | 拒绝：`published manifest dirs mismatch 1` |
| `v16_history_names_minimal_dirs_ok_zero_metadata`（`dirs` 已修正，仍全零 sha/chunks） | 拒绝：`manifest size/sha vs local mismatch boundary_00000.json.gz` |
| `v16_history_payload_no_objects`（manifest 元数据/chunks 全真，远端 0 个 object） | 拒绝：`remote published tree objects mismatch expected manifests/local payload` |
| `v16_history_payload_missing_object`（少 1 个 object，tree 18/19） | 拒绝：`remote published tree objects mismatch expected manifests/local payload` |
| `v16_history_payload_extra_object`（多 1 个 object，tree 20/19） | 拒绝：`remote published tree objects mismatch expected manifests/local payload` |
| `v16_history_payload_wrong_object`（object 内容/ Git blob SHA1 错） | 拒绝：`remote published tree objects mismatch expected manifests/local payload` |
| `v16_history_payload_wrong_segment_object`（object 移到 `segment_00002/objects`） | 拒绝：`remote published tree objects mismatch expected manifests/local payload` |
| `v16_history_payload_size_mismatch` | 拒绝：`manifest size/sha vs local mismatch boundary_00000.json.gz` |
| `v16_history_payload_sha_mismatch` | 拒绝：`manifest size/sha vs local mismatch boundary_00000.json.gz` |
| `v16_history_payload_chunks_mismatch` | 拒绝：`manifest chunks vs local mismatch boundary_00000.json.gz` |
| `v16_history_payload_valid`（正确 payload objects） | 正控通过：`state=PASS_FIXTURE_REPLAY_ONLY_NOT_ADMITTED`、`calls=[5,6,7,8,9,10]`、`resume_index=1`、`resumed_from_segment=1`、`resumed_from_count=4`、`terminal_complete=true`、`remote_commit_count_after=7` |
| `v16_history_payload_valid_duplicate_path`（重复一项合法 manifest path） | 正控通过（见非阻断观察） |

因此 v15 的“精确路径名但全零 sha/chunks、无远端 payload blob”反例在 v16 被明确拒绝；同时补上真实重算对象后的正控可正常完成 resume，排除了对合法历史误拒绝的回归。

## 4. H4 历史字段与继承负控

19 项 manifest/初始状态伪造用例全部在 `attach_resume` 阶段拒绝，均为 `state=FAILED`、`calls=[]`、local/cold 逐字节未变、无 quarantine/journal：

- 初始 root 状态：`initial_state_wrong_head`、`initial_state_wrong_phase`、`initial_state_wrong_seq` → `initial root state mismatch`；
- manifest 缺失/identity/anchor：`manifest_missing` → `published manifest missing 1`；`schema_mismatch`、`run_id_mismatch`、`root_mismatch` → `published manifest identity mismatch 1`；`anchor_mismatch`、`segment_mismatch`、`end_mismatch`、`previous_mismatch` → `published manifest anchor/segment/count/previous mismatch 1`；
- 文件列表/目录/起止：`files_empty`、`files_malformed_list`、`files_malformed_item` → `published manifest files malformed 1`；`files_missing`、`files_extra` → `published manifest file list mismatch 1`；`manifest_dirs_empty`、`manifest_dirs_extra` → `published manifest dirs mismatch 1`；`start_mismatch` → `published manifest start/end mismatch 1`。

其余继承自 v15 的 resume 测试全部保持：`happy_k1_attach_and_terminal`（10 steps、`terminal_complete=true`）、`happy_k2_two_receipt_prefix`（2 个已发布 receipt 前缀、`terminal_complete=true`）、`terminal_536_synthetic_chain`（`complete=true`、`present_count=536`、`terminal_complete=true`）、35 项 claim 攻击、7 项 receipt 攻击、初始/中间 receipt 伪造、identity/segment-size mismatch、已有 result 拒绝等均按预期；resume 结果共 35 个结果组，`native_calls=0`。

## 5. post-quarantine 失败计量与生产路径

新增 H5 测试沿用 v15 修复后的失败计量逻辑，结果仍保持：

- 普通模式（H6）：冷前缀损坏后在 quarantine 之后失败；`error=close manifest`、`calls=[]`、5 个 quarantine 文件保留（含 local/cold `partial_tail.bin`）、`result_has_resume_quarantine=true`、`result_has_resume_moved_paths=true`、`result_resume_index=1`、`result_resumed_from_segment=1`、`result_resumed_from_count=4`；`storage_before_receipt.logical_bytes=132455`、`tracked_paths=197`、`accounting_uncertain=true`；实际 local+cold+quarantine 逻辑字节 `23260`、quarantine `147`、tracked paths under local/cold/quarantine 为 `21/21/11`。
- production 模式（fake scratch，无真实 mount）：同构失败 `storage_before_receipt.logical_bytes=28344`、`tracked_paths=58`、`accounting_uncertain=true`；实际 local+cold+quarantine `23270`、quarantine `157`、tracked paths 为 `21/21/11`。`production_invalid_claim_pre_quarantine`、`production_forged_history_pre_quarantine` 均在 quarantine 前失败且无 local/cold 修改、无 quarantine/journal。

## 6. 并发、回归、容量与旧证据

- **并发**：`happy_production` 为 `PASS_PRODUCTION_MECHANICS_FIXTURE_NOT_ADMITTED`、`completed=4`、`attempt_count=4`、`executed=false`；所有 step 线程为 `MainThread`，压缩线程为 `ThreadPoolExecutor-0_0/0_1`、`max_concurrent_gzip=2`，8 条 `gz_records` 均 `bytes_equal_to_sequential=true`；并发与串行归档 `archive_local_equals_concurrent=true`、`archive_remote_equals_concurrent=true`，`archive_local_files=19`；`mount_mounted=true`、`mount_left=false`。事件/边界注入分别得到 `INJECTED_GZIP_EVENT_FAILURE_STEP2`（attempt 2、completed 1、无 step3、无活跃线程、`mount_left=false`）和 `INJECTED_GZIP_BOUNDARY_FAILURE_STEP1`（attempt 1、无下一 event/boundary、无活跃线程、`mount_left=false`）。policy 保持 `NATIVE_SEQUENTIAL_IO_COMPRESSION_THREADS_2`、`LAST_PUBLISHED_SEGMENT_BOUNDARY_V1`。
- **回归**：boundary/ENOSPC、受限 tmpfs、`production_initialize_24m_tmpfs`（`initialized=true`、UNARMED、scratch 24 MiB）、受限 4 MiB tmpfs 的 ENOSPC 失败回执、prewrite reserve 拒绝、unbounded scratch 拒绝、filter fallback 拒绝、推送前/提交后旧对象漂移与 untracked/tampered path 检查、终局 receipt 链正负控均通过；`capacity_arithmetic.matches_preflight_constants=true`。容量常量保持：`BUDGET=68488`、`SEGMENT_SIZE=128`（536 段）、CAPS `{attempt:4096,event:65536,boundary:16384,verified:4096}`、`single=6,171,590,656`、`dual=12,343,181,312`、`STORAGE_BOUND=9,546,563,584`、`dual` 超限 `2,796,617,728` B、`GIT_SCRATCH_FS_BYTES=536,870,912`、`RECEIPT_RESERVE=1,048,576`。
- **旧证据与 claims**：旧 v12 快照 3967 个文件复核 `changed=0, missing=0`；旧 v12 global claim `/var/tmp/uh2_origin200_global_one_shot_claim.json` SHA256 仍为 `c2b9e8ac17beeefed0d8ef9e917e72141b93539835081e095083da1211d42ede`；`/var/tmp/uh2_origin200_global_one_shot_claim_v13.json` 不存在。
- **工作树与挂载**：无测试残留 tmpfs 挂载；仅保留预先存在的旧 v12 scratch 挂载 `/root/uh2_origin200_run_20261228_01/result.json.PUBLISH_SCRATCH`。`/root/chatgpt_asm` 在写本报告前仅有审计前已有未跟踪 `uh2_i08_v8_target_fixture_g8zr8pk8/`；本报告写后新增本报告为未跟踪文件，未提交；无正式 admission JSON。

## 7. 非阻断观察、裁决与复现

- **非阻断观察**：manifest 的 `files[]` 以路径集合与 `got_by_path` 字典校验，未显式禁止重复路径；独立 H5 的 `payload_valid_duplicate_path` 显示重复的合法条目可被接受。此路径不能绕过本地重算的 `size/sha/chunks`、对象路径集合或 blob SHA1 绑定，冲突/伪造内容仍被拒绝，不构成真实 P0/P1。Tree 检查绑定 object 路径与 Git blob SHA1（未在验证阶段另行 fetch blob 内容）；正常 Git transport 已拒绝引用缺失 blob 的 tree，且本地重算的 blob SHA1 已构成密码学内容绑定。
- **裁决**：**`ADMIT`**。v15 的 H5 阻断反例在 v16 被 dirs、metadata/chunks、tree object 三层检查及无副作用路径关闭；19 项 H4 历史字段/初始状态攻击、继承的 resume/claim/receipt/536 段测试、post-quarantine 失败计量、并发与回归均通过；未发现新的真实 P0/P1；容量边界、旧证据与 claims 未变。本裁决仅针对 v16 工程候选，不改变“无真实 D/user 授权不得原生执行”的边界。

复现（仓库外，不提交）：

```bash
PYTHONHASHSEED=1 python3 -I /root/d_v16_audit/d_v16_resume_tests.py
PYTHONHASHSEED=1 python3 -I /root/d_v16_audit/d_v16_concurrency_tests.py
PYTHONHASHSEED=1 python3 -I /root/d_v16_audit/d_v16_regression_tests.py
```

精确 v16 verifier 与集成 verifier 已在 `/root/uh2_v16_isolated` 分别以 `PYTHONHASHSEED=1 python3 verify_uh2_origin200_long_runner.py` 和 `python3 verify_uh2_i08_segment_integration_v11.py` 完成；全部结果文件位于 `/root/d_v16_audit/`。
