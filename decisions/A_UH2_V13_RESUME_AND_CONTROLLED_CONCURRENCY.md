# A · UH2 v13：断电续传（最后 PUBLISHED 段边界）与受控并发 I/O 候选

- 日期：2026-12-28
- 继承：用户指令“重新来吧，需要断电续传，多线程或多进程”；v12 中断记录 `A_UH2_RUN_20261228_INTERRUPTED_AND_NEXT_RESUME_DESIGN.md`；v12 D admission/报告与旧证据保留。
- 角色：A（工程候选作者）；不是独立 D 准入，也不是用户新一次性授权。
- 裁决：**V13_RESUME_CONCURRENCY_CANDIDATE_FOR_INDEPENDENT_D / BLOCKED_NOT_ADMITTED**。

## 1. 旧运行与证据保留

v12 运行已按用户指令 SIGTERM 中断（exit 143），保留旧 claims、`/root/uh2_origin200_run_20261228_01/*`、tmpfs scratch 挂载、3/536 已发布回执、本地 segment 4 的 512 步未发布内容及 partial cold；旧 v12 授权/run_id 已消耗不可继承。v13 使用新的全局 claim 路径 `/var/tmp/uh2_origin200_global_one_shot_claim_v13.json`，不覆盖/删除旧 `/var/tmp/uh2_origin200_global_one_shot_claim.json`，旧 gzip/原根/物理/旧证据未改。

## 2. v13 实现

### 2.1 断电续传语义

- 新增 `RESUME_POLICY='LAST_PUBLISHED_SEGMENT_BOUNDARY_V1'`，作为生产字段加入 D admission 与用户授权并要求两边精确一致；新增 CLI `--resume-after-interruption`（仅允许与 `--execute-after-d-admission` 同用）。
- 恢复只从最后一个**连续且可由磁盘回执链证明的远端 PUBLISHED 整段边界** K 开始：
  1. 读取 `<result>.SEGMENT_RECEIPTS/segment_00001..K.json`，要求连续无缺/无额外文件；用 `verify_receipt_files` 核验规范字节、前驱回执哈希链、首段初始 commit、`previous_published_commit` 链、本地 CLOSE 的 head/count、末段 published/head/manifest/staged。
  2. 将 local 与 cold archive 中所有高于 K 的未发布/多余 segment 目录移动到不可变 `<result>.RESUME_QUARANTINE/resume_NNNN/{archive,cold_archive}/`，记录逐项 source/destination；不删除任何旧字节。
  3. 对移动后的 local/cold 前缀分别执行冻结 `archive.audit(local, root, last_count, last_head)`，要求两者相等、tail 为空、端点 checkpoint 一致；从本地最后 boundary 恢复精确 `w` 并核验 checkpoint/cursor/tick。
  4. 核验既有 global/local/remote claim 文件存在、规范且内容与当前 v13 runner/D/user/paths 绑定一致；不重新创建 claim、不修改旧 claim；恢复尝试写入 `<result>.RESUME_NNNN.json` 日志。
  5. 新建唯一 bounded scratch 路径 `<result>.PUBLISH_SCRATCH_RESUME_NNNN` 挂载 tmpfs；扫描既有 local/cold/receipts/claims/quarantine 到 `RunStorage` 并执行总账/回执预留检查。
  6. `Publisher.attach_resume(...)` 从磁盘回执链与独立远端冷 clone 核对上一 PUBLISHED 状态（phase/seq/count/head/manifest/staged/published）与远端 tip，再继续 K+1 段；续传首段使用 `previous_published_commit` 链继续，终局仍强制 `verify_terminal` 覆盖全部预期段/链/远端 tip。
- 未发布段最多 127 步按规则放弃并隔离，不冒充已接受前缀；恢复次数、放弃步数、恢复边界、quarantine、claim 哈希、run_id/授权哈希全部记录，恢复后的结果/回执链需覆盖完整 536 段。

### 2.2 受控并发

- `CONCURRENCY_POLICY='NATIVE_SEQUENTIAL_IO_COMPRESSION_THREADS_2'`；生产运行使用 2 线程 `ThreadPoolExecutor` 并行压缩每步独立的 event/boundary bytes。原生 `step_uh2` 仍严格单线程顺序执行，不并行状态转移、不改变冻结物理/观察器/随机/调度/输入。
- 当前瓶颈仍为 fsync 与 Git 网络；多线程只减少独立压缩延迟，不承诺成倍加速。

## 3. 实测（零原生）

| 对象 | SHA256 |
|---|---|
| runner v13 | `1b9f8bd38cf31c7dcf2b81935fd5fe67a52a2406097519ec9f20b4573ad46479` |
| I08 适配器 | `4f16953e523a6d1b188b3a7b19752642a4655b3801cee0adad52fd8dd49a83b8` |
| verifier v13 | `65374cea9a0475c2acfda08804d370b5b431cf32c93f59a94b9e0847b45b86f9` |
| v13 preflight | `3d8b0336f403320030c6766714a5537e134460a37cca762b079031e474828e3c` |
| v13 集成重跑结果 | `a2d34437694d4ecc3f7f0b78669d1bc5230c1175816f051978abc7a69604a00b` |

- `PYTHONHASHSEED=1/2` 两次 verifier：退出 0、结果逐字节一致；**52 tests**（v12 51 + `resume_from_last_published_boundary`）、guard 16/0、`native_calls=0`、真实 v13 全局 claim 未创建、`native_admitted=false`；15 冻结锁+5 工程锁通过。
- resume fixture 实测：两段 JCC1b 归档前缀，先发布段 1（4 步），人工放入未发布 `segment_00002` partial 目录；resume 后：`resumed_from_segment=1`、隔离 2 个 partial 目录、恢复 world 从第 4 步 checkpoint、重放 5..10、最终 3 段/3 回执/terminal_complete=true、PASS_FIXTURE，native 0。
- v11 集成 verifier 对 v13 runner 重跑通过：成功 3 段/10 拍/470 字段/45 文件，cold-failure 4 拍停在 STAGED，receipt-loss 终局 FAILED `missing_first=[1]`，迁移残件 accounting_uncertain；no native。
- 旧 v12 运行及其 claims/archive/tmpfs scratch 保留未动；v13 `GLOBAL_CLAIM_PATH` 使用新路径。

## 4. 当前阻断与下一步

1. **BLOCKED_NOT_ADMITTED（等待 v13 独立 D 准入与用户新一次性授权）**。v13 为候选，尚无独立 D 对精确 v13 的正式准入，也无用户针对 v13 的绑定授权；旧 v12 授权不可继承。禁止启动原生 68488。
2. 需由独立 D 对精确 v13 提交（resume 语义/隔离/claim/远端 PUBLISHED 前缀核验、恢复日志、tmpfs scratch、线程池边界、容量与无重试/新 global claim）复审；通过后用户需对 v13 精确 SHA、新 run_id（建议 `uh2-origin200-20261228-02`）、宿主 `d282`、新 paths（`/root/uh2_origin200_run_20261228_02/...`）及新 global claim 路径给出明确一次性授权。
3. 容量边界不变：最坏双副本逐拍 12,343,181,312 B > STORAGE_BOUND 9,546,563,584 B，超限只能安全停止；真实 GitHub 68288?（68488）全程容量/吞吐仍未实测。v13 不改变冻结物理/原根/词带/预算上限；GAP13/U10/共同 Φ OPEN，Stage 9b/10 未通过。
