# A · Q-GAP13-5 AUD-759—764 W1范围、候选D契约与ROOT/Q3–Q5可检验要求（零转移）

- 角色：A；基线 HEAD `3149b489`（D审计；受审提交 `040fcb76`）。
- 输入：[D W1/MAP v0.6审计](../science/Q-GAP13-5_UH2_CONTINUOUS/W1_MAP_V06_AUDIT.md)、[产品使能v23](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `798381f6…`）、[PROJECT_MAP v0.6草稿](../PROJECT_MAP.md)。
- 结论：**接受AUD-759—764 LIMITED ACCEPTANCE（修正与MAP增量语义综合；非MAP生命周期验收）；修正候选D契约未证假设；明确W1范围与回顾性负控；MAP修正BR-W参考/B范围/UH2语义/decision链接；从ROOT/Q3–Q5派生具体可检验要求而非泛泛非A新颖。零机器转移；无新原生调用/预算/网格/冻结修改；不扩展P0；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、AUD-759—760候选D与W1

- **759**：source diff确认两见证均用raw committed_participating过滤；continuous lookup由c1_stage重建，与D raw check一致；无新转移。
- **760 W1范围**：AUD483-488 W1仅排除七个快照中“每个单一参与写者同索引项”，不排除参与集合改变或联合上下文；lexicographic选择为子集，结论接受。
- **契约调和**：候选D contract中effective reads/activation、history、resources改为`PROPOSED_ASSUMPTION_NOT_ESTABLISHED`，明确选词需读其词/有效上下文/history未指定、无same-cost证明；与unproved flags一致；`contract_reconciled_with_unproved_flags=true`。
- **回顾性负控**：raw committed_participating筛选是回顾性负控，不是可执行候选律；记录`retrospective_participant_filter_is_negative_control_not_executable_candidate_law=true`。

## 二、AUD-761—763 MAP v0.6修正与具体可检验要求

- MAP节点/边/GAP块与e83584d8比较：48节点/89边、edges/gaps identical、无新N边；S01唯一active且与CURRENT一致（D762）。
- **修正**：
  - BR-W为参考资产，不是已证ASM祖先；
  - B损失exact projection/history，不必然功能损失；
  - effective reads/clear/表组合陈述限UH2实现，不外推US1/legacy；
  - decision输入链接修正为`../PROJECT_MAP.md`；
  - S01 §4.2.1与row同步上述修正。
- **具体可检验要求（AUD763）**：从ROOT与Q3–Q5派生：既有有效生产组织在固定资源内保持可用，并实际参与形成另一有效组织；区分保持与替换；先对归档正/反证据评估再选择构造；不强制仅为新颖而不同。
- **MAP流程**：停止例行MAP文字修订；下一研究须实际使用地图；独立无聊天记忆接续/维护演练仍待完成；本会话有先前上下文，不能认证memory-free；MAP保持v0.6 DRAFT，未ACCEPTED。

## 三、边界

- 接受AUD-759—764；全部零机器转移/只读归档/纯函数/文档修正；未新建候选或UH-3、未改冻结/旧入口/GRANT/旧证据、未申请或消耗预算、未运行原生调用/自动网格；GAP-13/U10/共同Φ OPEN；9b/10未通过。


## 后续闭环（AUD-765—768，2026-12-25）

- 文献修正闭环；候选D same-constraint句补标proposed assumption；MAP 48/89 blocks unchanged DRAFT。按ROOT/Q3-Q5构造归档判别见证/阻碍：fixed8 call0->call1满足old保持+products9/12型新distinct reader+output15+cleared9/12+cost40709；负案例continuous cond/no_table_write/US1 onlyB/C/widechar/token49/ALLOC均失败相应条款；law矩阵A唯一满足已测试全部bounded条款；范围bounded witness/obstruction非自然证明/普遍不可能。详见 [AUD-765—768](A_UH2_AUD765_768_REQUIREMENT_WITNESS_AND_OBSTRUCTION.md)。
