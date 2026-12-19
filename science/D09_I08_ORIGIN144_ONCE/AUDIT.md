# D 独立后审｜V2 唯一 204 单元真实工程对照执行（a7b06d64）与经理比较（2a2e62f1）

2026-12-18；D 独立审计；依据 `artifacts/D09_I08_ORIGIN144/HANDOFF.md` 所转后审义务。独立验证器 `science/D09_I08_ORIGIN144_ONCE/audit_verify.py`（SHA256 `bcf073796ed53415614b9c818ce51dcef01128fcdf441993913e58774bb7be3a`）实际执行退出 0，确定性输出存 `science/D09_I08_ORIGIN144_ONCE/audit_verified.json`（SHA256 `4b809db10cab25e242eadb3dd833518fbd27af9b7f07a5ffda620819c1fa16b0`）。本审计仅只读复算与临时副本只读 SQLite；未重跑 204、未执行 145 拍、未创建批准或新参考或新权威事务、未修改冻结源/证据/原现场、未清除任何标记。

## 一句结论

**实际一次 204 单元执行（a7b06d64）与经理比较（2a2e62f1）后审 READY，无阻断差异。**

## 一、提交链与原件覆盖

- `dc0c256d`（前序 D 后审）→ `aa06b534`（A 一次性执行授权与 `execute_once.py`）→ `a7b06d64`（执行归档 `once_aa06b534`）→ `2a2e62f1`（经理比较 `manager_204`）祖先关系成立；三处工作树与对应提交 blob 一致；`verify_once.py` SHA `14f14e96…`、`execute_once.py` SHA `2799c357…`、`regression_v2.py` SHA `cd4cb64c…`、`live_obs_batch.py` SHA `a5d9f501…`、`compare.py` SHA `e47179e2…` 固定绑定。
- `once_aa06b534` 共 79 件；`SHA256SUMS` 78 条且精确覆盖、全通过；`RAW_SHA256SUMS` 16 条且逐件解压原 SHA 全通过；`logs/` 54 件全部入册（含外层 exit/stdout/stderr/host identity 与 12 拍日志）。
- 提交版 `verify_once.py` 实跑两遍均退出 0，输出与归档 `verified.json`（SHA `7ffe975a…`）逐字节一致；提交版 `compare.py` 实跑两遍输出与归档 `result.json`（SHA `5f549b27…`）逐字节一致。
- 日志：外层退出 0、stdout/stderr 空；12 拍独立进程 `exit_code` 全 0、stderr 空；`approval.json` SHA `a3360842…`；`completed.json` 状态 `WAIT_POSTAUDIT`，外部纳秒合计 `1007658916336`（`1007.658916336 s`），末 token 与 DB 一致。

## 二、正向确认与 420 收据

- **权威数据库独立核查**：`ledger.db` 原 SHA `b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69`，临时只读 `pragma integrity_check=ok`；计数 `units 2449 / issued 2448 / obs 2448 / archives 145 / requests 5040 / publication 2 / publication_base 1 / conflicts 0`；`runs=(2448,2448,5040)`。
- **全表结构与修订公式**：units/obs/issued/archives 主键连续且范围精确；`units.rev=2i-1+(i-1)//17`、`obs.rev=2i+(i-1)//17`、`archives.rev=2i+1+(i-1)//17` 对全量 1..2448 与全部 145 档案行验证成立；unit 0 为原 root；145 条 archive 行的 `m` 规范 JSON、`H(m)==h`、first/last/lastDigest/lastState/firstBefore/previous/previousSegment 逐行全链成立。
- **204 新单元与观察的正向确认绑定**：i=2245..2448 每个 unit 字节与 TG 原封存 `plain` 逐字节一致（规范 JSON 加换行），每件 obs 与 TG 原封存 obs 逐字节一致；`H` 与 DB 行相等；unit 链 `index/prev/before/after` 自 2244 原终态连续；`issued[i]=(units[i].h, obs[i].h)` 且 `obs.unit=units[i].h`。204 对全部核验通过。
- **全量 5040 收据独立重放**：逐行规范 JSON、`status=OK`、`request` 回显、请求 id/op、token、binding、行序与别名对全部通过；receipts unit 2448 / obs 2448 / archive 144；同头别名全量 2448、后缀（i>2244）204；终端 `(u,a,o,v)=(2448,2448,2448,5040)`；四个删行负例第 2/4620/4622/5039 行均被拒绝，拒绝位置精确。
- **本次新增恰好 420 收据**：请求行 4621..5040，构成为 `unit 204 + obs 204 + archive 12`，无额外请求。
- **操作流 650 行独立核验**：与 TG 原 `tg-operations.jsonl` 原字节完全一致；逐拍按行消费并独立比对 receipt/result：每单元 `advance(PENDING_CONFIRM)`→`confirmUnit(OBSERVATION_INCOMPLETE)`→`observe(READY，2448 为 BUDGET_END)`，12 个归档切点 `packSegment`→`confirmArchive`→`reclaim`，结果 token/收据/manifest 与 DB 原值逐字段一致；尾部 `finish(BUDGET_END)` 与 `publish(commit=6d474ed2…)`；共 650 行全消费。
- **tick 链与授权**：12 拍 initial/final 与 TG 原链全等、逐拍 17 个 advance worker head 逐件匹配 unit 链（两臂各 204）；TG reference 链与提交前 head 匹配；13 次授权 = 12 次 initialize + 1 次 `dynamic_publication_recovery`（tick144，u=a=2448、sealed/rows_validated/history/archive 均 2448、sealed_files 9、missing 0、spool 0、无 tail）；leases 序列 `[103,122,141,160,179,198,217,236,255,274,293,9]`；`tick_summary.json` 全字段与原始逐拍日志独立重算一致。

## 三、发布回收与原件保全

- **g=8 发布记录与包**：`publication` 行 g=8 记录原字节 SHA 与 `digest` 均为 `6d474ed24b26bab8d9508ed2d236d09b0aa8bfa8f2939d8457b4afab28cbe4fa`；schema `ASM-DYNAMIC-PUBLICATION-v1`、group 8、prior=g7 `0682a458…`、root 原根、confirmed `{u:2448,a:2448,v:5040}`、first 2176、last 2448（digest/manifest/state 与 DB 行一致）、run/index SHA、bytes `28678472`、units/observations 272、segments 16。`group-08.pack` 原 SHA `6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771`，与 TG 原包逐字节一致；包头 `ASMPACK1`、304 行对象（272 obs + 32 segment 对象），逐对象偏移/长度/SHA 与数据区跨距精确闭合。
- **段与清单**：16 段（2245-2261 … 2432-2448）各解压恰 17 条规范 unit 行；每段 manifest 的 first/last/lastDigest/lastState/firstBefore/previous/bytes/sha256/previousSegment 与段原字节、DB 行精确绑定；前 4 段及 68 个旧 obs（2177..2244）与 source 原件逐字节一致，后 12 段及 204 个新 obs 与 TG 原件逐字节一致；段/档案 chain 完整。
- **库存组成与回收**：source 库存 2360 件/11 目录，终工作副本 2299 件/11 目录；移除 76 = 68 obs + 8 段文件，全部 76 件均从第九组包内逐字节读回并核原 digest；新增 15（`RG_ORIGIN.json`、`rg-operations.jsonl`、12 个 `rg-tick-*.json`、第 9 组包）+ 变更 1（`ledger.db`）=16 件 delta 文件，叠加后精确得 2299 件；`work_diff_vs_source.json`、`work_inventory.json.gz`、`terminal_check.json` 与独立扫描一致；`RG_ORIGIN.json` 全字段身份一致。
- **原参考隔离**：source 中既有 4 个参考文件（`reference-129.json`、`reference-130.json`、`reference-131.json`、`tail-reference-132.json`）未变；本次运行未产生新参考文件。

## 四、成本口径与经理比较独立重算

- **配对口径**：同宿主各 12 拍独立进程外时（不含拍间空闲/外层准入）：原 TG 合计 `3394208079789 ns`（`3394.208079789 s`，逐拍 `[188460006106, …, 384403411542]`），V2 合计 `1007658916336 ns`（`1007.658916336 s`）；比值 `0.29687599954055877`，加速 `3.3684097116223146` 倍，整段下降 `70.31240004594412%`，12/12 拍缩短。内时原 `3376.1611255917232 s`（报告舍入 3376.161），V2 `1005.8712656204589 s`。
- **分项成本**：确认 + 观察合计 `633.255191770 s`，占 V2 外时 `62.84420070162347%`；两类 `rchar` 合计 `93452262598`（逻辑读取计数，非磁盘流量）；恢复 `84.977 s`；其余 `265.573 s` 单列（预检/保全/历史对比/启动等）。首拍确认+观察 `46.92 s`，末拍 `58.37 s`；发布前末拍租约 293、发布后 9。两臂时间不重叠、剩余项非负，操作序与每拍 records 精确匹配（tick144 样本序末尾 `publish,finish` 与操作日志末尾追加序 `finish,publish` 分别核对）。
- **内存与 CPU**：峰值 RSS 原 `150364 KiB` → 新 `176924 KiB`（+`17.66%`）；GNU time 合计原 user `2177.26 s`/sys `1225.49 s`，新 user `878.23 s`/sys `135.32 s`。
- **独立重算经理结果**：由 once/TG 原始逐拍日志独立重算 `op_samples`、逐拍 ticks、speedup/下降/12 拍、确认观察占比、rchar、recover/other、final，构成与 `manager_204/result.json` 完全相等（SHA `5f549b275b865fe918bf2d3f2e50208a5fb1af8c58cf13c2d21833cdf6aedd5a`）。经核 `publish` 实际先于 `finish`，发布日志按原实现追加在后，程序对两种序分别验证。
- **口径限制**：此单次配对无法识别批量化的净因果效应；租约序列与耗时增长的关联不能单独认定因果关系；不推断长期吞吐；成本结论仅限本宿主本次配对。

## 五、原现场、一次性预算与停止状态

- **一次性入口静态守卫**：`execute_once.py` 具备 `not lexists(claim) and not lexists(run)` 旧尝试拒绝、持久 claim 写入、精确 `range(133,145)` 12 拍、HEAD/父提交（D）及分支绑定、基线 `3394.208079789` 固定与 `WAIT_POSTAUDIT` 终态；耐久 claim `/root/.asm_i08_v2_once_dc0c256d` 存在且内容精确为 `head=aa06b534…`、`work=/tmp/asm_i08_v2_once_dc0c256d`。一次性预算已耗尽，入口拒绝重启。
- **现场保全**：实时运行目录 50 个共享日志文件与归档 `logs/` 逐字节一致（另有 0 字节 `work.rg.lock`）；实时工作副本文件清单与归档 `work_inventory.json.gz` 完全一致（2299 件/11 目录）；source 工作树 2360 件/11 目录/244373512 B、tree SHA `0f07d42b04dd307f916d0425b9f91fe02c4a63d2a028cd970c8c9c889204008c` 精确等于固定 pin 且与 source 库存一致，source DB 原 SHA 未变。
- **标记与未越界**：现场与工作副本均无 `RG_FAILURE.json`、`RG_IN_PROGRESS.json`、`rg-tick-145.json`；工作副本 tick 集恰为 `rg-tick-133..144.json` 12 件；标记与现场未被本审计清除或改动。

## 六、边界

本后审仅针对已完成的实际一次 204 单元运行及经理比较，不重跑 204、未授权第 145 拍；不签发新批准或新权威事务/新参考。M5 仍为唯一正式权威；9a 有界，9b/10 与 I1/I2 未通过；CI 与部署暂停。后续是否进行其他方向仍候委方/A 授权。

## 复算

在仓库根执行（需本机保留 source 现场 `/tmp/asm_ext_host_tf2_20261217/work132`、实际运行现场 `/tmp/asm_i08_v2_once_dc0c256d` 与耐久 claim `/root/.asm_i08_v2_once_dc0c256d`）：

```sh
python3 -B science/D09_I08_ORIGIN144_ONCE/audit_verify.py /root/chatgpt_asm \
  /tmp/asm_ext_host_tf2_20261217/work132 \
  /tmp/asm_i08_v2_once_dc0c256d \
  /root/.asm_i08_v2_once_dc0c256d > /tmp/d09_i08_once_audit_verified.json
cmp /tmp/d09_i08_once_audit_verified.json science/D09_I08_ORIGIN144_ONCE/audit_verified.json
```
