# D 最终验收签核｜PROJECT_MAP v0.2 ACCEPTED（仅导航维护）

- **任务**：PROJECT_GOVERNANCE（PROJECT_MAP 升级最终提交核验）
- **角色**：D（独立审计）
- **日期**：2026-12-22
- **受审对象**：`main@a0da61bca252c7ba852e6141108c4ce840cc8d7e`
- **前序依据**：[D 最终验收复审](FINAL_ACCEPTANCE_REAUDIT_2.md)（受审 `f8aa5a71`，PASS，且明确不预签后续 ACCEPTED 提交）与 [A 验收裁决](../../decisions/GOV_PROJECT_MAP_ACCEPTANCE.md)。
- **裁决**：**PASS**。`PROJECT_MAP.md` v0.2 在受审提交中已正确登记为 `ACCEPTED`；本签核只确认 **导航维护验收**，不构成科学验收、运行授权或任何其他解除。

## 1. 受审身份与提交范围

```text
$ git rev-parse HEAD
a0da61bca252c7ba852e6141108c4ce840cc8d7e
$ git rev-parse --abbrev-ref HEAD
main
$ git status --porcelain=v1
（写入本签核前为空）
$ git diff --name-status f8aa5a71..HEAD
M	PROJECT_MAP.md
A	decisions/GOV_PROJECT_MAP_ACCEPTANCE.md
A	science/PROJECT_GOVERNANCE/FINAL_ACCEPTANCE_REAUDIT_2.md
```

`f8aa5a71..HEAD` 仅含提交 `a0da61bc`。未改动 `bases/`、`design/`、`CURRENT.md`、`README.md`、`CHARTER.md`、`AGENTS.md`、`GOVERNANCE.md`、`mathematics/`、`engineering/`、`artifacts/`、`local-archive/` 或既有科学证据文件；上述路径的 `git diff --name-status` 为空。新增文件为 A 裁决与受审前序 D 报告。

## 2. PROJECT_MAP 变更边界核验

`PROJECT_MAP.md` 从 blob `61ced6699ddf1ab76aed5e341a135744a01169e9` 变为 `a3fb6305c56f5abc51ba313dda01ceaf6d06dd38`。`git diff f8aa5a71..HEAD -- PROJECT_MAP.md` 仅含以下允许字段：

- 标题：`审阅草稿 v0.2` → `已审阅 v0.2`；
- 对象契约类型：`科研推演导航（审阅草稿）` → `科研推演导航（已审阅）`；
- `MAP_META`：`status=DRAFT` → `status=ACCEPTED`，`version=0.2`、`owner=A`、`snapshot=43ea7d92955b08b186c6642116537ce26c48cb1e` 均未变；
- 新增三个唯一验收标记各一行。

核对结果：

- `snapshot=43ea7d92955b08b186c6642116537ce26c48cb1e` 未变，且为受审 `HEAD` 与前序 `f8aa5a71` 的祖先（`git merge-base --is-ancestor` 均为 0）；
- 节点表、边表、GAP 表及正文科学状态均未改；节点中 `U10` 仍为唯一 `IN_PROGRESS`，其余节点状态未变；
- 未新增或删除任何节点、边、GAP，未改变任何科学结论、证据等级或路线。

## 3. 三标记唯一性与角色正确性

```text
MAP_ACCEPTANCE_A=1
MAP_ACCEPTANCE_D=1
MAP_ACCEPTANCE_HANDOFF=1
```

三个标记均为唯一 HTML 注释，冒号后各含一个存在的仓库 Markdown 证据链接：

| 标记 | 目标 | 核验 |
|---|---|---|
| `MAP_ACCEPTANCE_A` | [A 验收裁决](../../decisions/GOV_PROJECT_MAP_ACCEPTANCE.md) | 存在；角色为 A 最终裁决，限定“仅导航维护” |
| `MAP_ACCEPTANCE_D` | [D 最终验收复审](FINAL_ACCEPTANCE_REAUDIT_2.md) | 存在；角色为 D 独立审计，绑定 `f8aa5a71` 并明确不预签最终提交；本签核另行绑定 `a0da61bc` 完成最终提交核验 |
| `MAP_ACCEPTANCE_HANDOFF` | [冷启动接续与地图维护演练](COLD_START_TEST.md) | 存在；为接续与地图维护演练证据，含原始提示词、回复、演练 diff 及 A 证据边界说明 |

目标路径均位于仓库内且文件存在；标记语义与 `GOVERNANCE.md` §0.2 要求的“裁决、审计、接续验收”一致。

## 4. A 裁决范围与明确不签事项

[decisions/GOV_PROJECT_MAP_ACCEPTANCE.md](../../decisions/GOV_PROJECT_MAP_ACCEPTANCE.md) 准确限定为 **导航维护验收**，并明确记录：

- 证据边界：`COLD_START_TEST.md` 中“无聊天记忆新进程、未联网、未提交/未推送、零机器/自然/恢复运行、临时 worktree 随后销毁”等属于 A 单方过程声明，D 未独立核验，不将结果可复算冒充过程不可抵赖；
- 接受 `PROJECT_MAP.md` v0.2 不改变任何科学事实、证据等级、科学阶段或运行授权，`CURRENT_MAP_NODE: U10` 与 `CURRENT.md` 科学裁决不变；
- 明确不签自然运行、新自然谱系、预算解冻、机器 step/fetch/恢复/反事实运行；
- 明确不签 D09 整体实施/验收、B2 解除、冻结 `U1/L567/I08/D04` 物理或既有原件修改；
- 明确不签任何科学阶段升级，`PROJECT_MAP ACCEPTED` 仅表示导航维护验收；
- 未声称远端 CI 已通过。

## 5. 实际执行检查

```text
$ python3 -B tools/test_root_contracts.py
Ran 5 tests in 0.543s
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

检查器覆盖标题/版本/状态一致性、`ACCEPTED` 三标记唯一性与目标链接有效性、节点/边/GAP 结构、当前坐标一致性和 GAP 历史连续性。未访问远端 CI，不声称远端 Actions 已通过。

## 6. 结论与不签边界

**PASS**：受审 `main@a0da61bca252c7ba852e6141108c4ce840cc8d7e` 中 `PROJECT_MAP.md` v0.2 的 `ACCEPTED` 状态、标题、对象契约类型与三标记均符合治理要求，且仅表示**导航维护验收**。

本签核明确不签：

- 自然运行、任何机器 step/fetch/恢复/反事实运行、新自然谱系或预算解冻；
- D09 整体实施或验收、B2 解除；
- `U1/L567/I08/D04` 冻结物理修改或既有科学证据改写；
- 任何科学阶段升级；9a 仍为有界有限见证，9b/10 未通过，`CURRENT.md` 既有科学裁决不变；
- 远端 CI 通过结论。

本报告仅绑定 `a0da61bc`；后续对地图实质内容或治理检查器的修改须重新进入 DRAFT 并按规则审计。本签核仅新增本文件，未修改其他文件，未提交。
