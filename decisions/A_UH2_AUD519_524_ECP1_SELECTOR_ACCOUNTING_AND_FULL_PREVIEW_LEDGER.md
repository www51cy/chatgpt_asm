# A · Q-GAP13-5 AUD-519—524处置、ECP-1选择器计费/闭包口径与原生预览完整账本（零转移）

- 角色：A；基线 HEAD `8e78eae9`（D审计提交；受审提交 `99e9037f`）。
- 输入：[D审计AUD-519—524](../science/Q-GAP13-5_UH2_CONTINUOUS/ECP1_V3_NATIVE_PREVIEW_AUDIT.md)、[ECP-1 v4](../science/Q-GAP13-5_UH2_CONTINUOUS/executable_common_primitive.json)（SHA256 `0f3602cf…`）、[原生预览完整账本](../science/Q-GAP13-5_UH2_CONTINUOUS/native_legal_preview_witness.json)（SHA256 `6cafac20…`）。
- 结论：**接受AUD-519—524 LIMITED ACCEPTANCE；修正selector工作为一次遍历全部offered写条目实际计数（原生预览P=4328、C0=0；naive逐键两遍805008），消除重复扫描；selector测试改目标窗2并断言精确4/6；闭包穷举补144提交/112无提交/208一轮/48两轮并明确同时最大移除非最大可行子集；原生预览补完整prepare账本、直接derive重算一致、正确CHILD标签、实际selector/rejection/费用记录。P仍固定奇偶非内生；无新预算/运行/候选；GAP13/共同Φ OPEN。**

## 一、AUD-519—524更正

- **AUD-519**：接受字段范围/唯一ID/读相等/69 offers/306 entries/迭代拒绝源码核对；无完整原生Q。
- **AUD-520**：
  - 闭包穷举补全并与D独立JS一致：256表字中**144有效提交、112无提交、208一轮移除、48两轮移除、0非法冲突结果**；最大轮数2，终止上界≤69非空移除轮。
  - 明确同时最大移除闭包**不是最大可行存活子集**：两互斥单写者各自单独可行但同轮均被移除（新增测试：非材料键[0,4]两写者0/1均被拒、无提交）。
  - selector测试修正：目标字段改`[0,18]`（窗2 base8），不再用窗0字段10；不吞异常；断言10集合全部无KeyError、4三元奇偶、6含3回退base8精确计数。
- **AUD-521**：原生预览脚本修正标签`slot0_child_handle`（原误写parent）；补完整prepare账本：pre_rel/history/after_input完整行、active/occupied/releases/gates/token/tape/cursor/credit/base_cost、44条完整offered、各SHA；直接调用`relations.derive`对同快照重算44条关系与prepare完全一致（`direct_derive_matches_prepare=true`）。仍仅prepare零转移，非step/自然历史/归档可达。
- **AUD-522**：
  - selector工作改为**一次有界聚合遍历全部offered写条目**，每个被检查条目计数一次；P原生预览`selector_work_units=4328`（42 ALLOC×103写+2 WRITE×1写），C0=0；材料写条目3866、不同材料写键93；naive逐键扫描一遍402504、两遍805008；不再重复扫描。
  - 明确selector工作未计费、未换算credit；不声称预算必然超限；完整资源闭合未证。
- **AUD-523**：坐标范围闭合仅由验证输入/输出推出（单HOLE允许、冲突三元），非完整合法状态/epoch/rollback；历史仅512有界不变量，未与全部原生历史矩阵比对；P仍固定奇偶选择器，非内生上下文形成/宽字符共同律；完整Q后继与C0精化未证。P是否作为有用判别工程控制或弃用须后续裁决，不自动运行。
- **AUD-524**：无新机器能力/预算/重放/自然运行/冻结改动；D零转移。

## 二、修复后验证

- 归档表冲突：C0 7/7、P 7/7。
- 11次UH2归档调用：C0/P均11/11激活决策+键、11/11清除、11/11提交材料写、11/11费用吻合。
- 穷举/边界：256表字144提交/112无提交/208一轮/48两轮/0 HOLE；P 10值集4/6精确；6类validator拒绝全真；512历史不变量全过；两互斥单写者同时移除测试通过。
- 原生合法预览完整账本：active(0,1)，44 offered（42 ALLOC+2 WRITE），直接derive重算一致；C0 0合格无提交；P 2合格冲突表`[2,2,0,0]`项0=2写`[1,18]=2`清`[1,9]`；selector P=4328/C0=0，rejection rounds0；compare C0 4691/P4693，composition0/8。

## 三、裁决与下一步

- 接受AUD-519—524；ECP-1 v4与原生预览账本为受限可执行数学原语/零转移预览证据，不是原生候选/执行/共同Φ/native精化；不建UH-3/新候选源码、不申请或消耗预算、不重跑、不改冻结/旧入口/GRANT/旧证据；GAP-13/U10/共同Φ OPEN；MAP无节点边变化，9b/10未通过。
- 下一步（零转移）：若继续，需明确P作为判别工程控制或弃用的裁决依据，并补完整Q后继/C0精化或给出具体有界障碍；任何实际候选/实验须新预注册+独立D准入+用户明确授权。


## 更正（AUD-525—530，2026-12-25）

- 补selector helper与原语路径10/10等价；工作量C0 selector0+公共遍历4328总4328，P一次聚合4328总4328；naive两遍805008/4328=186仅聚合检查减少非总运行时间；未计费。
- 新增ineligible offered写者因果负控（无C结果1 vs 含不合格C结果2）；原生账本补initial_rows/offered word-kind/原语后继/native_step_successor=null；直接derive同实现非独立native精化。
- P仅保留判别工程控制，不晋升共同律；详见 [AUD-525—530](A_UH2_AUD525_530_ECP1_WORK_ACCOUNTING_AND_CAUSAL_CONTROL.md)。
