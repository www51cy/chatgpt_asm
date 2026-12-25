# A · Q-GAP13-5 AUD-687—692八token输入ROM、四前缀破坏与token49完整反事实见证（零转移）

- 角色：A；基线 HEAD `3847e93e`（D审计；受审提交 `56c8b743`）。
- 输入：[D widechar前缀破坏审计](../science/Q-GAP13-5_UH2_CONTINUOUS/WIDECHAR_PREFIX_BREAK_AUDIT.md)、[产品使能v11](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `bb26326d…`）。
- 结论：**接受AUD-687—692 LIMITED ACCEPTANCE；按AUD-687计数subset异常；按AUD-688复核8 token×3 actor输入ROM与四前缀破坏；按AUD-690分离材料/控制写、接受身份/选中供给/因果输出；按AUD-691完成token49完整反事实见证（eligible/accepted/credit/union/配对history/冲突/未来组织）。零机器转移；无新原生调用/预算/网格/候选/冻结修改；不预装递推；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、AUD-687—690修正

- **subset异常计数（687）**：九后缀72子集组合中`ValueError`不再静默当空union；单独计`subset_composition_exceptions=0`，并纳入结论条件。
- **8 token×3 actor输入ROM（688）**：纯`physics.widened`在continuous端点实际rows评估8 tokens{0,49,65,66,97,20013,26126,128512}×3 actors=24次；actor0词与各actor changed trits与D完全一致；四前缀破坏tokens`[0,49,66,20013]`；token65/26126不破坏prefix但改变suffix/其他内容。输入ROM长度1283，24次共30792操作；D含重复token49共27次34641操作与3次SHA48 11667操作边界记录。
- **token49 SHA48（689）**：在token49输入后rows上评估SHA48三actor得`[9,9,2],[22,62,0],[22,62,0]`匹配D，无gate；actor0 addr0 word`[2,0,2,2]` LOAD arg8，读P0=3、field12=2、R0 old1，写R0=2；实际端点history word`[2,1,2,0]`，delta10和12激活LOAD；三actor supported windows 10/9/9，实际derive关系7/9/9（不必然enabled）。
- **材料/控制与归因（690）**：
  - changed writes分离material（fields9..100）与control/register（fields0..8）；token65=2 material+1 control，token26126=4 material。
  - `prefix_after_input_age_gate_pre_rel`明确为input/age/gate后的pre_rel，不是input-only阶段。
  - new offered loci包含empty-write ALLOC/SEAL；记录new relation accepted/empty/nonempty与commit归因note；commit存在不证明新形成关系committed；accepted identity、selected supply与因果输出分别记录。

## 二、token49完整反事实见证（AUD-691）

- **输入与history**：token49反事实应用于实际continuous端点rows，保留实际端点history（不拼接widechar历史）；实际history delta含10和12；配对归一化：
  - actual endpoint history：delta含10/12，eligible13，COMMIT，requested/charged47071≤GRANT，credit_out6177，union committed writes`[0,2]=4`（control P0）、`[0,11]=2`、`[0,12]=2`（material同值）。
  - history equal post-phase rows（zero delta）：delta空，eligible0，COMMIT无writes（requested47063）。
  - history equal pre-input endpoint rows：delta含10不含12，eligible13，同一union。
  - paired LOAD support keys：actual history`{10,12}`；zero-delta空；pre-input history`{10}`。
- **新LOAD贡献/冲突**：LOAD relation eligible（accepted identity actor0 addr0 LOAD `[2,0,2,2]` 写R0 field4=2）；但与其他offers在R0 field4冲突（非材料冲突），blocked keys`[0,4],[1,4],[2,4]`；LOAD不参与composition、不贡献union；union来自actor0 addr8 NEXT0（写P0 field2=4）与actor0/1/2 addr48 WRITE（写field12=1/2、field11=2，冲突target12经表`[2,0,2,2]`index2=2解析为2）。
- **未来组织**：结果material word仍`[2,0,2,2]` LOAD，prefix`[2,0]`由token49输入破坏；commit改变control P0 3→4、R0不变；cursor_out3=tape长度，归档tape内无下一步，未来读者未观测；无原生调用、无Unicode穷举、无自然谱系拼接。

## 三、边界与裁决

- 接受AUD-687—692；全部零机器转移/只读归档/纯输入ROM与继承闭包；未新建候选或UH-3、未改冻结/旧入口/GRANT/旧证据、未申请或消耗预算、未运行原生调用/自动网格；MAP无节点或边变化；GAP-13/U10/共同Φ OPEN；9b/10未通过。
- 下一步（零转移）：可在token49见证上继续区分prefix破坏与productive贡献、检验其他前缀破坏tokens（0/66/20013）及配对history/冲突路径，或构造候选普通内容组合律约束；保持显式provenance与固定条件，不重复端点/词普查、不预装递推、不拼接外部历史；任何新候选/实验须新预注册+独立D准入+用户明确授权。


## 后续更正（AUD-693—698，2026-12-25）

- token49三组关系子集干预匹配D（移除(0,0)同union；移除(0,36)得R0=2两提供者；移除(0,0),(0,24)得R0=1）；accepted协议13 vs participants4/blocked9/union值提供者分离；历史delta12非必要（pre-input support{10}仍eligible13）；当前value12供给与历史delta分离；同值提供者addr24读product12，拒绝新LOAD生产性继承；P0 3→4条件下一LOAD新增field13读（条件移位非观测执行）；EOF未来读者标UNAVAILABLE/UNOBSERVED非否定功能证明。详见 [AUD-693—698](A_UH2_AUD693_698_TOKEN49_SUBSETS_ATTRIBUTION_AND_CONTROL_SHIFT.md)。
