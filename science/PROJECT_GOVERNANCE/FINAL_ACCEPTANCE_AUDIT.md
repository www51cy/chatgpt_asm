# D 独立验收审计｜R2/R3/R4 残余、GOV-07 与 PROJECT_MAP 升级条件

- 受审对象：`main@8ddc1f145907b3eb23be9ef0264f93ae7a38f493`。
- 前序报告：[science/PROJECT_GOVERNANCE/FINAL_REAUDIT.md](FINAL_REAUDIT.md)（受审 `5c3a419b`，CONDITIONAL；残余 R2/R3/R4 与 GOV-07、PROJECT_MAP DRAFT）。
- 本轮新增核验对象：`5e45b781dc123a509bf2988595f4885cc7cd21c7`（工具/测试）、`8ddc1f145907b3eb23be9ef0264f93ae7a38f493`（COLD_START_TEST.md）。
- 角色与范围：D 独立审计。仅核验治理检查器、负控测试、COLD_START_TEST 证据及 PROJECT_MAP 升级条件；零机器拍、零自然运行、不重做科学历史、不修改冻结基座或既有科学证据。仅新增本报告，未修改其他文件，未提交。
- 裁决：**CONDITIONAL**。R2 已闭合；R3 的活跃文档锚点扩展已生效，但“其他根文档固定提交存在性检查”实现位置错误、实际未生效；R4 的本地 `HEAD/HEAD^` 基准只缩小一步窗口，多提交后本地无 `ASM_MAP_BASE_SHA` 仍可绕过；GOV-07 的维护演练可复现，但新会话无记忆/未联网等过程声明无法从仓库独立核验，且新会话答案把 snapshot 前缀误写为 `43ea7d923…`（实际 `43ea7d929…`）。因此**尚不具备由 A 无条件将 PROJECT_MAP 从 DRAFT 升级为 ACCEPTED 的条件**，须先修正下列阻断项。不签自然运行、D09、B2 解除、冻结物理修改或任何科学阶段升级。

## 1. 受审身份、提交范围与工作树

```text
$ git rev-parse HEAD
8ddc1f145907b3eb23be9ef0264f93ae7a38f493
$ git branch --show-current
main
$ git status --porcelain=v1
（空，开工工作树干净）
$ git log --oneline -5
8ddc1f14 A: record no-context cold-start and PROJECT_MAP maintenance drill evidence
5e45b781 A: tighten PROJECT_MAP title/version, anchor scope and local provenance checks
c825def1 D: final re-audit of governance R1-R5 corrections and AGENTS dedup (CONDITIONAL)
5c3a419b Merge governance re-audit corrections and research decision questions (#5)
b6a5454c Describe acceptance markers without fake Markdown link placeholders
```

`git diff --name-status 5c3a419b..8ddc1f14` 仅 4 个路径：

| 路径 | 提交 | 类别 |
|---|---|---|
| `science/PROJECT_GOVERNANCE/FINAL_REAUDIT.md` | `c825def1`（前序 D 审计，本轮核验基线） | 审计报告 |
| `tools/check_repository.py` | `5e45b781`（+15/-2） | 治理检查器 |
| `tools/test_root_contracts.py` | `5e45b781`（+2/-1） | 负控测试 |
| `science/PROJECT_GOVERNANCE/COLD_START_TEST.md` | `8ddc1f14`（+164） | 治理证据文档 |

`git diff --name-only 5c3a419b..HEAD -- bases design science mathematics engineering artifacts decisions local-archive CURRENT.md` 为空；`git diff --name-only 5e45b781..HEAD` 仅 `science/PROJECT_GOVERNANCE/COLD_START_TEST.md`。未改冻结基座、物理、设计、既有科学证据或 CURRENT；未改 PROJECT_MAP。`git diff --check 5c3a419b..HEAD` 退出 2（仅新增 COLD_START_TEST.md 第 3–5、146、154 行行尾空白），属文档卫生小项，不影响检查器。

## 2. 受审 HEAD 实际命令

```text
$ python3 -B tools/test_root_contracts.py
test_negative_controls ... ok
test_positive ... ok
test_provenance_and_gap_continuity ... ok
Ran 3 tests in 0.303s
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

CI 文件 `.github/workflows/engineering-verify.yml` 第 140–143 行仍传 `GITHUB_TOKEN`、`ASM_MAP_BASE_SHA` 并同作业运行两个检查器；本审计只读本地文件，未访问远端 Actions，不声称远端 CI 通过。

## 3. 残余 R2/R3/R4 独立负控（均在 /tmp，不写仓库）

### 3.1 R2 标题/版本子串边界 — 闭合

`check_map` 改为 `re.fullmatch(r"# ASM 项目科研推演网络（PROJECT_MAP · " + re.escape(expected) + r"）", title)`。以实际地图/当前页在内存做负控：

| 试验 | 实际结果 |
|---|---|
| 当前真实地图基线 | `[]`（PASS） |
| 标题改为“审阅草稿 v0.20”而元信息 v0.2 | `MAP_META title/version/status mismatch` |
| 标题追加后缀 ` extra` | 同上失败 |
| 全角括号改为半角 | 同上失败 |

`test_root_contracts.py` 已加入 v0.20 回归。R2 闭合。

### 3.2 R3 锚点与固定提交边界 — 部分闭合，根文档固定提交检查未实际生效

- 非根活跃文档/设计文档锚点已覆盖：`check_links` 对全部 `ACTIVE_DOCS` 与 `design/*.md` 调用 `check_anchor`。独立负控：`engineering/README.md` 链接 `../CHARTER.md#no-such-anchor` 返回 `missing Markdown anchor`；`design/doc.md` 缺失锚点同样失败；合法锚点通过。非 `ACTIVE_DOCS`/`design` 的历史任务文档仍不在此机械范围。
- **缺陷（R3 未闭合项）**：`tools/check_repository.py` 在 `check_map_provenance()` 中第 467 行先对 `pins` 执行存在性检查，第 477–484 行才从 `ROOT_OBJECT_DOCS` 收集固定提交并加入 `pins`；其后 `pins` 再无任何使用。因此“其他根文档固定提交检查”是死代码，与 `5e45b781` 提交说明及 `GOVERNANCE.md` §0.2 “检查器核验根文档/地图证据的 Markdown 锚、本地目标、固定提交存在性”不符。独立负控：

| 试验（临时 Git 仓库，有效 snapshot） | 实际结果 |
|---|---|
| `README.md` 加入不存在的 40 位全零 commit 固定链接 | `[]`（**未检出**） |
| `CURRENT.md` 加入同类假固定链接 | `[]`（**未检出**） |
| `PROJECT_MAP.md` 加入同类假固定链接 | `MAP commit missing/unverified: 000…`（可检出） |

当前真实根文档固定链接（`CURRENT.md` 6 个、`PROJECT_MAP.md` 8 个含 snapshot）经本地 Git 对象库全部存在，故修正收集顺序不会破坏当前仓库；但该检查当前无负控测试覆盖。修复应把根文档 `pins` 收集移到第 467 行存在性检查之前（或在收集后重跑检查），并增加根文档假固定链接负控。

### 3.3 R4 本地 GAP 基准边界 — 改进但未闭合

新增非浅克隆 `HEAD`、`HEAD^` 到 GAP 比较基准。独立临时 Git 仓库验证：

| 场景 | 实际结果 |
|---|---|
| O 无 GAP-02；A 加入 GAP-02；B 删除 GAP-02 且 snapshot=O；HEAD=B，HEAD^=A | `MAP previous GAP removed: GAP-02`（**新 HEAD^ 生效**） |
| 随后 C 提交（HEAD=C，snapshot=O，HEAD^=B 仍无 GAP-02） | `[]`（本地无环境变量时**仍通过**） |
| 精确复现“快照推进到删除提交”：B 删除 GAP-02，C 设 snapshot=B，HEAD=C，HEAD^=B | 无 `ASM_MAP_BASE_SHA`：`[]`；设 `ASM_MAP_BASE_SHA=A`：`MAP previous GAP removed: GAP-02` |

因此 R4 将本地检测窗口缩至一步，但多提交后本地无基准仍可绕过；CI 传入 `ASM_MAP_BASE_SHA` 时闭合，前提是环境变量不被跳过。`test_root_contracts.py` 未新增 HEAD/HEAD^ 基准的正负回归测试。R4 作为已声明本地边界保留，非单靠本地检查器闭合。

## 4. GOV-07 新会话接续与地图维护演练证据

### 4.1 可复算与事实核验（实际执行）

- 受测提交 `5e45b781` 为 HEAD 的父提交；`5e45b781..HEAD` 仅新增 COLD_START_TEST.md，受测地图/工具/根文档与 HEAD 相同。
- 从 COLD_START_TEST 提取 EX01 diff，应用到 `git show 5e45b781:PROJECT_MAP.md` 副本：`git apply --check`/`git apply` 成功，结果 blob 为 `1ffea11d6c0b366aa9a7dc81fa207db5c06716e4`，与文档 diff 头 `61ced669..1ffea11d` 及“1 file changed, 2 insertions(+)”一致；仅新增 EX01 节点与 `U10→EX01 (E)` 边。
- 在 `/tmp` 的 HEAD 文件副本中应用该 PROJECT_MAP 后实际运行两个检查器：`test_root_contracts.py` 3/3 OK、`check_repository.py` 11 项全 PASS，与 COLD_START_TEST 声明一致。
- 答案主要事实与仓库一致：Q1–Q6、9a 有界/9b/10 未过、当前 `U10`/`CURRENT_MAP_NODE: U10`、N01 I08 68,488 拍/42242 消亡/累计 1 出生、136 PASS/40 LIMITED/8 异常、GAP-01…GAP-10 描述、阅读顺序与根文件职责、E/D/I/N 规则、DRAFT/ACCEPTED 三标记规则、除 I 节点外状态枚举等；地图当前 41 节点（30 OPEN、8 ACCEPTED_LIMITED、2 NOT_REACHED、1 IN_PROGRESS）、79 边（71 E、7 I、1 D）、10 GAP，与答案一致。
- **事实笔误**：COLD_START_TEST 第 100 行写 snapshot 为 `43ea7d923…`，实际 `PROJECT_MAP.md` 第 23 行为 `43ea7d92955b08b186c6642116537ce26c48cb1e`（第 9 位为 `9` 非 `3`）。该 snapshot 确为当前 HEAD 祖先（`git merge-base --is-ancestor` 退出 0），但精确身份字段抄错。

### 4.2 无法核验的声明与证据边界

COLD_START_TEST 提供了完整提示词、回复正文、演练 diff 和命令结果，足以独立复算**维护演练的结果**；但以下属于 A 的单方过程陈述，仓库内无原始会话记录、session ID/时间戳、CLI 工具调用日志或环境隔离记录，D 无法独立核验：

- 被测进程确为“无聊天记忆的全新会话”、prompt 外未带入先前答案/预期结论；
- 进程未联网，也未加载仓库外配置/记忆（未记录 HOME/配置目录/网络隔离设置）；
- 未提交/推送、机器/自然/恢复实验零执行、临时 worktree 随后销毁；
- 答案为该新进程直接产出而非 A 事后整理（答案内容可由仓库文件复推，单凭文本不能区分）。

演练提示词还直接给出了父节点 `U10`、边型 `E`、状态 `OPEN` 及证据文件存在性等具体条件，适合验证“按规则登记”，但不构成对未知规则发现的独立测试。若 GOV-07 要求 D 对“无上下文新会话”本身签字，建议补充可回读的原始会话日志/哈希或独立见证重跑；至少修正 snapshot 笔误并清除行尾空白。若 A 接受该单方陈述作为过程证据，应明确将上述声明标为 A 提供而非 D 已核验。

## 5. PROJECT_MAP 现状与 ACCEPTED 条件

地图内容自 `5c3a419b` 未变（blob `61ced6699ddf1ab76aed5e341a135744a01169e9`）：标题精确为 `# ASM 项目科研推演网络（PROJECT_MAP · 审阅草稿 v0.2）`，`MAP_META version=0.2; status=DRAFT; owner=A; snapshot=43ea7d92…`，无 `MAP_ACCEPTANCE_*` 标记；结构检查与证据/锚点检查实际通过，本轮未发现地图内容本身的新阻断。`PROJECT_MAP` 当前仍 DRAFT，符合生命周期。

**但尚不具备由 A 直接升级为 ACCEPTED 的条件，精确阻断项：**

1. **R3 治理检查器缺陷**：`tools/check_repository.py:477-484` 根文档固定提交检查为死代码，使 `GOVERNANCE.md` 所述“根文档…固定提交存在性”未实际执行；须修正位置并补负控测试后重新受审。
2. **GOV-07 过程证据与事实修正**：COLD_START_TEST 中 snapshot 前缀 `43ea7d923…` 错误，须更正为 `43ea7d929…`；同时“无聊天记忆新会话/未联网/未提交/零机器运行”等声明目前仅为 A 叙述、无原始日志可核验，须补原始证据或由 A 明确接受并记录该证据边界，D 才能据 GOVERNANCE §0.2 完成“无聊天记忆新会话接续”验收。
3. **R4 本地边界仍需保持 CI 基准**：本地多提交后无 `ASM_MAP_BASE_SHA` 仍可通过删除 GAP 的负控；升级后必须确保 CI 环境变量不被移除/跳过，并建议补本地 HEAD/HEAD^ 回归测试。
4. 上述完成且 D 明确验收后，A 仍需按规则在同一受控修订中写 `MAP_ACCEPTANCE_A`、`MAP_ACCEPTANCE_D`、`MAP_ACCEPTANCE_HANDOFF` 三个唯一真实证据链接，并将标题/状态改为“已审阅 v0.2”/`ACCEPTED`；在此之前不得代 A 修改。

## 6. 明确不签事项

- 不批准自然运行、新自然谱系、预算解冻或任何机器 step/fetch/恢复/反事实运行；不声称本轮已运行任何科学/机器实验。
- 不签 D09 整体实施或验收、B2 解除、冻结基座/物理修改（含 `bases/`、`design/` 与既有科学证据改写）。
- 不签任何科学阶段升级：9a 保持有界，9b/10 未通过；不覆盖 CURRENT 既有科学裁决，不修改 CURRENT.md。
- 不将 PROJECT_MAP 标为 ACCEPTED，不代 A 写验收标记或裁决；不声称远端 CI 已通过。
- 本审计仅绑定 `main@8ddc1f145907b3eb23be9ef0264f93ae7a38f493` 的上述核验结果，结论为 **CONDITIONAL**。
