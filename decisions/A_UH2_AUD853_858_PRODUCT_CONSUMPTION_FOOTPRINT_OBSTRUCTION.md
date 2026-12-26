# A · Q-GAP13-5 AUD-853—858 新产品消费、足迹阻碍与CI边界修正（零转移）

- 角色：A；基线 HEAD `39684a14`（D审计；受审提交 `1b77be13`）。
- 输入：[D BASE2审计](../science/Q-GAP13-5_UH2_CONTINUOUS/BASE2_FEEDBACK_AUDIT.md)、[产品使能v39](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `2002c461fcc63f64ab4644e9767f17aac693b2f05f162aabe3467f2ca4c732ad`）。
- 结论：**接受AUD-853—858；CI补next participant map identity/status/eligibility-participation分离/newness basis/固定compare_cost为回顾性干预非native replay等scope；D855确认BASE2三步delta/clear/material更新精确3/3，但step2后剩余delta actor2 field15在stage2三derived maps无reader、无global stop；D857确认BASE2新map被restored map取代、child15未被消费、old actor2在固定offers下因果恢复word0201，属old→restored production非new→further development。按D857新建CONS-1实际消费：fixed8 call1 pre/history + P0=1,R0=0观测值构造；step0 new actor0 word0201写actor0 field10 2→0，old maps保持participants；step1 sole delta(0,10)、cleared(0,10)，old actors1/2仅由(0,10)支持并参与消费，new word变0001 ALLOC empty，无changed；step2 delta空/无participant停止。受控移除new offer丢失current field10、next delta(0,10)及next old participant maps。结构条件：消费需fresh preserved map + k∈Eff_current(O) + next delta + commit clear/Q；BASE2 child(2,15)不在old Eff故报告域内不可消费（非全局不可能）。零机器转移；无原生/新预算/冻结修改；MAP不例行修订；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、AUD-853—857边界/修正

- **853 CI scope**：next participant identity现同时记录actor/address与functional map keys；next metric加入baseline/subset next status、eligible vs participating计数、missing/gained participant map keys、derived diff字符串digest；newness basis按state标明（prior participating maps/source base maps等），不声称统一formation；subset compare cost保持固定并标注为回顾性代数干预，非native cost replay。
- **854**：D recount36行14 output diff/19 next diff；聚合其余未独立重放；本步新输出更新到39干预（加入CONS1）。
- **855 BASE2 raw确认**：fixed8 call0 patched actor0 fields9..12 2200→0202、CHILD0→517；actor2 E1 S2 PARENT0 CHILD513；actor0 CHILD517合法live target引用，非互反parentage或birth；frozen derive允许live target无PARENT guard。三阶段material/delta/clear精确匹配；step0 parent12 2→1与actor2 field15 0→2，step1 parent15 0→2，step2无变化；delta5,2,2；clear5,1,1；**step2后剩余delta actor2 field15，在stage2三derived maps无reader，step0自target window曾有reader；不声称global stop**。
- **856 BASE2受控移除**：移actor0新offer→old actor2仍恢复0201并产生next parent15；new child15未被下一步消费；移actor2→保留0202无parent12 delta，actor0仍经child15 eligible同值写，old actors inactive；移actor1→无next material差但history clear有(1,2)差，不能说无贡献。修正输出保留这些区别。
- **857 BASE2归类**：新output map相对old maps新，但new map被restored map取代，child15未显示启用进一步生产；old actor2在固定offers下对恢复word0201因果；这是old→restored production，不是new→further development；初始link/word外部构造非native。

## 二、D857 CONS-1新产品实际消费与足迹条件

**构造**：归档fixed8 call1 pre_rel/history_before（legal）上设P0 field2=1、R0 field4=0（值均在归档观测中出现；构造非native）；纯relation_stage_model三步，无native/child birth/loop。

**阶段结果**：
- **step0**：COMMIT requested **40705≤GRANT**，Q legal，blocked空；new actor0 word0201写actor0 field10=0（changed2→0）；old actors1/2 maps原样保持且participants；changed仅field10。
- **step1**：delta **sole(0,10)**；cleared **{(0,10)}**；old actors1/2均仅由support key(0,10) eligible且participant；actor0 word随field10变0001（ALLOC empty）；changed材料无。**实际消费成立**：新product key(0,10)位于old actors目标窗口actor0 fields9-12的 Eff_current 内，产生next delta并使preserved old organization参与后清除该key。
- **step2**：delta空，无participant，无changed，停止；无cycle/loop。
- **受控移除new actor0 offer**：current unique output field10=0丢失；next delta(0,10)丢失；next old participant map keys actors1/2丢失、next eligible count差2；其他offers preserved。说明新产品的history/delta被preserved old组织消费且唯一依赖该new offer；old step1写9/12仍旧值，消费≠进一步changed产出。

**结构条件/阻碍**：
- 消费条件：preserved O需fresh map可用、new product key k∈Eff_current(O)（declared reads/actor E/aligned write-target window）、k出现在next delta（精确history不等式）、O满足fresh eligibility/composition/credit/Q并participant；其clear取Eff(O)∩delta包含k。
- BASE2对照：new child product k=(2,15)不在old actors1/2 Eff（窗口actor0 9-12）；step2后剩余delta(2,15)在stage2 derived maps无reader，故在报告状态/BASE2 preserved old map下不可消费；若未来改变word/control/P0/child使map变化则不属“same preserved map”，需另证。此为明确足迹阻碍，非全局不可能。

## 三、边界

- 脚本schema字段纠正为v39（前轮doc标签v38未同步script，本步实际修正）；旧提交内容不改。
- CONS-1为归档状态加观测control值的纯relation-stage构造；非native/内源/自然谱系；实际消费不等于进一步changed产出/能力增长；无新物理/loop/强制child/target；BASE2阻碍仅报告足迹范围。
- 接受AUD-853—858；零机器转移；未改冻结U1-R源码/GRANT/冻结基座/旧证据；未请求或消耗新预算；MAP保持v0.6 DRAFT不做例行修订；GAP-13/U10/共同Φ OPEN；9b/10未通过。
