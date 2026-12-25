# A · Q-GAP13-5 AUD-639—644四层可执行模型、独立推导与3×2条件关系阶段（零转移）

- 角色：A；基线 HEAD `34344538`（D审计；受审提交 `35dbd775`）。
- 输入：[D四层因果审计](../science/Q-GAP13-5_UH2_CONTINUOUS/FOUR_LAYER_CAUSAL_AUDIT.md)、[产品使能v3](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `e5469d0b…`）。
- 结论：**接受AUD-639—644 LIMITED ACCEPTANCE；修正固定变化谓词/连续布尔/child不可用/支持子集/US1目标/四层模型为可执行；独立纯模型复算固定与连续call0/call1全通过；完成3×2条件矩阵、信用/Q/全写历史、固定形成干预对比。零机器转移；不新建候选/预算/网格/目标；不证明下游复用或递归累积；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、AUD-639—641修正

- **固定变化谓词（640）**：要求 committed field15 存在且值=2、pre15=0、accepted actor0 addr0 写入`[0,15]=2`、actor0 addr0 offered在call0不存在/call1存在、after==before状态链接、无中间input/gate/age/age_releases、独立纯阶段提交目标15=2；缺commit/错误值不再以None!=pre误判；phase provenance绑定归档事件、索引0/1与tick0/1。
- **连续布尔由归档/模型推导（640）**：结构身份（actor/address/kind/word/read keys/writes）两拍完全相同；读值差仅actor2读field11 `0→2`；资格/支持改变。故 `enables_different_productive_relation_identity=false`由结构集合相等推导；`changes_eligibility_or_context_only=true`由结构同+读值异+资格变推导；`enables_different_productive_relation_if_output_context_effect=true`由表项2=2与写12=2推导；`replenishes_effective_dependency=true`由field11∈delta∩独立支持集推导。
- **child不可用（640）**：固定restore12为even arg WRITE，`child_required=true`；row0 CHILD=0，`st.resolve(...,0)=None`→`child_unavailable=true`由实际字段推导，不再字面量。
- **支持子集（640）**：不再信任归档activation；独立用推导关系与`eff(r)∩独立delta`计算支持，并对每个子集构造对应history变体运行完整纯阶段模型（关系推导/费用/信用/组合/Q/写/历史）。
- **US1（640）**：`single_contribution_enough`改为目标特异谓词：onlyB/onlyC关系变化须含`[0,15] 0→2`；实际onlyB/onlyC变化空→false。联合使能要求both目标变化且accepted写`[0,15]=2`，两者均true。
- **D 641 raw核对**：连续call1表`[2,1,2,0]`、index2、target(0,12)旧0、A/B提供target12值1/2、C提供target11值2、全部支持仅delta`(0,11)`、实际cost40717；actor0 addr0上下文word`[2,1,v,0]`解码op7 UNSUPPORTED（六个v下均无actor0 addr0关系形成）。独立纯模型与归档一致。
- **四层模型（640）**：以纯函数执行结果替代仅字符串描述：形成（固定restore derive）、激活（独立支持子集与六例eligible）、选中上下文（表窗口/index/result）、提交效应（changed_writes/rows/history）；分离检查均为真。

## 二、独立纯阶段模型与归档验证

- 纯函数：`u1r.relations.derive`、`u1r.resources.work_cost`、`u1r.state.patch`、`u1r.state.legal`、`u1r.combination_v1._latent_history`；显式阶段边界为归档`pre_rel`（post-input/age/gate）直接输入，不重放物理阶段。
- 固定/连续call0与call1四个归档调用全部匹配：推导offered精确相等、独立support等于归档activation、delta、eligible数、committed_writes、relation_changes、完整history_after、冲突表lookup、base/compare/composition/requested/charged费用、status与Q合法检查全部通过（`all_four_archive_calls_match=true`）。
- 固定形成可执行derive：实际word`[0,2,0,1]`→actor0 addr0 WRITE `[0,15]=2`；仅恢复field9→`[2,2,0,1]` op8无关系；仅恢复field12→`[0,2,0,0]` even child无关系；两材料改变对精确self WRITE arg1必要，而独立激活支持`{9,12}`空0/{9}3/{12}3/双3→支持冗余。连续支持`{11}`空0/{11}3→必要充分。

## 三、3×2条件关系阶段矩阵（D642/643落实）

- **输入域/边界**：源为实际归档连续call1的`pre_rel`/`history_before`；unified、tick=1、token=1114112 ABSENT、GRANT=53248；仅在关系阶段变化当前field11=v∈{0,1,2}与历史field11=v(d=0)或v+1 mod3(d=1，异三元；v2,d1即归档历史0)，其余当前/历史字段、活动槽、offered写图保持；不重放物理阶段，不做原生转移。条件于合法关系阶段与充足信用。
- **六例结果**（v,d→output12）：
  - (0,0)→0、(0,1)→0、(1,0)→0、(1,1)→1、(2,0)→0、(2,1)→2。
  - 全部三关系eligible iff d=1；target12输出=v iff d=1否则0。
  - target12新颖 iff d=1且v≠0；精确target2 iff d=1且v=2。
  - 激活充分性不足：v0,d1有3 eligible但target12=0（同值目标；target11 0→2为额外材料改变）。内容不足：d0六例均0 eligible、输出0。
  - v1,d1输出1为替代产物（同时target11 1→2额外改变）。
  - 六例均status COMMIT、raw40709、requested40709(d0)/40717(d1)（≤53248）、Q合法；relation_stage全部条件通过。
  - 实际归档v2,d1与模型费用、delta、支持、committed writes、relation_changes、lookup与完整history_after一致，`all_archive_comparisons_pass=true`。
- **形成对比**：连续六例offered结构身份（含word/read keys/writes）完全固定且与归档一致；变化只在激活/上下文。actor0 addr0上下文word`[2,1,v,0]`六例均op7 UNSUPPORTED，不形成新关系；冲突表窗口`[0,0]`index2返回v。
- **解释边界**：这是条件纯数学/阶段模型，不是完整原生复放；无通用函数判据；v0/d1与v1/d1的target11变化提示局部无产物不等于全局无产物；不证明下游复用或递归累积。

## 四、裁决、边界与下一步

- 接受AUD-639—644；所有修正与分析均为零转移只读归档/纯函数派生；未新建候选或UH-3、未改冻结/旧入口/GRANT/旧证据、未申请或消耗新预算、未自动网格或自然运行。
- 无新机器预算/步进授权；GAP-13/U10/共同Φ OPEN；9b/10未通过；MAP无节点或边变化。
- 下一步（零转移）：可在此可执行关系阶段模型上继续构造条件性形成/激活/上下文/提交的精确约束或反证，优先复用既有fixed/continuous/US1归档与纯函数；停止描述性综合、机械奇偶/词普查与通用门禁开发；任何新候选/实验须新预注册+独立D准入+用户明确授权。


## 后续更正（AUD-645—650，2026-12-25）

- 强制执行输入合法性；q_legal仅在提交检查时记录/信用拒绝为None且q_legal_checked=false；分离requested/charged/compare_charged/composition_cost_requested/charged；support仅在raw<=GRANT后计算；新增加载的8个u1r实现模块源哈希绑定；归档比较新增完整rows_out_equal与accepted_identities_equal（四调用全通过）。完成条件递推与既有生产链对比。详见 [AUD-645—650](A_UH2_AUD645_650_CONDITIONAL_RECURRENCE_AND_EXISTING_CHAINS.md)。
