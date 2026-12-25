# A · Q-GAP13-5 AUD-627—632处置、下一阶段闭合/条件耗尽与既有产品使能关系分析（零转移）

- 角色：A；基线 HEAD `962a7270`（D审计提交；受审提交 `1981e499`）。
- 输入：[D审计AUD-627—632](../science/Q-GAP13-5_UH2_CONTINUOUS/ODD_ARG_NEXT_STAGE_AUDIT.md)、[WRITE等价v5](../science/Q-GAP13-5_UH2_CONTINUOUS/write_word_behavior_equivalence.json)（SHA256 `b628e868…`）、[有限闭包v7](../science/Q-GAP13-5_UH2_CONTINUOUS/bounded_finite_closure.json)（SHA256 `34465734…`）、[既有产品使能分析](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `5ee728c0…`）。
- 结论：**接受AUD-627—632 LIMITED ACCEPTANCE；修helper compare_charged=raw≤GRANT且requested≤GRANT、support仅raw≤GRANT后计算（fixture无影响、不推广helper）。补四odd variants第二/第三阶段：args1/7 delta{15}仅actor0同值写15=2清15余delta空；args3/5 delta{12,15}actors1/2同值写9=0,12=1清12留15；四第二次patch全306字段不变；按第二次rows/history不再执行第三拍（cursor3==tape3→EOF），条件剩余delta下derive offered但eligible0，无新material变化；availability/再执行不证持续生产复用；同值清历史可功能相关。记录第二阶段物理事件（arg7 gate[0,46,0,0]但rows不变）与token/releases/gates/全rows/history/cost；word distance更名distance original[0,1,1,1] vs relative initial[0,1,1,0]。按AUD631既有产品使能：fixed products9,12→新关系actor0 addr0写15；continuous产品11→delta/选中上下文项→冲突写12；US1两贡献联合新规则；wide外部token单拍改变offered无后续依赖；E5 gate/TTL独立谱系；局部耗尽后无产品补依赖归档；自然/构造变体明确分离；不预装循环/强制即时激活；不新运行/预算/网格；GAP13/共同Φ OPEN。**

## 一、AUD-627—630更正

- **AUD-627**：`full_relation_stage` `compare_charged`修`raw<=GRANT and requested<=GRANT`（composition reject时false）；support在raw≤GRANT后才计算（raw reject support空/eligible0），与native一致；当前fixture无影响；helper不推广为通用实现。
- **AUD-628**：四variant第二阶段（条件于物理不变及archived读写映射）：
  - args1/7：delta`{15}`，仅actor0活跃，同值写15=2，清15，余delta空；eligible均1。
  - args3/5：delta`{12,15}`，actors1/2活跃，同值写9=0、12=1，清12，留15；eligible均2。
  - 四第二次patch全306字段不变；call1 base39776、token ABSENT、无input/gate/age事件（arg7第二阶段检测到gate事件`[0,46,0,0]`但写值不改字段；记录为物理事件）。
  - 本比较为条件关系阶段，非独立full closure native replay。
- **AUD-629**：条件局部耗尽：第二次后args1/7余delta空；args3/5留唯一delta15且archived上下文无剩余offered有效reader；对第二次rows直接derive（不执行第三closure，cursor3==tape3→EOF）：四变体剩余delta下eligible均0、无新material变化。正可用/可再执行不证持续生产复用；同值写可经清历史功能相关；非全局吸收或功能丢失定理。
- **AUD-630**：pre_rel作为pre-step重跑物理：baseline匹配归档；variant物理幂等未由baseline证明，已记录第二阶段token/releases/gates/全rows/history/cost，arg7 gate事件明确；`word_changes_after_patch`更名`word_distance_from_archived_original`（[0,1,1,1]）并加`word_changes_relative_to_variant_initial`（[0,1,1,0]）。

## 二、既有产品使能关系分析（零转移，AUD-631落实）

脚本：`science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.py`；只读归档。

- **fixed实际链**：call0产品字段9,12（2→0、0→1）成为call1历史delta键，并被新offered关系actor0 addr0读，提交新写15=2；实际使能不同生产性关系并补充有效依赖。
- **continuous实际链**：call0产品字段11=2成为call1 delta键及冲突选中表项，冲突字段12值{1,2}结果2写12=2；补充有效依赖并提供上下文，不产生新边身份。
- **US1实际归档**：recombine_both两贡献联合形成新WRITE规则并写15=2；onlyB/onlyC无新offered关系；联合使能，无单贡献路径。
- **宽字符外部物理源**：ABSENT/A/明 offered0/3/2、accepted0/3/2、input0/24/22、writes0/104/104；同调用改变内容/offered关系，无后续同事件调用补充跨拍依赖；外部token非内部形成产品。
- **gate/TTL生命周期源**：E5 gate写tick106/恢复、TTL释放tick64270属D04 v0.3独立谱系允许物理源；不冒充UH2自然证据/持续复用。
- **与局部耗尽比较**：fixed/continuous产品在消费前实际使能/补依赖；两拍端点耗尽后无归档产品再补新依赖。材料保持/规则可用≠功能保持；同值写可清历史故功能相关；不预装循环或强制即时激活。
- **证据分账**：无原始有限空白自然生成证据；内部产品为构造有限实验种子；构造数学variant与归档实际commit分开记录。

## 三、裁决与下一步

- 接受AUD-627—632；完成费用/support修正、第二阶段闭合/条件耗尽/物理事件账本与既有产品使能分析；停止odd/even普查；不建UH-3/新候选源码、不申请或消耗预算、不重跑、不改冻结/旧入口/GRANT/旧证据；GAP-13/U10/共同Φ OPEN；MAP无节点边变化，9b/10未通过。
- 下一步（零转移）：可围绕既有产品使能（fixed新关系/continuous上下文/US1联合）与局部耗尽差异，构造跨阶段生产性复用条件/有界障碍；宽输入/gate生命周期仅允许物理源、不预装重复；不自动运行/网格/目标；任何实际候选/实验须新预注册+独立D准入+用户明确授权。


## 更正（AUD-633—638，2026-12-25）

- continuous身份enables false/context-only true；fixed accepted写15=2变0→2；US1目标15；wide跨拍UNKNOWN。
- 条件激活极小性：fixed支持{9,12}冗余(空0/单3/双3)；continuous{11}必要充分；材料形成两改必要（恢复9 op8/恢复12 even child CHILD0）；四层分离。详见 [AUD-633—638](A_UH2_AUD633_638_PRODUCT_ENABLING_AND_ACTIVATION_MINIMALITY.md)。
