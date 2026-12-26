# A · Q-GAP13-5 AUD-901—906 全状态值度量、可执行2m界与CTS-1耦合综合（零转移）

- 角色：A；基线 HEAD `e6fbece9`（D审计；受审提交 `19749bb3`）。
- 输入：[D全局组合审计](../science/Q-GAP13-5_UH2_CONTINUOUS/MCB1_GLOBAL_COMPOSITION_AUDIT.md)、[产品使能v47](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `32d9dee4fcb60aff3d8a021d771606e12da1084bba6dc4ea6752b92bf55d98cd`）。
- 结论：**接受AUD-901—906。修正GJD最终值度量只看lost-target之缺陷：新增full next material final diff（all actors fields M..BORN-1）；40 removals全next COMMIT，lost change triple10、lost-target final diff8、full final material diff19；full metric捕获基线无change x0 vs intervention x1类差异，如BASE2 mask5/7移除new0使final child15 2→0但无lost next triple（outside COM3 full-final genuine2，lost-triple outside0）；明确reject counterfactual不计causal；containment mask/status维持8/8。MCB可执行枚举m=1..8共87372非空mask，每m恰1成功subset、min2m=2..16，empty target default0；条件上界2m仅限独立fixed tables/no blocking，tight disjoint例；无独立性时union可改他target值集，无whole-machine界。按D905新建CTS-1跨目标耦合组织综合：7 actual coupled records(fixed8/continuous/Ming/BASE2/CONS1/COM3 step1-2)，channel presence word overlap5/control6/history7/resource7/table1/token4；明确word/control/child/history/table/resource耦合条件与全状态vs lost-triple区分；独立2m界在耦合下不适用，无whole-machine常量界；token仅成本参数/外部材料input受phase边界；无新classifier/大枚举/native。零机器转移；无原生/新预算/冻结修改；MAP不例行修订；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、AUD-901—904修正

- **902**：D recount40 removals/40 next COMMIT/10 lost change triples/8 lost-target final diffs；7 multi-offer final positives均COM3 step1 masks3,6,7,10,11,14,15，各singleton mask2同next projection，无新witness。
- **903**：GJD final metric仅检lost-change targets错误；新增full next material final state diff（all actors fields9..100）与reject flag。结果：full final diff **19** removals vs lost-target8 vs lost-triple10；GJD full-final genuine9（outside COM3=2: BASE2 masks5,7），lost-triple genuine8（outside0）；BASE2 new0 removal使next final child15 2→0但baseline/subset next changed triples均空，正属D903反例；不得把full-final差异称lost next output。counterfactual reject不进入causal（全40 next COMMIT）。
- **904**：MCB global noncompression theorem改可执行m=1..8枚举：非空mask总数**87372**，每m恰1成功subset（全选2m），minimal offers `[2,4,6,8,10,12,14,16]`；empty target默认0；m为抽象disjoint targets/independent fixed tables/no blocking，非native reachability/Q/credit/history。

## 二、AUD-905 CTS-1跨目标耦合组织综合

**条件上界**：独立targets+fixed tables+no blocking下m target projections上界2m（每target选≤2 offers取并）；由disjoint例tight。**无独立性时** union选择可改变其他target value set/blocking/history，故该界不适用，不能推出whole-machine常量界。

**实际耦合records综合（CTS-1）**：从whole-network既有记录综合7实例：
- fixed8：fields9/12→actor0 word fields9..12→next field15；costs40696/40709等；history delta/clear；
- continuous：field12多writer table冲突index→result2 joint attribution；target在word trit3；
- Ming wide input：token26126仅成本参数；ALLOC child/handle guard释放latent word；WRITE36改parent word→HALT；field10/child10耦合；
- BASE2：old actor2 field12→word0202→0201→parent15；new0 child actor2 field15；共享P0/R0/CHILD；full-final persistence diff child15；delta remaining；
- CONS1：P0=1/R0=0→field10→word0001+old window history clear；无next changed；
- COM3 step1/2：ZERO0 P0 6→0 redirect word0201 target15→9；field9→word2201 unsupported→old restore；history/cost/周期。

**结构通道计数**：instruction word overlap **5**；shared control/child **6**；history delta/clear **7**；shared resource GRANT **7**；aligned table window **1**；token cost parameter **4**。

**综合条件/约束**：耦合transition须联合评估instruction-word cells、P0/R0/S/CHILD共享controls、history clear union/next delta、aligned table conflict window、shared GRANT及token成本参数；per-target≤2不可独立union；实际输出区分next changed-triple与full next-final-state material差异（持久prior product可不同而lost-triple无）；token输入仅成本参数，外部材料input受relation-stage phase边界不重放；不建立新classifier/更大 disjoint枚举/native可达性。

## 三、边界

- GJD full-state计数/MCB 87372抽象枚举/CTS-1结构综合均为纯关系阶段有限记录与代数；非native/Q/credit/ROM/SHA/physical重放；无forced reader/loop/birth。
- 接受AUD-901—906；零机器转移；未改冻结U1-R源码/GRANT/冻结基座/旧证据；未请求或消耗新预算；MAP保持v0.6 DRAFT不做例行修订；GAP-13/U10/共同Φ OPEN；9b/10未通过。
