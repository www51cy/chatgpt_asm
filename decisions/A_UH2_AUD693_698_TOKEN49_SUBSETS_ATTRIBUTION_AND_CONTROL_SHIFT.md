# A · Q-GAP13-5 AUD-693—698 token49子集干预、归因分离与控制介导读者移位（零转移）

- 角色：A；基线 HEAD `59da6f5a`（D审计；受审提交 `92826f79`）。
- 输入：[D token49竞争审计](../science/Q-GAP13-5_UH2_CONTINUOUS/TOKEN49_COMPETITION_AUDIT.md)、[产品使能v12](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `44f870fa…`）。
- 结论：**接受AUD-693—698 LIMITED ACCEPTANCE；完成token49三组关系子集条件干预、accepted协议/实际participants/union值提供者分离、历史delta与当前值供给分离、控制P0介导的条件读者移位及配对材料/历史效应。零机器转移；无新原生调用/预算/网格/候选/冻结修改；不预装递推；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、AUD-693—695确认与子集干预

- D独立重算conflict grouping/union与A一致：三blocked register keys `(0,4),(1,4),(2,4)`；participants `(0,8),(0,48),(1,48),(2,48)`；表`[2,0,2,2]`index2=2；union `(0,2)=4,(0,11)=2,(0,12)=2`；仅P0改变，材料同值。
- **条件关系子集干预**（纯关系阶段，非合法原生状态改动或费用复放）：
  - 仅移除新LOAD `(0,0)`：blocked keys、participants、union与基线相同；
  - 移除对立LOAD `(0,36)`：R0=2，两提供者`(0,0),(0,24)`参与，union加入`[0,4]=2`；
  - 同时移除两个值2提供者`(0,0),(0,24)`：R0=1，union加入`[0,4]=1`。
- 因此新LOAD既非基线union必要条件，也非对立存在时R0改变充分条件。

## 二、AUD-696—697归因与配对效应修正

- **accepted协议 vs 实际participants**：移除`accepted_identities=eligible`混淆；分离记录`eligible_protocol_identities`（13）、`actual_participating_identities`（4）、`blocked_eligible_identities`（9）、`union_value_providers`（匹配union值的提供者）。匹配union pair不一般等于因果贡献。
- **历史delta与当前值供给分离**：实际history support `{10,12}`，pre-input归一化history support `{10}`（无delta12）仍eligible13、同union；zero-delta history eligible0、成本47063。历史product12 delta非LOAD激活必要；输入保持当前value12=2，当前值12供给与历史delta区分。
- **不得声称新LOAD生产性继承**：同值提供者addr24同样读product12；新LOAD被R0冲突blocked且不贡献union，故拒绝productive inheritance from new LOAD。
- **配对材料/历史效应**：输入材料word`[2,1,2,2]→[2,0,2,2]`；实际与pre-input history均eligible13同union，zero-delta 0；commit仅control P0 `3→4`，材料committed changed为空（11/12同值）。
- **控制介导读者移位（条件）**：下一状态P0=4、同LOAD word`[2,0,2,2]`，条件derive显示LOAD读列表新增field13（before读12不读13；after读12与13）；按P0寻址为源field12→13条件移位，但不是观测未来执行，未扩展tape作为实际历史。
- **未来读者状态**：cursor_out3=tape长度，`future_reader_status=UNAVAILABLE/UNOBSERVED`，不是否定功能证明。
- **边界**：不改变冻结竞争/不扩展tape/不拼接历史；子集干预与条件读者移位均为数学关系阶段派生，非原生运行或费用复放。

## 三、裁决与边界

- 接受AUD-693—698；全部零机器转移/只读归档/纯关系阶段与继承闭包；未新建候选或UH-3、未改冻结/旧入口/GRANT/旧证据、未申请或消耗预算、未运行原生调用/自动网格；MAP无节点或边变化；GAP-13/U10/共同Φ OPEN；9b/10未通过。
- 下一步（零转移）：可继续以控制介导reader shift与配对材料/历史效应约束普通内容组合律，或对其他前缀破坏tokens做同等归因分离；保持条件/观测区分、不扩展tape为实际历史、不重复词普查；任何新候选/实验须新预注册+独立D准入+用户明确授权。


## 后续更正（AUD-699—704，2026-12-25）

- union_value_pair_matches非因果归因；历史delta12谓词改精确LOAD decision；read-set flag标注非一般源语义。条件后继union含redirected WRITE field13=1与P0=5；declared-read支持匹配D701但native effective target-window给addr48额外delta15；故D702 history-only归一化在native law下移除0,8但保留48（仍participating union13=1），D702 addr48移除仅declared-read视图；P0值恢复改变targeting，history=4仅改变激活；假设ABSENT边界仅费用、不扩tape/原生授权。详见 [AUD-699—704](A_UH2_AUD699_704_CONDITIONAL_SUCCESSOR_UNION_AND_P0_INTERVENTIONS.md)。
