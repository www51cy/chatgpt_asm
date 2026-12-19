# D 独立审计：冻结派生自然运行器（零自然拍、PASS 限域）

## 一句话结论

**D 独立审计结论：PASS（限域，程序/流程层执行门；零自然拍）。** 受审冻结派生自然运行器包 `artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE/`（提交 `b6c1a8655e5db2e71bbb599edabd6fe9d42e2477`）在送审提交 `ee63e3b7c3a76f0690de341b639c665a292e10f0` 绑定下，Q1–Q5 均为 **PASS**；Q6 执行门判定为 **PASS（限域：程序/流程层显式门，非对拥有 shell 权限操作者的密码学强制）**——程序内未发现绕过授权门执行自然单元的路径，`D09_NATURAL_AUTHORIZATION` + 授权文档逐字段校验 + 角色/流程纪律满足协议执行门的程序层语义，其非密码学边界已在送审中显式声明，D 在此显式边界内判定满足。

**零自然拍：** 本次审计 `naturalUnits = 0`，原根 `86926d72c434fb5a4b561583eb585027e05554fc067ef7c5e22a61cfcb5a1d13` 零推进，`execution: NOT_AUTHORIZED` 保持不变；D 未设置 `D09_NATURAL_AUTHORIZATION=AUTHORIZED`，未运行 `natural_runner.py run`，未执行任何自然单元，未重跑 204/145 或生成新自然参考，未签发任何 A 授权文档。审计只写本目录（`science/D09_I08_ORIGIN144_NATURAL_RUNNER/`），未改 `CURRENT.md`/`HANDOFF.md`/送审包/冻结包/预注册包/主证据/旧审计记录。D 不代 A 作裁决；通过后进入 A 的真实宿主资源预检、身份读回与另行签发执行授权。

## 审计对象与绑定

- 送审对象：`artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_D_SUBMISSION/D_SUBMISSION.md`（SHA256 `35b6402f7bb907993d3b5ad5b5bcf6fbd92a341e4ae0b7530f55ffd528ad6122`）与 `submission.json`，提交 `ee63e3b7c3a76f0690de341b639c665a292e10f0`（分支 `engineering/e1-e2-u1-matrix-contract`）。
- 受审冻结包：`artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE/`，冻结提交 `b6c1a8655e5db2e71bbb599edabd6fe9d42e2477`；10 个文件与 `SHA256SUMS` 全部校验通过：
  - `freeze.json` `4426664071a0baaed7fcedbe8563b574886057812c305e1c48750a53e4742cf3`
  - `verified.json` `117d90f67dfb5c1cbbdcd4ce3874970a705b4b7fd7bdb484817d8185a2d1b067`
  - `SHA256SUMS` `3d971c8468ab7612930e630739b12775f65bda7b9ae21fca36bd971cb8e4681d`
  - `FREEZE.md` `28c89e5455688121afbb7ead03ca05edda7734ac4e00dc25d0b6104cdf7a7f36`
  - `RESULT.md` `9e40ab9432a560988b4a39ef13c2f720e82dbb6771345c42946b2839da0907f1`
  - `derived_bridge.source.js` `30571af8429e9e798f50e8bae52bf6499a22e091ccfc9ab9664963d2ba4c8cd5`
  - `derived_bridge_entry.js` `834700dff95837cb9a1a1c762cb62b444f16c601f7e6ea760604dcadb1d4fe0e`
  - `derived_ledger.source.py` `55c0c93e797a97dca916513b92613678a53153306bfa1fb4934a5b5072be9de3`
  - `natural_runner.py` `a78315563d93bdd6fd46137eb61915753fa833b0fad68da57eb9cc336b630b90`
  - `verify_freeze.py` `36d58d6b931d23526b792fa6f1cf2a415fac8f97f4a83b1002053368580371d5`
- 预注册协议：`artifacts/D09_I08_ORIGIN144_NATURAL_PREREG/protocol.json` `312b07ffcb4a16e266652acbb7f862edccd3d7142298b23d45968965cd432f75`；`startup_verified.json` `193d81cdb620124f4e44b5fab04a721baa32d34aecc505cb9c1add00b1297b34`（提交 `4cc82456`）。
- 提交边界复核：`b6c1a865..ee63e3b7` 对冻结包与预注册包无任何改动；`ee63e3b7` 仅新增送审 2 文件（`D_SUBMISSION.md`、`submission.json`）并修改 `CURRENT.md` 与 `artifacts/D09_I08_ORIGIN144/HANDOFF.md`。
- 身份/夹具绑定（独立解包复核）：run `I08-origin-v1`；engine `10c503609a61ca57a58d0f824d6472551289b343586d01a0bea3e8bd755459e0` = SHA256(MACHINE 十六进制 ASCII ‖ `metered/engine.js` ‖ `metered/rom.js`)；machine `c21372a96d111d01d169c5c4db7f62de46b9aa43527e1508687fcf2e996815f7`；journal `2cf7519b616f237f00b17b1f22b85324e070682676d48990fa2ebdbd698dfc35`（= 冻结 `long/bridge.js` SHA）；tape `85d4f67ddd1a48f326b8fd38b3c4855cac41b8ca210f4bd9966347f3cf13cc11`（205464 字节、68488 标量、25 个不同值、范围 65..128512）；原根 `86926d72…` 2079 字节（头 `machine||tape`、slot0 epoch 1 / status 2 / 92 非空格、其余 0、slot1/2 空、全局位全零、状态 479 字节 SHA `5e1961e0…`、历史 slot0 byte0=1 其余 0）；fixture `e823e277bcec547d8e177e049deecdf7c890c60d5af18478f136ae43a3f7f2ae` 与 origin 不同。
- 调度：正常窗 1,164,296 单元（68,488 tick × 17）；EOF 准入索引 1,164,297；`B=272` → 4,280 满段 + 136 正常尾 / 含 EOF 137 尾。
- 冻结引脚：22 个冻结文件（冻结桥/账本/原根/夹具/schedule/result、metered 三件、machine、resident_history/origin、D04 候选与主证据、协议/启动核验、`authority.py`、design 六件）SHA256 全部与冻结包记录一致，冻结阻塞点完好（冻结桥 `limit=natural?1164296:4352` 与 `WAIT_D`；冻结账本 origin 仅 fixture；冻结 worker 4352）。

## 独立复算与证据

- 只读复算命令（仓库根，零自然单元）：
  - `python3 -B artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE/verify_freeze.py`：退出码 0，stdout 与包内 `verified.json` 逐字节相同（`117d90f6…`），91 项检查全过，`naturalUnits=0`、`originRootAdvancement=0`、合成夹具 4352 单元、合成 1 词词带 18 单元 EOF（末拍 tick=1、phase=7、terminal=1、tapeSha `0f0f06e9…` 为合成词带非自然词带）、d05 4352 行 / 302 FETCH / 0 extended；未写仓库。
  - `python3 -B artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE/natural_runner.py check`：`DERIVED_RUNNER_PATCHES_OK`，`naturalUnits=0`、`originRootAdvancement=0`、`execution=NOT_AUTHORIZED`，`bridgePatches=3`、`ledgerPatches=3`。
  - `(cd artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE && sha256sum -c SHA256SUMS)`：全部 OK。
- 独立审计校验器：`science/D09_I08_ORIGIN144_NATURAL_RUNNER/audit_verify.py`（SHA256 `47382f7a4cca22aed40144d9cf06e7777783e54cf798869c98b736c866bb3af5`）输出 `audit_verified.json`（SHA256 `aa5a3504f4c09b7fabfe0a099fea870e0509978cd39325e7e9a81555a24ee3b3`）：**134/134 项检查通过，`all_cross_checks_pass: true`**。校验器不写入受审目录，所有合成运行都在 `tempfile.TemporaryDirectory` 中进行，调用 `node` 时设置 `M5_DESIGN=/root/chatgpt_asm/design` 并从环境副本移除令牌；审计前后 `git status --porcelain -- artifacts design engineering` 为空（仅本目录新增文件）。

## 逐项审计结论（Q1–Q6）

### Q1 派生补丁最小性与正确性 — PASS

- 派生桥恰 3 处补丁、派生账本恰 3 处补丁；每条被替换旧串在冻结源码中恰出现 1 次，派生源码与“冻结源码逐一替换”逐字节相等（`derived_bridge.source.js` `30571af8…`、`derived_ledger.source.py` `55c0c93e…`），`freeze.json` 的补丁清单与 3+3 精确对一致。
- 桥补丁：自然 `limit=1164297`、调度校验 `A.equal(n,1164296)` 与 `A.equal(indexOf(68488,0,0),limit)` 及 `eofAdmission:limit`、`A(!natural||process.env.D09_NATURAL_AUTHORIZATION==='AUTHORIZED','NATURAL_AUTHORIZATION_REQUIRED')`。
- 账本补丁：`limit=N+1`（origin 1,164,297）、启动入口改用 `D09_DERIVED_BRIDGE_ENTRY`、origin `advance` 断言增加 `D09_NATURAL_AUTHORIZATION==='AUTHORIZED'` 条件。
- 冻结 `long/bridge.js`、`long/ledger.py`、`metered/*`、`resident_history/machine.js`、原根、原词带、D04 候选与主证据 22 个引脚 SHA256 均未变，冻结阻塞点原样保留。

### Q2 派生入口与身份保持 — PASS

- `derived_bridge_entry.js` 绑定冻结桥 SHA `2cf7519b…` 与派生源 SHA `30571af8…`，以冻结 `long/bridge.js` 文件名（`Module` 路径/相对 require 目录）编译派生源，保持 `__dirname`、相对 require 与 journal 身份 `2cf7519b…`；`derived_bridge.source.js` 自身未改冻结桥文件。
- 运行 `node derived_bridge_entry.js origin schedule`（设置 `M5_DESIGN`、移除令牌）返回 `n=1164296`、`eofAdmission=1164297`、identity 与协议一致（engine/journal/tape/run）、原根 `86926d72…`。
- `D09_DERIVED_BRIDGE_ENTRY` 仅改变启动入口，不修改冻结桥文件。

### Q3 未授权门与授权文档校验 — PASS（程序/流程层）

- 无令牌探针：冻结桥返回 `WAIT_D`（退出码 1）；派生桥返回 `NATURAL_AUTHORIZATION_REQUIRED`（退出码 1）；派生账本在临时目录以 origin 模式启动（`limit=1164297`、根匹配、index 0、零状态 `0574eb1c…`），无令牌 `advance()` 抛 `AssertionError` 拒绝；探针后 `long/origin.json` SHA256 未变。
- `natural_runner.py` 对授权文档逐字段校验：缺失文件、`issuer!='A'`、`decision!='EXECUTION_AUTHORIZED'`、缺 `issuedAt`、绑定不匹配（空绑定）均在临时文件探针中被拒绝（退出码非零、对应 `RuntimeError`），未进入执行。
- 静态源码核验：令牌仅在 `validate_authorization` 通过后于进程内设置并在 `finally` 清除；`run_natural` 要求新数据目录且不在冻结包与送审包内；失败保留原件并标 `STOPPED_ERROR` 且调用 `_abort_run`；终端分类分支、2079 字节检查点/头/摘要/状态校验、观察器绑定（`worker.js` `e07edb3f…`、`I08-required-events-slots-receipt-v1`）均在场。
- 程序内未发现绕过授权门执行自然单元的路径；未执行 `natural_runner.py run`。

### Q4 协议语义保持 — PASS

- 观察体仍为冻结 `metered/worker.js`（`e07edb3fb79ccd43112fa20e82d4c82a2c3779d2e93cc6c67d742c4776aa7a53`），观察器身份 `I08-required-events-slots-receipt-v1`；每单元校验身份/索引/2079 字节检查点/头/摘要/状态。
- EOF 终止仅由机器/账本确认：合成 1 词词带 18 单元验证末单元 `tick=1, phase=7, terminal=1`（合成词带 `0f0f06e9…`，非自然词带）；终端分类分支（`COMPLETED_EOF` / `STOPPED_TERMINAL_BEFORE_EOF` / `MISSING_EOF_TERMINAL` / `STOPPED_EOF_ADMISSION_NON_EOF_TERMINAL`）在场。
- 账本归档/回收/冷开恢复语义除三处补丁外与冻结一致（`derived_ledger.source.py` 逐补丁等价还原）。
- 停止规则、逐代分账声明、端口标记（`extended=true` 的 FETCH 逐单元/按 op 记录）与 `F4-PORT-FALLBACK-BOUNDED-ACCEPTANCE` 保留：合成端口标记计数 `{triggers:1, by_op:{1:1}}`；d05 合成数据 4352 行 / 302 FETCH / 0 extended；`natural_runner.py` 写出 `port_markers.jsonl` 与 `runner_summary.json`。

### Q5 核验充分性与显式边界 — PASS

- `verify_freeze.py` 为只读并在临时目录做合成核验：91 项检查全过，stdout 与 `verified.json` 逐字节一致；合成夹具 4352、中断/归档/截断回归、合成 1 词词带 18 单元 EOF、d05 302 FETCH / 0 extended；未冒充自然证据（`naturalUnits=0`、`originRootAdvancement=0`）。
- D F4 显式边界全部保留：I1 真实掉电/设备/日志语义不建模；真实挂载级 ENOSPC/EROFS 不认证（仅注入模拟）；多主机/网络/协议外写者不在范围；不可信检查点仅在外部可信摘要前提下接受且不绑 run 身份；M5 密字 `recover()/prepare()` 硬编码 1217/1215 未适配 4352；长程吞吐/部署未认证。

### Q6 执行门机制判定 — PASS（限域：程序/流程层，非密码学强制）

- D 独立判定：**程序层执行门满足**。`D09_NATURAL_AUTHORIZATION=AUTHORIZED` 是进程/程序开关，配合 `natural_runner.py` 的授权文档逐字段校验（issuer/decision/issuedAt/协议/预注册/冻结清单/派生源码/入口/运行器/身份绑定、scope 数值、宿主预检 `checkedBy=A`/`passed=true`/仓内报告存在且 SHA 匹配）、令牌仅在验证后设置且 `finally` 清除，以及角色/流程纪律（A 签发授权文档、D 先审、执行者按文档运行），在程序层与流程层构成协议执行门；程序内未发现绕过路径。
- 显式边界（已在送审 `submission.json` 声明，D 接受并登记）：该机制**不是**对拥有 shell 与仓库写权限操作者的密码学强制——操作者可绕过程序直接设置令牌或伪造授权文档；强制执行依赖授权文档校验 + 角色/流程纪律，而非签名/密码学。D 的 PASS 限于此显式边界，不构成对恶意操作者的安全保证。
- D 未设置令牌、未运行 `natural_runner.py run`、未签发 A 授权文档；零自然单元。

## D 执行边界执行情况

- 只读审计；合成运行仅在临时目录；`naturalUnits=0`；原根未推进；`execution: NOT_AUTHORIZED` 未变。
- 未修改 `CURRENT.md`、`HANDOFF.md`、送审包、冻结包、预注册包、主证据、旧审计记录、D04 候选；未部署/未进 CI；未按夹具/UID 改字；未签发授权文档；未冒充 A 裁决。
- 本目录仅新增 3 文件：`audit_verify.py`、`audit_verified.json`、`AUDIT.md`。

## 通过后的下一步（属 A，不属 D）

- A 先作真实宿主资源预检与真实宿主身份/原根/词带读回，再另行签发 `d09-i08-natural-execution-authorization-v1`（绑定本包 SHA 与宿主预检报告 SHA）；只有 `natural_runner.py` 验证通过后，才从原根 `86926d72…` 以新的包外数据目录执行自然计算。
- 常设边界不变：M5 为唯一正式权威；9a 仅保留有界合成证据；9b/10 未通过；逐代分账（材料填充、同值历史贡献、交付与后继实际消费分别列出、不得互替）；端口标记回退 `F4-PORT-FALLBACK-BOUNDED-ACCEPTANCE` 下未来自然运行须单独报告触发相关科学效应，不作等价性宣称。
