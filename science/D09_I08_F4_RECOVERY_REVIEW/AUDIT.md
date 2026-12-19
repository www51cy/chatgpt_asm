# D 独立复核：F4 长程恢复补测包（零自然拍、合成限域）

## 一句话结论

**D 独立复核通过：先前 F4 的六项阻断补测均已闭合，F4 由 PARTIAL 更新为 PASS（限域，合成证据）。** 主对象 `024353bb` 的四项审计在送审限域内均为 PASS，整体审计结论更新为 **PASSED（限域合成）**。所有补测只在合成限域运行，`naturalUnits=0`，未推进原始自然根，未改写主证据。D 不代 A 作正式裁决、不自签 `READY`；是否进入原始开局自然谱系计算，仍由 A 在正式裁决/预注册后决定。

本复核不宣称：真实掉电/设备重排/撕裂扇区/文件系统日志语义（I1）、真实整盘 ENOSPC/只读挂载、多主机或网络文件系统、生产级长程吞吐与部署、不可信检查点完整语义合法性、端口标记回退与统一候选的等价性、以及冻结 M5 密字 `recover()/prepare()` 在 4352 上界下的适配。

## 审计对象与绑定

- 补测包：`artifacts/D09_I08_F4_RECOVERY/`，提交 `e59924061cd53a9b35e4b48be8e57692229b7538`（`test(I08): 增补F4零自然拍合成恢复补测包`）。
- 主对象：远端主线 `024353bb667f4e8095b891dfdd3602b0acfd49c2` 的 D04 整机 + 有界驻留有限历史；先前整机审计 `science/D09_I08_ORIGIN144_WHOLE_MACHINE/AUDIT.md`（提交 `3056c18d`，F1/F2/F3 PASS、F4 PARTIAL）原样保留，本次另立目录 `science/D09_I08_F4_RECOVERY_REVIEW/` 更新 F4 复核结论。
- 提交 `e5992406` 仅新增补测包 14 个文件；`e5992406..HEAD` 包目录无改动；`024353bb..HEAD` 对主证据目录只改了既有允许的 `HANDOFF.md`、`unified/D_SUBMISSION.md`、`unified/D_SUBMISSION_MANIFEST.json`，主证据与实现文件逐字节匹配送审清单 SHA256；先前审计目录、`CURRENT.md`、`HANDOFF.md` 在补测提交中均未改动。
- 冻结实现 SHA256 复核一致：`engineering/d09/authority.py` = `b7a63ddef61466e1ef6979e5598d7509da853783434f72f4fa3509043cba10a0`；`design/d04_stream_archive.py` = `c3b5ebbbf4ae0ac0f5f8c2577a1a66b124d7812815f633d870e7bb1c673f4586`；217 文件候选树与 manifest 哈希与送审清单一致。
- 独立复算的主证据绑定：`long/fixture.json` 3123 字节 SHA256 = `591586ca88f731899a7fed4f35db47bfa38eac364f0d3c4d3917270e38e7ac9b`，与 `authority.json` 的 `fixture_root`、初始 token 一致；`long/verified.jsonl.gz` 解压为 4352 行、SHA256 = `21a66f22eed943ea73c1d949f5df91c783040674117f6973f22c882d1cc479a3`，与 `serve.history_sha` 一致；主证据 `long/result.json` 的 fixture 完成态 `{u:4352,a:4352,v:8720,unit:9bc43238…,archive:6829ad90…,locked:false}` 与补测包 Path B `long.full_state`、`serve.final_recover.token` 一致，origin 状态 `{u:0,a:0,v:0,unit:0574eb1c…}` 与崩溃矩阵六个 origin 场景的恢复态一致。
- 包内 13 个文件 `SHA256SUMS` 全部校验通过；独立只读校验器 `science/D09_I08_F4_RECOVERY_REVIEW/audit_verify.py` 输出 `audit_verified.json` 为 `all_cross_checks_pass: true`。

## 独立复现

- 将补测包只读复制到隔离目录 `/tmp/d09_f4_audit_20261219/pkg`，以 `F4_ROOT=/root/chatgpt_asm` 运行 `bash reproduce.sh`（环境 Node v26.13.0、Python 3.13.5）：退出码 0，耗时约 2m02.7s；脚本在 `mktemp -d` 临时目录重跑 `authority_matrix.py`、`crash_matrix.py`、`storage_matrix.py`、`checkpoint_contract.js`、`port_semantics.js`，5 个结果 JSON 与本包提交 JSON 全部 `diff -q` 相同，13 项 `sha256sum -c SHA256SUMS` 全部 OK。
- 独立校验器只读仓库文件，不导入补测实现、不跑自然拍、不写受审目录；五个输出 JSON 及其嵌套对象中所有 `naturalUnits` 均为 0，`scope` 均声明 “zero natural ticks / synthetic only”。

## 对先前 F4 六项阻断的逐项复核

### 1. origin 创建/冷开与 archive 发布/确认/回收崩溃矩阵 — 关闭

- `crash.json` 覆盖 12 个归档内部 SIGKILL 阶段：`publish_temp_partial`、`publish_before_scan`、`publish_body_link_before/after`、`publish_manifest_link_before/after`、`publish_before_readback`、`publish_after_return_before_ack`、`confirm_cut_before/after`、`reclaim_mid_unlink`、`reclaim_last_unlink_after`。9 个 precommit 阶段重开后均回到 `{u:272,a:0,v:544}`，3 个 postcommit 阶段回到 `{u:272,a:272,v:545}`；续跑 unit 273 后 state/manifest1/canonical/spool/obs 与无中断基线逐项一致，`history_before_resume_units=272`、`resumed_row_matches=true`，无丢失/重复单元。
- `.pending-*` 残留按阶段明确记录并清理：`publish_temp_partial` body 半写 15662 字节；`publish_before_scan`/`body_link_before/after`/`before_readback` body 51495 字节；`manifest_link_before/after` body 51495 + manifest 517 字节；确认/回收阶段无残留。canonical 仅按 manifest/链校验接受，崩溃后已存在的 canonical 文件均与基线摘要一致。
- 6 个合成 origin 场景：3 个未提交创建（`create_before_root_put`、`root_temp_partial` 残留半写 1561 字节、`root_linked_before_db`）按契约丢弃半成品重建后 `db_exists=false`、`root_matches_baseline=true`、`u=a=v=0`；3 个已提交/冷开场景（`after_db_before_recover`、`cold_open_recover_kill`、`cold_open_twice`）冷开/再开 0 单元、root 与基线一致，origin 根未推进。
- 边界说明（不阻断）：SIGKILL 后 `.pending-*`/`.tmp-*` 属非 canonical 临时文件，冻结的 `long/ledger.py` 恢复本身不自动删除它们，而由包内显式清理规则清除并由链/manifest 校验隔离；本次证明的是该显式规则与隔离不变量，不声称生产代码自动清理。

### 2. 4352 上界双路径权威负向矩阵 — 关闭（含透明范围澄清）

- **Path A（冻结 `serve()` IPC 分发路径）**：`service.serve_bound` 原样调用冻结 `serve()`，仅将 `Ledger` 工厂绑定到代理，代理覆盖 `prepare`（合成 fixture 前缀校验 4352）与 `recover`（整机夹具只读校验 `whole_recover`）；`confirm`/`reclaim`/`original`/`observation`/`state`/`history` 等仍为冻结实现且仅做既有 `1<=i<=1217 → 1<=i<=MAX_UNIT` 替换。结果：4352 单元全量推进，16 个 272 边界段，272/3536 重开 token 不变且 `recover=READY`，完成态重开 `BUDGET_END (u=a=4352)`、`history` 长度 4352 与独立解压行一致、`original(1/272/4352)` 与 `observation(1)` 通过。负向 7 项（`unconfirmed_reclaim`、`archive_order`、`overlap`、`request_conflict`、`stale`、`locked`、`locked_after_reopen`）均按预期 `ValueError` 拒绝，双写者 `BlockingIOError`、错误 epoch `ValueError('epoch')`。`serve.final` 的 `locked=true, v=8721` 是末尾 alternate 冲突负向测试后 token，`final_recover.token` 是冲突前清洁完成态 `{u:4352,a:4352,v:8720,locked:false}`，两者不矛盾。
- **Path B（`long/ledger.py` `Run`）**：在 4352 完整存储副本上确认 `a=4352`、重复确认幂等、`request_conflict`/`stale`、末段 overlap 回收拒绝、隔离 spool 副本 `source_differs`（保留 272 文件）、坏源一次性 `publish_source` 拒绝、双写者 `BlockingIOError`、错误 epoch `ValueError('epoch')`；小单单元存储覆盖 `unconfirmed_archive`/`unconfirmed_reclaim`/`archive_order`/alternate 冲突锁/锁后拒绝/锁态 `recover` 断言拒绝；新鲜 272 边界存储推进、重开与幂等回收通过。
- **范围澄清（D 接受）**：冻结 M5 的 `recover()/prepare()` 本身是密字导入路径，硬编码 1217/1215（源文件第 134/200/209/210/226/234/235 行），并非整机恢复实现，本次未改动也未声称其在 4352 下被测试。冻结 `serve()` 接口与 `confirm`/`reclaim` 等权威操作在 4352 下已实测；整机恢复实现在 `long/ledger.py` 的 `Run.recover()`，由 Path B 覆盖。该澄清已在 `RESULT.md`、`service.py` 与 `authority.json.legacy` 中透明登记，满足先前 D 要求“在修补上界下复核服务/恢复路径”的实质意图；冻结 M5 密字路径仍只属旧 1217 导入范围。
- 非阻断观察：`authority.json.legacy.dense_worker` 为 `false`，原因是 `service.legacy_scope_probe()` 的字符串匹配写法与冻结源码实际行文本不一致；同一对象中 `hardcoded_1217_1215_lines` 与 `whole_machine_recovery` 已准确记录事实，`RESULT.md` 亦明示该路径未被声称，不影响任何证据结论。建议后续修正该辅助探针字段以避免误读。

### 3. 存储故障注入与显式模型边界 — 关闭

- 4 个普通异常注入场景各恰触发 1 次并传播 `OSError`：`unit_put_fsync_enospc`（ENOSPC，失败后 `u=271,a=0,v=542`）、`publish_body_fsync_enospc`（ENOSPC，`u=272,a=0,v=544`）、`publish_body_link_erofs`（EROFS，`u=272,a=0,v=544`）、`publish_partial_body_write_enospc`（在 `Segment.add` 第 100 行抛 ENOSPC 模拟部分写，`u=272,a=0,v=544`）；失败后无临时残留、无 canonical 泄漏，重试均收敛到基线 unit 273 状态/manifest/canonical/spool/obs。
- 7 个静态损坏拒绝场景：archive body 单字节翻转（`ValueError`）、body 截断（`EOFError`）、manifest 损坏（`ValueError`）、manifest 丢失（`FileNotFoundError`）、obs 尾文件追加字节（`AssertionError`）、obs 尾文件丢失（`FileNotFoundError`）、spool 尾文件追加字节（`ValueError`）；拒绝后恢复原字节，再 recovery 与基线一致。
- 显式模型边界已写入 `storage.json.model_boundaries`：真实掉电、设备重排、撕裂扇区与文件系统日志语义（I1）不建模/不复现；盘满/只读仅以 syscall/路径注入 ENOSPC/EROFS 模拟，不实际填满或重挂载文件系统；静态损坏仅限所列突变；多主机/网络文件系统/协议外并发写者不在范围；长程生产吞吐与部署不认证。部分写为异常注入模型而非真实撕裂写，与上述边界声明一致。按先前要求（测试或明确边界），本项关闭。

### 4. 不可信检查点输入契约 — 关闭（显式可信摘要前提）

- 合法合成夹具检查点 2079 字节（64 字节 `engine||tape.sha` 头 + 479 字节状态 + 3×512 历史）合法往返通过。
- 拒绝测试：全部 2079 个截断长度（0..2078）2079/2079 被拒；全部 2079 个单字节翻转 2079/2079 被拒；头部单字节改动并重算摘要、跨 tape 头不匹配并重算摘要均以 `AssertionError` 拒绝；跨 run 摘要不匹配被拒；重算摘要下的 6 个恶意历史结构突变与 2 个畸形状态载荷（状态区清零/缩短）全部被拒。
- 契约明确写入“只接受可信摘要检查点”：`restore` 的 `expected` 摘要必须来自外部已接受的可信记录（ledger checkpoint/anchor/manifest/journal 链），不可由不可信字节或同一不可信通道导出；检查点字节不含 run 身份，只直接绑定 `engine`/`tape.sha`/摘要，跨 run 重放保护由接受方账本/manifest 承担。攻击者重算摘要时 `history[0][6]` 由 0 改 1 被接受的对照（`semanticMutation.accepted=true`）如实证明 `restore` 不建立任意不可信历史的完整语义合法性，正是该可信前提的边界。按先前要求（补齐拒绝测试或写入可信摘要前提），本项关闭。

### 5. 端口标记回退差异与接受决定 — 关闭（有界兼容岛）

- 独立复跑同构网格 21384 例（6 个 (i,j) 对 × 11 pc × 4 mask × 81 字）：规则选择逐例匹配 21384/21384；其中 2376 例触发标记（两标记字均为 0022 且 op∈{1,2,3,5}）由经典 M5 核心执行并匹配经典结果，19008 例未触发由统一候选执行并匹配候选结果。
- 显式差异：2376 个触发例全部与统一候选不同（`postEqual=0, postDiff=2376, coreReceiptEqual=0, coreReceiptDiff=2376`），按 op 1/2/3/5 各 594 例覆盖全部 9 个原始 arg；`allCasesCoreDifference` 同时记录未触发例两核心也逐例不同（21384/21384），但选择规则仍准确落在统一候选。既有主证据历史样本未触发该标记；本网格仅合成计数。
- 接受决定 `F4-PORT-FALLBACK-BOUNDED-ACCEPTANCE`（状态 `RECORDED_BY_IMPLEMENTER_FOR_D_REVIEW`）已记录：保留标记规则不变，接受其为显式有界、会改变行为的兼容岛，不声称等价或完整 D04 端口兼容；未来自然运行须统计标记触发次数并单独报告触发相关科学效应；不声称长程多端口生产贡献。D 复核确认该决定已记录且与 2376/2376 差异表一致，本项在 F4 范围内关闭；正式采纳属 A 的裁决。

### 6. 仅合成、零自然拍、不改主证据 — 关闭

- 全部 5 个输出 JSON 及嵌套对象 `naturalUnits=0`、scope 限定合成；所有脚本只读主证据/候选/冻结源码并写自身包内 JSON；`reproduce.sh` 在 `mktemp -d` 副本中运行并 `trap` 清理，不写仓库。
- git 复核：`e5992406` 仅新增 14 个补测包文件，主证据目录自 `024353bb` 未变（仅既有允许送审文档变化），先前审计目录与 `CURRENT.md`/`HANDOFF.md` 未改；本次复核同样未创建自然拍、未运行 204/145、未部署、未改冻结件与主证据。合成 origin 场景只在临时合成目录做零转移创建/冷开，root 与主基线一致，未触碰真实 origin 根。

## 限制与后续门

- 明确保持的外部边界（不因本次 PASS 被隐含宣称）：真实掉电/设备重排/撕裂扇区/文件系统日志语义 I1；真实挂载级 ENOSPC/只读；任意对抗性文件系统镜像；多主机/网络文件系统/协议外并发写者；生产级长程吞吐与部署；不可信检查点在被可信但恶意摘要下的完整语义合法性；端口标记触发样本与统一候选不等价且不贡献长程多端口生产结论；SIGKILL 后 `.pending-*`/`.tmp-*` 依赖显式非 canonical 清理/隔离规则而非恢复流程自动清理；冻结 M5 密字 `recover()/prepare()` 未在 4352 下适配或测试（仍属旧 1217 导入范围）。
- F4 结论由 PARTIAL 更新为 **PASS（限域，合成证据）**；主对象整体审计结论更新为 **PASSED（限域合成）**。该结论只覆盖 `024353bb` 主对象与 `e5992406` 补测包绑定范围。
- D 不代 A 作正式裁决、不自签 `READY`。下一步仍由 A 作是否进入原始开局自然谱系计算的正式裁决与预注册；在 A 裁决前不启动原始自然谱系计算，原始 origin 根维持零推进。

## 复核文件与复现

- 本目录：`AUDIT.md`、`audit_verify.py`（只读独立校验器）、`audit_verified.json`（校验结果，`all_cross_checks_pass: true`）。
- 独立只读校验：`python3 -B science/D09_I08_F4_RECOVERY_REVIEW/audit_verify.py`。
- 补测包复现：在隔离副本中 `F4_ROOT=<repo> bash reproduce.sh`（本复核以 `/tmp/d09_f4_audit_20261219/pkg` 运行，退出 0，5 份 JSON diff 无差异，13 项 SHA256SUMS 全 OK）。
