# A · Q-GAP13-5 AUD-847—852 CI修正与BASE2内容反馈构造（零转移）

- 角色：A；基线 HEAD `a040a05b`（D审计；受审提交 `7b4fe5fc`）。
- 输入：[D CI-1审计](../science/Q-GAP13-5_UH2_CONTINUOUS/CI1_CONTROLLED_INTERVENTION_AUDIT.md)、[产品使能v38](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `148e8c750c11cd5dfde74c37c2609db0ca2f403b4a05ed0a3dc604a6db987e1e`）。
- 结论：**接受AUD-847—852；全面修正CI-1源语义：subset cleared改prepared participating、reject history按_latent_history、baseline participant按实际participant、preserved按identity集合比较、subset_next_participants真实记录、derived diff用字符串digest非char list、next metric完整对称差、eligibility/participation分离、newness按前一状态participant集合、域说明补COM3两state；36干预全COMMIT。修正后aggregate output14/cleared17/nextdelta23/next effective19/newmap next effective8/newmap next changed material2。COM3两正例保留但D850确认均在既有周期内、ZERO0外部patch、第二WRITE为既有locus重定向非内源新组织；unique contribution≠capability growth。按D851新建BASE2 beyond-cycle构造：固定8旧producer基+word0202(连续field12=2)+live actor2 child handle517；step0旧actors1/2 maps保持并participant、新actor0 word0202唯一写child(2,15)=2、old actor2写field12 2→1恢复actor0 word0201；step1旧maps与word0201全participant，actor0写own field15=2 changed；step2无changed饱和停止（无ZERO0/无周期/无child birth）。受控移除actor2失next field15与old participants；移除新actor0失当前child15但next无损。零转移；无原生/新预算/冻结修改；MAP不例行修订；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、AUD-848—851 CI-1修正

- **源语义修复（849）**：
  - `subset_outcome` cleared只取`prepared["participating"]`的eff∩delta（非全部eligible_sub）；reject分支仍按`_latent_history`更新而非返回旧H；36个subset全COMMIT且记录blocked keys。
  - baseline participant count改实际prepared participant（非eligible count）；preserved other按baseline participant map集合减removed map是否等于subset participant map集合（identity比较）。
  - `subset_next_participants`不再恒空，实际记录（4行合法丢失全部next participant；其余28行有baseline next participant中均正确）。
  - next derived diff使用map digest字符串集合（不再把hex转char list）；next metric记录lost/gained changed material、lost/gained participants、lost/gained derived identities、eligible_count signed diff、participating_count signed diff、lost/gained next delta，区分eligibility vs participation。
  - newness比较前一状态actual participant maps（step0 none，step1来自step0 participants，COM3 step2来自step1 participants，BASE1/BASE2来自source base maps），并标注非一般formation。
  - domain明确含8归档事件step0/step1(16)+BASE1+COM3 step1/2+BASE2=20 states，15 with offers，36 interventions全COMMIT; 更新aggregate。
- **D850 COM3焦点确认**：ZERO0外部patch改变P0 6→0使next WRITE target15→9；移除ZERO0保留P0=6、next target15已2、无delta9；移除next WRITE at P0=0 leave9=0无delta9/无old restore。二者仍是现有周期内唯一贡献，非周期外新能力；unique contribution不等同capability growth；COM3 seed非内源新组织证据。
- **D851 BASE1**：修正完整next metric后addr0/addr12仍无next diff，addr36 next metric有差（gained next changed material field15及delta变化；非无future proof）；BASE1 old productive map仍未精确保留、addr0/12 scalar冗余；不将unique效果称能力增长。

## 二、AUD-851 BASE2内容反馈构造（beyond cycle）

**构造**：以归档fixed8 call0 pre_rel/history为基，actor0 material word fields9..12=`[0,2,0,2]`（fields9,10,11=(0,2,0)来自fixed8；field12=2来自continuous changed value）；设置actor0 CHILD=517=handle(actor2,E1)，利用既有live actor2(E1,S2)作为child目标，无child birth/ALLOC/SEAL。state.legal=true。

**实际三阶段（纯relation-stage）**：
- **step0**：COMMIT，requested **40712≤GRANT**，Q合法，blocked空；participants [(0,0),(1,48),(2,48)]。
  - old actors1/2原始functional maps保持并participant；
  - new actor0 word0202写 **child actor2 field15=2**（changed0→2），target不在旧base maps；
  - old actor2写actor0 field12=2→1（changed），使actor0 word从0202变回0201；
  - actor1 field9=0同值。
- **step1**：COMMIT，requested40709，Q合法，blocked空；participants全部old1/2+new actor0(0,0)。
  - old actors1/2 maps继续保持并participant；
  - actor0 word0201写own field15=2（changed0→2）；delta含(0,12),(2,15)，cleared(0,12)。
- **step2**：COMMIT40709，Q合法；仅actor0 participant，无changed材料；old actors不再participant；饱和停止。无ZERO0、无周期/loop、无child birth、无新物理。

**受控offer移除（修正后）**：
- 移除step0 new actor0 word0202：失current child(2,15)=2唯一输出与next delta(child15)，但next effective无差（old actor2仍恢复word0201）→map/output历史差异不等于进一步能力。
- 移除step0 old actor2：失current field12 2→1、next delta(0,12)，并失step1 next participants[(1,48),(2,48)]与next changed material[(0,15),2] →旧actor2内容写入唯一参与恢复actor0 word0201并促成下一步进一步changed生产。
- 移除old actor1：无current/next唯一差；其他offers preserved identity true。

**区分**：map novelty（actor0 word0202 targetchild15）、output novelty（current child15/next own15）、history贡献（cleared与next delta）、preserved function（old maps step0/1 participant）、further capability（step1 changed output）分别记录，不互相等同。

## 三、边界

- BASE2为从归档基坐标构造的纯relation-stage researcher recombination，非native/内源/自然谱系；使用existing live actor2作为child目标，无child birth/新物理/loop；step2停止。
- COM3正例仍在已知周期内且外部seed patch；不将unique contribution等同capability growth；CI度量是有限域受控代数结果，非全域不可能/因果必然。
- 接受AUD-847—852；零机器转移；未改冻结U1-R源码/GRANT/冻结基座/旧证据；未请求或消耗新预算；MAP保持v0.6 DRAFT不做例行修订；GAP-13/U10/共同Φ OPEN；9b/10未通过。
