# A · UH2 v15：续传后置失败计量与历史 manifest 绑定修复

- 日期：2026-12-28
- 继承：独立 D v14 否决 `D_UH2_ORIGIN200_V14_FINAL_REVIEW.md`（SHA256 `5fd13af96be6a84e555fc1446cbc98795ba8b6b2971be15611f56e08ad38c012`）、v14 提交 `d838d74aaae0e6fa3d0b21133d558c4810752b60`。
- 角色：A（工程候选作者）；不是独立 D 准入，也不是用户新授权。
- 裁决：**V15_RESUME_ACCOUNTING_HISTORY_CANDIDATE_FOR_INDEPENDENT_D / BLOCKED_NOT_ADMITTED**。

## 1. D v14 反例与 v15 修复

1. **续传 quarantine 后 audit 失败时失败回执计量/字段缺失**：
   - `resume_restore_prefix` 现在在移动前/移动中原地记录 `restore_started`、`resume_index`、`quarantine_dir`、`moved` 列表；
   - 运行器异常处理在 resume 失败时重新扫描 local/cold/receipts/RESUME_QUARANTINE 与 claims，若已进入 quarantine 后则追加 `resume_restore_failed_after_quarantine` 到 `accounting_uncertain`；
   - 失败结果包含 `resume_quarantine`、`resume_moved_paths`、`resume_index`、`resumed_from_segment/count`，`storage_before_receipt` 为真实扫描值（nonzero logical/tracked_paths、accounting_uncertain=true），失败回执继续写出。
   - 新增负控 `resume_post_quarantine_failure_accounted`：复制合法续传前缀并破坏 cold segment1，quarantine 后 audit 失败；验证失败回执含 quarantine/moved、实际存储非零、状态 uncertain、无 native 调用。
2. **伪造历史/空 manifest 信任边界收紧**：
   - `Publisher.verify_resume_history` 额外验证初始 root commit 的 `data/STATE.json` 规范字节等于 UNARMED/seq0/count0/run_id/root，且 head 等于本地 `identity.json` 的 SHA256；
   - 对每个 receipt 的 final published manifest 验证 `schema/run_id/root`、`previous`（前段 head，首段为 identity SHA）、`anchor/segment/start/end/count`，并要求 manifest `files` 路径集合**精确等于**本地 `CLOSE.json` 所列步骤文件 + `CLOSE.json`（首段另加 `identity.json`、`boundary_00000.json.gz`）；空/缺/多路径均拒绝。
   - 原有独立历史 clone、commit 存在性/父链/首个根 commit 与实际远端 tip 核验保持；此收紧仅降低一致伪造风险，不宣称获得外部不可重写根锚。

## 2. 版本与验证

| 对象 | SHA256 |
|---|---|
| runner v15 | `e6437cbb19940ad18dc8d329930baf33c4d32245c84a9b734230c3355fecf2b1` |
| I08 适配器 | `c17f8dfc4810b5ab364d8ec06b418b4b5bb9243baa58a0109f08c281f38cbbf7` |
| verifier v15 | `dd8e2e25cfabdc05696ff4612131f537afc52f2dbf93bd7cc7a5cb1ca8f79bde` |
| v15 preflight | `e64dccdd95a18b315e02ef0e3808cd0b811895035dbd6d67a377514dd2f1fa62` |
| v15 集成重跑结果 | `35df4b3fb74572ad5c00db696533d15295592e96096bbcbdecf78271613faccc` |

- `PYTHONHASHSEED=1/2` 两次 verifier：退出 0、结果逐字节一致；**55 tests**（v14 54 + `resume_post_quarantine_failure_accounted`）、guard 16/0、`native_calls=0`、真实 v13/v14/v15 全局 claim 未创建；15 冻结锁 + 5 工程锁。
- 既有正常 K=1/K=2 续传、重复续传、quarantine、claims 拒绝无副作用、伪造 receipt 历史拒绝、local/cold/远端状态校验、536 段/回执链终局、P0-1/P0-2/P0-3 回归、受控 2 线程 gzip 并发全部保留并通过。
- 旧 v12 运行证据/claims/tmpfs scratch 及旧 v12 global claim 保留不动；v13-v15 使用新 global claim 路径 `/var/tmp/uh2_origin200_global_one_shot_claim_v13.json`（仍未创建）。
- D v14 报告及独立测试脚本/结果已归档到 `science/Q-GAP13-5_UH2_CONTINUOUS/`。

## 3. 当前阻断与下一步

1. **BLOCKED_NOT_ADMITTED**。v15 尚无独立 D 对精确 v15 的准入，也无用户针对 v15 精确 SHA/新 run_id/新路径的绑定授权；旧 v12 授权已消耗，v13/v14 未获 D 准入。
2. 需独立 D 复审精确 v15（失败计量修复、manifest/initial-state 绑定、全部 55 项及既有续传/并发/P0 回归、容量边界）；通过后再需用户对 v15 精确 SHA、新 run_id（建议 `uh2-origin200-20261228-02`）、新路径与新 global claim 的一次性授权。
3. 容量/真实端点边界仍保留：双副本最坏逐拍 12,343,181,312 B > STORAGE_BOUND 9,546,563,584 B；真实 GitHub 68488 全程容量/吞吐未证；续传仅从最后远端 PUBLISHED 整段恢复并隔离未发布段（最多放弃 127 步重算）。GAP13/U10/共同 Φ OPEN，Stage 9b/10 未通过。
