# D · UH2 origin200 v15 独立复审

- 角色：独立 D 审计
- 输入提交：`0d505e4817db60dd286b93527e63793cb8e5e263`（`main`）
- 前序审查：`D_UH2_ORIGIN200_V14_FINAL_REVIEW.md`（SHA256 `5fd13af96be6a84e555fc1446cbc98795ba8b6b2971be15611f56e08ad38c012`，`BLOCKED`）
- 约束：零原生运行；未修改冻结物理/旧证据/`CURRENT.md`/`HANDOFF.md`；未创建真实 claim、生产 ref、真实凭证或正式 D admission JSON；未提交。
- 裁决：**`BLOCKED`（不 ADMIT 精确 v15 `0d505e4817db60dd286b93527e63793cb8e5e263`）**

## 1. 精确版本与独立运行

| 对象 | SHA256 |
|---|---|
| runner v15 | `e6437cbb19940ad18dc8d329930baf33c4d32245c84a9b734230c3355fecf2b1` |
| I08 adapter v15 | `c17f8dfc4810b5ab364d8ec06b418b4b5bb9243baa58a0109f08c281f38cbbf7` |
| verifier v15 | `dd8e2e25cfabdc05696ff4612131f537afc52f2dbf93bd7cc7a5cb1ca8f79bde` |
| 集成 verifier v11 | `f3f4abde5a371436eb5c6e6db8f6bd56e8ee8c706cf1169262c5585db1e0bc82` |
| committed v15 preflight result | `e64dccdd95a18b315e02ef0e3808cd0b811895035dbd6d67a377514dd2f1fa62` |
| committed v15 integration result | `35df4b3fb74572ad5c00db696533d15295592e96096bbcbdecf78271613faccc` |
| A v15 decision | `6de18287df395820bf88c4814fa00c7d6749270ae9fbde818c7eff3835c22947` |

- 在干净 `git archive 0d505e48` 工作区 `/root/uh2_v15_isolated` 独立运行 v15 verifier（精确源文件未改）：exit 0，stderr 空；stdout 为 `runner e6437cbb... tests 55 guard_armed 16 native_calls=0`。独立生成的 preflight JSON SHA256 `fef54c7427691b1be3351273a86682d1993639ff51e0f135882d912e03e8e79e`；与 committed `e64dccdd...` 仅因隔离工作区路径长度不同导致 `long_536_receipt_chain_bounded` 两个 `bounded_*_bytes` 相差 10 字节（`bounded_failure_bytes` 822→832、`bounded_success_bytes` 806→816），55 项测试和全部语义字段一致。新增负控 `resume_post_quarantine_failure_accounted` 通过（`moved=2`、`storage_logical_nonzero=true`、`tracked_nonzero=true`、`error=Extra data: line 2 column 1 (char 214)`）。
- 独立运行 v11 集成 verifier：exit 0，stderr 空；stdout 文件 SHA256 `f359c26f8d0dc8ce0278d73262b1edd7b8603d6b5f3104bbf993e5c51bd305de`。`successful_replay`、`interruption_after_staged`、`terminal_receipt_loss`、迁移残件等场景均符合既有预期；`native_calls=0`、`real_global_claim_created=false`、observer phase counts `{age_one:192,gate_one:192,input_one:192}`。与 committed `35df4b...` 的差异仅为隔离工作区路径、临时目录生成的 Git commit hash 和路径长度导致的 `logical_bytes`（66318→66408 等）及相应 `receipts_dir`/`last_receipt_path`，语义字段一致。

## 2. 独立审计脚本与结果

所有审计脚本与夹具位于仓库外 `/root/d_v15_audit/`；只用 `file://` 一次性裸仓和临时目录，捕获 U1-R 原生入口，`native_calls=0`，未接触真实 GitHub、生产 ref 或凭证。

| 脚本 | 脚本 SHA256 | 结果 SHA256 |
|---|---|---|
| `d_v15_resume_tests.py` | `0974fd048fc53389684a24e5f1bb90663bf3a87368df677db71896d0e2471a8f` | `52619ad886f84e24ccfb6ea9304a233472fe666338fdea2841eb99a40957426d` |
| `d_v15_concurrency_tests.py` | `ed6f79acdec9532c9c4a3bb60938dec52c59c6f2477c7800e72798f6659d6c32` | `4ad2b0c4b5432ab5efa50ecfd441d5879f1f37b9f9f274165b791ee22c719582` |
| `d_v15_regression_tests.py` | `c12d72c6a9eab127bdb6be7ce04aa435a5276281fe67a3dfd9a4474a95ed60d3` | `2dd5d3e01008d51dc9fc3bd5a0a295c137893b739db0d301a5be7d02e3350214` |

三项均 exit 0、stderr 空；`real_global_claim_created=false`、`production_ref_created=false`、`real_remote_contact=false`。回归脚本仅在审计进程内中和 `os.fsync` 以避免共享主机 journal 等待，不改变语义或写盘结果。

## 3. 已确认修复的 v14 P1（post-quarantine 失败计量与字段）

- **普通模式**：K=1 已发布前缀 + 未发布 `segment_00002`，篡改冷归档 `segment_00001/verified_00001.json` 末尾一字节后执行 resume。前置校验通过，`resume_restore_prefix` 将 `segment_00002` 移入 `result.json.RESUME_QUARANTINE/resume_0001/`（5 个 quarantine 文件，含 `archive/.../partial_tail.bin` 和 `cold_archive/.../partial_tail.bin`，`quarantine_marker_preserved=true`），随后 audit 因 `close manifest` 失败。结果：
  - `state=FAILED`、`result_state=FAILED`、`returned=false`、`system_exit="2"`、`calls=[]`、`journal_exists=false`；
  - `resume_index=1`、`resumed_from_segment=1`、`resumed_from_count=4`、`resume_quarantine` 存在、`resume_moved_paths` 存在（2 项：local 与 cold 的 `segment_00002` 移动）；
  - `storage_before_receipt`：`logical_bytes=132453`、`tracked_paths=197`、`uncertain_operations=1`、`accounting_uncertain=true`、`effective_logical_bytes=132453`；
  - 实际 local+cold+quarantine 逻辑字节 `23260`，quarantine `147`，tracked paths 下 local `21`、cold `21`、quarantine `11`；
  - 失败回执实际写出，`receipt_storage` 与 `storage_before_receipt` 一致，`publication_uncertain=false`。
- **production 模式**：同构失败路径在 fake scratch、`production=True` 下复现，`scratch_dirs` 记录 `result.json.PUBLISH_SCRATCH_RESUME_0001`；结果 `state=FAILED`、`calls=[]`、无 journal、5 个 quarantine 文件保留，字段均存在；`storage_before_receipt`：`logical_bytes=28344`、`tracked_paths=58`、`uncertain_operations=1`、`accounting_uncertain=true`；实际 local+cold+quarantine 逻辑字节 `23270`，quarantine `157`，tracked paths 下 local `21`、cold `21`、quarantine `11`；失败回执写出成功。
- 源码对应：`uh2_origin200_long_runner.py:740-767` 原地记录 `restore_started/resume_index/quarantine_dir/moved`，`1051-1077` 失败分支重扫 local/cold/receipts/quarantine/claims 并写入真实快照和 `resume_*` 字段。
- **结论**：v14 的 P1 资源账本错误、缺失 quarantine/moved 字段，以及 quarantine 后失败未标 `accounting_uncertain` 的问题，在普通和生产路径均已修复；新负控与独立审计一致。

## 4. 已确认修复的 v14 历史字段/初始状态检查（H4 负控）

独立构造一致伪造历史并重写本地 receipt，逐项测试 `verify_resume_history` 新检查；所有 15 项均在 `attach_resume` 阶段拒绝，`calls=[]`、local/cold 逐字节未变、无 quarantine/journal：

- `anchor_mismatch`、`end_mismatch`、`previous_mismatch`、`segment_mismatch`：`published manifest anchor/segment/count/previous mismatch 1`；
- `manifest_missing`：`published manifest missing 1`；
- `schema_mismatch`、`run_id_mismatch`、`root_mismatch`：`published manifest identity mismatch 1`；
- `files_empty`、`files_missing`、`files_extra`、`start_mismatch`：`published manifest file list mismatch 1`；
- `initial_state_wrong_head`、`initial_state_wrong_phase`、`initial_state_wrong_seq`：`initial root state mismatch`。
- 原有 K=1/K=2 续传、重复续传、local/cold 前缀、远端 state/tip/staged、已有 result 拒绝、536 段终局链、全部 claim 攻击（35 项）等负控均保持通过。

## 5. 仍未关闭的信任边界反例（v15 阻断项）

v15 的 manifest 路径集合检查和初始 root state 绑定确实拒绝了 v14 的“空 manifest”反例，但仍未验证 manifest 文件条目内容与远端 payload。审计在 H5 构造了与 v14 同类、但满足 v15 路径集合检查的一致伪造历史：

- 保留真实初始 root commit（其 `data/STATE.json` 仍与本地 `identity.json` SHA 匹配，`initial_state` 检查通过）；
- 在真实 root 后追加空 fake staged commit、写入伪造 published commit：`manifest.json` 的 `files` 精确包含本地 `CLOSE.json` 的全部 19 个路径（含 `identity.json`、`boundary_00000.json.gz`、`segment_00001/CLOSE.json` 和各 transition 文件），但每个条目的 `sha` 为 64 个 `0`、`size=1`、`chunks=[0*64]`，`dirs=[]`；远端 `data/segment_00001` 实际只有 `manifest.json` 一个 blob，没有任何 segment payload/object；
- 同步重写本地 receipt 的 `staged`/`published`/`manifest_sha256`，force-push 到一次性 `file://` 测试 ref；
- 结果：`verify_resume_history` 全部通过，`attach_resume` 成功，resume 继续执行并得到
  - `state=PASS_FIXTURE_REPLAY_ONLY_NOT_ADMITTED`、`result_state=PASS_FIXTURE_REPLAY_ONLY_NOT_ADMITTED`、`returned=true`；
  - `calls=[5,6,7,8,9,10]`、`resume_index=1`、`resumed_from_segment=1`、`resumed_from_count=4`；
  - `terminal_complete=true`，远端 `remote_tip_after=2f3636920f7471c76f9e465b55dc06d96fa9f450`、`remote_commit_count_after=7`；
  - 最终远端 tip 中的 `data/segment_00001/manifest.json` 仍是上述伪造 manifest（19 条全零 sha/chunks、`files` 路径名精确匹配、无 payload）；
  - `fake_tree_files=['data/STATE.json','data/segment_00001/manifest.json']`。

源码定位：`uh2_i08_segment_publication.py:208-220` 只检查 manifest blob 的 SHA 与 `schema/run_id/root/previous/anchor/segment/end/count`、`files[].path` 集合及 `start/end`；未检查每个 `files[]` 的 `sha/size/chunks` 与本地 `CLOSE.json`/远端 Git 对象或中间提交树，未检查 `dirs` 或远端实际 payload。`attach_resume` 后续只检查远端 `STATE.json`（可随伪造 commit 重写）和 tip，不检查历史 payload。仅在远端 branch 被强推且本地 receipt 被一致重写时该反例成立（与 v14 反例威胁前提相同）；它证明 v15 的“exact path set”并未绑定 manifest 内容/远端实际归档，仍不能声称 `verify_resume_history` 在一致替换场景证明真实 PUBLISHED 内容。

## 6. 并发、容量、旧证据与工作树

- **并发/压缩回归**：v15 concurrency 结果 `happy_production` 与 `sequential_baseline` 均完成 4 步、`archive_local_equals_remote=true`、并发 archive 与串行基线逐字节一致；`gzip_records` 8 条均 `bytes_equal_to_sequential=true`，`max_concurrent_gzip=2`、`compression_thread_names=['ThreadPoolExecutor-0_0','ThreadPoolExecutor-0_1']`，所有 step 线程为 `MainThread`；`gzip_boundary_failure`（attempt 1、`error=INJECTED_GZIP_BOUNDARY_FAILURE_STEP1`、无 event/boundary 下一文件、无活跃线程、`mount_left=false`）与 `gzip_event_failure`（completed 1、attempt 2、无 step3、无活跃线程、`mount_left=false`）均按预期失败并保留失败结果；production 场景 `executed=false`、`mount_left=false`。无测试残留挂载。
- **v15 regression**：11 个场景全部通过；`capacity_arithmetic.matches_preflight_constants=true`；boundary/ENOSPC、受限 tmpfs、推送前漂移/未跟踪/篡改检查、终局 receipt 负控均通过；`native_calls=0`、`guard_u1r_calls=104193`，无残留挂载。
- **容量边界保留**：`BUDGET=68488`、`SEGMENT_SIZE=128`（536 段）、CAPS `{attempt:4096,event:65536,boundary:16384,verified:4096}`、`single=6,171,590,656`、`dual=12,343,181,312`、`STORAGE_BOUND=9,546,563,584`、`dual` 超限 `2,796,617,728` B；`GIT_SCRATCH_FS_BYTES=536,870,912`、`RECEIPT_RESERVE=1,048,576`。68488 全程真实 GitHub 容量/吞吐仍未证明，模型/preflight 不能替代容量证明。
- **旧证据与 claims**：旧 v12 快照 3967 个文件复核 `changed=0, missing=0`；旧 v12 global claim `/var/tmp/uh2_origin200_global_one_shot_claim.json` SHA256 仍为 `c2b9e8ac17beeefed0d8ef9e917e72141b93539835081e095083da1211d42ede`；v13/v14/v15 路径 `/var/tmp/uh2_origin200_global_one_shot_claim_v13.json` 等均不存在。
- **工作树与挂载**：无测试残留 tmpfs 挂载；仅剩预先存在的旧 v12 scratch 挂载 `/root/uh2_origin200_run_20261228_01/result.json.PUBLISH_SCRATCH`。`/root/chatgpt_asm` 仅保留审计前已有未跟踪 `uh2_i08_v8_target_fixture_g8zr8pk8/` 及本报告；无提交、无正式 D admission JSON。

## 7. 裁决摘要与复现

**`BLOCKED`**：

1. **已修复**：v14 post-quarantine 失败计量/字段 P1 在普通和生产路径均修复，失败回执含实际 storage、quarantine、moved 与 `accounting_uncertain=true`；初始 root state 与 manifest 字段/路径集合负控全部在 quarantine 前拒绝。
2. **仍阻断**：`verify_resume_history` 的 manifest 约束仅检查路径名集合，不检查 `files[]` 的 `sha/size/chunks`、`dirs` 或远端 Git tree 中真实 payload。H5 的一致伪造历史（精确 19 条路径名、全零 sha/chunks、无 segment payload blob、重写本地 receipt）仍使 resume 成功并 `terminal_complete=true`，最终远端保留伪造 manifest。需要将 manifest 条目内容与本地 `CLOSE.json`/远端实际对象绑定（并校验 payload 树），或由用户/A 明确接受“禁止远端 branch 强推且本地 receipt 不可改写”的威胁边界后，再复审。

复现（仓库外，不提交）：

```bash
PYTHONHASHSEED=1 python3 -I /root/d_v15_audit/d_v15_resume_tests.py
python3 -I /root/d_v15_audit/d_v15_concurrency_tests.py
python3 -I /root/d_v15_audit/d_v15_regression_tests.py
```

v15 独立 verifier/集成已在 `/root/uh2_v15_isolated` 以 `PYTHONHASHSEED=1 python3 verify_uh2_origin200_long_runner.py` 与 `python3 verify_uh2_i08_segment_integration_v11.py` 完成；上述 H5 反例详见 `resume_result.json` 的 `results.v15_history_coherent_fake_names_boundary`。
