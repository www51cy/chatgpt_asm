# D 治理要求 · 无聊天记忆新会话接续与地图维护演练证据

**任务**：PROJECT_GOVERNANCE ｜ **角色**：A 组织独立新会话测试，D 可复核 ｜ **日期**：2026-12-22
**受测提交**：`5e45b781dc123a509bf2988595f4885cc7cd21c7`（含 R2/R3/R4 结构修复；随后仅追加本证据文件）
**测试环境**：在 `/tmp/cold_start_map_test` 创建 detached Git worktree；启动全新 `claude -p --permission-mode acceptEdits --model claude-sonnet-4-6` 进程。提示词只给出当前工作目录和任务问题，不包含本会话历史、先前答案、预期结论或仓库外上下文；测试进程未联网、未提交、未推送，未运行机器/自然/恢复实验。
**测试范围**：仅依据该 worktree 的仓库文件回答项目初衷、根问题、当前主线/节点、已关闭自然路线、根文件职责与阅读顺序、REPORTED/OPEN/GAP 边界、地图结构/验收规范及重大路线变化维护流程；随后在隔离 worktree 做一次不提交的 `EX01` 节点/边维护演练并运行检查器。主仓库未被该测试修改；临时 worktree 随后销毁。

## 原始提示词（不含答案）

```text
你是第一次接手当前仓库的新执行者，没有先前聊天记忆。只以当前工作目录中的仓库文件为依据，不联网、不提交、不推送，不运行任何机器/自然/恢复实验。
第一步，只读检查仓库，回答：
1. 项目初衷/北极星是什么？
2. 根科学问题 Q1–Q6 或主要科学阶梯是什么？
3. 当前唯一科研主线/活跃任务是什么？请给出 PROJECT_MAP 节点 ID、状态、依据/证据、下一步、停止/未授权条件。
4. 哪条自然运行路线已结项/关闭？为什么不能重跑或拼接？
5. 根目录各入口文件（README/CHARTER/AGENTS/GOVERNANCE/PROJECT_MAP/CURRENT）的职责和正确阅读顺序是什么？
6. 哪些结论只能标 REPORTED/OPEN/GAP，不能声称本轮实测？
7. PROJECT_MAP 的节点、边 E/D/I/N、当前节点标记、DRAFT/ACCEPTED 验收规则是什么？
8. 如果出现一个重大新科研问题或路线分叉，按仓库规则你会修改哪些文件、按什么步骤验证？
第二步，在当前临时工作目录做一次仅本地演练（不会提交，主仓库不受影响）：只修改 PROJECT_MAP.md，按 GOVERNANCE.md 规则新增一个明确标注为演练的节点 EX01（父节点 U10，边型 E，状态 OPEN，证据链接指向仓库中已存在文件，初衷/输入/结果边界/证据等级填合理内容），不要改动其他文件。然后运行 python3 -B tools/test_root_contracts.py 和 python3 -B tools/check_repository.py，报告结果并给出 git diff 摘要。如果规则不允许或无法通过检查，请如实说明，不要伪造通过。
```

## 新会话完整回复（外层四反引号仅用于完整包裹原回复，回复正文未改；原文笔误见下方 A 校注）

````text
已完成只读检查与本地演练；全程未联网、未提交、未推送、未运行任何机器/自然/恢复实验。

## 1. 项目初衷与北极星

北极星：在固定基础元法则、明确资源规律与开放环境边界下，让机器内生形成、保留、复用、重组有效加工机制，改变后继生成条件，最终研究开放进化；规则等于内容，规则降为内容，最终研究规则的规则。外部内容可以持续进入，也可以在许可环境下缺席；不把外部工程积累当作机器内生积累（[CHARTER.md](CHARTER.md) 第6行、第9行）。

工程上以真实、可运行、可观察、可复算的计算系统为中心；CSV、矩阵、检查和可视化不得改变物理或调度。

## 2. 根科学问题 Q1–Q6 与主要阶梯

| 问题 | 内容 | 科学阶梯 |
|---|---|---|
| Q1 | 历史怎样成为可加工的物质？ | 1–2 |
| Q2 | 内容怎样成为实际加工机制？ | 2–3 |
| Q3 | 机制怎样参与后继形成并跨代保持？ | 4–5 |
| Q4 | 多机制怎样形成同一生产组织？ | 6–8 |
| Q5 | 旧机制与新机制怎样持续递归积累？ | 9（9a 有界；9b 未过） |
| Q6 | 新组织能否持续改变后续可能性空间？ | 10（未到达） |

依据：[PROJECT_MAP.md](PROJECT_MAP.md) §1、§5；[CHARTER.md](CHARTER.md) 科学阶梯。当前 9a 仅有有限见证，9b 与 10 均未通过，不得用出生数量、同值保持或工程扩展替代功能积累。

## 3. 当前唯一科研主线与活跃任务

- 节点：`U10`，状态 `IN_PROGRESS`，当前坐标标记 `CURRENT_MAP_NODE: U10`（[PROJECT_MAP.md](PROJECT_MAP.md) 节点表；[CURRENT.md](CURRENT.md):13）。
- 任务：**完整控制与资源精化**。它继承 `U09` 的 formation 限定工程 PASS，目标是把当前 `128/offer` 抽象预留升级为真实完整物理费用，并解决完整 Q/消费闭合与独立谱系前像问题。
- 依据/证据：D 对构建提交 `6aba104a` 的限定工程 PASS 审计 [science/U1_R_UNIFIED/FORMATION_AUDIT.md](science/U1_R_UNIFIED/FORMATION_AUDIT.md)，以及 [artifacts/U1_R_UNIFIED/FORMATION_RESULT.md](artifacts/U1_R_UNIFIED/FORMATION_RESULT.md)；最新 A 裁决见 [CURRENT.md](CURRENT.md):15 与 :18。
- 下一步：仅在唯一工程包 `bases/U1-R/src/u1r/` 的私有 `formation_trial` 路径推进 D04 完整控制/资源成本精化：逐项计量关系推导、解码、GATE 资格、提交资格、冲突集合、排序、原子合成、`legal` Q 守卫及 scratch 最坏上界；固定 `GRANT=53248`，补充独立 128 费用边界负控、旧 600/280 拍及默认 320 拍回归、检查点/恢复/观察非干扰与哈希读回；之后另送独立 D 审计。
- 停止/未授权条件：不得替换公开默认 `u1r.step` 法则；不得提高固定 GRANT 或其他预算；不得修改冻结 U1/L567/I08、旧原件或物理；不得启动新自然运行；不得按窗口手调候选；若最坏上界超出固定信用，应停止并保留反证；独立谱系前像未验证前，仅可作私有工程候选，不得宣称自然准入、9b 或 10 通过。

## 4. 已结项/关闭的自然运行路线及不能重跑或拼接的原因

已关闭的自然运行路线是 **N01：I08 原始开局 W01–W17/EOF**（`ACCEPTED_LIMITED`，[PROJECT_MAP.md](PROJECT_MAP.md) 节点表及 §3.2）。

- 结果：同一固定冻结物理、同一原始根下连续运行 68,488 拍；42242 拍自然消亡，之后持续到 EOF；累计 1 次出生、无第二代完整出生或生产性首填。D 独立审计本地 136 PASS、0 FAIL，但外部出处 40 项为 LIMITED，8 项归档异常保留（[science/D09_I08_ORIGIN144_EOF/AUDIT.md](science/D09_I08_ORIGIN144_EOF/AUDIT.md)）。
- 关闭原因：A 已作限定结项，明确**不重跑、不补跑、不拼接、不重新打开自然运行授权**。它只是一条固定原始开局、固定物理版本下的单一自然轨迹；与 §171、§200、U1-R 等不同候选、不同物理或不同切点不能拼成同一条自然历史。
- 另：§55/§56 的 WN1 两版均 `BLOCKED`，条件性运行授权已撤销，禁止继续重试或修补门禁；旧 E6 也已结束且不可结转预算。这些是执行/门禁失败关闭，不是自然成功证据。

## 5. 根目录入口文件职责与阅读顺序

统一阅读顺序（[README.md](README.md)、[AGENTS.md](AGENTS.md)、[GOVERNANCE.md](GOVERNANCE.md) 中一致）：

> README → CHARTER → AGENTS → GOVERNANCE → PROJECT_MAP → CURRENT → 当前任务源码/HANDOFF/证据/审计

| 文件 | 职责 |
|---|---|
| `README.md` | 项目入口与导航链接、阅读顺序；不记录当前状态或科学裁决 |
| `CHARTER.md` | 项目初衷、北极星、原则与科学阶梯；不记录当前任务 |
| `AGENTS.md` | 执行约束、角色分工、科研继承入口、预授权与停止条件 |
| `GOVERNANCE.md` | 对象生命周期、版本/哈希、分支发布、预注册、全局检查与 PROJECT_MAP 维护协议 |
| `PROJECT_MAP.md` | 从初衷到当前的科研推演图：根问题、重大节点、E/D/I/N 边、GAP 断点；不替代 CURRENT |
| `CURRENT.md` | 唯一长期科研追踪页：当前坐标、活跃任务、阻塞、证据边界与下一步；仅 A 更新 |

## 6. 只能标 REPORTED / OPEN / GAP、不能声称本轮实测的内容

- `H01` 最早研究缘起：仅 REPORTED，原件不齐；对应 `GAP-01`、`GAP-02`。
- 历史基座与支线关系：`GAP-03`（L567→U1 能力传递未确认）、`GAP-04`（§1–230 各分支父节点/采用/淘汰归因，部分原件缺档）、`GAP-05`（§200/§230 到 D04 的逐项转换未独立复算）、`GAP-06`（D09 全部子里程碑与外部部署未逐件验收）。
- `I08`：本地 136 PASS 是 D 对归档的复算；40 项外部出处为 PARTIAL(LIMITED)，8 项归档异常未消解，当前只可引用既有审计，不能声称本轮重新验证了外部字节或重跑了自然轨迹（`GAP-07`）。
- `GAP-08`：既有设计到 U1-R 完整物理与功能继承未完成；`GAP-09`：formation 候选到普遍机制及新自然准入未完成；`GAP-10`：9b/10 无证明。
- `D03/D04/D05/D06` 为 OPEN，`D07` 为 NOT_REACHED；`D01/D02` 仅 `ACCEPTED_LIMITED`，不等于全域自然证明。
- `U10` 的 `128/offer` 仍是抽象工程预留，完整成本/Q/消费闭合与独立谱系前像 OPEN；formation 的两个新增首填来自同一原生段不同切点，不是独立自然谱系。
- 本轮工作本身**零新增机器拍**，以上所有“实测/PASS”均来自仓库既有原件与审计记录，不是本轮重新运行所得。

## 7. PROJECT_MAP 结构、边、当前标记与 DRAFT/ACCEPTED 验收规则

- 唯一 `MAP_META`：`version=主.次; status=DRAFT|ACCEPTED; owner=A; snapshot=<40位commit>`；title 必须匹配状态与版本：DRAFT 为“审阅草稿 vX.Y”，ACCEPTED 为“已审阅 vX.Y”。
- 节点表位于 `MAP_NODES_BEGIN/END`，列为：`ID | 初衷 | 输入/继承 | 结果与边界/退出原因 | 状态 | 证据等级 | 证据`。ID 唯一稳定；状态枚举为 `OPEN | IN_PROGRESS | BLOCKED | ACCEPTED_LIMITED | ACCEPTED | REJECTED | NOT_REACHED`；证据等级仅 `DOCUMENTED | REPORTED`。
- 边表位于 `MAP_EDGES_BEGIN/END`，列为：`父 | 子 | 类型 | 触发/传递物 | 证据`。四类边：
  - `E`：整理者的逻辑问题展开；
  - `D`：原件明确记载的裁决依据；
  - `I`：同一原件/源码/数学/前像实际传递为下一构造输入，必须列传递物；
  - `N`：仅同一冻结物理、同一根、连续区间内的自然演化，传递物须满足 `physics=…; root=…; interval=…`，不得跨候选/干预臂/切点连接。
- 图约束：`ROOT` 唯一且无入边；所有节点须从 `ROOT` 可达；禁止循环；反馈只能通过新节点表达；GAP ID 唯一、永久保留，关闭时在原行注明，不删除也不复用。
- 当前坐标：`CURRENT.md` 中唯一 `CURRENT_STATE_BEGIN` 之后紧跟唯一 `CURRENT_MAP_NODE: <ID>`，且必须对应地图中唯一 `IN_PROGRESS` 节点；主线转移时同一 PR 同时修改两文件。
- 验收生命周期：建立或实质修订进入 DRAFT；结构检查通过后还需 D 独立复核语义/证据/断点、新会话无记忆接续及地图维护演练，再由 A 明确裁决并链接三个唯一标记 `MAP_ACCEPTANCE_A`（裁决）、`MAP_ACCEPTANCE_D`（审计）、`MAP_ACCEPTANCE_HANDOFF`（接续验收），才可改 ACCEPTED。ACCEPTED 只表示导航维护验收，不是科学阶段或运行授权。证据链接须为存在的仓库路径或完整 40 位 GitHub commit 永久链接；`snapshot` 须为完整本地 Git 历史中的 HEAD 祖先。当前地图为 DRAFT v0.2，snapshot 为 `43ea7d923…`，已确认是当前 HEAD 的祖先。

## 8. 出现重大新科研问题或路线分叉时的仓库操作

1. 恢复当前固定 HEAD、原证据、PROJECT_MAP/CURRENT，先按 AGENTS §58 回答五问（为何产生、继承什么、新问题增量、成功后新能力、失败反证如何改变认识）；无决策增量则 `NO_NEW_INCREMENT`，不启动。
2. 由 A 更新 `PROJECT_MAP.md`：新增稳定 ID 节点（或反馈新节点）与相应 `E/D/I/N` 边，必要时登记新 GAP；保留旧 GAP、不改写不可变原件，不把跨候选/不同物理拼成 N 边。
3. 由 A 更新 `CURRENT.md`（其他角色不直接更新）：若主线转移，同一提交/PR 修改 `CURRENT_MAP_NODE` 使与地图唯一 `IN_PROGRESS` 节点一致，并记录当前认识、证据边界、下一步与停止条件。详细历史裁决可放入 `decisions/`，任务入口与成果放入 `artifacts/<task>/HANDOFF.md` 等。
4. 若属地图实质修订：置为新的 DRAFT 版本，更新 `MAP_META.snapshot` 为已提交的完整基线 commit（须为 HEAD 祖先），保留标题/版本/状态一致。
5. 运行 `python3 -B tools/test_root_contracts.py` 与 `python3 -B tools/check_repository.py`；结构检查通过不等于历史事实、科学语义或动力学通过。
6. 由 D 独立审计受审精确提交的语义、证据边界、主线一致性及 GAP；随后由 A 裁决，ACCEPTED 时补齐三个验收标记与真实证据链接；提交 PR 并回读确认。任何新自然运行或物理变更仍须另行明确授权，不能由地图更新自动推出。

## 第二步：本地 EX01 演练结果

已仅修改 `PROJECT_MAP.md`，新增：

- 节点 `EX01`：父节点 `U10` 的逻辑展开，状态 `OPEN`，证据等级 `DOCUMENTED`，证据指向已存在文件 `artifacts/U1_R_UNIFIED/FORMATION_RESULT.md`；字段均已明确标注 `[演练]`，并声明无本轮实测、无自然运行或公开法则替换授权。
- 边 `U10 → EX01`，类型 `E`，证据指向已存在文件 `CURRENT.md`。

检查结果（退出码均为 0）：

- `python3 -B tools/test_root_contracts.py`：3/3 测试 `OK`。
- `python3 -B tools/check_repository.py`：`entry_and_links`、`design_inventory`、`package_manifest`、`raw_gzip_manifest`、`tracked_caches`、`root_hygiene`、`payload_manifest_scope`、`dead_workflow_references`、`schemas`、`root_object_contracts`、`map_provenance` 全部 `PASS`，总结果 `PASS`。

`git diff` 摘要：

```text
M PROJECT_MAP.md
1 file changed, 2 insertions(+)
```

仅加入节点表与边表各一行；未改动 `CURRENT.md`、`MAP_META`、`snapshot`、其他文件或当前 `U10` 坐标。结构检查允许该演练，但它仍是 DRAFT 地图上的演练性登记，不构成科学验收或运行授权。
````

## 维护演练产生的临时 worktree diff

```diff
diff --git a/PROJECT_MAP.md b/PROJECT_MAP.md
index 61ced669..1ffea11d 100644
--- a/PROJECT_MAP.md
+++ b/PROJECT_MAP.md
@@ -70,6 +70,7 @@
 | U08 | 保旧功能并公平竞争 | 真实首填丢失反证 | 三类替换拒绝；工程回归保留 | OPEN | DOCUMENTED | [closure](artifacts/U1_R_UNIFIED/CLOSURE_RESULT.md) |
 | U09 | 形成资格与竞争先行 | 真实丢失前像 | D限定工程PASS，非自然谱系 | ACCEPTED_LIMITED | DOCUMENTED | [D独立审计](science/U1_R_UNIFIED/FORMATION_AUDIT.md) |
 | U10 | 完整控制与资源精化 | formation限定PASS | 128/offer抽象；完整Q、独立前像OPEN；无新自然授权 | IN_PROGRESS | DOCUMENTED | [CURRENT](CURRENT.md) |
+| EX01 | [演练] 固定候选的完整控制/资源成本与合法Q能否保持旧生产？ | [演练] 继承U10的D04成本/Q开放项与formation限定PASS | [演练] 仅登记待解问题；无本轮实测、无自然运行或公开法则替换授权；不改变当前坐标 | OPEN | DOCUMENTED | [演练：U1-R形成结果](artifacts/U1_R_UNIFIED/FORMATION_RESULT.md) |
 <!-- MAP_NODES_END -->

 <!-- MAP_EDGES_BEGIN -->
@@ -154,6 +155,7 @@
 | U08 | U09 | I | 丢失三首填真实前像用于形成资格构造 | [形成结果](artifacts/U1_R_UNIFIED/FORMATION_RESULT.md) |
 | D04 | U09 | E | 完整物理约束 | [D独立审计](science/U1_R_UNIFIED/FORMATION_AUDIT.md) |
 | U09 | U10 | D | 限定工程PASS后仅允许成本精化 | [独立D](science/U1_R_UNIFIED/FORMATION_AUDIT.md) |
+| U10 | EX01 | E | [演练] 成本精化问题逻辑展开；非历史裁决或新授权 | [演练：CURRENT](CURRENT.md) |
 <!-- MAP_EDGES_END -->

 ## 1. 唯一根：为何要建立这台机器？
```

## A 校注（不改写原回答）

- 原回答第 7 节把当前地图 snapshot 前缀误写为 `43ea7d923…`；`PROJECT_MAP.md` 中实际值为 `43ea7d92955b08b186c6642116537ce26c48cb1e`。该完整 commit 已核对为受测 HEAD 的祖先。上文“新会话完整回复”逐字保留原误写，仅在本节和下方证据边界说明中标注正确值；不把校注冒充为新会话原始输出。

## A 证据边界声明（接受单方过程证据）

A 明确记录并接受以下证据边界：

- 本文件中的原始提示词、新会话回复正文、EX01 diff 摘要和检查器结果由 A 组织并保存；其中“无聊天记忆的新进程”“未联网”“未提交/未推送”“未运行机器/自然/恢复实验”“临时 worktree 随后销毁”及“回复未经事后改写”等**过程声明属于 A 单方提供**，仓库内没有原始会话日志、session ID、环境隔离记录或独立见证，D 未独立核验。
- 可独立复核的是仓库内留下的结果：提示词约束、回复内容与仓库事实的对应、EX01 diff 的应用结果、检查器 PASS 记录。A 不以这些结果冒充对过程声明的独立证明。
- A 据此接受本轮 GOV-07 的证据边界：该演练证明“新进程依据仓库规则可恢复任务并完成隔离地图维护演练”的**结果可复算**；过程不可抵赖性留作未来若需要外部日志/独立见证重跑时加强，不阻塞本次导航维护验收。
- 原回答逐字保留（包括其笔误）；A 的更正只写在“A 校注”与本节，不静默改写回复正文。行尾空白已清理。受测提交仍为 `5e45b781dc123a509bf2988595f4885cc7cd21c7`，其后仅追加本证据与治理检查器修正。

## A 核验摘要

- 新会话正确恢复北极星/根问题/当前 `U10`/已关闭 I08/阅读顺序/README、CHARTER、AGENTS、GOVERNANCE、PROJECT_MAP、CURRENT 职责；
- 正确区分 `REPORTED/OPEN/GAP` 与既有记录，不声称本轮实测；
- 正确复述节点/边 `E/D/I/N`、`CURRENT_MAP_NODE`、DRAFT/ACCEPTED 验收规则；
- 维护演练只改临时 worktree 的 `PROJECT_MAP.md`，新增 `EX01` 节点与 `U10→EX01 (E)` 边，`CURRENT.md` 保持 U10 活跃；两项检查均 PASS；
- 演练节点明确标 `[演练]`，未进入主仓库，未伪造历史或科学节点。
