# D 独立复核审计（二）｜R4 merge 历史简化与 COLD_START_TEST 原回复保真

- 受审对象：`main@f8aa5a7141b2b30cd7c3374de79d38a810d12e7d`。
- 前序报告：[science/PROJECT_GOVERNANCE/FINAL_ACCEPTANCE_REAUDIT.md](FINAL_ACCEPTANCE_REAUDIT.md)（受审 `a7219f93e1b658b308c18df0f8e0ff555ac1301d`，CONDITIONAL；精确阻断项仅两项：R4 merge 丢弃侧分支 GAP 与 `GOVERNANCE.md:44` “全部历史版本 GAP 未删除”不一致；COLD_START_TEST 新会话完整回复正文被原位改写、与“正文保留原回答 / 不静默改写 / 回复未经事后改写”冲突）。
- 本轮受审范围：`git diff --name-status a7219f93..HEAD` 仅 4 个路径：`science/PROJECT_GOVERNANCE/COLD_START_TEST.md`（M）、新增前序 D 报告 `science/PROJECT_GOVERNANCE/FINAL_ACCEPTANCE_REAUDIT.md`（A）、`tools/check_repository.py`（M）、`tools/test_root_contracts.py`（M）。未改 `PROJECT_MAP.md`、`CURRENT.md`、旁系根文档、`bases/`、`design/`、`mathematics/`、`engineering/`、`artifacts/`、`decisions/`、`local-archive/`。
- 角色与边界：D 独立审计。仅核验治理检查器、负控测试、COLD_START_TEST 证据保真及地图升级条件；零机器拍、零自然运行、不重做科学历史、不修改冻结基座或既有科学证据。仅新增本报告，未修改其他文件，未提交。
- 裁决：**PASS**。两项前序阻断均已闭合，未发现新的阻断项；当前已具备 A 按治理规则将 `PROJECT_MAP.md` 从 DRAFT 升为 ACCEPTED 的条件。但 A 完成状态/标题/三标记最终提交后，仍须由 D 对该最终提交单独再核验；本报告不预签尚未产生的最终提交。明确不签自然运行、D09、B2 解除、冻结物理修改和任何科学阶段升级。

## 1. 受审身份、提交范围与工作树

```text
$ git rev-parse HEAD
f8aa5a7141b2b30cd7c3374de79d38a810d12e7d
$ git rev-parse --abbrev-ref HEAD
main
$ git status --porcelain=v1
（空，开工工作树干净）
$ git diff --name-status a7219f93..HEAD
M	science/PROJECT_GOVERNANCE/COLD_START_TEST.md
A	science/PROJECT_GOVERNANCE/FINAL_ACCEPTANCE_REAUDIT.md
M	tools/check_repository.py
M	tools/test_root_contracts.py
$ git diff --check a7219f93..HEAD
（空，退出 0）
$ git rev-parse HEAD:PROJECT_MAP.md a7219f93:PROJECT_MAP.md 8ddc1f14:PROJECT_MAP.md
61ced6699ddf1ab76aed5e341a135744a01169e9
61ced6699ddf1ab76aed5e341a135744a01169e9
61ced6699ddf1ab76aed5e341a135744a01169e9
$ git diff --name-only a7219f93..HEAD -- CURRENT.md README.md CHARTER.md AGENTS.md GOVERNANCE.md PROJECT_MAP.md bases design mathematics engineering artifacts decisions local-archive
（空）
```

`PROJECT_MAP.md` 仍为 blob `61ced6699ddf1ab76aed5e341a135744a01169e9`，标题 `审阅草稿 v0.2`，无 `MAP_ACCEPTANCE_*` 标记（`grep` 无匹配）。`GOVERNANCE.md` 本轮未改（其 R4 文案修改在受审范围之前的 `a7219f93`）。

## 2. 受审 HEAD 实际命令

```text
$ python3 -B tools/test_root_contracts.py
test_local_gap_history (__main__.ContractTests.test_local_gap_history) ... ok
test_merge_side_branch_gap (__main__.ContractTests.test_merge_side_branch_gap) ... ok
test_negative_controls (__main__.ContractTests.test_negative_controls) ... ok
test_positive (__main__.ContractTests.test_positive) ... ok
test_provenance_and_gap_continuity (__main__.ContractTests.test_provenance_and_gap_continuity) ... ok
----------------------------------------------------------------------
Ran 5 tests in 0.531s
OK
TEST_EXIT=0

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
CHECK_EXIT=0
```

本审计只读本地文件，未访问远端 CI，不声称远端 Actions 已通过。

## 3. R4 merge 侧分支 GAP 历史简化 — 闭合

实现：`tools/check_repository.py:486` 已改为

```python
history = git("rev-list", "--full-history", "HEAD", "--", "PROJECT_MAP.md")
```

回归测试：`tools/test_root_contracts.py:91-118` 新增 `test_merge_side_branch_gap`，构造 `git merge -s ours --no-edit side` 丢弃侧分支新增 GAP 的场景并断言检出；实际运行通过。

独立负控/正控（隔离临时 Git 仓库，真实执行 `check_map_provenance()`，未设 `ASM_MAP_BASE_SHA`/`GITHUB_TOKEN`，不写主仓库）：

| 场景 | 实际结果 |
|---|---|
| `merge -s ours` 丢弃侧分支新增的 GAP-03 | `['MAP previous GAP removed: GAP-03']`（**检出**） |
| 同上：检查 `rev-list HEAD -- PROJECT_MAP.md` 是否含侧分支提交 | 不含；`--full-history` 含（与缺陷原因一致） |
| 普通线性多提交，GAP 保留 | `[]` |
| 线性提交先加 GAP-02、后续提交删除且再追加无关行 | `['MAP previous GAP removed: GAP-02']`（检出） |
| 普通 merge 保留侧分支 GAP-07 | `[]` |
| 侧分支短暂新增 GAP-04 后于合并前删除 | `['MAP previous GAP removed: GAP-04']`（检出） |
| 普通 merge 冲突解决丢弃侧分支 GAP-05 | `['MAP previous GAP removed: GAP-05']`（检出） |
| merge 提交本身引入 GAP-06，后续提交删除 | `['MAP previous GAP removed: GAP-06']`（检出） |

与 `GOVERNANCE.md:44` 对照：文案“完整本地历史还核对该地图历史版本的全部 GAP ID 未被删除，PR/推送另以基准提交对照 GAP ID 防删除”与当前 `--full-history` 实现一致（浅克隆分支行为与既有实现一致，不在本次变更范围）。前序 R4 阻断闭合。

## 4. GOV-07 COLD_START_TEST 原回复保真与校注/边界 — 闭合

从 `8ddc1f14` 与当前 HEAD 分别按章节边界提取“新会话完整回复”围栏内正文（剥离外层围栏，保留回复内嵌三反引号代码块）逐字节比对：

- 两版回复正文完全一致，均为 6143 字节（`byte-identical: True`）；回复正文内无行尾空白。
- 相对 `8ddc1f14`，该节围栏由三反引号改为四反引号，仅用于完整包裹回复内部的 ```` ```text ```` 代码块；章节标题补充“（外层四反引号仅用于完整包裹原回复，回复正文未改；原文笔误见下方 A 校注）”。
- 原回答第 7 节的原始笔误 `43ea7d923…` 在回复正文中逐字保留；正确值 `43ea7d92955b08b186c6642116537ce26c48cb1e` 不出现在回复正文内。
- 回复正文之外新增 `## A 校注（不改写原回答）`（第 158–160 行）：说明原回答前缀笔误、地图实际值，并明确“不把校注冒充为新会话原始输出”；同时核对 `43ea7d92955b08b186c6642116537ce26c48cb1e` 为当前 HEAD 与受测 `5e45b781` 的祖先（`git merge-base --is-ancestor` 退出均为 0），与 `PROJECT_MAP.md` `MAP_META` 的 `snapshot` 一致。
- `## A 证据边界声明`（第 162–169 行）继续将“无聊天记忆的新进程”“未联网”“未提交/未推送”“未运行机器/自然/恢复实验”“临时 worktree 随后销毁”及“回复未经事后改写”等列为 A 单方过程声明、D 未独立核验；并明确“原回答逐字保留（包括其笔误）；A 的更正只写在‘A 校注’与本节，不静默改写回复正文”。当前回复正文确与 `8ddc1f14` 逐字一致，该声明与仓库内容不再冲突。
- 相对 `8ddc1f14` 的其余差异仅为 a7219f93 完成的文件头三行尾空白与演练 diff 块内空行尾空白清理，以及上述校注/边界段落；均位于回复正文之外。`行尾空白已清理` 表述准确。

前序 GOV-07 阻断闭合。

## 5. 其余前序阻断与新阻断检查

- 前序仅两项精确阻断，均已闭合；无前序未闭合项。
- 本轮 4 路径变更未触及 `PROJECT_MAP.md` 节点/边/GAP 内容、`CURRENT.md`、冻结基座或既有科学证据；新增文件仅为前序 D 报告本身。
- 两个检查器与 5 项测试全部通过，未发现新阻断。

## 6. PROJECT_MAP 升级条件与最终提交再核验

`PROJECT_MAP.md` 仍为 DRAFT v0.2（blob `61ced6699ddf1ab76aed5e341a135744a01169e9`），无验收标记。当前已具备 A 进行受控修订的条件：按治理规则将标题改为“已审阅 v0.2”、`MAP_META` 改为 `status=ACCEPTED`（必要时将 `snapshot` 更新为 HEAD 祖先），并写入三个唯一真实证据链接 `MAP_ACCEPTANCE_A`（A 裁决）、`MAP_ACCEPTANCE_D`（D 审计）、`MAP_ACCEPTANCE_HANDOFF`（接续验收）；不得代改节点、边、GAP 科学内容。D 不代 A 修改。

本报告只绑定 `main@f8aa5a7141b2b30cd7c3374de79d38a810d12e7d`，**不预签**后续 ACCEPTED 提交。A 完成状态/标题/三标记最终提交后，须由 D 对最终提交再核验：diff 仅限允许的标题/状态/标记（及必要 `snapshot`），三个标记均指向实际存在且锚点有效的裁决/审计/交接文件，节点/边/GAP 语义未变，`PROJECT_MAP` 无其他改动，复跑两个检查器通过。

## 7. 明确不签事项

- 不批准自然运行、新自然谱系、预算解冻或任何机器 step/fetch/恢复/反事实运行；不声称本轮运行了任何科学/机器实验。
- 不签 D09 整体实施或验收、B2 解除、冻结基座/物理修改（含 `bases/`、`design/` 与既有科学证据改写）。
- 不签任何科学阶段升级：9a 保持有界，9b/10 未通过；不覆盖 CURRENT 既有科学裁决，不修改 CURRENT.md。
- 不将 PROJECT_MAP 标为 ACCEPTED，不代 A 写验收标记或裁决；不声称远端 CI 已通过。
- 本审计仅绑定 `main@f8aa5a7141b2b30cd7c3374de79d38a810d12e7d`，结论为 **PASS（相对前序两项阻断闭合；不预签后续 ACCEPTED 提交）**。
