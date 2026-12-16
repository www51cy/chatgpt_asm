# D09 M2 正式独立收口审计（D · 独立科学审计员）

日期：2026-12-16；角色：D（独立科学审计员）；审计对象：M2、M2-T、M2-T2 及其工程侧独立复算。使用分支 `engineering/e1-e2-u1-matrix-contract`，Draft PR #1；审计时 HEAD `4cafeb28fe89f69137f3a4657d390d4a0bd7031a`。

本审计不替代 A 对科学阶段的裁决，不构成任何自然运行、扩窗、部署、CI、I1/I2 正式验收或科学阶段晋升授权。零新增自然物理、零新实验计时、零 Pool steps。

## 1. 绑定对象与继承

绑定提交（均为 HEAD 祖先，已核对存在）：

- M2：`e9c0e56fb24746319a9e617f6c699c9d22258244`
  - `artifacts/D09_M2/PROTOCOL.md` blob `d71ff4ae…`
  - `artifacts/D09_M2/result.json` blob `a428ce8b…`
  - `artifacts/D09_M2/faults.json` blob `ca004742…`
- M2 manager_review：`24dffa222e806896bceef80bfe437671b4590759`
  - `RESULT.md` `1e8d1167…`，`transactions.json` `2b4adb0d…`，`publication.json` `2a42b76b…`
- M2-T：`fcedb0f873b739b09c56a8c5f5fd0e25d523f05b`
  - `artifacts/D09_M2/tail_candidate/PROTOCOL.md` `c609b850…`
- 工程侧独立复算：`eec275d01a8db173cb3d2e23a540400fba7ede67`
  - `science/D09_M2/AUDIT_INDEPENDENT.md` `4927464b…`
- M2-T2：`90115e616d258461d80c23996404d0683f91eb2d`
  - `artifacts/D09_M2/tail_continuation/PROTOCOL.md` `8583c0e7…`
  - `artifacts/D09_M2/tail_continuation/result.json` `f318f260…`
- M3 条件协议：`4cafeb28fe89f69137f3a4657d390d4a0bd7031a`
  - `artifacts/D09_M3/PROTOCOL.md` `ef384ba5…`

本地工作树相对 HEAD 无污染；`artifacts/D09_M2/` 与 `engineering/d09/m2/` 提交内容未改。四组清单 `SHA256SUMS`（M2、raw、manager_review、tail_candidate、tail_continuation）逐项 `sha256sum -c` 通过；`raw/SHA256SUMS` 所列解压 `timings.json` 不在仓库，其身份以 `timings.json.gz`（SHA `19cbb0fb…`）解压后 `c151d3e8…` 独立核对一致。

继承工程侧独立复算 `AUDIT_INDEPENDENT.md` 的全量复跑（M2 双臂基准、verify、faults；manager_review `check.py`/`publication.py`；M2-T `check.py`）作为已充分验证的前序证据，不在 D 侧重复相同实验。D 侧仅针对证据缺口与正式收口条件实施下列独立核验。

## 2. D 侧独立核验

### 2.1 M2 性能与逐字节等价性

- 继承工程侧在全新临时副本的双臂重跑结果：68/68 units/observations、4 segments、227 操作、140 回执、`verified.json` SHA `91b0f45f651bbe0a1e6473805e93cb404a9a617968eee9236f69132f9f53e899` 两臂一致且与提交一致；结构计数 baseline 439 starts / 15284 rows / 137 tail replays 对 resident 6 starts / 188 rows / 1 tail replay，history 442=442、observation 15249=15249 与原记录一致。D 复核该结论所引真实文件与哈希，未重新执行完整 227 操作基准。
- D 对工程侧重跑留下的两个全新臂目录重新执行原始 `engineering/d09/m2/verify.py`：两臂均通过并生成相同 `verified.json`（SHA `91b0f45f…`），逐项覆盖 68 单元/观察、4 段解压内容、SQLite 全表、CSV 三件、检查点与终态 `(u=68,a=68,v=140)`；`db_storage_equal=false` 如实。
- D 独立解压并汇总 `timings.json.gz` 的 worker 列，双臂合计与提交 `result.json` 的 `worker_totals` 精确相等；记录的 7.135703x（95.576→13.394 s，Node v22.16.0）与工程复算 4.64x（124.571→26.872 s，Node v26.13.0）的加速/降幅算式一致。结论是结构性处理量下降成立；固定倍率不可跨宿主宣称。
- 故障矩阵：D 在完成的 resident 副本上重跑 `faults.py`，输出与提交 `faults.json` 逐项一致（含 `PRESERVED_STAGE`、冲突锁、篡改/缺件拒绝等）。

### 2.2 M2-T 完整发布尾恢复

- D 重新执行 `artifacts/D09_M2/tail_candidate/check.py`：三切点、9 负例、重演次数、最终水位与回执语义与提交 `result.json` 一致；原始 `cmp` 因 `snapshot()` 未排序导致 `retained_files` 键序不同（OBS-1），语义键值全等。
- D 直接以 M1 原件核对保留件：保留 `000000000001.unit` SHA `0d4278b3…` 等于 M1 unit1；保留 `m1-cycle-1.gz` SHA `e82f4e92…` 等于 M1 obs1 原始行经 Node `zlib.gzipSync(raw,{level:9})` 的字节（实际 `side()` 编码）；`confirmUnit-1`/`observe-1` 回执 SHA `e1889aeb…`/`2555e832…` 与 M1 权威 `requests` 表原行经 `authority.J` 序列化后哈希全等；终态水位 `(1,0,2)` 与 M1 根/归档锚一致。

### 2.3 M2-T2 非空历史恢复及实际后继计算

- D 重新执行 `artifacts/D09_M2/tail_continuation/check.py`：仅归一化随机临时目录路径后，整份 JSON 与提交 `result.json` 逐字节一致。三切点（before_rename / after_rename / after_fsync）均由 SIGKILL 记录原状态、重启后 `PENDING_CONFIRM`、重演=1、保留目录内容不变、水位 `(17,17,35)`，确认单元18与观察18后到 `(18,17,37)`；`after_fsync` 臂显式推进单元19、确认/观察后到 `(19,17,39)` 且 `recover` 为 `READY`；缺前序观察与损坏段两个负例均拒绝且权威/暂存不变。
- D 从 M1 权威账本与原件独立重算核对：单元18 `2a3c39d5…`、观察18原始 `34f82b20…`、暂存观察 gz `32e81268…`、单元19 `b4db99c3…`、观察19 `8bd13902…` 全部与 result 一致；前缀归档 SHA `176ae012…` 等于 M1 段 `000000000001-000000000017.jsonl.gz` 原文；`confirmUnit-18`/`observe-18`/`confirmUnit-19`/`observe-19` 回执 SHA `4388a52f…`/`62ec8be3…`/`6eae05fe…`/`fd50764d…` 与 M1 `requests` 表原回执哈希逐项全等。确认这是实际新推进单元19（非重放历史输出替代）。

### 2.4 源码与边界复核

- `resident.py` / `resident_worker.js` / `timed_worker.js` / `verify.py` / `tail_candidate.py` 与 `authority.py`、`multi/controller.py` 控制流核对：缓存与压缩源均非恢复权威；每次 `inspect` 仍读取真实根、历史、issued、观察与水位；发布顺序为 issued 插入→观察 put→`authenticate`→spool put；故障保留 inflight 不删除；`TailResident.recover_published_tail` 的根/水位/锁/非符号链接/精确清单/前后件一致/issued 绑定/前序观察/资源守卫后，以已确认检查点确定性重演尾并校验观察认证与权威不变，最后在独占锁下原位原子 rename 到 `recovered-stage-{i:012d}` 并 fsync，不删除原件。
- 信任假设与可见边界：独占可信本地目录；合成 M1 历史；进程 SIGKILL 非断电；无独立设备；无长历史/有界存储/任意非空前缀全组合/并发故障组合证明。

## 3. 阻断性缺陷

无。在“M1 合成 68-unit 历史同域性能与逐字节等价性；manager_review 原子/发布切点；M2-T 首单元完整发布尾恢复及负例；M2-T2 非空确认前缀(17)单元18发布尾恢复、fsync 后中断及单元19实际后继计算”范围内，独立核验与提交证据及继承的工程复算一致，未发现阻断性缺陷。

## 4. 非阻断问题与证据边界

- OBS-1：`tail_candidate/check.py` 的 `snapshot()` 使用未排序 `rglob`，JSON 键序随文件系统变化，导致该主机上 `cmp` 逐字节比较失败；语义等值，`tail_continuation` 已排序修复。建议后续在记录中明确语义比对，不影响安全结论。
- OBS-2：`tail_continuation/result.json` 的 `missing_prior_observation.rejected` 含随机临时目录路径；复现比较须仅归一化该路径，已由 PROTOCOL/RESULT 说明，无实质偏差。
- OBS-3：D05 §6.4 文字“复制到独立恢复目录”在 M2-T/T2 中实现为 writer 树内原位原子 rename 为保留目录，未删除原件，符合保留证据与原子性目的；属对详细设计文字的实现解释，限制仍为独占可信本地目录。
- OBS-4：D05 §8.1/§9 的字面表名/接口（`*_history`、`confirmObservation/getObservation`、多 part）与实现的有界账本表、`unit`/`obs` 操作及单 part `all` 存在简化差异；属已冻结有界模型的实现表述差异，不构成安全缺陷，但详细设计文本未同步实现。
- OBS-5：M2-T/T2 仅覆盖固定 M1 单元（T：单元1；T2：前缀17+单元18/19），非任意前缀、非真实掉电、非独立设备、非并发故障组合，也未建立长历史认证或有界存储性质；这些正是 M3-A/B/C 待解问题。
- OBS-6：`TailResident.act` 以 `stage.exists()` 判断 inflight，断链符号链接会绕过该拦截；随后 `advance` 在 `mkdir` 处 fail-closed，在独占可信目录假设下属边角，不阻断。
- OBS-7：两个宿主 Node 版本不同，计时倍率不可直接互比；结构性计数与逐字节等价性不受影响。

## 5. 正式裁决与 M3 交接

**D 正式限定接受（LIMITED ACCEPTANCE）**：M2、M2-T、M2-T2 在上述绑定身份与本审计限域内无阻断性缺陷，达到进入 M3 的工程前置条件；`db_storage_equal=false`、OBS-1..7 与全部证据边界保留登记，不得据此宣称完整生产部署、I1/I2 验收、长历史有界或科学阶段晋升（9a 有界，9b/10 仍未通过）。

本裁决同时满足 `artifacts/D09_M3/PROTOCOL.md` 的 D 绑定/限定接受条件：在受审身份不变的前提下，按该协议与委方指令，M3 第一工程构造及固定同域 68-unit 计算即触发既有条件预授权，直接交接工程执行，不需等待 A 重复授权。M3 必须落实 M3-A（增量认证与守卫不弱化及失效证据）、M3-B（活动窗口有界与归档分账、不删除唯一原件）与 M3-C（原历史逐字节复原及原 verify/evidence 校验），遵守预注册接受条件 1–5；若出现阻断项、受审对象或信任假设改变、需扩窗/改物理/自然运行，停回 A 裁决。
