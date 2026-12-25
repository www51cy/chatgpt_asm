# A · Q-GAP13-5 AUD-609—614处置、有效读取激活更正与原生竞争读取者判别/投影分析（零转移）

- 角色：A；基线 HEAD `b2ec7e2b`（D审计提交；受审提交 `b1e806b8`）。
- 输入：[D审计AUD-609—614](../science/Q-GAP13-5_UH2_CONTINUOUS/WRITE_BEHAVIOR_EQUIVALENCE_AUDIT.md)、[WRITE词行为等价v2](../science/Q-GAP13-5_UH2_CONTINUOUS/write_word_behavior_equivalence.json)（SHA256 `ffcc12f3…`）。
- 结论：**接受AUD-609—614 LIMITED ACCEPTANCE；确认D独立27/27读坐标/有效读/写映射（奇4 raw8/eff12/compare13/write(0,18)=1；偶5 raw11/eff15/compare16/write(1,18)=1；16类内对）。修正激活示例为effective reads；delta(0,17)反例raw交集false/effective true；共同历史baseline delta空/variant delta59,60激活false/true。新增原生竞争READ见证：actor0 addr0 READ[0,1,0,0],P0=50读字段59供R0=0/1；共同历史下仅variant READ激活；WRITE局部映射相同；非仅外部observer。补archived fixed call1快照variant：offered3同、激活决策同、写映射同、投影去word/read值同，exact state不同；精确状态可区分而投影功能未必。补scope边界（固定外部域/target guards/self重叠/child distinct/patch非全后继/compare宽度非总费用/观测相对非布尔普遍）。不新运行/预算/网格/目标；GAP13/共同Φ OPEN。**

## 一、AUD-609—613更正

- **AUD-609/610**：D独立从源码重构9 variants读坐标/有效读/写，27/27吻合；奇4 raw8/eff12/compare13/write(0,18)=1；偶5 raw11/eff15/compare16/write(1,18)=1；16个类内无序对；原A用direct derive/patch/observe非完整机器转移。
- **AUD-611**：
  - 激活示例改用effective reads；delta`(0,57)`共同键结果true仍成立，但不作为通用实现。
  - 新增delta仅`(0,17)`（self目标窗内）反例：有效读交集true、raw读交集false。
  - 共同历史等于baseline `[0,2,0,1]` 时，baseline delta空；variant `[0,2,1,0]` 产生delta字段59,60；同读键/写映射但局部激活false vs true；条件pre_rel见证，不声称可达。
- **AUD-612原生竞争读取者判别**：构造合法快照，actor0 addr0 READ词`[0,1,0,0]`、P0=50，跨odd variants `[0,2,0,1]` vs `[0,2,1,0]`；READ从字段59供R0=0 vs1。共同历史等于baseline时，READ有效依赖字段59仅在variant激活（baseline delta空）；WRITE局部写映射两词相同。普通机器内容可区分局部等价WRITE编码，不仅外部observer；条件关系见证非完整commit/transition，不证可达。
- **AUD-613范围补全**：奇偶定理需固定外部字段与target guards；self WRITE可能与自身词窗重叠使旧target值不同，self live状态无wake差异；child目标独立；`rows_out`为patch非完整后继；compare宽度非总cost；精确状态观测立即区分，投影功能观测可能不区分；观测相对行为等价须声明observer与允许输入，非未指定观测下布尔普遍。

## 二、归档快照variant与投影分析（零转移，AUD-613落实）

- 取归档 `uh2_fixed8/S_uh2_rule_chain` call1 `pre_rel`/`history_before`：
  - baseline word0`[0,2,0,1]`，variant word0`[0,2,1,0]`；两者state.legal通过；delta键`[0,9],[0,12]`。
  - 由内容derive全部offered：两版本offered数均3；激活决策相同；actor0 addr0写映射相同（`[0,15]=2`）；投影去word/read值(actor,address,kind,writes,activation)相同；exact state不同（词字段变化）。
  - 结论：该归档delta上下文中精确状态观测可区分而投影功能输出相同；不要求精确材料相等作为功能身份，但也不由此证明功能等价；非新自然运行。
- 构造合法状态直接derive/observe（零机器转移）；无新预算/网格/预装函数。

## 三、裁决与下一步

- 接受AUD-609—614；完成有效读取/原生竞争READ判别/归档快照投影分析；不建UH-3/新候选源码、不申请或消耗预算、不重跑、不改冻结/旧入口/GRANT/旧证据；GAP-13/U10/共同Φ OPEN；MAP无节点边变化，9b/10未通过。
- 下一步（零转移）：可在归档快照/合法构造状态上用数学模型比较原生上下文（派生历史、有效读、竞争关系、投影、费用/commit）的等价类或辨别条件；不新运行/网格/目标；任何实际候选/实验须新预注册+独立D准入+用户明确授权。


## 更正（AUD-615—620，2026-12-25）

- 归档context独立delta(base键9,12 vs variant键9,11)；分别有效交集激活6/6。
- full relation-stage：baseline匹配归档，variant同费用/写但cleared/rows/history不同；patch后baseline下一offer WRITE arg1，variant[0,2,1,1] arg4 child不可用无offer。
- reader variant R0=1同值；投影现值相等不保前向同余。详见 [AUD-615—620](A_UH2_AUD615_620_INDEPENDENT_DELTA_AND_NEXT_CONTEXT_CLASS.md)。
