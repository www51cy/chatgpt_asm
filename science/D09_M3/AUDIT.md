# D · 独立科学审计员｜M3 第一工程构造与同域认证结果（正式独立复审）

审计日：2026-12-16。审计对象：`bd577dd784499ca547ff2878a06c4aebbb222e38`（`engineering/e1-e2-u1-matrix-contract`，M3 交付提交）。协议：`artifacts/D09_M3/PROTOCOL.md`（SHA256 `742131f0aa09e6ee9ee57965e0450d81bd7b8fe0c39137445266671fab13f314`，含 A 预授权边界）。继承：`science/D09_M2/AUDIT.md`（`df0dd06e…`）限域接受、M1 固定 fixture `artifacts/D09_MULTITICK/`、M2/M2-T/M2-T2 工程证据；原 `verified.json` 固定 SHA `91b0f45f651bbe0a1e6473805e93cb404a9a617968eee9236f69132f9f53e899`。

## 一句结论

在固定 M1 合成 68-unit 同域范围内，**未发现阻断性缺陷**；M3 第一工程构造的验收 1–4 有独立复算与源码证据支撑，验收 5 的交付与独立复审已齐备。本裁决为**限域独立复审通过（LIMITED ACCEPTANCE）**：只覆盖 M3 协议所述同域合成范围，**不**构成自然运行、更长窗口、扩窗、U1/D04 物理或观察器修改、I1/I2 正式验收、部署或 CI 授权，也不改变科学阶段（9a 有界，9b/10 未通过）。是否进入真正更长窗口由 A 依据协议第 5 条裁决。D 未修改 CURRENT、M1/M2/M3 原产物或源码。

## 1. 身份绑定与原件完整性（D 独立核验）

- 交付 HEAD `bd577dd…`；工作树与提交清单一致。
- `sha256sum -c` 全部通过：`artifacts/D09_M3/SHA256SUMS`、`artifacts/D09_M3/raw/SHA256SUMS`（含 `m3_verified.json`=`91b0f45f…`、`m3_measured.json`=`4970efdd…`、`m3_profile.json`=`85d8cc97…`、`benchmark_summary.json`=`0ea01ea6…`、`faults.json`=`bbb7f9b8…`）、`artifacts/D09_MULTITICK/SHA256SUMS`。
- 关键源码 SHA 与 `result.json`/清单一致：`m3.py` `2a266a30…`、`store.py` `39d8d3e5…`、`stream_worker.js` `9c15eb42…`、`benchmark_m3.py` `30e87d99…`、`faults_m3.py` `2dec1406…`；复用的 `observe.js` `f46f613b…`、`authority.py` `b7a63dde…`、`controller.py` `64f29e4a…`、`multi/run.py` `2b0efe3e…`、`m2/verify.py` `f4412dd3…`。
- `git diff --stat 9b6d4f7b… bd577dd -- engineering/d09/multi engineering/d09/authority.py engineering/d09/observe.js engineering/d09/m2 artifacts/D09_MULTITICK artifacts/D09_M2 science/D09_M2 artifacts/D09_M3/PROTOCOL.md` 为空（DIFF_RC=0）：旧物理、观察器、旧 journal/事务、M1/M2 原件与协议均未被改动。

## 2. 独立复算（D 在全新目录 `/tmp/d09_m3_d_audit` 实际运行）

1. **同域正常推进**：`python3 -B engineering/d09/m3/benchmark_m3.py /tmp/d09_m3_d_audit --m2-reference`，RC=0；原 227 操作驱动与原 `m2/verify.py` 运行成功，新生成 `verified.json` SHA256 逐字节等于 `91b0f45f…`，且与提交 `raw/m3_verified.json` 字节相同。
   - 本轮 M3 墙钟 9.507 s、driver 峰值 50,124 KiB（提交记录 9.454 s / 49,976 KiB），同宿主 M2 常驻参照臂 26.232 s（提交 26.086 s）；M2 结构计数一致：`history 442 / observation 15249 / authenticate 136 / confirm 140`，worker calls 445 / starts 6 / rows 188 / tails 1，operations 227。计时与 RSS 为宿主波动，不将提交倍率当作承诺。
   - 与提交 `m3_profile.json` 逐字段对比：常量、`stats.normal`、`stats.restart`、`worker_calls` 数量、`full_auths` 7 次原因序列（`initialize×6 + seal_invalidation×1`）、`boundaries` 的确定性字段、`measured.json` 的 `plain/final/log` 全部一致；仅计时、RSS、`observed` 的逐次计时对与含路径长度的 `sealed_metadata_index_bytes` 不同。
2. **故障负例**：`python3 -B engineering/d09/m3/faults_m3.py /tmp/d09_m3_d_audit`，RC=0；将随机临时目录名归一化后，新生成 `faults.json` 与提交 `artifacts/D09_M3/faults.json` 整体相等。覆盖：worker SIGKILL 后重开（68 行）、真实观察/归档租约破坏（子进程写打开 errno 11 EAGAIN、父进程 SIGIO +1、`F_GETLEASE=F_UNLCK`、下次检查 reason=`seal_invalidation` 触发新 full_auth）、观察/归档替换与损坏拒绝、快照不一致拒绝、DB 水位/issued/obs 绑定篡改拒绝、冲突锁停持久（v=141，finish 拒绝）、资源超限 `RESOURCE_LIMIT`、残留 stage `PRESERVED_STAGE`；固定前缀 17+已发布尾 18 的 `before_rename/after_rename/after_fsync` 三切点恢复水位 `(17,17,35)`、确认 18 后 `(18,17,37)`，回执与 M2-T2 一致（unit18 `2a3c39d5…`、obs18 `34f82b20…`、side gz `32e81268…`、confirm18 `4388a52f…`、observe18 `62ec8be3…`）；`after_fsync` 臂实际推进后继 19 并确认/观察至 `(19,17,39)`（unit19 `b4db99c3…`、obs19 `8bd13902…`、confirm19 `6eae05fe…`、observe19 `fd50764d…`）；缺前序观察/损坏阶段观察 gz/损坏归档三个负例在 rename 前拒绝且阶段不变。

## 3. 源码审查要点（独立于报告的判断）

- **M3-A（认证分离与不变性）**：`store.py` 以 `O_RDONLY|O_NOFOLLOW`、`F_SETLEASE/F_RDLCK` 持有读租约，读取哈希一次后绑定 fd/dev/ino/哈希/大小；每次检查断租计数、`F_GETLEASE==F_RDLCK` 与路径 `stat`。真实写打开会由内核打断租约并置 `F_UNLCK`/SIGIO，触发整链重新认证，而非依赖 mtime/size/缓存摘要宣布等价。`m3.py` 保留原 `Ledger`、单写者事务、根校验、issued pin、水位与前缀链；正常推进仍实查活动 spool 与必需观察/守卫，观察认证 136 次与原 136 次 `authenticate` 同数，未削弱原守卫。重启走完整认证与尾重演。
- **M3-B（有界窗口与持久增长分账）**：`WIDTH=17`、`STREAM_BATCH=17`、`MAX_SIDE=4194304`、`SIDE_GZ_BOUND=4259840`、`STAGE_BOUND=4325376`、`ACTIVE_SPOOL_FILES=18`、`ACTIVE_SPOOL_BYTES=1179648`、`ACTIVE_MEM_BOUND_KIB=262144`；活动段/归档跨度为可执行断言（`u-a<=17`、`d-a<=17`、pack/confirm 预检 `i-a<=17`），活动 spool/stage/临时磁盘/RSS 超限即 fail-closed；17/34/51/68 四点记录峰值。持久 DB、压缩档案、观察原件、快照/密封 fd 元数据仍随确认历史 O(U) 增长，报告如实声明不宣称档案有界、不以四点实测替代任意 N 证明、无唯一观察原件删除。
- **M3-C（完整复原与验证）**：68/68 单元与观察、4 段解压原件（`b499ac34…`/`2ee0fb5a…`/`182dc9bf…`/`2a5b765e…`）、SQLite 全表（runs 1/units 69/archives 5/obs 68/requests 140/issued 68/conflicts 0）、事件/关联/矩阵三 CSV 与原 `verify.py` 检查一致；227 操作、140 回执、最终水位 `(u=68,a=68,v=140)` 一致；`db_storage_equal=false` 如实保留；原 `observe.js` 身份与原单元字节未改。

## 4. 非阻断观察（OBS，不影响本限域裁决）

- **OBS-1（进程强杀下的临时目录残留会计）**：若 driver 在 worker advance 期间被 SIGKILL，`writer/m3-active-*` 临时目录可能残留且不在 `_temp_inventory`/边界测量扫描范围内；固定工作负载与既有 fault 序列未触发，属于可信独占目录下的清理/会计卫生问题，不构成等价或安全阻断。进入更长窗口前建议 A 要求纳入重启清理与资源会计（属后续工程改进，不是本轮验收补缺）。
- **OBS-2（元数据检查复杂度）**：每次 `inspect` 仍做 O(U) 的 `F_GETLEASE`+`stat dev/ino/size` 检查（本轮 16,387 次元数据检查、441 次 DB 版本检查），元数据不是内容证明；安全论证来自真实租约断开+inode/哈希绑定。更长窗口下该 O(U) 成本与 256 MiB 硬界应对照实际规模评估。
- **OBS-3（持久增长边界）**：压缩档案、观察原件、DB、快照索引及密封 fd 元数据均 O(U) 增长；活动窗口有界由固定常数与可执行断言强制，但不存在任意 N 有界证明，也不宣称长期运行空间恒定。
- **OBS-4（脚本细节）**：`benchmark_m3.py` 写入 profile 的 `observed_advances` 实为 68 个计时对列表（`result.json` 用 `observed_advances_count` 正确表示）；`faults_m3.py` 存在一处被随后覆盖的 `paths` 死赋值；`faults.json` 中少量错误字符串含随机临时目录名，仅导致文本非确定性。均无科学或验收语义影响。
- **OBS-5（信任与适用边界）**：仅固定 M1 合成 68-unit 同域；可信独占本地目录与本地 SQLite 权威；依赖 Linux 本地文件系统读租约与 SIGIO、SHA-256；`inspect` 对活动 spool 路径的符号链接检查依赖可信目录假设（`recover_published_tail`/`full_auth` 有显式非符号链接检查）；尾恢复只验证固定前缀 17+已发布 18+后继 19，不证明任意前缀或任意 N、并发故障组合、真实断电或 fsync 掉电语义；SIGKILL 是进程杀而非掉电；`recovered-stage-000000000018` 故障原件按设计保留；本轮计时仅同宿主参考，不作固定倍数承诺。

## 5. 正式裁决

- **阻断性缺陷：无。**
- **验收 1（同域等价）**：PASS（独立复算逐字节相符）。
- **验收 2（分项成本/守卫）**：PASS（结构计数与独立复算一致，全历史/观察重复处理严格减少，守卫未减弱，重启成本分账）。
- **验收 3（可执行界限与增长分账）**：PASS（可执行断言+四点实测+明确未证任意 N 有界/persistent O(U) 增长）。
- **验收 4（真实失效负例与尾恢复）**：PASS（真实租约破坏/替换/损坏/篡改/冲突/资源/尾三切点与后继均实测，源码层面全链重认证成立）。
- **验收 5（交付与独立复审）**：PASS（程序、命令、原始输出、清单、报告、远端提交齐备；本审计即 D 独立复审）。

**结论**：D 对 `bd577dd…` 在固定 M1 合成 68-unit 同域范围内给予 **LIMITED ACCEPTANCE（限域独立复审通过，无阻断项）**。M3 第一工程构造满足协议验收 1–5；是否进入真正更长窗口、以及任何自然运行/扩窗/物理或观察器修改/部署/CI，仍须 A 依协议另行裁决与授权，超出本审计范围。以上 OBS 为后续工程建议，不构成本轮阻断。
