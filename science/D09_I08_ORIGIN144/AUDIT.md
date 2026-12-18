# D 独立后审与准入审计｜M7-T-G 2448 终点工程闭环（27ee7aeb）与 V2 精确入口/真实批量守卫准入（1efd0d2d）

2026-12-18；D 独立审计；依据 `artifacts/D09_I08_ORIGIN144/suffix/live_integration/A_REPACK.md` 所转两项义务。独立验证器 `science/D09_I08_ORIGIN144/audit_verify.py`（SHA256 `a017157ff70d6bd9c83f593dc2a47dfadac2c56f157f2e94006d31dd07fdfd85`）实际执行退出 0，全量输出存 `science/D09_I08_ORIGIN144/audit_verified.json`（SHA256 `6f88c0912ef0dbc07f3696cdea19524dade131f072cfaf4743fbdee63789cba8`）。本审计仅对只读/临时副本复算，零新 advance、零新权威事务、零新参考、零批准创建、未运行 204、未修改任何冻结源/证据/原现场。

## 一句结论

两项义务均 READY，无阻断差异：**（1）对 27ee7aeb 的 2448 终点及动态第九组（g=8）发布的独立后审 READY；（2）对 1efd0d2d 的 V2 入口 `regression_v2.py`、实际批量守卫 `live_obs_batch.py` 与 fbc2bce2 的 V2 零推进资格原件的独立准入 READY。**

## 一、2448 终点及第九组发布后审（27ee7aeb）

- **提交链与工作树**：先序 D READY 534a1cc1、TF2 成功运行 eb8ef9dd、TG 授权 0f7f47cf、2448 终点 27ee7aeb、V2 入口 1efd0d2d、V2 资格 fbc2bce2、A 接受 V2/repack f08729b4、恢复进度 3c051ac9 均为 HEAD 祖先；提交中文件与工作树 blob 逐项一致；固定摘要绑定：`m7tg/PROTOCOL.md` `d5317b1e…`、`m7tg/continue2244.py` `0b934ead…`、`m7tg_2448/logs/approval.json` `dce33c7d…`。
- **原始证据覆盖**：`m7tg_2448/SHA256SUMS` 521/521 精确覆盖且全通过；`RAW_SHA256SUMS` 460 条，SHA `2771cd312279fabb8b6e108567a105aa9dc9ae8d500f59d9211b548e131f754a`；`verify_success.py` 提交版实跑第一遍输出与 `verified.json` 逐字节一致。终态汇总：verified_raw_files 460、work_files 2515、work_dirs 11、new_advances 204、new_reference 204、new_authority_transactions 420、new_archives 12、new_observed_units 204、new_publication_groups 1、trusted_pack_leases_final 9、tg_operations 650 行。
- **直接 SQLite/权威守恒**：`delta/integrated/authority/ledger.db.gz` 解压原 SHA `b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69`；临时只读 `pragma integrity_check=ok`。计数 units 2449、issued 2448、obs 2448、archives 145、requests 5040、publication 2、publication_base 1、conflicts 0；runs `(2448,2448,5040)`；末 unit SHA `9af729c8b918b137bceed1ba5e33d15e2a2f2d953a76bdbacf6a2a29d4f68331`，末 archive SHA `395b8d6c52ff70f8049408c43f177af81bc1ed9e37269f50c97ef5de0e27600d`，末请求 `confirmArchive-2448` 的 token 为 `{u:2448,a:2448,v:5040,unit:9af7…,archive:395b…,locked:false}`。publication g=7 摘要 `0682a458a080de5359913deda494533ba71911621718af4c3c7e212eed191bba` 保持；g=8 记录原字节 SHA 与 `publication.digest` 均为 `6d474ed24b26bab8d9508ed2d236d09b0aa8bfa8f2939d8457b4afab28cbe4fa`，`prior` 等于 g=7 记录原字节，确认数等于终态 `u/a/v`，pack SHA `6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771`，272 units/272 obs/16 segments/28,678,472 字节。
- **独立收据重放与 D05 核对**：按提交的 `recovery_progress/check.py` 源码语义独立重放 5040 行请求：unit/obs/archive 序列、token、binding、头保持、伙伴对均通过；同头别名全量 2448、后缀（i>2244）204，终端 `(u,a,o,v)=(2448,2448,2448,5040)`；四个删行负例（第 2、4620、4622、5039 行）分别触发 `unit/unit/unit/archive` 拒绝。提交 `check.py` 实际执行结论与 `recovery_progress/result.json` 逐字节一致（receipts 5040、aliases all 2448/suffix 204、gap_rejections 4 项、new_units 0、new_authority_transactions 0、total 3394.208079789 s、first6 1384.428035864 s、last6 2009.780043925 s、ratio 2.0397081560412924、strict_increases 11、12 拍纳秒相邻不重叠时钟精确）。提交的 `check_cuts.py` 实跑输出与 `cuts.json` 逐字节一致：cuts 12、prefix_pass 12、old_count_condition_pass 1、receipts 420、units 204、segments 12、negative_cases 9、publication `6d47…`。
- **同头再观察能力原件**：`suffix/live_integration/verify_repack.py` 实跑退出 0，输出与 `repack.json` 逐字节一致：从 M5 原 root、2448 原账本及 group-08 已封存行重新制作 16 段，272 units/272 obs/304 包内对象、28,678,472 字节，pack SHA `6499246e…`、publication `6d474ed2…`、12 个后缀 pack 操作、regenerated_ends 16 项与 rejections 两项精确。负例表明仅翻转末段 gzip 时间戳一位（逻辑解压行与锚点不变）重打包得到 `969b3b61…` 被拒绝；变更承诺送入发布比较被拒绝。
- **accept_terminal 复算**：提交版 `accept_terminal.py` 实跑退出 0；与归档结果逐字段比较仅 `elapsed_s` 不同（归档 21.162386894226074，本次实时耗时）；其余实质字段全等：BUDGET_END、D=U、O(U)、history 2448、requests 5040、micro_actions 204 obs / words 529888 / ports 26187 / links 1200、五类负例拒绝、零 advance worker 调用、副本与原件不变。`elapsed_s` 为运行计时非状态字段，不构成差异。
- **结论**：27ee7aeb 的 2448 工程终点、第九组精确再发布、独立收据/同头对与 D05 审查均成立。**D 后审 READY。**

## 二、V2 入口、真实批量守卫与资格准入（1efd0d2d / fbc2bce2）

- **精确 blob 绑定**：`regression_v2.py` SHA `cd4cb64c7d3b239741d54b19e2a8036f07d6c81d6f359088ae06209768e1d1b1`、`live_obs_batch.py` SHA `a5d9f501235d907e57b6f7186ea11232a4be3f172b3a9514d24cf919ec420c78`、`check_cuts.py` SHA `b89c15ac643ee0118c2eb241833b2561ec135f38cf455a330f1b141fb98ab783`、`cuts.json` SHA `b383826a6ef786cb61c796292e77d46c521f68af03d1a7a6f1149c8e2fd00f24`、`v2_qualify/result.json` SHA `7ec0fc4f43febd5314a974dc780838a6a3bdae3e36b4d1ef1f6d18e3ede5c983`；均为对应提交 blob 且工作树一致。`v2_qualify/SHA256SUMS` 7/7 精确覆盖且全通过。
- **静态守卫（逐项对照 A_REPACK）**：
  - 未来参考隔离：参考包读取方法无 work 参数、仅临时解压只读 DB、无 reference144 生成或调用；新授权门缺批准/旧批准两负例均 `NO_NEW_AUTHORIZATION`。
  - 跨拍前缀：起点与 `tick`/`u` 边界拒绝（`wrong_u_at_134`、`wrong_tick_for_u`、out-of-range tick 均为 start boundary），plain prefix 精确集合及含新 unit 的负例拒绝；最终 12 切点前缀检查全通过。
  - 确认前核对：顺序为 advance < reference.compare（实际 spool 的 unit/writer obs）< confirmUnit；逐对象 packed 路径与 pread 哈希、逐确认收据核对（正例通过；负例实际 `confirmUnit-2245` 操作结果篡改被 `actual authority receipt disagreement` 拒绝）；sealed operation 与 archive raw bytes 比较存在并执行；历史继承行全量核对。
  - 资源：rlimit 512、磁盘 ≥12 GiB、leases ≤312、恰为 17 次 advance 调用计数。
  - 失败保全：`RG_IN_PROGRESS` 在 open 前落标记，异常写 `RG_FAILURE`，前 cut 身份与 pre/post 保持；独立注意：构造函数 `a = cand_cls(...)` 与已接受的 M7-T-G 原型一致位于 `try` 之外（恰 1 处，早于 `start = a.l.state()`），若构造函数自身失败会留下持久 `RG_IN_PROGRESS` 阻止重跑，而 open 后异常仍写 `RG_FAILURE`。此为继承的非阻断边界，未在本次改变。
- **真实批量守卫语义**：独立读取 `live_obs_batch.py` AST/源码确认仅对有效 `Tail._obs_complete` 做精确单次替换，缓冲 ≤17，每批前后各调全局 guard，对每个对象做 packed 路径检查及 pread 原字节哈希，校验冻结方法 `co_code/co_consts/co_names/co_varnames`；builder 不自行安装守卫。
- **资格原件核查**：`v2_qualify` 状态原文 `MINIMAL_REAL_REGRESSION_ENTRY_CONSTRUCTED_ORIGINAL_QUALIFIED_ZERO_ADVANCE_WAIT_D`；零 advance/零 authority_transactions/零 reference_generation；`source_preserved=true`；比较器自测 exact 接受、unit 与 obs 变体分别以 `sealed reference disagreement: unit 2245` / `obs 2245` 拒绝；缺批准与旧 204 批准均 `NO_NEW_AUTHORIZATION`，锁竞争拒绝；候选 recover 前读 2448 次/229,424,058 字节、lease_checks 74936（84 leases），worker 总 134 次且 advance 0，auths 1 且 observation_sealed 2244 / missing 0，源与克隆未变。参考包独立复核：终态 DB SHA `b0570b4d…` 与 2448 终态一致，204 sealed units/obs/issued 绑定，plain→terminal head 链、12 参考 tick 链、terminal token 及 inventory 均精确。
- **独立重跑 qualify 与四棵固定树**：D 在临时目录独立运行提交版 `regression_v2.py qualify`，退出 0，输出 `result.json` 与 `v2_qualify/result.json` 逐字节相同。四棵固定输入树前后全等：deps 5169 文件/63 目录/525,598,155 B/tree `0b35ad0a77696fd15a47906e50836f00ebae2a60e5c85daeb74d4f66e24909fb`；source_2244 2360/11/244,373,512 B/tree `0f07d42b04dd307f916d0425b9f91fe02c4a63d2a028cd970c8c9c889204008c`；evidence 51/8/949,067 B/tree `4b910fbf7ab363f7ffc588563cabf92a4fdced1cce7f1ec8f0db88edb7dcf4be`；reference_package 522/10/9,187,342 B/tree `04683034ed3812501dcddfdc89db9c27e6d98adb7e5d1fea96ad143e2e699a7f`。候选构造自检：继承成员与基类全等、绝对 MRO 精确、globals 仅增 `packed_verify`、有效方法仅替换 `_obs_complete`，错误有效方法以 `unexpected effective observation method co_code` 拒绝。
- **结论**：V2 精确入口、批量守卫与 fbc2bce2 资格原件通过独立准入审查。**D V2 准入 READY。**

## 三、边界

本审计只读与临时副本复算，未执行 204 单元真实运行、未执行正向 advance/publish/confirm、未创建新批准、未新增参考或权威事务、未改冻结物理/观察/权威/归档/原现场、未清理 marker；M5 仍为唯一正式权威。V2 的活运行路径（真实 204 与未来不可变字节批次）为静态审查并在 qualify 中以零推进路径部分侧证，`rg-tick_{tick>133}` 未在 qualify 中实际执行；`cand_cls(...)` 在 try 外为继承的非阻断边界。D READY 仅为 A 后续依原授权决定激活唯一 2245–2448 工程比较的去阻断条件之一；是否激活仍由 A 实核宿主、身份与资源后决定。科学口径不变：9a 有界，9b/10 与 I1/I2 未通过；CI/部署暂停。

## 复算

在仓库根执行（需本机具备 M7-T-G 原工作目录与 M5 原包）：

```sh
python3 -B science/D09_I08_ORIGIN144/audit_verify.py /root/chatgpt_asm \
  /tmp/d09_m7te_audit \
  /tmp/asm_ext_host_tf2_20261217/work132 \
  /tmp/asm_ext_host_tg_20261217/work2448 \
  /root/chatgpt_asm/local-archive/ASM_M5_ORIGIN128_complete_CORE.zip \
  > /tmp/d09_i08_audit_verified.json
cmp /tmp/d09_i08_audit_verified.json science/D09_I08_ORIGIN144/audit_verified.json
```
