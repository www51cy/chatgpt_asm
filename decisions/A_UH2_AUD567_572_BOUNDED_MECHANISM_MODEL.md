# A · Q-GAP13-5 AUD-567—572处置、来源/E5/谓词更正与有界可执行机制模型（零转移）

- 角色：A；基线 HEAD `d3c1dfd0`（D审计提交；受审提交 `f6600c84`）。
- 输入：[D审计AUD-567—572](../science/Q-GAP13-5_UH2_CONTINUOUS/INHERITED_MECHANISM_COMPARISON_AUDIT.md)、[下游审计v6](../science/Q-GAP13-5_UH2_CONTINUOUS/downstream_product_consumption_audit.json)（SHA256 `b10d4565…`）、[机制比较v3](../science/Q-GAP13-5_UH2_CONTINUOUS/native_dependency_path_mechanisms.json)（SHA256 `748f41cd…`）、[有界机制模型](../science/Q-GAP13-5_UH2_CONTINUOUS/bounded_mechanism_model.json)（SHA256 `cd649e96…`）。
- 结论：**接受AUD-567—572 LIMITED ACCEPTANCE；修正provenance实际中间改变写+含消费调用物理阶段；E5 manifest严格解析/18 CSV集合/phase CSV核对；激活谓词分离maintained vs newly activated existing（fixed新边true/maintained true/newly false；continuous新边false/maintained true/newly true），关系身份含actor/address/kind/writes，productive contribution OPEN非值变化；外部token规定≠结果函数规定。按AUD571完成有界可执行数学机制模型：共享状态/依赖关系/formation/activation/availability/preservation/productive/resource-history谓词，4个判别反例，映射既有见证不合并谱系。不自动新运行/扩大网格/预装目标；GAP13/共同Φ OPEN。**

## 一、AUD-567—570更正

- **AUD-567**：provenance改为实际检查中间调用对键的改变写（`intervening_changed_writes_to_key`）及中间+消费调用物理阶段（input/age/gate）为空；相邻本身不足；fixed观测对仍true。外部token/function混用措辞已改：外部token规定不意味着结果函数规定；固定widened+内部状态形成实际关系。
- **AUD-568**：E5 manifest解析严格拒绝畸形/缺失/重复条目，断言18 CSV集合与全部哈希/长度通过；phase CSV核对：UID0 post_ttl PC11/FAULT1→post_gate PC0/FAULT0→post_ISA PC1；m76 post_ttl0→post_gate1；ttl_post_ttl_memory仅UID3/4；ttl_removed tick64270 UID1。仍D04 v0.3 G14-J T3独立谱系，不假定等同UH2。
- **AUD-569**：
  - 关系身份用(actor,address,kind,writes)，非仅actor/address；激活状态分离maintained active existing与newly activated existing：
    - fixed：new edge true（(0,0)新）；maintained existing true（(1,48),(2,48)两拍均active）；newly activated existing false。
    - continuous：new edge false；maintained existing true（(2,48)两拍active）；newly activated existing true（(0,48),(1,48) inactive→active）。
  - productive contribution不再等同任何committed值变化；值变化谓词与productive contribution分离，后者OPEN需因果功能判据/后续消费。
  - bounded comparison块改为由归档计算值动态生成，非硬编码。
- **AUD-570**：E5 gate写/恢复与TTL释放为观测事实，不证后续功能复用或释放导致新分配；四机制证据等级/谱系不同；无共同Φ。

## 二、有界可执行数学机制模型（零转移，AUD-571落实）

脚本：`science/Q-GAP13-5_UH2_CONTINUOUS/bounded_mechanism_model.py`；纯Python数学模型，不导入u1r/不step。

- **共享状态**：有限位置/4-trit词窗、delta键、history、base、credit、relations；依赖关系=原生读∪材料写上下文窗；激活=有写且有效读∩delta非空；资源/历史转移含费用与清除键。
- **谓词**：available（词解码支持）、formed（新关系身份出现）、activated（有效读∩delta）、newly_activated_existing、maintained_active_existing、material_preserved、functional_available（合适delta返回可激活）、productive_contribution（下一关系读改变键且激活/提交依赖；无下一关系则OPEN）。
- **判别反例（实际执行通过）**：
  1. availability vs activation：fixed端点词`[0,2,0,1]` WRITE arg1清除delta后available true、activated false、若delta返回functional_available true。
  2. material vs functional retention：端点产品值保留material_preserved true，但清除delta后当前激活false、delta返回可再激活。
  3. new edge vs newly activated existing：fixed new_edge true/newly_existing false；continuous new_edge false/newly_existing true。
  4. value change vs productive contribution：无下一关系时productive OPEN；有下一关系读改变键且激活时YES。
- **既有见证映射（不合并谱系）**：UH2 fixed/continuous/widechar构造种子；D04 v0.3 E5 gate/TTL独立谱系；productive contribution在无后续消费处保持OPEN。
- 边界：纯数学有界模型，非u1r运行时/原生转移/新机能力；不自动新运行、不扩大网格、不预装目标、不强制持续变化；GAP13/U10/共同Φ OPEN；9b/10未通过。

## 三、裁决与下一步

- 接受AUD-567—572；完成来源/E5/谓词更正与有界可执行机制模型；不建UH-3/新候选源码、不申请或消耗预算、不重跑、不改冻结/旧入口/GRANT/旧证据；MAP无节点边变化。
- 下一步（零转移）：可基于该模型给出formation/activation/preservation/resource-history条件的精确判别命题或有界障碍，不重复档案摘要；任何实际候选/实验须新预注册+独立D准入+用户明确授权。


## 更正（AUD-573—578，2026-12-25）

- 拒绝对旧productive_contribution假YES（change_key(0,12)不在delta，激活经ctx(0,15)）；改OPEN/NOT_ESTABLISHED，不证无供值贡献；新谓词需指定配对干预与观测差异。
- provenance需完整phase ledger/身份连续；signature非完整功能身份；旧模型仅谓词骨架。
- 实现有界有限状态闭包：delta由base/history、关系由内容derive、纯physics INPUT/AGE/GATE、resources费用、迭代拒绝闭包、合法commit/history后继；归档fixed/continuous/widechar11候选调用测试全一致；fixed端点配对干预去除delta(0,15)使合格1→0/提交清除消失而词可用性保持。详见 [AUD-573—578](A_UH2_AUD573_578_BOUNDED_FINITE_CLOSURE.md)。
