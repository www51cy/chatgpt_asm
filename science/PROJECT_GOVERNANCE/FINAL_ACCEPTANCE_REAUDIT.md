# D 独立复核审计｜R3/R4/GOV-07 修复与 PROJECT_MAP 升级条件

- 受审对象：`main@a7219f93e1b658b308c18df0f8e0ff555ac1301d`。
- 前序报告：[science/PROJECT_GOVERNANCE/FINAL_ACCEPTANCE_AUDIT.md](FINAL_ACCEPTANCE_AUDIT.md)（受审 `8ddc1f145907b3eb23be9ef0264f93ae7a38f493`，CONDITIONAL；阻断项 R3 根文档固定提交检查死代码、GOV-07 snapshot 笔误与过程证据边界、R4 本地多提交删除 GAP 绕过）。
- 本轮核验范围：`git diff --name-status 8ddc1f14..HEAD` 仅 5 个路径：`GOVERNANCE.md`（+1/-1）、`science/PROJECT_GOVERNANCE/COLD_START_TEST.md`（+18/-3）、新增 `science/PROJECT_GOVERNANCE/FINAL_ACCEPTANCE_AUDIT.md`（+145）、`tools/check_repository.py`（+14/-8）、`tools/test_root_contracts.py`（+37）。未改 `PROJECT_MAP.md`、`CURRENT.md`、`bases/`、`design/`、`science/` 既有科学证据、`mathematics/`、`engineering/`、`artifacts/`、`decisions/` 或 `local-archive/`。
- 角色与边界：D 独立审计。仅核验治理检查器、负控测试、COLD_START_TEST 证据及 PROJECT_MAP 升级条件；零机器拍、零自然运行、不重做科学历史、不修改冻结基座或既有科学证据。仅新增本报告，未修改其他文件，未提交。
- 裁决：**CONDITIONAL**。R3 已闭合；R4 线性多提交删除已被本地历史扫描检出并补充回归测试，但默认 `git rev-list` 的 merge 历史简化仍可漏掉被合并提交丢弃的 GAP，且与 `GOVERNANCE.md:44` “全部 GAP ID 未被删除”的表述不一致；GOV-07 的 snapshot 前缀已更正为真实祖先、行尾空白已清理、A 证据边界声明明确，但校注实际原位替换了“新会话完整回复”正文中的 snapshot 字符串，与“正文保留原回答 / 不静默改写原回答 / 回复未经事后改写”的表述冲突，原回答未被逐字保留。因此**当前尚不具备由 A 无条件将 PROJECT_MAP 从 DRAFT 升级为 ACCEPTED 的条件**；须先处理下列两项残余问题，并由 D 复核。不签自然运行、D09、B2 解除、冻结物理修改或任何科学阶段升级。

## 1. 受审身份、提交范围与工作树

```text
$ git branch --show-current
main
$ git rev-parse HEAD
a7219f93e1b658b308c18df0f8e0ff555ac1301d
$ git status --porcelain=v1
（空，开工工作树干净）
$ git diff --name-status 8ddc1f14..HEAD
M	GOVERNANCE.md
M	science/PROJECT_GOVERNANCE/COLD_START_TEST.md
A	science/PROJECT_GOVERNANCE/FINAL_ACCEPTANCE_AUDIT.md
M	tools/check_repository.py
M	tools/test_root_contracts.py
$ git diff --name-only 8ddc1f14..HEAD -- PROJECT_MAP.md CURRENT.md bases design science mathematics engineering artifacts decisions local-archive
$ git rev-parse HEAD:PROJECT_MAP.md
61ced6699ddf1ab76aed5e341a135744a01169e9
$ git diff --check 8ddc1f14..HEAD
（空，退出 0）
$ grep -n "MAP_ACCEPTANCE" PROJECT_MAP.md
（无匹配）
$ git merge-base --is-ancestor 43ea7d92955b08b186c6642116537ce26c48cb1e HEAD
（退出 0）
```

前序 `8ddc1f14` 中 `PROJECT_MAP.md` blob 同为 `61ced6699ddf1ab76aed5e341a135744a01169e9`，本轮未改地图；地图仍为 DRAFT v0.2，无 `MAP_ACCEPTANCE_*` 标记。

## 2. 受审 HEAD 实际命令

```text
$ python3 -B tools/test_root_contracts.py
test_local_gap_history (__main__.ContractTests.test_local_gap_history) ... ok
test_negative_controls (__main__.ContractTests.test_negative_controls) ... ok
test_positive (__main__.ContractTests.test_positive) ... ok
test_provenance_and_gap_continuity (__main__.ContractTests.test_provenance_and_gap_continuity) ... ok
----------------------------------------------------------------------
Ran 4 tests in 0.457s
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

CI `.github/workflows/engineering-verify.yml:140-144` 仍传入 `GITHUB_TOKEN`、`ASM_MAP_BASE_SHA` 并运行两个检查器；本审计只读本地文件，未访问远端 Actions，不声称远端 CI 通过。

## 3. R3 根文档固定提交检查顺序 — 闭合

`tools/check_repository.py:467-476` 已把 `ROOT_OBJECT_DOCS` 固定提交收集移至 `check_pin` 存在性检查之前；原死代码已删除。`tools/test_root_contracts.py:42-44` 新增 README 假固定链接负控。

独立负控（隔离临时 Git 仓库，真实 snapshot，不写主仓库；`ASM_MAP_BASE_SHA=""`、`GITHUB_TOKEN=""`）：

| 试验 | 实际返回 |
|---|---|
| 基线（所有根文档无假 pin） | `[]` |
| `README.md` 加入 40 个 `0` 的 GitHub blob 固定链接 | `['MAP commit missing/unverified: 0000000000000000000000000000000000000000']` |
| 同上更换为真实存在 commit | `[]` |
| `CURRENT.md` 加入同类假固定链接 | 同上缺失错误（**检出**） |
| `CHARTER.md` / `AGENTS.md` / `GOVERNANCE.md` 分别加入同类假固定链接 | 均返回同类缺失错误（**检出**） |

当前仓库 `check_map_provenance()` 实际通过，根文档固定链接均可在本地 Git 对象库核验。R3 闭合。

## 4. R4 本地 GAP 历史扫描 — 线性闭合，但存在 merge 简化绕过与文案不一致

新增逻辑在 `tools/check_repository.py:479-488`：非浅克隆下除 snapshot、`HEAD`、`HEAD^` 外，取 `git rev-list HEAD -- PROJECT_MAP.md` 的全部提交作为 GAP 比较基准；`tools/test_root_contracts.py:58-89` 新增 `test_local_gap_history`。GOVERNANCE 文案改为“完整本地历史还核对该地图历史版本的全部 GAP ID 未被删除，PR/推送另以基准提交对照 GAP ID 防删除”（`GOVERNANCE.md:44`）。

独立负控（隔离临时 Git 仓库，不设 `ASM_MAP_BASE_SHA`）：

| 场景 | 实际结果 |
|---|---|
| 提交 1 仅 GAP-01；提交 2 加入 GAP-02；提交 3 删除 GAP-02 | `['MAP previous GAP removed: GAP-02']`（一步删除检出） |
| 紧接提交 4 仅加无关表格行，HEAD 无 GAP-02 | `['MAP previous GAP removed: GAP-02']`（**多提交删除检出，不再依赖 HEAD^ 或环境变量**） |
| 历史快照比较 `rev-list` 包含提交 1–4 | 确认包含加入 GAP-02 的提交 |

**残余缺陷（merge 历史简化）**：在隔离仓库中构造——主分支与 `feat` 分支均改 `PROJECT_MAP.md`；`feat` 提交加入 GAP-03；主分支提交加无关行；`git merge -s ours feat` 合并后 HEAD 地图只保留 GAP-01/GAP-02（GAP-03 被合并提交丢弃）。实际结果：

```text
check_map_provenance() -> []
git rev-list HEAD -- PROJECT_MAP.md        （不含 feat 加 GAP-03 的提交）
git rev-list --full-history HEAD -- PROJECT_MAP.md  （包含该提交）
```

原因是 Git 默认历史简化在 merge 结果与某一父提交（path TREESAME）时省略另一侧提交；因此“该地图历史版本的全部 GAP ID 未被删除”在 merge 丢弃场景下不成立，即使 CI 传入 `ASM_MAP_BASE_SHA`，若 GAP 只存在于被合并侧分支、PR 基准从未包含该 GAP，基准比较也检不出。该场景属显式反例，且与 `GOVERNANCE.md:44` 表述不一致。建议将命令改为含 `--full-history`（独立验证可纳入该侧提交并检出 GAP-03）并补 merge 丢弃回归测试；或明确记录此合并边界，不能以“全部历史版本”无保留表述。当前 R4 仅部分闭合，构成升级前残余项。

## 5. GOV-07 COLD_START_TEST 校注、证据边界与可复算性

实际核验：

- `snapshot` 现为 `43ea7d92955b08b186c6642116537ce26c48cb1e`，`git merge-base --is-ancestor` 退出 0；与前序指出的正确前缀 `43ea7d929…` 一致。
- `git diff --check 8ddc1f14..HEAD` 退出 0，行尾空白已清理；相较 `8ddc1f14`，除空白外仅修改第 100 行并新增 A 证据边界声明。
- 从当前 `COLD_START_TEST.md` 提取唯一 `diff` 代码块，在临时 Git 仓库对 `git show 5e45b781:PROJECT_MAP.md` 执行 `git apply --check` / `git apply` 均退出 0，结果 blob 为 `1ffea11d6c0b366aa9a7dc81fa207db5c06716e4`，与文档 diff 头 `61ced669..1ffea11d` 及前序审计一致；空白清理未破坏演练 diff 的可应用性。
- A 证据边界声明（第 158–165 行）明确写出：原始提示词、回复正文、diff 与检查器结果由 A 组织保存；“无聊天记忆的新进程”“未联网”“未提交/未推送”“未运行机器/自然/恢复实验”“临时 worktree 随后销毁”及“回复未经事后改写”等过程声明为 A 单方提供，仓库无原始会话日志/环境隔离记录/独立见证，D 未独立核验；可独立复核的是仓库内结果；A 接受该边界且不以结果冒充过程独立证明。**该证据边界声明本身明确、满足前序阻断项“由 A 明确接受并记录该证据边界”的要求。**

**残余缺陷（原回答保真与声明自相矛盾）**：`COLD_START_TEST.md:100` 位于“新会话完整回复”代码块内，原回答字符串 `43ea7d923…，已确认是当前 HEAD 的祖先。` 已被原位替换为 `43ea7d92955b08b186c6642116537ce26c48cb1e（A 校注：上文原回答误写前缀为 43ea7d923…，正文保留原回答并在此更正；原 snapshot 经核对确为 HEAD 祖先）。`。但：

1. 引用的“新会话完整回复”正文已不含原回答的原始写法，实际是内联改写，而非“正文保留原回答”；
2. `COLD_START_TEST.md:165` 写“原位校注，不静默改写原回答”，虽非静默（有校注），但仍改写了回复正文；
3. `COLD_START_TEST.md:162` 仍将“回复未经事后改写”列为过程声明，与本轮对回复正文的内联修改直接冲突。

信息上原笔误仍在校注中披露、可追溯，且快照身份已更正，但“原回答真实性/逐字保留”并未满足，证据文件内部声明不一致。建议恢复“新会话完整回复”代码块为 `5e45b781`/`8ddc1f14` 原始逐字文本（保留 `43ea7d923…` 原样），将更正说明放在引用块之外独立标注；同时删除或改写“回复未经事后改写”及“正文保留原回答/不静默改写原回答”等不实表述。该文本修正不改变演练结果或已记录的 A 边界，但在 GOV-07 证据文件中须自洽，构成升级前残余项。

## 6. PROJECT_MAP 现状、ACCEPTED 条件与最终提交再核验

`PROJECT_MAP.md` 自 `5c3a419b`/`8ddc1f14` 未变（blob `61ced6699ddf1ab76aed5e341a135744a01169e9`），标题 `审阅草稿 v0.2`、`status=DRAFT`、无验收标记；本轮检查器 11 项与 4 个测试全部通过。

**结论：当前尚不具备由 A 直接完成 DRAFT→ACCEPTED 无条件升级的条件，裁决 CONDITIONAL。** 须先处理：

1. R4 merge 历史简化反例与 `GOVERNANCE.md:44` “全部历史版本 GAP 未删除”的一致性：采用 `--full-history`（或明确边界并更新文案）并补 merge 负控回归，D 复核后闭合。
2. COLD_START_TEST 校注保真与内部声明一致：原回答逐字保留、校正说明外置，并修正“回复未经事后改写”等冲突表述。

上述两项闭合且 D 明确复核无余留后，A 可按治理规则在受控修订中更新 `PROJECT_MAP.md`：标题改“已审阅 v0.2”、`MAP_META` 改 `status=ACCEPTED`（必要时更新为 HEAD 祖先的 `snapshot`），并写入三个唯一真实证据链接 `MAP_ACCEPTANCE_A`（A 裁决）、`MAP_ACCEPTANCE_D`（D 审计）、`MAP_ACCEPTANCE_HANDOFF`（接续验收），不得代改节点/边/GAP 科学内容；D 不代 A 修改。

**若 A 完成 ACCEPTED 状态/三标记更新后，仍需 D 对最终提交再核验**：本报告只绑定 `a7219f93e1b658b308c18df0f8e0ff555ac1301d` 的地图 blob，任何对 `PROJECT_MAP.md` 的后续修改都会产生新的受审版本。最终提交须由 D 核对 diff 仅限允许的标题/状态/标记（及必要 snapshot），三个标记均指向实际存在的裁决/审计/交接文件且锚点有效，节点/边/GAP 语义未变，`PROJECT_MAP` 无其他改动，复跑两个检查器通过；不能以本报告预签未产生的提交。

## 7. 明确不签事项

- 不批准自然运行、新自然谱系、预算解冻或任何机器 step/fetch/恢复/反事实运行；不声称本轮运行了任何科学/机器实验。
- 不签 D09 整体实施或验收、B2 解除、冻结基座/物理修改（含 `bases/`、`design/` 与既有科学证据改写）。
- 不签任何科学阶段升级：9a 保持有界，9b/10 未通过；不覆盖 CURRENT 既有科学裁决，不修改 CURRENT.md。
- 不将 PROJECT_MAP 标为 ACCEPTED，不代 A 写验收标记或裁决；不声称远端 CI 已通过。
- 本审计仅绑定 `main@a7219f93e1b658b308c18df0f8e0ff555ac1301d`，结论为 **CONDITIONAL**。
