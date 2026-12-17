# D · 独立科学审计员｜M7-T-D 实际第131拍零推进闭合（2227 尾）后审

审计日：2026-12-17。审计输入：A 唯一授权提交 `277be85c68275ac87fe25c4dc0656d83a12e6684`（`TAIL_CLOSE_AUTHORIZATION.md`、`tail_close_parameters.json`）；A 闭合结果提交 `1f27df4d6f38dabe3404aaf62298de909a027136`（`m7td_closed2227/` 9 文件、`CURRENT.md`/HANDOFF 状态更新）；D 前轮限域 READY `14fef6414c097ddb05fc3e499858ec5267eff363`（`science/D09_M7TD/AUDIT.md`）；冻结候选 `bd54fb18eefdc566d36e29fd9a8cb52a04999de5`；实际停止源 `e30734ac268e46e1aad6ffdc88b3da1f6016de4b`。D 未修改 A 文档、冻结候选、M1–M7 源码/证据，未执行 `close_tail.py`，未重算前131拍，未推进 2228。

## 一句结论

远端已交付的**授权链、批准绑定、新段清单与五操作日志**经 D 解压独立核对全部吻合，且新段清单的 28748 字节载荷 SHA 恰好等于 D 上一轮从已审停止场 `plain/2211..2227` 独立拼接的既有 17 单元（零新算、零新参考、零 advance）。但闭合声明的**完整证据包仍在离线**：`delta/` 五原件仅 2 件可解压，缺 `inventory.json`、最终 `ledger.db`、段体 `.jsonl.gz`、`recovery_result.json` 与完整执行/日志，且本轮同步主机与本地均未见 DELTA（966087 B）或完整 CORE（78844773 B）。故 D 对本次真实闭合给 **PARTIAL（限域）**：可核部分 PASS，**暂不采认闭合已完成**，待交付增量/完整包后按 `restore_closed.py`/`verify_closed.py` 全量复算；**不授权 132..144（221 新 unit）、不授权推进 2228、不授权第九组发布**。0 新增 machine advance，M5 仍为唯一正式权威，9a 有界、9b/10 与 I1/I2 未过，冻结物理、CI/部署暂停。

## 1. 授权与身份链（D 静态核对）

- 提交关系：`1f27df4` 的父提交为 `277be85`；`277be85` 中授权文本明示 D READY `14fef64…`、冻结 `bd54fb18…`、停止源 `e30734ac…`，限唯一一次全新隔离副本执行 `recover→observe2227→packSegment2227→confirmArchive2227→reclaim2227`，U 固定 2227、A 2210→2227、v 4583→4585、两权威事务、零 advance/零新参考/零新组、失败即停不重试；须回读本提交号填 `a_authorization_commit`。
- 冻结文件名与 SHA256 与仓库提交一致：`close_tail.py` `692e5ff1…`、`qualify.py` `142ed75f…`、`PROTOCOL.md` `a83c07e3…`；`tail_close_parameters.json` SHA `de911bca…`，`m7td_closed2227/logs/approval.json` SHA `de3dc13b…`。
- `logs/approval.json` 与 `tail_close_parameters.json` 字段逐一相同，唯一新增为 `a_authorization_commit=277be85c…`；其余必需字段满足 `close_tail.py:17-19` 静态门：`decision=A_CLOSE_2227_AFTER_D_READY`、`source_commit=e30734ac…`、`source_db_sha256=2e4f7882…`、`inventory_sha256=5bdb12d2…`、`unit=2227`、`new_advances=0`、三提交字段均 40-hex、`sha256` 三映射与冻结文件相符。即 A 确实按授权文本回读实际提交号；操作者本地传输仍非签名（沿用 OBS-1）。

## 2. 远端闭合原件的独立核对

`m7td_closed2227/RAW_SHA256SUMS` 列 5 项原件；远端实际只含 2 项 gzip 封装原件、`verified.json`、`logs/approval.json`、`restore_closed.py`、`verify_closed.py`、`README.md`、`RESULT.md`。

1. **新段清单**：`delta/integrated/writer/segments/000000002211-000000002227.json.gz` 解压 519 B，SHA256 `8a778448eab125174476a52ff2428fd2490c99ee7c841316d6e190a8e54c9d77`，与 RAW 条目、`close_tail.py:8` `MANIFEST`、`verified.json.final.archive` 同值。内容：`first=2211,last=2227,previous=5c821ead…`（=停止场 `plain/2210.unit` SHA）、`firstBefore=c57220ba…`、`lastDigest=d906a843…`（=`plain/2227.unit` SHA）、`lastState=4f45980a…`、`bytes=28748`、`sha256=7cf37789…`、`previousSegment=845380fe…`。D 在上一轮独立重建的停止场（2325 文件，原停止结果与 95/95 RAW 已核）中，把 `plain/2211..2227` 直接拼接得 28748 B、SHA `7cf37789…`，与清单载荷 SHA 完全一致；17 个散件 `integrated/writer/units/2211..2227` 与对应 `plain` 字节全同。即闭合“新段”只是对停止前既有 17 单元的规范封装与确认，**不是新推进或新参考**。
2. **五操作日志**：`delta/recovery_operations.jsonl.gz` 解压 5 行，SHA256 `2da99c410f6ef54171afd08509a70ed47aa4243638a8123baf6668b777434d95`，与 RAW 条目同值。逐行解析：`recover i=0` 状态 `OBSERVATION_INCOMPLETE`、token `(u=2227,a=2210,v=4583,unit=d906a843…,archive=845380fe…)`；`observe i=2227` → `v=4584`；`packSegment i=2227` manifest 摘要 `8a778448…`、载荷 `7cf37789…` 28748 B、previousSegment `845380fe…`；`confirmArchive i=2227` → `(2227,2227,4585,archive=8a778448…)`；`reclaim i=2227` → READY 同终点。操作序列、token 转移、状态字与 `close_tail.py:5,10,22-26` 的冻结白名单完全一致，0 `advance`、0 `confirmUnit`、0 `publish`。
3. **`verified.json`**：文件 SHA `48af658a…` 与 A `RESULT.md` 声明一致；字段内部自洽：`source_files=2325`，删 17 散件、新增 4 文件（段 `.json`/`.jsonl.gz`、`recovery_operations.jsonl`、`recovery_result.json`）、改 1 旧文件（`ledger.db`）共 5 变更 → `final_files=2312`；`changed_files` 5 项与 `removed` 17 项、目录重命名 `m3-active-3hvxow9k→preserved-m3-active-3hvxow9k` 均与声明的五操作后果一致；`preserved_rows`/`added_rows`/`counts`（units 2228、archives 132、obs 2227、issued 2227、requests 4585、publication 1、conflicts 0；旧请求 4583 等）与停止场 D 前轮独立查询一致。但这是 A 侧 `verify_closed.py` 输出，D 无法在缺包下逐字节复跑。

## 3. 证据缺口（E-1 未闭，阻断闭合采认）

- 远端列出但**未交付**：`inventory.json`（声明 SHA `bdeab730…`，为 `close_tail.py` 的 `INV` 与 `verify_closed.py`/`restore_closed.py` 必需）；五原件中缺 3 件——最终 `integrated/authority/ledger.db`（声明 `ceeae690…`）、段体 `integrated/writer/segments/000000002211-000000002227.jsonl.gz`（声明 `a40b61ed…`）、`recovery_result.json`（声明 `9db15394…`）；实际执行日志/资源与耗时/标记文件内 approval SHA 记录亦仅离线。
- 本轮已查 `/tmp`、`local-archive/`、同步主机 `192.168.1.79:/tmp`：只有旧 v2 CORE `ASM_M7_TD_D05_TAIL2227_PREREG_v2_complete_CORE.zip`（77877183 B）；**未见** `ASM_M7_TD_CLOSED2227_DELTA.zip`（声明 966087 B、SHA `03eee8f4…`）或 `ASM_M7_TD_CLOSED2227_complete_CORE.zip`（声明 78844773 B、SHA `646f9d86…`）。此前两轮远端缺件亦未闭合。
- 因此本审计**不能**独立运行 `restore_closed.py`/`verify_closed.py`，**不能**验证：`inventory.json` 身份；最终 DB 实际 SHA `ceeae690…`；最终 2312 文件的精确库存；旧 8 pack、原承诺与 2227 全历史在最终场逐字节保持；旧五/七表追加关系与头行 `u=a=2227,v=4585`；17 散件确实被回收；旧 `IN_PROGRESS.json`/`inherited_FAILURE.json` 保持且仅新 `RECOVERY_IN_PROGRESS.json` 移除；worker 调用计数（131 validate/1 init/1 ready、0 advance）；实际执行退出码/耗时/峰值与 0 重试；以及重算 JSON 与 `verified.json` 逐字节相等。上述目前均为 A 声明与 A 自有脚本输出，D 未独立复算。

## 4. 非阻断观察（OBS）

- **OBS-1（授权链已证、生效范围有限）**：批准字段与冻结源 SHA 静态匹配，`logs/approval.json` 相对参数文件仅新增实际回读 `a_authorization_commit` 且该提交存在且为闭合提交父提交。传输仍为操作者可信本地 JSON，不构成 Git 签名；传递依赖（M5/M3/M6-A/M7 源）沿用 D 此前 READY 审查范围。
- **OBS-2（远端新段/日志核对为强正面证据）**：新段清单哈希 = D 前轮独立参考计算 `8a778448…`，载荷 = D 从既有 `plain` 拼接的 `7cf37789…`，因此即使离线包未到，也可确定授权闭合操作没有新增机器推进/参考/单位；所缺的是对最终持久化状态与完整执行的独立复算。
- **OBS-3（时点与权限）**：本审计仅是对已发生闭合事件的证据后审；D 未、也不得按授权重跑 `close_tail.py`。PARTIAL 状态下沿用 A 自身约束“D 后审通过后才裁决 132..144”，并额外要求：在 D 完成全量包复算前，不得推进 2228、不得重算参考、不得发布动态第九组、不得替换 M5。闭合若最终采认，仅是新工程恢复能力（未完成观察/归档尾无损闭合到完整131拍边界）的证据，**不是新自然演化证据**。
- **OBS-4（未测侧）**：活动尾在线运行中断/掉电/并发、全链整机准入、132..144 扩展、第 9 组动态承诺均未验证；M5 仍唯一正式权威，9a 有界、9b/10 与 I1/I2 未过，冻结物理、CI/部署暂停。

## 5. 正式裁决

- **授权链与批准绑定静态核对**：PASS（限域；`277be85` 授权文本、`tail_close_parameters.json`、`logs/approval.json`、冻结三 SHA、父提交与回读字段一致）。
- **远端可核闭合原件**：PASS（限域；新段清单 `8a778448…` 与 D 独立参考/既有 plain 载荷 `7cf37789…` 一致；五操作日志 SHA `2da99c41…` 与冻结白名单、token 转移、终点 `(2227,2227,4585)` 一致；无 advance）。
- **实际闭合完整证据与独立复算**：**PARTIAL / 待补**（`inventory.json`、3/5 原件、执行日志与 DELTA/完整 CORE 未送达；`verified.json` 仅校验内部自洽与声明 SHA，未独立复跑）。
- **阻断性缺陷：可核范围内无。** 证据交付缺口阻断“闭合完成”的采认；非源码或逻辑矛盾。

**结论**：D 对 M7-T-D 第131拍实际闭合给出 **PARTIAL（限域）**——授权链与远端两原件核对通过，完整离线证据包到位前不采认闭合结果；须补交 DELTA（声明 SHA `03eee8f4…`、966087 B，继承已审 v2）或完整 CORE（`646f9d86…`、78844773 B），D 再按 `restore_closed.py`/`verify_closed.py` 全量复算（2312 文件、`verified.json` 逐字节、最终 DB/旧行/历史/回收/日志）后才可讨论闭合 PASS 与后续 132..144 授权。0 新增 machine advance，M5 唯一正式权威，9a 有界、9b/10 与 I1/I2 未过，冻结物理、CI/部署暂停。
