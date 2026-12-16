# D · 独立科学审计员｜M7 动态发布承诺、真实权威/worker 接入与五切点发布恢复（正式独立复审）

审计日：2026-12-16。审计对象：A M7 提交 `081d3193b80c3f4e5cce506198ed28d13838c7d3`、`e2fb21557ffc3e8a400a1f95c040b80e1389b582`、`90b036c2fba00b2ea9a3197debe928430b4a6889`；文档/程序/结果位于 `artifacts/D09_M7_DYNAMIC_PUBLICATION/{m7,m7integration,m7recovery}/`。继承：D 对 M6-A/B/C 的限域接受 `supplemented at` `578c5d139554d646bf7f7fcf00958e90e4730627`（`science/D09_M6/AUDIT.md`）；M5 正式权威终点 `U=A=2176/v4480`、unit `70c4edc3…`、state `219220b4…`、账本 SHA256 `a5e78b405bc3c2c98d0f97eb9fff9d0104e10e0b660e04ce04a5a98bdbfb8931`。

## 一句结论

D 在全新目录 `/tmp/d09_m7_d_audit` 以 Git 跟踪的 M7 源码/结果和已核验的 M6-A（16/16）与 M5（5043/5043）依赖独立复跑 M7 试具、历史水位试具、真实 M3/M5 权威副本与 worker 的动态第 8 组发布接入，以及五个真实 SIGKILL 发布切点的恢复。**未发现阻断性缺陷**，对 M7 的固定 M5 历史、零新增 advance、零原权威写入范围内的工程资格给予 **LIMITED ACCEPTANCE（限域独立复审通过）**。本裁决**不**构成 M5 权威被替换、活动尾/第 2177 单元推进、下一 16 拍/272 单元授权、动态承诺接入正式在线运行、任意掉电/并发/全库回滚防护、O(1) 或任意 N 证明，也不改变 9a 有界、9b/10 与 I1/I2 未过的状态。D 未修改 A 的 `CURRENT.md`、M7 文档或任何 M1–M7 原件/源码。

## 1. 身份绑定与依赖

- 远端分支头为 `90b036c`，本地独立复审工作树与其一致；未发现 A 在 M7 提交之外的未审新增结果。关键源码 SHA256 与清单一致：`m7/dynamic_publish.py` `502413ddf45f4e687038aa54203391c287a6232b71b053eb2f38cd37279cb31e`、`m7integration/integrate.py` `9d3d5da6a4dc7378e475ebdf9d762e4cbafe167ae8e86118aa337196efda8203`、`m7recovery/recover.py` `b8d69dcbd363a7b4e57e43576fcb7c68bccbef906a2d44ed1c60dfc8d0e44d23`、`m7integration/result.json` `83e877f34a89fbb27e9c606050451b3dee439e1351a41fea85216f0c4c9a4c3a`、`m7recovery/result.json` `46ff6a9e73fc3bf965b70923ca9a5475b16941ed95d9d407da0bcf43d7c72d97`；`recover.py` 中的 `I_SHA` 与 `integrate.py` 实测 SHA 一致。
- 依赖包独立解压核验：`ASM_M6_PACK16_complete_CORE.zip` 内 `SHA256SUMS` 16/16 OK（`packs/catalog.json` `1cab21da…`）；其嵌套 `ASM_M5_ORIGIN128_complete_CORE.zip` 的 `PACKAGE_SHA256SUMS` 5043/5043 OK、0 FAILED；M5 `run/integrated/authority/ledger.db` `a5e78b40…`、`prefix_ledger.db` `4a7836cb…`。
- 审计使用 `/tmp/d09_m7_d_audit/{m5,m6a,m7,m7integration,m7recovery}`，按各自 README 的目录布局建立全新工作根；D 未使用 A 的旧工作目录或结果缓存。

## 2. 独立复算（D 实际运行）

1. **M7 动态承诺试具**：`python3 m7/test_dynamic.py` 退出 0（约 18 s）；生成 JSON 与提交 `m7/result.json` **逐字节相同**（`cmp` 通过）。`FIXTURE_DYNAMIC_COMMIT_PASS`；提交 `0682a458a080de5359913deda494533ba71911621718af4c3c7e212eed191bba`；五类实际 SIGKILL 切点 `stage/rename/before_commit/after_commit/half` 的 `(commit,loose)` 分别 `(0,304)/(0,304)/(0,304)/(1,304)/(1,152)`，恢复后均为 `(1,0)` 且承诺同一；五项负例（逻辑等价压缩字节替换、缺失已提交组、提交摘要篡改、残留散件冲突、提交前向量的非源字节）全部拒绝并保留原件；原 M5 账本前后仍 `a5e78b40…`，`new_machine_advances=0`。
2. **历史水位试具**：`python3 m7/test_watermark.py` 退出 0（约 6 s）；生成 JSON 与提交 `m7/watermark.json` **逐字节相同**。由已确认 M4 前缀（`prefix_ledger.db` `4a7836cb…`）复制账本发布组 3 得 `7bb77115…`，再以真实 M5 最终权威的既有扩展行副本移植并发布组 4 得 `7a9b13c36f2460561a947deb6fd6d92f00cb715f5bf8f2a332064ee9d5990c0f`；旧组 3 承诺在组 4 后仍保持，组 4 的 prior 链接组 3；七张原表行集合与真实 M5 一致；原 `a5e78b40…` 与 `4a7836cb…` 未变，0 advance。该步骤是复制账本的确定性移植试具，不是在线自然续算。
3. **真实权威副本/worker 接入**：`python3 m7integration/test_integration.py` 退出 0（约 34 s）；`MIXED_REAL_WORKER_ZERO_ADVANCE_PASS`。发布前 `token (u=2176,a=2176,v=4480, unit/archive 同上)`、`311` 读租约、7 组、304 散件；使用真实 M3 `StreamingResident` worker 与同一发布连接构造并提交第 8 组后 `8` 租约、8 组、0 散件，承诺 `0682a458…`；重新打开后 worker head 与发布前逐项相同，`history()` 载入 2176 行并逐行等于 `m5/run/plain/` 原参照；原权威表 `runs=1, units=2177, archives=129, obs=2176, requests=4480, issued=2176, conflicts=0` 行集合与原 M5 相同，原账本 SHA 未变；三项完整认证 `initialize/dynamic_publication/initialize` 共 2176 行验证、0 advance。四项真实接口负例（重哈希错误 run 绑定、已提交组缺失、已提交散件残留、未提交 stage 残留）全部拒绝并保留；归一化 `worker_pid`/`ns`/临时路径后的输出与提交 `result.json` 同值。
4. **五切点真实发布恢复**：按 README 逐臂在全新工作目录运行 `python3 m7recovery/test_recovery.py <work> {stage,rename,before_commit,after_commit,half}`（各约 29–33 s），每个切入子进程都实际以 `-9` 退出；五份生成 JSON 与提交 `m7recovery/{stage,rename,before_commit,after_commit,half}.json` **逐字节相同**。各臂发布前/恢复后状态与 A 报告一致：前三者 `(commits,loose)=(0,304)`、后两者 `(1,304)/(1,152)`；恢复后均 `(1,0)`、stage 不存在、pack 存在、无 `m3-active-*` 残留，worker token 与 8 租约一致，`reference_rows=2176`、七原表行计数相同、承诺均为 `0682a458…`，每臂 2 次完整认证、0 advance。两项负例复跑 `bad_stage`（残片被 `ValueError: magic` 拒绝，保留 `(commits=0,loose=304,stage=true)`）与 `bad_duplicate`（提交后与原件不符的散件被 `Invalid: sealed content mismatch` 拒绝，保留 `(commits=1,loose=304)`），生成文件与提交 `m7recovery/partial_stage.json`、`conflicting_duplicate.json` **逐字节相同**。全过程原 M5 账本 `a5e78b40…` 不变。
5. **聚合结果一致性**：`m7recovery/result.json` 的 `cuts` 五臂与对应独立文件在 `before/after/result` 上逐项相等，负例与独立负例文件相等。D 未把单命令全套运行（A 已报告两次宿主超时中断）计为额外证据；按 README 分臂运行的结果已逐字节覆盖该聚合件。

## 3. 源码审查要点

- **动态试具 `dynamic_publish.py`**：在 M5 权威副本上只新增 `publication_base`/`publication` 两表；`init` 仅接受外部可信的上一组 pin（组 6 catalog SHA `10c490ba…` 为基）并复制根/源散件；`record` 校验 pack magic/规范索引/逐对象长度与 SHA、`runs` 的 `u/a/rev` 与 `conflicts=0`、历史确认水位、上一承诺摘要与边界、D04 `Segment` 链、2176 观察与 4480 issued 行，且不要求待发布组的新字节哈希预先已知；源字节需与发布 pack 逐字节一致。先持久化 `stage` 再 `rename` 到组路径并 `syncdir`，再写提交记录；提交后重新认证实际 pack 并核对所有残留散件，先全部预检再逐个 unlink。5 类切点与 5 个负例覆盖了提交前后和残留路径，但仍以可信排他本地文件系统/本地 SQLite 为前提。
- **接入 `integrate.py`**：通过精确字符串替换复用冻结 M3 `StreamingResident._full_auth`/`_record_boundary` 和 M5 配置，不修改原源码文件；`Mixed` 以固定 catalog pin（`1cab21da…`）封装 7 个历史组并读取已提交组记录，对每个 pack 调 M3 `Sealed` 租约并校验规范索引/覆盖/对象哈希；重开时把每条已提交记录重新绑定当前逻辑权威（`record` 重算至提交摘要一致），一旦存在已提交散件残留或异常 pack 目录即 fail-closed。为打包历史提供 manifest/body/observation 分支；适配后 worker 仍以原流程认证 2176 行并交叉核对 `issued`/`obs`/`units`/`archives`，`act` 仅允许 `recover/finish/receipt`，`inspect(go=True)` 与任何 advance 被拒绝。其 `stale_guard` 保留残留/资源检查，但把 M5 原 `FD>=2496/LEASES=2432` 降为 `FD>=512`，范围仅限固定历史零推进试具（见 OBS-2）。
- **发布与恢复 `publish/recover.py`**：`publish` 要求已完整认证、当前 token 为 `(2176,2176,4480,locked=False)`，使用 `self.l.db`/原 worker 锁与读租约；在 `stop_worker()` 后构建/校验/封存 stage，`fsync` 后 `rename` 为组 7、提交 DB 记录，再重认证 pack 与所有原散件，逐个预检字节、`unlink` 并释放租约（第 152 件后切点 `half`）；最后 `_full_auth` 再次认证并断言状态不变与 8 租约。`Recovering.act` 在真实 `act('recover')` 发现 pending 时调用恢复发布并再次认证，提交/未提交两种残留均按状态推进。`recover.py` 对 `integrate.py` 摘要 `9d3d5da…` 做启动断言。切点均发生在 `stop_worker` 之后的静止发布路径，不覆盖活动 worker 正在运行/活动尾并发写、未清理 `m3-active-*` 目录的恢复（该情形仍 fail-closed），也不覆盖任意主机掉电或外部管理员回滚。

## 4. 非阻断观察（OBS）

- **OBS-1（离线 CORE 与缺失证据件不在本轮独立复审范围）**：远端 `192.168.1.79:/tmp` 与仓库均未提供 A 所称 M7 离线 CORE ZIP；Git 只含受审程序、清单与已复核结果。`m7recovery/SHA256SUMS` 列出的若干附属件未入库且 D 未取得：`after_commit.log`、`after_commit_result.json`、`bad_duplicate.log`、`bad_duplicate_result.json`、`bad_stage.log`、`bad_stage_result.json`、`half.log`、`half_result.json`、`interrupted1_ledger.db.gz`、`interrupted2_ledger.db.gz`、`interruptions.json`、`test_interrupted.py`、`test_interrupted2.py` 及嵌套依赖 ZIP。本审计的五臂/两负例均可由在库源码与已核验 M5/M6-A 依赖独立重建并与在库 JSON 逐字节对照，故不作为阻断；但这些附属中断证据和离线 CORE 的完整性尚未由 D 独立复核，A 的“完整离线包”声明仅属 A 侧登记。`m7integration/README.md` 与 `m7recovery/README.md` 所述的离线包复算需补齐该交付物才可逐项验证。
- **OBS-2（资源守卫范围降低）**：`integrate.py` 的 `Integrated.stale_guard` 以 `FD>=512` 和 12 GiB 盘替代 M5 的 `FD_MIN=2496`/`LEASES=2432` 守卫，并对 `_record_boundary` 密封件计数作打包适配。它对固定 2176 历史、7→8 组、304 散件→0 的零推进试具足以通过并已实测，但不能视作 M5 原资源守卫未变；后续活动尾或第 9 组实现必须先恢复相应资源预算或另行冻结资格。
- **OBS-3（切点/并发/掉电范围）**：五个 SIGKILL 是 `test_recovery.py` 子进程真实被信号终止，但切点在已验证 worker 已 `stop_worker` 的静止路径；测试恢复通过新 `act('recover')` 驱动。未覆盖真实掉电与文件系统缓存丢失、任意 SIGKILL 落在运行中 worker/活动尾、并发外部进程、跨主机或网络文件系统、恶意管理员整体回滚；`interrupted1/2` 是宿主超时中断，不计为通过，残留 `m3-active-*` 恢复未在本轮通过。权限模型是可信排他本地命名空间。
- **OBS-4（固定身份与外部信任锚）**：动态试具/接入仍以固定的 M6-A catalog pin、外部基 pin（组 6 `10c490ba…`）和本地可信账本为起点；历史水位由复制并移植既有 M5 行构成，不是从新自然推进产生；新承诺链能检测已提交字节/记录篡改，但整体可信 DB 连同 pack 回滚到旧一致状态不在其防护内。M5 正式权威和原 2432 租约运行时未切换。
- **OBS-5（聚合标签差异）**：`m7recovery/result.json` 的 `status` 为 `REAL_WORKER_PUBLICATION_RECOVERY_PASS_LIMITED`，而分臂 `test_recovery.py` 输出为 `REAL_WORKER_PUBLICATION_RECOVERY_PASS`；`cuts` 与负例内容和在库分臂文件逐字节一致，属 A 聚合命名差异，不影响复现。
- **OBS-6（授权与继承）**：本轮 0 新增 advance、0 原权威写入；M5 仍为唯一正式权威；动态新组身份在真实在线运行、活动尾、下一组（第 9 组）及 2177..2448 的 16 拍/272 单元推进前，须 A 先冻结实现/协议并另行取得授权；9a 有界、9b/10 与 I1/I2 未过，冻结物理、CI/部署暂停。上一轮 M6 非阻断项（如相对路径说明）未被本轮修改，仍按其原范围处理。

## 5. 正式裁决

- **M7 动态发布承诺试具与历史水位试具**：PASS（独立运行 `test_dynamic.py`/`test_watermark.py` 与提交结果逐字节一致；5 切点、5 负例、两水位/旧承诺保持，原账本不变、0 advance）。
- **M7-I 真实权威副本/worker 零推进接入**：PASS（真实 M3/M5 worker 2176 行逐字节重开一致、原 7 表行集合保持、311→8 租约、304→0 散件、4 负例拒绝、0 advance；限固定边界与临时副本）。
- **M7-R 真实发布五切点恢复**：PASS（五个 SIGKILL 分臂实际执行、生成 JSON 与提交件逐字节一致、两负例一致、每臂恢复后 8 租约/0 散件与同一承诺、原账本 `a5e78b40…` 不变、0 advance；限静止发布切点与可信本地命名空间）。
- **阻断性缺陷：无。** 仅 OBS-1..6 非阻断登记。

**结论**：D 对 M7 动态发布承诺、真实 M3/M5 权威副本与 worker 的零推进接入及五个发布切点恢复给予 **LIMITED ACCEPTANCE（限域独立复审通过）**。该结论不授权替换 M5 正式权威、启动真实活动尾或新增同根 16 拍/272 单元（2177..2448）、任意掉电/并发/回滚防护、CI/部署、I1/I2 或 9b/10 升级；下一阶段须由 A 另行冻结含活动尾/残留恢复/资源守卫的实现与协议并取得授权后执行。
