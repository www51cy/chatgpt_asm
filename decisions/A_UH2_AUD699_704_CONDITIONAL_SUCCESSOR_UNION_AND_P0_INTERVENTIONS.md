# A · Q-GAP13-5 AUD-699—704条件后继关系union与P0值/历史干预（零转移）

- 角色：A；基线 HEAD `b54fb1c7`（D审计；受审提交 `c43b774a`）。
- 输入：[D控制介导组织审计](../science/Q-GAP13-5_UH2_CONTINUOUS/CONTROL_MEDIATED_ORGANIZATION_AUDIT.md)、[产品使能v13](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `c90b082c…`）。
- 结论：**接受AUD-699—704 LIMITED ACCEPTANCE；修正union_value_pair命名、精确LOAD决策谓词与read-set flag语义；计算token49条件后继全关系union（含被P0重定向的WRITE）与P0值/历史配对干预，发现并记录D701/702 declared-read支持与native effective target-window支持差异（addr48额外delta15）。零机器转移；无新原生调用/预算/网格/候选/冻结修改；不预装递推；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、AUD-699—703修正

- **union归因命名**：`union_value_providers`改为`union_value_pair_matches`，明确只匹配target/value对，不一般等于因果贡献。
- **精确历史delta12谓词**：`historical_delta12_not_necessary_for_LOAD_activation`不再只看总eligible>0；改查actual/pre-input/zero-delta三配对中actor0 addr0 LOAD精确decision与support keys：actual decision true {10,12}，pre-input decision true {10}，zero false；精确验证历史delta12非必要。
- **read-set flag语义**：原source shift flag只检查读集合新增，改为`conditional_next_LOAD_read_set_adds_field13`并记录`source_shift_flag_limitation`：D源码复核LOAD arg8使用P0，source12→13均value2，读集合7→8，field12仍为instruction read；flag非一般直接源语义证明。
- **D700确认**：LOAD arg8用P0、word不变、source12→13、read set7→8、field12保留。

## 二、条件后继关系union与P0配对干预（AUD-701/702/703）

- **边界**：从token49步后next-state rows/history（tick3,cursor3=tape长度）条件derive，保持物理阶段不变；假设ABSENT供给仅用于关系阶段费用；不扩展tape作为实际历史；无原生授权；82 delta keys。
- **D701 declared support与native effective support**：
  - actor0五个nonempty关系declared-read支持与D一致：addr0 LOAD R0=2 `{2}`；addr8 NEXT0 P0=5 `{2}`；addr24 LOAD R0=2 `{2,34,35,36}`；addr36 LOAD R0=1 `{46,47,48}`；addr48 WRITE field13=1 `{2}`。
  - **但native effective支持**按冻结law包含write target aligned window13..16，因此addr48 effective支持为`{2,15}`（delta15来自target window）；D701报告`{2}`是declared-read视图；两者均使addr48 eligible。field13当前2不在delta。
  - P0改变同时重定向supply read（field12→13）、材料WRITE target（field12→13）并自身delta2提供激活支持；R0冲突仍存在。
  - **全条件后继union**：P0=4 baseline union `[0,2]=5`（control P0）、`[0,13]=1`（redirected material WRITE）；participants `(0,8),(0,48)`；blocked R0 `[0,4],[1,4],[2,4]`；tick3 rows legal；假设ABSENT边界费用base39776/compare256/raw40920/comp0/requested40920≤GRANT（credit admitted）；无tape扩展/原生调用。
- **D702 P0值/历史配对干预**：
  - history-only P0归一化（current P0=4，history P0=4，derived maps固定）：declared-read视图移除addr0/8/48 sole support（D702所述）；**native effective视图移除addr0/8支持但addr48因delta15保留支持**，addr48仍参与并commit union `[0,13]=1`。故D702“removes sole support of addr48”仅在declared-read视图成立；native law下不成立，已记录差异。
  - P0值恢复3且history=3：targeting maps回到LOAD读12不读13、addr48 WRITE target12、NEXT0 P0=4；eligible8但R0冲突致union空。
  - P0值恢复3但history=4：union `[0,2]=4,[0,12]=1`（participants 0,8,0,48），展示history激活可产生control P0写但targeting随当前P0值。
  - 因此控制值因果targeting与历史激活对addr0/8可区分；addr48额外target-window支持已显式记录；P0为control field非材料trit；无内生递归累积证明。

## 三、边界与裁决

- 接受AUD-699—704；全部零机器转移/只读归档/纯derive与继承闭包；未新建候选或UH-3、未改冻结/旧入口/GRANT/旧证据、未申请或消耗预算、未运行原生调用/自动网格；MAP无节点或边变化；GAP-13/U10/共同Φ OPEN；9b/10未通过。
- 下一步（零转移）：可继续以条件后继union与P0值/历史配对干预约束普通内容组合律，或对其他前缀破坏tokens做同等全union归因；保持假设边界与provenance分离、不扩展tape为实际历史、不重复单读者普查；任何新候选/实验须新预注册+独立D准入+用户明确授权。


## 后续更正（AUD-705—710，2026-12-25）

- D705撤回AUD702 addr48声明；100/100支持列表、四例费用/eligible/participants/union匹配；WRITE48有效支持P0=4 {2,15}/norm {15}/restored3 hist3空/hist4 {2}；delta15单独足够；两P0=4例value13 2→1；后继helper ABSENT仅费用/无物理阶段/history clearing/full state/conditional union非actual commit/credit-Q前patch，四例legal/within credit但非通用完整转移；统一组织依赖模型六层综合、不按cell count、不预装评估器；局部P0研究关闭于有界见证。详见 [AUD-705—710](A_UH2_AUD705_710_EFFECTIVE_SUPPORT_BOUNDARY_AND_UNIFIED_MODEL.md)。
