# D · 独立科学审计：未发布尾恢复预算候选 + 外部 CAS 租约演练（限域 PASS）

日期：2026-12-20
审计角色：D 独立科学审计员（只读；零自然；不代签科研经理授权）
受审范围（本轮远端 7fabe7c4 及其分支）：

- `35710580`（预登记 `fbbf57df`）：`window_publish/TAIL_BUDGET.md`、`tail_budget.py`、`tail_budget.json`、`TAIL_BUDGET_SHA256SUMS`。
- `7fabe7c4`（预登记 `6678cfe6`）：`window_publish/LEASE_REHEARSAL.md`、`lease_rehearsal.py`、`lease_evidence/` 下 8 个文件、`LEASE_REHEARSAL_SHA256SUMS`，及远端隔离分支 `i08-window-lease-rehearsal-20261220` 的真实提交 `4be6bc6f → 9a0c2d99 → 9e48e235`。
- 前序基线：D 前轮提交 `371d7f66`（`science/D09_I08_REMOTE_WINDOW/AUDIT.md`，SHA256 `4a73de20…`）与 V2 联审 `science/D09_I08_CONTINUITY/AUDIT.md`（SHA256 `a296bb30…`）均未改动。

**结论：两份送审均通过限域独立审计（PASS，限域），共 84 项检查全部通过。**
工程与证据层面，预算算式、上界、停止义务、负控、真实远端 CAS 事务与冷删除重拉票据一致，均由 D 独立复算或独立核对。**本审计不构成自然运行许可，D 未签发任何授权；自然仍为 `NOT_AUTHORIZED`。**

---

## 1. 提交与文件绑定

- 本地/远端主分支 HEAD 均为 `7fabe7c4cb9865f3639dc47ab40edf673b2e01b5`；远端演练分支 HEAD 为 `9e48e23544a8150c670bd6fb8f61848ee6e7631c`（`git ls-remote` 实查）。
- `371d7f66..HEAD` 变更恰为 17 个路径：仅修改 `CURRENT.md`、`artifacts/D09_I08_ORIGIN144/HANDOFF.md`，其余 15 个均为 `window_publish/` 下新增文件；无删除、无受保护路径（冻结物理、`continuity/`、`remote_recovery/`、运行器冻结、既有 `publish.py`/`verify.py`/`resource.py`/`run/`/`objects/`、旧 `science/` 审计）改动。
- 两份 `SHA256SUMS` 逐文件复算全匹配：`TAIL_BUDGET_SHA256SUMS` 3 项；`LEASE_REHEARSAL_SHA256SUMS` 10 项。
- 工作树仅新增本 D 审计目录下文件；无 `__pycache__` 写入 `window_publish/`；仓库内不存在固定自然目录 `i08-local-authority-v2`。

审计程序与结果：`science/D09_I08_REMOTE_WINDOW/tail_budget_audit_verify.py`（SHA256 `c45ae43a…`）；结果 `tail_budget_verified.json`（SHA256 `8b72706e…`）。

## 2. 未发布尾恢复额度候选（数学与结构预检）

**常数绑定冻结源，非仅信 A 的 JSON：**
- 由 `artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE/natural_runner.py` 读取：`TICKS=68488`、`UNITS_PER_FULL_TICK=17` ⇒ `NORMAL_UNITS=1164296`、`EOF_INDEX=PHYSICAL_UNITS=1164297`。
- 由 `continuity/window.py` 的自然窗公式 `end=min((r.index//69632+1)*69632,n.PHYSICAL_UNITS)` 绑定 `W=69632`（=4096×17）。

**独立枚举（D 自己的实现）：**
- `u∈1..1164296` 全部 1,164,296 个正锚均枚举；`end(u)=min((u//W+1)*W,N)`，`charge=end(u)-u` 落于 `1..69632`，最大 69632、最小 1。
- 17 个逻辑窗边界与 `tail_budget.json` 完全一致：前 16 窗各 69,632，末窗 `1114112→1164297` 为 50,185，总和服务于 `N=1164297`。
- 最坏物理调用上界 `N+W=1,233,929`；接受自然轨迹仍为 `N` 个唯一索引。按候选口径，失败尝试可能已推进但未发布的区间保守按整段 `b-u` 计费；一次可证失场后全局仅一张恢复票，额外物理调用 ≤ `b-u ≤ W`，故 `N+W` 上界成立。**此界依赖：失败尝试不越过原窗上界 `b`、无第二次重试、已发布前缀不重算**——候选停止规则与单票规则已明确这些前提。
- 13 项假设票据负控（无首锚/终点/过期 latest/错锚/重复票/仍有进程/未知基础设施/科学失败/未读回/重放已发布/跳前缀/越界/fixture 冒充 origin）在 D 实现与 A 实现中均被拒绝，且输出集合一致。
- 真实已发布合成链 `272 → 2177 → 4352`：`previous`、封存 `prev`、`first`（273/2178）、units、`token.u=2177` 全部核对；`midSHA=f6d3a4c0…`、`endSHA=b06001ee…`、`newUnits=[1905,2175]` 与 JSON 一致。
- 以正确参数顺序（`mid, terminal, base`）运行 A 的 `tail_budget.py`，标准输出与提交的 `tail_budget.json` **逐字节相同**。
- 资源线性算数核对：既有 A 模型 `totalFullColdLinear=5,299,589,718` 字节，双倍 10,599,179,436 字节，与“≤10.5992 GB”口径一致；这是 A 的线性模型而非独立测量，且 `continuousWindowVerified=false`、`naturalUnits=0`。

## 3. 外部 CAS 租约真实远端演练（限域 fixture）

- **分支与提交链真实**：演练分支从已发布 `3e9acd56` 建立，`4be6bc6f → 9a0c2d99 → 9e48e235` 父链正确；`3e9acd56..9e48e235` 只新增 `lease_rehearsal/STATE.json` 与 `CAS_CONTROL.json` 两个路径，未改发布清单、对象、封存或冻结件。单提交检查：`4be6bc6f` 仅加 `STATE.json`，`9a0c2d99` 仅改 `STATE.json`，`9e48e235` 仅加 `CAS_CONTROL.json` 且 `STATE` blob 不变。`sourceHead=3e9acd56` 即分支基点。
- **证据与分支内容同源**：`lease_evidence/latest.json` 字节等于分支 `LATEST.json`（SHA `c88f6173…`）；`lease_evidence/manifest.json` 字节等于已发布 `run/2177.json` 与分支同路径文件（SHA `f6d3a4c0…`）；`latest.json` 指向的 24 个对象均存在且 SHA 匹配，`previous` 指向 `82f06daf…` 且与 `remote_recovery/run/272.json` 相符。
- **独立重算票据字节**：D 以独立实现按 `latest.json`、`manifest.json`、分支名与 `sourceHead` 重算初始票与恢复票，结果与 `initial.json`、`reserved.json` **逐字节一致**：
  - `attemptID=849cbb30…`，`status=ATTEMPT_RECORDED_NO_EXECUTION`，`ticketsUsed=0`，`execution=NOT_AUTHORIZED`；
  - `recoveryID=0fef217a…`，`ticketsUsed=1`，`chargedUpperBound=4352-2177=2175`，分类 `SIMULATED_INFRA_LOSS_NO_MACHINE_RAN`。
- **远端 blob 与提交对应**：`STATE.json` 在 `4be6bc6f` 的 blob `5648d1dd…`、SHA256 `f2f11486…` 与 `initial.json`/`attempt_receipt.json` 一致；在 `9a0c2d99` 与 `9e48e235` 的 blob `da232240…`、SHA256 `fc4cf903…` 与 `reserved.json` 一致。`CAS_CONTROL.json` 内容确认控制提交未改状态。
- **远端 CAS 观察记录内部一致**：`remote_receipt.json` 的尝试提交 `4be6bc6f`、补票提交 `9a0c2d99`、旧期望 HEAD 失败后实际 HEAD 仍为 `9a0c2d99`、正确期望 HEAD 后为 `9e48e235` 且 `stateBlob=da232240…`，与当前远端分支历史和数据一致；记录的 `stale` 失败目标提交 `03b18082…` 不在仓库对象及可达历史中（与旧期望推送被拒一致）；`machineUnits=0`、`authorized=false`。
- **负控与脚本复现**：A 的 `verify.py` 输出与 `verified.json` 逐字节一致；12 项负控消息全部由 D 独立复现；另 5 项 D 追加负控（指针 previous 不符、manifestSHA 不符、状态 latest 被改、ticketsUsed 被改、status 被改）均被拒绝；恢复票与初始票的 SHA256 与 `restoredSHA256` 一致。

## 4. 边界与非阻断观察

1. **`tail_budget.py` 只是数学/结构预检，不是运行门或授权**：`ticket()` 的 `mode`、`actual_latest`、锚、`old_process_dead`、`infra_loss`、`scientific_error`、`receipt_readback`、`reserved` 均为调用方提供的受信事实；代码不访问网络、不核真实 GitHub、不读授权、不执行单元。文档已说明；正式自然执行必须在外部强制 CAS 登记、读回、单写者和授权绑定。
2. **单次恢复消费由外部 CAS 承担**：数学函数中 `reserved` 是入参，不是不可变外部状态；正式流程必须保证票登记后不可返还（即使重试未启动），并绑定本次受审提交、D 文件与冻结源。
3. **演练为 fixture 限域**：`lease_rehearsal.py` 只接受 `mode=fixture`、`PAUSED`、`u<4352`，`last` 固定 4352，演练收费 2175 是 fixture 终点减去 2177，**并未演练自然窗界 `b=min((floor(u/W)+1)*W,N)` 或 69,632 额度**。它证明的是真实远端 CAS/读回/冷取票据的事务机制，不是自然预算实现；演练票不是自然运行令牌。
4. **租据校验深度为结构层**：源码对收据只验 `stateSHA`、`verifiedReadback` 布尔与 `commit` 长度 40，未验十六进制、提交存在性、`gitBlob` 一致性或 `sourceHead` 关系；本轮实际证据的这些关系已由 D 独立对账（blob、提交、分支历史均匹配）。正式使用时外部程序必须自行核验并固定这些字段。
5. **旧期望 HEAD 失败响应为通用 `UNKNOWN`**：无法重放历史失败推送；证据支持“观察到的引用未移动、随后正确期望推送成功、状态 blob 不变”的本次序列，不证明通用并发或平台安全保证（文档已自我限定）。
6. **模拟失场与旧进程已死是外部标签**：本次无真实故障发生，三次提交相隔约 44 秒；不证明自然运行时的真实进程终止、单写者锁或持续宿主时间。实际每窗可用时长、17 窗连续运行保障仍 OPEN。
7. 预登记 `fbbf57df` 只在 HANDOFF 中写入预算政策文本，候选程序与实算文件在下一提交 `35710580` 才固化；顺序符合“先预登记后实现”，但预登记提交本身不含程序 SHA，属非阻断记录性观察。
8. `tail_budget.py` 的 `verify` 位置参数实际顺序为 `mid, terminal, base`，文档未明示；按正确顺序复跑后输出逐字节一致，无证据影响。

## 5. 各核验维度与结论

| 维度 | 结果 | 说明 |
|---|---|---|
| 提交/文件/摘要绑定 | PASS（限域） | 17 路径精确、两份 SHA256SUMS 全匹配、旧审计与冻结件未改 |
| 预算算式与全局上界 | PASS（限域） | 1,164,296 正锚穷举；17 窗；charge≤69,632；N+W=1,233,929 |
| 票据结构与停止条件 | PASS（限域） | 13 项负控 D/A 一致拒绝；只作结构预检，无真实授权门 |
| 真实已发布合成链 | PASS（限域） | 272→2177→4352 previous/封存/first/token 全合 |
| CAS 初始票与恢复票 | PASS（限域） | 独立重算逐字节一致；12+5 项负控拒绝；票已消费 |
| 真实远端分支与冷取证据 | PASS（限域） | 分支提交/父链/blob/清单匹配；失败旧期望未移引用，正确期望形成 9e48e235 |
| 授权与执行边界 | PASS（限域、零自然） | 无自然目录、无新自然单元、`machineUnits=0`、`authorized=false`、`NOT_AUTHORIZED` |
| 证据边界/未证事项 | 已列明 | 旧期望失败不可重放；模拟失场非实际故障；fixture 票≠自然许可；持续宿主时间仍 OPEN |

## 6. D 本轮执行边界与给 A 的下一步

- D 本轮仅只读核验与在 `science/D09_I08_REMOTE_WINDOW/` 写入本审计及验证程序/结果；未运行任何自然或合成推进，未设置自然令牌，未创建固定自然目录，未修改冻结物理、既有对象或旧审计，未代签 A 授权。
- 若 A 后续拟使用本候选，任何自然授权必须显式绑定：本轮实际受审提交 `35710580`/`7fabe7c4`、承载证据的提交、本审计提交后的文件 SHA、D 前审 `4a73de20…` 与 V2 联审 `a296bb30…`、冻结源 SHA 及真实宿主报告；并满足外部 CAS 票据前置、单写者、失场证据和停止义务。
- **本限域 PASS 不是自然预算许可。** 实际持续宿主时间、17 窗时长与可用容量、真实外部票据的正式流程仍需单独落实与（如适用）另审；M5 唯一正式权威不变，9a 有界，9b/10 未过，自然 `NOT_AUTHORIZED`。
