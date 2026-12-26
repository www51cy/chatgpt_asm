# A · Q-GAP13-5 AUD-889—894 单例充分性与MCB-1每目标结构界（零转移）

- 角色：A；基线 HEAD `eff28c32`（D审计；受审提交 `8d62f063`）。
- 输入：[D GJD审计](../science/Q-GAP13-5_UH2_CONTINUOUS/GJD1_CAUSAL_DOMAIN_AUDIT.md)、[产品使能v45](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `84e95063a1d7f6a9176d14d93de2e4c73b2e94141b328f434ab8a1b7824c23aa`）。
- 结论：**接受AUD-889—894。GJD-1完善：所有8.8 genuine positive rows均有contained singleton witness且next changed材料列表完全相同、old availability true（step1 masks3.. etc→mask2 ZERO0；step2 mask3→mask1 WRITE）；zero positive rows require multi-offer for this projection。修正实际new participants判定、reject branch不计lost、next status/requested cost与counterfactual next cost序列化、next actual participants；记录loss of change triple与final value effect区别；old availability仅existential fresh map非actual old participation/all functions；new relative map可redirect/restored非内源形成。按D893给出MCB-1 frozen-composition per-target结构界而非另名classifier/larger grid：三元目标value result在V时singleton可复现，不在V时只能是pair补集故pair可复现；全324 (V,table word)枚举 min witness singleton243/pair81/triple0→**每target value投影≤2参与offers**；raw fixed8 table trigger field10 V{0,1} word2100 result2 min2单例0/1；GJD 8/8 singleton projections一致；COMB table-diff target1一致。此界仅单target输出值投影，不约束history/old-word retention/blocking/Q/full joint；冗余仍可贡献。零机器转移；无原生/新预算/冻结修改；MAP不例行修订；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、AUD-889—892 GJD修正

- **890—891**：D recount5 states/39 masks/39 COMMIT/24 multi/6 singleton/32 old avail/10 new removal/8 positive/0 outside COM3；D比较全部8 positive与contained singleton，均同exact next changed材料且old avail true→zero positive要求multi-offer for projection；step1 singleton next field9 0→2，step2 singleton field9 2→0；step2 ZERO0同值非必要；selected size非actual joint causal dependence，removal测试focal contribution非old contribution。
- **892修正**：GJD causal removal仅对actual participating new offers；reject branch记录但lost_next=[]不计causal loss；next status explicit predicate要求COMMIT；记录`next_requested_cost`与`next_requested_cost_without`/`next_status_without`；next participants改actual participating；loss表记录`baseline_final`/`subset_final`/`final_value_loss`，区分change triple丢失与最终值变化；old availability注明existential fresh map非actual old participation/all functions；new relative map可为redirected/restored非内源形成。
- **结果**：39 subsets；positive rows8；with singleton witness8；requiring multi-offer for projection0；outside COM3 cycle genuine0（仅记录谓词有限域，非结构不可能/非requirement redundancy never contributes）。

## 二、AUD-893 MCB-1每目标结构界（非classifier/grid）

**定理/结构界**：
- Frozen material composition：单material target k，参与ternary writer values V⊆{0,1,2}，无blocking/nonternary：
  - |V|=1→value v；|V|≥2→pre-rel aligned table_word[TABLE_INDEX[sorted(V)]]。
  - 因result∈{0,1,2}：若result∈V，单offer of value result可复现target值；若result∉V，V必为其他两值pair（三值V必含所有结果），pair可复现。
  - 故**任一单material-target value投影最多2个参与offers可复现**；multi-offer必需恰为pair-result-not-in-V情形。
- 数值枚举：4个V(3 pairs+1 triple)×81 ternary table words=**324**；result∈V 243 / not81；minimal reproducing size1 **243**、size2 **81**、size3 **0**。
- 具体multi-offer witness：raw fixed8 `S_uh2_table_history_trigger` candidate0 field10，V{0,1}、table word`[2,1,0,0]` index0 result2；singleton写0/1均非2，pair输出2→min2。
- 交叉检查：GJD 8/8 positive projections均有singleton witness（0需multi）；COMB table result异于全writer target=1与raw一致；multi-offer rare但可能。
- **Scope**：只界单target value投影；不界多target/history clear/old word retention/blocking/Q/全joint事件；redundancy仍可贡献history/block/word；不是全局不可能或结构无多offer。

## 三、边界

- GJD/MCB为有限记录/冻结组合代数的结构分析与界，不是新classifier/larger subset grid/native reachability/共同Φ/9b/10证明；无强制reader/loop/birth。
- 接受AUD-889—894；零机器转移；未改冻结U1-R源码/GRANT/冻结基座/旧证据；未请求或消耗新预算；MAP保持v0.6 DRAFT不做例行修订；GAP-13/U10/共同Φ OPEN；9b/10未通过。
