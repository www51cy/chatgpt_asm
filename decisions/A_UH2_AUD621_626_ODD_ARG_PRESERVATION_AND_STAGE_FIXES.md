# A · Q-GAP13-5 AUD-621—626处置、关系阶段费用/源修正与odd-arg保持类定理（零转移）

- 角色：A；基线 HEAD `eadabead`（D审计提交；受审提交 `c8ff84f7`）。
- 输入：[D审计AUD-621—626](../science/Q-GAP13-5_UH2_CONTINUOUS/RELATION_STAGE_CONGRUENCE_AUDIT.md)、[WRITE等价v4](../science/Q-GAP13-5_UH2_CONTINUOUS/write_word_behavior_equivalence.json)（SHA256 `b628e868…`）、[有限闭包v6](../science/Q-GAP13-5_UH2_CONTINUOUS/bounded_finite_closure.json)（SHA256 `e9e766fa…`）。
- 结论：**接受AUD-621—626 LIMITED ACCEPTANCE；修full_relation_stage信用顺序(raw/composition reject先于commit)、pre-step token、补source hashes(unified_basis_v1/combination_v1/resources)、schema v3；按AUD625改用既有有界闭包测试四odd args（1,3,5,7）归档快照variant：delta键{9,12}/{9,11}/{9,11,12}/{9,11,12}，next args1,4,4,7，changes committed writes 1,2,2,1；arg7正例保持self并要求下一offer，arg3负例next arg4 child CHILD=0无offer；next-stage观测/history/cleared记录。条件定理：最后trit覆写为1保持self类当且仅当中trit偶；任意覆写parity不可能不变；固定覆写保持取决于存活trit；组织依赖保持条件非新guard/target；availability≠activation。无新运行/预算/网格/目标；GAP13/共同Φ OPEN。**

## 一、AUD-621—625更正

- **AUD-621/622**：接受独立delta/reader同值/哈希；baseline patch匹配306行；base39776由40709-612-45-276推得非独立resource重算；history匹配报告未独立Python重跑。
- **AUD-623**：四odd args归档variant条件patch（保持archived关系读坐标/写映射）：
  - args1,3,5,7 均三关系active、compare45；delta键分别`{9,12}`、`{9,11}`、`{9,11,12}`、`{9,11,12}`；
  - next args1,4,4,7；CHILD=0；arg1/arg7保持self WRITE availability，arg3/arg5变为even child不可用失去；
  - committed changed writes计数1,2,2,1；arg7提供同当前投影与次局部可用性的不同编码，非完整未来等价；无概率/可达声称。
- **AUD-624条件定理**：最后trit覆写为1时，self类保持当且仅当中参trit为偶（0或2）；任意覆写最后trit时parity不可能保持对所有值不变；固定覆写保持取决于存活trit。属组织依赖保持条件，非新物理guard/target；availability非activation；清除历史与后续物理阶段仍重要。
- **AUD-625**：
  - `full_relation_stage`信用顺序已修：base+612+276>GRANT envelope；raw>GRANT先CREDIT_REJECT；else prepare成本，requested>GRANT先CREDIT_REJECT；仅预算内commit；记录raw/requested/credit_reject_branch。
  - 使用pre-step `arch_c1["token"]`而非successor cursor；source hashes补unified_basis_v1/combination_v1/resources；schema v3。
  - 下一阶段判别改用既有`bounded_finite_closure`：arg7正例 next_word`[0,2,2,1]` arg7 self、下一actor0 addr0 offered true；arg3负例 next_word`[0,2,1,1]` arg4 even child CHILD=0、下一offered false；记录next-stage event/history_out/cleared差异。

## 二、验证汇总

- 四variant full closure baseline匹配归档。
- arg1/arg7 next offered true；arg3/arg5 next offered false；next-stage actor0 addr0 offered同；changed committed writes [1,2,2,1]。
- 条件定理4例全部匹配；2保留2失去。
- 无新机器转移/预算/网格/预装目标。

## 三、裁决与下一步

- 接受AUD-621—626；完成费用/源/阶段比较修正与odd-arg保持类定理/下一阶段观测；不建UH-3/新候选源码、不申请或消耗预算、不重跑、不改冻结/旧入口/GRANT/旧证据；GAP-13/U10/共同Φ OPEN；MAP无节点边变化，9b/10未通过。
- 下一步（零转移）：可在既有闭包上比较odd/even参数类的下一阶段观测/history/费用等价或有界障碍；不重复孤立词普查、不自动运行；任何实际候选/实验须新预注册+独立D准入+用户明确授权。


## 更正（AUD-627—632，2026-12-25）

- helper compare_charged/support顺序修正；第二/第三阶段条件耗尽四variant delta/actors/同值写/清留/306字段/物理事件/EOF记录；word distance更名。
- 既有产品使能：fixed/continuous/US1/wide/E5比较；局部耗尽后无产品补依赖；证据分账。详见 [AUD-627—632](A_UH2_AUD627_632_NEXT_STAGE_EXHAUSTION_AND_PRODUCT_ENABLING.md)。
