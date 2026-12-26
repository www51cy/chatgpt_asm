# A · Q-GAP13-5 AUD-997—1002 宽字符扩展设计归因/拒绝账本/消费链纠偏

- 角色：A；受审基线 `0ee99d0f`；D独立方法审计 `7c89b19f`（LIMITED ACCEPTANCE/CORRECTION REQUIRED/NO NATIVE ADMISSION）。
- 输入：[D审计](../science/Q-GAP13-5_UH2_CONTINUOUS/JCC1B_NEXT_WIDECHAR_DESIGN_INDEPENDENT_AUDIT.md)、[纠偏程序](../science/Q-GAP13-5_UH2_CONTINUOUS/jcc1b_next_widechar_design_analysis.py)（SHA256 `c7afa5c5c9459d482bbc0f6abde55cdde950184211d28612b45e1b33573cb8ef`）、[纠偏结果](../science/Q-GAP13-5_UH2_CONTINUOUS/jcc1b_next_widechar_design_result.json)（SHA256 `5e5011c5243305be34d11ce060b1efa071370a1389661ad880fb9f83462c7cf0`）。
- 结论：**接受AUD-997—1002全部科学纠正：此前“无blocked”“old2/new6”“2真实读者消费边”等结论撤回。改为post-INPUT/AGE/GATE G→Y归因：old exact 4条(s0 actor1; s2 actor1+actor2; s3 actor1)、new relation 4条(s1 actor1/2 addr36; s7 actor1 addr20/36，s7单切冗余)；blocked keys 19条阶段记录/[0,0,5,2,2,3,4,3]，拒绝关系69次/[0,0,17,11,11,11,12,7]；同前像局部old cut仅s0/2/3材料差异、s4仅history-ey差异、s1/5/6/7无差异；严格产品下游消费链0条（邻接4/4严格0；all-pair 5候选持续值身份0、必要完整链0）。不批准原生确认实验；下一步先定义“机器产生→跨输入保持→真实读者必要→新生产贡献”可反证条件与输入/历史分账、同前像负控。原JCC1b实际原生10拍仍有效，未重跑、未消耗新预算；无原生转移；冻结物理不改；GAP13/U10/Φ OPEN，9b/10未通过。**

## 一、实际原生证据与零转移复算

- D确认：此前真实原生10拍PASS/45原始文件/44manifest/18锁定项一致；单次claim已CONSUMED_NO_RETRY；实际终点tick/cursor=10 credit12527；本审计不重跑、不产生新原生步骤。
- 本轮修正程序保持纯冻结物理helper（input_one/age_one/gate_one/derive/composition/latent）零原生transition入口（forbidden calls=0），输出两次字节确定。扩展起点identity与原设计不变：digest `fc1bee48...`、checkpoint SHA `7df37f...`；纯预测终点 digest `a89ded89520519b3cb2c845cf9e3bc9b06156c8734d3aeb13471db819928c0a3`。该预测不是原生返回。

## 二、三项实质问题纠正

### 2.1 生产归因：必须比较INPUT/AGE/GATE后G与关系提交后Y（AUD-1000）
- 撤回以pre-INPUT X作为单关系材料实现基准的做法，因为会把外部输入变化误计为内部关系生产或漏计关系实际实现；结果保留`material_changes_vs_post_physical_G`与旧X对比字段明确标注`NOT_ATTRIBUTION`。
- **旧exact实际实现4条**（非之前2条）：s0 actor1 addr48 (0,9)2→0；s2 actor1 addr48 (0,9)2→0 与 actor2 addr48 (0,12)0→1；s3 actor1 addr48 (0,9)1→0。旧机制在宽字符输入后阶段2/3有局部真实产出，属有限阳性，仍不证明长期保持。
- **新关系实际实现4条**（非之前6条）：s1 actor1 addr36 (1,9)1→0、s1 actor2 addr36 (2,12)0→1；s7 actor1 addr20 与 addr36 均写(1,9)1→0。s7两关系冗余：单切任一不丢失该材料结果，共切才失；s1单切各自丢失相应局部输出。此前误计的s1 actor0、s7 actor2均为同值；s1 actor1初值也不是2。
- 四新关系程序字均在INPUT相位已发生变化；只能认定该外部输入探针下出现不同生产身份，不能称机器历史产生/稳定新组织/继承旧机制；外部输入供应与内部历史生产必须分账。

### 2.2 COMMIT≠全部关系通过（AUD-999）
- baseline各阶段blocked keys count=[0,0,5,2,2,3,4,3]，总19键-阶段记录；rejected relations count=[0,0,17,11,11,11,12,7]，总69关系拒绝；原因含非材料/非三态冲突。
- 撤回“无blocked记录”文字；COMMIT只表示保留合法提交，必须同时保留拒绝账本与`blocked_key_count`/`rejected_relation_count`；阶段4–6关系层材料无变。

### 2.3 旧机制局部因果 vs 严格下游消费链（AUD-1001）
- **同前像/同G/H、仅切旧exact身份逐阶段反事实**：材料结果差异仅s0,s2,s3；s4仅H差异（rows等、material无变）；s1,s5,s6,s7无rows/H差异。此前连续8阶段切旧的8/8状态差异混入前史，不能作该拍因果证据；保留为前史影响。
- **严格产品消费链0条**：
  - s0→1旧产(0,9)=0，stage1 actor0addr36与actor1addr12实际GET=2，无自身材料实现变化；
  - s2→3 actor1addr48读(0,9)=1（前产0）值身份断；actor2addr48读(0,12)=1值保留但自身同值写无新材料变值；
  - 邻接严格链候选0（D记4邻接读者0/4；本程序全坐标邻接边5条，含s3→4值相等但读者无自身材料变值，严格候选均0、单切必要0）；
  - 全窗所有先产后读且读者自身材料变化候选5条，持续值身份跨阶段/跨相保持0/5，必要完整链0/5。
- “同坐标被再读”不是“机器消费自身历史产品”；H差异/状态互异不是因果消费或积累；严格谓词阴性只否定本窗该材料值传递，不否定间接/H因果或未来可能。

## 三、科学位置与下一步（AUD-1002）

- 本轮科学增量仅为：可计算且能定位失败环节的宽字符扩展反事实预测、旧功能输入后三个阶段的局部因果贡献、外部输入关联的新map局部生产/冗余，以及严格下游消费链阴性；不增加已实证原生能力，不进入S9b/Stage9或Stage10。
- **不立即预注册原计划8拍原生扩展确认实验**；预算已耗尽、本窗链不足，避免重复验证已知不足。
- 下一步研究关口：从实际终点及完整相位提出“机器产生材料/可执行关系→跨输入与跨周期保持→真实读者实际GET同值且必要性→新加工材料贡献”的可反证条件；明确区分输入供应与内部历史产生，用同前像负控检验消费是否真正贡献于新结果；未达到前不申请新原生预算/不增格/不长拍/不预装功能。
- 冻结物理未改；无新原生运行/claim/授权/预算；旧JCC1b运行及证据有效；MAP保持v0.6 DRAFT；GAP13/U10/Φ OPEN，9b/10未通过。
