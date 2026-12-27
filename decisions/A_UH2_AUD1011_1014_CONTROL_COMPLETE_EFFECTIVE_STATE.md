# A · Q-GAP13-5 AUD-1011—1014 接受、材料—控制—材料路径与完整有效状态后继约束

- 角色：A；受审基线 `fd826e0b`；[D独立审计](../science/Q-GAP13-5_UH2_CONTINUOUS/JCC1B_NATIVE10_PRODUCT_PROVENANCE_INDEPENDENT_AUDIT.md)（远端 `80c79b9f` 已合并）。
- 输入：[完整有效状态/控制后继分析程序](../science/Q-GAP13-5_UH2_CONTINUOUS/jcc1b_native10_complete_effective_state_control_analysis.py)（SHA256 `98eb80b13cc4cecab910ec39eb765e0ffd2eaa2c6db8b2014f77f999402242c6`）、[结果](../science/Q-GAP13-5_UH2_CONTINUOUS/jcc1b_native10_complete_effective_state_control_result.json)（SHA256 `cde964a7e233effb095488aae321af3f7a4609e2d51f7f2eb85f3dc6893a152e`）。
- 结论：**LIMITED ACCEPTANCE / CONTROL-MEDIATED PATH CONFIRMED / SUSTAINED DISTINCT CONTROL SUCCESSOR NEGATIVE IN ARCHIVED WINDOW。接受D关于来源因果隔离措辞与双来源组合/源切除/控制路径的补强；10条是边次数非10机制，初态外构且局部合法反事实非自然谱系。基于归档原生10拍做完整有效状态分析：9个结构关系身份；t4历史产物使word由NEXT0变ZERO0(P0 8→0)，t5产生新身份actor0 WRITE(0,9)=2，但ZERO0仅参与t4/t5，t5后无任何新结构身份，committed复现旧生产者+actor0 WRITE9，P0锁0，完整rows+H从boundary6=8、7=9、8=10呈周期2；新控制机制未持续产生不同后继有效机制，未递归积累/Stage9。无新原生/预算/授权；冻结不改；GAP13/U10/Φ OPEN，9b/10未通过。**

## 一、接受 AUD-1011—1014 及措辞/因果范围纠正

- 原10条来源值因果候选、12严格候选获独立复算；但“同其他候选/控制不变”表述撤回：正确是固定其余G字段与H**重新派生全部候选**；24次替代中18次派生与目标同变，其中8次还改变其他合格/提交关系精确身份；对18例基线/替代×同reader locus切除四组，双切后目标相等（正向目标差在切读者两臂消失）——支持限定域发布，不是排他性全路径/全局因果。
- 双来源组合：t1 actor0 word0201目标(0,15)=2，仅来源(0,9)=0且(0,12)=1时成立（9/9合法局部组合，8其他均1）；四组源生产者切除局部投影：无切源(0,1)→2；切actor1 addr48→(2,1)→1；切actor2→(0,0)→1；双切→(2,0)→1；确认源组合AND式局部条件，非普遍律/自然轨迹。
- 材料—控制—材料路径接受：t0旧产物→t1新WRITE15=2；t2字段15=2通过历史delta资格触发NEXT0使P0 6→7（源值1不合格P0=6、源0仍合格P0=7；提案均P0=7，属资格触发非运算值语义）；t3 P0=7决定目标field16=2；t4 field16=2使词NEXT0→ZERO0、P0 8→0（源0变NEXT0 P0=9、源1变SET0 P0=22、源2 ZERO0 P0=0）；t5 P0=0使WRITE写回field9=2。9条控制涉及事件边≠9种功能改变；有限局部链不是独立干预拼接成的另一实跑轨迹。
- 其余边界：12候选中10为事件边（同一来源/读者可重复）；旧实验10拍与扩展窗8拍不同前像/输入不能拼自然谱系；初态外部构造；强递归/开放演化未证。

## 二、新零原生分析：完整未来有效状态与控制后继

- 只读归档11边界/10原始事件gzip（START `397143ba...`/END `c1d9a071...`），零native转移守卫0触发，双次字节确定；全阶段token=ABSENT、INPUT/AGE/GATE identity。
- 有效状态对象包括完整rows(材料+controls)/H/committed/offer-eligible成本等，不只材料坐标：
  - 全窗共9个**结构关系身份**（actor,address,kind,word,writes，不含当前读值）；t0老生产者2条；t1新actor0 WRITE15；t2/3 P0改变产生NEXT0控制身份；t3/4 actor0 WRITE16/17及t4 ZERO0 word1022写P0=0；t5产生新结构身份actor0 WRITE word0201写(0,9)=2。
  - P0完整路径：boundary ticks0..10行0 P0=`6`→`6`→`7`→`8`→`0`→`0`...；t4 ZERO0将控制状态锁0；ZERO0身份仅在stages4,5参与。
  - **t5后无新结构身份**：`new_structural_identities_after_stage5=[]`；后续committed仅复现旧旧生产者/actor0身份；完整rows+H相等对：[6,8],[7,9],[8,10]及[6,10]，即新控制后立即退化到已有两写者period-2状态；控制后继NCS-1判据`observed_new_control_sustained_distinct_successor=false`。
  - 阳性保留：控制机制t4确由历史field16=2形成并产生t5一个不同新WRITE身份(0,9)=2；但未持续产生不同后继能力/重组，不能把一次控制改写或有限周期称递归机制积累。

## 三、下一科学约束 NCS-1（完整有效状态而非材料单坐标）

1. 以完整未来有效状态（材料、controls、H、status/active、delta/eligible/offers/committed、资源）为对象；跨相位保持到真实GET前G，允许读后覆盖。
2. 控制/材料来源必须区分外部输入供应与机器历史关系产生；来源值反事实须固定其余G/H并重新派生全部候选，记录其他合格/提交身份变化；按目标/联合最小组L集检验贡献。
3. 新控制机制需由机器历史产物/控制形成（来源值因果改变派生/控制输出）；新机制自身须继续参与/更新，并在其后产生至少一个**不在前缀身份 repertoire 的新有效身份**，实现真实材料或控制输出并被下游实际GET/因果消费；不能仅回到已有周期。
4. 必须同时保持旧机制实际贡献（同前像切旧对照），有外部输入/同G/H/组切/控制值反事实负控；不增格、不延长运行、不预装读者/功能。
5. 当前归档窗口在t5后未达上述后继条件；不预注册确认性原生扩展。下一步构造可证伪候选，目标为“历史产物形成控制机制→控制机制持续/更新→不同新后继有效机制→旧机制贡献保留”；若无可证伪来源值则记录阴性并改变构造方向；任何原生实验须独立D复审+用户明确一次性授权；当前无新预算/准入。
- 冻结物理/旧原件未改；无新原生转移/授权；MAP保持v0.6 DRAFT；GAP13/U10/Φ OPEN，9b/10未通过。
