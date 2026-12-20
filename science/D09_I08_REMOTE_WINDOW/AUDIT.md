# D · 独立科学审计：I08 通用窗任意暂停远端接续、冷恢复与宿主切换证据

- 角色：D（独立科学审计员）。只读审计，在隔离 `/tmp` 目录复算；**零自然单元、零合成 advance、未设 `D09_NATURAL_AUTHORIZATION` 令牌、未创建固定自然目录、未修改冻结物理/运行器/旧证据、未签发或代签 A 授权**。
- 受审提交：`5c1359654ddc67e5043866d82e5dbcc9964afe13`（通用窗任意暂停远端续跑/终点发布/恢复/负控，含预登记 `9f52d30d34b3406eaa1d3ec62f820ba06b0114e9`、`3e9acd56ceba42fb328c2e4e430ce1b05ac8c76e` 的 2177 发布、`a4d6eb23d812fadfa37ccda2a45ba7a9b3b6c728` 的终点发布）与 `9002932cbcf1d7b8c70018629e134c69c98e502e`（新宿主持久工作卷零拍准入证据，含预登记 `e52620a2ac4d59bcfd765c71719ba58d60bc5ae4`）；继承既有链 `00cd3288d22d965bc72aa68952415db37a07412f`。
- 审计基准 HEAD：`9002932cbcf1d7b8c70018629e134c69c98e502e`。核验程序 [`audit_verify.py`](audit_verify.py) SHA256 `174562b837bd85c355cbae9e89dd5b778d330f77c4e4f10b736a70c68e6f9d16`；21/21 项输出 [`audit_verified.json`](audit_verified.json) SHA256 `474416153cc8cc3e5f1e704f4255ad3da4f51ee32c1910cdfa6dd28f6c350f79`（`naturalUnits: 0`, `execution: NOT_AUTHORIZED`）。
- **总判定：PASS（限域）**。限域=已发布合成夹具的通路/封存链接续、孤立冷恢复、负控拒绝、授权门缺失/畸形拒绝、Git 对象/清单绑定与新宿主准入证据内部一致性。**不是**自然执行/自然尺度/连续宿主窗口/持久服务保证/未发布尾或硬中断恢复/外部可信最新与单写者纪律的证明，也不是 A 授权的签发。

## 1. 提交与文件绑定（独立复算）

- 7 个提交 SHA 与祖先顺序实测一致；`git diff-tree` 与声明一致：`9f52d30d` 仅改 HANDOFF；`3e9acd56` 新增 5 对象（679,109B）+ `run/2177.json` + `LATEST.json`；`a4d6eb23` 改 `LATEST.json`、新增 1 对象（826B）+ `run/4352.json`；`5c135965` 新增本轮 15 个 `window_publish` 文件并改 CURRENT/HANDOFF；`e52620a2` 仅 HANDOFF；`9002932c` 新增 4 个宿主准入文件并改 CURRENT/HANDOFF。
- `window_publish/SHA256SUMS` 13/13、`HOST_ADMISSION_SHA256SUMS` 3/3 全部当前文件 SHA 相符；关键文件内容与对应提交中的 Git blob 逐字节相同（`5c135965` 与 `9002932c` 的文件、`3e9acd56` 的 2177 清单、`a4d6eb23` 的 4352 清单与 LATEST、`a4d6eb23` 全部 39 个对象路径的 blob 对应关系）。
- 冻结件未变：`ee0e271f..HEAD` 对 `continuity/`、`remote_recovery/`、自然运行器冻结包、D 送审目录、`unified/`、`science/D09_I08_CONTINUITY/` 的 diff 为空；`db_increment/`、`large_blocks/`、`admission_v3/` 自 `00cd3288..HEAD` 未变。仓库根固定自然目录 `i08-local-authority-v2` 不存在。

## 2. 清单、封存链、对象与路径

- 2177 清单 SHA `f6d3a4c0…`：schema `ASM-V2-remote-window-1`，previous `82f06daf…`（=`remote_recovery/run/272.json`），anchor `f1de4363…`=`H(J(seal))`；seal `PAUSED`，first=273，prev=`a53a0685…`（=旧 272 anchor），token `u=2177,a=2176,v=4362`（`a=floor(u/272)*272`，`v=2u+ceil(a/272)`），`rawSHA fbe18fd8…`；25 文件/8 目录/26 chunks/24 唯一对象/raw 3,579,436B；活动尾恰为 `store/writer/units/000000002177.unit` 与 `obs/000000002177.unit`。
- 4352 清单 SHA `b06001ee…`：previous `f6d3a4c0…`，anchor `f2b3b850…`=`H(J(seal))`；seal `FIXTURE_END`，first=2178，prev=`f1de4363…`，token `u=a=4352,v=8720`（`a` 终点等于 `u`，`v=2u+ceil(a/272)`），`rawSHA 21a66f22…`；40 文件/8 目录/42 chunks/40 唯一对象/raw 7,096,050B；终点无 `.unit` 活动尾文件。`LATEST.json` 与 4352 清单及对象映射一致（`manifestPath`、`previousManifestPath` 文件 SHA 均核）。
- 旧 V3 绑定：`remote_recovery/run/272.json` SHA `82f06daf…`、schema `ASM-V3-fixture-1`、previous `NEW`、PAUSED/first=1/token `u=a=272,v=545`；旧 V3 `run/4352.json` SHA `54e7bfda…` 与 4352 清单的 `state`（含 identity/image/root/token）完全一致、`rawSHA` 一致；新终点的 36 个 `store/` 文件与旧 V3 清单 36/36 逐文件 SHA 相同。40 vs 旧 39 的唯一差异文件为新增 `seals/000000002177.json`（跨暂停多一份封存），非数据差异。
- 对象复用/新增：2177 24 对象 = 5 新（`3e9acd56` 新增，679,109B）+19 既有（`3e9acd56^` 已有）；4352 40 对象 = 1 新（`a4d6eb23` 新增，826B）+39 既有；两清单并集恰 44 对象、2,847,107B，与 `recovery_receipt.json` 的 44 项逐一相等。全部 44 个对象工作树内容 SHA256/字节数、Git blob SHA1 及 `a4d6eb23:<path>` 的 blob 核对一致；`LATEST.json` 的 40 对象映射等于终点清单引用集合。

## 3. 独立冷恢复与重封装实测（隔离 `/tmp`）

- 从固定提交清单与对象暂存后调用受审 `publish.restore`：2177 恢复成功，返回 proof 与清单一致，25 文件、raw 行数 2177、`rawSHA fbe18fd8…`、`u=2177,a=2176,v=4362`；SQLite `integrity_check=ok`、`runs=(2177,2176,4362)`、`obs=2177`、`units=2178`；活动尾恰 1；冻结 `Run` 冷开 checkpoint 等于 seal state；store 库存 `5405664d…` 等于 seal `files`。
- 4352 恢复成功，40 文件、4352 行、`rawSHA 21a66f22…`、`u=a=4352,v=8720`；SQLite 一致性、`obs=4352`、`units=4353`、无 `.unit` 活动尾；冻结 `Run` 冷开一致；store 库存 `cf7b3501…` 等于 seal `files`；整树库存 `da227d32…` 与 `host_admission.json` 中历史 40 文件副本库存相同（独立绑定）。
- 冻结夹具磁带独立校验：`verified.jsonl.gz` 4352 行全量 SHA `21a66f22…`、前 2177 行 SHA `fbe18fd8…` 分别与终点/暂停恢复的原始行 SHA 相等（暂停前缀与终点全量文件逐字节承接旧 V3 原件）。
- 独立重封装：2177 与 4352 的 `pack` 逻辑结果与发布清单一致（units/files/objects/rawBytes/encodedBytes、proof、每个文件 path/size/raw sha 全部相同；对象数 24/40、encoded 1,090,385B / 2,168,824B、raw 3,579,436B / 7,096,050B）。**但本审计机 Python 3.13.5 生成的非 `.gz` 文件 gzip 压缩流仅在头部第 9 字节 OS 标记与发布不同（发布为 `0x03`、本机 `0xff`；2177 有 17 个、4352 有 24 个），压缩体其余字节逐字节相同，将 OS 字节归一后每个对象与发布对象完全相等**。因此本机重封装的清单 SHA 与发布清单不同（2177 本机 `42c8c0b1…` vs 发布 `f6d3a4c0…`；4352 本机 `bf22c346…` vs 发布 `b06001ee…`），但逻辑内容与证明完全相同。A 的 `repackExact=true` 与“复算清单一致”只在 A 同机 Python 3.12.16 下成立；**跨 Python/压缩器版本的字节级重封装一致不可假设**（详见第 6 节）。恢复路径不受影响（恢复只校验对象哈希与原始文件 SHA）。

## 4. 负控与授权门

- 用重建的 2177 暂停暂存目录实际运行 A 的 `verify.py`：9 项拒绝全部复现（`stale_latest`,`wrong_previous`,`natural_missing_authority`,`corrupt_active_tail`,`missing_active_tail`,`missing_tail_at_pack`,`error_stop`,`busy_writer`,`wrong_local_anchor`），`naturalUnits: 0`，与 `negative.json` 一致。注意该脚本的尾部相关负控从清单中取 `.unit` 路径，只适用于带活动尾的 PAUSED 2177 清单；终点 4352 清单无 `.unit` 文件，直接对终点清单运行会在 `next(...)` 处失败（见第 6 节非阻断观察）。
- D 另做 12 个独立负控全部拒绝且不留下输出目录/固定目录：错 latest（把 2177 清单当 latest 恢复 4352）、错 previous SHA、错 prior 清单字节、origin 缺授权（`RuntimeError: authorization file missing: ...`）、fixture 却传授权文件、改坏终点对象首字节、删除终点对象、暂停副本删活动尾后 pack、`STOPPED_ERROR` 存在、持锁 busy writer、错本地 anchor、错 expected previous。
- 授权门探针：`authorized('fixture', authfile)`、非法 mode、origin 缺文件、畸形 JSON、空 JSON 均拒绝；`window.py origin <缺失授权> NEW` CLI 退出码 1、stderr 含 `authorization file missing` 且固定自然目录未创建；探测前后 `D09_NATURAL_AUTHORIZATION` 均未设置。静态检查：`publish.authorized` 校验 `continuityV2` 的 identity/local/windowTicks=4096/review PASS 及 `science/D09_I08_CONTINUITY/AUDIT.md` SHA（当前 `a296bb30…`，未变），再校验 `continuityRemoteWindow` 的 review PASS、`sourceSHA==sha(publish.py)`（当前 `0c8173bd…`）与 `reviewSHA==sha(science/D09_I08_REMOTE_WINDOW/AUDIT.md)`；该审计文件在本次运行前不存在，故 origin 成功分支未被任何授权触发。适配器/核验/资源/宿主脚本均无 `.advance(`、`w.run(`、设置令牌语句，恢复只用冻结 `Run(... create=False)` 冷开；pack/restore 强制 origin 与 fixture 路径隔离，pack 持 `flock LOCK_EX|LOCK_NB`。

## 5. 宿主切换与证据边界

- 新宿主 44 对象收据：`recovery_receipt.json` 的 44 个对象/字节数/工作树 SHA256/Git blob 与 `a4d6eb23` 提交逐项独立核对通过；`latestChecked/recoveryAfterEnvironmentLoss=true`，`count=44`、`bytes=2,847,107`，与 LATEST/两清单对象并集一致。`wallMs=28,619` 为工具记录，逐对象 `ms` 之和 77,449 不具可加性；实际网络耗时、旧宿主终点下载故障、`/mnt/data` 切换失场及本地收据丢失本身不可在 D 机独立复现。旧宿主 `observed_before_rehost.json` 明确标注 `runSeconds 7.205/8.279`、`coldMs 23,783` 等只是切换前工具观察，原始本地计时/收据不可读，未重跑机器；这些不列为独立验证事实。
- 新宿主持久卷准入证据（`host_admission.json`）内部一致性核对：`adapterSHA=0c8173bd…`、`windowIdentity`、`freezeSHA=44266640…`、派生补丁三字段与当前冻结清单/冻结运行器实算一致；`naturalUnits=fixtureUnits=0`、`continuousWindowVerified=false`、`originAuthorityCreated=false`；零拍 `Run` 新建与冷开状态完全相同（2079B，`I08-origin-v1`，engine/journal/tape 为原始身份，image=root `86926d72…`，`u=a=v=0`，archive=unit `0574eb1c…`，tick/work_remaining/terminal 为 0，MRO `Run/object`）；缺授权 CLI 返回 1；预分配请求 6,000,000,000B、实际块 6,000,005,120B，freeBefore-freeDuring 恰等于分配块，内层 freeBefore=freeAfterRelease，外层 freeBytesBefore=freeBytesAfter（内外差 4096B，为临时目录占块）；历史复制 40 文件/7,096,050B、`sameVolume=true`、逐文件 SHA 与库存 `da227d32…` 一致（与 D 独立恢复整树库存相同）。**这些数值是 A 本机观察，D 不能独立复测其 /workspace ext4 空闲量、内存、0.0054s 块分配耗时或 CLI 缺失授权本地时序**；其中 6GB 是 `posix_fallocate` 稀疏块预分配（0.0054s），**不是 6GB 真实内容写入/吞吐测试，也不是自然规模容量或持久性保证**。A 的裁决“有限容量与当前卷可用性通过”与证据一致，且其 HOST_ADMISSION 自述的其余阻断（持续窗口未证、无未发布尾重算预算、D未到前不签授权）保持。
- 规模/资源模型：`resource.json` 复算一致（N=1,164,297、W=69,632、17 窗 windowEnds 全列、fixture/natural=16x；linear finalRaw 1,898,416,757B、finalEncoded 580,228,694B、twoRawPlusEncoded 4,377,062,208B、totalFullCold 5,299,589,718B、localHoursLinear≈1.2274h；`continuousWindowVerified=false`、`naturalUnits=0`、caveat 标注 non-upper-bound、不含增长/传输/复核）。这些为小夹具斜率外推，非上界、非自然窗承诺；旧 tmpfs 观察空闲 5,088,858,112B 已失场。
- 接口边界（静态+动态一致）：仅接受完整已发布外部 latest/previous 的 PAUSED 或正常终点（fixture `FIXTURE_END`/origin `COMPLETED_EOF`）清单；**未发布尾无重算预算/接口，未封存硬中断或提前终止不能经此恢复**；可信外部 latest、CAS、单写者与执行纪律是外部前提（适配器只读接收并提供锁/链/库存检查，不提供远端原子发布或并发共识）；先前本地适配器源码哈希未落远端，无法独立证明与当前 `publish.py` 的历史同一性，只证明当前源码与两份已发布清单的恢复/逻辑重封装一致（本机 OS 字节条件下详见第 6 节）。无自然执行、无 68,488 自然窗推进、无自然授权。

## 6. 非阻断观察与建议

1. **重封装字节级可移植性**：受审 `pack` 用 `gzip.compress(raw, mtime=0)` 压缩非 `.gz` 文件；Python 3.13.5 与 3.12.16 的 gzip 头部 OS 字节不同（`0xff` vs `0x03`），导致跨版本清单 SHA 不同而内容/压缩体相同。A 的 `verified.json.repackExact=true` 属 A 机事实；若后续把“重封清单逐字节一致”当作跨宿主验收或审计门槛，应固定压缩器/规范化头部，或明确该结论仅限同 Python 版本。恢复语义与现有已发布对象不受影响。
2. **`verify.py` 负控只覆盖带活动尾的 PAUSED 清单**：它对终点清单取 `.unit` 路径会 `StopIteration`；D 已用独立终点负控补齐，建议后续版本参数化尾文件选择或分暂停/终点两套。
3. `recovery_receipt.json` 逐对象 `ms` 之和 77,449 ≠ `wallMs` 28,619（并发取数与额外开销），勿把逐项之和当墙钟或吞吐；`observed_before_rehost` 的旧宿主耗时仅是残留工具观察，原始收据不可核。
4. 终端清单比旧 V3 多 `seals/000000002177.json`（40 vs 39 文件）；36/36 store 原件、state/token/rawSHA 均与旧 V3 相同，无数据分歧。
5. `host_admission.json` 外层 free 与 reservation 内层 free 差 4096B（临时目录占块），属测量点差异；6GB 仅块预分配不能替代真实写入/持续时窗测试。
6. `publish.authorized` 只绑定 `publish.py` 当前 SHA 与本审计文件及上一份 D 审计文件；建议 A 的未来授权文档同时显式绑定相关提交与 `verify.py`/`resource.py`/冻结身份，避免只绑定单一适配器文件。任何授权绑定本审计时须引用本文件提交后的实际 SHA 和 `publish.py` SHA `0c8173bd…`。
7. 全部 44 对象与 `LATEST.json` 的映射关系被 `recovery_receipt` 覆盖（含 4 个 2177-only 既有对象）；LATEST 本身只列终点 40 对象，两者集合差异是设计使然而非不一致。

## 7. 维度结论（均限上述范围）

| 维度 | 结论 | 独立依据 |
|---|---|---|
| 授权门 | PASS（限域） | missing/malformed/empty/fixture+authfile/bad mode 全拒；CLI 缺授权 rc=1 且不建固定目录；静态 review/source/reviewSHA 绑定与无 advance/设令牌检查；**A 授权未签发，本审计不代签** |
| 暂停 | PASS（限域） | 2177 PAUSED 清单/封存链/活动尾各 1/`u=2177,a=2176,v=4362`/冻结 Run 冷开/库存守恒；删尾 pack、busy、STOPPED_ERROR、错 anchor 拒 |
| 终点 | PASS（限域） | 4352 `FIXTURE_END`/`u=a=4352,v=8720`/无尾/rawSHA `21a66f22…` 与旧 V3 state/token/store 36/36 一致；冷恢复成功；stale latest/坏对象/缺对象拒（D 终点评测） |
| 尾、previous、latest | PASS（限域） | 272→2177→4352 清单 SHA 与 seal prev/first 严格衔接；LATEST 指向真实 4352 清单并拒绝把旧 272 当 latest；活动尾不缺失；**未发布尾/硬中断仍无预算与接口** |
| 全态 | PASS（限域） | 25/40 文件全恢复、SQLite 完整性/runs/obs/units 计数、原始行前 2177 与全量 4352 SHA 等于冻结夹具磁带、冻结 Run checkpoint 相等、整树库存绑定 |
| 宿主切换 | PASS（限域，证据一致性） | 44 对象/字节/gitBlob 交叉核验；两清单恢复与逻辑重封装可复算；新宿主持久卷零拍/容量/块预分配/40 文件复制内部一致；**切换事件、网络耗时、持续窗口与自然容量未独立证实** |
| 证据边界 | 如实声明且不扩大 | 旧宿主耗时/原始收据、6GB 写吞吐、连续执行时长、69632 窗自然规模、未发布尾/硬中断恢复、旧本地源码历史同一性、外部 latest/CAS/单写者纪律均不在本 PASS 范围 |

## 8. D 执行边界与后续

- 本轮 D 只运行只读复算与 `/tmp` 隔离恢复/重封装/负控：`naturalUnits=0`、未推进任何 fixture 单元、未创建 `i08-local-authority-v2`、未设置令牌、未改冻结运行器/物理/旧审计/旧送审件；新增仅 `science/D09_I08_REMOTE_WINDOW/{AUDIT.md,audit_verify.py,audit_verified.json}`。未签署或伪造任何 A 授权/裁决。
- 后续由 A 决定：若仍要进入唯一一次 68,488 拍自然谱系，需 A 另核实**可核实的持续宿主时间窗口**、每窗远端发布频率/资源预算、**事前未发布尾重算预算与独立审查**，并签发独立授权文档绑定当前适配器源码 SHA `0c8173bd…`、上一份 V2 审计 SHA `a296bb30…` 与本审计提交后的实际文件 SHA。**本 PASS 不解除自然阻断**：M5 唯一正式权威、9a 有界、9b/10 未过、自然执行 `NOT_AUTHORIZED`。
