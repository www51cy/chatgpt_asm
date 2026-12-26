# A · Q-GAP13-5 AUD-895—900 MCB计数修正与全局2m非压缩定理（零转移）

- 角色：A；基线 HEAD `02e8c07a`（D审计；受审提交 `a0989b51`）。
- 输入：[D MCB审计](../science/Q-GAP13-5_UH2_CONTINUOUS/MCB1_STRUCTURAL_BOUND_AUDIT.md)、[产品使能v46](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `cef32a89499f92e5bd1a6b86535e61d9d854c9d15f0d893700cd7bba935d5d68`）。
- 结论：**接受AUD-895—900。修正GJD containment检查加入mask containment；序列化counterfactual next status/cost及reject不causal；区分lost change triple10与final value effect8：40 removals全next COMMIT，其中2处change loss不改最终值（COM3 step2移除WRITE后baseline/subset final均0，说明pre change不同）；genuine joint change-triple8 vs final-value7，outside COM3均0。MCB-1枚举重述：公因子 V=[0,1,2]81 singleton/0 multi；每pair[0,1]/[0,2]/[1,2]各54 singleton/27 multi；总计min1=243/min2=81/min3=0（0而存在key3）；324枚举仅组合覆盖非自然频率；raw min2继承AUD873。修正`MCB1_per_target_bound_le2`只检正计数且明示key3 count0。新增全局非压缩结构定理：m个disjoint targets各需0/1两offers且table结果2时，复现全部m个输出2需2m offers；m=1/2/3为2/4/6；per-target ≤2不推出全局≤2或关系压缩；抽象非native。保持fixed content-dependent combination，下一步聚焦joint target/history/control/resource结构而非又一标量枚举。零机器转移；无原生/新预算/冻结修改；MAP不例行修订；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、AUD-895—898修正

- **895**：GJD实际new participants、reject branch lost=[]、next requested cost/status/counterfactual序列化已具；containment搜索加`(rr.mask & srow.mask)==srow.mask`；40 removals next status全COMMIT，reject无causal计数。
- **896—897**：D独立324枚举与A一致；per-V明细：triple81/0，pairs54/27 each；总计243/81/0；`min_size_counts`含key3=0，顶层检查改为仅检value>0键并明确min3 count0（避免全键<=2误判）。324为均匀组合覆盖非自然频率；raw min2为AUD873继承。
- **898**：GJD区分`lost_change_triple_any`与`final_value_loss_any`；40 removals：lost change triple **10**，final value differs **8**，2处为change-triple loss但最终值未变（COM3 step2 mask1/mask3移除WRITE：baseline/subset final均0，仅pre change不同）。genuine joint按change-triple为8，按final-value为7；outside COM3两者均0。singleton containment8/8 mask-contained证仍成立。

## 二、AUD-899 MCB-1全局非压缩结构定理

**定理**：per-target value compression（≤2 offers/单个material target）不能推出全局关系压缩或全输出≤2上界。对m个disjoint material targets，每target两offers分别写0/1，固定table word使V={0,1}时result2（不属V）；要复现所有m个target最终输出2，每target必须同时选用两个offers，故最少需**2m offers**；任一target缺一offer则输出0或1而非2。证明：per-target minimality（MCB每目标需2）+disjoint independence/no blocking；m=1/2/3抽象例为2/4/6 offers。

**Scope**：抽象disjoint targets/独立fixed tables，不含blocking/control/history/Q交互，非native reachability；说明需要研究joint target/history/control/resource结构，不能以单target标量界推断全局；不新增标量枚举。

## 三、边界

- GJD/MCB为有限记录/冻结组合代数分析与抽象结构定理；非native/Q/credit/ROM/SHA/physical重放；无forced reader/loop/birth；无新预算/冻结修改。
- 接受AUD-895—900；零机器转移；MAP保持v0.6 DRAFT不做例行修订；GAP-13/U10/共同Φ OPEN；9b/10未通过。
