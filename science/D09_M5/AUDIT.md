# D · 独立科学审计员｜M5-ORIGIN128 同根容量扩展与 128 拍续算（正式独立复审）

审计日：2026-12-16。审计对象：A 结果提交 `62be8c1bb6f7c722c7632d14817207711d29cc65`（authorization `5a793adf3459428ea6ee5a701abb7dc147d5be9c`）及原件同步提交 `d9492f6dc0b46869617832908e4936accb90a3a8`；协议 `artifacts/D09_M5_ORIGIN128/PROTOCOL.md`（SHA256 `adf108ba2ea027bfd4f9926d3f09bed68cc5985ee5592f7c77490dfff142f193`）。继承：`science/D09_M4/AUDIT.md`（`51aac7f1…`）对 M4 `28d7bf8`/`d717d86` 的限域接受、M4 最终 1088 前缀（账本 SHA256 `4a7836cb78b37060fcf20861342f32790fc657a73bc01c97603fe526c3e007f5`，unit `278877c5…`，state `bf3a29c9…`）、M4 raw64 原件与固定根 `a13d7ab2…`/完整 68488 输入。

## 一句结论

在固定同一根、同一 D04 物理、固定 128 拍/2176 单元同域范围内，**未发现阻断性缺陷**；独立复算逐字节复现了新增 1088 观察、2176 单元字节等价、全量版本/事件/矩阵审计、前缀保持与 2432 密封件边界。本裁决为**限域独立复审通过（LIMITED ACCEPTANCE）**：仅覆盖 M5 协议所述同根 128 拍与容量 1217→2176 扩展，**不**构成继续扩窗、更长自然运行、长程归档/认证构造修改、冻结物理/根/输入修改、I1/I2 验收、9b/10 升级或部署/CI 授权（科学坐标不变：9a 有界，9b/10 未过）。D 未修改 A 的 `CURRENT.md`、M5 文档或任何 M1–M5 原件/源码。

## 1. 身份绑定与原件完整性（D 独立核验）

- 同步提交 `d9492f6` 补齐 `ASM_M5_ORIGIN128_complete_CORE.zip`（SHA256 `e8a13146…`，`PACKAGE_SHA256SUMS` 5043/5043 通过）与 `ASM_M5_ORIGIN128_RAW_GIT.zip`（SHA256 `5870bde5…`）。CORE 与仓库比对：缺失 0、失配 0。
- 原始增量卷已解压入 `artifacts/D09_M5_ORIGIN128/run128/`：2350 个原件（SHA256SUMS `5d38a2fc…`）2350/2350 校验通过，加 `SHA256SUMS`/`DIRECTORIES.json` 共 2352 文件；2350 项与 CORE/根目录逐字节一致。RAW 的 `run/` 集合（2306 项）恰等于最终 run 相对 M4 前缀的新增 2305 路径加变更 `integrated/authority/ledger.db`，无缺项无多项。
- 关键源码 SHA 与协议一致：`extend.py` `add47977…`、`origin_fixture.js` `6e7c6294…`、`reference.js` `3a56ccb4…`、`stream_worker.js` `7954f9a1…`；`audit_m5.py` `f34fb3f0…`、`restore_prefix.py` `7ee58075…`。CORE/根 `audit/` 六文件（`audit.json` `96853426…`、`event_links.csv` `02e2bc20…`、`events.jsonl` `553856e1…`、`matrix.csv` `6b97667f…`、`prefix.json` `6d6986e5…`、`versions.jsonl` `1b2b4c14…`）及 `artifacts/D09_M5_ORIGIN128/{audit,prefix,reference128,summary}.json` 与 A RESULT 所述 Git Blob 身份一致。
- `git diff 0b95fe7..d9492f6` 对 M1–M4 冻结源码（`engineering/d09/{authority.py,observe.js,m2,m3,m4,multi}`）、`design/`、`bases/`、M3/M4 原件与 `artifacts/D09_M4_ORIGIN64/run64` 为空；A 的两提交仅改 `CURRENT.md`、M4 HANDOFF 收口指针及新增 M5 文档/代码。旧前缀 2309 文件中 2308 项与最终 run 逐字节相同，唯一可变项为账本（由 `prefix_ledger.db`=`4a7836cb…` 复原）。

## 2. 独立复算（D 在全新目录 `/tmp/m5_d_audit` 实际运行）

1. **前缀复原**：`python3 -B engineering/d09/m5/restore_prefix.py /tmp/m5_core /tmp/m5_d_audit/prefix_rebuilt`，`PREFIX VERIFIED 2309`；`diff -rq` 与 `artifacts/D09_M4_ORIGIN64/run64/final` 无差异（2309 文件逐字节等于 M4 已审终点现场）。
2. **参照续算独立重建**：在复原前缀副本运行 `node engineering/d09/m5/reference.js`，before `(1088, 278877c5…, bf3a29c9…)`，head `(2176, 70c4edc3b09c7cad85b0424f0555b8426029376856bb414c78b9406926bce6ee, 219220b48973addb30a2d962581b12c1178beebbe7ca5f0b75b7c4deec391972)`；生成的 plain 单元 1..2176 与最终 run 的 `plain/` **2176/2176 逐字节相等**（0 失配）。重建的 `reference128.json` 除 `ns` 计时外与提交件同值（提交 `8552948311` ns，独立重建 `1995934638` ns，受宿主/缓存影响不作为性能承诺）。
3. **观察重放与全量只读审计**：复核旧 8 分片与 M4 已审 `observation_shards` 逐字节相同；用 `audit_m5.py shard` 独立重放新 8 分片（1089..2176），8/8 与提交 `shards/` 逐字节相同；再以 `audit_m5.py complete` 对最终 run（源=复原前缀）重算，产物六文件与提交 `audit/` 逐字节相同：`byte_equal_units=2176`、`verified_observations=2176`、`verified_receipts=4480`、`archived_segments=128`、`words=5652083`、`ports=279322`、`event_links=12801`、事件 `INPUT/GATE/FETCH=128` 各、`ALLOC=1`、`WRITE/SEAL=0`、版本比较 `600576` 格（`ROOT 92, INPUT_ATTEMPT/COMMIT 6144, same_commit 2445, GATE_READ 6144, consumed_event_version 6144, FETCH 512, ALLOC 92, GATE_ATTEMPT 4, GATE_COMMIT 2`）、`complete_ticks=128`、`partial_tick_units=0`、`ledger_sha256=a5e78b405bc3c2c98d0f97eb9fff9d0104e10e0b660e04ce04a5a98bdbfb8931`。
4. **前缀权威与账本**：旧账本 `4a7836cb…`、新账本 `a5e78b40…`，SQLite `integrity_check=ok`，表/索引定义逐项相同（9 项，键模式未迁移）；`runs` 键逐字节相同，u=a=2176、rev=4480；行数 issued 2176 / units 2177（含根）/ archives 129（含根）/ obs 2176 / requests 4480 / conflicts 0；旧表行 issued 1088、units 1089、archives 65、obs 1088、requests 2240 均为新表精确子集；`prefix.json` 独立复算一致（source_files 2309、unchanged 2308、authority_key_exact true）。
5. **切片/运行记录**：23 个 slice 文件为 22 个推进片（slice-0000..0021）加 1 个终点零推进重启片（slice-0022）；slice 首尾 token 链连续，`operations.jsonl` 3481 行与 23 片日志合计一致，advance 总数 1088；每片 1 次完整认证共 23 次（reason 均 `initialize`，u 序列记录在切片中），切片秒数之和 381.813796 与 summary 一致；首片初态 `(1088,1088,2240)`、终态 `(2176,2176,4480)` 与 prepared/summary/audit 一致。
6. **终端状态与资源**：D 另独立执行 `extend.py prepare` 对复原前缀的零 advance 副本：输出 `READY_ZERO_ADVANCE`、2432 并存读租约实测通过、`fd_min=2496`、源 2309 文件前后不变、账本仍 `4a7836cb…`、副本 2309/2309 与复原前缀相同、1216 密封件/114,584,937 B、`advance(2177)` 越界拒绝且状态不变（本机 rlimit [524288,524288]；A 提交 prepared.json 为 [16384,16384]，字段差异仅宿主环境）。最终 run 终端：`run/integrated/writer/inflight` 不存在、无 `m3-active-*`、`units/` 为空、`alternate/` 与 `units/` 目录存在；`plain` 2176、`obs` 2176、`segments` 256（128 对 json+jsonl.gz）；`run/plain.json`/`root.json` 与完整审计通过。summary 峰值等于各片峰值逐项最大；边界快照 1088 与 2176：密封件 1216→2432（字节 114,584,937→229,157,530）、DB 1,855,488→3,670,016 B、观察原件 1088/114,356,049 B→2176/228,699,533 B、快照索引 163,515→329,275 B、密封元数据索引 80,399→160,783 B、归档 64→128 段（未压缩 3,677,066 B / 压缩 391,694 B）、driver 边界值 105,388→107,560 KiB、worker 边界值 104,492→104,616 KiB；全程峰值 worker RSS 128,260 KiB、driver 边界值 107,560 KiB（均低于既有 262,144 KiB 硬界）；活动 spool 17 件/28,798 B、stage 196,015 B、active 193,827 B、worker batch 17、request 38,889 B，均在既有常量守卫内。

## 3. 源码审查要点（独立于报告）

- **容量扩展仅改外部上界**：`extend.py` 复用 M4 `run_origin64.configure()`，将 `BUDGET`/确认方法源内唯一字符串 `1<=i<=1217` 替换为 `1<=i<=2176`（断言仅一处），不迁移/重写 M4 身份键、SPEC、旧回执或 SQL 模式；以 `stale_guard` 增加 fd≥2496、密封≤2432、磁盘≥12 GiB 停界。`prepare` 校验源账本 `4a7836cb…`、文件清单前后不变、零 advance `recover` 状态 `(u,a,v)=(1088,1088,2240)` 与 head state、1216 密封件、拒绝 `advance(2177)` 且无状态改变。D 独立验证 SQL 模式一致、旧表行子集与新账本身份键相同、旧 2308 不可变文件仍在最终 run 中。
- **参照与候选分离**：`origin_fixture.js` 对 M4 `origin_fixture.js` 做 SHA 断言后仅把 `budget=64*width` 替换为 `128*width`；`reference.js` 从 pinned 1088 前缀（index/digest/state）续算至 2176 并断言每拍 `f.check`，不推进已确认旧前缀。D 独立重建得到逐字节 2176/2176 与同一终点摘要。
- **观察审计派生保持原算法**：`audit_m5.py` 以 SHA 断言复用 M4 `audit_observation_range.py`/`audit_complete.py`，仅把终态断言扩为 `hi<=u==a<=BUDGET` 与 `v==2u+u//17`、参考文件改为 `reference128.json`、终态 `(2176,2176,4480)`、段数 `128`，并新增前缀不可变文件/旧 SQLite 行子集与键完全一致断言。D 的独立重跑逐字节复现全部六项输出。
- **未新增风险面**：M5 是同一 D04 固定根/输入/物理与既有观察/密封/事务/守卫上的有界容量扩展；`stream_worker.js` 仍断言 M3 原 worker SHA 并只做已登记的 M4 同型替换（fixture 指向 m5、`ORIGIN_LIVE`）。无新物理、无新产生机制、无 WRITE/SEAL/出生。

## 4. 非阻断观察（OBS，不影响本限域裁决）

- **OBS-1（参照时序登记）**：协议明确记载参照续算 1089..2176 在远端授权提交 `5a793adf` 之前本地完成，不称远端事前预注册；A 已在 PROTOCOL/RESULT/summary 如实标注 `reference_completed_before_remote_authorization=true`。D 独立以相同 pinned 前缀重建参照并与候选及提交件逐字节一致，未发现策略性挑参证据；但严格外部时间戳意义上的“事前冻结”仅对候选执行成立，属登记边界说明而非科学阻断。
- **OBS-2（边界快照点）**：`extend.py` 设定 `BOUNDARY_POINTS=(1088,1360,1632,1904,2176)`，实际 `BOUNDARIES` 只在切片恢复点同时命中边界点时记录；本次切片切点为 1156/1207/…/2176，故 summary 仅有 1088 与 2176 两个边界快照，1360/1632/1904 无独立边界表（但各片均有全量资源峰值、summary 峰值经复核为各片峰值最大，终点 2176 实测达 2432 密封件/3,670,016 B DB/228,699,533 B 观察）。不构成容量边界未实测，只限制中间点“四点表”式的展示。
- **OBS-3（计时字段）**：`audit.json` 的 `candidate_timing_complete=false` 是沿用 M4 审计脚本的常量；实际 23 片秒数完整且合计 381.813796 s。参照臂为纯算法续算（D 本地重建约 2.0 s，A 记录 8.55 s，宿主/缓存差异大），候选臂为全链观察/密封/事务/切片重启流程，两者任务不同，不能据此报整体性能倍数；本审计不将任何计时当作承诺。
- **OBS-4（负例与持久增长范围）**：M5 本轮新增的是零 advance 恢复/越界拒绝/22 个干净切片恢复与终态零推进重启，未新增 M3/M4 之外的故障注入矩阵（如写中 SIGKILL、租约破坏、冲突锁停的新组合）；既有全链认证/冲突/资源守卫代码未削弱，M4 负例结论仍只在其限域适用。持久对象仍 O(U) 线性增长：观察原件 228,699,533 B、DB 3,670,016 B、快照索引 329,275 B、密封元数据索引 160,783 B、2432 个密封件；活动 spool/stage/临时与 RSS 的界仅是固定常量下的有界断言，不构成任意 N 有界或长期运行空间恒定证明，不涉及真实掉电/任意并发故障/跨主机。
- **OBS-5（仓库打包遗留）**：为兼容 M5 完整包根，`d9492f6` 将 M5 CORE 根文件覆盖/补入仓库根；旧 M4 根级文件（`continuation/`、`observation_shards/`、`partial_source.zip`、`README_COMPLETE.md`、`RAW_GIT_*`，以及 M4 的 `audit/summary.json`、`audit/zero_advance.json`）仍留在根目录，均不属于 M5 `PACKAGE_SHA256SUMS` 清单，原件已在 `artifacts/D09_M4_ORIGIN64/run64/`、`artifacts/D09_M5_ORIGIN128/run128/` 或历史归档中；不影响 M5 CORE/RAW 校验，但阅读者应以 `README_M5.md`/`PROTOCOL.md` 与清单为 M5 当前交付口径。目录 `run/integrated/writer/alternate` 与 `units` 为空目录，Git 不跟踪，新克隆需按 `DIRECTORIES.json` 创建并保持 `inflight` 不存在。
- **OBS-6（信任与适用边界）**：固定 D04 根/输入/C3/17 单元每拍/本地 Linux 读租约与 SIGIO/可信独占本地目录与 SQLite/SHA-256；仅 128 拍 2176 单元同根单机范围。未证明任意长度、任意前缀、任意并发故障、真实掉电、跨平台或归档/观察原件长期可信构造；长期归档回收/认证设计仍待 A 在 D 后依真实 O(U) 增长裁决，9a 有界、9b/10 未过、I1/I2 未过、CI/部署未授权。

## 5. 正式裁决

- **阻断性缺陷：无。**
- **同一身份与上界兼容性**：PASS（旧 2308 不可变文件/2240 回执/旧 SQLite 行原样保持，身份键与 SPEC 未迁移，确认上界仅 1217→2176）。
- **同根 128 拍等价与全量审计**：PASS（D 独立重建参照 2176/2176 plain 逐字节相同、8 新分片逐字节复现、六项审计输出逐字节相同，2176 观察/4480 回执/128 段/600576 版本比较一致）。
- **资源边界与终端现场**：PASS（2432 密封件、活动窗口/临时/RSS 均在既有硬界内，切片链与零 advance 终点一致，`inflight` 无残留）。
- **原件交付与独立复审**：PASS（CORE 5043/5043、RAW 2350/2350 及 2352 文件同步入库并回读，源码哈希与协议一致，本审计即 D 独立复审）。

**结论**：D 对 `62be8c1`（M5 结果）及 `d9492f6`（原件同步）在固定同根 128 拍/2176 单元范围内给予 **LIMITED ACCEPTANCE（限域独立复审通过，无阻断项）**。M5 满足协议所述同根容量扩展与 128 拍续算；是否进入更长窗口、长程归档/认证构造改造、扩窗、自然运行、冻结物理修改、I1/I2 验收或部署/CI，仍须 A 另行裁决与授权，超出本审计范围。以上 OBS 为后续工程/登记建议，不构成本轮阻断。
