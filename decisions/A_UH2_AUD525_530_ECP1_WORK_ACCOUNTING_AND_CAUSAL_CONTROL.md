# A · Q-GAP13-5 AUD-525—530处置、ECP-1工作量/因果负控与原生账本补全（零转移）

- 角色：A；基线 HEAD `d66efc4e`（D审计提交；受审提交 `7339c415`）。
- 输入：[D审计AUD-525—530](../science/Q-GAP13-5_UH2_CONTINUOUS/ECP1_V4_NATIVE_LEDGER_AUDIT.md)、[ECP-1 v5](../science/Q-GAP13-5_UH2_CONTINUOUS/executable_common_primitive.json)（SHA256 `9dfac83d…`）、[原生预览账本v2](../science/Q-GAP13-5_UH2_CONTINUOUS/native_legal_preview_witness.json)（SHA256 `63ee666e…`）。
- 结论：**接受AUD-525—530 LIMITED ACCEPTANCE；补selector helper与优化原语路径10/10等价；修正工作量口径：C0 selector0+公共遍历4328总4328，P一次聚合4328含材料键收集总4328，naive两遍805008/4328=186仅计聚合检查减少非总运行时间，未计费未换算credit；新增ineligible offered写者因果负控（无C值{0,1}窗0结果1；含不合格C值2→{0,1,2}窗1结果2，属P声明语义非缺陷/内生）；原生账本补initial_rows、offered word/kind、C0/P原语后继、native_step_successor=null；明确直接derive同实现非独立native精化。裁决：P仅保留为判别工程控制，不晋升共同律；下一步先推导内容控制上下文及完整read/formation/consumption闭合或有界障碍；不自动运行/不建候选/预算。**

## 一、AUD-525—528更正

- **AUD-525**：新增selector helper与优化原语路径等价检查：10个值集全部一致（10/10）。
- **AUD-526**：接受D独立JS账本复算：44 offers、4328写、3866材料写、93材料键、零陈旧读、唯一delta(1,9)、ABSENT、无releases/gates、after_input==pre_rel；C0无合格/P actors0,1 addr48；compare4691/4693、composition0/8、抽象总费38699/38709、P剩余14539；表[2,2,0,0]索引0=2。D未重跑Python prepare/SHA。
- **AUD-527工作量修正**：
  - C0：selector work=0，但公共材料键遍历检查4328写条目，总检查4328；
  - P：一次聚合遍历全部offered写条目4328，同时收集材料键，无第二次遍历；selector work=4328，总检查4328；
  - naive逐键扫描一遍402504、两遍805008；805008/4328=186仅表示计数聚合检查相对naive两遍的减少，不是总运行时间；list membership等未计费；
  - P scope字符串已改为“all offered write entries inspected”；未计费、未换算credit、不声称预算超限；完整资源闭合需含拒绝与有界scratch成本映射，未证。
- **AUD-528因果负控与账本补全**：
  - 新增ineligible offered写者因果负控：目标[0,18]，A/B写值0/1由原生delta合格；C写值2无原生delta不合格。无C时offered值{0,1}索引0→窗0表项1→提交1；含C时offered值{0,1,2}索引3→窗1表项2→提交2，C仍不合格（eligible_count2）。这是P声明策略语义（资格前offered值含不合格提议），不是缺陷或内生内容形成；未来评估须显式因果负控。
  - 原生预览账本补：initial_rows及SHA、offered_with_word_kind（44条含word/kind）、primitive_successor_C0/P（rows_out/history_out）、native_step_successor=null；明确直接derive重算使用同一实现，不是独立native精化，无原生step后继。
- **AUD-529裁决**：P仅保留为**判别工程控制**，不晋升共同律；在进一步候选开发前，须推导内容控制上下文并给出实际read/formation/consumption闭合或有界障碍；若继续P，须说明科学问题并完成原生Q/费用/C0精化；不自动运行。
- **AUD-530**：无新机器转移/预算/重放/自然运行/冻结改动；D独立复算账本算术非Python执行/SHA/完整World合法。

## 二、修复后验证

- 归档表冲突C0 7/7、P 7/7；11次UH2归档调用C0/P均11/11激活/清除/写/费用吻合。
- 穷举/边界保持：256表字144提交/112无提交/208一轮/48两轮/0 HOLE；P值集10/10等价且4/6精确；6 validator拒绝；512历史不变量；两互斥单写者同时移除。
- 原生预览：C0 0合格无提交；P 2合格冲突表[2,2,0,0]项0=2写[1,18]=2清[1,9]；selector P=4328/C0=0；总检查C0/P均4328；rejection rounds0；compare4691/4693，composition0/8。

## 三、裁决与下一步

- 接受AUD-525—530；ECP-1 v5与原生预览账本v2为受限可执行数学原语/零转移预览证据；P仅为判别工程控制，非共同律/共同Φ/native精化/新机能力。
- 不建UH-3/新候选源码、不申请或消耗预算、不重跑、不改冻结/旧入口/GRANT/旧证据；GAP-13/U10/共同Φ OPEN；MAP无节点边变化，9b/10未通过。
- 下一步（零转移）：推导内容控制上下文及实际read/formation/consumption闭合或有界障碍；若继续P须明确科学问题并补原生Q/费用/C0精化；任何实际候选/实验须新预注册+独立D准入+用户明确授权。


## 更正（AUD-531—536，2026-12-25）

- 补同值第三提议与等表项控制；因果对比为正干预非无效应阴性；合成非原生因果见证。
- 结束常规ECP补丁序列，P仅判别工程控制；按AUD535检查既有原生关系：连续链原生写[0,11]0→2控制下一拍冲突表项字段11=2并写[0,12]0→2；fixed链原生写改规则词形成新关系；依赖/清除/本地费用闭合核对。详见 [AUD-531—536](A_UH2_AUD531_536_CONTENT_FORMED_CONTEXT_CONTROL.md)。
