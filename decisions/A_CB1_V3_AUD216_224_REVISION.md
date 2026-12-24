# A · Q-GAP13-5 CB-1 v3：AUD-216—219 补处理与 AUD-220—224 裁定

- 角色：A（科研经理）；基线 HEAD：`50c021eabcaefefd3956ba0927ad645bb8dac8f4`。
- 输入：最新审计 LIMITED ACCEPTANCE（81律数学接受、CB-1 HOLD、AUD-216—219未处理、AUD-220—224新增）；[CB-1 v3 结果](../artifacts/U1_R_UNIFIED/base_composition_v1/RESULT.md)、[源码](../bases/U1-R/src/u1r/base_composition_v1.py)、[预注册v3](../artifacts/U1_R_UNIFIED/base_composition_v1/candidate_prereg.json)。
- 结论：接受81律数学资产；**CB-1 v2继续HOLD**，并在同候选源码做v3必要安全/语义修订（不增CB-2、不选V半格、不执行、不改冻结U1-R/旧入口）。零机器/自然转移。

## 一、AUD-216—224 处置

| 编号 | 处置 |
|---|---|
| AUD-216 | 接受并修复。HOLE=3非Z3值；仅所有值∈{0,1,2}的材料冲突参与Z3组合；任何含非0/1/2值的材料冲突不可组合，所有写该键关系整条拒绝（同非材料冲突）；单值HOLE写保留冻结。事件分列`nonternary_material_conflict`。静态分析：正常合法derive下S2/3无HOLE、WRITE拒v3、ALLOC仅同值free行，故含HOLE异值冲突正常不可达，防御规则仍保留。 |
| AUD-217 | 接受。局部novel/necessary contributor不等于下游功能必然贡献；事件与预注册写明需后继READ/WRITE与旧F测试，不宣称功能。 |
| AUD-218 | 接受并严格执行。onlyA/onlyB为同一both种子的工程反事实，单actor窗口48更换为filler；construct脚本断言base/history差异仅3个非等值程序格[row,57/58/60]，其余全同，并明确非自然分支。 |
| AUD-219 | 接受并修复。事件改用`attempted_participating`/`committed_participating`与`composed_conflicts_attempted/committed`；`conflict`分列nonmaterial/nonternary；Q_REJECT保留attempted、committed清空；CREDIT_REJECT只扣base+fixed、compare/compose不扣；requested/charged分列。 |
| AUD-220/221 | 接受独立81律复算与计数口径：27二元结合律对应9种不同二元表；完整n元一致9律（6全序半格+3 V半格）；口述与artifact已统一。 |
| AUD-222 | 接受。结合性不设为基础物理必要条件；历史顺序/路径有意义；不选V半格替换CB-1，不造CB-2。 |
| AUD-223 | 接受。幂等/集合式组合丢失重复次数、顺序与部分历史；单个结果不能恢复组合历史，不声称累积；需多格/历史证据。 |
| AUD-224 | 接受接续缺口；本轮把AUD216—219直接落到CB-1 v3源码/预注册/事件与断言，不另造任务。 |

## 二、v3 身份与边界

- 源码 `base_composition_v1.py` SHA `e037987adb9f2aa15ec4d4272972d0c9c1ec18b724355b0aba1a4bf50f70c459`；checkpoint `U1-R-G1-CB1/v3`；prereg schema `u1r-cb1-base-composition-prereg-v3`；6合法种子零转移checkpoint roundtrip通过。
- 保留3槽×102/92格/物理/derive/reads∩delta/H'=X/GRANT/观察；无新字段/指令/目标D-K/模板；旧 `u1r.step` 不改。
- 候选/旧/自然转移0；旧F保持、下游消费、完整成本、D准入均未验；CB-1仍是待检验假设，不是已确立基础物理。

## 三、下一步

- 停止局部代数穷举与CB-1静态版本循环；若D继续此候选，先审v3材料/HOLE域、尝试/提交语义、单窗口负控与成本，再要求完整旧F与下游执行计划；无D+用户授权不执行。
- 研究主线回到统一最小单元基础组合结构（BR-W/45→92历史/§159/178/180/R5B/MC–UC/CLR1/T5/T8）；不从单格运算继续收缩；不增CB-2；GAP-13 OPEN。
