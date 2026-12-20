# D 独立审计：V2 本地分段接续 与 V3 远端发布持久化恢复（联合送审，仅合成，零自然拍）

## 一句话结论

**D 独立审计结论：PASS（限域：合成夹具，程序/流程层；零自然拍）。** 受审对象为 A 送审提交 `476a7e7ff21cac605e9b30bc1cabcedbd591c840` 绑定的 V2 本地分段接续包 `artifacts/D09_I08_ORIGIN144/continuity/`（证据提交 `e0e8b3ccd9ded8a20e10fbd3f1ce2e6329b8e413`）与 V3 远端发布持久化恢复包 `artifacts/D09_I08_ORIGIN144/remote_recovery/`（272 发布 `890a0bcd2f085f31f4bbf29b590231769e883611`、终点证据 `4fc3d4202ff5582c4dddd609bfab31a18e194370`、收口 `cee6fd1a7d9db8f03c1aa9d24e063e9aeb6a26a7`）。Q1–Q5 均为 **PASS（限域）**；Q6 判定为 **PASS（限域：程序/流程层显式门，非密码学强制）**：外部最新 PAUSED 锚 + 同机受信工作区 + 单执行者纪律（V2）以及可信分支最新提交 + 预期 HEAD + 单执行者纪律（V3），在送审已显式声明的非密码学、非多机、非真实掉电边界内足以支撑相应工程门；程序内未发现绕过授权门执行自然单元的路径，但该门**不是**对拥有 shell 与仓库写权限操作者的密码学强制。未发现阻断反例；登记若干非阻断观察项（见 Q2/Q3/Q6 与“非阻断观察”节）。

**零自然拍：** 本次审计 `naturalUnits = 0`，自然原根 `86926d72c434fb5a4b561583eb585027e05554fc067ef7c5e22a61cfcb5a1d13` 零推进，`execution: NOT_AUTHORIZED` 保持不变；D 未设置 `D09_NATURAL_AUTHORIZATION=AUTHORIZED`，未运行 `natural_runner.py run`，未执行任何自然单元，未重跑 204/145 或生成新自然参考，未签发任何 A 授权文档。审计只写 `science/D09_I08_CONTINUITY/`，未改 `CURRENT.md`/`HANDOFF.md`/V2/V3 包/送审包/冻结包/预注册包/主证据/旧审计记录。D 不代 A 作裁决。

## 审计对象与绑定

- 送审提交：`476a7e7ff21cac605e9b30bc1cabcedbd591c840`（分支 `engineering/e1-e2-u1-matrix-contract`）；`D_SUBMISSION.md` SHA256 `1609da1e2a97793957eb26d50d1707790ff69a79598f268201fb7546ff52cf93`；`submission.json` SHA256 `ad3cc610b1b414615bf47e0d604a631269ee518a5628e7bcedecc1fbb4a743f0`（`format: d09-i08-continuity-recovery-d-audit-submission-v1`，状态 `naturalUnits: 0`、`originRootAdvancement: 0`、`execution: NOT_AUTHORIZED`、`auditStatus: UNAUDITED_PENDING_INDEPENDENT_D_AUDIT`、`v3EngineeringLimitedAcceptance: synthetic fixture only; no natural entry`）。
- 提交边界复核（`git show --name-status`）：送审提交仅新增 2 个送审文件并修改 `CURRENT.md` 与 `artifacts/D09_I08_ORIGIN144/HANDOFF.md`；收口提交 `cee6fd1a…` 仅新增 `remote_recovery/publication.json` 并修改 `CURRENT.md` 与 `HANDOFF.md`。相关提交 `8ee2d73d…`、`27ec29e8…`、`e0e8b3cc…`、`62dc778e…`、`890a0bcd…`、`4fc3d420…`、`cee6fd1a…` 均存在且为 `476a7e7f` 祖先。
- V2 包全部 13 个文件 SHA256 与 `submission.json.auditObject.v2.packageFilesSha256` 一致，`SHA256SUMS`（12 条）逐文件校验通过：`PROTOCOL.md d22090ee…`、`RESULT.md 106ebf9a…`、`SHA256SUMS 4329eed3…`、`window.py 8885ea4c…`、`verify.py 1872b0ff…`、`reconcile.py e294857a…`、`reproduce.sh 002b00e8…`、`seals.json 7ddd22bc…`、`reconciled.json 15b18073…`、`verified.json 1bb98201…`、`budget.py 7fa92087…`、`budget.json 0e39f5ac…`、`local_host.json c3ef913d…`。`codeBindings` 复核：`protocol d22090ee…`、`driver(window.py) 8885ea4c…`、`runner(natural_runner.py) a78315563d93bdd6fd46137eb61915753fa833b0fad68da57eb9cc336b630b90`。
- V3 包 11 个清单文件 SHA256 与 `submission.json.auditObject.v3.packageFilesSha256` 一致：`RESULT.md b6bb34da…`、`verified.json 7a190b52…`、`LATEST.json 06a54c07…`、`publication.json 78e448fd…`、`remote.py d24763b7…`、`pull_git.py 862ffaab…`、`negative.py 2e91a33c…`、`SHA256SUMS-272 0ec6a111…`、`SHA256SUMS-4352 e3f16b2c…`、`run/272.json 82f06daf…`、`run/4352.json 54e7bfda…`。`objects/` 下 49 个文件全部内容寻址（文件名 = SHA256(字节)）。提交 `890a0bcd…` 的 `remote_recovery` 树为 9 个文件；提交 `4fc3d420…` 的树为 59 个文件 = 49 个对象 + 10 个非对象文件；工作树 `LATEST.json` 与 `4fc3d420…:…/LATEST.json` blob 逐字节一致。
- 冻结边界：`b6c1a8655e5db2e71bbb599edabd6fe9d42e2477..HEAD` 对 `D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE`、`D09_I08_ORIGIN144_NATURAL_PREREG`、`long`、`metered`、`unified`、`resident_history`、`design`、`engineering/d09/authority.py` 无改动；`e0e8b3cc..HEAD` 对 V2 包无改动；`cee6fd1a..HEAD` 对 V3 包无改动。冻结 `long/verified.jsonl.gz` SHA256 `a234a40d0879518607e5660102b08c433e78763daf08294b9ead570186639406`。

## 独立复算与证据

D 独立编写只读审计校验器 `science/D09_I08_CONTINUITY/audit_verify.py`（SHA256 `6714fef2704fdb31248aa9324f490ff9db49c7578a1dcee546c5e03433623aaf`），在移除令牌环境下运行，输出 `science/D09_I08_CONTINUITY/audit_verified.json`（SHA256 `88684d9894788fc64da5dd6b500d9a724a6694a8d144127943a2ec7d546e7532`）：**122/122 项检查通过，`all_checks_pass: true`**；所有合成操作仅使用 `/tmp` 下的新建临时目录，不写仓库受审路径；审计前后 `git status --porcelain -- artifacts design engineering CURRENT.md` 为空，`i08-local-authority-v2` 不存在。

### V3 独立恢复与负控复算

- D 不用工作树现成恢复目录，直接以 `git cat-file blob` 从固定提交 `890a0bcd…` 取 `run/272.json` 与清单引用的精确对象集合到 `/tmp` 新目录：清单 SHA256 `82f06daf…`，计数 8 个逻辑文件 / 8 个分片引用 / 6 个唯一对象 / 8 个目录，`previous: NEW`。执行 `remote.py restore` 得退出码 0，恢复证明与 `verified.json.restored` 完全相等，锚 `a53a0685…`、`rawSHA 6af4d20744ae8cba6ee3467ccc1dd594d6b63478d5e1b5f7f96c1e291d67f392`、`units 272`；恢复目录 `sha256sum -c SHA256SUMS-272` 8/8 OK。`negative.py` 对该下载目录实际执行，输出与 `verified.json.negative` 完全一致：`[wrong_manifest_digest, stale_publication, missing_object, corrupt_object, extra_object, path_escape, wrong_anchor, wrong_raw_digest, duplicate_path, stopped_error]`，`passed: 10`、`naturalUnits: 0`，每个变体期望拒绝且未创建目标目录。另将旧 272 下载目录对照当前最新 4352 清单摘要恢复，命令非零退出且目标目录未创建（旧发布被实际最新拒绝）。旧 272 始终显式固定在历史提交 `890a0bcd…`，不声称其为当前最新。
- 以同一方式从 `4fc3d420…` 取 `run/4352.json` 与 48 个唯一对象到新目录：清单 SHA256 `54e7bfda…`，计数 39 个逻辑文件 / 50 个分片引用 / 48 个唯一对象 / 8 个目录；272 与 4352 对象引用并集恰为仓库 `objects/` 的 49 个对象，交集 5。`remote.py restore … terminal` 退出码 0，恢复证明与 `verified.json.terminal` 一致，锚 `ecaea99a…`、`rawSHA 21a66f22eed943ea73c1d949f5df91c783040674117f6973f22c882d1cc479a3`、`units 4352`；恢复目录 39/39 `SHA256SUMS-4352` OK；两份清单的 `proof` 字段与对应恢复结果相等。恢复目录 `seals/` 仅含 `000000000272.json`（PAUSED）与 `000000004352.json`（FIXTURE_END），后者 `prev` 为前者字节 SHA、`first 273`、终点令牌 `u=a=4352, v=8720, unit 9bc43238…, archive 6829ad90…, locked false`、`image e6b88b1b…`，与冻结 `long/result.json.fixture` 一致。
- 夹具身份独立核对：恢复封存与 `verified.json` 中 `run=I08-fixture-v1`、`tape=e5d5a5a0d538c5ffdcf668f99cf9e2dc8dcc1528df110f5814abd7c7f25ff4fa`、根 `e823e277bcec547d8e177e049deecdf7c890c60d5af18478f136ae43a3f7f2ae`、`mode=fixture`、`auth` 全零；`engine 10c50360…`/`journal 2cf7519b…` 与自然身份相同但 run/tape/root 完全分离。自然原根 `86926d72…` 与自然词带 `85d4f67d…` 未使用；`i08-local-authority-v2` 不存在。
- `LATEST.json` 绑定：当前 `{unit: 4352, manifestSHA: 54e7bfda…, anchor: ecaea99a…, previous: 82f06daf…}`；`LATEST.manifestSHA == SHA256(4352 清单)`、`latest.anchor == 恢复锚`、`latest.previous == SHA256(272 清单)`；4352 清单 `previous == SHA256(272 清单)`、272 清单 `previous == NEW`；`publication.json` 的 `input=890a0bcd…`、`terminal=4fc3d420…`、`firstReadback=9`、`terminalReadback=56`、`oldPublicationRejectedAgainstActualLatest=true`、`rawSHA=21a66f22…`、`naturalUnits=0`。未发布尾 `verified.json.unpublishedTail` 独立核对：`prev=a53a0685…`、`first=273`、`status=PAUSED`、令牌 `u=300,a=272,v=601`、锚 `237b7c76…` 不等于任何发布锚/最新锚，观察 300 单元、28 个事前登记的未发布重算单元（实际夹具执行 272+28+4080=4,380 次有计数一致性支撑，但逐次进程执行史本身只能由封存记录与 A 报告支撑，D 未重放其完整执行史）。

### V2 独立原件复算、预算与授权门

- 只读运行 `python3 -B artifacts/D09_I08_ORIGIN144/continuity/reconcile.py`（不导入机器）：输出与包内 `reconciled.json`（`15b18073…`）逐字节相同；五个封存点链从全零 `prev` 起连续、`first` 连续、`mode=fixture`、`auth` 全零、`code` 与当前包一致、`requested` 只在 48 与 3585 为真，逐点不变量 `a`/`v` 与 4352 终点 `a=v` 规则全部成立，每点锚等于其规范 JSON 字节 SHA；两次交付 `grantSeals` 为 `[48,1,91,4d6d2042…]`、`[3585,2,53,6f386fd1…]`，第二次后像等于 `metered/consumption.json.start`，`bytesChain 21a66f22…`、`units 4352`。
- 预算逐项重算与 `budget.json` 完全一致：`total=68488*17+1=1,164,297`、`step=4096*17=69,632`，17 个 `windowEnds` 及末窗普通单元 50,184 + EOF 1 一致；`direct{coreHours 6.365168418351716, totalHours 8.306654843047896, peakMinutes 35.348}`；`segmentedSample{coreHours 4.359447757295497, totalHours 6.300934181991677, peakMinutes 28.15074666666667}`（五段计时和 58.6623 秒）；`coldAndBackupHours 1.9414864246961805 = copyColdSeconds*(sum(ends)+sum(ends[:-1]))/4352/3600`；`estimatedBytes 5,840,519,040 = int(3*finalSampleBytes*(total/4352)+3*peakSampleBytes)` 与 `local_host.doublePlusRebuild` 一致；`availableBytes 19,171,614,720`、`availableRAM 9,754,656,768`、`observedRAM 125,530,112`、`fixtureSeconds 85.652`、`copyColdSeconds 1.513`；`continuousWindowVerified: false`、`execution: NOT_AUTHORIZED`。`twoCopiesBytes 14,528,512` 为 `host.py` 对整目录 `st_blocks*512` 实测值，较 `2*finalSampleBytes 14,483,456` 多 45,056 字节块开销，量级一致。
- 宿主差异与预算边界：`local_host.json` 实测来自较快的第一宿主（node `v24.24.0`、Python `3.12.16`，且其 `head` 为旧脚本固定值，见 V2 RESULT 说明）；本次 D 审计宿主为另一环境（Python `3.13.5`、node `v26.13.0`、`/dev/loop0` 约 866 GB 可用、约 22.7 GB 可用内存），实际复跑速度远慢于 `local_host` 口径，`reproduce.sh` 有意只比对原始前缀/封存/拒绝而不比对允许环境漂移的时间字段。D 判断 6.30–8.31 小时 + 约 1.94 小时是合理的**朴素线性非上界估计**：未计 SQLite 增长导致复制/恢复非线性、每窗封存 `inventory(store)` 全前缀逐文件散列、重开 `latest()` 与 `Run.recover` 复查开销、等待/交接/重试、以及 V3 远端上传回读与对象/数据量在自然规模下的成本；`continuousWindowVerified: false` 且送审明确不作完成时长或当前工作区可执行窗口保证。19.17 GB 对 5.84 GB 估值约 3.28 倍余量仅是估算对照，不证明自然规模安全，且滚动“原件+单一最新独立副本、不永久堆叠、历史原件不移除”纪律目前为流程约束而非程序强制。
- 授权门探针（仓库中移除令牌后执行，探针文件只在 `/tmp`）：`window.py origin <missing> NEW` 与 `window.py origin <malformed {}> NEW` 均非零退出、stdout 空、stderr 为 `RuntimeError`（`authorization file missing` / `authorization format`），且执行前后 `i08-local-authority-v2` 均不存在。静态核对：拒绝外部令牌在模块导入阶段（`if not __debug__ or 'D09_NATURAL_AUTHORIZATION' in os.environ`）；自然分支固定 `d==ROOT/'i08-local-authority-v2'` 且 `end is None and signal_at is None`，`n.validate_authorization(authfile)` 与 `continuityV2` 字段（identity/location/windowTicks=4096/review=PASS/`reviewSha256` 64 位、`sha(ROOT/'science/D09_I08_CONTINUITY/AUDIT.md')==reviewSha256`）检查位于创建数据目录之前；令牌仅在验证后于自然分支进程内设置并在 `finally` 清除；`remote.py` 导入即断言环境无令牌且无 origin 模式。

### 实际运行 `bash reproduce.sh`（隔离临时目录，零自然）

- D 在移除令牌环境、`reproduce.sh` 自建临时目录（位于仓库根 `tmpz_e0a2f4`，运行中由脚本 trap 清理）直接执行 `bash artifacts/D09_I08_ORIGIN144/continuity/reproduce.sh`，于 2026-12-20 01:30–03:27 UTC 正常结束，日志输出 `Reproduced fixture prefixes, authority heads, observations and checkpoints.`；脚本中 `reconcile.py` 输出与 `reconciled.json` 的 diff 为空，`verify.py` 退出码 0 并产出临时 `verified.json` 与 `seals.json`，其 `verifiedUnits`、`rawSHA`、`rejections`、`code`、`naturalUnits` 以及五个封存点的 `prefix` 与 `seal.{state,status,ports,first,requested,mode,auth,code}` 与包内原件全等（时间字段按脚本设计不比较）；脚本结束后临时目录已删除，受审路径无改动。五段进程边界（含两处确认后 SIGTERM 与预定段末）、目录复制冷开、4352 原始行与连续原件逐字节比对、8 项拒绝均由该次实际运行通过断言复现。
- 该次实际运行耗时约 1 小时 57 分，显著慢于 `local_host.json` 的快速第一宿主样本（后者 4352 单元 85.652 秒），验证了 `RESULT.md` 关于宿主差异与时间不可比的声明；此耗时仅作本次审计环境观察，不作为自然规模预算、当前工作区可执行窗口或完成时长证明。D 运行期间未设置令牌、未执行任何自然单元。

### 静态语义核对

- `window.py`（131 行）已逐段读取并与 `PROTOCOL.md` 对照：`checkpoint` 断言 `not locked`、`missing is None`、`u==s['u']`、`a` 非终点为 `(u//272)*272`/终点为 `u`、`v==2u+ceil(a/272)`、无残留下一单元/临时/待提交文件、`obs` 计数 `u` 与 `units` 计数 `u+1`、2079 字节后像与摘要；`latest` 校验规范 JSON、`prev` 链、`mode/auth`、`code==identity()`、`status=='PAUSED'`、`first==last+1`、文件名与 `u` 对齐、`inventory(store)==tip['files']`、无 `STOPPED_ERROR`、外部锚等于链尾；`run` 在审批后才创建目录，`flock(LOCK_EX|LOCK_NB)` 防并发，`fresh` 仅 `NEW` 且 `d.mkdir()` 要求不存在；SIGTERM/SIGINT 处理器只登记请求，在 `r.advance()` 与自然 `validate_unit_output`/端口计数/终止分类之后、当前单元确认后跳出并封存 `PAUSED`（`requested=bool(stop)`）；异常分支 `n._abort_run(r)` 后写 `STOPPED_ERROR`；自然每窗终点 `min((r.index//69632+1)*69632, n.PHYSICAL_UNITS)`；终止仅由 `n.classify_terminal` 判定，`COMPLETED_EOF` 要求 `i==n.EOF_INDEX and tick_cursor==68488`；夹具终点 `i==r.limit` 为 `FIXTURE_END`；封存文件独占创建并 fsync 文件与目录；端口逐单元 `tally_port_markers` 记入 `port_markers.jsonl` 与封存 `ports`。`reproduce.sh` 先检查无令牌，`reconcile.py` 输出与 `reconciled.json` diff，`verify.py` 五项进程（1–48 含 SIGTERM、49–272、273–1904、1905–3585 含 SIGTERM、3586–4352）与复制冷开、8 项拒绝，源字段比对前置摘要/封存等非时间字段。**注意**：`window.py` 第 67 行将自然授权文档的 `continuityV2.reviewSha256` 绑定到本文件 `science/D09_I08_CONTINUITY/AUDIT.md` 的字节 SHA；A 未来签发 V2 自然授权时必须绑定**本文件最终提交版本的 SHA256**，若该文件再被修改则授权校验失败（这是协议要求，不是缺陷）。
- `remote.py`（98 行）已逐段读取：导入断言无令牌；`safe()` 仅允许顶层 `store`/`seals`/`lock` 下无空/`.`/`..`/绝对路径；`check()` 只接受夹具身份 `I08-fixture-v1`、`mode`/全零 `auth`、非终点 `u∈{272,4352}` 与 `(u,a,v)` 不变量、终点链 `prev`/`first=273`/代码身份/库存/无 `STOPPED_ERROR`，逐行比对原始 4352 行与 `long/verified.jsonl.gz`、终点 EOF 与摘要 `21a66f22…`、无残留 `units`/`obs`、SQLite 只读 `integrity_check` 与 `runs/obs/units` 行数、终点令牌与 `long/result.json.fixture` 一致；`pack()` 对非 `.gz` 用 `mtime=0` gzip、已有 `.gz` 保持原字节、`≤120000B` 分片按内容 SHA256 去重；`restore()` 校验清单字节 SHA 等于 `expected` 与 `latest`、规范 JSON、schema、units、`previous` 的 NEW/非 NEW 语义、目标目录不存在、路径唯一与安全、对象集合与 `src/objects` 精确相等、逐对象/逐原文件大小与 SHA、恢复后 `check()` 等于清单 `proof`，异常清理目标目录。`pull_git.py` 从 origin 分支 fetch、固定 `FETCH_HEAD` 提交、要求 `LATEST.unit` 与请求相符、清单摘要与锚匹配 `LATEST`、只取清单引用对象并校验每对象 SHA、下载后再次 fetch 并断言分支提交未变。`remote.py` 本身不含推送/HEAD 写入检查，实际远端写入与防强推由 A 的发布流程/纪律承担；`restore()` 也未将 `manifest.previous` 与前一发布清单实际摘要比对（最新性由调用者传入的可信 `latest` 摘要与 `LATEST` 层承担）。这些属于已声明边界内的非阻断观察。

## 逐项审计结论（Q1–Q6）

### Q1 V2 协议差异与分段正确性 — PASS（限域）

- 静态语义与 `PROTOCOL.md`/`RESULT.md` 一致：V2 仅在“成功提交且双确认齐备的单元后暂停/重开”上增加运行差异；单一原根、固定三槽物理、词带、TTL、engine、journal、观察、双确认、272 单元段、完整前缀重验、端口计数与逐代分账均沿用冻结运行器/协议；窗口划分不改动力学，下一单元只能 `u+1`，重开先校验原根/版本/授权/SQLite/全部文件摘要/封存链，并由冻结 `Run.recover` 复查段/尾/观察/费用原件/最新状态同时匹配 `u,a,v`、单元摘要、归档摘要、2079 字节状态、游标与端口；`checkpoint` 对不变量与计数逐项断言。复算的 `reconcile.py`、`verified.json` 八项拒绝、五封存点链、两次交付起点与 4352 终点令牌支持所述语义。
- 17 窗计划与预算、固定数据目录 `i08-local-authority-v2`、外部 SIGINT/SIGTERM 安全单元后提前暂停语义、硬中断/异常写 `STOPPED_ERROR` 不自动续算、旧/错锚与终点重开拒绝、无令牌导入拒绝均已核对。缺授权/格式不符拒绝且不建目录由 D 独立探针确认（见上）。
- 边界：每窗备份、外部最新 PAUSED 锚登记、禁止旧锚重开/跳前缀/重用授权/手设令牌中的“旧锚/外部最新性/备份完整性”只能由流程与执行者纪律强制，程序只能强制固定路径、按给定锚校验内部链、库存一致、异常标记与 `flock` 单写者；无有效锚的硬中断若留下未确认写会因库存/链检查失败而拒绝。PASS 限于此声明边界。

### Q2 V2 实证与预算 — PASS（限域）

- 五段进程边界、两次确认后 SIGTERM、复制冷开、4352 原始行与连续原件 `21a66f22…` 逐字节一致、五个封存点与链、`reconciled.json`、8 项拒绝均由 `reproduce.sh` 在隔离临时目录实际复跑验证（见上节实际结果）；D 另独立完成 `reconcile.py` 只读复算与预算精确重算。
- 6.30–8.31 小时（另加约 1.94 小时备份/重验口径）的线性外推数值本身正确，但仅是**非上界**估计，明确漏计/低估数据库增长下的复制与恢复、逐窗全前缀 `inventory` 散列与封存、`latest()`/`Run.recover` 复查、等待/交接/重试以及 V3 自然规模远端开销；`continuousWindowVerified: false`，未声称取得实际作业窗口或完成时长保证。19.17 GB 对 5.84 GB 估值约 3.28 倍余量只是对照，不认证自然规模安全；原件 + 单一最新独立副本的滚动替代、历史原件不移除为流程纪律。PASS 限于“口径一致、数值正确、边界显式、非上界声明完整”；是否足以支撑实际准入由 A 按送审 afterDPass 另行验证当前工作区窗口与滚动备份后裁决。
- 非阻断观察：V2 `RESULT.md` 称“自然命令在缺授权和格式不符两项测试中均未创建执行目录”，但 `verify.py`/`reproduce.sh` 并未内嵌这两项测试；D 已用独立探针复现该行为。建议 A 后续零自然补测把这两项纳入包内脚本（本次不阻断，因行为与证据已由 D 独立确认）。

### Q3 V3 发布语义、对象重建与负控 — PASS（限域）

- D 按固定提交独立下载清单与精确对象集合重建 272 与 4352 两个运行目录，恢复证明与 `verified.json` 一致、原始字节分别 `6af4d207…` 与 `21a66f22…`、清单计数 8/8/6 与 39/50/48、仓库 49 对象=两份清单引用并集且交集 5、恢复后 `SHA256SUMS-272`/`-4352` 全过、恢复目录封存只含已发布 272 与 4352 且链/终点后像/令牌正确。
- 10 项负控由 D 实际执行 `negative.py` 复现（见上）；旧 272 对照最新 4352 被拒绝；`LATEST`/`publication.json`/提交树绑定一致；未发布尾 `(300,272,601)` 锚与发布锚分离；夹具身份与自然身份完全分离，自然原根零推进。
- 边界与非阻断观察：(1) `terminalReadback=56` 是 A 流程观察值，无法由提交树文件数（59=49+10）或改动数（51）推导；D 已独立逐字节哈希核对树内全部 59 个文件/49 个对象，并确认 `firstReadback=9` 与 `890a0bcd…` 树文件数一致，故不阻断。(2) 实际 GitHub API 写入/回读/删除时序无法从 Git 树单独证明，D 验证的是产物绑定与 `pull_git.py` 语义；`remote.py restore` 未校验 `manifest.previous` 对前一实际清单摘要的引用，且无强制 HEAD/防强推代码（依赖发布流程与可信分支）。(3) `verified.json` 中 `format/sourceFileSHA` 为送审附件 `1(1).pdf`（实为 XPS OPC/ZIP，SHA `50dbd601…`）的说明记录，与机器证据无关，`RESULT.md` 已声明未作为机器输入。以上均为送审已声明的流程/边界层性质，不构成阻断。

### Q4 V2/V3 联合差异与边界 — PASS

- 两者共享确定性、完整前缀、状态/双确认、窗口、端口与冻结物理/运行器不变量；V3 相对 V2 只新增“远端 Git 逻辑发布 + 按内容寻址对象重建/恢复”边界；冻结物理、运行器、预注册包与旧证据经 `git diff` 与 SHA 核对未变。
- “已发布前缀不得重算、仅事前登记未发布尾可重算、回退/选择性重发/跳前缀禁止”在 V2/V3 间一致：实际尾 273..300 为 28 个未发布重算单元，`(300,272,601)` 封存与 `LATEST`/最新拒绝旧 272 的检查支持前缀不被重算的语义；实际执行 4,380 次计数（4352+28）与封存记录一致。严格预算口径（只允许事前登记未发布尾重算）送审明确且 D 未发现相反证据。
- V3 无自然入口：`remote.py` 无 origin 分支并在导入断言无令牌；V2 自然授权不沿用（V2 `window.py` 授权文档校验 `continuityV2` 且绑定本审计文件 SHA；V3 自身不读任何自然授权）；旧 D 运行器审计限域结论不自动覆盖 V2/V3。RESULT 声明的未验证边界（真实掉电/设备/日志语义、多机并发/恶意主机、可信最新性依赖可信分支与单执行者纪律而非防恶意改写证明、自然规模远端数据量/对象数/发布频率/上传回读时间/恢复成本、V3 自然级预算缺失、6.3–8.3 h 仅 V2 旧估计且无完成时长保证）逐项保留并与 D 所见一致。

### Q5 授权门、端口计数与科学边界 — PASS

- `window.py` 在缺授权与格式不符时拒绝且不创建 `i08-local-authority-v2`（D 独立探针）；自然分支固定路径、禁止外部 `end/signal_at`、校验 `identity/location/windowTicks/review/reviewSha256` 并绑定本 `AUDIT.md` SHA；令牌仅验证后在进程内设置并于 `finally` 清除；`remote.py` 导入拒绝环境令牌。自然夹具与自然根不混用；本次 `naturalUnits 0`、原根零推进、无令牌、无自然运行，D 未启动 204/145 或新自然参考，冻结物理/原根/词带/自然协议/冻结运行器与既有证据经提交与 SHA 对照未改。
- 端口标记 `tally_port_markers`/`port_markers.jsonl`/封存 `ports` 与 `F4-PORT-FALLBACK-BOUNDED-ACCEPTANCE` 触发计数分账保留在实现与边界声明中；逐代分账（材料填格、同值历史贡献、交付与后继实际消费分开）保持冻结语义未改；EOF 规则由冻结 `classify_terminal` 与 `i==EOF_INDEX/tick_cursor==68488` 断言保留。科学边界不变：M5 唯一正式权威、9a 仅限有界合成证据、9b/10 未通过。

### Q6 程序强制与流程约束边界判定 — PASS（限域：程序/流程层显式门，非密码学强制）

- D 独立判定：**V2 工程门在显式边界内满足**——程序强制令牌导入拒绝、固定自然数据目录、授权文档字段校验（含 `continuityV2` 与本审计 SHA）、外部最新 PAUSED 锚的内部封存链/库存/代码身份/异常标记校验、`flock` 单写者、新建目录独占、`Run.recover` 状态一致检查；但“所给锚确实是全局最新外部锚”“备份副本与发布登记确实完成且最新”不是程序可证的——拥有 shell 与写权限的操作者可刻意选一个内部自洽的旧封存目录并传入对应旧锚重开，程序会按内部链接受（协议禁止，依赖执行纪律与外部登记）。此外真实整组进程被杀、掉电、FS 语义、多机并发与恶意主机均不在保证范围。鉴于送审与 `PROTOCOL.md` 明确声明该门以“固定执行代码 + 可信最新外部锚 + 同机受信工作区 + 单执行者纪律”为条件，且前序同类审计（自然运行器）已在相同显式边界下接受程序/流程层门，D 判定 V2 在此限域下足够；执行者仍须每窗在仓库外登记并读回最新封存摘要与副本校验。
- **V3 工程门在显式边界内满足**——可信分支 + 预期 HEAD + 单执行者纪律 + Git 提交不可变/远端分支引用语义，加上 `pull_git.py` 固定 `FETCH_HEAD`、再次 fetch 校验提交未变与恢复清单/对象逐字节校验，足以支撑合成夹具的工程级持久化/恢复门；但 `remote.py` 自身不含防强推/HEAD 写入检查，最新性依赖可信分支与执行者纪律，非防恶意改写证明；真实掉电、多机并发/恶意主机、自然规模远端体积/频率/上传回读/恢复成本未验证。
- 若需更强证据，建议 A 在另授权前做**零自然、隔离合成有界补测**（非本次 PASS 前置阻断）：(a) 4096 拍单窗规模夹具运行以实测数据库增长下复制/封存/前缀重验与线性外推偏差；(b) 将缺/错授权探针与 `manifest.previous` 链检查纳入包内脚本；(c) 真实主机文件系统掉电模拟（可选，仍不替代真实硬件语义）。哪些结论只能真实验证：真实宿主与自然规模下的连续窗口时长/存储/上传回读成本、真实掉电与设备语义、多机/恶意主机安全、V2 自然入口授权后的实际自然运行与 EOF。上述均属 A 后续裁决范围。

## 非阻断观察汇总

1. V2 `RESULT.md` 的缺/错授权测试未内嵌于 `verify.py`/`reproduce.sh`；D 独立探针确认行为（拒绝且不建目录）。
2. V3 `publication.json.terminalReadback=56` 为流程观察值，不可由树/提交计数推导；树内全部文件/对象已独立哈希核对，`firstReadback=9` 与树文件数一致。
3. `remote.py restore` 不校验 `manifest.previous` 对前一实际清单摘要的引用；防强推/预期 HEAD 与外部最新性由发布流程/可信分支/执行者纪律承担；`remote.py` 不含推送代码。
4. V2 预算为线性非上界估计，未含数据库增长、逐窗全前缀清单散列、恢复复查、等待/交接与 V3 自然规模成本；`local_host` 计时来自另一较快宿主，本次 D 宿主计时不可比；无实际 4096 拍自然尺度窗口验证。
5. `local_host.json.head` 为旧脚本固定值（V2 `RESULT.md` 已说明）；附件 `1(1).pdf` 的 XPS 记录与机器证据无关（V3 `RESULT.md` 已说明）。
6. V2 自然分支需要授权文档绑定本 `AUDIT.md` 的最终提交 SHA；A 签发授权后若本文件被改动将导致校验失败。

## D 执行边界执行情况

- 只读审计；合成复算只在 `/tmp` 新建临时目录及 `reproduce.sh` 自建临时目录内；`naturalUnits=0`；原根零推进；`execution: NOT_AUTHORIZED` 未变；未设置令牌；未运行 `natural_runner.py run`；未执行任何自然单元；未重跑 204/145 或新建自然参考。
- 未修改 `CURRENT.md`、`HANDOFF.md`、V2/V3 包、送审包、冻结包、预注册包、主证据、旧审计记录；未部署/未进 CI；未按夹具/UID 改字；未签发 A 授权；未冒充 A 裁决。审计后 `git status --porcelain -- artifacts design engineering CURRENT.md` 为空，`i08-local-authority-v2` 不存在。
- 本目录仅新增 3 文件：`audit_verify.py`、`audit_verified.json`、`AUDIT.md`。

## 通过后的下一步（属 A，不属 D）

- 本结论仅为合成限定域的独立审计 PASS，不构成任何自然执行授权，不修改 `execution: NOT_AUTHORIZED`。
- 按送审 afterDPass：A 先核实自然规模长程运行所需远端发布频率、对象/数据量、上传与回读时间、资源与时间预算，核对当前工作区实际可用窗口与滚动备份（原件+单一最新独立副本、不永久堆叠、历史原件不移除）；满足准入条件后另行裁决唯一一次 68,488 拍原始开局自然谱系计算（1,164,296 普通单元 + EOF 准入索引 1,164,297）并签发绑定 V2 协议/版本/宿主报告与**本 `AUDIT.md` 最终提交 SHA** 的授权文档；随后按预定目的检验已有科学能力继承及有效加工机制跨代复用与递归积累。
- 常设边界不变：M5 为唯一正式权威；9a 仅保留有界合成证据；9b/10 未通过；逐代分账不得互替；端口标记回退 `F4-PORT-FALLBACK-BOUNDED-ACCEPTANCE` 下未来自然运行须单独报告触发相关科学效应，不作等价性宣称。
