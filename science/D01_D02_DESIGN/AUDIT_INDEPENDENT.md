# D01 v1.2 独立审计（工程侧独立复算）

日期：2026-12-14；审计对象：`design/D01_REQUIREMENTS.md` v1.2，Blob `f173a675e42e09f9cf17a136c39d637f476432bf`，审计 HEAD `c5958440717fcd152ae66545f27400b09c8c8eb8`（随后远端前移至 `2ec8786` 新增 D03，D01 Blob 未变，本审计对其同样适用）；分支 `engineering/e1-e2-u1-matrix-contract`，Draft PR #1。本审计由工程侧独立进行，不替代 D 的复审，不构成 A 裁决。零新增动力学、零机器拍、零恢复、零 Pool steps。

## 1. 实际执行的检查（独立复算，不引用 A 自证结论）

1. 需求结构：解析 D01 标题得 17 项需求 R01—R17；R14=RESEARCH_GOAL，其余 16 项=MUST。
2. 下游与依据：17 项需求的“下游/前期依据”与 `design/D08_TRACEABILITY.csv` 对应关系一致（前期依据的 source_id 集合 17/17 与 trace 完全相等；下游设计引用与 trace 一致）。
3. 追溯表：98 行；status 全部 `DESIGN_REQUIREMENT_NOT_MACHINE_PASS`；来源 E01—E18；98/98 `source_blob` 经 `git rev-parse <commit>:<path>` 与实际 Git Blob 一致。
4. AUD-01：`R02` 的 8 行 trace 的验收/反证拒绝措辞逐字与 D01 R02 规范文本一致（8/8）。
5. AUD-02：`D02_PHYSICS_CONTRACT.json`（Blob `db541cff094bbe21066a10db3f6cb18f3ef8f5d8`）12 条规则 P01—P12 的 `requirement_links` 与 `design/D08_D02_DECISIONS.csv`（Blob `2bdcab8d43a7b6e46b971ec0e7abb637014207f4`，106 行）逐条一致：
   - DIRECT 链接出现 40 次、CONTEXT 出现 24 次（17 个不同需求 ID，DIRECT/CONTEXT 互斥；每行 `requirement_ids == direct ∪ context`）；
   - 106/106 P—source 对与 JSON `sources` 一致；
   - CONTEXT 需求集合恰好是 D01 下游未列 D02 的 7 项需求（R05,R09,R11,R12,R13,R15,R16），且与 D 审计所列 24 对一致。
6. AUD-06/07 文本：R02 已含外部反馈白名单、供给/撤回固定律及禁止读取评分/目标/择时信号条款（D01 第 44—48 行）；R13 已限定为事前有限角色域上的 9b 严格积累充分验收，并排除等值替换与损失区间（第 154 行）。与 D 审计要求一致。
7. Unicode 编码数学（独立 Python 枚举，非原校验脚本）：1,112,064 个合法标量、`n` 唯一、max `n`=4,103,061,439；`3^20`=3,486,784,401 < max < `3^21`=10,460,353,203，21 位三窗口可恢复全部 `n`；历史等价类 5,876，分布 {8:128,16:1374,24:2187,32:2187}，表摘要 `2ff0dc8fa6958432a27c612f46963968a7aa16bf236899bc74eb41170f38ba9f` 匹配；三窗口重建逐项精确；`甲/例` 等历史碰撞对在新读法下 `n` 不同。
8. 运行 `node design/verify_d02_revision.js .` 的产物 `design/verified_d02_revision.json`（Blob `44de4303cdf75d2eb11dc142c4759b60a9b00f2c`）仅作文档一致性核对，未将其自证升级为独立审计；其中 `pool_steps=0`、`restore` 为空。

## 2. 结论

在“D01 文档内部一致性、追溯与 AUD-01/02/06/07 修订文本”这一限域内，独立复算未发现阻断性缺陷。该结论不等于：
- 将 D 的 `CONDITIONAL / REVISIONS_REQUIRED` 改为独立 PASS；
- 替代 D 的复审或 A 的最终裁决；
- 任何机器验收或科学阶段晋升（9a 有界，9b/10 未通过不变）；
- AUD-03（合法状态子集）、AUD-04（有限工作语义）、AUD-05（不预装目标生成器）已闭合——它们属 D02/D04 实施义务，需在 D04 实例化并由 D 复审。

## 3. 非阻断观察

OBS-1（跨文档措辞陈旧，不改变 OPEN 实质）：D01 第 232 行仍写“§215/216旧远端原件缺口、§229三原始gzip、§230未齐二进制镜像与未完成终点继续OPEN”，而配套文档（`CURRENT.md`、`design/D08_EVIDENCE_INDEX.md` 第 17 行、`design/D02_PHYSICS.md`）已记录 `2e587c51bfd414086002107dd3a1a3f88c957523` 的补档提交及“§229/230 raw 31/31 与 Git Blob 匹配、未全量解压复算；§214/215/216 补档尚未逐文件核验”。建议 A 在 D01 下次版本修订时同步措辞；验证状态本身维持 OPEN 仍属实。

## 4. 未独立核验项（保持原边界）

- §229/230 补充原始归档未独立解压复算（仅身份 Blob 匹配）；§214/215/216 补档未逐文件核验；§215/216 更早原件缺口与 §230 未完成终点维持 OPEN。
- 历史科学证据等级（REPORTED、§200 对照、§229/230 等）沿用前期记录，不因本审计升级。
- 其余：零新增物理、零新机器运行、零 CI 状态变化。
