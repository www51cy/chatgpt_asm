# A · UH2 v17：内存/page-cache 批量落盘与单次冷读发布优化

- 日期：2026-12-28
- 触发：用户反馈 v16 同步逐拍 fsync/重复远端冷读导致约 4.5 天过长，明确要求修改；v16 运行按用户指令中断。
- 继承：v16 独立 D ADMIT（`ac903?` 见下）及 D 报告 `D_UH2_ORIGIN200_V16_FINAL_REVIEW.md`（SHA256 `063a5c03019dbbed052f830eed7cd0ebe8f0d84d9d5c8285910da653d60e5b4c`）、v16 提交 `acaf897858ca97b9e10deaf4b86285fa2992f4bd`。
- 角色：A（工程候选作者）；不是独立 D 准入，也不是用户新授权。
- 裁决：**V17_FAST_BATCH_SYNC_CANDIDATE_FOR_INDEPENDENT_D / BLOCKED_NOT_ADMITTED**。

## 1. 中断 v16 与保留证据

v16 在用户要求修改设计后收到 SIGTERM（exit 143），中断时 11/536 段已 PUBLISHED 并写回执；v16 claims、archive/cold/receipts、tmpfs scratch 与旧 v12 证据全部保留未删除；旧 v16 授权（commit 835fc7ee）与 v16 D admission 已消耗，不可继承或续用于新版本。

## 2. v17 修改（降低本地与远端重复开销）

### 2.1 内存/page-cache 缓冲 + 段末单次同步

- 在运行器局部（`fast_archive_context`）用 create-only `fast_persist_bytes`/`fast_mkdir_path` 替换冻结归档接口的逐文件 `fsync_dir`/持久化调用：先写 `.partial`、link 到最终名、unlink partial，不逐文件 fsync；`storage.archive_writes` 仍做逻辑/分配额度检查与回读核对。
- 每段写完 CLOSE 后对 local archive 执行一次 `syncfs`（`syncfs_path(local)`），然后才调用 Publisher 发布；Publisher 冷恢复同样走 fast persist，并在 STAGED 冷校验后对 cold archive 执行一次 `syncfs`。
- **协议边界**：当前未封段的逐拍 attempt/event/boundary/verified 位于 page cache，不再保证单拍断电持久；断电/进程崩溃最多丢失当前未发布段（≤127 步），按续传规则从最后远端 PUBLISHED 段恢复、未发布残段 quarantine，不冒充已接受前缀。已 PUBLISHED 段在 syncfs+远端发布/冷读后持久。
- 本地基准（v16 真实 segment10 的 513 个文件/1,836,718 B）：fast 写入 0.083 s + 单次 syncfs 1.043 s，合计约 1.13 s；v16 逐文件 fsync 每段约 4–5 分钟。该优化只改变落盘批处理，不改变物理/词带/状态语义。

### 2.2 避免 PUBLISHED 后重复下载整段 payload

- STAGED 仍做完整独立冷 clone、manifest/对象逐字节校验并 restore 到 cold archive。
- PUBLISHED 之后不再重新下载整段 segment payload：在 writer 侧验证 `git rev-parse staged:data/segment_N` 与 `pub:...` 的 Git tree object id 完全相同，STATE 子树 blob id 变化；再用 `fresh_state_only` 独立浅层稀疏 clone 只拉取 STATE 文件，验证 `read_state(final)==pubstate`。因为 PUBLISHED diff 已强制仅 STATE 且 segment tree object id 相同，STAGED 冷读已逐字节验证的 payload 与 PUBLISHED 树相同 Git 对象；避免整段重复下载。
- 仍校验父链、STATE-only diff、回执链、终局远端 tip 与 `verify_terminal`；本地/cold/远端审计不变。

### 2.3 新全局 claim 路径

v17 使用 `/var/tmp/uh2_origin200_global_one_shot_claim_v17.json`（当前不存在），不触碰旧 v12 `_v13` 旧路径/v16 claim；旧证据保留。

## 3. 验证与哈希

| 对象 | SHA256 |
|---|---|
| runner v17 | `8b2fb3ea4014e4d0f63e1c7b53d98d6c31054a9f0fb78851b35090f082d29df3` |
| I08 适配器 | `18a2923747cb1dda1171dc5474e4a7f4a62652ab9cdd11fbfad7ecfd4d3b32ea` |
| verifier v17 | `6fa488fc10db6adc6fa2f816b3825005894a1b7eb5d20d96b871c96cb5f65237` |
| v17 preflight | `2c0835586faea4e673714dadb8a93f52f6a4c02a953570cebc3dee4482965880` |
| v17 集成重跑结果 | `ef77447a9c78e0cc699f71f79e55dcb27a82662564b8c18416cdd5423c2c97a3` |

- `PYTHONHASHSEED=1/2` 两次 verifier：退出 0、逐字节一致；**55 tests**（含续传、历史 payload/tree 绑定、post-quarantine 失败计量、无效 claim/伪造历史、536 终局链、P0 回归、2 线程 gzip 并发）；guard 16/0、native_calls=0、真实 v17 global claim 未创建。
- v11 集成 verifier（隔离 `file://`、JCC1b 10 拍）通过：successful 3 段/10 拍/470 字段/45 文件；cold-failure 4 拍；receipt-loss 终局 FAILED；moved_residual；native=0。
- 旧 v16/v12 证据、claims、tmpfs scratch 保留；v17 新 claim 路径未创建。

## 4. 当前阻断与下一步

1. **BLOCKED_NOT_ADMITTED**。v17 为新的候选，尚无独立 D 对精确 v17 的准入，也无用户针对 v17 新 SHA/新 run_id/新路径的绑定一次性授权；旧 v16 授权不可继承。
2. 需独立 D 复审精确 v17，重点核验：page-cache/段末单次 syncfs 的断电语义（未发布段损失边界）、fast create-only 与预算/回读约束、STATE-only 最终 readback + tree object id 证明、全部 55 项/集成/并发/P0 回归、旧证据保留及容量边界。
3. 独立 D 通过后再需用户对 v17 新 SHA、建议 run_id `uh2-origin200-20261228-03`、新路径 `/root/uh2_origin200_run_20261228_03/...`、新 global claim `_v17.json` 的明确一次性授权。真实 GitHub 68488 全程容量/吞吐仍未证明；GAP13/U10/共同 Φ OPEN，Stage 9b/10 未通过。
