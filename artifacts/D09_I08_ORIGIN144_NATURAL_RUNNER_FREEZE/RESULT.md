# D09 I08 派生自然运行器冻结与核验结果（A，零自然拍）

## 一句话结论

**A 已冻结派生自然运行器（3+3 处精确补丁，保持冻结身份/原根/词带/engine/journal/分段/观察/恢复/停止规则），只读与合成夹具核验全部通过（`all_cross_checks_pass: true`、`naturalUnits: 0`、`originRootAdvancement: 0`、合成夹具 4352 单元，合成词带 EOF 第 18 单元）；本包状态 `UNAUDITED`，待独立 D 审计；原根 `86926d72…` 零推进，`execution: NOT_AUTHORIZED`，未签发执行授权。**

## 依据与绑定

- 冻结自然协议：`artifacts/D09_I08_ORIGIN144_NATURAL_PREREG/protocol.json`（SHA256 `312b07ffcb4a16e266652acbb7f862edccd3d7142298b23d45968965cd432f75`）与 `startup_verified.json`（SHA256 `193d81cdb620124f4e44b5fab04a721baa32d34aecc505cb9c1add00b1297b34`，72 项通过）。
- D F4 复核：`science/D09_I08_F4_RECOVERY_REVIEW/AUDIT.md`，提交 `b9c730c7f78a70483ff6e81e814715c6644e4626`（F4 PASS 限域合成、整机 PASSED 限域合成）；主对象提交 `024353bb667f4e8095b891dfdd3602b0acfd49c2`。
- 冻结候选：`artifacts/D09_I08_ORIGIN144/`（`long/bridge.js` SHA `2cf7519b…`、`long/ledger.py` SHA `0ce70ae2…` 等）原样未改；派生文件与清单见 `freeze.json`、`FREEZE.md`。

## 冻结与核验要点（详见 `verified.json`）

1. **派生文件**：`derived_bridge.source.js`（SHA `30571af8…`）、`derived_bridge_entry.js`（以冻结 `long/bridge.js` 路径编译派生源，保持 journal 身份与相对 require）、`derived_ledger.source.py`（SHA `55c0c93e…`）、`natural_runner.py`。冻结与派生源码逐补丁一致性、冻结文件未被修改均通过哈希核对。
2. **补丁门**：派生桥 `limit` 为自然 1,164,297 / 合成 4352，调度校验 1,164,296 与 EOF 索引 1,164,297；派生桥与派生账本的 origin `advance` 均要求 A 令牌 `D09_NATURAL_AUTHORIZATION=AUTHORIZED`（由运行器验证授权文档后仅在自身进程设置）。冻结桥仍 `WAIT_D`、冻结账本仍仅 `fixture`，均未被绕过。
3. **身份与原根**：engine `10c50360…` 组合复算一致；journal `2cf7519b…` = 冻结 `long/bridge.js` SHA；tape `85d4f67d…` 解压 205,464 字节、68,488 个合法 Unicode 标量、25 值、65..128512、无 ABSENT；原根 `86926d72…` 2079 字节、头部 machine+tape、479 字节状态 SHA `5e1961e0…`、初态全局字段全零、槽 0（epoch=1/status=2/92 非空格）、槽 1/2 空。合成夹具 `e823e277…`（`I08-fixture-v1`）与自然原根不同。
4. **调度与分段**：索引 1..1,164,296 连续无缺，EOF 准入索引 1,164,297；`B=272`：4,280 满段 + 136 尾 / 含 EOF 137 尾。
5. **未授权拒绝**：冻结桥在收到首条自然请求时以 `WAIT_D` 非零退出；派生桥无令牌以 `NATURAL_AUTHORIZATION_REQUIRED` 非零退出；派生账本在临时目录以原根启动成功（`limit=1164297`、`u=a=v=0`、unit/archive `0574eb1c…`），无令牌 `advance()` 断言拒绝且索引保持 0。
6. **运行器 CLI 与授权负例**：`natural_runner.py check` 退出 0，状态 `DERIVED_RUNNER_PATCHES_OK`、`naturalUnits: 0`、`originRootAdvancement: 0`、`execution: NOT_AUTHORIZED`、`freezeJsonSha256` 一致；缺失授权文档与不完整伪造授权均被拒绝，本包未创建有效授权文档。
7. **合成夹具回归**：派生账本 `test()` 在临时目录运行 4352 个合成单元，断言/中断点 `[48 pending, 272 archive, 3536 archive, 3585 observation, 4352 archive]`、合成终态 `u=a=4352`/`v=8720`、归档截断按 `EOFError` 检出，且原根临时账本保持零状态；`naturalUnits=0`。
8. **端口标记与 EOF 合成**：`port_markers.jsonl` 计数逻辑对合成事件验证（1 个 FETCH extended=true/op=1）；d05 合成夹具 4352 行含 302 个 FETCH、0 个 extended=true。1 词合成词带从原初态（手动解包注入合成 tape 头）推进 18 单元：前 17 单元 tick=1、phase=0、terminal=0，第 18 单元 tick=1、phase=7、terminal=1，验证 EOF 准入边界语义（仅合成，非自然词带）。

## 本轮动作与边界

- 仅新增 `artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE/` 并更新 A 拥有的 `artifacts/D09_I08_ORIGIN144/HANDOFF.md`、`CURRENT.md`；未改动冻结候选、原根、原词带、D04 候选/主证据、旧审计记录与预注册包；零自然拍、零 204/145、零部署、原根零推进。
- 沿用 D F4 全部显式外部边界（I1 真实掉电/设备/日志语义、真实挂载级 ENOSPC/EROFS、多主机/网络文件系统/协议外写者、不可信检查点语义、M5 密字 1217/1215 未适配 4352、长程吞吐/部署未认证）。
- 沿用端口标记回退 `F4-PORT-FALLBACK-BOUNDED-ACCEPTANCE` 并记录逐单元触发；未来自然运行须单独报告触发相关科学效应，不声称等价。
- 逐代分账：材料填入、同值历史贡献、交付与后继实际消费分列，不互替。M5 仍是唯一正式权威；9a 仅保留有界合成证据；9b/10 未通过。

## 下一步门（未开启）

1. 独立 D 审计本冻结派生运行器包（`freeze.json`、`FREEZE.md`、`verified.json`、`SHA256SUMS` 及源码），确认补丁最小性、门控与协议一致性；
2. D 审计通过后，A 在真实宿主执行资源预检并向真实宿主读回身份/根/词带，另行签发 `d09-i08-natural-execution-authorization-v1` 授权文档（绑定本包 SHA 与宿主预检报告 SHA）；
3. 只有授权文档经运行器验证后，才以新数据目录运行 `natural_runner.py run <auth.json> <new-data-dir>` 从原根 `86926d72…` 启动自然计算。

在此之前：**零自然单元、原根 `86926d72…` 零推进、`execution: NOT_AUTHORIZED`、本包 `UNAUDITED`。**

## 复算

```sh
python3 -B artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE/verify_freeze.py
python3 -B artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE/natural_runner.py check
sha256sum -c artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE/SHA256SUMS
```
