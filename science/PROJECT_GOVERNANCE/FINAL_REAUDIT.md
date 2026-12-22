# D 独立复审｜治理修订 R1–R5 与 AGENTS 五问去重

- 受审对象：[main@5c3a419b207168c46494de8dbf7e7161f9681332](https://github.com/www51cy/chatgpt_asm/commit/5c3a419b207168c46494de8dbf7e7161f9681332)（merge PR #5，父提交 `2451ca22` 与 `b6a5454c`）。
- 前序报告：[science/PROJECT_GOVERNANCE/REAUDIT.md](REAUDIT.md)（受审 `7347ea1b`，判 CONDITIONAL，列 R1–R5 与 GOV-07）；[science/PROJECT_GOVERNANCE/AUDIT.md](AUDIT.md)（受审 `43ea7d92`）。
- 角色与范围：D 独立复审。仅核验根文档、PROJECT_MAP v0.2 结构、治理检查器/负控测试/CI 接入、AGENTS 五问去重与职责一致性。零机器拍、零自然运行授权、不重做科学历史、不修改冻结基座或既有科学证据。未读取或修改 `science/D09_I08_ORIGIN144_EOF/`。
- 裁决：**CONDITIONAL（本轮 R1–R5 结构修订、检查器/负控、AGENTS 去重与职责一致性均 PASS；无 BLOCKED 级缺陷；条件仅来自既有 GOV-07 未执行与 PROJECT_MAP 尚未 ACCEPTED，完整地图维护验收未闭合）**。不签自然运行、D09 实施/验收、B2 解除、冻结物理修改或任何科学阶段升级；PROJECT_MAP 保持 DRAFT。

## 1. 受审身份、变更范围与工作树

`git branch --show-current` = `main`；`git rev-parse HEAD` = `5c3a419b207168c46494de8dbf7e7161f9681332`；`git rev-list --parents -n 1 5c3a419b` 显示父提交为 `2451ca22` 与 `b6a5454c`。开工 `git status --short` 为空，工作树干净；本报告为唯一新增文件，未修改其他文件、未提交。

`2451ca22..HEAD` 共 4 个提交：`ccbdd465`（AGENTS 五问去重）、`22d4eff2`（R1–R5 结构修订，保留 DRAFT）、`b6a5454c`（GOVERNANCE 验收标记措辞）、`5c3a419b`（merge PR #5）。

`git diff --name-status 2451ca22..HEAD` 仅 6 个路径，全部为根文档、治理检查器/测试与 CI：

| 路径 | 受审 HEAD blob | 类别 |
|---|---|---|
| `.github/workflows/engineering-verify.yml` | `9763f9d40c886ba19ac2eb2b53c34824b5d02b1f` | CI 传入 token 与地图基准 SHA |
| `AGENTS.md` | `0ef056dd95219ee1f940cf5321d9806691daa36a` | 根文档（五问/去重） |
| `GOVERNANCE.md` | `2710b647aa36841d0c359aff2b2b1380a8d1be36` | 根文档（生命周期/HANDOFF/验收范围） |
| `PROJECT_MAP.md` | `61ced6699ddf1ab76aed5e341a135744a01169e9` | 根文档（快照说明/GAP 引用格式） |
| `tools/check_repository.py` | `db77b7a47c8bedbb7a07cf69dff0ef0f6389db16` | 治理检查器 |
| `tools/test_root_contracts.py` | `2929cd7540b3e59f35396d67c97a05f73643fdf9` | 负控测试 |

`git diff --name-only 2451ca22..HEAD -- bases design science mathematics engineering artifacts decisions local-archive` 为空；`CURRENT.md` 亦无改动。相对基座未改 `bases/`、`design/`、既有科学证据、冻结物理或科学状态。`git diff --check 2451ca22..HEAD` 退出 0。

## 2. 实际命令与结果

均在受审 HEAD 工作树执行，未改动仓库；`-B` 未生成缓存，最终无 `__pycache__`/`.pyc`：

```text
$ python3 -B tools/test_root_contracts.py
test_negative_controls (__main__.ContractTests.test_negative_controls) ... ok
test_positive (__main__.ContractTests.test_positive) ... ok
test_provenance_and_gap_continuity (__main__.ContractTests.test_provenance_and_gap_continuity) ... ok
----------------------------------------------------------------------
Ran 3 tests in 0.316s
OK
EXIT=0

$ python3 -B tools/check_repository.py
repository governance checks:
  entry_and_links: PASS
  design_inventory: PASS
  package_manifest: PASS
  raw_gzip_manifest: PASS
  tracked_caches: PASS
  root_hygiene: PASS
  payload_manifest_scope: PASS
  dead_workflow_references: PASS
  schemas: PASS
  root_object_contracts: PASS
  map_provenance: PASS
PASS
EXIT=0
```

CI 文件在治理步骤环境变量新增 `GITHUB_TOKEN: ${{ github.token }}` 与 `ASM_MAP_BASE_SHA: ${{ github.event.pull_request.base.sha || github.event.before }}`，并在同一作业运行 `test_root_contracts.py` 与 `check_repository.py`。本轮仅核对本地工作流文件与本地命令，未访问远端 Actions，不声称远端 CI 已通过。

## 3. 独立隔离负控（/tmp，不写仓库）

在 `/tmp` 临时树复制六份根文档、硬/占位证据目标与受审检查器，逐个变异并恢复；另在临时 Git 仓库测试 provenance。实际结果：

| 试验 | 实际结果 |
|---|---|
| 基线与受审仓库 | PASS |
| `MAP_META` 快照改为 40 个 `0` / 不存在提交 | FAIL（`MAP commit missing/unverified`、`not an ancestor`） |
| 快照为非 HEAD 祖先（旁支提交） | FAIL（`MAP snapshot is not an ancestor of HEAD`） |
| 地图出现未固定完整 commit 的仓库链接 | FAIL（`MAP unpinned repository link`） |
| 地图证据链接为不存在的 40 位假 SHA | FAIL（`MAP commit missing/unverified`） |
| 非 Git 目录执行 provenance | FAIL（`MAP provenance requires a Git checkout`） |
| 浅克隆缺 token / API 返回指定 SHA | `check_pin` 分别 False / True、False（fail-closed 与正向均成立） |
| 删除 GAP 行（保留快照基线） | FAIL（`MAP previous GAP removed: GAP-02`） |
| 删除 GAP 行、删除全部正文引用，仅跑 `check_root_object_contracts` | PASS（需 `check_map_provenance` 兜底） |
| 删除 GAP 并把快照推进到删除提交、且无 `ASM_MAP_BASE_SHA` | **PASS（本地边界；见 §6-R4）**；提供前序 `ASM_MAP_BASE_SHA` 时 FAIL |
| `status=ACCEPTED` 但标题仍“审阅草稿 v0.2” | FAIL（标题/状态不一致 + 缺 3 标记） |
| `status=ACCEPTED`、标题“已审阅 v0.2”但无标记 | FAIL（缺 `MAP_ACCEPTANCE_A/D/HANDOFF`） |
| 同上并加 3 个有效证据标记 | PASS（结构允许，语义仍由 A/D 核实） |
| 同上缺 1 个标记 / 重复标记 / 标记锚点不存在 | FAIL |
| 标题“已审阅 v0.2”但 `status=DRAFT` | FAIL（标题/状态不一致） |
| 根文档/地图证据/同文锚点不存在（如 `CHARTER.md#no-such-anchor`） | FAIL（`missing Markdown anchor`） |
| GOVERNANCE 额外追加契约表行 | FAIL（`GOVERNANCE unexpected contract rows`） |
| 地图正文引用未登记 GAP-99 | FAIL（`MAP unknown GAP references: GAP-99`） |
| 标题版本改为“审阅草稿 v0.20”而元信息仍 v0.2 | **PASS（子串校验边界；见 §6-R2）** |

只读解析实际 `PROJECT_MAP.md`：`MAP_META` 唯一 `version=0.2; status=DRAFT; owner=A; snapshot=43ea7d92...`；节点 41 个 ID 唯一，状态仅 `OPEN/IN_PROGRESS/NOT_REACHED/ACCEPTED_LIMITED`，唯一 `IN_PROGRESS` 为 `U10`，与 `CURRENT.md` 的 `CURRENT_MAP_NODE: U10` 一致；边 79 条，类型 `D/E/I`；GAP 10 个（`GAP-01`…`GAP-10`）。地图 8 个 GitHub commit 固定链接与 `MAP_META` 快照均在本地 Git 对象库存在；`PROJECT_MAP.md` 全文无 `MAP_ACCEPTANCE_*` 标记。

## 4. 前序 R1–R5 逐项核验

| 编号 | 本轮实际证据 | 状态 |
|---|---|---|
| R1 快照元数据不一致且仅格式检查 | `PROJECT_MAP.md` 第 7 行把 `84c55429...` 明确标为“原 v0.1 的证据来源快照（历史出处，非本地图版本基线）”；`MAP_META snapshot=43ea7d92...` 为唯一版本基线并在第 25 行说明。`check_map_provenance` 验证地图快照/所有仓库固定链接的提交存在性（完整本地 Git 或浅克隆只读 GitHub API，缺 token/缺证失败），完整历史核对快照为 HEAD 祖先，拒绝未固定链接、假快照、旁支快照、非 Git 目录；独立负控与受审仓库均验证。 | **闭合**（浅克隆仅核存在性，祖先检查在完整本地历史，已在 GOVERNANCE 说明） |
| R2 DRAFT→ACCEPTED 判据与标题一致性 | `GOVERNANCE.md` 明确：建立/实质修订为 DRAFT（标题“审阅草稿 v版本”）；须结构检查通过、D 对精确受审版本的关系/证据/断点及无聊天记忆新会话接续与地图维护演练验收，A 明确裁决并链接审计与接续证据后才可 ACCEPTED（标题“已审阅 v版本”）；实质修订重回 DRAFT；ACCEPTED 必须三个唯一 `MAP_ACCEPTANCE_A/D/HANDOFF` 标记及真实证据链接，语义由 A/D 核实。检查器校验标题/版本/状态、标记唯一性与证据链接；独立负控通过。当前仍 DRAFT，未代 A 升级。 | **闭合（结构/生命周期）**；标题另见 §6 低severity子串边界；实际 ACCEPTED 未发生 |
| R3 本地锚点/远端提交可达性 | 新增 `markdown_anchors`/`check_anchor`：验证根文档与地图证据的 Markdown 锚点（含 GitHub 标题 slug、重复后缀、显式 `<a id/name>`、百分号解码、忽略围栏代码）；本地链接限制在仓库内并校验目标；地图固定提交链接与快照核存在性；独立负控锚点缺失均失败。GOVERNANCE 已声明检查器范围与人工回查边界（远端路径/语义由审查回查）。 | **闭合（声明范围）**；非根文档锚点与非地图根文档固定链接不在机械范围（见 §6） |
| R4 GAP 删除/额外契约行/正文引用无法机械阻止 | 检查器新增未知 GAP 引用拒绝、GOVERNANCE 契约表总行数精确检查、`check_map_provenance` 以 `MAP_META` 基线与 CI `ASM_MAP_BASE_SHA` 对照 GAP ID 防删除；独立负控：未登记引用、额外行、删 GAP 行均失败。当前真实地图 10 个 GAP 全部在快照基线中保留。 | **闭合（结构/CI 基准范围）**；本地无基准环境变量且同提交推进快照可绕过（见 §6-R4），语义关闭理由仍人工 |
| R5 HANDOFF 维护责任措辞 | `GOVERNANCE.md` 任务 HANDOFF 行改为“A 维护 HANDOFF 入口与裁决状态，其他角色提交自身成果”，与 `AGENTS.md` “由 A 维护入口与裁决状态，B/C/D/Codex 只提交成果”一致。 | **闭合** |

## 5. AGENTS 五问/去重与职责一致性

- `AGENTS.md` 第 1 条、历史证据等级、交付、多窗口、U1-R 等重复句改为引用下文/相应条；单独保留的 §58 五问（为何产生这一步、继承什么、新科学问题、机器真实能力增量与验收/停止条件、失败反证如何改变认识）与原有“按问题检索同义历史、缺原件标 REPORTED/缺档、NO_NEW_INCREMENT、结果反馈 PROJECT_MAP/CURRENT、五问不另建表格/平台”一致。
- 职责与 `GOVERNANCE.md`、`CURRENT.md`、`PROJECT_MAP.md` 无冲突：A 独占 CURRENT 与 PROJECT_MAP 重大节点/路线更新；GOVERNANCE 定义对象生命周期、根文件分工与验收；AGENTS 定义执行角色与停止约束；CURRENT 仍是唯一当前裁决页（本轮未改）；PROJECT_MAP 仍只作派生导航、不授予运行权或科学升级；AGENTS 方法资产段落明确“A 的实质科研裁决按 §58 五问执行”。
- 未发现去重造成的义务丢失或与 CURRENT 当前 U10/9a 有界/9b、10 未过状态冲突。

## 6. 残余问题与边界（均非本轮阻断）

- **R2 标题/版本子串校验边界（低）**：`check_map` 用 `expected in title`；实际试验把标题改为“审阅草稿 v0.20”而 `MAP_META version=0.2` 仍返回 PASS。当前真实标题为 v0.2。建议后续改用带边界/精确版本的正则；不影响本轮文档与主要状态/标题不一致阻断。
- **R4 本地 provenance 基准边界（低，已由 CI 设计缓解）**：`check_map_provenance` 在未提供 `ASM_MAP_BASE_SHA` 时只与 `MAP_META snapshot` 比较；若同一提交把快照推进到删除 GAP 的提交且本地不设基准，可返回 PASS（已实测）。CI 在 PR/push 转为 `ASM_MAP_BASE_SHA`，实测前序基准可拒绝。GOVERNANCE 已写明“PR/推送以基准提交对照 GAP ID 防删除”，应保持 CI 环境变量不被跳过。
- **R3 检查范围边界（设计声明）**：机械校验覆盖根文档与地图证据锚点、本地目标、地图固定提交；非根活跃文档锚点、其他根文档（如 CURRENT.md）的 GitHub 固定链接不逐一核验。当前抽查所有根文档 GitHub commit 链接均在本地对象库存在；CURRENT.md 另有 2 个 Actions run 链接未固定 commit（非证据 commit pin）。浅克隆只核远端提交存在性，不核快照为 HEAD 祖先；`check_pin` 完整本地历史查对象存在而非任意可达性。以上与 GOVERNANCE 当前文字一致，继续由 D 语义复核补充。
- **GOV-07 未执行（保留 OPEN）**：仓库内仍无“无聊天记忆新会话仅依仓库完成接续与地图维护演练”证据；本复审由带任务简报与仓库历史的 D 会话执行，不等价。`PROJECT_MAP.md` 仍 `DRAFT`、无 `MAP_ACCEPTANCE_*` 标记；本轮不将 DRAFT 改为 ACCEPTED，也不执行或伪造该演练。

## 7. 明确不签事项

- 不批准自然运行、新自然谱系、预算解冻或任何机器 step/fetch/恢复/反事实运行。
- 不签 D09 整体实施或验收、B2 解除、冻结基座/物理修改（含 `bases/`、`design/` 与已有科学证据的改写）。
- 不签任何科学阶段升级：9a 保持有界，9b/10 未通过；不覆盖既有 CURRENT 科学结论。
- 不代 A 作最终科学裁决，不将 PROJECT_MAP 标为 ACCEPTED，不签 GOV-07 新会话接续验收；不声称已运行全仓历史机器回归或远端 CI 已通过。
- 本轮仅确认 `main@5c3a419b207168c46494de8dbf7e7161f9681332` 上 R1–R5 结构修订与 AGENTS 五问去重的独立复审结果；完整 PROJECT_MAP 维护验收仍为 CONDITIONAL/待 GOV-07 与 A 裁决。
