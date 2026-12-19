# D09 M2 / manager_review / M2-T 独立审计（工程侧独立复算）

日期：2026-12-16；审计对象：`artifacts/D09_M2/`（M2 有限同域工程候选）、`artifacts/D09_M2/manager_review/`（在途故障补验）、`artifacts/D09_M2/tail_candidate/`（M2-T 完整发布尾隔离开关候选）及对应 `engineering/d09/m2/` 源码；审计 HEAD `fcedb0f873b739b09c56a8c5f5fd0e25d523f05b`，分支 `engineering/e1-e2-u1-matrix-contract`，Draft PR #1。本审计由工程侧独立进行，不替代 D 签批，不构成 A 裁决。零新增自然物理、零自然拍、零 Pool steps。

绑定 Blob：M2 `PROTOCOL.md` `d71ff4ae…`、`RESULT.md` `5de5aa00…`、`result.json` `a428ce8b…`、`faults.json` `ca004742…`；manager_review `RESULT.md` `1e8d1167…`、`transactions.json` `2b4adb0d…`、`publication.json` `2a42b76b…`；tail_candidate `PROTOCOL.md` `c609b850…`、`RESULT.md` `591c7048…`、`result.json` `322b2dc5…`。

## 1. 实际执行的检查（独立复算）

1. 清单与身份：`artifacts/D09_M2/{,raw/,manager_review/,tail_candidate/}SHA256SUMS` 逐项 `sha256sum -c` 全通过；M2、manager_review、M2-T 声明引用的固定提交与源码路径经 Git 树核对存在且一致；M1 证据及 M1 复审提交为 HEAD 祖先。
2. M2 基准独立重跑（本机 Node v26.13.0 / Python 3.13.5，非原记录 Node v22.16.0）：依次 `benchmark.py baseline`、`benchmark.py resident`、`verify.py`（两臂各自）与 `faults.py`，在全新临时副本执行。
   - 结构与不变量：227 操作、68 units/68 observations/4 segments、`history` 调用 442=442、`observation` 调用 15249=15249、baseline 439 worker starts /15284 rows/137 tail replay vs resident 6 starts/188 rows/1 tail replay 与原记录逐项一致。
   - 等价性：两臂 `verified.json` 的 SHA256 均为 `91b0f45f651bbe0a1e6473805e93cb404a9a617968eee9236f69132f9f53e899`，与 `result.json.verified_sha256` 字节一致；M1 表、CSV、终态 token `(u=68,a=68,v=140, unit 71a8be8d…, archive 122b69f4…, locked=false)` 与 `result.json` 一致；`db_storage_equal=false` 如实。
   - 计时：本机 baseline 124.571s vs resident 26.872s（≈4.64x）；原记录 95.576s vs 13.394s（7.1357x）。方向与结构收益一致，绝对倍率随宿主 Node 版本/计时波动下降；`timings.json.gz` 汇总与 `result.json` 数值、加速比和降幅算式一致。
   - 故障：`faults.json` 7 组故障独立重跑结果与提交件一致（worker_sigkill_reopen、root_tamper、missing_observation、observation_tamper、archive_truncated、residual_stage `PRESERVED_STAGE`、cache_disagreement、conflict_lock）。
3. manager_review 独立复跑：`check.py` 与 `publication.py` 输出分别与提交的 `transactions.json`、`publication.json` 逐字节一致。
   - 17 个真实合成 unit 首次确认+归档回收保持；6 个真实 SIGKILL 切点（confirmUnit(1)、observe(1)、confirmArchive(17) 各自 SQL 提交前/后）重开重试的完整回执与 M1 权威请求表对应回执相同、无新增 revision。
   - 3 个发布切点（issued 插入后、观察 put 成功后、spool put 成功后）均保留 inflight，权威水位 (0,0,0)，重开均为 `PRESERVED_STAGE` 且 advance/confirmUnit 拒绝。
   - 另用独立脚本直接读取 M1 `ledger.db.gz` 核对：transactions 各回执 SHA 与 token 全部匹配；publication 保留件身份与 M1 一致。
4. M2-T 独立复跑：`tail_candidate/check.py` 的三切点、9 项负例、确定性重演次数（1，重复 recover 不增）、最终水位 `(U,A,v)=(1,0,2)`、unit/obs 回执 SHA（`e1889aeb…` / `2555e832…`）、unit1 保留原件 SHA 与复开 READY 语义均与 `result.json` 一致；独立核对保留件 hash 与 M1 对应字节一致，回执 SHA 与 M1 权威请求表一致；未启动认证 worker 的负例与代码路径核对一致。
   - 代码审查：`engineering/d09/m2/tail_candidate.py` 在 `recover` 拦截区检查 root/水位/锁/stage 目录非符号链接及精确清单 `{name(i), run-i.gz}`/文件非符号链接/stage unit 与 spool tail 相等/stage gz 解压字节等于 obs raw/spool gap/issued 数量与全部 unit hash 与 issued(unit,side)/全部既有 observation/资源守卫；调用 `work(..., False, None)` 走原 journal 检查模式对已确认前缀 u 确定性重演未确认尾，再 `authenticate(b)==raw` 并核对权威未变，最后原子 rename 至 `recovered-stage-{i:012d}`（不删除）并 fsync 父目录；部分发布或不一致一律拒绝且不改权威。
5. `engineering/d09/m2/{resident.py,resident_worker.js,benchmark.py,verify.py,timed_worker.js}` 与 `design/d04_word_journal.js`、`d04_resume.js` 控制/数据流核对：与 M1 差异仅在 Resident 持久缓存；恢复权威始终来自 Ledger；Q+/端口检查与认证在发布顺序中位于 obs 之后、tail 之前。

## 2. 结论

在“M1 合成 68-unit 历史、同域串行计时的 M2 等价性/结构计数/故障路径，manager_review 六个原子切点与三个发布切点，M2-T 首单元完整发布尾认证接续及负例”这一限域内，独立复现与提交证据一致，未发现阻断性缺陷。该结论不等于：
- D 的独立签批或 A 的最终接受（原 M2 不因此正式替换为 Resident；M2-T 仍为隔离候选）；
- I1/I2 实施验收通过、进入 M3 扩大窗口或任何自然运行/部署/CI 授权；
- 长历史认证或有界存储问题已解决；
- 任何科学阶段晋升（9a 有界、9b/10 未通过不变）。

## 3. 非阻断观察

- OBS-1（复算命令可重复性）：`tail_candidate/check.py` 的 `snapshot()` 使用未排序的 `rglob('*')` 构造 `retained_files` 字典，JSON 键序依赖文件系统遍历顺序；本机三次均得到与提交件不同的键序（`m1-cycle-1.gz` 先于 `000000000001.unit`），内容语义一致，但 `… | cmp - result.json` 在本机失败。建议 check.py 对快照路径排序，或在 REPRODUCE/RESULT 将 `cmp` 改为语义比对；不影响 M2-T 安全结论。
- OBS-2（限定域，非缺陷）：M2-T 的完整尾接续仅实测 `u=0` 空确认前缀的首单元；非空确认前缀、rename/fsync 间第二次中断、锁定/水位冲突新组合、真实掉电、外部设备及长程性能未测，与 `RESULT.md` 自述边界一致。`TailResident.act` 以 `stage.exists()` 判断 inflight，若 inflight 为断链符号链接会绕过 `PRESERVED_STAGE` 拦截，但随后 advance 在 `mkdir` 处 fail-closed；在独占可信本地目录假设下属边角，不阻断。
- OBS-3（时序说明）：本机 Node v26.13.0 与原记录 v22.16.0 不同，计时倍率不可跨宿主直接比较；等价性与结构计数不受影响。

## 4. 未独立核验项（保持原边界）

- 未审计 M3、长历史认证、有界存储方案或任何自然运行；未执行真实掉电/独立设备/并发故障组合。
- 历史 M1 原始证据沿用已固定身份，本轮仅以独立复算校验其结果与引用，不升级其历史证据等级。
- 其余：零新增物理、零新自然机器运行、零 CI 状态变化。
