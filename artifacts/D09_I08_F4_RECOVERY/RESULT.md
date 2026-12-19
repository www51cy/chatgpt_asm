# D09 I08 F4 长程恢复能力补测结果（零自然拍、合成限域）

## 一句话结论

按 D 独立审计 `science/D09_I08_ORIGIN144_WHOLE_MACHINE/AUDIT.md` 的 F4 PARTIAL 阻断项，本包在**零自然拍、零原始根推进、零修改主证据**的合成限域内完成了六项补测：崩溃矩阵、4352 上界双路径权威负向矩阵、存储错误注入与显式模型边界、不可信检查点输入契约、端口标记回退语义差与接受决定、以及结果复现与哈希清单。实现方自测全部通过（各 JSON 输出见下），但**证据状态为 UNAUDITED，需 D 复核后才能更新 F4 结论**；不代 D 签 `READY`，不代 A 作裁决，**在 D 复核通过前不进入原始开局自然谱系计算**。

## 范围、绑定与红线

- 补测对象为既有 D04 整机 + 有界驻留有限历史候选（主对象提交 `024353bb667f4e8095b891dfdd3602b0acfd49c2`），不改冻结物理、候选实现、旧记录或主证据目录 `artifacts/D09_I08_ORIGIN144/`。
- 所有运行仅使用合成 fixture（4352 单元规范样本）、合成 origin 创建/冷开（零状态转移）与合成小存储；全部输出含 `naturalUnits: 0`、`scope` 明确限定合成，未运行 204/145、未部署、未推进 origin root。
- 冻结实现按 SHA256 逐字读取并断言：`engineering/d09/authority.py` 仅将确认上界 `1<=i<=1217` 替换为 `1<=i<=MAX_UNIT`（与主对象 `long/ledger.py` 同一替换），`design/d04_stream_archive.py` 不变；`resident_history/machine.js` 自带 217 候选/经典文件哈希校验通过。
- 实现者 ≠ 核验者：本包记录实现方合成结果，结论与接受决定均由 D 复核，A 正式裁决后决定是否进入自然谱系。

## 对应 D F4 六项阻断的逐项证据

### 1. origin 创建/冷开与 archive 发布/确认/回收崩溃矩阵（`crash_matrix.py` → `crash.json`）

- 12 个归档内部崩溃点：`publish_temp_partial`、`publish_before_scan`、`publish_body_link_before/after`、`publish_manifest_link_before/after`、`publish_before_readback`、`publish_after_return_before_ack`、`confirm_cut_before/after`、`reclaim_mid_unlink`、`reclaim_last_unlink_after`。每个场景在 fork 子进程内于命名点或 SQLite 确认点前/后以 SIGKILL 杀死，父进程检查持久目录后应用显式 `.pending-*` 清理规则（临时文件不属于已提交身份；规范段文件只按 manifest/链校验），再经主对象 `long/ledger.py` 的 `Run` 重开并从合成模板 unit 271 续跑一个单元。
- 结果：所有 precommit 场景恢复为 `u=272, a=0, v=544` 且历史恰为 272 行，续跑 unit 273 后与无中断基线在 state、events、manifest、canonical 文件摘要、spool/obs 尾部文件上逐项一致；所有 postcommit 场景恢复为 `a=u=272`（`confirm_cut_after`、`reclaim_mid_unlink` 已删 136 个 spool 文件、`reclaim_last_unlink_after` 已删 272 个）并续跑一致。`.pending-*` 残留种类/大小逐阶段记录：无、仅 body（51495 字节或部分 15662 字节）或 body+manifest（51495/517 字节），清理后 canonical 不改；无丢失/重复单元。
- 合成 origin 零转移场景 6 个：`origin_create_before_root_put`、`origin_create_root_temp_partial`（残留半写 1561 字节 `.tmp-*`）、`origin_create_root_linked_before_db` 均为未提交创建，按契约丢弃半成品重新创建后 `u=a=v=0`、root 逐字节同基线；`origin_after_db_before_recover` 冷开进入已提交空状态；`origin_cold_open_recover_kill` 在 recover 内被杀后数据库字节不变、再冷开成功；`origin_cold_open_twice` 两次冷开各 0 单元。所有场景 `naturalUnits: 0`，origin 根未推进。

### 2. 4352 上界下的双路径权威负向矩阵（`authority_matrix.py` + `service.py` → `authority.json`）

- **Path A：冻结 M5 `serve()` IPC 分发路径**。通过 `service.serve_bound` 原样调用冻结 `serve(conn,home,w,epoch,create)`，仅将其 `Ledger` 工厂绑定到代理：`confirm` 等仍为原冻结实现（上界 1217→4352），`prepare` 替换为合成前缀校验 `fixture_precheck`、`recover` 替换为整机夹具校验 `whole_recover`。透明说明：冻结 M5 自带 `recover()/prepare()` 是硬编码 1217/1215 的密集字路径，并非整机路径，本次不声称它们已按 4352 测试；`legacy_scope_probe()` 记录了源码中 1217/1215 行号与替换范围。
  - 全量 4352 单元、16 个 272 边界段轮转、在 272/3536 以及完成态重开且 state token 不变；最终 `recover` 为 `BUDGET_END (u=a=4352)`；`history` 长度 4352 与规范样本逐行一致；`original(1/272/4352)`、`observation(1)` 通过。
  - 负向全部按预期拒绝并记录理由：`unconfirmed_reclaim`（未确认 archive 先回收）、`archive_order`（manifest first=2）、`overlap`（spool unit 273 改写与归档重叠）、`request_conflict`（同 id 改载荷）、`stale`（旧 token）、`locked`（同载荷重复请求仍幂等返回原结果）、`locked_after_reopen`（重开仍锁且 recover 返回 CONFLICT）。双写者拒绝为 `BlockingIOError`，错误 epoch 拒绝为 `ValueError('epoch')`。
- **Path B：主对象 `long/ledger.py` 的 `Run` + 同一 4352 完整存储副本**。验证 4352 完成态 `a=4352`、重复确认幂等、`request_conflict`/`stale`、末段 4097..4352 的 `overlap` 回收拒绝、隔离 spool 副本的 `source_differs`（保留 272 文件）、一次性发布目录的 `publish_source`、双写者 `BlockingIOError`、错误 epoch `ValueError('epoch')`；小单单元存储验证幂等与 `unconfirmed_archive`/`unconfirmed_reclaim`/`archive_order`、alternate 冲突锁、锁后拒绝、锁态 `recover` 断言拒绝；新鲜 272 边界存储重开及幂等回收通过。

### 3. 存储故障注入与显式模型边界（`storage_matrix.py` → `storage.json`）

- 4 个普通异常注入场景（在模板 unit 271 或归档发布中注入 syscall/路径级错误）：`unit_put_fsync_enospc`（写入 unit 临时文件 fsync → ENOSPC，失败后保持 `u=271,a=0,v=542`、无临时残留，重试收敛到基线 273）、`publish_body_fsync_enospc`（`segments/.pending-body-*` fsync → ENOSPC，失败后 `u=272,a=0,v=544`、无 canonical/残留）、`publish_body_link_erofs`（body 链链接 → EROFS，同样无残留）、`publish_partial_body_write_enospc`（发布 Segment 第 100 行抛 ENOSPC 模拟部分写，publish finally 清理临时文件）。四者均恰注入 1 次，重试后 state/manifest/canonical/spool/obs 与无中断基线一致。
- 7 个静态损坏拒绝场景：归档 body 单字节翻转（`ValueError`）、body 截断（`EOFError`）、manifest 字节损坏（`ValueError`）、manifest 丢失（`FileNotFoundError`）、obs 尾部文件追加字节（`AssertionError`）、obs 尾部文件丢失（`FileNotFoundError`）、spool 尾部文件追加字节（`ValueError`）。每项先拒绝，恢复原始字节后 `recover()` 重新通过且 state/prior/index/history 与基线一致。
- 显式模型边界（写入 `storage.json.model_boundaries`）：真实掉电、设备重排、撕裂扇区与文件系统日志语义（I1）明确**未建模/未复现**；盘满/只读仅以 syscall 路径注入 ENOSPC/EROFS 模拟，未实际填满或重挂载文件系统；静态损坏仅覆盖所列归档/obs/spool 突变；多主机、网络文件系统、协议外并发写者不在范围；长程生产吞吐与部署不认证。`storage_contract` 记录 OSError 传播、普通异常临时文件清理、SIGKILL 仅留 `.pending-*`/`.tmp-*` 非 canonical 残留、规范段仅在 body+manifest 与可信链匹配后接受、以及恢复/重试幂等收敛。

### 4. 不可信检查点输入契约（`checkpoint_contract.js` → `checkpoint.json`）

- 在合法合成夹具状态上生成 2079 字节检查点（64 字节 `engine||tape.sha` 头 + 479 字节状态 + 3×512 历史），合法往返通过。
- 拒绝测试：全部 2079 个截断长度（0..2078）以原可信摘要拒绝 2079/2079；全部 2079 个单字节翻转拒绝 2079/2079；头部单字节改动并重算摘要、跨 tape 头不匹配并重算摘要均被身份断言拒绝（`AssertionError`）；跨 run 摘要混用因摘要不匹配拒绝；重算摘要下的 6 个恶意历史结构突变（保留字节 470/511、stride≥92、状态越界、epoch 不匹配、slot1 保留字节）及 2 个畸形状态载荷（状态区清零、缩短）全部拒绝。
- 明确契约与开放边界：检查点字节不含 run 身份，`restore` 直接绑定 `engine`、`tape.sha` 与摘要，跨 run 重放保护必须由接受方账本/manifest 的可信摘要来源承担；`restore` 仅做长度、摘要、身份与结构校验，不建立任意不可信历史的完整语义合法性证明。测试显示在攻击者重算摘要时，将合法范围内 `history[0][6]` 由 0 改为 1 会被接受（`semanticMutation.accepted=true`），因此**接受前提是 `expected` 摘要必须来自外部已接受的可信记录（ledger checkpoint/anchor/manifest/journal 链），不得由不可信字节或同一不可信通道导出**。

### 5. 端口标记回退语义差与接受决定（`port_semantics.js` → `port.json`）

- 独立复算主对象 `ports.js` 同构网格：6 个 (i,j) 对 × 11 pc × 4 mask × 81 字 = 21384 例，规则选择完全匹配 21384/21384；其中标记触发 2376 例（两标记字均为 0022 且 op∈{1,2,3,5}）由经典 M5 核心执行并逐例匹配经典结果，非触发 19008 例由统一候选执行并逐例匹配候选结果。
- 显式差异测试：2376 个触发例全部与统一候选核心语义不同（`postEqual=0, postDiff=2376`，核心回执 `actions`/`cost` 等亦 2376/2376 不同）；按 op 1/2/3/5 各 594 例，覆盖每个 op 的全部 9 个原始 n/arg（9..17、18..26、27..35、45..53）。既有主结果文档称历史样本从未触发该标记；本网格仅合成计数。这是**行为改变的有限兼容岛**，不是等价性，也不是完整 D04 端口兼容。
- 接受决定已记录为 `acceptanceDecision`（id `F4-PORT-FALLBACK-BOUNDED-ACCEPTANCE`，状态 `RECORDED_BY_IMPLEMENTER_FOR_D_REVIEW`）：保留标记规则不变，接受其为显式有界兼容岛；未来自然运行须统计标记触发次数并单独报告触发相关科学效应；不声称长程多端口生产贡献。最终采纳由 D 复核、A 裁决。

### 6. 只合成、零自然拍、不改主证据

- 全部脚本仅读取主证据/候选/冻结源码并写入自身包内 JSON；未修改 `artifacts/D09_I08_ORIGIN144/`、`science/D09_I08_ORIGIN144/AUDIT.md`、`CURRENT.md`、`HANDOFF.md`，未创建自然拍、未运行 204/145、未部署。
- 所有输出 JSON 均含 `naturalUnits: 0` 与合成限域 `scope`（origin 根未推进）。

## 复现与文件

环境：Node v26.13.0、Python 3.13.5；仓库根 `F4_ROOT`（默认由包路径推导），`design/` 为冻结经典设计目录（哈希由 `resident_history/machine.js` 校验）。

```bash
bash reproduce.sh
```

`reproduce.sh` 将脚本复制到临时目录，运行 `authority_matrix.py`、`crash_matrix.py`、`storage_matrix.py`、`checkpoint_contract.js`、`port_semantics.js`，逐个 `diff` 生成结果与本包已提交 JSON（`authority.json`、`crash.json`、`storage.json`、`checkpoint.json`、`port.json`），并在包目录执行 `sha256sum -c SHA256SUMS`。

文件清单：实现/测试脚本 `service.py`、`authority_matrix.py`、`crash_matrix.py`、`storage_matrix.py`、`checkpoint_contract.js`、`port_semantics.js`、`reproduce.sh`；结果 `authority.json`、`crash.json`、`storage.json`、`checkpoint.json`、`port.json`、`RESULT.md`、`SHA256SUMS`。

## 结论状态与后续门

- 本包完成 D 审计列出的 F4 合成补测项，实现方自测 `EXIT 0` 且输出可复现；证据状态 **UNAUDITED**。
- 仍需 D 独立复核并更新 F4 结论；通过后由 A 作正式裁决，才决定是否进入原始开局自然谱系计算。当前**不**启动自然谱系、**不**自签 `READY`、**不**将本包视为 F4 已 PASS。
- 保留边界：真实掉电/设备故障 I1、真实挂载级 ENOSPC/只读、多主机/网络文件系统、生产吞吐与部署、不可信检查点完整语义合法性、端口回退与统一候选的差异均为显式登记项，不因本补测被隐含宣称。
