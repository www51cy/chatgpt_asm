# A · UH2 origin200 原始开局完整 68488 步自然计算实际运行裁决（v20 恢复接续，有限实测）

- 日期：2026-12-30
- 角色：A（科研经理；本文件记录实际运行结果与证据边界，不替代独立 D 审计，也不新增物理/自然演化结论）
- 运行身份：`run_id=uh2-origin200-20261228-03`，宿主 `d282-run:9935e1ac4ec6c9c7`，冻结原根 `e941beb38a11d2e982d01ee6ea7f766b7c52b25b011717a77772fbbd7309c75e`，预算 68,488，segment_size=128（536 段），物理 `bases/U1-R` 未改。
- 最终引擎/准入/授权：v20 runner SHA256 `9ecd04006a49a3672e5fd7746eeed2d6f9d72557e81ad01ad67d157f8abdb35e`，reviewed commit `524c2b5d5c3edc0dbfa6dab4f5d43151d1c1101e`；正式 D admission `38104738...`（文件 SHA256 `2d6d7f372ea1401b3d03b639e2f846858b1491fb9f3d84eeaac5327adabe439b`）；用户授权 `cd5e3a67...`（文件 SHA256 `6172428894bd68c0fdda3b33147b6bd041d9de0149f7ef4708a34f7f0530fd0a`）；独立 D v20 `ADMIT` 报告 `D_UH2_ORIGIN200_V20_FINAL_REVIEW.md` SHA256 `4cbb5124c8a4bbdad1aee1b13fefdde9657ed6b6fcc952928b240ba9192015e2`。

## 1. 最终实际结果（FACT）

- `result_v20.json`（归档副本 `UH2_ORIGIN200_V20_FINAL_RESULT.json`）SHA256 `b0ef89cb0efe6be757e2391a69affec50f35bec53891de9d1d51a48910e91efc`、6600 字节、canonical JSON。
- 运行状态：`state=PASS_UH2_ORIGIN200_LONG_68488`、`executed=true`、`completed=68488`、`attempt_count=68488`、`fields=3218936`（=47×68488 的固定事件 schema 字段计数）。
- 终局锚点：`close_head=17a64934dea4b781f9f7a548002383a2631ce3bef0da8ace622e7eb16843569d`；`end_checkpoint_sha256=e8238c7bac3b8d8025480bf208864596e65d15869fe0e6a3f8ec0148b661c24c`。
- 本地/远端档案独立 `fast_archive_verify` 终局复核：各 `verified=closed=68488`、`fields=3218936`、273,952 个 segment 文件、916,251,383 字节逐文件 `bytes+sha256` 对 CLOSE 一致，local 与 cold 均通过同一 CLOSE 链且最终世界 checkpoint `tick=cursor=68488` 恢复一致；本地/远端审计附件 SHA256 同为 `9c1ed5417cdd388a64c75d12034193a24a2be193184702cf4c606bd7539ecf0a`，`audits_equal=true`。该终局校验为非重放锚定校验（不重跑物理事件语义；中间事件语义由原生执行路径与逐段 `check_unit` 产生并受字节/CLOSE/回执/远端提交哈希锚定）。
- 回执链：`result_v20.json.SEGMENT_RECEIPTS` 共 536 份，`chain_valid=true`、`complete=true`、`missing_count=0`；`chain_head=77453373a6992fb77653212cd9dfc4523dd7da51b8f4742c489a7f6789ba3f93`；末段 536 published commit `430d3dad4ca6251c861843ed886789826e62d8ec`（staged `f746f56426fa6088a1f3733ac507426c62f40d33`、count=68488、head=`17a64934...`、manifest `f0d1d71b6736474a1ba16c3c70c1bc3d5ccf15ee5176744768eaa495eedacf2c`）。
- 远端生产分支 `run/uh2-origin200-uh2-origin200-20261228-03` 实际 tip=`430d3dad4ca6251c861843ed886789826e62d8ec`，与终局 `expected_tip` 一致，`remote_matches_expected=true`、`terminal_complete=true`。
- 恢复事实：本运行先对 v18 失败遗留的 segment_00251 PUBLISHED commit `5b4d0ca8fc3993c4a4426538f2dd4c28cd51400a` 做独立远端父链/STATE/tree/字节校验，写入 recovery receipt `segment_00251.json`（SHA256 `5c2455a448422def4f61fd2f60fee91268700afab32a74c57d844acb5f25b3d8`）与 recovery journal；随后从步 32129 续算至 68488，未重放 1..32128。
- 存储快照：`logical_bytes=1940178679`、`allocated_bytes=3509420032`（均低于 `STORAGE_BOUND=9546563584`），`accounting_uncertain=false`；bounded Git scratch 512 MiB 内使用 49,569,792 字节。终点 `budget_exhausted=true`。

## 2. 运行谱系与证据保留

- v18（runner `e8f3c71d...`）在 32,128 步/250 回执后因最终 fetch exit=128 失败；v18 `result.json` SHA256 `2afe26db...`、三路 claims SHA256 `f1ddc7c7...`、250 份原回执、旧 scratch 均保留不变。
- v19（runner `a9bded81...`）获得独立 D `ADMIT` 与正式准入/用户授权后于 2026-12-29 11:45 UTC 启动，但在写任何 claim/result/receipt 前因全量逐事件重放审计耗时过高被主动停止（exit 143，约 46 分钟；v19 新路径均未创建、scratch 已卸载）；保留了 v19 全部报告/准入/授权/裁决历史。
- v20 增加非重放锚定档案校验（真实前缀单份约 18 秒；D 独立复核约 24.7 秒），经独立 D v20 `ADMIT` 与正式准入/用户授权后，于 2026-12-29 13:32 UTC 启动，2026-12-30 05:13 UTC 完成（约 15 小时 41 分，含恢复校验与 285 段续算/发布）。
- v20 三路新 claim SHA256 `41e33e0a26cb8e203eeed9befdcf559b265fbb2b7b43bc1004161c1466641c4f`；v20 result/audits/journal 归档于 `science/Q-GAP13-5_UH2_CONTINUOUS/UH2_ORIGIN200_V20_*`（哈希清单 `UH2_ORIGIN200_V20_FINAL_EVIDENCE_SHA256SUMS`）。完整逐拍原始账本仍在宿主 `/root/uh2_origin200_run_20261228_03/archive` 与 `cold_archive`，并已发布到远端生产分支上述 tip；未在 git 中重复存储约 1 GB 原始账本。
- 旧 v18/v19 证据、CURRENT/HANDOFF 历史、冻结基座与原根均未改写。

## 3. 科学边界（NEGATIVE/ BOUNDARY）

- 这是**单次固定原始开局、固定 U1-R 物理、完整 68488 拍预算**的真实自然计算运行完成事实；不构成一般定理、不证明跨候选自然演化、不自动升级 9b/10 或 Φ/GAP13 科学阶段，也不以工程恢复/传输优化冒充机器内生组织增量。
- 物理解释、轨迹分析、任何后续科学裁决须基于上述已归档事件账本另做并接受独立审查；本裁决仅结清该次长程计算执行及其证据完整性。
