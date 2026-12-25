# A · Q-GAP13-5 AUD-561—566处置、来源/输入因果边界更正与有界机制比较/E5证据继承（零转移）

- 角色：A；基线 HEAD `628629cb`（D审计提交；受审提交 `e369e9a5`）。
- 输入：[D审计AUD-561—566](../science/Q-GAP13-5_UH2_CONTINUOUS/NATIVE_DEPENDENCY_MECHANISMS_AUDIT.md)、[下游审计v5](../science/Q-GAP13-5_UH2_CONTINUOUS/downstream_product_consumption_audit.json)（SHA256 `1170fe01…`）、[机制比较v2](../science/Q-GAP13-5_UH2_CONTINUOUS/native_dependency_path_mechanisms.json)（SHA256 `7f35566e…`）。
- 结论：**接受AUD-561—566 LIMITED ACCEPTANCE；修正provenance仅相邻不足/ABA原生式分离恢复与读；补每归档计数与post-GATE扫描边界；宽输入104写非104变化、外部token规定≠结果函数规定、同调用accepted存在；继承并验证E5原始资产（18文件manifest通过，tick106 gate写0→1与恢复、TTL tick64270）；M1动态读取非硬编码；分离new edge/activation/selected value/productive contribution谓词；完成有界可执行机制比较。不自动新运行/扩大网格/持续变化；GAP13/共同Φ OPEN。**

## 一、AUD-561—564更正

- **AUD-561**：provenance不再仅`ci==created_call+1`；要求无中间改变写且中间调用无input/age/gate物理变化；相邻本身不足。ABA改为原生式抽象：创建值1→中间覆盖2→单独恢复写1→后来accepted read1；naive值/epoch/status匹配true、连续来源false；需不间断来源或显式功能等价；状态变化也可保持身份；不声称ABA原生可达。
- **AUD-562**：每归档计数与D一致：UB1 8 calls/15 active pre_rel slots/0 gate/0 age；fixed 4/10/0/0；continuous 4/12/0/0；wide 3/3/0/0；总19/40/0/0。明确这是post-GATE pre_rel扫描，不是一般pre-GATE trigger census；40非零trigger为A报告未独立ROM复算；实际gate账本另证。
- **AUD-563**：宽字符计数补accepted：ABSENT 0/0/0/0/0，A 24/3/104/5/3，Ming 22/2/104/5/2（input/offered/writes/relation_changes/accepted）；104写不是104变化；外部token规定不意味着结果函数规定，固定widened+内部状态形成实际关系；同调用accepted存在但无同事件后续消费；分离输入因果、内生组织与功能继承。
- **AUD-564**：
  - 继承并验证早期D04 v0.3 E5原始资产`artifacts/E5/raw/gate_ttl`：SHA256SUMS 18文件哈希/长度全部通过；`gate_writes.csv`首条tick106 uid0 addr76 0→1 changed1 state_sha256；README恢复证据post_ttl PC11/FAULT1→post_gate PC0/FAULT0→post_ISA PC1；TTL首移除tick64270 UID1。属D04 v0.3 G14-J T3独立谱系，不假定等同UH2。
  - 四归档无gate/age事件不是项目级不存在；AGE释放可改变可用槽与未来ALLOC依赖，缺席非结构不可能。
  - M1字段改由归档动态计算（非硬编码）；分离谓词：new edge、activation of existing edge、selected value、productive contribution；fixed链new_edge true/activation true/selected false/productive true；continuous new_edge false/activation true/selected true/productive true。

## 二、有界可执行机制比较（零转移，AUD-565落实）

脚本：`science/Q-GAP13-5_UH2_CONTINUOUS/native_dependency_path_mechanisms.py`；只读归档/源/E5原始资产，不step/prepare/derive。

- **M1普通关系写（内部）**：fixed/continuous实际归档；谓词与资源/清除记录（fixed compare45 comp0 charged40709 cleared9/12；continuous compare45 comp8 charged40717 cleared11）。
- **M2宽输入（外部资源）**：ABSENT/A/明 offered0/3/2、accepted0/3/2、input0/24/22、writes0/104/104、relation_changes0/5/5、charged27352/29529/29523；外部token规定≠结果函数规定；同调用accepted存在、无后续同事件消费。
- **M3内部GATE**：UH2/UB1归档0事件、40 post-GATE pre_rel检查trigger_false0；E5独立谱系tick106 gate写0→1与恢复证据已验证；源潜在写/恢复但UH2/UB1无新路径证据。
- **M4 AGE/TTL**：UH2/UB1归档0释放；E5独立谱系TTL tick64270 UID1；可改变槽/未来ALLOC依赖，缺席非不可能。
- 范围：有界可执行比较，不新运行/不扩大网格/不强制持续变化/不预装目标；现有两端点不足否定92格结构；无新机器准入。

## 三、裁决与下一步

- 接受AUD-561—566；完成来源/输入因果边界更正、E5证据继承验证与有界机制比较；不建UH-3/新候选源码、不申请或消耗预算、不重跑、不改冻结/旧入口/GRANT/旧证据；GAP-13/U10/共同Φ OPEN；MAP无节点边变化，9b/10未通过。
- 下一步（零转移）：若继续，可基于该有界比较给出formation/activation/preservation/resource/history条件的精确判别命题或有界障碍；不重复端点报告；任何实际候选/实验须新预注册+独立D准入+用户明确授权。


## 更正（AUD-567—572，2026-12-25）

- provenance实际中间改变写+含消费调用物理阶段；E5严格manifest/phase CSV核对；激活分离maintained/newly activated existing（fixed新边true/newly false；continuous新边false/newly true）；关系身份含kind/writes；productive OPEN非值变化；外部token≠结果函数。
- 有界可执行机制模型（共享状态/谓词/4反例/见证不合并谱系）见 [AUD-567—572](A_UH2_AUD567_572_BOUNDED_MECHANISM_MODEL.md)。
