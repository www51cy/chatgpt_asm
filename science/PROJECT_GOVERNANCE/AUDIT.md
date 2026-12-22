# D 独立审计｜根项目对象契约与 PROJECT_MAP 维护能力

- 受审对象：[main@43ea7d92955b08b186c6642116537ce26c48cb1e](https://github.com/www51cy/chatgpt_asm/commit/43ea7d92955b08b186c6642116537ce26c48cb1e)；对照 84c5542960dedba9e1a873968984fcb8bd06f2a0、原地图草稿 0c93002ad4d120b974db2bd8e09ff324dd116413。
- 范围：根文档及新增治理检查；零机器拍、零自然授权、零冻结源码修改；不重新审计历史全部科学结论。
- 裁决：**ACCEPTED_LIMITED（根文档初衷、职责分离及现有回归） / OPEN（可由陌生 AI 按固定结构维护推演网络的完整验收）**。对后者的结构检查存在实测缺口，不能宣告完整通过。并非要求立刻改科学主线或回退根文档。

## 1. 受审身份、实际 CI 与原件保持

远端 compare 证明两提交、7个变更路径：AGENTS/CHARTER/CURRENT/GOVERNANCE/PROJECT_MAP/README 及 tools/check_repository.py；无机器源码、冻结基座、实验原件或科学状态改动。对 PROJECT_MAP 新版去掉新对象头后逐字比较，原草稿 18,643 字符全部相同，故本轮仅整合地图并新增根对象契约，不新增科学结论。受审 HEAD 结束复查不变。

直接下载7个文件，实际 git hash-object 与远端 blob 7/7匹配：

| 路径 | blob |
|---|---|
| README.md | 8dd1cc082dd1b24649324020c69c2852c24cf4d4 |
| CHARTER.md | 89bdd91a11a6c2cab2d947378dcb281d666cc991 |
| AGENTS.md | e5f72f263622988148f7224c9adceadf5517e853 |
| GOVERNANCE.md | f3c8cf6b7976c5672ef17c2571f2266cc0d8a22b |
| CURRENT.md | 19c068deb6788bc8e7663f42b8bd21c9783f6c97 |
| PROJECT_MAP.md | 9dbca3178f2110af9d986faf42f93f9adc18aa9a |
| tools/check_repository.py | 0c9b6e97ddfa5512ee6f4f214bdaec88c0e1e2a5 |

[Actions run 50991284939](https://github.com/www51cy/chatgpt_asm/actions/runs/50991284939) 精确 head_sha 等于受审提交、push、completed/success。4作业 success：治理不变量、G14-J、L567、NL54-R5B。实际 [治理作业日志](https://github.com/www51cy/chatgpt_asm/actions/runs/50991284939/job/157422211717) 显示十项 PASS（entry_and_links、design_inventory、package_manifest、raw_gzip_manifest、tracked_caches、root_hygiene、payload_manifest_scope、dead_workflow_references、schemas、root_object_contracts）。此为远端实际 CI 证据；D未在本地复跑全仓历史机器回归。

## 2. 实际负控（独立局部计算）

在隔离临时目录用受审版本七个完整、经blob核对的文件，直接导入受审 check_repository.py，执行 check_root_object_contracts()。逐个替换单一文档并恢复原件，不改变机器源码或 Git 工作树。预期是面向「完整维护契约」的判定，不声称现有检查器已经承诺所有语义判别。16项共1正控、15故意不合法修改；1正控通过，3负控被拒绝，12负控仍返回空错误列表。尤其未知父、重复ID、非法边、缺根属于可机械判定而未实现的检查，不是要求程序识别科学真伪。

| 试验 | 完整契约预期 | 现有函数实际 | 判断 |
|---|---|---|---|
| `baseline` | PASS | PASS | 一致 |
| `missing_header` | FAIL | FAIL | 一致 |
| `missing_initial_intention` | FAIL | PASS | 漏检 |
| `header_missing_duty_and_boundary` | FAIL | PASS | 漏检 |
| `fake_contract` | FAIL | PASS | 漏检 |
| `unknown_parent` | FAIL | PASS | 漏检 |
| `illegal_edge` | FAIL | PASS | 漏检 |
| `duplicate_id` | FAIL | PASS | 漏检 |
| `missing_root` | FAIL | PASS | 漏检 |
| `unknown_status` | FAIL | PASS | 漏检 |
| `stale_frontier` | FAIL | PASS | 漏检 |
| `missing_current_marker` | FAIL | FAIL | 一致 |
| `duplicate_current_marker` | FAIL | PASS | 漏检 |
| `missing_gov_section` | FAIL | FAIL | 一致 |
| `missing_map_contract_row` | FAIL | PASS | 漏检 |
| `readme_wrong_read_order` | FAIL | PASS | 漏检 |

另直接调用 check_links，采用一份隔离探针文档，包含既存 PROJECT_MAP 的不存在锚点、真实不存在的本地文件、仓库外绝对路径 /etc/passwd、无效的 GitHub commit URL。仅 ABSENT.md 报错；外部 URL 不检查、锚点被截掉、仓库外绝对路径存在即通过。这是该函数的实际边界，不将未验证远端 URL 误报为已经确认损坏。完整 CI 本次未在变异副本上跑；此为直接函数级负控。

## 3. 问题与严重性

| 编号 | 发现 | 建议 |
|---|---|---|
| GOV-01（阻断完整维护验收） | PROJECT_MAP 仍为自然语言混合表格，节点根/父、边型、状态、证据、去向未设唯一结构。出现复合 ID、范围、文字式关系。GOVERNANCE 仅列验收名，未规定具体合法节点契约。实际 unknown_parent/illegal_edge/duplicate_id/missing_root 等全部通过。 | 在现有 PROJECT_MAP/GOVERNANCE 内定一个可解析的规范区，稳定节点ID、父节点及独立边、初衷、依据、结果、边界、去向、受控状态；ROOT唯一，关系缺失进入GAP。以同一个来源生成或校验人读视图，不增加平行权威文件。 |
| GOV-02（阻断完整维护验收） | check_root_object_contracts 仅搜索标题字符串、GOVERNANCE名及若干词是否出现；缺初衷/职责/边界、伪造头、缺治理表项仍通过。 | 解析并要求非空必要字段、每个根对象恰有一个契约及对应治理登记，规范与检查器同步。 |
| GOV-03（重要） | CURRENT 标记仅检查存在；重复标记通过。阅读顺序在三文件一致，但故意反转README顺序也通过。 | 验证标记唯一且在规则后；阅读顺序定义单一权威并检查各入口的一致性。 |
| GOV-04（重要） | 维护职责有歧义：GOVERNANCE 的 HANDOFF 是「由责任角色更新」，AGENTS 则 A维护交接入口，B/C/D只提交自己成果；AGENTS 未显式列出地图重大节点更新义务（GOVERNANCE 已指定A）。 | 保持A独占地图、CURRENT、HANDOFF入口，角色只提交成果；AGENTS 明确按重大节点触发地图更新、普通任务不进地图，核对状态后再结项。 |
| GOV-05（重要） | main 已整合 PROJECT_MAP 但标题仍「审阅草稿」，未明确草稿/接受的版本生命周期；版本快照字段存在于正文但不具唯一格式；README 仍含长设计状态摘要，超出导航职责；CURRENT 旧历史记录仍多，属前序遗留而非本轮新增。 | 标明 map_version/status/evidence_snapshot/owner，明确 D/A 审查后何时升级；README保留导航，状态只指CURRENT。历史原件不删除，CURRENT历史压缩需单独裁决且保留固定历史入口。 |
| GOV-06（重要） | 现有链接检查只能检测本地解析路径存在，不保证仓库内、锚存在或外部提交可达；状态枚举、地图前沿与 CURRENT 无结构绑定，stale_frontier 试验通过。 | 对本地路径限仓库内、检查关键锚/固定Git引用；机器可检验 active node 是否存在及其状态，不以检查器自动判定科学结论/运行授权。外部缺证仍明确OPEN，不新增无限网络门禁。 |
| GOV-07（验收义务） | 单次正控和原有四CI作业通过不能证明新执行者可接续；当前没有独立无聊天记忆接续测试。 | 在契约修订和负控通过后，以新会话仅依据仓库重建北极星、当前U10、真实依据、停止路线与授权边界，并完成一次有证据的地图维护演练；不得声称本轮已取得。 |

现有规范中 GOV 的受控状态枚举与 PROJECT_MAP 的 REPORTED 需分开定义：REPORTED是证据等级，不应直接等于任务状态。D/I/N边的真实科学依据仍由人/独立D审查；结构门不能宣称能判真。

## 4. 复算（无机器推进）

下列代码在具有受审 Git 对象的仓库根运行，从固定提交物化七文件到临时目录；调用原检查器，不修改工作树。试验与本轮隔离副本实际执行等价（本轮7文件通过GitHub读取并确认blob；以下改用git show物化）。

```python
import tempfile, subprocess, importlib.util
from pathlib import Path
sha="43ea7d92955b08b186c6642116537ce26c48cb1e"
paths=["README.md","CHARTER.md","AGENTS.md","GOVERNANCE.md","CURRENT.md","PROJECT_MAP.md","tools/check_repository.py"]
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    for p in paths:
        path=root/p
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(subprocess.check_output(["git","show",f"{sha}:{p}"]))
    spec=importlib.util.spec_from_file_location("checker",root/"tools/check_repository.py")
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    orig={name:(root/name).read_text() for name in m.ROOT_OBJECT_DOCS}
    mp=orig["PROJECT_MAP.md"]; gov=orig["GOVERNANCE.md"]; cur=orig["CURRENT.md"]; readme=orig["README.md"]
    def headerless(text):
        return '\n'.join(l for l in text.split('\n') if not l.startswith('> **对象契约**：类型='))
    tests=[
      ("baseline","PROJECT_MAP.md",mp,True),
      ("missing_header","PROJECT_MAP.md",headerless(mp),False),
      ("missing_initial_intention","PROJECT_MAP.md",mp.replace("初衷=保持从初衷到当前的发展逻辑；","",1),False),
      ("header_missing_duty_and_boundary","PROJECT_MAP.md",mp.replace("职责=根问题、重大节点、E/D/I/N 关系与逻辑断点；边界=不记录日常流水、不替代 CURRENT 裁决或原始证据；","",1),False),
      ("fake_contract","PROJECT_MAP.md","> **对象契约**：类型=伪造\nGOVERNANCE.md\n",False),
      ("unknown_parent","PROJECT_MAP.md",mp.replace("| H01 / ROOT |","| H01 / UNDEFINED_PARENT |",1),False),
      ("illegal_edge","PROJECT_MAP.md",mp.replace("H02（D/I）","H02（Z）",1),False),
      ("duplicate_id","PROJECT_MAP.md",mp.replace("| H02 / H01 |","| H01 / H01 |",1),False),
      ("missing_root","PROJECT_MAP.md",mp.replace("**ROOT**。","**NO_ROOT**。",1),False),
      ("unknown_status","PROJECT_MAP.md",mp.replace("OPEN 表示不能确认","BANANA 表示不能确认",1),False),
      ("stale_frontier","PROJECT_MAP.md",mp.replace("当前唯一推进任务是 U10。","当前唯一推进任务是 U999，且允许新自然运行。",1),False),
      ("missing_current_marker","CURRENT.md",cur.replace("<!-- CURRENT_STATE_BEGIN -->","",1),False),
      ("duplicate_current_marker","CURRENT.md",cur.replace("<!-- CURRENT_STATE_BEGIN -->","<!-- CURRENT_STATE_BEGIN -->\n<!-- CURRENT_STATE_BEGIN -->",1),False),
      ("missing_gov_section","GOVERNANCE.md",gov.replace("## 0. 根对象契约","## 0. 其他",1),False),
      ("missing_map_contract_row","GOVERNANCE.md",'\n'.join(l for l in gov.split('\n') if not l.startswith('| `PROJECT_MAP.md` |')),False),
      ("readme_wrong_read_order","README.md",readme.replace("README → CHARTER → PROJECT_MAP → AGENTS → CURRENT → GOVERNANCE","CURRENT → README → AGENTS → CHARTER → GOVERNANCE → PROJECT_MAP"),False)
    ]
    for name,p,changed,expected in tests:
        assert name=="baseline" or changed!=orig[p],name
        path=root/p
        path.write_text(changed)
        try:
            errors=m.check_root_object_contracts()
        finally:
            path.write_text(orig[p])
        print(name,expected,not errors,errors)
    (root/"link_probe.md").write_text("[good](PROJECT_MAP.md#missing-anchor)\n[bad](ABSENT.md)\n[escape](/etc/passwd)\n[remote](https://github.com/www51cy/chatgpt_asm/blob/not-a-commit/ABSENT.md)\n")
    print(m.check_links(["link_probe.md"]))
```

## 5. 独立审计结论

保留此次有价值的根文档契约及地图引入。下一项应为一次有限的契约精化及负控验收，不是另建管理平台，不是重做历史230节，不是启动新机器运行。科学当前位置仍按 CURRENT 的 U1-R 形成候选 D04 费用/Q/独立前像精化；9a有界、9b/10未过。D仅出具本审计，不修改根文件、不作A最终裁决。
