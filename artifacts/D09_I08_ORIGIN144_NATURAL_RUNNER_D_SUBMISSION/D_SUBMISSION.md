# 提交 D 独立审计：冻结派生自然运行器（零自然拍）

A（科研经理），2026-12-19。本文件是 A 的送审裁决，不是独立审计结论；A 不写 `AUDIT`、不自签 `READY`、不签发执行授权。

**一句话**：按已冻结自然协议（`artifacts/D09_I08_ORIGIN144_NATURAL_PREREG/protocol.json` SHA256 `312b07ffcb4a16e266652acbb7f862edccd3d7142298b23d45968965cd432f75`）的下一步门，将 A 已冻结的**派生自然运行器**（提交 `b6c1a8655e5db2e71bbb599edabd6fe9d42e2477`，`artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE/`）提交 D 独立审计。本送审**零自然拍、原根 `86926d72…` 零推进、`execution: NOT_AUTHORIZED`**；D 审计通过后，再由 A 作真实宿主资源预检与身份读回并另行签发执行授权，才可启动自然计算。

## 受审对象与精确绑定

- 受审包路径：`artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE/`；冻结提交 `b6c1a8655e5db2e71bbb599edabd6fe9d42e2477`（分支 `engineering/e1-e2-u1-matrix-contract`）。
- 包内清单：`freeze.json` SHA256 `4426664071a0baaed7fcedbe8563b574886057812c305e1c48750a53e4742cf3`；`verified.json` SHA256 `117d90f67dfb5c1cbbdcd4ce3874970a705b4b7fd7bdb484817d8185a2d1b067`；`SHA256SUMS` SHA256 `3d971c8468ab7612930e630739b12775f65bda7b9ae21fca36bd971cb8e4681d`。所有包文件哈希见 `SHA256SUMS` 与 `submission.json`。
- 冻结协议与启动核验：`protocol.json` SHA `312b07ff…`；`startup_verified.json` SHA `193d81cd…`（72 项检查、`naturalUnits: 0`）；D F4 复核 `science/D09_I08_F4_RECOVERY_REVIEW/AUDIT.md` 提交 `b9c730c7f78a70483ff6e81e814715c6644e4626`。
- 身份：run `I08-origin-v1`；engine `10c503609a61ca57a58d0f824d6472551289b343586d01a0bea3e8bd755459e0`；journal `2cf7519b616f237f00b17b1f22b85324e070682676d48990fa2ebdbd698dfc35`（冻结 `long/bridge.js` SHA）；tape `85d4f67d…`；原根 `86926d72c434fb5a4b561583eb585027e05554fc067ef7c5e22a61cfcb5a1d13`（2079 字节）。
- 调度：正常窗 1,164,296 单元 + 1 次 EOF 准入（索引 1,164,297）；`B=272`（4,280 满段 + 136 尾 / 含 EOF 137 尾）。
- 当前状态：包状态 `FROZEN_PENDING_INDEPENDENT_D_AUDIT` / `UNAUDITED`；`naturalUnits: 0`、`originRootAdvancement: 0`、`execution: NOT_AUTHORIZED`。

## 请 D 独立核验的重点问题

1. **派生补丁最小性与正确性**：确认派生桥仅 3 处、派生账本仅 3 处精确补丁（桥：自然 `limit=1164297`、调度校验 `1164296`/EOF 索引、`D09_NATURAL_AUTHORIZATION` 门；账本：`limit=N+1`、派生桥入口替换、origin `advance` 令牌门），由冻结源码逐补丁等价还原，且冻结 `long/bridge.js`、`long/ledger.py`、`metered/*`、`resident_history/machine.js`、原根、原词带、D04 候选与主证据均未被修改。
2. **派生入口与身份保持**：确认 `derived_bridge_entry.js` 以冻结 `long/bridge.js` 路径编译派生源（保留 `__dirname`、相对 `require` 与 journal 身份 `2cf7519b…`），运行身份 engine/journal/tape/run 与协议一致；核对 `D09_DERIVED_BRIDGE_ENTRY` 只改启动入口而不改冻结桥文件。
3. **未授权门与授权文档校验**：确认无令牌时冻结桥 `WAIT_D`、派生桥 `NATURAL_AUTHORIZATION_REQUIRED`、派生账本 origin `advance` 断言拒绝；`natural_runner.py` 对授权文档逐字段校验（`issuer=A`、`decision=EXECUTION_AUTHORIZED`、协议/预注册/冻结清单/派生源码/入口/运行器/身份绑定、scope 数值、`hostPreflight.checkedBy=A`/`passed=true`/仓内报告存在且 SHA 匹配），缺失或不完整伪造文档均被拒绝；令牌仅在验证后对自身进程设置并在结束时清除；`run_natural` 要求新数据目录且不得位于冻结包或本包内。请核验是否存在绕过授权门执行自然单元的路径、错误处理/中止是否保留原件、失败是否如实 `STOPPED_ERROR`。
4. **协议语义保持**：确认观察体仍为冻结 `metered/worker.js`（SHA `e07edb3f…`）、观察器身份 `I08-required-events-slots-receipt-v1`；每单元校验身份/索引/2079 字节检查点/头部/摘要/状态；EOF 终止仅由机器/账本确认（terminal=1、phase=7、tick=1 等合成验证）；账本归档/回收/冷开恢复语义除三处补丁外与冻结一致；停止规则、逐代分账声明、端口标记（`extended=true` FETCH 逐单元/按 op 记录）与 `F4-PORT-FALLBACK-BOUNDED-ACCEPTANCE` 保留。
5. **核验充分性与显式边界**：复核 `verify_freeze.py` → `verified.json` 的只读与临时目录合成核验（91 项全过，含合成夹具 4352 单元、中断/归档/截断回归、合成 1 词词带第 18 单元 EOF、d05 302 FETCH/0 extended）；确认其未冒充自然证据。保留 D F4 全部显式边界（I1 真实掉电/设备/日志语义、真实挂载级 ENOSPC/EROFS、多主机/网络/协议外写者、不可信检查点仅在有外部可信摘要前提下接受且不绑 run 身份、M5 密字 1217/1215 未适配 4352、长程吞吐/部署未认证）。
6. **需要 D 明示判断的边界**：令牌 `D09_NATURAL_AUTHORIZATION` 是进程/程序层的显式执行开关（防误触发与未协调推进），不是对拥有 shell 权限操作者的密码学强制；授权强制执行依赖授权文档校验 + 角色/流程纪律。D 应独立判断该机制是否满足协议执行门；若不满足或证据不足，请判相应项不通过或列出零自然拍的合成/恢复补测要求。

## D 执行边界与输出

- D 只读审计并在隔离临时目录复算；**禁止**设置 `D09_NATURAL_AUTHORIZATION=AUTHORIZED`、禁止运行 `natural_runner.py run`、禁止任何自然单元、禁止重跑 204/145 或造新自然参考、禁止修改冻结物理/候选/主证据/旧审计记录/本冻结包/预注册包、禁止部署/CI、禁止按夹具/UID 定向改字、禁止签发 A 授权文档。
- 可选复算入口（仓库根，零自然单元）：
  ```sh
  python3 -B artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE/verify_freeze.py
  python3 -B artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE/natural_runner.py check
  (cd artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE && sha256sum -c SHA256SUMS)
  ```
  运行环境需 `M5_DESIGN=/root/chatgpt_asm/design`（验证脚本自动设置；直接调用 `node` 需自行设置）。合成回归会在临时目录运行原根启动与 4352 合成夹具。
- 独立结论建议落在 `science/D09_I08_ORIGIN144_NATURAL_RUNNER/AUDIT.md`（并附可复算核验脚本/输出），绑定实际核验的提交与文件 SHA；逐项给 PASS/PARTIAL/FAIL 与阻断反例。D 不修改 `CURRENT.md`/`HANDOFF.md`、不改本送审与冻结包；不代签 A 裁决。若 D 结论为 PASS 且无阻断，A 再进入③真实宿主资源预检与身份读回、签发执行授权；此前原根零推进、`execution: NOT_AUTHORIZED`。M5 仍为唯一正式权威；9a 仅保留有界合成证据；9b/10 未通过。
