# A · Q-GAP13-5 AUD-603—608处置、替代供值更正与WRITE词局部/行为等价分析（零转移）

- 角色：A；基线 HEAD `ba78b423`（D审计提交；受审提交 `a8d8cfd7`）。
- 输入：[D审计AUD-603—608](../science/Q-GAP13-5_UH2_CONTINUOUS/ALTERNATIVE_SUPPLY_AUDIT.md)、[替代供值v2](../science/Q-GAP13-5_UH2_CONTINUOUS/alternative_supply_and_functional_equivalence.json)（SHA256 `eff0067b…`）、[WRITE词行为等价](../science/Q-GAP13-5_UH2_CONTINUOUS/write_word_behavior_equivalence.json)（SHA256 `08870148…`）。
- 结论：**接受AUD-603—608 LIMITED ACCEPTANCE；分离offered/participating供值计数（归档3单/4零/无多；无实际替换干预；UB1上下文变化仅同查表路径内容变非证明替代路径/功能保持）；US1词/控制/解码修正：both[0,2,0,1] offered WRITE(0,15)=2；onlyB[0,2,0,0]支持WRITE但child-unavailable无offered关系；onlyC[2,2,0,1] op8不支持；三控相同非严格单变量；改称无新offered关系非无新规则。按AUD606/607构造合法快照直接derive 9 WRITE词：奇arg自写4[0,2,0,1],[0,2,1,0],[0,2,1,2],[0,2,2,1]/偶arg子写5；同奇偶类kind/读坐标键/写映射/有效读计数/compare宽度相同，但词/读值不同、关系图像不同、后继词单元57..60不同；给出同delta激活相同、后继行不同、observer区分、跨奇偶写映射不同等判别上下文。局部函数等价≠完整后继/观测/行为等价；无新运行/预算/网格/预装函数；GAP13/共同Φ OPEN。**

## 一、AUD-603—606更正

- **AUD-603**：接受前pre_rel/单例/widechar依赖/功能身份口径；无独立SHA重算。
- **AUD-604**：
  - 供值记录分离offered与committed_participating，不再dedupe覆盖来源标志；归档7冲突：3事件单提供者、4事件零提供者、无多提供者；无实际替换干预。
  - UB1 `S_table_update_chain`同{0,1}输出1→2仅同一查表路径内容由[1,0,0,0]变[2,1,0,0]；不证明替代路径或功能保持。
- **AUD-605 US1更正**：提取三事件actor0 addr0词与控制：
  - recombine_both word `[0,2,0,1]` op2 WRITE arg1 self，offered actor0 addr0 WRITE `(0,15)=2`；
  - onlyB word `[0,2,0,0]` op2 WRITE arg0 even selects child，但CHILD=0→child-unavailable，无offered关系；onlyB已形成受支持WRITE opcode；
  - onlyC word `[2,2,0,1]` op8 unsupported，无offered关系；
  - 三事件actor0控制`[1,2,6,0,2,0,0,0,0]`相同；非严格单变量干预。
  - 结论改为“onlyB/onlyC无新offered关系”，不是“无新规则”；仍无单贡献替代路径。
- **AUD-606局部定理**：固定actor/address与其他快照域，native derive op2 WRITE所有奇arg{1,3,5,7}选self、偶arg{0,2,4,6,8}选child；同奇偶类在合法状态下guards、读坐标集、写映射相同；词/读值不同，故非完整关系身份/未来等价。

## 二、WRITE词局部/行为等价分析（零转移，AUD-607落实）

脚本：`science/Q-GAP13-5_UH2_CONTINUOUS/write_word_behavior_equivalence.py`；构造合法parent-child快照，直接调用冻结`relations.derive`/`observe._relation_image`（不step），验证：
- 9个WRITE词分4/5：
  - self odd words：`[0,2,0,1]`、`[0,2,1,0]`、`[0,2,1,2]`、`[0,2,2,1]`；
  - child even words：`[0,2,0,0]`、`[0,2,0,2]`、`[0,2,1,1]`、`[0,2,2,0]`、`[0,2,2,2]`。
- 两类内验证：`same_read_coordinate_keys=true`、`same_writes=true`、`same_rel_kind=true`、`same_effective_read_count=true`、`same_compare_width=true`；但`read_values_differ=true`、`relation_images_differ=true`、`successor_rows_differ=true`、`full_relation_identity_equal=false`。
- 判别上下文/反例：
  1. 同self类`[0,2,0,1]` vs `[0,2,1,0]`：同delta键`[(0,57)]`激活结果相同（激活依赖读坐标键）；
  2. 同两词同局部写映射，但后继行在词单元57..60不同；
  3. observer_relation_image含word/read值，两词关系图像不同可区分；
  4. 跨奇偶：self写slot0目标 vs child写slot1目标，局部写映射不同，属不同局部函数。
- 谓词分离：same_local_action/kind/write_map/read_keys true；same_relation_identity false；same_activation_for_same_delta_keys true；same_compare_width true；same_successor_rows false；same_relation_observation false；same_full_behavior_under_defined_observation false（非证明所有观测下不等，需声明observer/允许输入）。
- 边界：构造合法状态未声称归档可达；纯数学derive/observe，非新机器运行/预算/网格/目标函数；不证共同Φ/自然/递归/功能身份。

## 三、裁决与下一步

- 接受AUD-603—608；完成替代供值来源分离/US1词控制更正/WRITE词局部与观测/后继判别分析；不建UH-3/新候选源码、不申请或消耗预算、不重跑、不改冻结/旧入口/GRANT/旧证据；GAP-13/U10/共同Φ OPEN；MAP无节点边变化，9b/10未通过。
- 下一步（零转移）：可基于WRITE奇偶类构造更完整观测相对行为等价/同余、寻找结合原生上下文/输入/下游观察的判别见证或有界障碍；不重复证据普查、不自动运行；任何实际候选/实验须新预注册+独立D准入+用户明确授权。


## 更正（AUD-609—614，2026-12-25）

- D 27/27读/有效读/写吻合；激活改用effective reads；delta17 raw false/effective true；共同历史delta59/60激活false/true。
- 新增原生竞争READ[0,1,0,0] P0=50读字段59供R0=0/1，仅variant激活；WRITE局部映射同。
- 归档fixed call1 variant：offered3同/激活同/写同/去word-read投影同/exact state异；观测相对非布尔普遍。详见 [AUD-609—614](A_UH2_AUD609_614_NATIVE_READER_DISCRIMINATION_AND_PROJECTION.md)。
