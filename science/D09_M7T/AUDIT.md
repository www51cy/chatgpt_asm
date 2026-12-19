# D · 独立科学审计员｜M7-T 活动尾零推进准入、资源资格与冻结候选源码预审（正式增量复审）

审计日：2026-12-16。审计对象：冻结候选提交 `6ae24d152dbde68e60a3b095b58771a6b9774e17`（`artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tail/` 17 个原件、清单 18 项）；A 登记提交 `0c9f6dd46d75f18059b50a9681f2c89a92e35ffd`（`CURRENT.md`、两处 HANDOFF，未改候选源码/证据）。继承：D 对 M7 的限域通过 `science/D09_M7/AUDIT.md`（`9a32ceda`，M7/M7-I/M7-R）；M5 最终权威 `U=A=2176/v4480`、unit `70c4edc3…`、state `219220b4…`、账本 SHA256 `a5e78b40…`、旧动态承诺 `0682a458…`，M6-A catalog pin `1cab21da…`。D 未修改 A 的 `CURRENT.md`、HANDOFF 或任何 M1–M7-T 原件/源码。

## 一句结论

D 在全新目录 `/tmp/d09_m7t_d_audit` 独立复算 `qualify.py` 与 `preflight.py`，并完成源码级核对、授权门拒绝测试与运行时内省。**未发现阻断性缺陷**，对**冻结候选 `6ae24d1` 的零推进准入、历史资源资格（限域）及源码适配**给予 **READY（限域，绑定冻结提交）**。此裁决**不是** live 运行授权，**不**授权第 2177..2448 单元推进、活动尾在线运行、第 9 组实际发布或 M5 权威替换；**0 新增 machine advance**，M5 仍为唯一正式权威；活动尾全链恢复/掉电/并发/整机准入未验证；9a 有界、9b/10 与 I1/I2 未过，冻结物理、CI/部署暂停。A 须读取本提交后另行绑定授权；live 运行后须再做 D 独立后审。

## 1. 身份绑定与依赖

- 冻结候选 SHA256 与清单一致：`tail.py` `e1b23cdf…`、`qualify.py` `5aea003f…`、`preflight.py` `52c2911b…`、`run_extension.py` `e279f01b…`、`reference144.js` `0532f4d8…`、`stream_worker.js` `94a173e8…`、`PROTOCOL.md` `1b3e521e…`、`README.md` `fe1dc158…`、`RESULT.md` `76943933…`、`qualification.json` `cf11609e…`、`result.json` `27ef108e…`；顶层 `SHA256SUMS` 18 项含 `dependency/ASM_M7_REAL_PUBLICATION_RECOVERY_complete_CORE.zip`（`b3796c87…`，按规不入 Git）。A HANDOFF 声称离线 CORE SHA256 `effec787…` 与 18/18、远端 17 Blob 一致；D 独立核对的是仓库内 17 文件与清单 SHA256，未重取离线 ZIP。
- 依赖独立核验：M5 CORE `PACKAGE_SHA256SUMS` 5043/5043 OK、0 FAILED，M5 账本 `a5e78b40…`；M6-A `SHA256SUMS` 16/16 OK；M7-R 离线包内部清单 28/28 OK（D 前轮补入的 13 个缺失原件在库）；`m7recovery/recover.py` `b8d69dcb…`、`m7integration/integrate.py` `9d3d5da6…`、M7 `dynamic_publish.py` `502413dd…` 与继承审计一致。
- 审计工作根 `/tmp/d09_m7t_d_audit` 从已审 M5/M6-A/M7/M7-I 副本与仓库 `m7recovery`/`m7tail` 新建，未使用 A 的旧结果缓存。

## 2. 独立复算（D 实际运行）

1. **资源/准入资格 `qualify.py`**：在全新工作目录运行退出 0，输出与提交 `qualification.json` 除宿主可变 `probe.free_bytes`（D 实测 50,245,545,984 vs 提交 29,962,088,448）外逐键同值：`status=ZERO_ADVANCE_RESOURCE_QUALIFIED`；`probe={leases:313, fd_limit:512, open_fds:318, bytes:286758860}`；token `u=a=2176, v=4480`、unit/archive 同 M5；`head.index=2176`、state/unit 同；`commit=0682a458…`；`original_tables={runs:1, units:2177, archives:129, obs:2176, requests:4480, issued:2176, conflicts:0}`；`history_rows=2176`、`leases=8`、`horizon=2448`、`new_advances=0`；原 M5 账本 SHA `a5e78b40…` 前后不变。该复算由已核账本/旧 pack/旧记录重建历史前缀，非 live 峰值。
2. **零推进预检 `preflight.py`**：退出 0，输出与提交 `result.json` 除宿主 `worker_pid/ns`（D 实测 778004/6827441034 vs 提交 2786/1677613879）外同值：`status=READY_ZERO_ADVANCE_ONLY`；token/head/`leases=8`/`old_commit=0682a458…`/`reference_rows=2176`/`source_inventory_files=12` 同；`stale_rejection=PRESERVED_ACTIVE_RESIDUE`，保留目录 `writer/preserved-m3-active-1pl_xdgn`；负例映射 `advance:2177`/`confirmUnit:2177`/`packSegment:2193`/`observe:2177`→`NO_ADVANCE_AUTHORIZATION`、`advance:2449`→`bounded index`、`publish`→`NO_PUBLICATION_AUTHORIZATION`；`original_tables` 同；`new_machine_advances=0`；原 M5 账本不变。该预检在重建的 interrupted2 副本上按锁内重命名空残留目录后恢复 READY，非任意主机残留恢复。
3. **未授权拒绝**：`run_extension.py <work> <不存在的 approval.json>` 退出 1，`ValueError: NO_LIVE_AUTHORIZATION`，无文件写入；批准文件内容为 `{"decision":"NO"}` 同样拒绝且无写入；未生成任何合法 approval（临时构造件已删）。当前 `gate_missing.log`/`gate_invalid.log` 行号（65/15/8）与现行 `run_extension.py` 对应行一致。
4. **语法/运行时内省**：`py_compile` 对 `tail.py/qualify.py/preflight.py/run_extension.py` 通过，`node --check reference144.js stream_worker.js` 通过。运行时确认：`BUDGET=2448`、`m1.BUDGET=2448`、`BOUNDARY_POINTS=(2176,2448)`；`Mixed` 已替换为 `tail.Mixed`；`_obs_complete` 适配含 `packed observation identity` 分支；`authority.confirm` 上界为 2448（无 1217 常量）；发布断言常量为 `(2448,2448,5040,False)` 且 `len(seals)==9`（无旧 `(2176,2176,4480,False)`）；`G=8`、`len(NAMES)=304`、`TARGET=group-08.pack`、`STAGE=group-08.stage`；默认 `allow_advance=False` 下 `inspect(True)/advance(2177)/confirmUnit(2177)/observe(2177)/packSegment(2193)` 均 `NO_ADVANCE_AUTHORIZATION`，`advance(2449)`→`bounded index`。

## 3. 源码审查要点

- **`tail.py`**：通过精确字符串替换复用 M7-R `recover.py`/M7-I `integrate.py`，启动即断言 `recover.py` 哈希 `b8d69dcb…`；把 `BUDGET=2448`、`BOUNDARY_POINTS=(2176,2448)`、`Mixed` 组范围放宽为 0..7 或 0..8、`confirm` 上界 1217→2448；新适配 `Mixed._residue` 仅允许第 9 组未封存区（`stage`/`group-08.pack`/空），旧 7 组仍按已提交件严格检查，残留未知文件 fail-closed；`publication` 适配 `(2448,2448,5040,False)` 与 9 租约，`run` 增加旧组 0..7 哈希、旧 publication 记录、旧五表超集、2176 行全历史与第 8 组 prior/last index 断言；`_obs_complete` 在未封存新观察时优先 `reader.packed(p)` 且校验解包字节 SHA，避免旧回退读取被回收散件；默认 `allow_advance=False` 阀门关闭 `inspect(go=True)`、任何推进/确认/观察/归档/发布，仅放行 `recover/receipt/finish`，`publish` 需授权后方可由 `recover` 发现不完整 marker 后执行并再次认证。
- **`run_extension.py`**：入口要求可信本地 approval JSON 且字段完整（`decision=A_AUTHORIZED_AFTER_D_READY`、`range=[2177,2448]`、`root`、`prior=0682a458…`、40 hex commit 字段、7 个源文件 SHA256 映射），文件缺失/内容错即停；执行前校验原账本/目录/8 旧 pack、干净 tick 边界（`u%17==0`、`a==u`、`v=2u+u//17`）、旧 publication g=7 的 prior；每个完整 tick 先写 durable marker，再跑 `node reference144.js` 对照（要求 `before==worker_head`、17 advance），逐单元比较 observation/unit，边界第 2448 单元发布第 9 组，并检查旧记录/旧 pack/旧五表/原账本不变，最后写 tick JSON、`finish BUDGET_END`、全 2448 历史逐字节，成功后才 unlink marker；异常保留现场不重试。approval 为操作者传输，不签名 Git 历史；7 个映射文件未直接含传递依赖（如 `m7/dynamic_publish.py`、`m6a/pack16.py`），须操作者按协议另核。
- **JavaScript**：`reference144.js` 只接受 `first>=2177`、`last===first+16`、`last<=2448`、`(first-1)%17===0`；`stream_worker.js` 仅把外部 `budget` 置 2448，保留原 M3 worker/fixture 物理。
- **M3 原事务与资源**：`multi/run.py` 每单元顺序 `packSegment→confirmArchive→reclaim`，`controller.py` 原路径对归档/回收做要求 `a<i<=u` 与全历史确认；`tail.py` 未改这些源码。资源资格冻结为 FD 512、盘≥12 GiB、历史读取探针 313 租约/318 FD/286,758,860 B（8 旧 pack+304 散件+1 stage），非 live 峰值；原 M5 守卫 FD≥2496/2432 租约仍处降级状态，本轮单独冻结的资格仅覆盖此固定边界试具。

## 4. 非阻断观察（OBS）

- **OBS-1（操作者信任/传递依赖）**：approval JSON 只绑定 7 个文件哈希与 `prior`/范围/提交号字符串，不含签名，也不直接覆盖传递依赖（`m7/dynamic_publish.py`、`m7recovery/recover.py`、`m7integration/integrate.py`、`m6a/pack16.py`、M3/M5 原码）。安全依赖操作者先读远端真实提交并核对全依赖哈希及 D READY/A 授权对应同一冻结范围。
- **OBS-2（资源守卫降级与探针口径）**：本轮及格线仍为 FD 512、12 GiB 与 313 历史租约试具，低于原 M5 FD≥2496/2432；`qualification.json` 明确探针非 live 峰值。若后续推进超出本固定 16 拍/272 单元或第 9 组发布边界，须重新冻结资源规格。
- **OBS-3（未执行的 live 侧）**：D 未也不得运行带合法 approval 的 `run_extension.py`；0 新增 advance。活动尾 worker 正在运行中的中断、真实 SIGKILL/掉电、并发外部进程、网络/跨主机存储、恶意管理员回滚、非空活动目录恢复均未由本轮证明；`preflight` 的空残留目录重命名只在锁内隔离副本成立，不授权清理活动宿主。第 9 组实际发布、`_obs_complete` packed 分支的真实执行仅经源码/内省检查。
- **OBS-4（重建/复算性质）**：`preflight.py` 基于重建的 interrupted2 副本，`qualify.py` 基于复制账本+旧 pack+动态记录合成；两者证明的是零推进准入与资源探针可复算，不是自然续算或全链恢复新证据。
- **OBS-5（证据时序与日志版本）**：`RESULT.md` 自述部分资格/结果早于协议冻结与 runner 收紧；`no_authorization.log` 行号 58 与现行 `run_extension.py` 行 65 不同（旧版本日志），而 `gate_missing.log`/`gate_invalid.log` 与现行行号一致。D 按当前源码独立执行缺失/错授权拒绝并得到同样错误，不将旧日志视为现行版本执行证明。
- **OBS-6（裁决范围与授权）**：本 READY 仅覆盖冻结 `6ae24d1` 候选的零推进准入/资源资格/源码适配；不构成 M7-T live 通过、不替换 M5 正式权威、不授权 2177..2448、不授权活动尾运行、不解除 9a 有界与 9b/10、I1/I2 未过状态，也不解除 CI/部署暂停。A 读取本提交后须另行绑定授权；live 运行后必须再做 D 独立后审（含真实资源实测、全历史/旧承诺/旧表保持、第 9 组动态承诺验证）才可讨论权威替换。

## 5. 正式裁决

- **冻结候选 `6ae24d1` 零推进准入与资源资格**：PASS（独立复算 `qualify.py`/`preflight.py` 与提交 JSON 除宿主进程号/空闲盘外同值；313 租约/318 FD/8 旧 pack/token 2176/原表 7 项一致；原账本 `a5e78b40…` 不变，0 advance）。
- **源码级接续与发布适配审查**：PASS（`confirm` 2448、`_obs_complete` packed 身份、第 9 组发布 9 租约/`(2448,2448,5040,False)`、`Mixed._residue` 第 9 组边界、默认阀门拒绝全部 6 项经源码与运行时内省确认；无阻断缺陷）。
- **授权门拒绝**：PASS（缺失/错误 approval 均 `NO_LIVE_AUTHORIZATION`，无写入；D 未创建合法 approval、未启动 live 运行）。
- **阻断性缺陷：无。** 仅 OBS-1..6 非阻断登记。

**结论**：D 对冻结候选 `6ae24d1` 给出限域 **READY**（零推进准入/资源资格/源码适配预审通过，绑定该冻结提交）；该结论不授权 live 推进 2177..2448 或实际运行，须 A 读取本提交后另行授权，且运行后须 D 独立后审。M5 仍为唯一正式权威，0 新增 advance，9a 有界、9b/10 与 I1/I2 未过，冻结物理、CI/部署暂停。
