# A · UH2 v18：恢复 PUBLISHED 全量冷读，保留 page-cache 批量同步

- 日期：2026-12-28
- 继承：独立 D v17 否决 `D_UH2_ORIGIN200_V17_FINAL_REVIEW.md`（SHA256 `d08dd27ec260f5ee289e440901fc981e3d093eeef647fe169dea59d7dafcb8f5`）、v17 提交 `5a9aebc388ca8c2b621b8546a7697f454ce238f7`。
- 角色：A（工程候选作者）；不是独立 D 准入，也不是用户新授权。
- 裁决：**V18_FULL_PUBLISHED_COLD_READBACK_CANDIDATE_FOR_INDEPENDENT_D / BLOCKED_NOT_ADMITTED**。

## 1. D v17 阻断与 v18 修复

D v17 确认 page-cache/fast persist、syncfs 失败/ENOSPC/partial 回读、未封段残留/续传、并发、旧证据保留等 targeted tests 全部通过；但发现最终 PUBLISHED 只做 STATE-only 冷读和 tree object id 比较时，若远端 payload loose object 在 STAGED 冷读后或 PUBLISHED 推送后被破坏/替换，v17 仍会返回成功并写回执；`git fsck` 报 hash-path mismatch/missing blob。该问题与 v9 P0-3 同属最终树完整性缺口。

v18 修复：
- 恢复每个 PUBLISHED 段后的**完整独立冷 clone**（`fresh(final,pub,seg)`）与 `_verify_tree(..., staged_pkt=pkt, state_expected=pubstate)`：重新下载并逐字节核验最终 published 树的 manifest、全部对象（与 STAGED 冷对象及本地原件相等）、STATE 与 CLOSE；任何远端对象被替换/缺失/错哈希均拒绝。
- 保留 v17 的 page-cache/fast create-only 写入和每段 local `syncfs`、cold `syncfs` 优化（D v17 targeted tests 已认可这些部分）；每段不逐文件 fsync，未封段断电最多损失当前未发布段并从最后 PUBLISHED 恢复。
- 保留 STAGED 完整冷读、pre-push CAS 白名单、终局回执链/远端 tip、resume 历史/claim/失败计量、2 线程 gzip 并发等全部 v16/v17 逻辑。
- 独立 v17 报告与 targeted/concurrency 测试及结果已归档；v17 未运行，`/var/tmp/uh2_origin200_global_one_shot_claim_v17.json` 仍未创建；v18 沿用该新 claim 路径，不触碰旧 v12/v16 claims/证据。

## 2. 验证与哈希

| 对象 | SHA256 |
|---|---|
| runner v18 | `e8f3c71d3bc4f5a5b7e9bdc782e9a9fb16048dfd107b7e2414eb4dcf54b8dd03` |
| I08 适配器 | `ef7993311a8fab8d04dcca28ba8152611792381649508d01317c12ac28a54db5` |
| verifier v18 | `421a3c2424569407d9911796a24ee57243d725d547040206fe1218d5d78c37f0` |
| v18 preflight | `d3337977e4399771fd9b1425affe40317b768d93a83fba77dbeeea1723df1df2` |
| v18 集成重跑 | `27a03ff2ecf24268963201732bfdd6c9f3696a3a25399e88f0b49cb2b7d593d5` |

- `PYTHONHASHSEED=1/2` 两次 verifier：退出 0、逐字节一致；**55 tests**、guard 16/0、`native_calls=0`、真实 v17/v18 global claim 未创建；15 冻结锁+5 工程锁。
- v11 集成 verifier（隔离 `file://`、JCC1b 10 拍）通过：成功 3 段/10 拍/470 字段/45 文件；cold-failure/receipt-loss/moved_residual 正常；native=0。
- page-cache 本地基准：513 文件/1.84 MB fast write 0.083 s + syncfs 1.043 s（相对逐文件 fsync 每段 4–5 分钟）；网络冷读/发布成为主要耗时。

## 3. 当前阻断与下一步

1. **BLOCKED_NOT_ADMITTED**：v18 尚无独立 D 对精确 v18 的准入，也无用户针对 v18 的绑定一次性授权；旧 v12/v16 授权已消耗，v13-v17 未获准入或未运行。
2. 下一步交独立 D 复审精确 v18（重点重跑 v17 远端 payload 替换攻击、确认全量 PUBLISHED 冷读可检测；核验 fast persist/syncfs 断电语义与全部回归/容量边界）。
3. D 通过后用户授权绑定建议参数：run_id `uh2-origin200-20261228-03`、host `d282-run:9935e1ac4ec6c9c7`、新路径 `/root/uh2_origin200_run_20261228_03/...`、global claim `/var/tmp/uh2_origin200_global_one_shot_claim_v17.json`；实际运行未开始。GAP13/U10/共同 Φ OPEN，Stage 9b/10 未通过。
