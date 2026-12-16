# A · M3 长历史增量认证、观察证据及有界运行时同域工程结果（经理实测，待D复审）

输入 `9b6d4f7b12428ff45bb0d3935b9072f43e25234a`（D 正式独立收口审计已 push 回读身份），协议 [PROTOCOL.md](PROTOCOL.md)。M2/M2-T/M2-T2 按 D 限定接受继承；本轮在固定 M1 合成 68-unit 同域执行 M3 第一工程构造，未改 U1/D04 物理、观察器、旧 journal 格式、权威 SQLite 事务或旧协调器；无自然运行、无扩窗、无 I1/I2 验收、无部署/CI。科学阶段不变（9a 有界，9b/10 未通过）。经理结果不代替独立 D 复审。

## 结论

固定同域第一工程验收 1–4 均通过：原 227 操作驱动与原 `verify.py` 得到与 M1/M2 相同的 `verified.json`（SHA `91b0f45f651bbe0a1e6473805e93cb404a9a617968eee9236f69132f9f53e899`）；正常推进仅 1 次完整历史扫描（对照 M2 442 次），`l.observation` 调用 68 次（对照 15249 次），观察内容真实读取/哈希分项计量；重启仍完整认证 1..U 及合法未确认尾；活动窗口有可执行断言并在 17/34/51/68 记录峰值；真实租约破坏/原件替换、缓存或压缩源失效、冲突、资源超限、尾恢复与后继均有负例或实测，无阻断性失败。持久历史、压缩档案、观察原件与 O(U) 元数据仍随历史增长，不宣称任意 N 有界或长期窗口已授权；D 独立复审后由 A 裁决是否进入真正更长窗口。

## 1. 同域等价（验收 1）

- 68/68 原 unit 与观察逐字节一致；4 段解压原件一致（`b499ac34…` / `2ee0fb5a…` / `182dc9bf…` / `2a5b765e…`）；完整检查点、SQLite 全表（runs 1 / units 69 / archives 5 / obs 68 / requests 140 / issued 68 / conflicts 0）、事件/关联/矩阵三 CSV 与原 `verify.py` 检查一致；227 操作、140 回执、最终水位 `(u=68,a=68,v=140)` 一致；`db_storage_equal=false` 如实保留。
- 新 unit 仍由固定 `observe.js`（SHA `f46f613b…`）原 `traced` 生成，M3 未改其格式或身份；权威确认仍走原事务；最终显式 `history()` 断言与 M1 plain 相等。

## 2. 分项成本与实测（验收 2，正常推进一臂 68 次真实 advance）

同宿主参考（Python 3.13.5，Node v26.13.0，12 CPU）：M2 常驻参照臂仅用于同宿主公平相对耗时，不是重复 M2 科研。历史 M2 记录（Node v22.16.0，13.394 s）不与本轮直接比较。

| 项目 | M2 参照（同宿主） | M3 StreamingResident |
|---|---:|---:|
| 墙钟秒 | 26.086 | 9.454（相对 2.760×，下降 63.76%） |
| 完整历史扫描调用 | 442 | 1（仅最终等价断言；68 行 / 116,704 B） |
| `l.observation` 调用 | 15,249 | 68（68 行 / 68 哈希 / 10,552,742 B） |
| 确认观察密封读 | — | 67 次 / 67 哈希 / 10,549,273 B |
| 旧前缀观察重读（负例恢复触发） | 每次 inspect 全前缀 | 1 次 / 3,497 B |
| 新/当前观察认证 | 136 次 authenticate | 136 次 / 136 读 / 136 哈希 / 21,105,484 B |
| 观察认证临时 gz | — | 136 写 / 4,131,858 B（峰值单件 246,361 B） |
| 密封元数据检查 / DB 版本检查 | — | 16,387 / 441（0 次变更） |
| spool 活动窗口读取 | — | 3,946 行 / 6,717,352 B（441 次采样） |
| `l.original` 读取 | — | 204 次 / 350,112 B |
| `l.segment` 调用（原守卫） | — | 12 次 / 204 行 / 38,364 压缩 B |
| 归档体密封读 | — | 4 次 / 12,788 压缩 B / 116,704 解压 B |
| 原子确认 | 140 | 140（confirm 1.750 s） |
| worker advance | 188 rows / 6 starts | 68 次（core 0.885 s / side 1.597 s / wall 2.518 s） |

总计：inspect 435 次 / 7.236 s，authenticate 3.001 s，confirm 1.750 s，worker 68 次 advance。M2 的 442 history / 15249 observation 结构计数未减少前被 M3 以增量认证和流式归档替代；每次推进仍实查权威根、水位、issued、活动 spool 与必需观察/守卫，未减弱原守卫。元数据检查仍为每次 inspect O(U)（`F_GETLEASE` + `stat dev/ino/size`），不是内容读取等价，也不单独作为任意篡改证明。

重启/恢复（与正常推进分账）：7 次完整认证（初始 u=0；重开 u=17 两次，其中一次因观察租约破坏触发 seal_invalidation 并如实报缺 1 个观察；u=17 带未确认尾重演 1 次；u=34、51、68），历史 204 行 / 353,967 B，确认观察 203 次读/哈希 / 36,848,365 B（1 缺失来自原负例），归档体 12 次 / 39,115 压缩 B，worker spawn 7 次（1.086 s）/ init 7 次（含尾重演 1）/ validate 12 批 204 行，full_auth 合计 1.635 s。

## 3. 有界活动窗口与持久增长分账（验收 3）

可执行断言（违反即 fail-closed）：活动段跨度 `u-a<=17`、归档跨度 `<=17`、pack/confirm 预检 `i-a<=17`；活动 spool 文件 `<=18`（峰值 17）且字节 `<=1,179,648`（峰值 29,731 B，归档后为 0）；stage `<=4,325,376` B（峰值 194,208 B）、active 临时 `<=4,259,840` B（峰值 192,088 B）、stage+active 合计 `<=4,325,376` B；worker validate 批 `<=17` 行、request `<=` 实测最大 40,090 B；driver 与 worker RSS `<=262,144 KiB`（实测峰值 49,976 / 136,176 KiB）。认证观察原始峰值 1,267,865 B，worker checkpoint 1,091 B，尾 1,605 B。

| 真实边界 | 归档段/解压/压缩 B | DB B | 观察文件/B | 密封文件/字节 | 快照索引 B | worker RSS KiB | driver RSS KiB |
|---|---:|---:|---:|---:|---:|---:|---:|
| 17 | 1 / 29,731 / 3,265 | 61,440 | 17 / 3,426,825 | 19 / 3,430,604 | 2,534 | 84,624 | 49,976 |
| 34 | 2 / 59,449 / 6,647 | 102,400 | 34 / 6,905,707 | 38 / 6,913,383 | 5,054 | 87,480 | 49,976 |
| 51 | 3 / 88,621 / 9,885 | 122,880 | 51 / 9,112,938 | 57 / 9,124,367 | 7,574 | 87,976 | 49,976 |
| 68 | 4 / 116,704 / 12,788 | 155,648 | 68 / 10,552,742 | 76 / 10,567,589 | 10,094 | 87,776 | 49,976 |

四点实测不替代任意 N 证明：压缩档案、观察原件、DB、快照映射及密封 fd 元数据仍随确认历史增长（O(U)）；这些持久增长如实报告，不宣称档案有界。活动段上限与流式窗口在固定负载常数下由可执行断言强制，超过 256 MiB 运行时硬界将拒绝而非静默增长。无唯一观察原件删除；归档回收只由原权威 `reclaim` 在确认后处理 spool 副本，归档与观察原件保留且被只读租约密封。

## 4. M3-A 认证分离与真实失效负例（验收 4）

- 存储接口 `store.py`：密封件 `O_RDONLY|O_NOFOLLOW` 打开、`F_SETLEASE/F_RDLCK` 持有读租约、读取并哈希一次后按 fd/dev/ino/哈希/大小绑定；每次检查核对断租计数、`F_GETLEASE==F_RDLCK`、路径 dev/ino/size，任一不符即整链重新认证；原件被写打开会由内核打断租约并触发 SIGIO。实测子进程非阻塞写打开 errno 11（EAGAIN）、父进程 SIGIO +1、`F_GETLEASE=F_UNLCK`，下次检查 reason=`seal_invalidation` 触发新 full_auth。仅靠 mtime/size/缓存摘要未被用来宣布等价。
- 完成臂副本负例全部拒绝或锁定：worker 被 SIGKILL 后重开（同 token，新 pid，68 行）；根篡改；观察缺失/篡改 → `OBSERVATION_INCOMPLETE`；归档截断/缺失拒绝；残留 stage → `PRESERVED_STAGE`；观察/归档租约破坏 → 真实全链重认证；观察替换 → `OBSERVATION_INCOMPLETE`；归档替换损坏 → 拒绝且可恢复；快照缓存不一致 → 拒绝；DB 外部篡改水位/issued/obs 绑定 → 拒绝或 `OBSERVATION_INCOMPLETE`；alternate 冲突 → `CONFLICT` 持久锁停且重开保持（v=141，finish 拒绝 incomplete）；资源不足 → `RESOURCE_LIMIT`。
- 固定前缀 17 + 已发布尾 18 恢复（固定单元 1..19，零新增自然单元）：`before_rename` / `after_rename` / `after_fsync` 三切点均重启保留原阶段、重演 1 次、水位保持 `(17,17,35)`，确认 18 后 `(18,17,37)`，回执与原 M2-T2 逐项一致（unit18 `2a3c39d5…`、obs18 `34f82b20…`、side gz `32e81268…`、confirm18 `4388a52f…`、observe18 `62ec8be3…`）；`after_fsync` 臂实际推进后继单元 19 并确认/观察至 `(19,17,39)`，unit19 `b4db99c3…`、obs19 `8bd13902…`、confirm19 `6eae05fe…`、observe19 `fd50764d…`；worker head 篡改在推进前拒绝。缺前序观察、损坏阶段观察 gz、损坏归档三个负例均在 rename 前拒绝且阶段不变。

## 5. 交付、合法性与边界

程序与原始输出：`engineering/d09/m3/{m3.py,store.py,stream_worker.js,benchmark_m3.py,faults_m3.py}`；`artifacts/D09_M3/{result.json,faults.json,RESULT.md,REPRODUCE.md,SHA256SUMS}`；`artifacts/D09_M3/raw/{m3_measured.json,m3_profile.json,m3_verified.json,benchmark_summary.json,faults.json,SHA256SUMS}`。复算见 [REPRODUCE.md](REPRODUCE.md)。

适用边界与信任假设：仅固定 M1 合成 68-unit 同域；可信独占本地目录与本地 SQLite 权威；Linux 本地文件系统读租约语义；密码学 SHA-256；无独立设备、无真实断电证明、无任意前缀/任意 N/并发故障组合证明；SIGKILL 是进程杀而非掉电；`recovered-stage-000000000018` 保留故障原件未删除；计时仅同宿主参考，不作固定倍数承诺。D 独立复审未完成，未授权更长窗口、自然运行、物理/观察器改动或 I1/I2 验收。
