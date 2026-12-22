# D 独立复审｜根对象契约与 PROJECT_MAP v0.2 维护能力

- 受审对象：[main@7347ea1b541af7a0d26172074939df9a96403469](https://github.com/www51cy/chatgpt_asm/commit/7347ea1b541af7a0d26172074939df9a96403469)；前序审计：[science/PROJECT_GOVERNANCE/AUDIT.md](AUDIT.md)（受审 `43ea7d92`）。
- 角色与范围：D 独立复审。仅核验根文档、根对象契约、PROJECT_MAP v0.2 结构、治理检查器、CI 接入与前序审计合并；零机器拍、零自然运行授权、不重做科学历史、不修改冻结基座或既有科学证据。未读取或修改 `science/D09_I08_ORIGIN144_EOF/`。
- 裁决：**CONDITIONAL（结构契约与负控主体通过；完整维护验收与新会话接续仍未闭合）**。不签自然运行、D09 实施/验收、B2 解除、冻结物理修改或任何科学阶段升级；PROJECT_MAP 仍为 DRAFT。

## 1. 受审身份、变更范围与工作树

`git branch --show-current` = `main`；`git rev-parse HEAD` = `7347ea1b541af7a0d26172074939df9a96403469`；开工与结束 `git status --short` 均为空，工作树干净。

`7347ea1b` 的父提交为 `80efa111` 与 `95b7300f`。`git show --stat --oneline 7347ea1b` 相对第一父仅新增 `science/PROJECT_GOVERNANCE/AUDIT.md`（119 行）；`git diff --stat 80efa111 7347ea1b` 也只有该文件。其 blob 与 `95b7300f` 中同一路径一致：`2c396d65dc710e2828702b675a3ec32b2020b419`。

`git diff --name-status 43ea7d92..7347ea1b` 共 10 个路径，全部为根文档、治理工具/测试、CI 与前序审计：

| 路径 | blob（HEAD） | 类别 |
|---|---|---|
| `.github/workflows/engineering-verify.yml` | `b26afb3e7099e44cc8c1bb141ce0345866088ee8` | CI 调用负控与检查器 |
| `AGENTS.md` | `590a15c451cbf292d32de151f3b20af997441d7d` | 根文档 |
| `CHARTER.md` | `2d85bd8ac80413238963bfc50c4982e1547a0b08` | 根文档 |
| `CURRENT.md` | `c218fb8c0e0f9574b28eae445fd63e2976e68e10` | 根文档（契约锚与当前地图标记） |
| `GOVERNANCE.md` | `a9b9e57d5a8b94f2b0d6b5c669bb81810b1e26f3` | 根文档 |
| `PROJECT_MAP.md` | `9d40a98568b3912b3c817e71220cee111a0ea031` | 根文档 |
| `README.md` | `2a7227e67c09eb707614ab04f0c5cfd13db95833` | 根文档 |
| `science/PROJECT_GOVERNANCE/AUDIT.md` | `2c396d65dc710e2828702b675a3ec32b2020b419` | 前序 D 审计 |
| `tools/check_repository.py` | `133e8702c8f9faee03098b7aa2c47f23ce81c2e1` | 治理检查器 |
| `tools/test_root_contracts.py` | `294f3f4a8eec37bce1151ce073c58cbf7175d0f8` | 负控测试 |

对 `bases/`、`design/`、`mathematics/`、`engineering/`、`artifacts/`、`decisions/` 及既有 `science/` 文件均无改动；`CURRENT.md` 仅改对象契约链接并在 `CURRENT_STATE_BEGIN` 后加当前地图节点标记，未改变科学状态或授权结论。

## 2. 实际命令与结果

均在受审 HEAD 工作树执行，未改动仓库：

```text
$ python3 -B tools/test_root_contracts.py
test_negative_controls ... ok
test_positive ... ok
Ran 2 tests in 0.115s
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
PASS
EXIT=0
```

CI 变更把 `python -B tools/test_root_contracts.py` 与 `python -B tools/check_repository.py` 放入同一个治理检查步骤；本轮未访问远端 Actions，仅核对本地工作流文件与本地命令实际通过。

## 3. PROJECT_MAP 结构与独立负控（/tmp 隔离，不写仓库）

只读独立解析 `PROJECT_MAP.md` 实际内容：

- `MAP_META` 唯一：`version=0.2; status=DRAFT; owner=A; snapshot=43ea7d92955b08b186c6642116537ce26c48cb1e`（第 23 行）。
- 节点表 41 个 ID 全部唯一；状态仅为 `OPEN / IN_PROGRESS / ACCEPTED_LIMITED / NOT_REACHED`，证据等级仅为 `DOCUMENTED / REPORTED`；唯一 `IN_PROGRESS` 为 `U10`，与 `CURRENT.md` 的 `CURRENT_MAP_NODE: U10` 一致。
- 边表 79 条，类型为 `E / D / I`；无非法边、无 `ROOT` 入边、无自环；独立拓扑检查无环；从 `ROOT` 可达全部 41 个节点。
- `GAP` 表 10 个 ID（`GAP-01`…`GAP-10`）唯一；全文引用的 GAP 编号均存在于表内。
- `PROJECT_MAP.md` 中 8 个 GitHub commit 固定链接均为完整 40 位 SHA，且对应对象均存在于本地 Git 对象库；73 个本地链接目标均存在且被 Git 跟踪。
- `CURRENT.md` 中 `CURRENT_STATE_BEGIN` 与 `CURRENT_MAP_NODE` 各唯一，`CURRENT_MAP_NODE` 紧跟状态标记且位于“写入规则”之后。

在 `/tmp` 临时目录用六份根文档、证据目标占位文件与同版本 `tools/check_repository.py` 导入执行 `check_root_object_contracts()` 与 `check_links()`（不修改仓库；基线与真实仓库一致为 PASS）。独立负控结果：

| 变异 | 预期 | 实际 |
|---|---|---|
| 基线 | PASS | PASS |
| 缺初衷 / 缺职责边界 / 伪造契约头 | FAIL | FAIL（`invalid root object contract`） |
| 未知父节点 / 非法边型 / 重复节点 ID | FAIL | FAIL |
| 缺少 ROOT / 未知状态 | FAIL | FAIL |
| 当前节点与地图前沿不一致 / 修改 CURRENT_MAP_NODE | FAIL | FAIL |
| 缺或重复 CURRENT 状态标记 / 标记移到规则前 | FAIL | FAIL |
| 缺 GOVERNANCE 契约节/锚 / 缺根对象表行 | FAIL | FAIL |
| 读取顺序错误或缺少顺序标记 | FAIL | FAIL |
| 重复 MAP_META / 重复 GAP / 重复边 | FAIL | FAIL |
| ROOT 不可达孤立节点 / 真实有向环 | FAIL | FAIL（`unreachable nodes` / `cycle`） |
| 证据链接逃逸仓库 / 本地证据文件缺失 / 未固定完整 commit 的 GitHub 链接 | FAIL | FAIL |
| MAP_META 快照改为 40 个 `0`（不存在提交） | FAIL | **PASS（漏检）** |
| 契约文档：节点证据本地锚点不存在（`CHARTER.md#no-such-anchor`） | 按严格锚点预期 FAIL | **PASS（漏检）** |
| 证据 GitHub 链接为不存在的 40 位假 SHA | 远端可达性预期 FAIL | **PASS（漏检，格式检查通过）** |
| 地图删除一行 GAP / 正文 GAP 引用改成不存在编号 | 严格预期 FAIL | **PASS（漏检；仅表内格式/唯一性检查）** |
| 在 GOVERNANCE 表追加任意额外契约行 | 严格预期 FAIL | **PASS（漏检；只查必需行各恰一次）** |
| `MAP_META status=ACCEPTED` 但标题仍为“审阅草稿” | 严格预期 FAIL | **PASS（漏检；无状态/标题一致性检查）** |

`check_links` 探针：`ABSENT.md` 报 `broken link`，`/etc/passwd` 报 `link escapes repository`（较前序已修复）；但只含 `PROJECT_MAP.md#missing-anchor` 的本地链接仍返回空错误（锚点未检查），GitHub 无效 commit 的外部 URL 也直接忽略。这与 GOVERNANCE §0.2 所述“检查器核验格式、本地目标和契约锚；历史远端对象及证据内容由审查回查”大体相符，但需明确其检查范围仅限根契约锚、不覆盖一般本地锚点与远端提交可达性。

## 4. 前序 GOV-01..GOV-07 逐项

| 编号 | 本轮核验结果 | 状态 |
|---|---|---|
| GOV-01 | PROJECT_MAP v0.2 建立 `MAP_NODES / MAP_EDGES / MAP_GAPS` 唯一结构化登记与 `MAP_META`；节点 ID、状态、证据等级、边型、N 边字段、ROOT、可达性、无环、GAP 唯一均由检查器解析；未知父、非法边、重复 ID、缺 ROOT、未知状态等负控均被拒绝。语义真伪（E/D/I/N 历史依据、GAP 是否可删、正文与登记一致性）仍由 A/D 审查，符合“结构通过不等于科学通过”。 | **闭合（结构层）** |
| GOV-02 | `check_root_object_contracts` 用严格正则解析标题后唯一契约行，要求类型/初衷/职责/边界非空且链接到契约锚；GOVERNANCE 表要求六个根对象、`decisions/` 与任务 HANDOFF 各恰一行；缺字段、伪造头、错锚、缺行及读取顺序负控均失败。 | **闭合** |
| GOV-03 | `CURRENT_STATE_BEGIN` 与 `CURRENT_MAP_NODE` 均检查唯一、顺序及位于写入规则之后；README/AGENTS/GOVERNANCE 的 `ROOT_READ_ORDER` 标记与可读顺序文本均同一检查，反转或移除均失败。 | **闭合** |
| GOV-04 | AGENTS 明确 A 对 PROJECT_MAP 节点、边、GAP 负责，重大路线变化同步地图与 CURRENT，普通任务不新增节点；其他角色只提交证据/成果。仅 GOVERNANCE 任务 HANDOFF 行为“由责任角色更新”与 AGENTS 的“由 A 维护入口，B/C/D/Codex 只提交成果文件”措辞仍略有歧义（见 5-R5）。 | **闭合（余一处措辞建议）** |
| GOV-05 | 地图标题与 `MAP_META` 标明 `v0.2 / DRAFT / owner=A / snapshot`；README 已删除长设计状态摘要只保留导航；但（a）GOVERNANCE §0.2 未明确 DRAFT→ACCEPTED 的升级判据，（b）MAP_META 的 `snapshot=43ea7d92...` 与正文“证据快照 main@84c55429...”是两个不同提交且检查器不校验一致性/存在性，（c）CURRENT 仍保留 528,499 字节历史记录，属前序已登记的独立压缩裁决事项，本轮未处理。 | **部分闭合（仍 OPEN）** |
| GOV-06 | 本地链接现限制在仓库内并检查目标存在；结构化证据强制仓库内本地文件或完整 40 位 GitHub commit 格式；当前活动节点由地图 `IN_PROGRESS` 与 CURRENT 标记联合校验。残余：一般本地锚点未校验、MAP_META 快照仅查 40 位十六进制不查提交存在/归属、远端 commit 存在性留 D 复核、GAP 删除无法机械阻止；当前 8 个远端固定 SHA 实测在本地对象库均存在。 | **部分闭合（边界已明确）** |
| GOV-07 | 仓库内没有独立“无聊天记忆新会话仅依仓库完成接续与地图维护演练”的证据；本次复审由带任务说明和仓库历史的 D 会话执行，不等价于该验收，且未做地图维护演练。 | **OPEN（未执行）** |

## 5. 残余问题与边界

- **R1（重要，文档一致性）**：同一 `PROJECT_MAP.md` 出现两个“快照”提交：`MAP_META snapshot=43ea7d92...` 与第 7 行正文“证据快照 main@84c55429...”。两者科学证据树相同但对象不同，且检查器只做 40 位十六进制正则，假 40 位串可通过；应统一为唯一权威快照或明确区分“地图基线快照/证据快照”，并在可本地核验时校验提交存在且为目标后代。
- **R2（重要，GOV-05 生命周期）**：`status=DRAFT/ACCEPTED` 受控枚举已定义，但未写明由 DRAFT 升级为 ACCEPTED 的明确条件与责任人（当前 owner=A，正文仍为审阅草稿）；检查器允许 `status=ACCEPTED` 与标题“审阅草稿”并存。需在 GOVERNANCE §0.2 明确“D 审查通过 + A 裁决后由 A 更新”或等价判据；当前本项目地图仍是 DRAFT，本轮不代 A 升级。
- **R3（次要，GOV-06 链接边界）**：除根契约锚外，本地 Markdown 锚点未校验（`PROJECT_MAP.md#missing-anchor` 通过）；远端 GitHub 提交仅校验 40 位格式不验证远端可达性（按设计由 D 复核，当前仓库 8 个 pin 本地均存在）。进一步收紧可检查本地锚点与本地 Git 对象存在性，其余保留人工审查边界即可。
- **R4（次要，结构无法机械保证的事项）**：删除 GAP 行、在 GOVERNANCE 追加额外契约行、正文对 GAP 的无效引用、修改正文叙述而不改结构化表，均可通过当前检查器；这些按 GOVERNANCE 属于 A/D 语义审查范围，不应当由 CI 宣称已判真。当前真实仓库中 GAP 引用与 10 项表一致、无额外契约行、无失效 GAP 引用。
- **R5（次要，职责措辞）**：GOVERNANCE 对象表任务 HANDOFF 行写“任务进展/交接时由责任角色更新”，AGENTS 写“由 A 维护入口与裁决状态，B/C/D/Codex 只提交自己负责的成果文件”；建议统一为 A 维护 HANDOFF 入口，其他角色提交自身成果，消除“责任角色”歧义。

## 6. 结论（绑定受审 HEAD）

对 `main@7347ea1b541af7a0d26172074939df9a96403469` 的结构层复审为 **CONDITIONAL**：

1. **已确认**：本轮提交只改根文档、治理检查器/负控测试、CI 与前序 D 审计报告；未改 `bases/`、`design/`、既有科学证据或冻结物理；本地两项命令及独立负控主体支持 GOV-01/GOV-02/GOV-03/GOV-04 的结构闭合，GOV-05/GOV-06 的主要机械缺口已修复。
2. **保留为 OPEN/待项**：R1 快照元数据不一致且仅格式检查、R2 DRAFT→ACCEPTED 升级判据未明确、R3/R4 属于已声明或残余的机械边界、GOV-07 无聊天记忆新会话接续与地图维护演练尚未执行；PROJECT_MAP 仍为 DRAFT，故不宣告完整维护能力已验收，也不将 `CONDITIONAL` 写为 `ACCEPTED`。
3. **不批准**：自然运行/新自然谱系授权、D09 整体实施或验收、B2 解除、冻结基座/物理修改、任何科学阶段升级（9a 仍有界、9b/10 未通过），以及覆盖既有 CURRENT 科学结论。下一步只需统一 R1/R2 文档判据并按既有规则做一次独立新会话接续/维护演练，不新建管理平台、不重做科学历史。

D 仅出具本复审，不修改其他文件、不提交、不作 A 最终科学裁决。
