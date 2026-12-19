# D09 I08 自然计算协议冻结与启动差异裁决（零自然拍）

A（科研经理），2026-12-19。本文件是 A 对实际启动差异、原始根/词带身份、预算/终点/观察/恢复/停止规则的另行核验裁决，并冻结该次自然计算协议；不是 D 独立审计，不是执行授权，不启动自然单元。

## 结论与当前状态

**A 完成启动差异核验并冻结自然协议；冻结候选实现当前仍显式阻断自然推进，故本轮零自然拍、原根零推进，执行状态 NOT_AUTHORIZED。**

- D 独立复核 `b9c730c7f78a70483ff6e81e814715c6644e4626`（`science/D09_I08_F4_RECOVERY_REVIEW/AUDIT.md`，SHA256 `dcf243eafd6293c8906ff9203eea98c82522066a4af385b1f72a85b637b6afed`）已把 F4 更新为 **PASS（限域合成）**，整体为 **PASSED（限域合成）**；前置 F4 补测包提交 `e59924061cd53a9b35e4b48be8e57692229b7538`；正式主对象为 `024353bb667f4e8095b891dfdd3602b0acfd49c2` 的 D04 整机 + 有界驻留有限历史。
- 本轮 A 只读核验确认：实际启动差异、原根/词带身份、预算/终点/观察/恢复/停止规则；全部核验 `naturalUnits=0`，未推进原根、未跑 204/145、未部署、未改冻结物理/候选/旧证据。
- 冻结候选实现仍在三处阻断自然推进：`long/bridge.js:43` 的 `A(!natural,'WAIT_D')`；`long/ledger.py:98` 的 `advance` 断言 `self.mode=='fixture' and self.index<self.limit`；`metered/worker.js:16` 的 `A(index<=4352)`。因此自然执行必须等待另行冻结的派生自然运行器、独立 D 审计及 A 正式授权，当前不启动任何自然单元，原根维持 `86926d72…` 零推进。
- M5 仍是唯一正式权威；9a 仅保留有界合成证据；9b/10 未通过。

## 实际启动差异裁决

旧 D04 根与整机新根共用同一 479 字节规范状态（SHA256 `5e1961e024929161750233df570891f879dd711ba21df3724894bf3b723b4304`），但根表示与身份不同。旧根只作为历史/基线关系，**不是**本次自然启动根。

| 项 | 旧 D04 根 | 整机自然启动根 |
|---|---|---|
| 路径/文件 SHA256 | `unified/candidate/d04_origin_root.json` = `a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636` | `long/origin.json` = `1b2d796ad71c8c41c853bf10517dc5960c9cf271fea2dfa8612af8b56dd043a0` |
| 表示与摘要 | 封存 JSON + base64 479 字节态；摘要即文件 SHA | 2079 字节二进制检查点；根摘要 `86926d72c434fb5a4b561583eb585027e05554fc067ef7c5e22a61cfcb5a1d13` |
| engine | `268a448263b85f8d73541653824f50b371a14f4360fbbb8992aa24319a408cc0` | 运行身份 engine `10c503609a61ca57a58d0f824d6472551289b343586d01a0bea3e8bd755459e0` |
| journal | `6afba19e4a508d450eeea187ca006f517c39ee4e5dc753170b48d1a05bccdb00` | `2cf7519b616f237f00b17b1f22b85324e070682676d48990fa2ebdbd698dfc35`（`long/bridge.js` SHA256） |
| run | `D04-origin-200-v1` | `I08-origin-v1` |
| 词带 | `85d4f67d…` | 同一 `85d4f67d…`（未改） |

- 新根 2079 字节布局：64 字节头（前 32 字节为 `resident_history/machine.js` 的 SHA256 `c21372a96d111d01d169c5c4db7f62de46b9aa43527e1508687fcf2e996815f7` 的十六进制解码，后 32 字节为词带 SHA256 `85d4f67d…`）+ 479 字节 D04 规范状态 + 3×512 字节驻留历史；初始历史仅槽 0 字节 0 = 1，其余全零。
- 运行身份 engine `10c503…` 的计算式为 `sha256(machine.js 的 SHA256 十六进制 ASCII || metered/engine.js || metered/rom.js)`；它用于 `schedule.json`/`admission.json` 的运行身份，不等于检查点头中的 machine 哈希。
- 初始状态：tick=0、u=a=v=0、全局字段全零；槽 0 `slot_epoch=1,status=2(LIVE)`、pc/指针/寄存器/关系/出生拍全零、92 格非空（原 48 格 + 44 实际零）；槽 1/2 `slot_epoch=0,status=0`、92 格全空。

## 原始根与词带身份

- 原始根：`86926d72c434fb5a4b561583eb585027e05554fc067ef7c5e22a61cfcb5a1d13`（2079 字节）；`long/schedule.json`（SHA `509659e4…`）、`long/origin.json`、`resident_history/origin.json`（SHA `54a1d595…`）、`metered/admission.json`（SHA `b2b832d0…`）一致绑定；`long/result.json` 记录原根空态 `u=a=v=0`、unit/archive `0574eb1c510e2a7a169b1b860564ce9f74674bb74d5841918e9fb9aceafbecbb`。
- 原词带：`unified/candidate/d04_origin_tape.le21.gz`（SHA `cdee7601150cea51c5c996023358e69bcc61d29b44c791420303b0a86c24a5cd`）解压 205,464 字节、SHA `85d4f67ddd1a48f326b8fd38b3c4855cac41b8ca210f4bd9966347f3cf13cc11`；68,488 个 3 字节小端 21 位标量、25 个不同值、最小 65、最大 128512、无 ABSENT、全部为合法 Unicode 标量。
- 合成夹具 `long/fixture.json`（SHA `591586ca…`）：run `I08-fixture-v1`、tape `e5d5a5a0…`、root `e823e277…`，是合成合成状态，不得当自然原根、不得拼接或按夹具/UID 定向改字。

## 预算、终点与归档分段

- 正常窗：68,488 拍 × 每完整拍 17 单元 = **1,164,296 单元**；调度索引 `indexOf(t,p,s) = 17t + (p===0 ? 1 : p===6 ? 17 : 2+3(p-1)+s)`，`t=0..68487`，`p=0..6`，每拍各相位槽数 `1/3/3/3/3/3/1`。已逐项核对 1..1,164,296 连续无缺。
- 另计 **1 次 EOF 准入**：物理窗总计 **1,164,297 单元**（索引 1,164,297）。EOF 是词带耗尽后的物理终止边界；不得把宿主/资源错误当 EOF，不得自动补词、延长或重开。
- 模型预算/信用口径沿用送审证据（活动 ISA 固定 4096、AGE 128、active 4096 / p=3 128 等）；C=3、TTL=40000 不变；不延长、不重试失败运行、不重新选输入。
- **分段政策裁决**：自然协议采用已审整机实现 `long/ledger.py` 的 `B=272` 单元（16 拍）分段：正常窗 = 4,280 满段 + 136 尾单元；含 EOF 时尾单元 137。`D04_VERSION_ARCHIVE`/`D05_INTERFACE` 设计备忘中的 4352 单元/段（256 拍/268 段/1,164,297 单元）仅作外部设计政策参照，**不是**本次自然运行分段政策；若改用须另立协议修订与审计。
- 外部接收政策上界（每单元 16 KiB、每段 71,303,168 raw bytes、全带 19,075,842,048 raw bytes 仅是设计参考估算）不当作物理记录上界；执行前必须对实际宿主做 RAM/磁盘/时间/双份与重建峰值预检，超限即停止并保留原件，不作为机器 EOF。

## 观察、恢复与停止规则

- **观察**：每单元必须保留完整规范前后态（三槽 epoch/status、全部材料格、完整打包状态）、事件、费用/回执、哈希链及确认；观察器身份 `I08-required-events-slots-receipt-v1`，实际观察体绑定冻结 `metered/worker.js`（SHA `e07edb3b…`）。缺观察或冲突时停止新计算、保留 U 与原始字节、标 `OBSERVATION_INCOMPLETE`；观察不回流运行时；派生观察须标 `REPLAY_DERIVED`，不得冒充实时原件。
- **恢复**：冷开/恢复按根与身份、归档前缀 1..A、未确认尾部 A+1..U 逐单元重验并核对观察覆盖；拒绝缺失/损坏/截断归档、错 epoch、stale/alternate/conflict/locked、未确认 archive/reclaim、overlap、来源不匹配、双写者；重复确认幂等；恢复不推进机器状态、不制造 EOF；`.pending-*`/`.tmp-*` 非规范临时文件按显式清理/隔离规则处理，已确认原始字节不改。
- **显式边界**（沿用 D F4 复核）：真实掉电/设备重排/撕裂扇区/文件系统日志语义（I1）未建模；真实挂载级 ENOSPC/EROFS 未实测（仅 syscall/路径错误注入）；多主机/网络文件系统/协议外并发写者不在范围；不可信检查点只可在外部可信摘要前提下接受（检查点绑定 engine/tape/摘要，不绑定 run 身份，跨 run 重放保护由接受方账本/manifest 承担）；冻结 M5 密字 `recover()/prepare()` 硬编码 1217/1215，未在 4352 下适配/测试，整机恢复路径为 `long/ledger.py`；生产级长程吞吐与部署未认证。
- **停止规则**：身份/根/词带/engine/journal 不符、确认或观察缺失/冲突、归档/链/观察校验失败、资源上限/权威不可用/存储 ENOSPC/EROFS/部分写、双写者、违反冻结协议或候选合同，均立即停止并保全原件，不重试、不续跑、不换词带、不造 EOF；仅机器/账本确认的 EOF、非法输入、游标/TTL/成本上限才算物理终止码。

## 端口标记回退与分账

- 端口标记规则（两标记字均为 `0022` 且 `op∈{1,2,3,5}` 选经典 M5 端口核心，否则选统一候选核心）沿用 F4 登记的有界兼容岛接受决定 `F4-PORT-FALLBACK-BOUNDED-ACCEPTANCE`：合成网格 2376/2376 个触发例均与统一候选不同（0 相等），19008 个未触发例选择并匹配统一候选。未来自然运行必须统计标记触发次数并单独报告触发相关科学效应，不声称等价或长程多端口生产贡献。
- 逐代分开记账：材料填入、同值历史贡献、交付、后继实际消费，不得互替；禁止接旧场、拼接投影、向运行时注入历史账本、按夹具/UID 定向改字、修改冻结物理/候选/主证据/旧记录，禁止部署/CI。

## 自然执行门（未开启）

任何自然单元运行前必须依次满足：① 另行冻结派生自然运行器（保持本协议身份/根/词带/engine/journal/分段/观察/恢复/停止规则）；② 该运行器经独立 D 审计；③ A 在真实宿主资源预检与身份读回后另行签发执行授权。在此之前本轮零自然拍、原根零推进、`execution: NOT_AUTHORIZED`。

## 核验与复算

只读核验脚本 `startup_verify.py`（仅标准库、无动态执行、不写仓库）输出 `startup_verified.json`：`all_cross_checks_pass: true`，72 项检查，`naturalUnits: 0`。运行：

```sh
python3 -B artifacts/D09_I08_ORIGIN144_NATURAL_PREREG/startup_verify.py
```

本目录文件：`PROTOCOL.md`、`RESULT.md`、`protocol.json`、`startup_verify.py`、`startup_verified.json`、`SHA256SUMS`。
