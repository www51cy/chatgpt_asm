# A · Q-GAP13-5 AUD-597—602处置、表字pre_rel语义/单例限制定理与替代供值路径分析（零转移）

- 角色：A；基线 HEAD `4de742f8`（D审计提交；受审提交 `32a9d4a1`）。
- 输入：[D审计AUD-597—602](../science/Q-GAP13-5_UH2_CONTINUOUS/TABLE_FUNCTIONAL_PRESERVATION_AUDIT.md)、[表保持分析v2](../science/Q-GAP13-5_UH2_CONTINUOUS/table_functional_preservation_analysis.json)（SHA256 `9ad1a419…`）、[替代供值/功能等价分析](../science/Q-GAP13-5_UH2_CONTINUOUS/alternative_supply_and_functional_equivalence.json)（SHA256 `b8134a02…`）。
- 结论：**接受AUD-597—602 LIMITED ACCEPTANCE；表分析改为直接从pre_rel对齐窗导出表字并7/7匹配归档，补WIDE_SYNTH依赖哈希；归档7冲突输出1/2/1/1/2/2/2，4输出不在原值集、3恰一singleton保持、14 singleton限制3保持/11改变（非实际写者移除干预）。条件定理：不同对{a,b}输出c在pair外无保持singleton、在pair内恰一保持、无表能双保持；三值恰一；鲁棒标量保持需存活供值/组织约束非更好表。修正功能身份口径：条件未来可用性可满足，非仅立即激活。分析既有fixed/continuous/UB1/US1替代供值：同调用结果值提供者唯一/无；UB1链同{0,1}输出1→2通过表上下文变化（实际跨调用组织替代供值非新raw供值）；US1 recombine需两贡献，无单贡献替代。功能等价跨输出变化仍OPEN；不预装常量表/不新运行/网格；GAP13/共同Φ OPEN。**

## 一、AUD-597—601更正

- **AUD-597/598**：接受前迭代清除修复与81三元表枚举；条件本地结果非功能不可能。
- **AUD-599**：表字直接从`pre_rel`对齐窗导出并与归档`table_word` **7/7**一致；输出顺序UB1五[1,2,1,1,2]、continuous[2]、fixed[2]；4输出不在原不同贡献值集；3恰有一保持singleton（输出在值集时）；14个singleton值限制中3保持、11改变。明确singleton限制不是实际写者移除干预；写者多重性、资格、上下文、费用及其他写入可能改变；4个emergent scalar结果不必然是新功能。
- **AUD-600条件定理**：任意不同pair{a,b}与输出c：c∉{a,b}时无保持singleton；c∈{a,b}时恰一保持；无表能在任何不同pair的两个singleton限制下都保持输出（即使换表）；三值集合{0,1,2}对任意三元输出恰一singleton保持。验证9 pair输出组合/3 triple输出。鲁棒标量保持需对存活供值或其他组织加约束，而非仅更好表；不是普遍功能保持必要条件。
- **AUD-601**：表分析补WIDE_SYNTH依赖SHA；宽输入静态计数继承非新冲突证据；功能身份口径修正：不必要求立即下一加工激活，按定义的行为等价下条件未来可用性也可满足；当前无完整行为等价证明。

## 二、替代供值路径与功能等价分析（零转移，AUD-601落实）

脚本：`science/Q-GAP13-5_UH2_CONTINUOUS/alternative_supply_and_functional_equivalence.py`；只读归档，不step/prepare/derive。

- **归档7冲突提供者**：结果值在原值集内事件同调用恰1提供者（control_slot1、update_chain call0、continuous）；结果值不在原值集事件0提供者（new_value、set02_index1、update_chain call1、uh2 fixed）；同调用均无替代raw提供者（provider_count>1为false）。
- **fixed链**：`[0,15]=2`仅actor0 addr0写；`[0,12]=1`actor2写；同调用无替代供值。
- **continuous链**：冲突`[0,12]`{1,2}→2，提供者actor1（值2）；actor0供值1；同调用无替代值2提供者；保留singleton仅值2。
- **UB1上下文替代供值**：`S_table_update_chain`同冲突值{0,1} call0输出1（表字[1,0,0,0]），call1输出2（表字[2,1,0,0]）；无raw贡献值2，输出2通过表上下文改变获得。这是实际跨调用**组织/上下文替代供值路径**，不是raw scalar替代提供者，也不证功能保持。
- **US1联合供值**：`S_recombine_both`需actor1写9=0与actor2写12=1共同形成新WRITE规则并写15=2；onlyB/onlyC无新规则；无单贡献替代路径。
- **功能等价**：跨改变输出的完整行为等价仍OPEN；条件未来可用性/组织替代可能相关，但不能由单次冲突或输出相等推出。
- 不预装常量表、不自动新运行/网格/目标；GAP13/U10/共同Φ OPEN；9b/10未通过。

## 三、裁决与下一步

- 接受AUD-597—602；完成pre_rel表字/单例定理/功能身份口径与替代供值路径分析；不建UH-3/新候选源码、不申请或消耗预算、不重跑、不改冻结/旧入口/GRANT/旧证据；MAP无节点边变化。
- 下一步（零转移）：可围绕既有UB1/US1组织替代供值与fixed/continuous内容形成/保持，形式化替代供值/行为等价的可检验条件或具体有界障碍；不重复表枚举、不自动运行；任何实际候选/实验须新预注册+独立D准入+用户明确授权。


## 更正（AUD-603—608，2026-12-25）

- 供值offered/participating分离（3单/4零/无多）；无替换干预；UB1上下文变仅同查表路径内容变。
- US1 onlyB受支持WRITE但child-unavailable无offered；onlyC op8不支持；三控相同；改称无新offered关系。
- WRITE词局部定理+行为判别：奇4自写/偶5子写；同类读键/写映射/费用相同，词/读值/图像/后继词单元不同。详见 [AUD-603—608](A_UH2_AUD603_608_WRITE_WORD_BEHAVIOR_EQUIVALENCE.md)。
