# A · UH2 v16：续传历史 manifest 条目与远端 Git payload 树绑定

- 日期：2026-12-28
- 继承：独立 D v15 否决 `D_UH2_ORIGIN200_V15_FINAL_REVIEW.md`（SHA256 `00514933545c7251898d281e029fd9b945c17b17cc09284d9a9c4e3afdc56b93`）、v15 提交 `0d505e4817db60dd286b93527e63793cb8e5e263`。
- 角色：A（工程候选作者）；不是独立 D 准入，也不是用户新授权。
- 裁决：**V16_HISTORY_PAYLOAD_BINDING_CANDIDATE_FOR_INDEPENDENT_D / BLOCKED_NOT_ADMITTED**。

## 1. D v15 反例与 v16 修复

D v15 构造“一致伪造历史”：使用真实初始 root、保留 19 个正确路径名，但 manifest `files[].sha/chunks` 全零、远端无 payload blob，并重写本地 receipt；v15 仅校验路径名集合而接受。v16 在 `Publisher.verify_resume_history` 中增加：

1. 对每个 receipt 的每个 manifest 文件条目，读取 local archive 对应原文件 raw bytes：
   - `files[].size == len(raw)`、`files[].sha == SHA256(raw)`；
   - 按冻结 I08 pack 规则重算 gzip/原始分块：`.gz` 保留原字节，其它用 `gzip.compress(raw, mtime=0)`；按 512KiB 切块，`files[].chunks` 必须逐项等于重算的 chunk SHA256 列表；
   - 由 raw/压缩块计算 Git blob SHA1（`blob <len>\\0<chunk>`），要求最终 published Git tree 中 `data/segment_N/objects/<chunkhash>` 的 blob SHA1 与本地 chunk 计算值一致；
   - 最终 published 树的 `data/segment_*/objects/*` 路径集合必须**精确等于**所有 receipt manifest 重算出的对象集合，不允许缺失/额外对象。
2. 校验 `manifest.dirs` 精确为 `[segment_N]`；保持上一版 schema/run_id/root/previous/anchor/segment/start/end/count/files 路径集合、根 commit、初始 UNARMED state==local identity、commit 父链与远端 tip 校验。
3. 保留 v15 的隔离前只读校验顺序、post-quarantine 失败真实计量与 quarantine/moved 字段、失败回执写出。

## 2. 版本与验证

| 对象 | SHA256 |
|---|---|
| runner v16 | `552693b1289a24f2d2d5a32013902e302cfbac67c14eb3d2057df4415f213eae` |
| I08 适配器 | `012c1e2578d1e6f610177091a0dbf2a766531af18c488c14810ae8324811ffbf` |
| verifier v16 | `1576f7ea12f7e9710344f81983a042829e34a1620379ebe4d84b8399fada3e3f` |
| v16 preflight | `3de4008b4283d6527a5c23d5ad7577d941d7cf3d7c759b3d17df4f451fe1c1b7` |
| v16 集成重跑 | `c509c5aef070e5e3087bbbbfe38253393f961953882b3c67526c792ad2e7d43b` |

- `PYTHONHASHSEED=1/2` 两次运行 v16 verifier：退出 0、结果逐字节一致；**55 tests**（含续传负控、伪造 receipt 历史、无效 claim 无副作用、post-quarantine audit 失败计量、536 终局链、P0 回归、并发）；guard 16/0、`native_calls=0`、真实 v13-v16 global claim 未创建；15 冻结锁 + 5 工程锁。
- 正常 K=1/K=2 续传、quarantine、local/cold/远端状态/历史父链、并发/集成验证均通过；旧 v12 运行证据/claims/tmpfs scratch/global claim 不动；v13-v16 使用新 global claim 路径 `/var/tmp/uh2_origin200_global_one_shot_claim_v13.json`（未创建）。
- D v15 报告与独立测试/结果已归档（`D_UH2_ORIGIN200_V15_FINAL_REVIEW.md`、`d_v15_*`）。

## 3. 当前阻断与下一步

1. **BLOCKED_NOT_ADMITTED**。尚无独立 D 对精确 v16 的准入，无用户针对 v16 精确 SHA/新 run_id/新路径的绑定一次性授权；旧 v12 授权已消耗，不可继承。
2. 下一步交独立 D 复审精确 v16（manifest entry sha/size/chunks/dirs 与 remote Git tree payload blob SHA1 绑定、既有全部续传/失败/并发/P0 测试、容量边界）；通过后再需用户对 v16 精确 SHA、新 run_id（建议 `uh2-origin200-20261228-02`）、新路径及 v13/v16 global claim 路径的明确一次性授权。
3. 容量/真实端点边界仍保留：双副本最坏逐拍 12,343,181,312 B > STORAGE_BOUND 9,546,563,584 B；真实 GitHub 68488 全程容量/吞吐未证；续传仅从最后远端 PUBLISHED 整段恢复并隔离未发布段。GAP13/U10/共同 Φ OPEN，Stage 9b/10 未通过。
