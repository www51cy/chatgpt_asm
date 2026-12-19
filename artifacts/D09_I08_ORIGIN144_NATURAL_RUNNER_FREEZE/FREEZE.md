# D09 I08 派生自然运行器冻结（零自然拍，待独立 D 审计）

A（科研经理），2026-12-19。本包按已冻结自然协议（`artifacts/D09_I08_ORIGIN144_NATURAL_PREREG/PROTOCOL.md`、`protocol.json` SHA256 `312b07ffcb4a16e266652acbb7f862edccd3d7142298b23d45968965cd432f75`）冻结**派生自然运行器**及其启动核验，供独立 D 审计；本文件不是 D 审计结论，不是执行授权，不启动任何自然单元。

## 结论与当前状态

**派生自然运行器已冻结（`FROZEN_PENDING_INDEPENDENT_D_AUDIT` / `UNAUDITED`），保持协议身份、原根、词带、engine、journal、分段、观察、恢复与停止规则；本轮零自然拍、原根零推进、`execution: NOT_AUTHORIZED`。自然执行须依次等待：② 独立 D 审计该运行器；③ A 在真实宿主资源预检与身份读回后另行签发执行授权；在此之前不得运行任何自然单元。**

- 冻结协议基于 D 独立复核 `b9c730c7f78a70483ff6e81e814715c6644e4626`（F4 更新为 PASS 限域合成、整机 PASSED 限域合成）及 A 预注册启动核验 `startup_verified.json`（72 项检查、`naturalUnits: 0`）。
- 派生运行器只做最小补丁以解除冻结候选的三处自然阻断，不改变任何动力学、观察器、账本归档/恢复语义、身份或原值。
- 本包所有校验均为只读或临时目录合成夹具（合成单元 4352，非自然数据），见 `verify_freeze.py` → `verified.json`。

## 冻结文件

| 文件 | 作用 | SHA256 |
|---|---|---|
| `derived_bridge.source.js` | 冻结 `long/bridge.js` + 3 处精确补丁的派生源码（编译时仍以冻结路径 `long/bridge.js` 为模块文件名，保持 `__dirname`、相对 require 与 journal 身份） | `30571af8429e9e798f50e8bae52bf6499a22e091ccfc9ab9664963d2ba4c8cd5` |
| `derived_bridge_entry.js` | 派生桥入口：先核对冻结桥 SHA `2cf7519b…` 与派生源码 SHA `30571af8…`，再以冻结文件名为模块路径编译派生源码 | 见 `freeze.json` |
| `derived_ledger.source.py` | 冻结 `long/ledger.py` + 3 处精确补丁的派生账本（`__file__` 固定为冻结 `long/ledger.py` 路径） | `55c0c93e797a97dca916513b92613678a53153306bfa1fb4934a5b5072be9de3` |
| `natural_runner.py` | 冻结派生自然运行器：环境固定（`M5_DESIGN=design`、设计文件/权威/观察器哈希）、授权文档校验、宿主资源预检报告校验、逐单元执行 1..1,164,297、状态/头部/摘要校验、端口标记逐单元计数、失败即停并保留原件 | 见 `freeze.json` |
| `verify_freeze.py` | 只读 + 合成夹具核验脚本（零自然单元） | 见 `freeze.json` |
| `freeze.json` | 机器可读冻结清单（身份、原根、调度、补丁、派生文件 SHA、授权门 schema、禁令与边界） | 见 `SHA256SUMS` |
| `verified.json` | 核验输出（`all_cross_checks_pass: true`、`naturalUnits: 0`、`originRootAdvancement: 0`） | 见 `SHA256SUMS` |
| `RESULT.md` | A 核验结果与下一步门 | 见 `SHA256SUMS` |
| `SHA256SUMS` | 本包全文件校验和（不含自身） | — |

## 精确补丁（仅此 3+3 处）

派生桥（相对冻结 `long/bridge.js` SHA `2cf7519b…`）：

1. `const limit=natural?1164296:4352` → `const limit=natural?1164297:4352`（物理窗含 EOF 准入索引 1,164,297）。
2. 调度检查：`A.equal(n,limit)` → `A.equal(n,1164296);A.equal(indexOf(68488,0,0),limit)`，并在输出中附 `eofAdmission: limit`（仍只读校验，不推进）。
3. 分发行：`A(!natural,'WAIT_D')` → `A(!natural||process.env.D09_NATURAL_AUTHORIZATION==='AUTHORIZED','NATURAL_AUTHORIZATION_REQUIRED')`（无 A 令牌仍拒绝自然分发）。

派生账本（相对冻结 `long/ledger.py` SHA `0ce70ae2…`）：

1. `self.limit=N if mode=='origin' else 4352` → `self.limit=N+1 if mode=='origin' else 4352`（正常窗 1,164,296 + EOF 准入 1）。
2. 桥启动命令 `['node',here/'bridge.js',mode]` → `['node',os.environ['D09_DERIVED_BRIDGE_ENTRY'],mode]`（仅换入口，冻结桥文件本身未改）。
3. `assert self.mode=='fixture' and self.index<self.limit` → `assert (self.mode=='fixture' or (self.mode=='origin' and os.environ.get('D09_NATURAL_AUTHORIZATION')=='AUTHORIZED')) and self.index<self.limit`（无 A 令牌 origin 拒绝 `advance`）。

其余全部保持原样：冻结 `long/bridge.js`、`long/ledger.py`、`metered/worker.js`、`metered/engine.js`、`metered/rom.js`、`resident_history/machine.js`、原根、原词带、D04 候选与 manifest 均未改动（哈希逐项核对）。派生账本的 `test()` 合成夹具自测（4352 个合成单元 + 原根零推进启动）与冻结语义一致，覆盖 pending/observation/archive 中断与截断恢复。

## 身份、原根与调度（不变）

- 运行身份：run `I08-origin-v1`、engine `10c503609a61ca57a58d0f824d6472551289b343586d01a0bea3e8bd755459e0`（= SHA256(machine.js 哈希十六进制 ASCII ‖ `metered/engine.js` ‖ `metered/rom.js`)）、journal `2cf7519b616f237f00b17b1f22b85324e070682676d48990fa2ebdbd698dfc35`（= 冻结 `long/bridge.js` SHA）、tape `85d4f67ddd1a48f326b8fd38b3c4855cac41b8ca210f4bd9966347f3cf13cc11`。
- 原根：`86926d72c434fb5a4b561583eb585027e05554fc067ef7c5e22a61cfcb5a1d13`（2079 字节 = 64 字节头（machine 哈希 `c21372a9…` + 词带哈希）+ 479 字节规范状态 SHA `5e1961e0…` + 3×512 字节驻留历史；槽 0 字节 0 = 1）。初态：全部全局字段 0；槽 0 epoch=1、status=2、92 非空格；槽 1/2 epoch=0、status=0、全空。
- 调度：68,488 拍 × 17 = 正常窗 1,164,296 单元（索引 1..1,164,296 连续无缺）；另计 1 次 EOF 准入索引 1,164,297，物理窗 1,164,297。分段沿用已审 `B=272`（16 拍）：4,280 满段 + 正常尾 136 / 含 EOF 尾 137。`4352` 仅冻结候选/合成夹具限值，不是自然运行政策。
- 合成夹具 `long/fixture.json`（run `I08-fixture-v1`、root `e823e277…`）仅合成，不作为自然原根，不得按夹具/UID 定向改字或拼接。

## 授权门（本包不签发）

自然执行前必须存在 A 签发的授权文档（格式 `d09-i08-natural-execution-authorization-v1`），`natural_runner.py` 逐字段校验并绑定本包：

- `format`、`issuer: "A"`、`decision: "EXECUTION_AUTHORIZED"`、非空 `issuedAt`；
- `bindings`：`protocolSha256`、`startupVerifiedSha256`、`freezeJsonSha256`、`derivedBridgeSourceSha256`、`derivedBridgeEntrySha256`、`derivedLedgerSourceSha256`、`naturalRunnerSha256`、`identity`（完整身份对象）；
- `scope`：`normalUnits: 1164296`、`eofAdmissionIndex: 1164297`、`physicalWindowUnits: 1164297`、`segmentUnits: 272`；
- `hostPreflight`：`checkedBy: "A"`、`passed: true`、`reportPath`（仓内真实存在的宿主资源预检报告）、`reportSha256`（与该文件 SHA 一致）。

运行器在验证通过后才对自身进程设置 `D09_NATURAL_AUTHORIZATION=AUTHORIZED`；未设置时冻结桥与派生桥均拒绝自然分发，派生账本拒绝 origin `advance`。本包**未创建**任何授权文档或 A 令牌，`authorize-check` 对缺失/不完整文档一律拒绝。

## 观察、恢复、停止与边界（沿用协议与 D F4 显式边界）

- 每单元校验身份、索引、2079 字节检查点、头部（machine+tape）、摘要与状态解码；保留全部原始事件/回执/状态，不修改原件。观察体为冻结 `metered/worker.js`（SHA `e07edb3f…`），观察器身份 `I08-required-events-slots-receipt-v1`；缺观察/冲突即停止并保留原件。
- 端口标记回退 `F4-PORT-FALLBACK-BOUNDED-ACCEPTANCE`：运行器对每个 `FETCH` 事件（`extended=true`）按单元和 ISA op 记录到 `port_markers.jsonl` 并汇总到 `runner_summary.json`；未来自然运行须单独报告触发的科学效应，不声称等价。冻结合成夹具 d05 的 4352 行有 302 个 `FETCH`、0 个 `extended=true`。
- 逐代分账：材料填入、同值历史贡献、交付与后继实际消费分列，不得互替；不得接旧场、拼接投影、向运行时注入历史账本、按夹具/UID 定向改字。
- 停止规则：身份/根/词带/engine/journal 不符、确认或观察缺失/冲突、归档/链/观察校验失败、资源上限/权威不可用/存储 ENOSPC/EROFS/部分写、双写者、违反冻结协议即立即停止并保留原件，不重试、不续跑、不换词带、不造 EOF；仅机器/账本确认的 EOF（终态 terminal=1、phase=7）或非法输入等物理终止码合法终止。
- 显式边界（同 D F4 复核）：真实掉电/设备重排/撕裂扇区/文件系统日志语义（I1）未建模；真实挂载级 ENOSPC/EROFS 未实测；多主机/网络文件系统/协议外并发写者不在范围；不可信检查点仅在外部可信摘要前提下接受（检查点不绑定 run 身份，跨 run 重放保护由接受方账本/manifest 承担）；冻结 M5 密字 `recover()/prepare()` 硬编码 1217/1215 未在 4352 下适配/测试；生产级长程吞吐与部署未认证。
- 主权：M5 仍为唯一正式权威；9a 仅保留有界合成证据；9b/10 未通过；不部署/CI；不改冻结物理、候选、主证据或旧审计记录。

## 核验与复算

```sh
python3 -B artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE/verify_freeze.py
python3 -B artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE/natural_runner.py check
sha256sum -c artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE/SHA256SUMS
```

`verify_freeze.py` 只读核验冻结文件哈希、补丁等价、身份/原根/词带、调度枚举、派生入口调度、冻结与派生桥未授权拒绝、派生账本原根启动（limit 1,164,297、无令牌 `advance` 拒绝）、运行器 CLI 与授权负例、派生账本合成夹具 4352 单元自测（含 48/272/3536/3585/4352 中断）、端口标记计数与 d05 零扩展事件、以及 1 词合成词带 EOF 进展（第 18 单元 terminal=1、phase=7、tick=1）；输出 `verified.json` 保持 `naturalUnits: 0`、`originRootAdvancement: 0`。
