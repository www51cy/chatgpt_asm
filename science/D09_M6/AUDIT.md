# D · 独立科学审计员｜M6-PACK16 固定边界集约存储、权威读取、发布回收与动态身份反证（正式独立复审）

审计日：2026-12-16。审计对象：A M6-A/B/C 结果与授权提交 `9c19ab29`、`0adc63c`、`7e29145`、`131dbf6`、`08c2f62`、`f642f2a`，以及原件同步/清理后的仓库树 `ef9066f`（其前 `0141928`/`a0157e9` 误传的重复 ZIP、派生组文件和源码副本已在 `ef9066f` 撤回，不以其作为交付口径）。协议与结果：`artifacts/D09_M6_PACK16/{PROTOCOL.md,PROTOCOL_B.md,PROTOCOL_C.md,RESULT.md,RESULT_B.md,RESULT_C.md}`、`dynamic_identity/{RESULT.md,README.md,result.json}`、`REBUILD_AFTER_DEDUP.{md,json}`。继承：`science/D09_M5/AUDIT.md` 对 M5 同根 128 拍/2176 单元的限域接受；M5 终点 `U=A=2176/v4480`、unit `70c4edc3…`、state `219220b4…`、账本 SHA256 `a5e78b40…`、原 D04 物理/根/68488 输入保持不变。

## 一句结论

D 在固定已确认 M5 终点、固定 8 组（16 拍/组）范围内独立复算并源码审查 M6-A 集约存储构造、M6-B 固定边界权威读路径与安装、M6-C 已确认末组的发布/回收，以及 M6 动态组身份反例。**未发现阻断性缺陷**，对 M6-A/B/C 与动态身份反证给予 **LIMITED ACCEPTANCE（限域独立复审通过）**。本裁决仅覆盖零新增机器推进、零权威写入的存储/读取/发布回收工程资格及逻辑身份非唯一性反证；**不**构成 M6 已替换 M5 权威运行、动态新组身份已解决、活动尾已接通、长程 O(1) 或任意 N 证明、I1/I2 或 9b/10 验收，也不授权下一 16 拍/272 单元机器推进、扩窗、CI/部署或冻结物理修改（9a 有界，9b/10 未过）。D 未修改 A 的 `CURRENT.md`、M6 文档或任何 M1–M6 原件/源码。

## 1. 身份绑定、原件与仓库状态

- 当前远端树 `f642f2a` 包含 A 的全部 M6 文档/源码/结果；`ef9066f` 已撤回此前误入 Git 的重复离线 ZIP、M5 依赖 ZIP、8 个派生组文件、派生前缀和包内源码副本，只保留少量必要证据/说明（`README.md`、`run_attempt1.log`、`m6b/README_M6B.md`、`m6c/last-index.json`）。离线完整 ZIP 只保存在本地 `local-archive/`，不重复上传到 Git；这不改变 M5/M6 原始树与目录身份。
- 关键源码与文档身份核对：`engineering/d09/m6/pack16.py` SHA256 `8f70a2c4…`（Git Blob `aa7f52f3…`）、`pack16_attempt1.py` `a2ee6d06…`；`packed_authority.py` `939fa4a8…`（Blob `703a4bbc…`）、`packed_authority_attempt1.py` `0a9fe640…`；`crash_install.py` `e95d530d…`、`test_faults.py` `fea7498d…`；`reclaim_boundary.py` `947b405e…`（Blob `703a4bbc…` 所属提交链与 RESULT_C 所述源程序一致）、`test_cuts.py` `a073c7e8…`；`dynamic_identity/check_identity.py` SHA256 `8da1ad1e…`（Git Blob `104af2d5…`），`dynamic_identity/result.json` SHA256 `63e0cdcd…`（Git Blob `73d53d27…`）。`m6c/last-index.json` SHA256 `93085594…`、Git Blob `54a75c8b…`，与 RESULT_C 所称末组规范索引头身份一致。
- M6-C 包内 `SHA256SUMS` 的 29 项、M6-B 包内 20 项、M6-A 包内 16 项均通过本地清单核对；M5 依赖包此前已独立复核 5043/5043。`REBUILD_AFTER_DEDUP.json` 声称的末组索引 `93085594…` 与末组前缀（前 16318464 B）`a226e614…` 经 D 直接从已核验 M6-A 组文件提取复核一致。

## 2. 独立复算（D 在全新目录 `/tmp/d09_m6_d_audit` 实际运行）

1. **M6-A 集约存储构造与全量验证**：解压已核验 M5 CORE 与 M6-A CORE 后，运行 `python3 pack16.py m5 m5/run reproduced_a`。退出码 0；实际生成 `catalog.json` SHA256 `1cab21daf71e35327754aa2b181da1c9c22c267c4aaea8dd158e7788fac31905`，8 个生成组文件与提交 `m6a/packs/group-00..07.pack` **8/8 逐字节相同**（SHA256 `c894183f…`、`d21e9a86…`、`706d6d42…`、`95740a6d…`、`30f25bbe…`、`2f7c6a73…`、`0d6d0bba…`、`10c490ba…`）。实测 `status=PACK_STORAGE_ONLY_PASS`：2432 逻辑对象、2176 观察、2176 单元、128 段、4480 回执、8 组租约、304 项组索引缓存、38920 元数据检查、payload 229,157,530 B、pack_bytes 229,424,058 B、max object 1,267,672 B、源 4614 文件前后哈希不变、source_object_hashes=2432、0 新增 advance、0 权威写入；10 项负例（含错误 pin、catalog 篡改、缺组、同长度内容篡改、截断、索引篡改、同字节换 inode、unlink、写打开 EAGAIN、真实内核 SIGIO 租约破坏）全部拒绝。
2. **动态身份反例**：独立运行 `check_identity.py` 指向解压 M5 运行与 M6-A 组目录，输出与提交 `dynamic_identity/result.json` **逐字节相同**（`cmp` 通过）：2176 观察、128 manifest、2176 规范行、128 个 gzip 的 MTIME 反事实体、8/8 组哈希改变；原 DB SHA `a5e78b40…` 前后不变、终点/状态不变、0 advance、0 权威写入。该反例证明仅逻辑认证/解压等价不能唯一约束实际 gzip/pack 字节，不否定固定 pin 守卫。
3. **M6-B 固定边界读路径与安装**：在解压 M6-B 目录执行 `packed_authority.py install`、`verify ... full`、`test_faults.py`、`crash_install.py` 及 `python3 -O packed_authority.py`。完整验证 `PASS`：终点 `2176/2176/4480`、unit/state 与 M5 终点一致、8 组租约、FD 软限 64、worker_calls=130、validate 行 2176、read_objects=5135、0 新增 advance；`faults` 六项均拒绝（缺组、篡改、同字节 inode 替换、散件回退、写打开 EAGAIN、内核租约破坏）；`crash_install` 两次 SIGKILL：before 未发布且直接构造被拒绝，after 已发布且重开验证 PASS；`-O` 因断言必须启用而以非零退出拒绝。
4. **M6-C 已确认末组发布/回收与切点**：在解压 M6-C 目录放入 M6-B/M6-A 指定源码后实际执行正常臂 `prepare/recover/publish/final` 及 `test_cuts.py` 全部阶段：正常臂由 311 租约/304 散件经 publish 到 8 租约/0 散件（removed=304），final PASS、FD 64；切点臂实际触发 5 次 SIGKILL（stage 组暂存后、pack 组 rename 后、commit 标记前后、half 回收 152 件后），未提交状态恢复并最终 8 租约/0 散件；负例（提交组缺失但散件齐全、重复件冲突、提交标记篡改、缺原散件）全部拒绝，手工移走 `obs/000000001905.unit` 的 recover 返回 `ValueError: loose coverage` 且原件 SHA `cda2f471…` 可恢复；原账本 SHA 全程不变、0 新增 advance/权威写入。输出状态与提交 `m6c/*.json` 语义一致（路径/耗时/进程号依宿主变化）。

## 3. 源码审查与因果/安全边界

- M6-A 的 `Reader` 在构造时逐组校验 catalog pin/规范编码/组大小与索引、调用 M3 `Sealed` 读租约并检查路径类型；`read` 逐对象校验 SHA256 与长度；`verify` 对 128 段重算 D04 Segment 链、逐行对照原 `units`/`obs`/`issued`/`archives` 与 `plain` 参照行，并校验旧 `requests=4480`、conflicts=0、runs 水位。未修改原 M5 运行；新生成的 8 组只是既有 4614 原件的确定性无损重编码，非新物理数据。
- M6-B 以 `packed_authority.py` 将 M3/M5 真实 worker 的读接口替换为 packed reader，保留原权威 DB 只读/查询模式、全链认证、2176 行与 8 组租约，并增加安装暂存目录、排他锁、FD 64、路径/租约守卫和故障拒绝；它覆盖的是固定已确认终点，不是活动尾推进或在线新组发布。`_attempt1` 反例仍保留，最终代码禁止 `-O`。
- M6-C 在固定已知第 8 组哈希/索引的前提下实现暂存写、fsync/rename、提交标记、逐件哈希复核后回收重复散件；提交前后与半回收的 SIGKILL 可恢复。权限模型是可信本地排他命名空间；SIGKILL 测试不等于真实掉电、任意目录管理员回退或并发故障证明。
- 动态身份反例的数学含义是存在 `P≠P'` 且逻辑解压/认证等价而组 SHA/原始字节不同；因此未来任何动态新组必须由受信任持久发布事务把实际组字节/索引哈希与旧权威边界绑定，不能只依赖组自报逻辑哈希。该义务尚未实现，也不在本轮 M6-C 预先知道固定 sha 的测试射程内。

## 4. 非阻断观察（OBS）

- **OBS-1（复算说明相对路径缺陷）**：`dynamic_identity/README.md` 给出的相对路径命令 `python check_identity.py m5/run/integrated ...` 会因脚本对相对 `Path` 调用 `.as_uri()` 而抛出 `ValueError: relative path can't be expressed as a file URI`；使用绝对路径可完整复现并与提交 `result.json` 逐字节一致。属文档/复算入口小缺陷，不影响科学结果，但应在后续文档修正。
- **OBS-2（固定预知身份与动态身份缺口）**：M6-B 使用固定 pin `1cab21da…`；M6-C 只处理预知末组 `10c490ba…` 和固定索引 `93085594…`，并使用固定提交标记格式。动态新组通用身份、防回滚的持久承诺、活动尾并发推进与回收尚未实现/验证；`REBUILD_AFTER_DEDUP` 只是清理后本地缓存原始数据的确定性重建，不是新自然运行或通用身份证明。
- **OBS-3（故障/并发/掉电范围）**：负例覆盖进程 SIGKILL、实际内核租约破坏、写打开阻塞、路径替换/篡改/缺件等本地故障，但未覆盖真实掉电、任意并发、跨主机/网络文件系统、恶意外部管理者回滚、任意目录重命名攻击等；持久化与检查仍依赖本地 Linux 文件系统语义。
- **OBS-4（资源上限）**：M6-A/B/C 仍为有界域验证：8 组、2432 逻辑对象、pack_bytes 229,424,058 B、观察原件 228,699,533 B、源 4614 文件；组数量随 U/272 线性增长，索引/快照/元数据也随历史增长，未证明任意 N O(1) 或长程资源恒定。原 M5 运行时 2432 租约未接入新读路径，M6-B/C 的 FD/租约降低不等于整机守卫升级。
- **OBS-5（同步与交付口径）**：此前误传入 Git 的重复 ZIP/派生组/依赖 ZIP/前缀副本已由 `ef9066f` 撤回（Git 历史仍保留旧 blob，不重写历史）；当前远端保留 A 文档、必要源码、少量缺失日志/索引以及离线包在 `local-archive`。后续复算应从已核验原始树与离线依赖重建，不应把派生组文件当作原始科学数据。
- **OBS-6（权限与授权边界）**：本轮全程无新增 machine advance、无权威写入；原 M5 仍为唯一正式权威，9a 有界、9b/10 与 I1/I2 未过；不授权自然续算、动态组新实现、扩窗、冻结物理修改、CI/部署或部署。

## 5. 正式裁决

- **M6-A 集约存储构造**：PASS（D 独立重建 catalog/8 组字节 `8/8` 一致、2432 逻辑对象/2176 观察/2176 单元/128 段/4480 回执/源不变/10 负例均复现）。
- **M6-B 固定边界权威读路径与安装**：PASS（D 独立复跑 full verify、六项 faults、两次 crash 安装切点、`-O` 拒绝均符合报告；旧账本与终点保持，0 advance）。
- **M6-C 已确认末组发布与回收**：PASS（正常/切点/负例/半回收独立复跑，5 次 SIGKILL 4 类切点、4 负例与终态 8 租约 FD64/0 散件均复现；仅固定已确认组，不延伸到动态新组）。
- **动态身份反例与约束**：PASS（反例输出逐字节复现；逻辑认证不足以唯一约束原始 gzip/pack 字节，未来动态组必须增加可信持久字节承诺；本轮不将反事实写入真实目录或宣称成功绕过既有守卫）。
- **阻断性缺陷：无。**（仅 OBS-1 文档相对路径问题等非阻断项。）

**结论**：D 对 M6-A/B/C 的固定边界集约存储、读取安装、已确认末组发布/回收及动态身份反证给予 **LIMITED ACCEPTANCE（限域独立复审通过）**。该结论不等于 M5 权威被替换，不授权动态新组身份实现、活动尾/持续运行、下一 16 拍/272 单元机器推进或任何扩窗/部署；下一阶段须由 A 另行冻结协议并取得授权后再执行。9a 有界，9b/10 与 I1/I2 未过，冻结物理、CI/部署暂停。以上 OBS 作为后续工程与登记修正项，不构成本轮阻断。
