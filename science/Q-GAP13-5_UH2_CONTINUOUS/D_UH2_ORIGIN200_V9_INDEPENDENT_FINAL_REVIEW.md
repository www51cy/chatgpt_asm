# D 独立复审：UH-2 origin200 long runner v9

日期：2026-12-28（委方会话日期）  
结论：**BLOCKED_NOT_ADMITTED**  
受审精确提交：`d7ebc47efb2503d8c979348fc9aa0030b7c894e7`

## 一、角色、范围、证据

D 为本轮另设的独立逻辑审计执行者，未参与 v9 的构造或 A 的 v9 范围裁决；在共同物理执行环境中的独立审计 scratch 工作，不等同于另一台持久化宿主或经外部身份系统认证的 D。审计使用 GitHub 精确提交的 blob，并逐字节复核文件 SHA256，隔离测试仅使用本地归档与 `file://` 的非生产 Git 分支。不能据此证明候选宿主 `d282-run:9935e1ac4ec6c9c7` 的实际端点、磁盘、配额或长程恢复。不复开已经裁定不必要的通用分布式门禁；以限定单宿主合作式范围的科研证据和安全停止为判断边界。

| 文件 | 精确 SHA256 |
|---|---|
| `uh2_origin200_long_runner.py` | `8690d8eccff3224e7f186d941465408eb4e356eca71abaedb9f68504ea0d33a5` |
| `uh2_i08_segment_publication.py` | `471585e214fdfc0b814915451c34ae5636744bccfa638bd4fbfba0c116dd06d2` |
| `verify_uh2_origin200_long_runner.py` | `8617c9cd8a290d54ecfc0af3cd28f90408ca01cfba6c7fe31ea3718ede707c97` |

正向核验：runner 558–569 行，生产路径先校验 D/用户一般绑定及生产范围，再选择真实 step 入口；724–748 行 CLI 模式互斥；601–633 行全局/本地/镜像 claim 顺序后才初始化生产 ref；636–677 行逐拍 attempt 先于调用，已有档案观察器与 close chain、STAGED 冷回读存在。验证过上述代码结构，不等于实际部署通过。无真实 D 准入/用户授权，不执行该生产入口。

## 二、阻断 1：全程回执的确定性不可完成（P0）

runner 35、40 行冻结段长 128、回执 cap 64 KiB；68488 拍恰需 536 段。publisher 211 行每段必须记载 64 hex head、64 hex manifest SHA、40 hex staged commit、40 hex published commit。仅这四个值净字符总量即 `536×208=111488 B`，未计 JSON 或其它字段，已大于 `65536 B`。runner 692–695 行成功结果内嵌完整回执表并在超 cap 时拒绝；697–707 行失败结果亦内嵌同表；541–555 行三个回退均先判定同一 64 KiB 上限。

D 独立夹具以仓库已有 v8 集成结果中真实一段回执形状构造全部 536 个逻辑段，最小失败对象 539603 B；在该代表性形状下，第 66 段已有超 cap（不是对实际生产精确阈值的预测）。调用原 `persist_failure_receipt`，三路径全为 `ValueError: failure receipt exceeds cap`，实际写入尝试 0。该反例即使远端容量无限也成立，故不得以安全停止策略掩盖。必须每段持久化有界回执及 hash-chain、终局/失败回执保存固定大小摘要与最后已确认远端头，验证长至 536 段及故障回退；不能只增加一个未经完全证明的 cap。

## 三、阻断 2：Git 写入不受写前容量约束、异常残件可能漏计（P0）

adapter 91–114 行 `initialize` 的普通 mkdir、git init、写 STATE、git add/commit/push 和冷回读，119–127 行才扫描/检查 scratch；128–138 行 `fresh` 先运行 git init/fetch/checkout，再 measure；143–149 行 `transition` 仅更新前后 measure，中间实际调用原 I08 CAS。锁定的旧 driver 30–46 行直接写 data、`git add -- DATA`、commit/push，未进入 runner RunStorage 的逐操作 project/checked 保护。adapter 168 行 pack 目录直接 mkdir；runner 701 行失败时仅保存当前 storage.snapshot，没有强制对失败操作所留下的 writer/cold/git 对象重新扫描。注释也承认 Git 的临时高水未被证明（121 行）。

因此 `SAFE_STOP_AT_STORAGE_BOUND_NO_RETRY` 不足以保证生产的 Git 写入前停止。例如一次 fetch/checkout 在磁盘耗尽前保留新对象、随后非零退出，代码在 measure 前异常退出；已写文件不会进入当前账本（另有 `self.failed` 状态可表明 publication uncertainty，但不是准确计账）。A 本轮独立小容量实测亦观察到 128KiB 隔离 Git 初始化在超限后才测得 458752 B 并拒绝，此实测由 A 保存，D 此处只引用 A 告知的具体数值作为交叉核验，并非 D 重复运行宿主试验。

需要在限定单宿主范围内明确 Git scratch 的实际可执行额度机制、每段写前预留保守上界/独立有界空间，任何 Git 失败保存残件、重计已知分配并标记未知，留出失败回执空间，验证超限/中断后不触发下一拍、不重试。不能把 Git 成功后的扫描描述为写前硬约束。既有 9.5GB 与目标 GitHub 长程容量仍未得到替代验证。

## 四、阻断 3：最终 PUBLISHED 科研证据未逐字节复核（P0）

adapter 179–195 行对 STAGED 冷副本逐字节核验，包括所有 chunk SHA、manifest 和还原字节。之后 197 行通过 `transition` 执行旧 I08 CAS：旧 driver 39–46 行 `put STATE`、`git add -- DATA`，只检查 staged diff 非空、提交父亲与远端头，不检查实际 diff 仅允许 STATE。adapter 198–199 行最终 PUBLISHED 冷回读仅比较 STATE，205–211 行随即退休 scratch 并记录成功。runner 679–681 行终局 audit 比较本地与早先 STAGED 还原出的 cold archive，不检查最终 PUBLISHED Git 树。

D 实际零原生反例：
1. 用既有 JCC1b 原始第 1 拍并仅做 ingest + read-only observer，建立隔离 `file://` bare Git，分支 `test/uh2-i08-d-v9-published-integrity`。未调用 runner 生产入口，也未创建任何 claim。
2. 真正完成 STAGED Git 提交与独立冷读后，于 writer 的 PUBLISHED 转移前人为模拟一次单字节写入损坏，翻转当前段一个 191 B 对象首字节，不在远端直接变更任何文件。后续执行原始 transition、cas、fresh、publish 代码。
3. 发布仍报告成功，实际 bare Git tip 正确等于回执的 published commit、STATE 为 PUBLISHED、local 与 cold archive 审计完全一致（47 字段），scratch 退休。但最终 PUBLISHED 树中原始对象 SHA 已改变：
   - manifest 声明且 STAGED 实物 SHA：`02da818d6878abd16b74525a89f7006e8e68ecf0cca5dd54756ea2d19f5e3cc8`
   - PUBLISHED 实物 SHA：`b46abfff0806aac51b6348c417e502b348a20dd06e1413426afa05376d0db01b`

这不是声称 GitHub 实际发生损坏，也不是要求抗恶意管理员；这是合作式科研过程中的写入/字节不一致故障反例，证明 v9 仍会把不可按 manifest 还原的最终 ref 误判为 PUBLISHED。需约束 PUBLISHED commit 的 diff 仅为 STATE，且在实际最终 PUBLISHED 的独立冷读取中复核当段 manifest、对象与原档字节，之后才退休 scratch、晋升发布段数、写有界回执。负测必须证明上述单字节失配在推进下一拍前被拒绝，且完整保留故障信息。

## 五、次要生产字段与状态一致性问题

runner 232–247 行 D 的 5 个生产字段全部受控，用户端只检查 `production_scope`、`publication_branch`、`capacity_policy`。D hash 绑定使用户可间接确认 D 的 URL/mode，然而若用户文件中明确包含不一致的 `publication_url` 或 `publication_mode` 仍会通过本层校验，与“缺少或不匹配拒绝”的对外契约不一致。原 `validate_production_scope` 隔离测试证实缺这两个字段与显式矛盾字段均 accepted。应定义独立的精确用户字段 schema：要求五字段直接一致，或明文规定仅由 D hash 间接绑定并拒绝任何显式矛盾字段。

runner 739–744 行 `--validate-authority-only` 的 `production_fields_ready` 仅检查 D；它可在用户基础字段已通过但缺全部生产字段时返回真，而实际生产执行的 `validate_production_scope` 会拒绝。D 夹具仅 stub 基础 authority 验证、使用匿名普通字典，不伪造真实凭证，验证了此不一致。应把 D/用户 readiness 分开准确返回，不能把 authority-only 的 true 当作 D 正式准入。

## 六、结论与边界

**拒绝对精确 v9 的正式准入。** 以上三个 P0 任一足以阻断；不得运行 68488、不得签发 D 准入或代替用户作一次性授权、不建立真实 claim 或生产 ref。停止在具体修复与独立反例验证；不重复已完成的通用门禁开发或小规模网络吞吐样本。本轮数据不能认证候选宿主，也没有实际全程配额、吞吐与冷恢复证明。

独立 D 的复查脚本 `d_v9_targeted_counterexamples.py`、原件 `d_v9_targeted_counterexamples_result.json`（归档位置由主窗口决定）记录 `native_calls=0`、`guard_u1r_calls=20944`（包括只读档案观察器的内部调用，并非 step/advance）、`auth_issued=false`、`real_global_claim_created=false`、`production_ref_created=false`。Git 强制 `GIT_ALLOW_PROTOCOL=file`，退出后隔离临时仓库清理，未推送外部测试或生产分支。无需重新计算旧证据，也不对 GAP13/U10/共同 Φ 及 Stage 9b/10 作越界科学晋级。
